import os
import re
from pathlib import Path


def scan(root: Path):
    if not root.is_dir():
        raise NotADirectoryError(str(root))

    def fail(error):
        raise error

    notes = {}
    for folder, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for name in sorted(files):
            path = Path(folder) / name
            if name.startswith(".") or path.suffix.lower() != ".md" or path.is_symlink():
                continue
            notes[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8-sig")
    return notes


def links(body):
    fence = None
    for line in body.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = None
            continue
        marker = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if marker:
            fence = marker[1]
            continue
        line = re.sub(r"(`+).*?\1", "", line)
        for match in re.finditer(r"(?<!\\)\[\[([^\[\]]+)\]\]", line):
            target = re.split(r"[|#]", match[1], 1)[0].strip()
            if target:
                yield target
