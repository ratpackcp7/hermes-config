# Dispatch Stack Hierarchy

- **ACP global rule**: defines what the words mean at the agent-communication layer.
- **`/home/chris/bin/agent-dispatch`**: the canonical public command.
- **`/home/chris/cp7-bridge`**: the actual launch, validation, reporting, and status system.

## Reusable wording

- "Use the public dispatch command"
- "The bridge handles launch/validation/reporting"
- "Do not describe the bridge as the user-facing entrypoint"

## Practical reminder

When writing future dispatch instructions, keep the distinction explicit so agents do not treat the bridge as the public command or the public command as the execution engine.
