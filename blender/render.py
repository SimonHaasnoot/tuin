import bpy,sys,time
f,cam,res,spp,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bpy.ops.wm.open_mainfile(filepath=f);import os
s=bpy.data.scenes.get(os.environ.get('SCENE','')) or bpy.context.scene

try:bpy.context.window.scene=s
except Exception as e:print('Error window',e)
print('scene',s.name)
c=[o for o in s.objects if o.type=='CAMERA' and o.name.startswith(f'Camera {cam} ')][0];s.camera=c
if cam==5:s.render.resolution_x,s.render.resolution_y=900,1800
if cam==6:s.render.resolution_x,s.render.resolution_y=1500,2000
s.render.resolution_percentage=int(res*100);s.cycles.samples=spp
if len(sys.argv)>6:
    b=[float(x) for x in sys.argv[6].split(',')];r=s.render;r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b[0],b[2],1-b[3],1-b[1]
s.render.filepath=out;t=time.time();bpy.ops.render.render(write_still=True,scene=s.name);print('render',cam,round(time.time()-t,1),'s')
