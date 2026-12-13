# Platform notes (read 2026-12-13)

Sources: code.claude.com/docs/en/plugins-reference, code.claude.com/docs/en/skills, claude.com/docs/plugins/pre-submission-checklist, claude.com/docs/plugins/submit.

## Plugin structure
- Manifest at `.claude-plugin/plugin.json` (only `name` required; set `version`, `description`, `author`, `license`). Everything else at the plugin root, not inside `.claude-plugin/`.
- Skills: `skills/<name>/SKILL.md`, auto-discovered. Supporting files sit next to SKILL.md and are read on demand.
- A marketplace is a repo with `.claude-plugin/marketplace.json` listing plugins. Here the repo is both the marketplace and the single plugin (`source: "./"`).
- Raise `version` on every release; users stay pinned to it.

## What runs where
- Skills (and commands) run in Claude.ai, Cowork and Claude Code. Hooks and subagents only in Cowork and Claude Code. **This plugin uses only a skill plus scripts the skill tells Claude to run. No hooks, no subagents, no MCP servers, no `bin/` directory** (claude.ai and Cowork refuse plugins with `bin/`).
- `${CLAUDE_SKILL_DIR}` is substituted in SKILL.md only in Claude Code; the skill also explains how to find its folder elsewhere.
- Frontmatter limited to the Agent Skills spec fields (`name`, `description`, `license`, `metadata`) so the skill also uploads to claude.ai unchanged. Description: combined listing text is truncated at 1,536 characters in Claude Code; keep it under 1,024 for the spec.
- `!command` injection is not used (disabled in Cowork for supplied skills, absent in claude.ai).

## Attachments (intake design)
- In all surfaces Claude sees an attached PDF or image directly (vision), and pasted text inline. In code-execution surfaces (claude.ai with code execution, Cowork, Claude Code) the file is also on disk, so scripts can read it.
- Therefore intake = Claude reads the document; for redaction, Claude passes the extracted text to `redact.py` via stdin or a temporary file that it deletes. The original file is never copied or modified.
- Honest limit: the document is already in the user's own Claude session when attached. Redaction protects what is quoted back, drafted, stored in the ledger, or exported, not what Claude has already seen.

## Storage
- `${CLAUDE_PLUGIN_ROOT}` changes on update, so never write state there. The ledger path is chosen by the user (`--ledger` or `PAPERWORK_LEDGER`); default `./paperwork-desk-ledger.json` in the current folder. On claude.ai the sandbox is per conversation, so the ledger lives only as long as the session unless the user downloads it or the `.ics` file.

## Directory checks that shaped the layout
- README ≥ 40 words and LICENSE in the plugin folder; no `.DS_Store`; files < 256 KiB, text only; ≤ 512 files.
- Scripts that SKILL.md only tells Claude to run are not part of the "scripts the validator couldn't follow" hold.
- Describe in the README everything the plugin runs, sends or fetches (nothing is sent or fetched).
