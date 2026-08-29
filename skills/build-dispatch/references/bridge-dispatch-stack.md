# Bridge Dispatch Stack

## Purpose
Use this when the user says "dispatch", "send this here", or asks for a Claude/Sonnet audit through the CP7 bridge stack.

## Verified stack shape
- **Public command:** `/home/chris/bin/agent-dispatch`
- **Actual launch / validation / reporting / status:** `/home/chris/cp7-bridge`
- **Bridge scripts:** `scripts/agent-dispatch.sh`, `scripts/agent-status.sh`, `scripts/agent-result.sh`
- **Claude relay path:** `scripts/claude_code_relay.sh`

## Relay behavior to remember
- `claude_code_relay.sh` runs as `claude-agent` and invokes `claude -p`.
- It uses file-based progress markers (`/tmp/relay-*.progress` and `/tmp/relay-*.done`) rather than tailing logs for completion.
- Do **not** assume the model/provider from the user's wording alone. Verify the actual path or logs before claiming a specific model such as Sonnet.

## Practical rule
Before creating a reusable dispatch skill or giving a certainty statement about the agent used, inspect the dispatch/relay script and confirm:
1. which public entry point was used,
2. which bridge script actually launched the work,
3. whether the selected model/provider is explicitly visible in the runtime path.
