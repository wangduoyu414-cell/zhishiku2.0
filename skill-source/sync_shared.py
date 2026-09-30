#!/usr/bin/env python3
"""Copy the one maintained set of common references into standalone skills."""

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "skill-source" / "shared"
SKILLS = ("enterprise-ai-service-advisor", "enterprise-ai-content-dialogue")
FILES = (
    "enterprise-ai-work-contract.md",
    "enterprise-ai-knowledge-access.md",
    "enterprise-ai-work-records.md",
    "enterprise-ai-live-dialogue.md",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require_local_path(path):
    """Do not follow a package symlink into an unrelated write target."""
    for candidate in (path, *path.parents):
        if candidate == ROOT:
            break
        if candidate.is_symlink():
            raise ValueError(f"Symlink is outside this copy contract: {candidate}")
    path.resolve().relative_to(ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="refresh packaged copies")
    mode.add_argument("--check", action="store_true", help="compare only (default)")
    args = parser.parse_args()

    source_data = {}
    for name in FILES:
        source = SOURCE / name
        require_local_path(source)
        source_data[name] = source.read_bytes()

    checked = []
    mismatches = []
    changed = []
    for skill in SKILLS:
        package = ROOT / ".agents" / "skills" / skill
        if not (package / "SKILL.md").is_file():
            raise ValueError(f"Missing skill entrypoint: {package}")
        for name, expected in source_data.items():
            target = package / "references" / "shared" / name
            require_local_path(target)
            actual = target.read_bytes() if target.is_file() else None
            if actual != expected and args.write:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
                actual = target.read_bytes()
                changed.append(str(target.relative_to(ROOT)))
            if actual != expected:
                mismatches.append(str(target.relative_to(ROOT)))
            checked.append({"path": str(target.relative_to(ROOT)), "source_sha256": digest(expected)})

    print(json.dumps({"mode": "write" if args.write else "check", "checked": len(checked),
                      "changed": changed, "mismatches": mismatches,
                      "source_sha256": {name: digest(data) for name, data in source_data.items()}},
                     ensure_ascii=False, indent=2))
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
