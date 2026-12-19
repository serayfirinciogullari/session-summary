"""Condense every Claude Code session recorded for a folder into a Markdown digest.

Claude Code stores each session as a JSONL file under
~/.claude/projects/<encoded-cwd>/, where <encoded-cwd> is the folder path with
every non-alphanumeric character replaced by "-". This script finds those files
for the given folder (plus any .claude/worktrees/* worktrees of it), keeps only
what matters for a summary -- the user's messages, Claude's closing reply for
each turn, files touched and tools used -- and prints it in chronological order.

Usage: python session_digest.py [--cwd PATH] [--reply-chars N] [--user-chars N]
"""

import argparse
import collections
import io
import json
import os
import re
import sys
from pathlib import Path

REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


def projects_root():
    base = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return Path(base) / "projects"


def encode(path):
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def find_session_dirs(cwd):
    root = projects_root()
    if not root.is_dir():
        return []
    enc = encode(cwd).lower()
    worktree_prefix = enc + "--claude-worktrees-"
    dirs = []
    for d in root.iterdir():
        name = d.name.lower()
        if d.is_dir() and (name == enc or name.startswith(worktree_prefix)):
            dirs.append(d)
    if not dirs and len(enc) > 200:
        # Very long paths are truncated (and hashed) by Claude Code.
        dirs = [d for d in root.iterdir() if d.is_dir() and d.name.lower().startswith(enc[:200])]
    return dirs


def clip(text, limit):
    text = text.strip()
    if len(text) > limit:
        text = text[:limit].rstrip() + " [...]"
    # Quote each line so headings inside messages don't look like digest structure.
    return "\n".join("> " + line for line in text.splitlines())


def text_of(content):
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict):
            if block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif block.get("type") == "image":
                parts.append("[image]")
    return "\n".join(parts)


def is_human(entry):
    if entry.get("isMeta") or entry.get("isSidechain"):
        return False
    if entry.get("turnOrigin") == "human":
        return True
    content = entry.get("message", {}).get("content")
    if isinstance(content, list):
        return any(isinstance(b, dict) and b.get("type") == "text" for b in content) and not any(
            isinstance(b, dict) and b.get("type") == "tool_result" for b in content
        )
    return isinstance(content, str)


def parse_session(path, seen_uuids, known_ids):
    s = {
        "file": path.name,
        "title": None,
        "start": None,
        "end": None,
        "branches": set(),
        "turns": [],  # [user_text, last_assistant_text]
        "files": collections.Counter(),
        "tools": collections.Counter(),
    }
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = e.get("type")
            if kind == "custom-title":
                s["title"] = e.get("customTitle") or s["title"]
                continue
            if kind not in ("user", "assistant", "attachment"):
                continue
            # Forked/resumed sessions copy earlier messages; leave those to their own file.
            sid = e.get("sessionId")
            if sid and sid != path.stem and sid in known_ids:
                continue
            uuid = e.get("uuid")
            if uuid in seen_uuids:
                continue
            seen_uuids.add(uuid)
            ts = e.get("timestamp")
            if ts:
                s["start"] = s["start"] or ts
                s["end"] = ts
            if e.get("gitBranch") and e["gitBranch"] != "HEAD":
                s["branches"].add(e["gitBranch"])

            if kind == "attachment":
                att = e.get("attachment") or {}
                if att.get("type") == "queued_command" and att.get("prompt"):
                    s["turns"].append([text_of(att["prompt"]), ""])
                continue

            if kind == "user":
                if is_human(e):
                    text = REMINDER_RE.sub("", text_of(e["message"].get("content"))).strip()
                    if text:
                        s["turns"].append([text, ""])
                continue

            if e.get("isSidechain"):
                continue
            for block in e.get("message", {}).get("content") or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "text" and block.get("text", "").strip() and s["turns"]:
                    s["turns"][-1][1] = block["text"]
                elif block.get("type") == "tool_use":
                    name = block.get("name", "?")
                    s["tools"][name] += 1
                    inp = block.get("input") or {}
                    if name in EDIT_TOOLS:
                        fp = inp.get("file_path") or inp.get("notebook_path")
                        if fp:
                            s["files"][fp] += 1
    return s


def render(sessions, cwd, args):
    out = [f"# Session digest for {cwd}", f"{len(sessions)} session(s), oldest first.", ""]
    for i, s in enumerate(sessions, 1):
        out.append(f"## Session {i}: {s['title'] or '(untitled)'}")
        out.append(f"- id: {s['file'][:-6]}")
        out.append(f"- time: {s['start'] or '?'} -> {s['end'] or '?'}")
        if s["branches"]:
            out.append(f"- git branches: {', '.join(sorted(s['branches']))}")
        if s["files"]:
            out.append("- files edited: " + ", ".join(f"{p} (x{n})" for p, n in s["files"].most_common(40)))
        if s["tools"]:
            out.append("- tools used: " + ", ".join(f"{t} x{n}" for t, n in s["tools"].most_common(15)))
        out.append("")
        for j, (user, reply) in enumerate(s["turns"], 1):
            out.append(f"### Turn {j}")
            out.append("USER:\n" + clip(user, args.user_chars))
            if reply:
                out.append("CLAUDE (final reply):\n" + clip(reply, args.reply_chars))
            out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd", default=os.getcwd())
    ap.add_argument("--reply-chars", type=int, default=1200)
    ap.add_argument("--user-chars", type=int, default=1500)
    args = ap.parse_args()
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

    cwd = os.path.abspath(args.cwd)
    dirs = find_session_dirs(cwd)
    if not dirs:
        print(f"No Claude Code sessions found for {cwd} under {projects_root()}")
        return

    files = [f for d in dirs for f in d.glob("*.jsonl")]
    files.sort(key=lambda f: f.stat().st_mtime)
    seen = set()
    known_ids = {f.stem for f in files}
    sessions = [s for s in (parse_session(f, seen, known_ids) for f in files) if s["turns"]]
    sessions.sort(key=lambda s: s["start"] or "")
    print(render(sessions, cwd, args))


if __name__ == "__main__":
    main()
