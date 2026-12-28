"""Recherche discrète. Plafond des distances 8 mm. Tous les angles en degrés."""
from tests import *
from concurrent.futures import ThreadPoolExecutor
lib.visible.argtypes=[ptr,ptr,ptr];lib.visible.restype=ct.c_int
lib.depth.argtypes=[ptr,ptr,ptr];lib.depth.restype=ct.c_double
cap=8.
rolls=[-150,-90,-45,0,45,90,150]
flexes=[-90,0,90]
def frustum(objects,deg):
    # horizontal = Z, vertical = X, profondeur = -Y
    x,z=P['objectif_xz'];L=P['distance_dos']+P['carte'][2]+P['objectif_DH'][1]
    h,v=np.tan(np.radians(P['champ_HV'])/2)
    a=R('z',deg)
    o=np.ascontiguousarray(a@[x,-L,z])
    p=np.ascontiguousarray(np.array([[0,-1,0],[0,-h,1],[0,-h,-1],[1,-v,0],[-1,-v,0],[0,1,0]])@a.T)
    return round(min(lib.depth(t.obj,p.ctypes.data,o.ctypes.data) for t in objects),4)
def nearest(t,*others):
    s=cap
    for b in others:s=t.distance(b,s)
    return round(s,5)
def heads(key):
    v=group(key)
    return v[np.abs(v[:,:,2]).min(1)>20.95]
def setup():
    global h,st,m,us,c,ws,arms
    h=Tree(group('A casebolt bolt5'))
    st=Tree(case())
    m=np.concatenate([group('B boardfix board plug elect optic lien'),heads('bolt')])
    us=group('usb')
    c=Tree(group('bus'))
    wrist=np.concatenate([v for n,v in visuals('wrist_link')])
    ws={j:Tree(tf(toB(j),wrist)) for j in rolls}
    arms={(i,j):Tree(arm(i,j)) for i in flexes for j in rolls}
    fixed=Tree(np.concatenate([group('A casebolt bolt5 bus'),servo()]))
    fm=[]
    ext={}
    for j in rolls:
        motor,pitch=[tf(toB(j),v) for n,v in visuals('wrist_link')]
        q=motor.mean(1)
        ext[j]=Tree(np.concatenate([pitch,motor[~((np.linalg.norm(q[:,[0,2]]-[-20.2,-.1],axis=1)<10.1)&(q[:,1]<26.1))]]))
    for i,j in arms:
        fm.append([i,j,nearest(fixed,arms[i,j]),nearest(h,ext[j])])
    write('fixes','J4 J5 fixe_bras A_vers_poignet',fm)
    print('fixes',fm,flush=True)
def pose(deg):
    rr=R('z',deg).T
    b=Tree(m@rr);u=Tree(us@rr)
    n=frustum([h,st,c,u,b],deg)
    same=[nearest(b,h),nearest(b,st),nearest(b,c),nearest(u,h,st,c)]
    rows=[]
    for j,w in ws.items():
        w1=nearest(b,w);w2=nearest(u,w)
        nn=min(n,frustum([w],deg))
        for i in flexes:
            a=arms[i,j]
            values=same+[w1,w2,nearest(b,a),nearest(u,a)]
            rows.append([i,j,deg,*values,min(values),min(nn,frustum([a],deg)),nn])
    return rows
def results(raw):
    a=np.array(raw);report={}
    for k in range(3,12):
        if k==11:continue
        b=a[np.abs(a[:,2])<=90]
        report[fields.split()[k]]={'minimum':float(b[:,k].min()),'pose':b[b[:,k].argmin(),:3].tolist()}
    report['premier_obstacle']=float(a[np.abs(a[:,2])<=90,12].min())
    x=np.unique(a[:,2]);mins=np.array([a[a[:,2]==q,11].min() for q in x])
    for eps in (0,.5,1.):
        bad=x[mins<=eps]
        report['bornes_'+str(eps)]=[float(x[x>max(bad[bad<0],default=-181)].min()),float(x[x<min(bad[bad>0],default=181)].max())]
    print(json.dumps(report,indent=2),flush=True)
    Path('controles/synthese.json').write_text(json.dumps(report,indent=2))
fields='J4 J5 J6 mobile_A mobile_STS mobile_bus usb_fixe mobile_poignet usb_poignet mobile_bras usb_bras mini profondeur_champ profondeur_locale'
if __name__=='__main__':
    setup()
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows=sum(pool.map(pose,range(-180,181,2)),[])
        write('grille',fields,rows)
        a=np.array(rows)
        x=np.unique(a[:,2]);mins=np.array([a[a[:,2]==q,11].min() for q in x])
        extra=set(np.round(np.arange(-72,-48.01,.2),1).tolist())-set(range(-180,181,2))
        for eps in (0,.5,1.):
            bad=x[mins<=eps]
            for q in (max(bad[bad<0],default=-180),min(bad[bad>0],default=180)):
                extra.update(round(float(d),1) for d in np.arange(q-2,q+2.01,.1) if abs(d)<=180 and abs(round(d,1)%2)>1e-4)
        print('raffinement',len(extra),flush=True)
        rows+=sum(pool.map(pose,sorted(extra)),[])
        rows.sort(key=lambda t:(t[2],t[1],t[0]))
        write('balayage',fields,rows)
        results(rows)
