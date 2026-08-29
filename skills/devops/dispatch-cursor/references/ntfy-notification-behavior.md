# ntfy Notification Behavior

## How ntfy fires

`bob-dispatch` uses `cp7-notify` (at `/home/chris/bin/cp7-notify`) as the notification publisher. The ntfy library is at `/home/chris/scripts/bob-dispatch-ntfy.sh`.

**Two notification events:**
1. **Dispatch start** — fires immediately when `bob-dispatch build` succeeds. Uses `bob_ntfy_started()`. This always fires at dispatch time.
2. **Dispatch complete** — fires from `bob-cursor-headless-followable wait` when it detects `COMPLETED:`. Uses `bob_ntfy_completed()`. This only fires if `WAIT_COMMAND` is actually run.

## The gap

If Bob dispatches an agent and says "I'll monitor and report when done" but does NOT run `WAIT_COMMAND`, the "complete" notification never fires. Chris only gets the "dispatched" ping, not the "done" ping.

**Fix:** Always run `WAIT_COMMAND` after dispatch. Either:
- Inline: append `&& <wait_command>` to the dispatch call
- Background: run wait in a background process
- Polling: run wait after a delay

## Pi dispatch ntfy

Pi dispatch (`--agent pi`) runs in-process via `pi-task build`. ntfy fires from the `bob-dispatch` wrapper on process exit. No separate `WAIT_COMMAND` exists for Pi — the dispatch command blocks until Pi finishes, and ntfy fires on exit.

## Debugging ntfy failures

```bash
# Test cp7-notify directly
/home/chris/bin/cp7-notify --dry-run --kind system-warning --source test --project test --status info --summary "test" --reason "test"

# Test with actual send
/home/chris/bin/cp7-notify --kind system-warning --source test --project test --status info --summary "test" --reason "test"

# Check BOB_NTFY_URL
echo $BOB_NTFY_URL  # should be http://100.101.249.113:8085/chris

# Check if suppressed
echo $BOB_NO_NOTIFY  # should be 0 or unset
```

## Common failure modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `WARN_NTFY_FAILED: cp7-notify returned non-zero` | cp7-notify missing `--project` flag or network issue | Check cp7-notify args, check ntfy server |
| `NTFY_STATUS: suppressed` | `BOB_NO_NOTIFY=1` or `--no-notify` passed | Remove suppression |
| No "complete" notification | `WAIT_COMMAND` never run | Run wait after dispatch |
| No notification at all | `bob-dispatch-ntfy.sh` not sourced or `cp7-notify` not executable | Check file permissions |
