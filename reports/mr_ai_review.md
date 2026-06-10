# MR AI QA Review

## Risk Areas
- Refund policy changes may affect eligibility, refund amount, and customer messaging.
- Account lookup behavior may expose incorrect customer status or private data.
- Validation and error handling need negative-path coverage.

## Suggested API Tests
- POST refund request returns 200 for eligible unopened products inside the return window.
- POST refund request returns 400 with a clear reason for expired or opened products.
- GET account lookup returns 404 or refusal for unknown account numbers.
- Invalid payloads return stable validation errors without stack traces.

## Suggested UI Tests
- Refund UI shows the correct return window and blocks ineligible submissions.
- UI displays validation errors clearly and preserves user-entered form data.

## Missing Regression Coverage
- Regression coverage for prior 30-day return behavior.
- Conflict handling when policy documents disagree.
- Regression coverage for unknown and inactive account numbers.

## Final QA Recommendation

Approve with QA conditions: add API, UI, and regression coverage before release.
