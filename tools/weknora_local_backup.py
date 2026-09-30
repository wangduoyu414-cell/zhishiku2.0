"""Snapshot the approved local stack and test a restore on separate loopback ports.

Never replaces live data, rotates credentials, downloads a model, or stops a live
service. Snapshots and rehearsals contain secrets and stay inside ignored .runtime.
"""
import argparse
from contextlib import closing
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import subprocess
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / '.runtime'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def write_json(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
    tmp.chmod(0o600)
    tmp.replace(path)


def safe_child(base, relative):
    p = base / relative
    if not p.resolve().is_relative_to(base.resolve()):
        raise RuntimeError('Path escapes the private backup directory')
    return p


def read_connection(path):
    # Live WAL readers may need SQLite to create/coordinate its sidecar files.
    # mode=rw refuses to create a missing database; query_only forbids SQL writes.
    c = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True)
    c.execute('PRAGMA query_only=ON')
    assert c.execute('PRAGMA query_only').fetchone()[0] == 1
    return c


def db_state(path):
    with closing(read_connection(path)) as c:
        check = c.execute('PRAGMA quick_check').fetchall()
        assert check == [('ok',)], 'SQLite consistency check failed'
        docs = c.execute('SELECT id,knowledge_base_id,file_path,file_hash,parse_status,enable_status '
                         'FROM knowledges WHERE deleted_at IS NULL ORDER BY id').fetchall()
        resources = c.execute('SELECT handle,provider,physical_path FROM resources '
                              'WHERE deleted_at IS NULL ORDER BY handle').fetchall()
        assert all(r[1] == 'local' and '/local://' in r[2] for r in resources), 'Nonlocal storage needs separate handling'
        assert all(json.loads(r[0]) == {} for r in c.execute('SELECT config FROM storage_backends WHERE deleted_at IS NULL')), 'Review storage overrides before restoring'
        for table in ['data_sources', 'im_channels', 'task_pending_ops', 'task_dead_letters']:
            assert c.execute('SELECT COUNT(*) FROM ' + table).fetchone()[0] == 0, 'Review pending/background work before restoring'
        model_rows = c.execute('SELECT name,source,type,parameters FROM models WHERE deleted_at IS NULL').fetchall()
        assert len(model_rows) == 1 and model_rows[0][:3] == ('bge-m3:latest', 'local', 'Embedding')
        params = json.loads(model_rows[0][3])
        assert not params.get('api_key') and not params.get('base_url'), 'Restore is limited to the current local model configuration'
        return {'documents': [list(r) for r in docs], 'resources': [list(r) for r in resources]}


def inventory(base):
    result = {}
    for p in sorted(base.rglob('*')):
        rel = str(p.relative_to(base))
        if p.is_symlink():
            safe_child(base, rel)
            result[rel] = {'symlink': os.readlink(p)}
        elif p.is_file():
            result[rel] = {'size': p.stat().st_size, 'sha256': digest(p)}
    return result


def private_tree(base):
    base.chmod(0o700)
    for p in base.rglob('*'):
        if not p.is_symlink():
            p.chmod(0o700 if p.is_dir() or p.stat().st_mode & 0o111 else 0o600)


def verify(snapshot):
    assert snapshot.is_relative_to((RUNTIME / 'backups').resolve()), 'Only project-private snapshots are supported'
    m = json.loads((snapshot / 'manifest.json').read_text())
    assert m['complete'] and m['schema_version'] == 1
    for rel, expected in m['files'].items():
        p = safe_child(snapshot, rel)
        if 'symlink' in expected:
            assert p.is_symlink() and os.readlink(p) == expected['symlink'], rel
        else:
            assert not p.is_symlink() and p.is_file() and p.stat().st_size == expected['size'] and digest(p) == expected['sha256'], rel
    state = db_state(snapshot / 'data/weknora.db')
    for _, _, physical in state['resources']:
        rel = physical.split('/local://', 1)[1]
        assert safe_child(snapshot / 'data/files', rel).is_file(), 'Stored resource missing'
    assert state == json.loads(json.dumps(m['database_state'])), 'Backup database changed'
    return m


