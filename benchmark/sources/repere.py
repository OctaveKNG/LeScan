"""Copie de visualisation distincte, URDF original conservé."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json,hashlib
c=Path('inputs/CamBot')
for spec in json.loads((c/'Git.json').read_text())['blobs']:
    data=(c/spec['file']).read_bytes()
    assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==spec['sha']
r=ET.parse(c/'urdf/cambot.urdf').getroot()
r.insert(0,ET.Comment('LeScan ABC, version modifiée. Mise à échelle mm vers m et point de vue médian ajouté.'))
for e in r.findall('.//mesh'):e.set('scale','0.001 0.001 0.001')
ET.SubElement(r,'link',name='midpoint_optical_frame')
j=ET.SubElement(r,'joint',name='midpoint_optical_joint',type='fixed')
ET.SubElement(j,'parent',link='zed_mini_mount')
ET.SubElement(j,'child',link='midpoint_optical_frame')
ET.SubElement(j,'origin',xyz='0.056507 0 0',rpy='-1.5707963267948966 0 -1.5707963267948966')
ET.indent(r);ET.ElementTree(r).write(c/'urdf/cambot_metres.urdf',encoding='utf-8',xml_declaration=True)
for path in Path('inputs').rglob('*.urdf'):
    for node in ET.parse(path).findall('.//mesh'):
        assert (path.parent/node.get('filename')).is_file()
print('Données CamBot et chemins vérifiés.')
