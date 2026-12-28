"""blender -b -t 6 -P sources/rendu.py -- neutre ..."""
import bpy,json,math,sys
from mathutils import Vector,Matrix
from pathlib import Path
import numpy as np
data=json.loads(Path('tmp/scene.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False
sc.cycles.max_bounces=4
sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True
nodes=sc.world.node_tree.nodes;links=sc.world.node_tree.links
bg=nodes.get('Background');bg.inputs[0].default_value=(.68,.74,.85,1);bg.inputs[1].default_value=.64
paper=nodes.new('ShaderNodeBackground');paper.inputs[0].default_value=(.87,.91,.96,1)
mix=nodes.new('ShaderNodeMixShader')
links.new(bg.outputs[0],mix.inputs[1]);links.new(paper.outputs[0],mix.inputs[2])
links.new(nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
links.new(mix.outputs[0],nodes.get('World Output').inputs[0])
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Vue',bpy.data.cameras.new('Vue'))
sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=3000
materials={}
def material(h):
 if h not in materials:
    m=bpy.data.materials.new(h);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    p.inputs['Roughness'].default_value=.35 if h!='2c7499' else .14
    p.inputs['Metallic'].default_value=.68 if h in ['a8b4c2','414c5b','2c7499'] else .07
    materials[h]=m
 return materials[h]
geo={}
for name,(col,g,e) in data.items():
 bpy.ops.wm.stl_import(filepath=str(Path('tmp/'+name+'.stl').resolve()))
 ob=bpy.context.object;ob.name=name
 ob.data.materials.append(material(col))
 if g in ['A','B','case','case5','horn','plug','bus','optic','board','pitch']:
    bev=ob.modifiers.new('Finition visuelle','BEVEL');bev.width=.14;bev.segments=2
    bev.limit_method='ANGLE';bev.angle_limit=.6
 geo[name]=ob
def light(pos,energy,size,color):
 ob=bpy.data.objects.new('softbox',bpy.data.lights.new('softbox','AREA'));sc.collection.objects.link(ob)
 ob.location=pos;ob.data.energy=energy;ob.data.shape='DISK';ob.data.size=size;ob.data.color=color
 ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
light((170,-140,120),285000,120,(1,.96,.89))
light((60,180,-70),235000,130,(.82,.9,1))
light((-160,-100,-90),125000,110,(.92,.97,1))
def render(key,angle,look,up,width=1600,height=1150):
 sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
 normal=Vector(look).normalized();right=Vector(up).cross(normal).normalized()
 high=normal.cross(right);rot=Matrix([right,high,normal])
 pts=[]
 for name,(col,g,e) in data.items():
    ob=geo[name];ob.hide_render=False
    mat=Matrix.Identity(4)
    if g in ['board','boardfix','plug','elect','B','bolt','optic','usb','lien','horn']:mat=Matrix.Rotation(math.radians(angle),4,'Z')
    if key=='eclatee':
        mat=Matrix.Translation(e)
        if g=='case':mat=Matrix.Translation((53,0,0))
        if g=='bus':mat=Matrix.Translation((53,0,8))
    if key=='arriere' and g in ['pitch','case5','bolt5','horn5','A','case','bus','casebolt','horn','bolt']:ob.hide_render=True
    if key=='impression':
        if g not in ['A','B']:ob.hide_render=True
        else:mat=Matrix.Translation((-26 if g=='A' else 46,0,36.5 if g=='A' else 47))@Matrix.Rotation(math.radians(-90 if g=='A' else 90),4,'Y' if g=='A' else 'X')
    ob.matrix_world=mat
    if ob.hide_render:continue
    a=np.empty(3*len(ob.data.vertices),dtype='f');ob.data.vertices.foreach_get('co',a)
    pts.append((a.reshape((-1,3))@np.array(mat.to_3x3()).T+np.array(mat.translation))@np.array(rot).T)
 pts=np.vstack(pts);c=(pts.min(0)+pts.max(0))/2;d=np.ptp(pts,axis=0)
 cam.rotation_euler=rot.transposed().to_euler()
 cam.location=rot.transposed()@Vector((c[0],c[1],c[2]+450))
 cam.data.ortho_scale=max(d[0],d[1]*width/height)*1.16
 sc.render.filepath=str(Path('vues/'+key+'.png').resolve());bpy.ops.render.render(write_still=True)
shots={'neutre':(0,(.75,-1.15,-1.45),(1,0,0)),'passif':(0,(.59,-1,1.52),(1,0,0)),'arriere':(0,(1.4,1.8,-.72),(0,0,1)),'eclatee':(0,(.68,-.46,1.8),(1,0,0),2050,1260),
       'moins90':(-90,(.17,-.41,1.6),(1,0,0)),'plus90':(90,(.17,-.41,1.6),(1,0,0)),
       'limite_basse':(-92.7,(.17,-.41,1.6),(1,0,0)),'limite_haute':(110.6,(.17,-.41,1.6),(1,0,0)),
       'impression':(0,(.6,-1.7,1.1),(0,0,1))}
if Path('controles/synthese.json').exists():
 for key,q in zip(('limite_basse','limite_haute'),json.loads(Path('controles/synthese.json').read_text())['bornes_0']):
    shots[key]=(q,)+shots[key][1:]
for key in sys.argv[sys.argv.index('--')+1:] or shots:
 render(key,*shots[key])
