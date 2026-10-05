"""Exercise maintenance boundaries using disposable, synthetic corpora only."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from check_knowledge_migration import check_migration


def sha(data):
    return hashlib.sha256(data).hexdigest()


class MigrationIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / 'repository'
        self.root.mkdir()
        self.manifest = {'schema_version': 1, 'source_roots': ['synthetic-original'], 'files': []}
        self.register = {'schema_version': 1, 'scope_documents': 0, 'documents': []}
        self.write('analysis/review.json', '{}\n')
        self.add_legacy('old-one')
        self.add_legacy('old-two')
        self.manifest['files'].append({
            'source_pack': 'synthetic-original', 'source_relative_path': '.DS_Store',
            'archive_path': 'knowledge-source/original/synthetic-original/.DS_Store',
            'sha256': '0' * 64, 'bytes': 0, 'current_path': None,
            'archive_policy': 'local_metadata_only',
        })

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        data = content.encode() if isinstance(content, str) else content
        target.write_bytes(data)
        return sha(data)

    def add_legacy(self, name):
        current = 'knowledge-source/current/frameworks/' + name + '.md'
        archive = 'knowledge-source/original/synthetic-original/' + name + '.md'
        content = '# ' + name + '\n\nOriginal method and its conditions.\n'
        digest = self.write(archive, content)
        self.write(current, content)
        self.manifest['files'].append({
            'source_pack': 'synthetic-original', 'source_relative_path': name + '.md',
            'archive_path': archive, 'sha256': digest,
            'bytes': len(content.encode()), 'current_path': current,
        })
        self.register['documents'].append({
            'path': current, 'source_pack': 'synthetic-original', 'original_sha256': digest,
            'review_status': 'full_text_reviewed_no_change', 'reviewed_sha256': digest,
            'use_status': 'reviewed_for_current_reference', 'review_evidence': 'analysis/review.json',
        })
        self.register['scope_documents'] += 1

    def add_supplement(self):
        self.manifest['schema_version'] = 2
        self.register['schema_version'] = 2
        self.supplement = 'knowledge-source/original/supplement/manual.md'
        content = ''.join('## Method ' + str(i) + '\nCondition and exception.\n' for i in range(1, 5))
        digest = self.write(self.supplement, content)
        self.derived = ['knowledge-source/current/frameworks/new-' + str(i) + '.md' for i in range(1, 5)]
        self.manifest['files'].append({
            'source_pack': 'supplement', 'source_relative_path': 'manual.md',
            'archive_path': self.supplement, 'sha256': digest, 'bytes': len(content.encode()),
            'current_path': None, 'derived_current_paths': self.derived.copy(),
        })
        for i, path in enumerate(self.derived):
            current_hash = self.write(path, '# New method ' + str(i + 1) + '\nComplete revised method.\n')
            self.register['documents'].append({
                'path': path, 'origin_kind': 'research_supplement',
                'review_status': 'full_text_reviewed_with_changes', 'reviewed_sha256': current_hash,
                'review_evidence': 'analysis/review.json', 'source_references': [{
                    'archive_path': self.supplement, 'sha256': digest,
                    'start_line': i * 2 + 1, 'end_line': i * 2 + 2,
                    'section': 'Method ' + str(i + 1), 'purpose': 'Adopt method and conditions.',
                }],
            })
            self.register['scope_documents'] += 1

    def add_image(self, current_doc, name='diagram.png'):
        archive = 'knowledge-source/original/synthetic-original/' + name
        current = 'knowledge-source/current/diagrams/' + name
        data = b'synthetic image identity'
        digest = self.write(archive, data)
        self.write(current, data)
        self.manifest['files'].append({
            'source_pack': 'synthetic-original', 'source_relative_path': name,
            'archive_path': archive, 'sha256': digest, 'bytes': len(data), 'current_path': current,
        })
        target = self.root / current_doc
        target.write_text(target.read_text() + '\n![Example](../diagrams/' + name + ')\n')
        for row in self.register['documents']:
            if row['path'] == current_doc:
                row['reviewed_sha256'] = sha(target.read_bytes())
        return current

    def run_check(self):
        self.write('knowledge-source/input-manifest.json', json.dumps(self.manifest))
        self.write('knowledge-source/review-register.json', json.dumps(self.register))
        return check_migration(self.root)

    def assert_passes(self):
        report = self.run_check()
        self.assertEqual(report['file_integrity_check'], 'PASS', report['errors'])
        return report

    def assert_fails(self, expected_error):
        report = self.run_check()
        self.assertEqual(report['file_integrity_check'], 'FAIL', report)
        self.assertTrue(any(expected_error in error for error in report['errors']), report['errors'])
        return report

    def test_schema1_246_documents_remain_supported(self):
        for i in range(244):
            self.add_legacy('legacy-' + str(i))
        report = self.assert_passes()
        self.assertEqual(report['current_documents'], 246)
        self.assertEqual(report['excluded_local_metadata_files'], 1)

    def test_schema1_uses_declared_scope_not_a_fixed_count(self):
        self.assertEqual(self.assert_passes()['current_documents'], 2)

    def test_one_source_four_derived_documents_and_all_images(self):
        self.add_supplement()
        self.add_image(self.register['documents'][0]['path'])
        self.add_image(self.derived[0], 'new-diagram.png')
        report = self.assert_passes()
        self.assertEqual(report['current_documents'], 6)
        self.assertEqual(report['local_image_references'], 2)

    def test_deleting_new_file_register_row_and_reducing_scope_is_detected(self):
        self.add_supplement()
        (self.root / self.derived[0]).unlink()
        self.register['documents'] = [r for r in self.register['documents'] if r['path'] != self.derived[0]]
        self.register['scope_documents'] -= 1
        report = self.assert_fails('Current document scope differs')
        self.assertTrue(any('Review register does not cover' in error for error in report['errors']))

    def test_deleting_old_file_register_row_and_reducing_scope_is_detected(self):
        row = self.register['documents'].pop(0)
        (self.root / row['path']).unlink()
        self.register['scope_documents'] -= 1
        self.assert_fails('Current document scope differs')

    def test_missing_old_or_new_document_is_detected(self):
        self.add_supplement()
        for path in (self.register['documents'][0]['path'], self.derived[0]):
            with self.subTest(path=path):
                target = self.root / path
                content = target.read_bytes()
                target.unlink()
                self.assert_fails('Missing current file: ' + path)
                target.write_bytes(content)

    def test_missing_register_row_is_detected(self):
        self.add_supplement()
        self.register['documents'].pop()
        self.assert_fails('Review register does not cover')

    def test_extra_unregistered_document_is_detected(self):
        self.write('knowledge-source/current/unregistered.md', '# Unregistered\n')
        self.assert_fails('Current document scope differs')

    def test_duplicate_register_path_is_detected(self):
        self.register['documents'].append(copy.deepcopy(self.register['documents'][0]))
        self.assert_fails('duplicate or invalid paths')

    def test_duplicate_derived_declaration_is_detected(self):
        self.add_supplement()
        self.manifest['files'][-1]['derived_current_paths'].append(self.derived[0])
        self.assert_fails('Duplicate current declaration')

    def test_derived_declaration_cannot_alias_old_mapping(self):
        self.add_supplement()
        self.manifest['files'][-1]['derived_current_paths'].append(self.register['documents'][0]['path'])
        self.assert_fails('Duplicate current declaration')

    def test_derived_path_must_stay_in_current_and_be_canonical_markdown(self):
        self.add_supplement()
        declared = self.manifest['files'][-1]['derived_current_paths']
        for path, message in [
            ('knowledge-source/current/../outside.md', 'Unsafe current path'),
            ('/tmp/outside.md', 'Unsafe current path'),
            ('analysis/outside.md', 'Out-of-scope current path'),
            ('knowledge-source/current//new.md', 'Unsafe current path'),
            ('knowledge-source/current/new.txt', 'Derived path must be Markdown'),
        ]:
            with self.subTest(path=path):
                declared[0] = path
                self.assert_fails(message)
        declared[0] = self.derived[0]

    def test_symlink_cannot_escape_current_directory(self):
        self.add_supplement()
        outside = Path(self.temporary.name) / 'outside.md'
        outside.write_text('# Outside\n')
        target = self.root / self.derived[0]
        target.unlink()
        target.symlink_to(outside)
        self.assert_fails('Out-of-scope current path')

    def test_derived_declarations_require_schema2(self):
        self.add_supplement()
        self.manifest['schema_version'] = 1
        self.assert_fails('Derived declarations require manifest schema 2')

    def test_derived_document_requires_its_declaring_source_reference(self):
        self.add_supplement()
        self.register['documents'][-1]['source_references'] = []
        self.assert_fails('Missing declaring source reference')

    def test_reference_to_another_valid_source_does_not_replace_declaring_source(self):
        self.add_supplement()
        reference = self.register['documents'][-1]['source_references'][0]
        original = self.manifest['files'][0]
        reference.update(archive_path=original['archive_path'], sha256=original['sha256'],
                         start_line=1, end_line=3, section='old-one')
        self.assert_fails('Missing declaring source reference')

    def test_old_document_can_reference_supplement_without_losing_original_identity(self):
        self.add_supplement()
        self.register['documents'][0]['source_references'] = copy.deepcopy(self.register['documents'][-1]['source_references'])
        self.assert_passes()
        self.register['documents'][0]['original_sha256'] = '0' * 64
        self.assert_fails('Changed original source identity')

    def test_reference_hash_must_match_archive_and_manifest(self):
        self.add_supplement()
        self.register['documents'][-1]['source_references'][0]['sha256'] = '0' * 64
        self.assert_fails('Source reference hash mismatch')

    def test_reference_archive_must_be_in_manifest(self):
        self.add_supplement()
        reference = self.register['documents'][-1]['source_references'][0]
        path = 'knowledge-source/original/not-declared.md'
        reference['sha256'] = self.write(path, '## Method 4\nCondition\n')
        reference['archive_path'] = path
        self.assert_fails('Unknown or unavailable reference archive')

    def test_reference_range_section_and_purpose_are_checked(self):
        self.add_supplement()
        reference = self.register['documents'][-1]['source_references'][0]
        original = copy.deepcopy(reference)
        for updates, error in [
            ({'start_line': 0}, 'Invalid source reference line range'),
            ({'end_line': 9}, 'Invalid source reference line range'),
            ({'start_line': True}, 'Invalid source reference line range'),
            ({'start_line': 8, 'end_line': 7}, 'Invalid source reference line range'),
            ({'section': 'Method 1'}, 'Source reference section not found'),
            ({'section': ''}, 'Missing source reference section'),
            ({'purpose': '  '}, 'Missing source reference purpose'),
        ]:
            with self.subTest(updates=updates):
                reference.clear()
                reference.update(original)
                reference.update(updates)
                self.assert_fails(error)
        reference.clear()
        reference.update(original, section='## Method 4')
        self.assert_passes()

    def test_required_original_cannot_be_missing_or_changed(self):
        archive = self.root / self.manifest['files'][0]['archive_path']
        archive.unlink()
        self.assert_fails('Archive mismatch')
        archive.write_text('# Changed original\n')
        self.assert_fails('Archive mismatch')

    def test_archive_path_cannot_escape_original_directory(self):
        self.manifest['files'][0]['archive_path'] = 'analysis/review.json'
        self.assert_fails('Out-of-scope archive path')

    def test_duplicate_archive_path_is_detected(self):
        self.manifest['files'].append(copy.deepcopy(self.manifest['files'][0]))
        self.assert_fails('Duplicate archive path')

    def test_metadata_exception_cannot_hide_a_source_or_derived_document(self):
        self.manifest['files'][0]['archive_policy'] = 'local_metadata_only'
        self.assert_fails('Invalid local metadata exclusion')
        self.manifest['files'][0].pop('archive_policy')
        self.manifest['schema_version'] = 2
        self.manifest['files'][-1]['derived_current_paths'] = [self.register['documents'][0]['path']]
        self.assert_fails('Invalid local metadata exclusion')

    def test_stale_review_hash_and_missing_review_evidence_are_detected(self):
        self.register['documents'][0]['reviewed_sha256'] = '0' * 64
        self.assert_fails('Stale review hash')
        (self.root / 'analysis/review.json').unlink()
        self.assert_fails('Missing review evidence')

    def test_review_evidence_cannot_escape_repository(self):
        self.register['documents'][0]['review_evidence'] = '../evidence.json'
        self.assert_fails('Unsafe review evidence path')

    def test_broken_image_in_new_document_is_detected(self):
        self.add_supplement()
        image = self.add_image(self.derived[0])
        (self.root / image).unlink()
        self.assert_fails('Broken image: ' + self.derived[0])

    def test_changed_original_image_is_detected(self):
        image = self.add_image(self.register['documents'][0]['path'])
        self.write(image, b'changed current image')
        self.assert_fails('Changed source image')

    def test_scope_count_must_match_declared_outputs(self):
        self.register['scope_documents'] -= 1
        self.assert_fails('scope_documents differs')

    def test_pending_review_is_reported_without_claiming_review_completion(self):
        row = self.register['documents'][0]
        row['review_status'] = 'pending_full_text_review'
        row.pop('reviewed_sha256')
        row.pop('review_evidence')
        report = self.assert_passes()
        self.assertEqual(report['review_states']['pending_full_text_review'], 1)


if __name__ == '__main__':
    unittest.main()
