"""Generate a temporary whole-library catalog from fields already in each article.

No hand-written entries: title, 分类, 定位/工作定位 and 常见任务或说法 are copied
from the article head; articles without 定位 contribute their first body paragraph.
Output is a test input only (not a maintained guide).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CURRENT = ROOT / "knowledge-source/current"
OUT_DIR = ROOT / ".runtime/field-tests-20261007"
FOLDERS = ["场景正文", "框架正文", "培训与专业详解"]
FIELD = r"^\s*(?:\*\*)?{name}(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*(.+?)\s*$"


def field(text, name):
    m = re.search(FIELD.format(name=name), text, re.M)
    return m.group(1).strip().rstrip("。") if m else ""


def first_paragraph(text):
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block or block.startswith(("#", "|", "<", "!")):
            continue
        if re.match(r"^(\*\*)?(常见任务或说法|分类|定位|工作定位|范围)", block):
            continue
        return re.sub(r"\s+", " ", block)[:90]
    return ""


def main():
    entries = []
    for folder in FOLDERS:
        for path in sorted((CURRENT / folder).glob("*.md")):
            text = path.read_text(encoding="utf-8")
            head = "\n".join(text.splitlines()[:25])
            entries.append({
                "folder": folder,
                "title": path.stem,
                "category": field(head, "分类"),
                "position": field(head, "(?:工作)?定位"),
                "phrases": field(head, "常见任务或说法"),
                "lead": "" if field(head, "(?:工作)?定位") else first_paragraph(text),
            })
    lines = ["# 全库目录（测试用，程序从各篇开头字段生成）", ""]
    for folder in FOLDERS:
        lines += [f"## {folder}", ""]
        group = [e for e in entries if e["folder"] == folder]
        if folder == "场景正文":
            group.sort(key=lambda e: (e["category"], e["title"]))
        last = None
        for e in group:
            if folder == "场景正文" and e["category"] != last:
                lines += ["", f"### {e['category'] or '未分类'}"]
                last = e["category"]
            parts = [e["title"]]
            if e["position"]:
                parts.append("定位：" + e["position"])
            if e["lead"]:
                parts.append("要点：" + e["lead"])
            if e["phrases"]:
                parts.append("常见说法：" + e["phrases"])
            lines.append("- " + "｜".join(parts))
        lines.append("")
    catalog = "\n".join(lines)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "catalog.md").write_text(catalog, encoding="utf-8")
    (OUT_DIR / "catalog-entries.json").write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
    summary = {
        "entries": len(entries),
        "with_position": sum(bool(e["position"]) for e in entries),
        "with_phrases": sum(bool(e["phrases"]) for e in entries),
        "with_lead_only": sum(bool(e["lead"]) for e in entries),
        "catalog_chars": len(catalog),
        "catalog_sha256": hashlib.sha256(catalog.encode()).hexdigest(),
    }
    json.dump(summary, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
