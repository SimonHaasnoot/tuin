"""Inkijk vanuit appartementen op 100 m aan de straatkant (-X): deel van de zichtlijnen dat een hoofd raakt."""
import bpy,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);sc=bpy.data.scenes['Dag'];bpy.context.window.scene=sc
T=float(sys.argv[2]) if len(sys.argv)>2 else 0     # bovenkant leibomen
Y2=float(sys.argv[3]) if len(sys.argv)>3 else 0
if T:
    for o in bpy.data.objects:
        if o.name.startswith('Leiboom'):o.scale=(1,1,T/2.62)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
Z=-.24
PL={'vuurplek, kant straat':(1.5,21.3,Z+1.2),'vuurplek, kant oprit':(3.3,22.8,Z+1.2),'hangmat':(1.3,18.1,.65),'eettafel zittend':(6.98,14.69,1.2),'eettafel staand':(6.98,14.69,1.7),'loungebank terras':(10.0,14.4,1.05),'overkapping bank':(4.45,11.4,1.05),'gazon staand':(5.4,19.6,Z+1.7),'binnen, zitbank':(10.0,11.0,1.1)}
def vrij(o,p):
    p=Vector(p);d=(o-p).normalized();q=Vector(p)
    for _ in range(20):
        ok,l,n,i,ob,m=sc.ray_cast(dg,q,d,distance=60)
        if not ok:return 1
        try:e=ob.evaluated_get(dg).data;mt=e.materials[e.polygons[i].material_index].name
        except Exception:mt=''
        if mt.startswith(('Glas','Lichtstraatglas','Vlam')):q=l+d*.01;continue
        return 0
    return 0
print(f"{'plek':24}"+' '.join(f'{k+1}e' .rjust(5) for k in range(3,7)))
for k,(x,y,z) in PL.items():
    r=[]
    for v in range(3,7):
        n=[vrij(Vector((-100,yy,v*3.0+1.6)),(x+a,y+c,z+h)) for yy in range(-25,66,6) for a in(-.35,.35) for c in(-.35,0,.35) for h in(-.12,0,.12)]
        r.append(sum(n)/len(n))
    print(f'{k:24}'+' '.join(f'{q*100:4.0f}%' for q in r))
