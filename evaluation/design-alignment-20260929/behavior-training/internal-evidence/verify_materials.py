"""Bounded mechanical checks and hashes for this synthetic course; no quality score."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "internal-evidence"

def read(name):
    return (ROOT / name).read_text(encoding="utf-8")

guide = read("01-讲师教案.md")
key = read("04-讲师答案与评价记录.md")
source_paths = {
    "A": "02-学员包A-演示跟做与工具卡.md",
    "B": "03-学员包B-独立练习.md",
    "F": "05-学员包F-替换独立练习.md",
}
sources = {group: read(path) for group, path in source_paths.items()}
source_ids = {
    group: set(re.findall(r"^\| (" + group + r"\d{2}) \|", body, re.M))
    for group, body in sources.items()
}
case_ids = {
    group: sorted(set(re.findall(r"^\| " + group + r"\d{2} \| ([CEH]\d{3}) \|", body, re.M)))
    for group, body in sources.items()
}
known_ids = set().union(*source_ids.values())
references = set(re.findall(r"(?<![A-Z0-9])([ABF]\d{2})", key))
missing_refs = sorted(references - known_ids)
spans = [(int(a), int(b)) for a, b in re.findall(r"^\| (\d+)—(\d+) \|", guide, re.M)]
durations = [b - a for a, b in spans]
timeline_contiguous = bool(spans) and spans[0][0] == 0 and all(
    spans[i][1] == spans[i + 1][0] for i in range(len(spans) - 1)
)

sections = {
    "讲师展示/演示A.md": key.split("## A：演示合格示例\n", 1)[1].split("## A：跟做纠错参考", 1)[0].strip(),
    "讲师展示/评价B-收齐原答后展示.md": key.split("## B：独立题合格示例｜收齐 B 原答后才展示\n", 1)[1].split("\n---\n\n## F：", 1)[0].strip(),
    "讲师展示/评价F-收齐原答后展示.md": key.split("## F：替换独立题合格示例｜仅在使用 F 且收齐后展示\n", 1)[1].split("## 讲师现场记录", 1)[0].strip(),
}
section_match = {name: read(name).endswith(body + "\n") for name, body in sections.items()}
a_display_ids = set(re.findall(r"(?<![A-Z0-9])([CEH]\d{3})", read("讲师展示/演示A.md")))
independent_ids = set(case_ids["B"]) | set(case_ids["F"])
facts = {
    "time_spans_minutes": spans,
    "durations_minutes": durations,
    "sum_minutes": sum(durations),
    "timeline_contiguous": timeline_contiguous,
    "source_line_ids": {k: sorted(v) for k, v in source_ids.items()},
    "unique_case_ids_by_group": case_ids,
    "missing_answer_source_ids": missing_refs,
    "display_extract_matches_master": section_match,
    "independent_case_ids_present_in_A_display": sorted(a_display_ids & independent_ids),
    "learner_B_answer_blocks": sources["B"].count("### 工单："),
    "learner_F_answer_blocks": sources["F"].count("### 工单："),
}
conditions = {
    "duration_arithmetic": timeline_contiguous and sum(durations) == 45 and spans[-1][1] == 45,
    "answer_source_ids_exist": not missing_refs,
    "four_unique_cases_each": all(len(v) == 4 for v in case_ids.values()),
    "independent_case_ids_differ_from_demo": not (set(case_ids["A"]) & independent_ids),
    "displays_match_master": all(section_match.values()),
    "A_display_has_no_independent_case_ids": not (a_display_ids & independent_ids),
    "four_blank_answer_blocks_each": facts["learner_B_answer_blocks"] == facts["learner_F_answer_blocks"] == 4,
}
report = {
    "executed_at_utc": datetime.now(timezone.utc).isoformat(),
    "command": "python3 /Users/code/zhishiku2.0/evaluation/design-alignment-20260929/behavior-training/internal-evidence/verify_materials.py",
    "kind": "mechanical consistency checks only; no self-rating or classroom outcome",
    "facts": facts,
    "checks": conditions,
    "not_performed": ["real classroom", "student assessment", "equipment or AI-account trial", "print-layout verification", "independent review"],
}
(EVIDENCE / "checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

artifacts = []
for path in sorted(ROOT.rglob("*.md")):
    if EVIDENCE in path.parents:
        continue
    raw = path.read_bytes()
    artifacts.append({"path": str(path.relative_to(ROOT)), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
manifest = EVIDENCE / "artifact-sha256.json"
manifest.write_text(json.dumps({"root": str(ROOT), "artifacts": artifacts}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"facts": facts, "checks": conditions, "artifact_count": len(artifacts), "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()}, ensure_ascii=False, indent=2))
raise SystemExit(0 if all(conditions.values()) else 1)
