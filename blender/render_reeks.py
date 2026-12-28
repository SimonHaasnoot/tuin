"""Meerdere beelden uit een bestand, zonder steeds opnieuw te laden.  render_reeks.py bestand uitmap scene:camera:samples:naam ..."""
import bpy,sys,time
t0=time.time();bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);print('laden',round(time.time()-t0,1),flush=True)
for j in sys.argv[3:]:
    sn,cam,spp,naam=j.split(':');cam=int(cam);s=bpy.data.scenes.get(sn) or bpy.context.scene;bpy.context.window.scene=s
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(f'Camera {cam} '))
    r=s.render;r.resolution_x,r.resolution_y=(900,1800) if cam==5 else (1500,2000) if cam==6 else (2000,1126)
    r.resolution_percentage=70;r.use_persistent_data=True;s.cycles.samples=int(spp);r.filepath=sys.argv[2]+'/'+naam+'.png'
    t=time.time();bpy.ops.render.render(write_still=True,scene=s.name);print('render',naam,round(time.time()-t,1),'s',flush=True)
