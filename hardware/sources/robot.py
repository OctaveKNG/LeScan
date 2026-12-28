"""URDF de visualisation statique, sans transmissions ni commande des nouveaux liens."""
from kin import *
import json,shutil
from xml.etree.ElementTree import SubElement as add
P=json.loads(Path('parametres.json').read_text())
out=Path('robot')
def vec(v):return ' '.join('%.11g'%q for q in v)
def mm(T):return vec(T[:3,3]*.001)
def rpy(T):return vec(Rotation.from_matrix(T[:3,:3]).as_euler('xyz'))
def origin(e,T):add(e,'origin',xyz=mm(T),rpy=rpy(T))
def joint(r,name,parent,child,T,move=False):
    a=add(r,'joint',name=name,type='revolute' if move else 'fixed')
    add(a,'parent',link=parent);add(a,'child',link=child);origin(a,T)
    if move:
        add(a,'axis',xyz='0 0 1')
        add(a,'limit',lower='-1.570796327',upper='1.570796327',effort='1',velocity='1')
def item(el,file,T,material,collision=True,scale='.001 .001 .001'):
    for tag in (['visual','collision'] if collision else ['visual']):
        child=add(el,tag);origin(child,T)
        add(add(child,'geometry'),'mesh',filename=file,scale=scale)
        if tag=='visual':add(child,'material',name=material)
def optical():
    x,z=P['objectif_xz']
    pm=[x,-P['distance_dos']-P['carte'][2]-P['objectif_DH'][1],z]
    return mat(np.array([[0,-1,0],[0,0,-1],[1,0,0]]),pm)
def make():
    out.mkdir(exist_ok=True)
    r=ET.parse('references/Simulation/SO101/so101_new_calib.urdf').getroot()
    r.set('name','so101_vision_wrist_v1')
    r.insert(0,ET.Comment('Dérivé de TheRobotStudio SO-ARM100, Apache-2.0. V1 cinématique uniquement. Pas de pilotage.'))
    for el in list(r):
        if el.get('name') in ['moving_jaw_so101_v1_link','gripper_frame_link','gripper','gripper_frame_joint','gripper_trans']:r.remove(el)
    for name,color in [('teal','0.06 0.47 0.54'),('amber','0.95 0.55 0.16'),('pcb','0.1 0.45 0.37'),('dark','0.18 0.21 0.24')]:
        add(add(r,'material',name=name),'color',rgba=color+' 1')
    g=r.find('link[@name="gripper_link"]')
    for el in list(g):
        if el.tag=='inertial' or (el.tag in ['collision','visual'] and 'wrist_roll_follower' in el.find('geometry/mesh').get('filename')):g.remove(el)
    item(g,'../Wrist_Adapter.stl',BtoG@mat(R('y',90),[-36.5,0,0]),'teal')
    # inversion de la rotation et de la translation d'impression
    # Ry(+90) * (0,0,-36.5) = (-36.5,0,0)
    b=add(r,'link',name='tilt_link')
    tr=json.loads(Path('controles/orientations.json').read_text())['Camera_Holder'][1]
    item(b,'../Camera_Holder.stl',mat(R('x',-90),[0,-tr,0]),'amber')
    joint(r,'camera_tilt','gripper_link','tilt_link',BtoG,True)
    cam=add(r,'link',name='camera_link')
    camT=mat(np.array([[0,0,1],[-1,0,0],[0,-1,0]]),[0,-P['distance_dos'],0])
    joint(r,'camera_fixed','tilt_link','camera_link',camT)
    add(r,'link',name='camera_optical_frame')
    joint(r,'optical_fixed','camera_link','camera_optical_frame',np.linalg.inv(camT)@optical())
    for name,(col,grp,_) in json.loads(Path('tmp/scene.json').read_text()).items():
        if grp in ['board','elect','optic','plug','usb','bus']:
            dest=out/(name+'.stl')
            shutil.copyfile(Path('tmp')/dest.name,dest)
            fixed=grp=='bus'
            item(g if fixed else cam,dest.name,BtoG if fixed else np.linalg.inv(camT),'pcb' if grp=='board' else 'dark',grp!='usb')
    for el in r.findall('.//mesh'):
        path=el.get('filename')
        if path.startswith('assets/'):el.set('filename','../references/Simulation/SO101/'+path)
    ET.indent(r);ET.ElementTree(r).write(out/'vision.urdf',encoding='UTF-8',xml_declaration=True)
def verify():
    r=ET.parse(out/'vision.urdf')
    for el in r.findall('.//mesh'):assert (out/el.get('filename')).is_file()
    for name in joints[:5]:
        old,new=[x.find(f'joint[@name="{name}"]') for x in (root,r)]
        assert all(new.find(k).attrib==old.find(k).attrib for k in ['parent','child','axis','origin','limit'])
    T=[trans(r.find(f'joint[@name="{n}"]')) for n in ('camera_tilt','camera_fixed','optical_fixed')]
    errors=[]
    for q in (-90,-37,0,30,90):
        errors.append(float(np.max(abs(T[0]@mat(R('z',q))@T[1]@T[2]-BtoG@mat(R('z',q))@optical()))))
    for title,link,expected in [('Wrist_Adapter','gripper_link',BtoG),('Camera_Holder','tilt_link',np.eye(4))]:
        a=next(e for e in r.find('link[@name="'+link+'"]').findall('visual') if title in e.find('geometry/mesh').get('filename'))
        errors.append(float(np.max(np.abs(box(tf(trans(a),readmesh(title+'.stl')))-box(tf(expected,readmesh('tmp/'+title+'.stl')))))))
    assert max(errors)<.001
    Path('controles/urdf.json').write_text(json.dumps({'meshes':len(r.findall('.//mesh')),'errors_max':errors,'MtoG':BtoG.tolist(),'optical_in_M':optical().tolist()},indent=2))
if __name__=='__main__':make();verify()
