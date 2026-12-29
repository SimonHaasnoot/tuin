"""Lichtplantekening: bovenaanzicht bij avond met alle lampen per groep."""
import json
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
O='/home/user/tuin/';K=2
im=Image.open(O+'v6_11_licht_basis.png').convert('RGB');W,H=im.size;pm=H/30;PW,PL=10.85,27.3
P=lambda x,y:((x-PW/2)*pm+W/2,H/2-(y-PL/2)*pm)
x0,y0=P(-.9,24.4);x1,y1=P(11.3,5.9);z=1500/(y1-y0)
c=im.crop((int(x0),int(y0),int(x1),int(y1)));c=c.resize((int(c.width*z),1500),Image.LANCZOS);c=ImageEnhance.Brightness(c).enhance(1.25)
B=Image.new('RGB',(c.width+760,1500),(24,27,30));B.paste(c,(0,0));d=ImageDraw.Draw(B)
F=lambda s,w='Medium':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
KL=dict(route=(120,200,255),zit=(255,190,90),sfeer=(150,230,120),stroom=(255,120,170),water=(90,225,215));q=lambda x,y:((P(x,y)[0]-x0)*z,(P(x,y)[1]-y0)*z)
def sym(p,g,r=11):
    x,y=p;d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=(20,22,24))
    if g=='sfeer':d.polygon([(x,y-r),(x+r,y+r*.8),(x-r,y+r*.8)],fill=KL[g])
    elif g=='stroom':d.polygon([(x,y-r*1.15),(x+r*1.15,y),(x,y+r*1.15),(x-r*1.15,y)],fill=KL[g])
    elif g=='water':d.rectangle((x-r,y-r*.38,x+r,y+r*.38),fill=KL[g]);d.rectangle((x-r*.38,y-r,x+r*.38,y+r),fill=KL[g])
    elif g=='zit':d.rectangle((x-r*.8,y-r*.8,x+r*.8,y+r*.8),fill=KL[g])
    else:d.ellipse((x-r,y-r,x+r,y+r),fill=KL[g])
L=json.load(open('exp/lichtplan7.json'))
L+=[['route',7.1,17.35],['zit',4.915,10.45],['zit',4.915,12.35]]
for g,x,y in L:sym(q(x,y),g)
X=c.width+50;y=40;d.text((X,y),'Licht, stroom en water',font=F(46,'SemiBold'),fill=(245,240,230));y+=76
T=[('route','Route','Gaat aan bij schemer',['10 padlampen, schijnen alleen omlaag','Licht onder de traptreden','Lamp met sensor bij de voordeur van','de gang en bij de schuurdeur']),
 ('zit','Zitplekken','Dimbaar, alleen aan als je er zit',['Licht onder de ronde bank','2 wandlampen op het terras','Tafellamp en lantaarn, oplaadbaar','Verborgen strips onder de overkapping','Hanglamp en 2 spots langs de gevel']),
 ('sfeer','Sfeer','Gaat laat op de avond uit',['5 spots bij de boompjes van de vuurplek','2 spots onder de leibomen','1 spot bij de meerstammige boom','2 kleine spots bij de leiperen']),
 ('stroom','Stroom','Spatwaterdicht, op een eigen groep',['Vuurplek, schuur, overkapping en terras']),
 ('water','Water','Regenwater van het dak',['Tank onder het grind bij de overkapping','Kraan bij de moestuin'])]
for g,n,s,r in T:
    sym((X+14,y+22),g,14);d.text((X+48,y),n,font=F(36,'SemiBold'),fill=KL[g]);y+=52;d.text((X+48,y),s,font=F(26,'Regular'),fill=(190,190,185));y+=46
    for a in r:d.text((X+48,y),a,font=F(27),fill=(238,236,230));y+=37
    y+=26
for a in('Alle lampen warm wit: 2700 K,','bij het vuur 2200 K.','Aantallen en plekken zijn een voorstel.'):d.text((X,y),a,font=F(26,'Regular'),fill=(190,190,185));y+=38
B.save(O+'v6_11_licht_en_aansluitingen.png');print(B.size)
