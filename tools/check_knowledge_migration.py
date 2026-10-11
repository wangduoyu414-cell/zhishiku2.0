#!/usr/bin/env python3
"""Check sources, review evidence and derived navigation; no semantic claims."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

from build_knowledge_catalog import collect, render

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_path(root, value, directory, label, errors):
    """Accept one canonical repository path, including its resolved boundary."""
    if not isinstance(value, str) or not value or '\\' in value:
        errors.append('Invalid ' + label + ': ' + str(value))
        return None
    relative = PurePosixPath(value)
    if relative.is_absolute() or '..' in relative.parts or relative.as_posix() != value:
        errors.append('Unsafe ' + label + ': ' + value)
        return None
    target = root / value
    try:
        relative.relative_to(directory)
        target.resolve().relative_to(root / directory)
    except (ValueError, OSError, RuntimeError):
        errors.append('Out-of-scope ' + label + ': ' + value)
        return None
    return target


def heading_text(line):
    match = re.match(r'^ {0,3}#{1,6}\s+(.+?)\s*$', line)
    if match:
        return re.sub(r'\s+#+$', '', match.group(1)).strip()
    return None


def check_migration(root=ROOT):
    """Return an integrity report; root permits isolated fixture checks."""
    root = Path(root).resolve()
    base = root / 'knowledge-source'
    errors = []
    image_refs = 0
    local_metadata = 0
    manifest_files = []
    rows = []
    actual_docs = set()

    def report():
        return {
            'file_integrity_check': 'PASS' if not errors else 'FAIL',
            'manifest_files': len(manifest_files),
            'archived_files': len(manifest_files) - local_metadata,
            'excluded_local_metadata_files': local_metadata,
            'current_documents': len(actual_docs),
            'local_image_references': image_refs,
            'review_states': dict(Counter(str(r.get('review_status', 'missing'))
                                          for r in rows if isinstance(r, dict))),
            'limitations': 'Integrity and review-reference consistency only; does not prove semantic completeness, professional approval or retrieval effectiveness.',
            'errors': errors,
        }

    try:
        manifest = json.loads((base / 'input-manifest.json').read_text())
        register = json.loads((base / 'review-register.json').read_text())
    except (OSError, ValueError) as error:
        errors.append('Cannot read maintenance JSON: ' + type(error).__name__)
        return report()
    if not isinstance(manifest, dict) or not isinstance(register, dict):
        errors.append('Maintenance JSON must contain objects')
        return report()
    for name, document in [('Input manifest', manifest), ('Review register', register)]:
        if type(document.get('schema_version')) is not int or document['schema_version'] not in (1, 2):
            errors.append('Unsupported schema version: ' + name)
    manifest_files = manifest.get('files', [])
    rows = register.get('documents', [])
    if not isinstance(manifest_files, list) or not isinstance(rows, list):
        errors.append('Manifest files and review documents must be arrays')
        manifest_files = manifest_files if isinstance(manifest_files, list) else []
        rows = rows if isinstance(rows, list) else []
        return report()

    expected_docs = set()
    archives = {}
    legacy_sources = {}
    derived_sources = {}
    for row in manifest_files:
        if not isinstance(row, dict):
            errors.append('Invalid manifest entry')
            continue
        archive_name = row.get('archive_path')
        archive = checked_path(root, archive_name, 'knowledge-source/original', 'archive path', errors)
        if archive is None:
            continue
        if archive_name in archives:
            errors.append('Duplicate archive path: ' + archive_name)
        archives[archive_name] = row
        if 'current_path' not in row:
            errors.append('Missing current_path: ' + archive_name)
        current = row.get('current_path')
        derived = row.get('derived_current_paths', [])
        if not isinstance(derived, list):
            errors.append('derived_current_paths must be an array: ' + archive_name)
            derived = []
        if 'derived_current_paths' in row and manifest.get('schema_version') != 2:
            errors.append('Derived declarations require manifest schema 2: ' + archive_name)
        policy = row.get('archive_policy', 'required')
        if policy == 'local_metadata_only':
            # A Finder directory view is inventoried locally but is not a source
            # document. Only this explicit, unmapped metadata type may be absent.
            if (row.get('source_relative_path') == '.DS_Store'
                    and archive.name == '.DS_Store' and current is None and not derived):
                local_metadata += 1
                continue
            errors.append('Invalid local metadata exclusion: ' + archive_name)
        elif policy != 'required':
            errors.append('Unknown archive policy: ' + archive_name)
        if not archive.is_file() or digest(archive) != row.get('sha256'):
            errors.append('Archive mismatch: ' + archive_name)
        declarations = [(current, False)] if current is not None else []
        declarations.extend((path, True) for path in derived)
        for path, is_derived in declarations:
            target = checked_path(root, path, 'knowledge-source/current', 'current path', errors)
            if target is None:
                continue
            if is_derived and target.suffix != '.md':
                errors.append('Derived path must be Markdown: ' + path)
                continue
            if not target.is_file():
                errors.append('Missing current file: ' + path)
            if target.suffix == '.md':
                if path in expected_docs:
                    errors.append('Duplicate current declaration: ' + path)
                expected_docs.add(path)
                if is_derived:
                    derived_sources[path] = archive_name
                else:
                    legacy_sources[path] = row
            elif target.is_file() and digest(target) != row.get('sha256'):
                errors.append('Changed source image: ' + path)

    actual_docs = {p.relative_to(root).as_posix() for p in (base / 'current').rglob('*.md')}
    if actual_docs != expected_docs:
        errors.append('Current document scope differs from input manifest')
    for path in sorted(actual_docs):
        target = checked_path(root, path, 'knowledge-source/current', 'current path', errors)
        if target is None or not target.is_file():
            continue
        for link in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', target.read_text()):
            if re.match(r'https?://', link):
                continue
            image_refs += 1
            if not (target.parent / link).resolve().is_file():
                errors.append('Broken image: ' + path + ': ' + link)

    register_paths = [r.get('path') for r in rows if isinstance(r, dict)]
    if any(not isinstance(path, str) for path in register_paths) or len(register_paths) != len(rows):
        errors.append('Invalid review register entry or path')
    registered_docs = {path for path in register_paths if isinstance(path, str)}
    if len(registered_docs) != len(rows):
        errors.append('Review register contains duplicate or invalid paths')
    if registered_docs != expected_docs:
        errors.append('Review register does not cover exactly the input scope')
    if type(register.get('scope_documents')) is not int or register['scope_documents'] != len(expected_docs):
        errors.append('Review scope_documents differs from the expected document count')

    for row in rows:
        if not isinstance(row, dict):
            continue
        path = row.get('path')
        target = checked_path(root, path, 'knowledge-source/current', 'review path', errors)
        if target is None:
            continue
        if path in legacy_sources:
            source = legacy_sources[path]
            if (row.get('original_sha256') != source.get('sha256')
                    or row.get('source_pack') != source.get('source_pack')):
                errors.append('Changed original source identity: ' + path)
        references = row.get('source_references', [])
        if not isinstance(references, list):
            errors.append('source_references must be an array: ' + path)
            references = []
        referenced_archives = set()
        for reference in references:
            if not isinstance(reference, dict):
                errors.append('Invalid source reference: ' + path)
                continue
            archive_name = reference.get('archive_path')
            archive = checked_path(root, archive_name, 'knowledge-source/original', 'reference archive path', errors)
            source = archives.get(archive_name) if isinstance(archive_name, str) else None
            if (archive is None or source is None or source.get('archive_policy', 'required') != 'required'
                    or not archive.is_file()):
                errors.append('Unknown or unavailable reference archive: ' + path)
                continue
            referenced_archives.add(archive_name)
            if reference.get('sha256') != source.get('sha256') or digest(archive) != reference.get('sha256'):
                errors.append('Source reference hash mismatch: ' + path)
            try:
                lines = archive.read_text().splitlines()
            except (OSError, UnicodeError):
                errors.append('Reference archive is not readable text: ' + path)
                continue
            start, end = reference.get('start_line'), reference.get('end_line')
            valid_range = type(start) is int and type(end) is int and 1 <= start <= end <= len(lines)
            if not valid_range:
                errors.append('Invalid source reference line range: ' + path)
            section = reference.get('section')
            if not isinstance(section, str) or not section.strip():
                errors.append('Missing source reference section: ' + path)
            elif valid_range:
                wanted = heading_text(section) or section.strip()
                if wanted not in {heading_text(line) for line in lines[start - 1:end]}:
                    errors.append('Source reference section not found in line range: ' + path)
            if not isinstance(reference.get('purpose'), str) or not reference['purpose'].strip():
                errors.append('Missing source reference purpose: ' + path)
        if path in derived_sources and derived_sources[path] not in referenced_archives:
            errors.append('Missing declaring source reference: ' + path)
        if row.get('review_status') == 'pending_full_text_review':
            continue
        if not row.get('review_status'):
            errors.append('Missing review status: ' + path)
        if not target.is_file() or digest(target) != row.get('reviewed_sha256'):
            errors.append('Stale review hash: ' + path)
        evidence = checked_path(root, row.get('review_evidence'), '.', 'review evidence path', errors)
        if evidence is None or not evidence.is_file():
            errors.append('Missing review evidence: ' + path)
    return report()


def check_maintenance(root=ROOT):
    """Check source integrity and the derived catalog without writing either."""
    root = Path(root).resolve()
    result = check_migration(root)
    catalog_errors = []
    catalog_entries = None
    target = checked_path(root, 'knowledge-source/guides/全库目录.md',
                          'knowledge-source/guides', 'catalog path', catalog_errors)
    try:
        entries = collect(root)
        catalog_entries = len(entries)
        expected = render(entries)
        if target is not None:
            if not target.is_file():
                catalog_errors.append('Missing knowledge catalog; run python3 tools/build_knowledge_catalog.py --write after source review')
            elif target.read_text(encoding='utf-8') != expected:
                catalog_errors.append('Stale knowledge catalog; run python3 tools/build_knowledge_catalog.py --write after source review')
    except (OSError, ValueError, KeyError, TypeError) as error:
        catalog_errors.append('Cannot verify knowledge catalog: ' + str(error))
    result['catalog_check'] = {
        'status': 'FAIL' if catalog_errors else 'PASS',
        'entries': catalog_entries,
        'errors': catalog_errors,
    }
    result['maintenance_check'] = ('PASS' if result['file_integrity_check'] == 'PASS'
                                    and not catalog_errors else 'FAIL')
    return result


def main():
    report = check_maintenance()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report['maintenance_check'] != 'PASS')


if __name__ == '__main__':
    sys.exit(main())
