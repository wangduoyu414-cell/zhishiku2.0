"""Build the article digests and section list used by the agent-side tests.

digests: per article, the opening fields plus its H2/H3 headings, so a fresh
model can write likely customer phrasings without seeing any test question.
sections: every H2/H3 section with its heading path and opening text, used to
assemble topic-page candidates.
"""
import json
import re
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CURRENT, PRIVATE  # noqa: E402

FIELD = re.compile(r"^\*{0,2}(分类|定位|范围|常见任务或说法|常见说法|适用范围)[：:]\*{0,2}\s*(.+)$")


def parse(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    fields, heads = {}, []
    for line in lines[:40]:
        m = FIELD.match(line.strip())
        if m and m.group(1) not in fields:
            fields[m.group(1)] = m.group(2).strip()[:220]
    sections, path_h2, path_h3, buf, start = [], "", "", [], None

    def flush():
        if start is not None:
            body = re.sub(r"\s+", " ", " ".join(buf)).strip()
            sections.append({"article": path.stem, "kind": path.parent.name,
                             "heading": start, "text": body[:600], "chars": len(body)})

    for line in lines:
        m = re.match(r"^(#{2,3}) (.+)$", line)
        if m:
            flush()
            buf = []
            if m.group(1) == "##":
                path_h2, path_h3 = m.group(2).strip(), ""
                start = path_h2
            else:
                path_h3 = m.group(2).strip()
                start = f"{path_h2} > {path_h3}" if path_h2 else path_h3
            heads.append(start)
        elif start is not None:
            buf.append(line)
    flush()
    return fields, heads, sections


def main():
    digests, all_sections = [], []
    for p in sorted(CURRENT.glob("*/*.md")):
        fields, heads, sections = parse(p)
        digests.append({"title": p.stem, "kind": p.parent.name, "fields": fields,
                        "headings": [h for h in heads if " > " not in h][:40]})
        all_sections.extend(sections)
    (PRIVATE / "digests.json").write_text(json.dumps(digests, ensure_ascii=False, indent=1))
    (PRIVATE / "sections.json").write_text(json.dumps(all_sections, ensure_ascii=False))
    print(len(digests), "digests;", len(all_sections), "sections;",
          sum(len(json.dumps(d, ensure_ascii=False)) for d in digests), "digest chars")


if __name__ == "__main__":
    main()