def create_snapshot():
    live = RUNTIME / 'weknora-data/weknora.db'
    before = db_state(live)
    assert all(r[4:] == ['completed', 'enabled'] for r in before['documents'] if r[2]), 'Uploads are still pending'
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    dest = RUNTIME / 'backups' / stamp
    dest.mkdir(parents=True, mode=0o700)
    (dest / 'data').mkdir()
    with closing(read_connection(live)) as source:
        with closing(sqlite3.connect(dest / 'data/weknora.db')) as target:
            source.backup(target, pages=512)
    snapshot_state = db_state(dest / 'data/weknora.db')
    assert before == snapshot_state, 'Document/resource set changed during SQLite backup'
    copies = [
        (RUNTIME / 'weknora-data/files', 'data/files'),
        (RUNTIME / 'weknora-build/WeKnora-lite', 'app/WeKnora-lite'),
        (RUNTIME / 'weknora-build/config', 'app/config'),
        (RUNTIME / 'weknora-build/web', 'app/web'),
        (RUNTIME / 'weknora-credentials.json', 'settings/weknora-credentials.json'),
        (RUNTIME / 'weknora-local.env.example', 'settings/weknora-local.env.example'),
        (RUNTIME / 'weknora-pilot.json', 'settings/weknora-pilot.json'),
        (RUNTIME / 'start_weknora.py', 'settings/start_weknora.py'),
        (ROOT / '.codex/config.toml', 'settings/codex-config.toml'),
        (ROOT / 'tools/weknora_mcp_stdio.py', 'settings/weknora_mcp_stdio.py'),
        (ROOT / 'tools/weknora-lite-patches', 'app/patch-record'),
        (RUNTIME / 'business-cases', 'business-cases'),
        (RUNTIME / 'ollama/v0.34.2', 'ollama/v0.34.2'),
        (RUNTIME / 'ollama/models', 'ollama/models'),
        (RUNTIME / 'ollama/serve-local.sh', 'ollama/serve-local.sh'),
    ]
    for src, relative in copies:
        dst = dest / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, symlinks=True)
            assert inventory(src) == inventory(dst), 'Source changed during directory copy: ' + relative
        else:
            shutil.copy2(src, dst)
            assert digest(src) == digest(dst), 'Source changed during file copy: ' + relative
    assert db_state(live) == before, 'Document/resource set changed during backup'
    private_tree(dest)
    files = inventory(dest)
    m = {'schema_version': 1, 'complete': True, 'created_utc': stamp,
         'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
         'database_state': snapshot_state, 'files': files,
         'limitations': ['Same-machine backup; not protection against disk loss.',
                         'Code/content/Skills remain in the separate Git baseline; this snapshot covers runtime and private cases.',
                         'macOS binaries and the existing Ollama local signing identity are host dependencies. No cloud connection is used.',
                         'Logs, download archives and build caches intentionally excluded.']}
    write_json(dest / 'manifest.json', m)
    verify(dest)
    return {'snapshot': str(dest), 'verified_files': len(files), 'bytes': sum(v.get('size', 0) for v in files.values()),
            'stored_resources': len(snapshot_state['resources']), 'sqlite_online_backup': True}


def http_json(base, path, payload=None, headers=None):
    req = urllib.request.Request(base + path, data=None if payload is None else json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json', **(headers or {})})
    with OPENER.open(req, timeout=60) as r:
        raw = r.read().decode()
        if raw.lstrip().startswith('{'):
            return json.loads(raw)
        events = [json.loads(line[6:]) for line in raw.splitlines() if line.startswith('data: ')]
        return next(x for x in events if x.get('id') == payload.get('id')) if events else None


def wait_http(process, base, path):
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        assert process.poll() is None, 'Restore process exited; inspect private log'
        try:
            return http_json(base, path)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.5)
    raise RuntimeError('Restore service startup timed out')


