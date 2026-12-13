#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device)
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
uv run --managed-python - "$device" <<'PY'
import json
import os
from pathlib import Path
import subprocess
import sqlite3
import sys
import time
import uuid

device, app = sys.argv[1], 'org.local.zed.ios'
run = str(uuid.uuid4())


def sim(command, *args, **kwargs):
    return subprocess.check_output(['xcrun', 'simctl', command, *args], text=True, **kwargs).strip()


def launch(stage):
    env = dict(os.environ, SIMCTL_CHILD_ZED_IOS_RECOVERY_ID=run, SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE=stage)
    sim('launch', '--terminate-running-process', device, app, env=env)


def wait_for(predicate, description):
    for _ in range(250):
        if predicate():
            return
        time.sleep(0.05)
    raise RuntimeError(description)


data = Path(sim('get_app_container', device, app, 'data'))
assert data.is_absolute() and (data / 'Documents').is_dir()
projects = data / 'Documents'
source = projects / f'QA-{run}'
source.mkdir()
original = source / 'duo.txt'
original.write_bytes(b'local\r\n')
journal = data / 'Library/Application Support/Zed' / f'qa-recovery-{run}'
prefix = '🦀' * 10
local = prefix + '\r\nlocal\r\n'
remote = prefix + '\nssh\n'


def records():
    result = {}
    for file in journal.glob('*.json'):
        if file.name == bad.name:
            continue
        try:
            row = json.loads(file.read_bytes())
        except FileNotFoundError:
            continue
        assert set(row) == {'version', 'path', 'remote', 'text'} and row['version'] == 1
        assert row['path'] == 'duo.txt' and file.stat().st_mode & 0o077 == 0
        result[row['remote']] = row['text']
    return result


threads = journal.parent / f'qa-threads-{run}.sqlite'
restored = journal.parent / f'qa-thread-{run}.ok'
def saved_thread():
    if not threads.is_file():
        return False
    try:
        connection = sqlite3.connect(threads.as_uri()+'?mode=ro', uri=True)
        try:
            row = connection.execute('SELECT title, turns FROM threads WHERE id=?', (run,)).fetchone()
            return row and row[0] == 'Reprise 🦀' and json.loads(row[1]) == [['Reprise 🦀', 'Réponse locale']]
        finally:
            connection.close()
    except sqlite3.OperationalError:
        return False

launch('thread-save')
wait_for(saved_thread, 'Écriture du fil')
assert threads.stat().st_mode & 0o077 == 0
sim('terminate', device, app)
launch('thread-open')
wait_for(restored.is_file, 'Reprise du fil après redémarrage')
assert restored.read_bytes() == b'ok' and original.read_bytes() == b'local\r\n'
sim('terminate', device, app)
threads.unlink()
restored.unlink()
print('ZED_IOS_THREAD_RESTART_OK private sqlite · UTF-8 · history · no edit')
bad = journal / f'{uuid.uuid4()}.json'
launch('discard')
wait_for(lambda: records() == {False: local}, 'Écriture initiale')
wait_for(lambda: not records(), 'Abandon')
launch('save')
wait_for(lambda: records() == {False: local}, 'Écriture avant enregistrement')
wait_for(lambda: not records() and original.read_bytes() == local.encode(), 'Enregistrement')
sim('terminate', device, app)
original.write_bytes(b'local\r\n')
launch('race')
late = prefix + '\r\nlaterlocal\r\n'
wait_for(lambda: records() == {False: late} and original.read_bytes() == local.encode(), 'Édition pendant enregistrement')
time.sleep(0.5)
assert records() == {False: late}
sim('terminate', device, app)
assert original.read_bytes() == local.encode()
original.write_bytes(b'changed elsewhere\n')
launch('ssh')
wait_for(lambda: records() == {False: late, True: remote}, 'Deux brouillons')
sim('terminate', device, app)
assert len(list(journal.glob('*.json'))) == 2
bad.write_bytes(b'broken')
before = set(projects.glob('Reprise-*'))
launch('recover')
wait_for(lambda: not records(), 'Récupération')
copies, = set(projects.glob('Reprise-*')) - before
assert [p.read_bytes() for p in copies.glob('Local-*-duo.txt')] == [late.encode()]
assert [p.read_bytes() for p in copies.glob('SSH-*-duo.txt')] == [remote.encode()]
assert original.read_bytes() == b'changed elsewhere\n'
assert bad.read_bytes() == b'broken'
sim('terminate', device, app)
print('ZED_IOS_RECOVERY_OK discard save concurrent-edit restart CRLF UTF8 remote-fixture original-changed corrupt-retained')
PY
