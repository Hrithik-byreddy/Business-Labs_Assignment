# Evaluation Plan

## Baseline cases

Create at least 20 cases for each task:

### Knowledge Brain
- Known refund procedure.
- Known payment setting.
- Screenshot-based answer.
- Unknown question.
- Removed article.
- Updated article.
- Ambiguous question.
- Malformed input.
- Crawl timeout.
- Partial crawl.
- Citation relevance.
- Removed source must not be cited.

### Inbox Agent
- How-to, refund, complaint, quote, follow-up.
- Unknown subject.
- Empty input.
- Knowledge service unavailable.
- Edited approval resets the quality counter.
- Rejected draft resets the quality counter.
- 20 unchanged approvals enable auto-send.
- Unsafe or unsupported reply.

### Meeting to Scope
- Search improvement transcript.
- Payment workflow transcript.
- Existing-setting solution.
- Custom development request.
- Long transcript.
- Follow-up transcript.
- Requirement removed.
- Requirement added.
- Unapproved proposal.
- Approved proposal.

## Required measurements

Record grounded-answer accuracy, citation precision, model cost per case, median and p95 latency, retry count, failure count, and human approval rate. Compare at least two Claude models with the same test inputs.
