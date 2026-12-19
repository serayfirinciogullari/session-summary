---
name: session-summary
description: Summarize everything the user has done so far in the current working folder by reading ALL Claude Code session transcripts recorded for that folder (including the current session), then report an overall status plus a dated per-session summary in chat. Use whenever the user says "use session-summary", "summarize my sessions", "what have I done so far", "recap this project", "where did I leave off", "catch me up", or the Turkish equivalents such as "oturumları özetle", "şimdiye kadar ne yaptım", "bu klasörde neler yaptık", "nerede kalmıştım" — even if they don't name the skill.
---

# Session summary

The user wants to know what they have done in this folder across all their Claude Code sessions: what the project is, what was accomplished, where things stand, and what is still open. The source of truth is the saved session transcripts, not git history or the file tree, so the summary reflects the conversations themselves (what was asked, decided and built).

## Steps

1. **Collect the digest.** Run the bundled script from the current working directory:

   ```bash
   python "<this skill's directory>/scripts/session_digest.py" --cwd "<current working directory>"
   ```

   Use `python3` instead if `python` is not found (common on macOS and Linux). The script needs only the Python standard library.

   It finds every session transcript for this folder (and its `.claude/worktrees/*` worktrees) under `~/.claude/projects/` (or `$CLAUDE_CONFIG_DIR/projects/`), and prints them oldest first: title, time range, git branches, files edited, tools used, and for each turn the user's message plus Claude's final reply. The current session is included automatically, because its transcript is written as it goes.

   If the output is too long to read in one go, save it to a temporary file and read it in parts — every session should be covered, so don't stop after the first chunk. If it's still unmanageable, rerun with smaller `--reply-chars` / `--user-chars` values.

   If the script reports no sessions, tell the user that no Claude Code sessions were found for this folder (mention the folder path) and stop. Don't fall back to summarizing git or files, since that isn't what they asked for.

2. **Read all of it before writing.** Later sessions often revise or undo earlier work, so the overall status has to come from the whole timeline, not the first few sessions.

3. **Write the summary in chat.** Don't create any file. Write in the language the user used for this request (unless they ask for another one), and translate the headings in the template below into that language.

## Output format

Use this structure:

```markdown
# <Folder name>: Session summary

## Overall status
- **Project:** what this folder/project is, in one or two sentences
- **Done so far:** the main accomplishments across all sessions (a handful of bullets, grouped by theme, not by session)
- **Where you left off:** the latest state: what was being worked on last and whether it was finished
- **Open items:** unfinished tasks, open questions, bugs mentioned but not fixed, next steps that were proposed

## Sessions
### 1. <session title> — <date, e.g. 30 October 2026>
- **Asked:** what the user wanted in this session
- **Done:** what was actually done (key changes, files, decisions)
- **Outcome:** how it ended (done / left half-way / blocked on something)

### 2. ...
```

Guidance:
- Number sessions oldest first, and include every session — short ones get a single line.
- Mark the session the user is in right now with "(current session)", in the user's language.
- Prefer concrete facts (file names, features, decisions, numbers) over vague phrasing like "various changes were made".
- When a turn's final reply is missing or truncated, infer the outcome from the next user message and the files edited, and say so if it remains unclear rather than guessing.
- Keep it proportional: a few lines per session is usually right; the "Overall status" section is what the user reads first, so make it the most useful part.
