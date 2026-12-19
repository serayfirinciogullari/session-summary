# session-summary

**English** · [Türkçe](README.tr.md)

**Ask Claude Code "where did I leave off?" and get a recap of every session you've had in the current folder.**

You come back to a project after a week. You remember you worked on it with Claude, across five or six sessions, but not what was decided, what got finished, or what was left half-done. `git log` shows commits, not conversations.

This skill reads **all** of your Claude Code transcripts for the folder you're in, including the current session, and writes:

- **Overall status:** what the project is, what's done, where you left off, what's still open
- **A dated summary of every session:** what you asked, what was done, how it ended

![session-summary demo: one question, a recap of two earlier Claude Code sessions](docs/demo.gif)

<sub>Built from real data: two Claude Code sessions wrote a small Pomodoro CLI, the bundled script read their transcripts, and Claude wrote the recap by following this skill.</sub>

---

## Install

In Claude Code, run these as two separate messages:

```text
/plugin marketplace add serayfirinciogullari/session-summary
```

```text
/plugin install session-summary@session-summary
```

**Manual install:** copy the `plugins/session-summary/skills/session-summary` folder into `~/.claude/skills/`.

Requires Python 3 (standard library only).

## Use

Open Claude Code in any project folder and ask in your own words:

- "where did I leave off?"
- "summarize my sessions"
- "what have I done so far in this project?"
- "use session-summary"

It also understands Turkish (*"nerede kalmıştım?"*, *"oturumları özetle"*). The summary comes back in the language you asked in.

## How it works

Claude Code saves every session as a JSONL file under `~/.claude/projects/<encoded-folder-path>/`. The bundled script, [`session_digest.py`](plugins/session-summary/skills/session-summary/scripts/session_digest.py):

1. finds every transcript for the current folder, including its `.claude/worktrees/*` worktrees
2. keeps only what matters for a recap: your messages, Claude's final reply in each turn, files edited, tools used, git branches and timestamps
3. skips duplicated messages from resumed or forked sessions, and strips system reminders
4. prints a compact, chronological digest

Claude reads the whole digest before writing, because later sessions often undo or revise earlier ones. Your current status has to come from the full timeline.

**Privacy:** the script runs on your machine and only reads your local transcript files. It doesn't create files or send anything anywhere. The digest goes into your current Claude Code conversation, like any file Claude reads.

**Long histories:** if a folder has many sessions, Claude reads the digest in parts. You can also shorten each message with `--reply-chars` and `--user-chars`.

## Why I built this

I work on several projects with Claude Code at the same time. Switching back to one always meant scrolling through old sessions to rebuild context. Now I ask one question and get the whole story, open items included.

---

**Built by Seray Fırıncıoğulları**, full-stack developer building AI-powered tools.
📫 serayfrncol@gmail.com · 💼 [LinkedIn](https://www.linkedin.com/in/seray-firinciogullari/) · More on [my GitHub profile](https://github.com/serayfirinciogullari)

If it saves you some scrolling, a ⭐ helps others find it.

MIT License
