# Deprecated Pi Compatibility History

This document records legacy behavior only. It is not an invocation guide and
contains no current command, executable routing recipe, or runtime claim.

Historically, older configurations used a `pi` label for a Pi/Codex-backed
launcher. Current Bob compatibility treats `pi` only as an alias to OMP; it must
never imply that `pi-task` ran. Active work uses the Bob policy router, the
`agent-dispatch` facade, and OMP catalog/config resolution.

Legacy references are retained for audit context and must not be copied into a
new SPEC or dispatch request.
