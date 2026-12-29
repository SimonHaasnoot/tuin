"""Zonuren per plek. Voorkant = oost, dus -Y oost, +Y west, -X zuid (straat), +X noord (buren). Midden-Nederland."""
import bpy,sys,math
from mathutils import Vector
MX,MY=(1.8,15.3) if len(sys.argv)<3 or sys.argv[2]!='nieuw' else (10.33,20.3)
LAT,LON=52.1,5.2
def zon(doy,utc):
    g=2*math.pi/365*(doy-1+(utc-12)/24)
    eq=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    d=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    h=math.radians((utc*60+eq+4*LON)/4-180);p=math.radians(LAT)
    E=-math.cos(d)*math.sin(h);N=math.cos(p)*math.sin(d)-math.sin(p)*math.cos(d)*math.cos(h);Z=math.sin(p)*math.sin(d)+math.cos(p)*math.cos(d)*math.cos(h)
    return Vector((N,-E,Z))
if 'dicht' in sys.argv:
    for o in list(bpy.data.objects):
        if o.name.startswith(('Parasoldoek','Parasolframe')):bpy.data.objects.remove(o)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.data.scenes['Dag'];bpy.context.window.scene=sc;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
z=-(bpy.data.objects['Zon'].matrix_world.to_3x3()@Vector((0,0,-1)));print('ZON nu in model: hoogte',round(math.degrees(math.asin(z.z)),1),'azimut',round(math.degrees(math.atan2(-z.y,z.x))%360,1))
b=min((( (zon(d,u/12)-z).length,d,u/12+2) for d in range(100,240) for u in range(12*8,12*17)));print('ZON lijkt op dag',b[1],'om',f'{int(b[2])}:{int(b[2]%1*60):02d} zomertijd, afwijking',round(b[0],3))
PL={'eettafel':(8.90,14.86,.95),'terras bij de treden':(6.6,14.6,.6),'overkapping loungebank':(4.45,11.4,.7),'overkapping wandbank':(.60,11.2,.85),'moestuin bak 1':(10.2,19.4,.68),'moestuin bak 2':(10.2,21.3,.76),'hangmat':(1.3,18.1,.65),'gazon':(5.4,19.6,.0)}
def vrij(p,d):
    o=Vector(p)
    for _ in range(12):
        ok,l,n,i,ob,m=sc.ray_cast(dg,o,d)
        if not ok:return 1
        me=ob.data;mt=''
        try:mt=ob.evaluated_get(dg).data.materials[ob.evaluated_get(dg).data.polygons[i].material_index].name
        except Exception:pass
        if mt.startswith(('Glas','Lichtstraatglas','Vlam')):o=l+d*.01;continue
        return 0
    return 0
J=[(-.3,-.3),(.3,-.3),(0,0),(-.3,.3),(.3,.3)]
for nm,doy,tz in(('21 juni',172,2),('21 maart/september',264,2),('1 mei / 12 aug',121,2)):
    print('---',nm)
    for k,(x,y,h) in PL.items():
        s=[];u=3.
        while u<20:
            d=zon(doy,u)
            if d.z>.02:s.append((u+tz,sum(vrij((x+a*.8,y+c*.8,h),d) for a,c in J)/5))
            u+=1/3
        per=[];cur=None
        for t,f in s+[(99,0)]:
            if f>=.5:cur=cur or [t,t];cur[1]=t+1/3
            elif cur:per.append(cur);cur=None
        F=lambda t:f'{int(t)}:{int(round(t%1*60/20)*20)%60:02d}'
        print(f'{k:24}',round(sum(f for _,f in s)/3,1),'uur |',', '.join(F(a)+'-'+F(b_) for a,b_ in per))
