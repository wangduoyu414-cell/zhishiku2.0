import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote
from build_knowledge_catalog import collect, render, first_paragraph
from check_knowledge_migration import check_maintenance

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.documents = []
        self.manifest = {'schema_version': 1, 'files': []}
        (self.root/'review.json').write_text('{}')
        for folder, content in [('场景正文', '# 同名\n\n**定位：** 核对差异\n常见任务或说法：账对不上\n'),
                                ('框架正文', '# 同名\n\n'+'框架正文内容'*30)]:
            path = self.root/'knowledge-source/current'/folder/'同名.md'
            path.parent.mkdir(parents=True)
            path.write_text(content)
            relative = path.relative_to(self.root).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            archive = self.root/'knowledge-source/original/synthetic'/folder/'同名.md'
            archive.parent.mkdir(parents=True)
            archive.write_bytes(path.read_bytes())
            self.manifest['files'].append({
                'source_pack': 'synthetic', 'source_relative_path': folder+'/同名.md',
                'archive_path': archive.relative_to(self.root).as_posix(),
                'sha256': digest, 'current_path': relative,
            })
            self.documents.append({'path':relative, 'reviewed_sha256':digest,
                                   'source_pack':'synthetic', 'original_sha256':digest,
                                   'review_status':'full_text_reviewed_no_change',
                                   'review_evidence':'review.json'})
        self.register = self.root/'knowledge-source/review-register.json'
        (self.root/'knowledge-source/input-manifest.json').write_text(json.dumps(self.manifest))
        self.catalog = self.root/'knowledge-source/guides/全库目录.md'
        self.save_register()

    def save_register(self):
        self.register.write_text(json.dumps({'schema_version':1,
                                            'scope_documents':len(self.documents),
                                            'documents':self.documents}))

    def save_catalog(self):
        self.catalog.parent.mkdir(parents=True, exist_ok=True)
        self.catalog.write_text(render(collect(self.root)), encoding='utf-8')

    def test_same_titles_keep_distinct_resolvable_sources(self):
        entries = collect(self.root)
        output = render(entries)
        links = re.findall(r'\[同名\]\(([^)]+)\)', output)
        self.assertEqual(len(links), 2)
        self.assertEqual(len(set(links)), 2)
        for link in links:
            self.assertTrue((self.root/'knowledge-source/guides'/unquote(link)).resolve().is_file())
        self.assertEqual(len([e for e in entries if e['position']]),1)
        self.assertTrue(entries[1]['lead'].endswith('…'))

    def test_unreviewed_content_change_rejected(self):
        (self.root/self.documents[0]['path']).write_text('改了内容')
        with self.assertRaises(ValueError): collect(self.root)

    def test_opening_scope_replaces_a_bold_heading_without_rewriting_source(self):
        path = self.root/self.documents[1]['path']
        source = ('# 同名\n\n## 文档说明\n\n**长期合作指引**\n\n'
                  '> 组织信任与合作\n\n**适用范围：**用于组织合作的定位与分工。\n\n'
                  '后续章节仍保留完整条件。\n')
        path.write_text(source)
        self.documents[1]['reviewed_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.save_register()
        entries = collect(self.root)
        self.assertEqual(entries[1]['lead'], '用于组织合作的定位与分工')
        self.assertIn('开头摘录：用于组织合作的定位与分工', render(entries))
        self.assertEqual(path.read_text(), source)

    def test_meaningful_opening_and_missing_scope_keep_existing_excerpt(self):
        for lead in ('先培训还是改流程？', '**本篇说明完整的工作方法。**', '**没有用途字段的小标题**'):
            with self.subTest(lead=lead):
                scope = '' if '没有用途字段' in lead else '\n\n适用范围：另外的适用条件。'
                self.assertEqual(first_paragraph('# 标题\n\n'+lead+scope), lead)

    def test_missing_and_duplicate_registration_rejected(self):
        original = list(self.documents)
        self.documents.pop(); self.save_register()
        with self.assertRaises(ValueError): collect(self.root)
        self.documents = original + [original[0]]; self.save_register()
        with self.assertRaises(ValueError): collect(self.root)

    def test_new_review_changes_catalog_identity_even_below_excerpt(self):
        before = render(collect(self.root))
        path = self.root/self.documents[1]['path']
        path.write_text(path.read_text()+'\n\n新的末尾条件')
        self.documents[1]['reviewed_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.save_register()
        self.assertNotEqual(before, render(collect(self.root)))

    def test_maintenance_requires_catalog_without_creating_it(self):
        result = check_maintenance(self.root)
        self.assertEqual(result['file_integrity_check'], 'PASS', result)
        self.assertEqual(result['maintenance_check'], 'FAIL')
        self.assertIn('Missing knowledge catalog', result['catalog_check']['errors'][0])
        self.assertFalse(self.catalog.exists())

    def test_maintenance_accepts_current_catalog(self):
        self.save_catalog()
        result = check_maintenance(self.root)
        self.assertEqual(result['maintenance_check'], 'PASS', result)
        self.assertEqual(result['catalog_check']['entries'], 2)

    def test_maintenance_cli_exit_status_includes_catalog_failure(self):
        tool_dir = self.root/'tools'
        tool_dir.mkdir()
        for name in ('check_knowledge_migration.py', 'build_knowledge_catalog.py'):
            shutil.copyfile(Path(__file__).with_name(name), tool_dir/name)
        command = [sys.executable, str(tool_dir/'check_knowledge_migration.py')]
        failed = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(failed.returncode, 1, failed.stderr)
        self.assertEqual(json.loads(failed.stdout)['file_integrity_check'], 'PASS')
        self.assertFalse(self.catalog.exists())
        self.save_catalog()
        passed = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(passed.returncode, 0, passed.stderr)
        self.assertEqual(json.loads(passed.stdout)['maintenance_check'], 'PASS')

    def test_maintenance_rejects_stale_catalog_until_explicit_regeneration(self):
        self.save_catalog()
        before = self.catalog.read_bytes()
        path = self.root/self.documents[1]['path']
        path.write_text(path.read_text()+'\n\n已审定的新条件')
        self.documents[1]['reviewed_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.save_register()
        result = check_maintenance(self.root)
        self.assertEqual(result['file_integrity_check'], 'PASS', result)
        self.assertEqual(result['maintenance_check'], 'FAIL')
        self.assertIn('Stale knowledge catalog', result['catalog_check']['errors'][0])
        self.assertEqual(before, self.catalog.read_bytes())
        self.save_catalog()
        self.assertEqual(check_maintenance(self.root)['maintenance_check'], 'PASS')

    def test_maintenance_preserves_source_failure_with_current_catalog(self):
        self.save_catalog()
        (self.root/self.manifest['files'][0]['archive_path']).write_text('损坏原件')
        result = check_maintenance(self.root)
        self.assertEqual(result['catalog_check']['status'], 'PASS')
        self.assertEqual(result['file_integrity_check'], 'FAIL')
        self.assertEqual(result['maintenance_check'], 'FAIL')

    def test_maintenance_rejects_unreviewed_source_without_rewriting_catalog(self):
        self.save_catalog()
        before = self.catalog.read_bytes()
        (self.root/self.documents[0]['path']).write_text('未审校的修改')
        result = check_maintenance(self.root)
        self.assertEqual(result['maintenance_check'], 'FAIL')
        self.assertEqual(result['catalog_check']['status'], 'FAIL')
        self.assertEqual(before, self.catalog.read_bytes())

if __name__=='__main__': unittest.main()
