#!/usr/bin/env python3
"""Check Markdown reference closure inside one or both standalone skill folders."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS = tuple(ROOT / ".agents" / "skills" / name for name in
                       ("enterprise-ai-service-advisor", "enterprise-ai-content-dialogue"))
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")


def visible_lines(text):
    fence = None
    length = 0
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if marker:
            token, tail = marker.groups()
            if fence is None:
                fence, length = token[0], len(token)
            elif token[0] == fence and len(token) >= length and not tail.strip():
                fence = None
            continue
        if fence is None:
            yield number, line


def anchors(text):
    result = set()
    counts = {}
    for _, line in visible_lines(text):
        match = re.match(r"^#{1,6}\s+(.+?)(?:\s+#+)?$", line)
        if not match:
            continue
        title = match.group(1).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(slug if count == 0 else f"{slug}-{count}")
    return result


def validate(package):
    package = package.resolve()
    files = sorted(package.rglob("*.md"))
    texts = {path.resolve(): path.read_text() for path in files}
    issues = []
    graph = {path: set() for path in texts}
    checked = 0
    entry = package / "SKILL.md"
    if entry not in texts:
        issues.append("Missing SKILL.md")
    for path, text in texts.items():
        for line_no, line in visible_lines(text):
            for match in LINK.finditer(line):
                target = match.group(1).strip()
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1]
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                checked += 1
                dest = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
                label = f"{path.relative_to(package)}:{line_no}: {target}"
                try:
                    dest.relative_to(package)
                except ValueError:
                    issues.append(f"Reference escapes standalone package: {label}")
                    continue
                if not dest.is_file():
                    issues.append(f"Missing local reference: {label}")
                    continue
                if dest in texts:
                    graph[path].add(dest)
                    if parsed.fragment and unquote(parsed.fragment) not in anchors(texts[dest]):
                        issues.append(f"Missing Markdown heading: {label}")
    reachable = set()
    pending = [entry]
    while pending:
        path = pending.pop()
        if path in reachable:
            continue
        reachable.add(path)
        pending.extend(graph.get(path, ()))
    for path in texts.keys() - reachable:
        issues.append(f"Markdown not discoverable from SKILL.md: {path.relative_to(package)}")
    return {"package": str(package), "markdown_files": len(files), "local_links": checked,
            "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", nargs="*", type=Path)
    args = parser.parse_args()
    results = [validate(path) for path in args.packages or DEFAULT_SKILLS]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 1 if any(result["issues"] for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
