import bpy,numpy as np
from PIL import Image
D='/home/user/tuin-online/assets/';i=bpy.data.images.load('/tmp/claude-0/s/991619665882/scratchpad/assets/sky.hdr');w,h=i.size
a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1,:,:3]
print('gem',a.mean((0,1)),a[:h//2].mean((0,1)),a.max())
def rgbe(p,x):
    m=x.max(-1);e=np.where(m>1e-9,np.ceil(np.log2(np.maximum(m,1e-9))),-128);s=np.where(m>1e-9,256/2.0**e,0);o=np.zeros((*m.shape,4),'u1');o[...,:3]=np.clip(x*s[...,None],0,255);o[...,3]=np.where(m>1e-9,e+128,0)
    open(p,'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n'%x.shape[:2]+o.tobytes())
s=a.reshape(128,h//128,256,w//256,3).mean((1,3))
day=np.array([.96,1,1.07]);eve=np.array([.42,.60,1.0])*.27
rgbe(D+'lucht_dag.hdr',s*day);rgbe(D+'lucht_avond.hdr',s*eve)
b=a.reshape(1024,h//1024,2048,w//2048,3).mean((1,3));k=b.max();print('schaal',float(k))
# achtergrond opgeslagen als sRGB van radiance/2
for n,t in(('dag',day/2),('avond',eve*1.6)):
    x=np.clip(b*t,0,1);x=np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055);Image.fromarray((x*255+.5).astype('u1')).save(D+f'lucht_{n}.webp',quality=88)
O='/home/user/tuin/';B=D+'beelden/'
for s_,d in(('1_achter_in_de_tuin','nu_1'),('terras_zoals_schets','terras_1'),('terras_ooghoogte','terras_2'),*[(x,'v1_%d'%(k+1)) for k,x in enumerate(('ontwerp_1_avond','ontwerp_2_dag','ontwerp_3_vanaf_terras','ontwerp_4_pad_langs_huis','ontwerp_5_bovenaanzicht'))],*[(x,'v2_%d'%(k+1)) for k,x in enumerate(('v2_1_avond','v2_2_dag','v2_3_overkapping_avond','v2_4_onder_de_overkapping','v2_5_doorgang','v2_6_bovenaanzicht'))]):
    Image.open(O+s_+'.png').convert('RGB').save(B+d+'.webp',quality=84)
