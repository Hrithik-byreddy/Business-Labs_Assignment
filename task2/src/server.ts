import express, { Request, Response } from "express";
import { randomUUID } from "node:crypto";

type Category = "How-to" | "Refund" | "Complaint" | "Quote" | "Follow-up";

interface EmailRequest {
  id: string;
  subject: string;
  body: string;
}

interface Draft {
  id: string;
  category: Category;
  draft: string;
  sources: Array<{ title: string; url: string }>;
  approvedCount: number;
  maySendAutomatically: boolean;
}

const app = express();
app.use((_req, res, next) => {
  res.header("Access-Control-Allow-Origin", "*");
  res.header("Access-Control-Allow-Headers", "Content-Type");
  res.header("Access-Control-Allow-Methods", "GET,POST,OPTIONS");
  if (_req.method === "OPTIONS") {
    res.sendStatus(204);
    return;
  }
  next();
});
app.use(express.json());

const approvals = new Map<Category, number>();
const drafts = new Map<string, Draft>();

function classify(subject: string, body: string): Category {
  const text = `${subject} ${body}`.toLowerCase();
  if (/refund|cancel|chargeback|money back/.test(text)) return "Refund";
  if (/complaint|angry|broken|poor|failed/.test(text)) return "Complaint";
  if (/quote|price|estimate|project|proposal/.test(text)) return "Quote";
  if (/follow|previous|last week|old request|update/.test(text)) return "Follow-up";
  return "How-to";
}

async function searchKnowledge(question: string) {
  const kbUrl = process.env.KNOWLEDGE_BRAIN_URL ?? "http://127.0.0.1:8001";
  const response = await fetch(`${kbUrl}/api/knowledge/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, max_results: 3 }),
  });
  if (!response.ok) throw new Error(`Knowledge Brain returned ${response.status}`);
  return await response.json() as { answer: string; evidence: string[]; sources: Array<{ title: string; url: string }> };
}

app.get("/health", (_req: Request, res: Response) => res.json({ status: "ok" }));

app.post("/api/emails/draft", async (req: Request, res: Response) => {
  const request = req.body as EmailRequest;
  if (!request.subject?.trim() || !request.body?.trim()) {
    res.status(400).json({ message: "Subject and body are required" });
    return;
  }
  try {
    const category = classify(request.subject, request.body);
    const knowledge = await searchKnowledge(`${request.subject} ${request.body}`);
    const evidence = knowledge.sources.map(source => source.title).join(", ");
    const draft: Draft = {
      id: request.id || randomUUID(),
      category,
      draft: `Hi,\n\nThank you for contacting us. ${knowledge.answer}\n\nEvidence reviewed: ${evidence || "No source found"}\n\nBest regards,\nSupport Team`,
      sources: knowledge.sources,
      approvedCount: approvals.get(category) ?? 0,
      maySendAutomatically: (approvals.get(category) ?? 0) >= 20,
    };
    drafts.set(draft.id, draft);
    res.json(draft);
  } catch (error) {
    res.status(502).json({ message: error instanceof Error ? error.message : "Draft failed" });
  }
});

app.post("/api/emails/:id/approve", (req: Request, res: Response) => {
  const draft = drafts.get(String(req.params.id));
  if (!draft) {
    res.status(404).json({ message: "Draft not found" });
    return;
  }
  const changed = typeof req.body.draft === "string" && req.body.draft !== draft.draft;
  if (changed) {
    approvals.set(draft.category, 0);
  } else {
    const nextCount = (approvals.get(draft.category) ?? 0) + 1;
    approvals.set(draft.category, nextCount);
  }
  draft.approvedCount = approvals.get(draft.category) ?? 0;
  draft.maySendAutomatically = draft.approvedCount >= 20;
  res.json(draft);
});

app.post("/api/emails/:id/reject", (req: Request, res: Response) => {
  const draft = drafts.get(String(req.params.id));
  if (!draft) {
    res.status(404).json({ message: "Draft not found" });
    return;
  }
  approvals.set(draft.category, 0);
  draft.approvedCount = 0;
  draft.maySendAutomatically = false;
  res.json(draft);
});

const port = Number(process.env.PORT ?? 8002);
app.listen(port, () => console.log(`Inbox Agent running on http://127.0.0.1:${port}`));
