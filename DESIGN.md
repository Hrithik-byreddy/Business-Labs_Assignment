# Design

## Problem

Customer support knowledge is spread across frequently changing pages, email handling is repetitive, and meeting requirements become expensive to convert into accurate scopes. This project separates these concerns into a knowledge service and two consumers.

## Architecture

```text
Browser UI
  -> Inbox Agent (TypeScript) -> Knowledge Brain API (Python)
  -> Meeting-to-Scope (Python) -> Knowledge Brain API (Python)
Knowledge Brain -> Sitemap -> SQLite article index
```

## Features chosen

- The Knowledge Brain crawls the configured sitemap politely and stores normalized article text.
- It provides grounded, cited retrieval and human escalation.
- The Inbox Agent classifies emails and calls Task 1 by HTTP.
- Human approvals control a 20-consecutive-approval auto-send gate.
- Meeting analysis extracts requirements, estimates hours, detects follow-up changes, and blocks client delivery until approval.

## Features deferred

- Production embeddings and image understanding.
- Persistent authentication and role-based approval.
- Automatic scheduling and diff removal of deleted sitemap pages.
- Production model routing and measured model comparisons.

## Failure handling

Every external Knowledge Brain call has HTTP status handling. Unknown retrieval results trigger escalation rather than a claimed factual answer. Inbox and scope outputs remain human-approved, and the UI reports API failures.
