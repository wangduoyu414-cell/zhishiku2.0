#!/usr/bin/env python3
"""Check preserved inputs, current assets and review evidence; no semantic claims."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'knowledge-source'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = json.loads((BASE / 'input-manifest.json').read_text())
    register = json.loads((BASE / 'review-register.json').read_text())
    errors = []
    image_refs = 0
    local_metadata = 0
    expected_docs = set()
    for row in manifest['files']:
        archive = ROOT / row['archive_path']
        policy = row.get('archive_policy', 'required')
        if policy == 'local_metadata_only':
            # A Finder directory view is inventoried locally but is not a source
            # document. Only this explicit, unmapped metadata type may be absent.
            if (row['source_relative_path'] == '.DS_Store'
                    and archive.name == '.DS_Store' and row['current_path'] is None):
                local_metadata += 1
                continue
            errors.append('Invalid local metadata exclusion: ' + row['archive_path'])
        elif policy != 'required':
            errors.append('Unknown archive policy: ' + row['archive_path'])
        if not archive.is_file() or digest(archive) != row['sha256']:
            errors.append('Archive mismatch: ' + row['archive_path'])
        current = row['current_path']
        if not current:
            continue
        target = ROOT / current
        if not target.is_file():
            errors.append('Missing current file: ' + current)
            continue
        if target.suffix == '.md':
            expected_docs.add(current)
            for link in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', target.read_text()):
                if re.match(r'https?://', link):
                    continue
                image_refs += 1
                if not (target.parent / link).resolve().is_file():
                    errors.append('Broken image: ' + current + ': ' + link)
        elif digest(target) != row['sha256']:
            errors.append('Changed source image: ' + current)
    actual_docs = {p.relative_to(ROOT).as_posix() for p in (BASE / 'current').rglob('*.md')}
    if actual_docs != expected_docs or len(actual_docs) != 246:
        errors.append('Current 246-document scope differs from input manifest')
    rows = register['documents']
    if len(rows) != 246 or {r['path'] for r in rows} != expected_docs:
        errors.append('Review register does not cover exactly the input scope')
    for row in rows:
        if row['review_status'] == 'pending_full_text_review':
            continue
        target = ROOT / row['path']
        if not target.is_file() or digest(target) != row['reviewed_sha256']:
            errors.append('Stale review hash: ' + row['path'])
        if not row.get('review_evidence') or not (ROOT / row['review_evidence']).is_file():
            errors.append('Missing review evidence: ' + row['path'])
    print(json.dumps({
        'file_integrity_check': 'PASS' if not errors else 'FAIL',
        'manifest_files': len(manifest['files']),
        'archived_files': len(manifest['files']) - local_metadata,
        'excluded_local_metadata_files': local_metadata,
        'current_documents': len(actual_docs),
        'local_image_references': image_refs,
        'review_states': dict(Counter(r['review_status'] for r in rows)),
        'limitations': 'Integrity and review-reference consistency only; does not prove semantic completeness, professional approval or retrieval effectiveness.',
        'errors': errors,
    }, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
