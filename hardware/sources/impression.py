"""Diagnostic géométrique de la zone à soutenir, sans slicer ni G-code."""
from tests import *
def fdm(m):
    n=np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0])
    area=np.linalg.norm(n,axis=1)*.5
    feet=m[:,:,2].max(1)<.01
    risk=(n[:,2]<-2*area*np.sqrt(.5)-1e-6)&(~feet)
    d=[]
    for h in np.arange(0,np.max(m[:,:,2])+5,5):
        ix=risk&(m[:,:,2].mean(1)>=h)&(m[:,:,2].mean(1)<h+5)
        d.append(round(float(np.sum(-n[ix,2]/2)),2))
    return {'appui_mm2':round(float(area[feet].sum()),2),'surplomb_projete_par_5mm':d,'surplomb_projete_total_mm2':round(sum(d),2)}
if __name__=='__main__':
    data={name:fdm(readmesh(name+'.stl')) for name in ['Wrist_Adapter','Camera_Holder']}
    options=[]
    for name in ['Wrist_Adapter','Camera_Holder']:
        for axis,ang in [('x',0),('x',180),('x',90),('x',-90),('y',90),('y',-90)]:
            v=readmesh('tmp/'+name+'.stl')@R(axis,ang).T
            v[:,:,2]-=v[:,:,2].min()
            m=fdm(v)
            options.append([name,axis,ang,m['appui_mm2'],m['surplomb_projete_total_mm2']])
    write('orientations','piece axe rotation_deg appui_mm2 surplomb_mm2',options)
    print(data);Path('controles/impression.json').write_text(json.dumps(data,indent=2))
