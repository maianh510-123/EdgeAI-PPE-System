# Project activity logs

Use one append-only plain-text file per local calendar day under `docs/logs/`: `YYYY-MM-DD.log` (timezone `Asia/Ho_Chi_Minh`). Agents working in this workspace should follow [project working instructions](../PROJECT_INSTRUCTIONS.md), discovered through the root `AGENTS.md`.

Suggested entry format:

```text
[YYYY-MM-DDTHH:MM:SS+07:00] Short task description
Request: What the user asked for.
Actions: What actually happened; include relevant files and sources.
Validation: Checks performed and their actual outcomes.
Results: Measured findings, with links/paths to raw evidence.
Pending: Missing inputs, limitations, or next work.
```

Keep these records separate from raw benchmark `.log` files, which remain next to their experiment results. Only activity `.log` files directly in this folder are exempted from the workspace's general `*.log` ignore rule. No logs are automatically committed, uploaded, or published.

These are concise work-session records maintained by the agent or a person, not a background filesystem watcher. Manually record work performed outside the agent if it should appear here.
