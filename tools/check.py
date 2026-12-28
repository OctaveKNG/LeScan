"""Offline smoke tests for the distributed V1 files. Python standard library only."""
import csv
import hashlib
import json
import re
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
hardware = root / 'hardware'
bench = root / 'benchmark'
for f in root.rglob('*.md'):
    if any(p.startswith('.') for p in f.relative_to(root).parts):
        continue
    paths = re.findall(r'\]\(([^ )]+)\)|(?:src|href)="([^"]+)"', f.read_text(encoding="utf-8"))
    for md, html in paths:
        link = (md or html).split('#')[0]
        if link and not link.startswith(('https://','http://')):
            assert (f.parent / link).exists(), (f, link)
print('Documentation links OK')
for f in list(hardware.rglob('*.urdf')) + list((bench / 'inputs').rglob('*.urdf')):
    for mesh in ET.parse(f).findall('.//mesh'):
        path = (f.parent / mesh.get('filename')).resolve()
        assert path.is_relative_to(root) and path.is_file(), path
for part in ['Wrist_Adapter', 'Camera_Holder']:
    data = (hardware / (part + '.stl')).read_bytes()
    n, = struct.unpack_from('<I', data, 80)
    assert n > 0 and len(data) == 84 + 50*n
    edges = Counter()
    for tri in struct.iter_unpack('<12fH', data[84:]):
        a, b, c = tri[3:6], tri[6:9], tri[9:12]
        assert len({a,b,c}) == 3
        edges.update(((a,b),(b,c),(c,a)))
    assert all(v == 1 and edges[(b,a)] == 1 for (a,b),v in edges.items())
    print(part, n, 'triangles, consistently paired edges')
for part in ('Wrist_Adapter','Camera_Holder','Assembly'):
    data = (hardware / (part + '.step')).read_bytes().strip()
    assert data.startswith(b'ISO-10303-21;') and data.endswith(b'END-ISO-10303-21;')
for folder in [hardware / 'references',bench / 'inputs' / 'CamBot']:
    if (folder/'Git.json').is_file():
        spec = json.loads((folder/'Git.json').read_text())
        items = [(r['sha'], r['file']) for r in spec['blobs']]
    else:
        items = re.findall(r'^([0-9a-f]{40})  (.*)$',(hardware/'SOURCES.txt').read_text(),flags=re.M)
        assert len(items) >= 18
    for sha, file in items:
        data = (folder/file).read_bytes()
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest() == sha, file
    print(len(items), 'upstream files verified in', folder.relative_to(root))
with (hardware/'controles'/'balayage.csv').open() as fp:
    rows = list(csv.DictReader(fp))
assert len(rows) == 8463
valid = [r for r in rows if abs(float(r['J6'])) <= 90]
assert len({(r['J4'],r['J5']) for r in valid}) == 21
assert min(float(r['mini']) for r in valid) >= 1
print('URDF paths, STEP headers and wrist sweep OK')
