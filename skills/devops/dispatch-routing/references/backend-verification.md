# Backend verification and failed-dispatch reporting

When a user requests a named backend (for example, Claude Sonnet), verify the backend actually executed before reporting success.

## Minimum evidence

1. Confirm the canonical dispatch/relay command was invoked.
2. Confirm the backend process returned a successful exit status.
3. Confirm the output contains the requested agent/model identity or a backend-owned result artifact.
4. If authentication, token, or transport failure occurs, report the dispatch as **attempted but not executed**.

A wrapper starting successfully is not evidence that the inner model ran. A 401/403, revoked OAuth token, timeout before model output, or missing final report is a blocked dispatch—not an audit result.

## Reporting language

Use precise state labels:

- `REQUESTED`: user asked for the backend.
- `LAUNCHED`: wrapper/dispatcher started.
- `EXECUTED`: backend produced a verifiable result.
- `BLOCKED`: backend did not execute; include the exact failure class.
- `COMPLETED`: result independently checked and delivered.

Never summarize a planned or requested audit as completed when the backend failed before producing output.
