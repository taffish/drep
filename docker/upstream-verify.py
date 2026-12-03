#!/usr/bin/env python3
"""记录并验证官方 wheel 安装后的原始字节；只允许 pip 规范化脚本 shebang。"""
import argparse
import hashlib
import json
from pathlib import Path
import sysconfig
import zipfile

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(manifest):
    data = json.loads(Path(manifest).read_text())
    assert data['wheel_sha256'] == '53ea73c16d879ac6872e098eb01b2571955eb6b6d5e67c83a9ae39a93cd04abc'
    assert len(data['files']) == 27, 'incomplete upstream member manifest'
    assert len({row['member'] for row in data['files']}) == 27, 'duplicate upstream members'
    for row in data['files']:
        content = Path(row['installed']).read_bytes()
        if row['script_body']:
            content = content.split(b'\n', 1)[1]
        assert digest(content) == row['sha256'], row['installed']
    print('PASS upstream-original-bytes', len(data['files']))

def record(wheel, manifest):
    rows = []
    with zipfile.ZipFile(wheel) as z:
        for name in z.namelist():
            if name.endswith('/') or name.endswith('/RECORD'):
                continue
            content = z.read(name)
            script = '.data/scripts/' in name
            installed = Path(sysconfig.get_path('scripts')) / Path(name).name if script else Path(sysconfig.get_path('purelib')) / name
            if script:
                content = content.split(b'\n', 1)[1]
            rows.append(dict(member=name, installed=str(installed), script_body=script, sha256=digest(content)))
    Path(manifest).write_text(json.dumps(dict(wheel_sha256=digest(Path(wheel).read_bytes()), files=rows), indent=2)+'\n')
    verify(manifest)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('manifest')
    p.add_argument('--record-wheel')
    a = p.parse_args()
    if a.record_wheel:
        record(a.record_wheel, a.manifest)
    else:
        verify(a.manifest)
