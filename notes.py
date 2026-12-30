from collections import defaultdict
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


def analyze(notes):
    names, paths, bodies = (defaultdict(list) for _ in range(3))
    for path in sorted(notes):
        names[Path(path).stem.casefold()].append(path)
        paths[path[:-3].casefold()].append(path)
        if notes[path].strip():
            bodies[notes[path].strip()].append(path)

    edges = set()
    missing, ambiguous = [], []
    for source in sorted(notes):
        for target in sorted(set(links(notes[source]))):
            key = target.casefold().removesuffix(".md")
            if "/" in key:
                choices = paths[key.lstrip("/")]
            else:
                local = Path(source).parent / key
                choices = paths[local.as_posix().casefold()] or names[key]
            if not choices:
                missing.append([source, target])
            elif len(choices) > 1:
                ambiguous.append([source, target, choices])
            elif source != choices[0]:
                edges.add((source, choices[0]))

    def duplicates(index):
        return [group for group in index.values() if len(group) > 1]

    connected = {node for edge in edges for node in edge}
    return dict(nodes=sorted(notes), edges=sorted(edges), missing=missing,
                sameName=duplicates(names), sameText=duplicates(bodies),
                ambiguous=ambiguous, isolated=sorted(set(notes) - connected))
