"""Copy a submission and strip identifiers that would tell a judge which run it was.

Branch names, commit SHAs, and agent notes are removed. Grade the remaining
diff and built artifacts only.
"""
import re
import shutil
from pathlib import Path

NOTE_NAMES = {"NOTES.md", "AGENT_NOTES.md", "notes.md"}
SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b")
BRANCH_RE = re.compile(r"\b(?:cursor|feat|fix)/[\w./-]+")
TEXT_SUFFIXES = {".md", ".json", ".html", ".txt", ".py"}


def blind_text(text):
    text = SHA_RE.sub("[sha]", text)
    text = BRANCH_RE.sub("[branch]", text)
    return text


def blind_tree(source, dest):
    source = Path(source)
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        if path.name in NOTE_NAMES or ".git" in path.parts:
            continue
        relative = path.relative_to(source)
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() in TEXT_SUFFIXES:
            target.write_text(blind_text(path.read_text(encoding="utf-8")), encoding="utf-8")
        else:
            shutil.copy2(path, target)
    return dest
