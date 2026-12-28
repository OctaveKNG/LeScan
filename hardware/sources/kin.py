from meshes import *
import xml.etree.ElementTree as ET
root=ET.parse('references/Simulation/SO101/so101_new_calib.urdf')
def trans(t):
 o=t.find('origin')
 T=np.eye(4);T[:3,:3]=Rotation.from_euler('xyz',np.fromstring(o.get('rpy'),sep=' ')).as_matrix()
 T[:3,3]=np.fromstring(o.get('xyz'),sep=' ')*1000
 return T
def mat(r=np.eye(3),t=np.zeros(3)):
 T=np.eye(4);T[:3,:3]=r;T[:3,3]=t
 return T
def tf(T,v):return v@T[:3,:3].T+T[:3,3]
BtoG=mat(R('x',90),[20.2,-.1,-23.4])
def toB(angle=0):return np.linalg.inv(trans(root.find('joint[@name="wrist_roll"]'))@mat(R('z',angle))@BtoG)
if __name__=='__main__':
 for vis in root.find('link[@name="wrist_link"]').findall('visual'):
    T=toB()@trans(vis)
    v=tf(T,mesh(Path(vis.find('geometry/mesh').get('filename')).stem))
    print(T,box(v),box(v[v[:,:,1].min(1)<25]))
def visuals(link):
    for vis in root.find('link[@name="'+link+'"]').findall('visual'):
        f=Path(vis.find('geometry/mesh').get('filename')).stem
        yield f,tf(trans(vis),mesh(f))
def servo():
    return mesh('sts3215_03a_v')@np.diag([1.,-1.,-1.])+[-12.5,0,-.2]
def case():
    # Retirer disques et vis de l'axe J6 (contacts volontaires)
    w=servo()
    p=w.mean(1)
    return w[~((np.linalg.norm(p[:,:2],axis=1)<10.1)&((p[:,2]>15.25)|(p[:,2]<-16.35)))]
joints=['shoulder_pan','shoulder_lift','elbow_flex','wrist_flex','wrist_roll','gripper']
links=['base_link','shoulder_link','upper_arm_link','lower_arm_link','wrist_link','gripper_link']
orig=[trans(root.find(f'joint[@name="{name}"]')) for name in joints]
def fk(q):
    G=[np.eye(4)]
    for p,o in zip(q,orig):G.append(G[-1]@o@mat(R('z',p)))
    return G
def arm(q4,q5,first=[0,0,0]):
    gs=fk(first+[q4,q5])
    m=np.linalg.inv(gs[-1]@BtoG)
    return np.concatenate([tf(m@g,v) for l,g in zip(links[:4],gs) for name,v in visuals(l)])
