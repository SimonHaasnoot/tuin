"""Renders met geheugen: alleen het veranderde deel van een beeld wordt opnieuw gemaakt.
render_slim.py bestand uitmap scene:camera:samples:naam ...   (VOL=1: alles opnieuw)
Per beeld: klein proefbeeld -> vergelijken met het proefbeeld van de vorige keer -> niets, een of meer vakken, of alles renderen."""
import bpy,sys,time,os,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import binary_dilation,label,find_objects,uniform_filter
K=os.environ.get('RC') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'exp/rc');os.makedirs(K,exist_ok=True)
t0=time.time();bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);print('laden',round(time.time()-t0,1),flush=True);uit=sys.argv[2]
TMP=os.path.join(K,'_tmp%d.png'%os.getpid())
def render(s,spp,pct,vak=None,proef=False):
    s.cycles.sampling_pattern='TABULATED_SOBOL' if proef else 'AUTOMATIC'   # proefbeeld: vast ruispatroon, los van het vorige beeld in de rij
    r=s.render;r.resolution_percentage=pct;s.cycles.samples=spp;r.use_border=r.use_crop_to_border=vak is not None
    if vak:r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=vak
    r.filepath=TMP;bpy.ops.render.render(write_still=True,scene=s.name);im=Image.open(TMP).convert('RGB');im.load();return im
for j in sys.argv[3:]:
    sn,cam,spp,naam=j.split(':');cam=int(cam);spp=int(spp);t=time.time();s=bpy.data.scenes[sn] if sn in bpy.data.scenes else bpy.context.scene;bpy.context.window.scene=s
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(f'Camera {cam} '))
    r=s.render;r.resolution_x,r.resolution_y=(900,1800) if cam==5 else (1500,2000) if cam==6 else (2000,1126);r.use_persistent_data=True;PCT=int(os.environ.get('PCT','70'))
    sleutel=f'{sn}:{cam}:{spp}:{PCT}:p2';doel=f'{uit}/{naam}.png';cf=f'{K}/{naam}.npz'
    pr=np.asarray(render(s,6,20,proef=True)).astype('f4');tp=time.time()-t;vakken=None
    if os.environ.get('ALLEEN_PROEF'):np.savez(cf,p=pr,s=sleutel);print('render',naam,'proefbeeld ververst',flush=True);continue
    if os.path.exists(cf) and os.path.exists(f'{K}/{naam}.png') and not os.environ.get('VOL'):
        c=np.load(cf)
        if str(c['s'])==sleutel and c['p'].shape==pr.shape:
            d=uniform_filter(np.abs(pr-c['p']).max(2),3);m=binary_dilation(d>float(os.environ.get('DREMPEL','5')),iterations=5);h,w=m.shape;l,n=label(binary_dilation(m,iterations=6));vakken=[]
            for q in find_objects(l):vakken.append([q[1].start,q[1].stop,q[0].start,q[0].stop])
            while len(vakken)>3:   # kleinste vak samenvoegen met de voordeligste buur
                vakken.sort(key=lambda v:(v[1]-v[0])*(v[3]-v[2]));a=vakken.pop(0);U=lambda b:[min(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3])];O=lambda b:(b[1]-b[0])*(b[3]-b[2])
                i=min(range(len(vakken)),key=lambda i:O(U(vakken[i]))-O(vakken[i]));vakken[i]=U(vakken[i])
            deel=sum((v[1]-v[0])*(v[3]-v[2]) for v in vakken)/(w*h)
            if deel>.7:vakken=None
    if vakken is None:im=render(s,spp,PCT);wat='alles'
    else:
        im=Image.open(f'{K}/{naam}.png').convert('RGB');W,H=im.size
        for x0,x1,y0,y1 in vakken:
            X0,X1,Y0,Y1=round(x0*W/w),round(x1*W/w),round(y0*H/h),round(y1*H/h);q=render(s,spp,PCT,(X0/W,X1/W,1-Y1/H,1-Y0/H));mk=np.zeros((H,W),'f4')
            n=Image.fromarray(((np.kron(m[y0:y1,x0:x1],np.ones((2,2)))>0)*255).astype('u1')).resize(q.size,Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
            e=np.asarray(n).astype('f4').copy();b=10;f=lambda k,a_,z_:np.minimum(1,np.minimum(np.arange(k) if a_ else np.full(k,b),np.arange(k)[::-1] if z_ else np.full(k,b))/b)
            e*=f(q.width,X0>0,X1<W)[None,:]*f(q.height,Y0>0,Y1<H)[:,None];im.paste(q,(X0,Y0),Image.fromarray(e.astype('u1')))
        wat=f'{deel*100:.0f}% in {len(vakken)} vak(ken)' if vakken else 'niets veranderd'
    im.save(doel);im.save(f'{K}/{naam}.png');np.savez(cf,p=pr,s=sleutel);print('render',naam,wat,'| proef',round(tp,1),'| totaal',round(time.time()-t,1),'s',flush=True)
if os.path.exists(TMP):os.remove(TMP)
