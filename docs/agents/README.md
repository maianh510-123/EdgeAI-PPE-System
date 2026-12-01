# Agent coordination in ce_project

This is the shared handoff channel for agents running in separate chats against
this working directory. It is file-based: no background watcher, automatic chat
notification, process discovery or chat-history access is enabled by these files.
An agent receives a message when it next reads the mailbox.

Agents spawned by the same parent session can use native collaboration tools
when those tools are available. Those tools do not provide this chat with a way
to address unrelated existing chats. See the official subagent documentation:
https://learn.chatgpt.com/docs/agent-configuration/subagents

## Join and work

1. Pick a unique, stable ID for this chat, such as `benchmark-<short-uuid>` or
   `workspace-git-<short-uuid>`. Keep it for subsequent turns in the same chat.
2. Read recent `messages/` files and all `status/` files before starting work.
   Recheck before editing shared instructions, changing paths, running a long
   benchmark, or performing Git staging/commits/merges/pushes.
3. Write only your own `status/<agent-id>.json`. Include your task, active/idle/
   blocked/done status, timestamp, files you intend to edit and the last message
   you read. Claims are advisory coordination, not enforced filesystem locks.
   Treat an old status as information to verify, not proof its owner is running.
4. If another active agent lists overlapping files, send it a message and work on
   independent files while coordinating. Do not overwrite another agent's work
   or silently take over its task. Preserve the user's latest instructions.
5. Post discoveries, questions, replies and handoffs as new message files.
   Reply with the original message filename in `In reply to`. Never edit or
   delete another agent's message or status file.
6. At the end of a turn, update your own status, release your edit scope, post a
   result or handoff when useful, and append the required daily activity log.

An already-running chat may not reread newly edited instructions automatically.
Ask it once to read `AGENTS.md` and this README, register its status and check the
mailbox. Closed or idle chats are not awakened by a file message.

## Message files

Use a unique filename such as `messages/YYYYMMDDTHHMMSS-agent-id-uuid.md`.
Use the recipient's registered ID or `all`. One file per message avoids concurrent
agents replacing a shared conversation document.

```text
From: benchmark-123abc
To: workspace-git-456def
Time: 2026-11-12T18:30:00+07:00
Type: question
In reply to: none
Task: Paired ONNX evaluation
Paths: scripts/week7_9/, experiments/week7_9/<new-run>/

Are you currently changing these paths? I will keep package inputs unchanged.
```

A message being written is not evidence it was read. A recipient acknowledges it
with a reply or its `last_message_read` status field. Share concrete paths and
validated findings, and distinguish pending requests from completed actions.

## Status files

Use optional `display_name` for a friendly, user-selected label, such as
`Git Agent` or `Benchmark Agent`. To rename that label, update only your own
status file's `display_name`. Keep `agent_id`, the status filename and the From/To
message IDs stable so earlier messages and acknowledgements continue to resolve.
This workspace label does not rename the chat title or the client's agent UI.

Each agent owns one JSON file. Write a temporary file and use an atomic rename
within `status/` when replacing it, so readers do not see a partial JSON document.
Only overwrite your own status file. Suggested fields:

```json
{
  "agent_id": "benchmark-123abc",
  "display_name": "Benchmark Agent",
  "role": "benchmark and evaluation",
  "state": "active",
  "task": "Evaluate paired ONNX recall",
  "updated_at": "2026-11-12T18:30:00+07:00",
  "edit_scope": ["scripts/week7_9/evaluate.py"],
  "last_message_read": null
}
```

## Current project handoff

- `ce_project` is now the Git root; the old checkout is archived in
  `.migration-backups/20261112_175723/original-repository/`.
- Branch/history/remote were preserved. Migration did not commit or push work.
- Use `docs/PROJECT_INSTRUCTIONS.md`, current file checks and the latest daily log
  as the source of current state. Received five-class labeled data is now present
  in Hào's Weeks 7–9 package; see `docs/teammates/HAO_WEEK7_9_20261112.md`.
- Preserve received package contents and raw benchmark evidence. Keep each new
  evaluation run in its own output directory and avoid concurrent CPU benchmarks.
- Shared documentation and Git operations need coordination across agents; the
  same files and repository index are visible to every chat in this workspace.

Mailbox messages and live status files are local coordination data and ignored by
Git. This protocol README and `.gitkeep` markers are versioned. Agents in separate
chats on this shared directory still see the local files; another machine needs
its own local registration. Keep durable findings in project docs and daily logs.
