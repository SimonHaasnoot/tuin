import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=1024;t=np.linspace(0,1,200);w=.5*np.sin(np.pi*t**.85)**.8*(1-.12*t);top=[(S*(.01+.98*a),S*(.5-b*.97)) for a,b in zip(t,w)];bot=[(x,S-y) for x,y in top[::-1]]
al=Image.new('L',(S,S),0);ImageDraw.Draw(al).polygon(top+bot,fill=255);al=al.filter(ImageFilter.GaussianBlur(3))
c=Image.new('L',(S,S),212);d=ImageDraw.Draw(c);d.line([(0,S/2),(S,S/2)],fill=255,width=16)
for i in range(1,9):
    x=S*(.04+.1*i)
    for sg in(-1,1):d.line([(x,S/2),(x+S*.10,S/2+sg*S*.2),(x+S*.17,S/2+sg*S*.42)],fill=246,width=8)
c=c.filter(ImageFilter.GaussianBlur(5));g=np.random.default_rng(2);n=np.asarray(Image.fromarray((g.random((24,24))*255).astype('u1')).resize((S,S),3),'f')/255;a=np.clip(np.asarray(c,'f')*(.88+.2*n),0,255).astype('u1')
Image.merge('RGBA',(Image.fromarray(a),)*3+(al,)).resize((256,256),Image.LANCZOS).save('/home/user/tuin-online/assets/tex/blad.webp',quality=88,exact=True)
