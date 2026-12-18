#!/usr/bin/env python3
"""在仓库根目录运行：python3 assets_b64/还原素材.py
把 assets_b64/part-*.b64 还原成 成片/ 封面/ scripts/ 角色参考/"""
import base64, hashlib, json, pathlib, tarfile, io
here = pathlib.Path(__file__).parent
root = here.parent
manifest = json.loads((here / 'manifest.json').read_text())
data = b''.join(base64.b64decode((here / p).read_bytes()) for p in manifest['parts'])
assert hashlib.sha256(data).hexdigest() == manifest['sha256'], '校验失败，素材包不完整'
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    t.extractall(root)
print('还原完成：成片/ 封面/ scripts/ 角色参考/')
