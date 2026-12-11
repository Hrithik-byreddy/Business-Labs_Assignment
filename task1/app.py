import hashlib
import os
import re
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

SITEMAP = "https://support.brilliantdirectories.com/support/sitemap.xml"
DB_PATH = Path(os.getenv("KB_DB_PATH", "task1/data/knowledge.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Knowledge Brain API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Question(BaseModel):
    question: str = Field(min_length=3)
    max_results: int = Field(default=5, ge=1, le=20)


class Escalation(BaseModel):
    question: str
    contact: Optional[str] = None


def connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS articles (
            url TEXT PRIMARY KEY,
            title TEXT,
            content TEXT,
            hash TEXT,
            updated_at TEXT
        );
        CREATE TABLE IF NOT EXISTS escalations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            contact TEXT,
            created_at TEXT
        );
        """)


init_db()


def tokenise(text: str):
    return re.findall(r"[a-Za-z0-9]+", text.lower())


def content_hash(title: str, content: str):
    return hashlib.sha256(f"{title}\n{content}".encode()).hexdigest()


@app.get("/health")
def health():
    return {"status": "ok", "articles": article_count()}


def article_count():
    with connect() as db:
        return db.execute("SELECT COUNT(*) FROM articles").fetchone()[0]


@app.post("/api/knowledge/ingest")
async def ingest(limit: int = 20):
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        sitemap = await client.get(SITEMAP)
        sitemap.raise_for_status()
        root = ET.fromstring(sitemap.text)
        urls = [
            element.text.strip()
            for element in root.iter()
            if element.tag.endswith("loc") and element.text
        ]

        indexed = 0
        failed = []
        for url in urls[:limit]:
            try:
                response = await client.get(url)
                if response.status_code != 200:
                    continue
                soup = BeautifulSoup(response.text, "html.parser")
                title = soup.title.get_text(" ", strip=True) if soup.title else url
                for noise in soup.select("nav, footer, script, style"):
                    noise.decompose()
                content = soup.get_text(" ", strip=True)
                content = re.sub(r"\s+", " ", content)
                digest = content_hash(title, content)
                with connect() as db:
                    existing = db.execute(
                        "SELECT hash FROM articles WHERE url = ?", (url,)
                    ).fetchone()
                    if not existing or existing[0] != digest:
                        db.execute(
                            """INSERT INTO articles(url,title,content,hash,updated_at)
                               VALUES(?,?,?,?,?)
                               ON CONFLICT(url) DO UPDATE SET
                               title=excluded.title, content=excluded.content,
                               hash=excluded.hash, updated_at=excluded.updated_at""",
                            (url, title, content, digest, datetime.now(timezone.utc).isoformat()),
                        )
                        indexed += 1
            except Exception as exc:
                failed.append({"url": url, "error": str(exc)})

    return {"requested": min(limit, len(urls)), "indexed": indexed, "failed": failed}


@app.post("/api/knowledge/answer")
def answer(payload: Question):
    terms = set(tokenise(payload.question))
    if not terms:
        raise HTTPException(400, "Question is too short")

    with connect() as db:
        rows = db.execute("SELECT url,title,content FROM articles").fetchall()

    ranked = []
    for url, title, content in rows:
        words = set(tokenise(f"{title} {content[:5000]}"))
        score = len(terms & words)
        if score:
            ranked.append((score, url, title, content))
    ranked.sort(key=lambda item: item[0], reverse=True)
    ranked = ranked[:payload.max_results]

    if not ranked:
        return {
            "answer": "I could not find enough evidence in the knowledge base.",
            "confidence": 0,
            "sources": [],
            "needs_escalation": True,
        }

    evidence = []
    sources = []
    for score, url, title, content in ranked:
        snippet = content[:500]
        evidence.append(f"{title}: {snippet}")
        sources.append({"title": title, "url": url})
    return {
        "answer": "Relevant evidence found. Review the cited articles for the exact procedure.",
        "evidence": evidence,
        "confidence": min(1.0, ranked[0][0] / max(1, len(terms))),
        "sources": sources,
        "needs_escalation": False,
    }


@app.post("/api/knowledge/escalate")
def escalate(payload: Escalation):
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO escalations(question,contact,created_at) VALUES(?,?,?)",
            (payload.question, payload.contact, datetime.now(timezone.utc).isoformat()),
        )
    return {"id": cursor.lastrowid, "status": "queued"}
