"""From hardware/ after regeneration, run blender -b -t 6 -P ../tools/tilt.py.
Produces a sequence of CAD views in tmp/tilt, no hardware output."""
from pathlib import Path
src=Path('sources/rendu.py').read_text().split('def render(')[0]
exec(src)
sc.cycles.samples=10
sc.cycles.max_bounces=3
sc.render.resolution_x=660
sc.render.resolution_y=480
sc.render.resolution_percentage=100
normal=Vector((.5,-.88,-1.7)).normalized()
right=Vector((1,0,0)).cross(normal).normalized()
rot=Matrix([right,normal.cross(right),normal])
cam.rotation_euler=rot.transposed().to_euler()
folder=Path('tmp/tilt')
folder.mkdir(exist_ok=True)
def pose(deg):
    tr=Matrix.Rotation(math.radians(deg),4,'Z')
    for name,(col,g,e) in data.items():
        if g in ['board','boardfix','plug','elect','B','bolt','optic','usb','lien','horn']:
            geo[name].matrix_world=tr
verts={}
for name,ob in geo.items():
    a=np.empty(3*len(ob.data.vertices),dtype='f')
    ob.data.vertices.foreach_get('co',a)
    verts[name]=a.reshape((-1,3))
angles=-90*np.cos(np.linspace(0,np.pi,41))
lo,hi=np.full(3,np.inf),np.full(3,-np.inf)
for a in angles:
    pose(a)
    for n,obj in geo.items():
        v=verts[n]@np.array(rot@obj.matrix_world.to_3x3()).T
        lo=np.minimum(lo,v.min(0))
        hi=np.maximum(hi,v.max(0))
c=(lo+hi)/2
cam.location=rot.transposed()@Vector((c[0],c[1],c[2]+450))
cam.data.ortho_scale=max((hi-lo)[0],(hi-lo)[1]*660/480)*1.07
for k in [20,0,40]+[i for i in range(41) if i not in (0,20,40)]:
    pose(angles[k])
    sc.render.filepath=str((folder/f'{k:03}.png').resolve())
    bpy.ops.render.render(write_still=True)
