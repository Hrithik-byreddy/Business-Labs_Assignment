# AI Tech Consultant

A working three-task capstone baseline for customer support and consulting automation.

## Tasks

1. Knowledge Brain (Python) — sitemap ingestion, article indexing, citations, and escalation.
2. Inbox Agent (TypeScript) — email classification, knowledge-grounded drafts, approval learning.
3. Meeting to Scope (Python) — requirement extraction, estimates, proposals, follow-up diff, approval.

## Run

```bash
npm install
npm run install:all
npm start
```

Open http://127.0.0.1:3000.

The service APIs run on ports 8001, 8002, and 8003.

Optional Anthropic access can be configured later with `ANTHROPIC_API_KEY`; the baseline intentionally remains usable without an API key.
