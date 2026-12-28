# rendert naadloze bovenaanzicht-tegels van gras/grind/sedum + boomplaatjes
import bpy,math,sys,numpy as np
from mathutils import Matrix
OUT='/tmp/claude-0/s/991619665882/scratchpad/tiles/'
which=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath='/home/user/tuin/tuin_%s.blend'%('huidige_situatie' if which=='gras' else 'ontwerp_v2'))
src=bpy.data.scenes.get('Dag') or bpy.context.scene
s=bpy.data.scenes.new('Bake');bpy.context.window.scene=s
s.render.engine='CYCLES';c=s.cycles;c.samples=24;c.use_denoising=True;c.max_bounces=3;c.diffuse_bounces=2;c.transparent_max_bounces=16
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
w=bpy.data.worlds.new('w');s.world=w
if w.node_tree is None:w.use_nodes=True
b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(1,1,1,1);b.inputs[1].default_value=1.0
nm=bpy.data.materials.new('nrm')
if nm.node_tree is None:nm.use_nodes=True
N,L=nm.node_tree.nodes,nm.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,.5,.5);v.inputs[2].default_value=(.5,.5,.5)
L.new(g.outputs['Normal'],v.inputs[0]);L.new(v.outputs[0],e.inputs[0]);L.new(e.outputs[0],o.inputs[0])
cd=bpy.data.cameras.new('c');cd.type='ORTHO';co=bpy.data.objects.new('c',cd);s.collection.objects.link(co);s.camera=co
def tile(name,obj,size,z0=0):
    ob=bpy.data.objects[obj];S=size*1.2
    me=bpy.data.meshes.new('p');H=S/2+.3;me.from_pydata([(-H,-H,0),(H,-H,0),(H,H,0),(-H,H,0)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='UVMap')
    for l,(x,y) in zip(u.data,[(-H,-H),(H,-H),(H,H),(-H,H)]):l.uv=(x,y)
    for m in ob.data.materials:me.materials.append(m)
    p=bpy.data.objects.new('p',me);s.collection.objects.link(p);p.location=(40,40,0)
    for m in ob.modifiers:
        if m.type=='NODES':
            q=p.modifiers.new(m.name,'NODES');q.node_group=m.node_group
            if name=='gras' and m.name in('Onkruid',):q.show_render=False
    cd.ortho_scale=S;co.location=(40,40,5);cd.clip_end=20
    s.render.resolution_x=s.render.resolution_y=1228
    s.render.image_settings.file_format='PNG'
    s.view_layers[0].material_override=None;s.render.filepath=OUT+name+'_c.png';bpy.ops.render.render(write_still=True)
    s.view_layers[0].material_override=nm;s.view_settings.view_transform='Raw';c.use_denoising=False;c.samples=12;s.render.filepath=OUT+name+'_n.png';bpy.ops.render.render(write_still=True)
    s.view_settings.view_transform='Standard';c.use_denoising=True;c.samples=24;s.view_layers[0].material_override=None;bpy.data.objects.remove(p)
if which=='gras':tile('gras','Tuin gras',2.0)
elif which=='rest':
    tile('gazon','Gazon',1.6);tile('grind','Grind',1.0);tile('sedum','Groendak',1.2);tile('veld','Voortuinen buren',2.4)
else:
    s.render.film_transparent=True;c.samples=20
    s.render.resolution_x=400;s.render.resolution_y=512
    for i in range(5):
        me=bpy.data.meshes[f'Boom ver {i}'];p=bpy.data.objects.new('t',me);s.collection.objects.link(p)
        v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);h=v[:,2].max();r=max(abs(v[:,0]).max(),abs(v[:,1]).max());W=max(2*r,h*400/512);H=W*512/400
        cd.ortho_scale=H;cd.sensor_fit='AUTO';co.location=(0,-60,H/2);co.rotation_euler=(math.pi/2,0,0);cd.clip_end=200
        s.render.image_settings.color_mode='RGBA';s.render.filepath=OUT+f'boom{i}.png';bpy.ops.render.render(write_still=True);print('BOOM',i,W,H);bpy.data.objects.remove(p)
print('ok')