def restore_test(snapshot):
    manifest = verify(snapshot)
    # A separate process may read this existing identity; do not generate one in the user's home.
    assert (Path.home() / '.ollama/id_ed25519').is_file(), 'Existing Ollama local identity missing; do not create credentials implicitly'
    for port in [18081, 11435]:
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', port))
    live_before = db_state(RUNTIME / 'weknora-data/weknora.db')
    restore = RUNTIME / 'restore-tests' / snapshot.name
    assert not restore.exists(), 'Previous rehearsal exists; inspect it before retrying'
    shutil.copytree(snapshot, restore, symlinks=True)
    private_tree(restore)
    for name in ['tmp', 'ollama/cache', 'ollama/tmp', 'ollama/config']:
        (restore / name).mkdir(parents=True, exist_ok=True)
    creds = json.loads((restore / 'settings/weknora-credentials.json').read_text())
    mapping = json.loads((restore / 'settings/weknora-pilot.json').read_text())
    base_env = {k: os.environ[k] for k in ['PATH', 'HOME', 'LANG'] if k in os.environ}
    ollama_env = {**base_env, 'OLLAMA_HOST': '127.0.0.1:11435', 'OLLAMA_MODELS': str(restore / 'ollama/models'),
                  'OLLAMA_NO_CLOUD': '1', 'OLLAMA_NOHISTORY': '1', 'OLLAMA_DEBUG_LOG_REQUESTS': '0',
                  'OLLAMA_MAX_LOADED_MODELS': '1', 'OLLAMA_NUM_PARALLEL': '1',
                  'TMPDIR': str(restore / 'ollama/tmp'), 'LLAMA_CACHE': str(restore / 'ollama/cache'),
                  'XDG_CONFIG_HOME': str(restore / 'ollama/config')}
    settings = dict(line.split('=', 1) for line in (restore / 'settings/weknora-local.env.example').read_text().splitlines()
                    if line and not line.startswith('#'))
    settings.update(SERVER_HOST='127.0.0.1', SERVER_PORT='18081', DB_PATH=str(restore / 'data/weknora.db'),
                    LOCAL_STORAGE_BASE_DIR=str(restore / 'data/files'), WEKNORA_WEB_DIR=str(restore / 'app/web'),
                    OLLAMA_BASE_URL='http://127.0.0.1:11435', AUTO_MIGRATE='false', TMPDIR=str(restore / 'tmp'))
    env = {**base_env, **settings, **{k: creds[k] for k in ['JWT_SECRET', 'SYSTEM_AES_KEY']}}
    processes = []
    report = {'snapshot': str(snapshot), 'restore_directory': str(restore), 'passed': False}
    try:
        for binary, args, cwd, child_env, log_name in [
            (restore / 'ollama/v0.34.2/ollama', ['serve'], restore / 'ollama', ollama_env, 'ollama.log'),
            (restore / 'app/WeKnora-lite', [], restore / 'app', env, 'weknora.log')]:
            with (restore / log_name).open('ab') as log:
                p = subprocess.Popen([str(binary), *args], cwd=cwd, env=child_env, stdin=subprocess.DEVNULL,
                                     stdout=log, stderr=log, start_new_session=True)
            processes.append(p)
        write_json(restore / 'owned-processes.json', {'pids': [p.pid for p in processes], 'ports': [11435, 18081]})
        models = wait_http(processes[0], 'http://127.0.0.1:11435', '/api/tags')
        assert any(m['name'] == 'bge-m3:latest' for m in models['models']), 'Restored model not found'
        wait_http(processes[1], 'http://127.0.0.1:18081', '/health')
        login = http_json('http://127.0.0.1:18081', '/api/v1/auth/login',
                          {k: creds['local_login'][k] for k in ['email', 'password']})
        assert login.get('success') and login.get('token'), 'Restored login failed'
        auth = {'Authorization': 'Bearer ' + login['token']}
        endpoint = creds['mcp_endpoint']
        headers = {'Authorization': 'Bearer ' + endpoint['token'], 'Accept': 'application/json, text/event-stream',
                   'MCP-Protocol-Version': '2024-11-05'}
        counter = 0
        def rpc(method, params):
            nonlocal counter
            counter += 1
            r = http_json('http://127.0.0.1:18081', '/mcp/' + endpoint['id'],
                          {'jsonrpc': '2.0', 'id': counter, 'method': method, 'params': params}, headers)
            assert r and 'error' not in r, 'Restored MCP request failed'
            return r['result']
        rpc('initialize', {'protocolVersion': '2024-11-05', 'capabilities': {}, 'clientInfo': {'name': 'restore-check', 'version': '1'}})
        tool_names = sorted(t['name'] for t in rpc('tools/list', {})['tools'])
        assert tool_names == sorted(['list_knowledge_bases', 'list_documents', 'search_knowledge', 'read_document'])
        def call(name, args):
            r = rpc('tools/call', {'name': name, 'arguments': args})
            assert not r.get('isError'), 'Restored native tool rejected request'
            return r['structuredContent']
        scope = call('list_knowledge_bases', {})
        assert [x['id'] for x in scope['knowledge_bases']] == [mapping['pilot_kb_id']]
        docs = []
        for page in [1, 2, 3]:
            d = call('list_documents', {'knowledge_base_id': mapping['pilot_kb_id'], 'page': page, 'page_size': 100})
            docs.extend(d['documents'])
        expected = [r for r in manifest['database_state']['documents'] if r[1] == mapping['pilot_kb_id']]
        assert len(docs) == len(expected) == 246 and {d['id'] for d in docs} == {d[0] for d in expected}
        # Verify every current download against the local reviewed body, not only row counts.
        current = {p.name: p for p in (ROOT / 'knowledge-source/current').rglob('*.md')}
        for d in docs:
            req = urllib.request.Request('http://127.0.0.1:18081/api/v1/knowledge/' + d['id'] + '/download', headers=auth)
            with OPENER.open(req, timeout=30) as response:
                assert hashlib.sha256(response.read()).hexdigest() == digest(current[d['title']]), 'Restored download mismatch'
        retrieval = {}
        for mode in ['keyword', 'semantic']:
            r = call('search_knowledge', {'knowledge_base_ids': [mapping['pilot_kb_id']], 'query': '期间关账 等待 接收标准', 'mode': mode, 'limit': 5})
            assert r['results'] and all(x['knowledge_base_id'] == mapping['pilot_kb_id'] for x in r['results'])
            retrieval[mode] = {'count': len(r['results']), 'mode': r.get('mode'), 'titles': [x['knowledge_title'] for x in r['results']]}
        read = call('read_document', {'knowledge_id': docs[0]['id'], 'offset': 0, 'limit': 3})
        assert read['chunks'], 'Restored document unreadable'
        report.update(passed=True, login=True, mcp_tools=tool_names, current_documents=246, downloads_match=246,
                      retrieval=retrieval, restored_model_digest=next(m['digest'] for m in models['models'] if m['name'] == 'bge-m3:latest'),
                      separate_database_and_file_paths=True, separate_model_service=True)
    finally:
        for p in reversed(processes):
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=5)
        report['owned_processes_stopped'] = all(p.poll() is not None for p in processes)
        report['live_document_and_resource_state_unchanged'] = db_state(RUNTIME / 'weknora-data/weknora.db') == live_before
        write_json(restore / 'restore-result.json', report)
    assert report['live_document_and_resource_state_unchanged']
    return report


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['create', 'verify', 'restore-test'])
    parser.add_argument('snapshot', nargs='?', type=Path)
    args = parser.parse_args()
    if args.action == 'create':
        assert args.snapshot is None
        result = create_snapshot()
    else:
        assert args.snapshot is not None
        snapshot = args.snapshot.resolve()
        result = restore_test(snapshot) if args.action == 'restore-test' else {'verified_files': len(verify(snapshot)['files']), 'snapshot': str(snapshot)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
