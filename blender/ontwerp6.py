# ================= TUINONTWERP (uitgevoerd vanuit build.py; alle maten in meters)
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import Voronoi
OT='Ontwerp'
R_=random.Random(42)
# ---------- materialen
def m_corten():
    m,N,L,b=mat('Cortenstaal',srgb(140,72,40),.85);g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=9
    L.new(g.outputs['Position'],n.inputs['Vector']);r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=(*srgb(92,46,28),1);e[1].position=.68;e[1].color=(*srgb(176,98,54),1)
    L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color']);M['Corten']=m
m_corten()
pbr('Aarde','coast_sand_01',1.5,(.20,.15,.115),vs=.8);pbr('Grind basis','coast_sand_01',.8,(.42,.44,.50),vs=1.2)
def m_stone(name,c1,c2,rough,rnd=True):
    m,N,L,b=mat(name,c1,rough);oi=N.new('ShaderNodeObjectInfo');g=N.new('ShaderNodeNewGeometry');x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*c1,1);x.inputs[7].default_value=(*c2,1)
    L.new(oi.outputs['Random'] if rnd else g.outputs['Random Per Island'],x.inputs[0]);L.new(mul(N,L,x.outputs[2],1,noise_tint(N,L,4 if rnd else 2.2,.72,1.18,8)),b.inputs['Base Color'])
    if not rnd:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=8;L.new(g.outputs['Position'],n.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.012;bp.inputs['Strength'].default_value=.6;L.new(n.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    M[name]=m
m_stone('Kiezel',srgb(112,114,120),srgb(188,186,182),.75);m_stone('Flagstone',srgb(128,121,113),srgb(184,170,150),.7,False)
m_wood('Ceder',(1.0,.66,.42));m_wood('Tuinhout',(.80,.58,.42));m_wood('Teak',(.85,.58,.38))
for n,a,b_,t in (('Lavendelblad',(88,108,84),(142,156,124),.3),('Lavendelbloem',(98,74,140),(160,136,196),.25),('Bloem roze',(168,72,132),(222,140,184),.3),('Bloem wit',(206,204,190),(244,242,234),.3),('Siergras',(82,108,52),(158,168,96),.4),('Festuca',(84,112,112),(140,164,160),.3),('Pluim',(176,154,118),(222,204,170),.45),('Hosta',(74,116,54),(142,176,92),.4),('Struik',(34,62,28),(84,116,52),.3),('Boomblad',(62,96,36),(132,158,68),.45),('Groente',(64,120,34),(140,182,70),.45),('Gazon',(48,90,28),(108,150,58),.4),('Sedum',(84,108,48),(150,142,72),.3)):m_leaf(n,srgb(*a),srgb(*b_),t)

simple('Boomschors',(196,186,170),.8);simple('Hangmatdoek',(226,220,204),.9);simple('Touw',(206,196,172),.9);simple('Houtblok',(52,38,30),.95)
def m_flame():
    m=bpy.data.materials.new('Vlam')
    if m.node_tree is None:m.use_nodes=True
    N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');at=N.new('ShaderNodeAttribute');at.attribute_name='tint';r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=(1,.50,.10,1);e[1].color=(1,.07,.005,1);e.new(.45).color=(1,.24,.02,1)
    em=N.new('ShaderNodeEmission');em.inputs[1].default_value=2.6;t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');p=N.new('ShaderNodeMapRange');p.inputs[1].default_value=.15;p.inputs[2].default_value=1;p.inputs[3].default_value=.35;p.inputs[4].default_value=1
    L.new(at.outputs['Fac'],r.inputs[0]);L.new(r.outputs[0],em.inputs[0]);L.new(at.outputs['Fac'],p.inputs[0]);L.new(p.outputs[0],x.inputs[0]);L.new(em.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);M['Vlam']=m
m_flame()
simple('Split basis',(176,156,126),.95);m_stone('Kiezel beige',srgb(196,174,142),srgb(232,218,194),.8);simple('Kussen bruin',(120,86,64),.95);simple('Kussen zand',(178,152,122),.95);simple('Vuurschaal',(38,36,36),.55,.6);simple('Lavasteen',(30,28,28),.95);simple('Zwerfkei',(112,106,100),.9)
simple('Schors hout',(92,70,52),.95);simple('Kops hout',(196,158,112),.85);simple('Wand licht',(214,208,198),.9);simple('Bank linnen',(168,162,150),.95)
# ---------- vlakken en krommen
def spline(P,closed=False,d=.09):
    P=[np.array(p,float) for p in P];n=len(P);out=[]
    for i in range(n if closed else n-1):
        g=(lambda k:P[k%n]) if closed else (lambda k:P[min(max(k,0),n-1)]);a,b,c,e=g(i-1),g(i),g(i+1),g(i+2);k=max(2,int(np.linalg.norm(c-b)/d))
        for j in range(k):t=j/k;out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3))
    if not closed:out.append(P[-1])
    return [tuple(p) for p in out]
def dens(P,d=.1):
    o=[]
    for a,b in zip(P,P[1:]+P[:1]):
        k=max(1,int(math.dist(a,b)/d));o+=[(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for j in range(k)]
    return o
def pip(P,X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float);r=np.zeros(X.shape,bool)
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
        if y0==y1:continue
        r^=((y0>Y)!=(y1>Y))&(X<(x1-x0)*(Y-y0)/(y1-y0)+x0)
    return r
def area(P):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1])))/2
def region(name,polys,inside,mt,zf,step=.2,c=OT):
    V=[];E=[]
    for P in polys:
        k=len(V);V+=[Vector(p) for p in P];E+=[(k+i,k+(i+1)%len(P)) for i in range(len(P))]
    xs=[v.x for v in V];ys=[v.y for v in V];gx,gy=np.meshgrid(np.arange(min(xs)+step/2,max(xs),step),np.arange(min(ys)+step/2,max(ys),step));k=inside(gx.ravel(),gy.ravel());V+=[Vector((float(a),float(b))) for a,b in zip(gx.ravel()[k],gy.ravel()[k])]
    vc,_,F,*_r=delaunay_2d_cdt(V,E,[],0,1e-4)
    ct=np.array([[sum(vc[i].x for i in f)/len(f),sum(vc[i].y for i in f)/len(f)] for f in F]);ok=inside(ct[:,0],ct[:,1]);F=[f for f,o in zip(F,ok) if o]
    me=bpy.data.meshes.new(name);me.from_pydata([(v.x,v.y,zf(v.x,v.y)) for v in vc],[],F);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if sum(f.normal.z for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free();l=me.uv_layers.new(name='UVMap')
    for lp in me.loops:l.data[lp.index].uv=me.vertices[lp.vertex_index].co.xy
    me.materials.append(M[mt]);me.shade_smooth();o=bpy.data.objects.new(name,me);coll(c).objects.link(o);return o
def corten(name,P,top,closed=True,bot=-.42,t=.012):
    n=len(P);nr=[]
    for i in range(n):
        a=P[(i-1)%n] if closed or i else P[i];b=P[(i+1)%n] if closed or i<n-1 else P[i];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;nr.append((-dy/l*t/2,dx/l*t/2))
    A=[(p[0]+q[0],p[1]+q[1]) for p,q in zip(P,nr)];B_=[(p[0]-q[0],p[1]-q[1]) for p,q in zip(P,nr)];mb=MB()
    for i in range(n if closed else n-1):
        j=(i+1)%n
        mb.poly([(*A[j],bot),(*A[i],bot),(*A[i],top),(*A[j],top)],'Corten');mb.poly([(*B_[i],bot),(*B_[j],bot),(*B_[j],top),(*B_[i],top)],'Corten');mb.poly([(*A[i],top),(*B_[i],top),(*B_[j],top),(*A[j],top)],'Corten')
    return mb.obj(name,OT)
# ---------- INDELING
G0=-(NST+1)*RIS
PC=(2.95,21.32);PR=1.75;RB=1.87;HZ=.02          # RB: achterkant bank, HZ: hoogte rond de hangmat
PHE=spline([(3.58,16.46),(3.66,17.0),(3.50,17.6),(3.10,18.3),(2.65,18.95),(2.1,19.45),(1.5,19.75),(.9,19.93),(.53,20.0)]);PH=PHE+[(.53,16.44)]
circ=lambda r,n=72:[(PC[0]+r*math.cos(2*math.pi*i/n),PC[1]+r*math.sin(2*math.pi*i/n)) for i in range(n)]
fr_=lambda a,b,off=0,n=14:[(a+(b-a)*i/n,tfront(a+(b-a)*i/n,off)) for i in range(n+1)]
FXI=10.74
P1=fr_(8.13,10.70,.012)+[(FXI,18.0)]+spline([(FXI,18.0),(9.8,18.28),(8.95,18.22),(8.38,17.93),(8.13,17.48)])[1:]
P3=spline([(9.24,20.72),(8.98,20.86),(8.70,20.58),(8.32,19.7),(8.06,18.8),(8.02,18.1),(8.13,17.54)])+spline([(8.13,17.54),(8.38,17.94),(8.95,18.23)])[1:]+spline([(8.95,18.23),(9.20,18.62),(9.30,19.4),(9.31,20.1),(9.24,20.72)])[1:-1]
P9=spline([(.53,13.82),(1.3,13.80),(2.0,13.98),(2.56,14.38),(2.88,15.0),(3.02,15.7),(2.98,16.15),(2.72,16.36)])+[(1.6,16.37),(.53,16.37)]
_op=lambda f_,o:(TM+(TR+o)*math.cos(f_),TCY+(TR+o)*math.sin(f_))
_fi=lambda o:math.acos((SXA-.015-TM)/(TR+o))
P4=[_op(f_,.012) for f_ in np.linspace(_fi(.012),math.pi,40)]+[(5.035,12.985),(TM-TR-.79,12.985)]+[_op(f_,.79) for f_ in np.linspace(math.pi,_fi(.79),44)]
P5=[(.53,7.05),(.86,7.05),(.86,13.1),(.72,13.4),(.53,13.4)]
P7=spline([(1.97,16.60),(2.8,16.55),(3.36,16.70),(3.46,17.12),(3.05,17.52),(2.35,17.54),(1.94,17.2)],True)
aA=[(PC[0]+q*math.cos(a),PC[1]+q*math.sin(a)) for a in np.linspace(math.radians(78),math.radians(-22),36) for q in [RB+.04 if a>math.radians(31) else PR+.03]]
P8=[(7.15,23.55),(3.0,23.60)]+aA+spline([aA[-1],(4.9,20.98),(5.6,20.92),(6.25,21.02),(6.7,21.4),(7.0,21.95),(7.15,22.6),(7.15,23.3)])[1:]
PL_={'Bak 1 terras':(P1,.14),'Bak 9 schaduwtuin':(P9,.16),'Bak 3 schutting':(P3,.10),'Bak 4 terrashoek':(P4,.12),'Bak 7 lavendel':(P7,HZ+.10),'Bak 8 siergrassen':(P8,-.02)}
LAWN=spline([(3.62,16.55),(3.98,17.05),(4.55,17.66),(5.4,18.16),(6.12,18.72),(6.62,19.5),(6.80,20.3),(6.72,20.95),(6.45,21.2)])+[(5.6,21.2),(4.9,21.2)]+[(PC[0]+(PR+.012)*math.cos(a),PC[1]+(PR+.012)*math.sin(a)) for a in np.linspace(math.radians(-22),math.radians(-116),24)]+[(1.7,19.3),(3.0,17.3)]
def ovaal(x,y,a,b,rot,n=22):return [(x+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot),y+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot)) for t in [2*math.pi*k/n for k in range(n)]]
S2=(.215,6.80,5.015,12.90);xs=2.28;xi=.36;YS=9.0                        # tegen de zijgevel: x0,y0,x1,y1; scheiding schuurtje/overkapping
S2P=[(S2[0]-.02,S2[1]-.02),(S2[2]+.02,S2[1]-.02),(S2[2]+.02,S2[3]+.045),(S2[0]-.02,S2[3]+.05)]
KL=spline([(9.67,22.9),(8.85,22.55),(8.0,21.8),(7.52,20.8),(7.32,19.7),(6.80,18.70),(5.95,17.85),(4.98,17.28),(4.22,16.45),(3.80,15.5),(3.42,14.5),(2.75,13.68),(1.98,13.22),(1.58,12.3),(1.55,10.5),(1.55,8.5),(1.42,6.95)],d=.05);KL3=[(9.63,20.95),(9.63,20.3),(9.62,19.6),(9.55,18.9)];KL2=spline([(7.87,23.45),(7.86,23.0),(7.95,22.35)],d=.05)
def verh(x,y):return G0*ss(11.8,16.4,y)*(1-ss(20.2,22.9,y)*ss(5.3,6.6,x))
terP=[(TX0+.02,HY1)]+fr_(TX0+.02,TX1-.02,-.05,70)+[(TX1-.02,HY1)];trP=[(SXA+.02,HY1+2)]+fr_(SXA+.02,SXB-.02,NST*TREAD-.05,12)+[(SXB-.02,HY1+2)]
RND=[(.5,6.8),(3.08,6.8),(3.08,6.78),(5.02,6.78),(5.02,HY1),(FXI,HY1),(FXI,23.24),(8.44,23.24),(8.44,23.62),(.5,23.62)]
def inP(x,y):
    r=np.zeros(np.shape(x),bool)
    for P,_ in PL_.values():r|=pip(P,x,y)
    return r
blok=lambda x,y:pip(terP,x,y)|pip(trP,x,y)|(np.hypot(np.asarray(x)-PC[0],np.asarray(y)-PC[1])<PR)|inP(x,y)|pip(S2P,x,y)|pip(PH,x,y)
hoekP=lambda x,y:((np.asarray(y)>20.6)&(np.asarray(x)<3.3))|((np.asarray(y)>19.4)&(np.asarray(x)<1.85))
polysA=[dens(RND)]+[dens(P) for P,_ in PL_.values()]+[circ(PR),dens(terP),dens(trP),dens(S2P),dens(PH)]
_in=[(.5,6.75),(5.03,6.75),(5.03,HY1),(PW-.03,HY1),(PW-.03,OY0),(8.44,OY0),(8.44,23.62),(.5,23.62)]
region('Ondergrond ontwerp',[dens(_in,.3),circ(PR-.02)],lambda x,y:pip(_in,x,y)&~(np.hypot(x-PC[0],y-PC[1])<PR-.02),'Aarde',lambda x,y:verh(x,y)-.07,.3)
_uit=[(-.02,6.75),(.49,6.75),(.49,23.63),(8.44,23.63),(8.44,OY0),(-.02,OY0)];region('Haagstrook',[dens(_uit,.3)],lambda x,y:pip(_uit,x,y),'Aarde',lambda x,y:-.01,.25)
grind=region('Grind',polysA+[dens(LAWN)],lambda x,y:pip(RND,x,y)&~blok(x,y)&~pip(LAWN,x,y)&~hoekP(x,y),'Grind basis',lambda x,y:verh(x,y)-.004+.006*mn.noise(Vector((x*3,y*3,1))),.2)
gazon=region('Gazon',polysA+[dens(LAWN)],lambda x,y:pip(LAWN,x,y)&~blok(x,y),'Bodem',lambda x,y:verh(x,y)+.012+.012*mn.noise(Vector((x*.8,y*.8,4))),.15)
hoog=region('Gazon hoog',[dens(PH),dens(P7)],lambda x,y:pip(PH,x,y)&~pip(P7,x,y),'Bodem',lambda x,y:HZ-.02+.012*mn.noise(Vector((x*.8,y*.8,4))),.15)
corten('Keerrand hangmat',PH,HZ+.035);split=region('Split vuurplek',[circ(PR-.004)],lambda x,y:np.hypot(x-PC[0],y-PC[1])<PR,'Split basis',lambda x,y:G0+.004+.006*mn.noise(Vector((x*3,y*3,1))),.15);corten('Rand vuurplek',circ(PR+.004),G0+.03,bot=-.4,t=.008)
hk=region('Hoeken vuurkuil',polysA,lambda x,y:pip(RND,x,y)&~blok(x,y)&hoekP(x,y)&~pip(LAWN,x,y),'Aarde',lambda x,y:G0+.01,.2)
for n,(P,top) in PL_.items():
    region(n+' aarde',[P],lambda x,y,P=P:pip(P,x,y),'Aarde',lambda x,y,top=top:top-.05+.02*mn.noise(Vector((x*2,y*2,2))),.2);corten(n+' corten',P,top)
corten('Keerrand haag',[(3.05,6.9)][:0]+[(.5,13.45),(.5,16),(.5,23.62),(4,23.62),(7.26,23.62)],.02,False)
ln=LAWN[:LAWN.index((5.6,21.2))];corten('Gazonrand corten',ln,-.205,False,-.36,.006)
print('ONTWERP gazon m2',round(sum(p.area for p in gazon.data.polygons),1),'+ hoog',round(sum(p.area for p in hoog.data.polygons),1),'grind/pad m2',round(sum(p.area for p in grind.data.polygons),1),'beplanting m2',round(sum(area(P) for P,_ in PL_.values()),1),'vuurplek doorsnede',2*PR)
# ---------- flagstones: onregelmatige platen in het grind
r=random.Random(8);pts=[];cum=0;last=None;nx=0;side=1
for a,b in list(zip(KL,KL[1:]))+list(zip(KL2,KL2[1:])):
    cum+=math.dist(a,b)
    if cum>=nx:
        dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);n_=(-dy/l,dx/l);o=side*r.uniform(.14,.27);side*=-1;pts.append((a[0]+n_[0]*o,a[1]+n_[1]*o));nx=cum+r.uniform(.40,.56)
        for s_ in (-1,1):pts.append((a[0]+n_[0]*s_*1.02+r.gauss(0,.05),a[1]+n_[1]*s_*1.02+r.gauss(0,.05)))
RP=(3.45,13.52);vo=Voronoi(np.array(pts));KA=np.array(KL);mb=MB();nst=0
for i in range(0,len(pts),3):
    reg=vo.regions[vo.point_region[i]]
    if -1 in reg or not reg:continue
    Q=[Vector(vo.vertices[k]) for k in reg];c=Vector(pts[i]);Q.sort(key=lambda q:math.atan2(q.y-c.y,q.x-c.x));Q=[c+(q-c)*min(1,.62/max(.01,(q-c).length)) for q in Q]
    # rand verdichten, krimpen en ruw maken
    D_=[]
    for a,b in zip(Q,Q[1:]+Q[:1]):
        k=max(1,int((b-a).length/.07));D_+=[a.lerp(b,j/k) for j in range(k)]
    m_=len(D_);D_=[(D_[(j-1)%m_]+D_[j]*2+D_[(j+1)%m_])/4 for j in range(m_)]
    S=[];
    for q in D_:v_=q-c;S.append(c+v_*(1-.045/max(.1,v_.length))+Vector((mn.noise(Vector((q.x*9,q.y*9,1))),mn.noise(Vector((q.x*9,q.y*9,5)))))*.014)
    if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any() or pip(LAWN,[q.x for q in S],[q.y for q in S]).any():
        S=[c+(q-c)*.80 for q in S]
        if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any():continue
    if min(math.dist(q,RP) for q in S)<.33 or pip([q[:] for q in S],[RP[0]],[RP[1]])[0]:continue
    z=lambda q:verh(q.x,q.y)+.026;S3=[Vector((q.x,q.y,z(q))) for q in S];I3=[Vector((*(c.xy+(q-c)*.965),z(q)+.004)) for q in S]
    mb.poly(I3,'Flagstone')
    for j in range(m_):k=(j+1)%m_;mb.poly([S3[j],S3[k],I3[k],I3[j]],'Flagstone');mb.poly([S3[j]-Vector((0,0,.05)),S3[k]-Vector((0,0,.05)),S3[k],S3[j]],'Flagstone')
    nst+=1
mb.obj('Flagstones',OT,smooth=True)
def pebble(i,mt='Kiezel'):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.011);sx,sy,sz=1+.35*math.sin(i*2.1),1,.62
    for v in bm.verts:v.co=Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))*(1+.25*mn.noise(v.co*90+Vector((i,0,0))))
    me=bpy.data.meshes.new(f'{mt}{i}');bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.materials.append(M[mt]);return me
scatter(grind,'Kiezels',src('Kiezels',[pebble(i) for i in range(6)]),2300,.6,1.45,31,vis=.03,tilt=1.)
scatter(gazon,'Gazon gras',src('Gazonpollen',[tuft(f'gazon{i}',44,.055,900+i,'Gazon',.045,.0016) for i in range(5)]),1500,.7,1.15,32,vis=.05)
scatter(split,'Split beige',src('Splitstenen',[pebble(i,'Kiezel beige') for i in range(6)]),3000,.5,1.05,34,vis=.03,tilt=1.);scatter(hoog,'Gazon gras hoog',src('Gazonpollen hoog',[tuft(f'gazonh{i}',44,.055,900+i,'Gazon',.045,.0016) for i in range(5)]),1500,.7,1.15,35,vis=.05)
def wuv(k,P):
    h=max(range(3),key=lambda i:max(p[i] for p in P)-min(p[i] for p in P));o=[i for i in range(3) if i!=h];c=wuv.i;q=[(p[h],p[o[0]]+p[o[1]]) for p in P];m0=min(a[1] for a in q);m1=max(a[1] for a in q);return [((c+.05+.9*(a[1]-m0)/max(1e-6,m1-m0))/8,a[0]/1.9+wuv.s) for a in q]
wuv.i=0;wuv.s=0
def wb(mb,a,b,mt,rot=None):wuv.i=R_.choice((0,1,2,3,4,6,7));wuv.s=R_.random();mb.box(a,b,mt,wuv,rot)
simple('Kussen',(214,206,190),.95);simple('Kussen groen',(98,108,82),.95);simple('Kleed',(186,176,156),.98);simple('Werkblad',(44,45,48),.35);simple('Kamado',(28,58,44),.25);simple('Terracotta',(166,98,68),.85)
m,N,L,b=mat('Lampglas',srgb(255,226,180),.3);b.inputs['Emission Color'].default_value=(1,.62,.28,1);b.inputs['Emission Strength'].default_value=2.2;M['Lampglas']=m
def bol(name,c,rad,mt,sz=1.):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=rad)
    for v in bm.verts:v.co.z*=sz
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.materials.append(M[mt]);me.shade_smooth();o=bpy.data.objects.new(name,me);coll(OT).objects.link(o);o.location=c
# ---------- vuurplek met ronde houten bank (naar voorbeeldfoto)
FZ=G0+.012;pt=lambda r_,a,z:(PC[0]+r_*math.cos(a),PC[1]+r_*math.sin(a),z)
A0,A1=math.radians(33),math.radians(233)                 # bank: 200 graden, open naar gazon en huis
def sector(mb,r0,r1,a0,a1,z0,z1,mt,n=40):
    c=R_.choice((0,1,2,3,4,6,7));o=R_.random();U=lambda t,q:((c+.05+.9*t)/8,q/1.9+o);an=[a0+(a1-a0)*k/n for k in range(n+1)]
    for a,b in zip(an,an[1:]):
        la,lb=a*r1,b*r1
        mb.poly([pt(r0,a,z1),pt(r1,a,z1),pt(r1,b,z1),pt(r0,b,z1)],mt,[U(0,la),U(1,la),U(1,lb),U(0,lb)]);mb.poly([pt(r0,b,z0),pt(r1,b,z0),pt(r1,a,z0),pt(r0,a,z0)],mt,[U(0,lb),U(1,lb),U(1,la),U(0,la)])
        mb.poly([pt(r1,a,z0),pt(r1,b,z0),pt(r1,b,z1),pt(r1,a,z1)],mt,[U(0,la),U(0,lb),U(1,lb),U(1,la)]);mb.poly([pt(r0,b,z0),pt(r0,a,z0),pt(r0,a,z1),pt(r0,b,z1)],mt,[U(0,lb),U(0,la),U(1,la),U(1,lb)])
    for a,d in ((a0,1),(a1,-1)):
        q=[pt(r0,a,z0),pt(r1,a,z0),pt(r1,a,z1),pt(r0,a,z1)];w=[U(0,0),U(0,r1-r0),U(1,r1-r0),U(1,0)];mb.poly(q[::d],mt,w[::d])
mb=MB()
for k in range(1,3):sector(mb,1.235,1.262,A0+.03,A1-.03,FZ+.02+k*.112,FZ+.125+k*.112,'Teak')                    # voorkant
sector(mb,1.262,1.80,A0+.04,A1-.04,FZ+.01,FZ+.33,'Staal zwart');sector(mb,1.225,1.80,A0+.02,A1-.02,FZ+.356,FZ+.382,'Teak')   # zitting
for k in range(7):sector(mb,1.80,1.826,A0+.02,A1-.02,FZ+.02+k*.112,FZ+.125+k*.112,'Teak')                     # rug
sector(mb,1.755,RB,A0,A1,FZ+.805,FZ+.835,'Teak')
for a,d in ((A0,1),(A1,-1)):                                                                                  # dichte houten zijkanten
    q0,q1=(a,a+d*.055) if d>0 else (a+d*.055,a)
    for k in range(5):sector(mb,1.20,1.80,q0,q1,FZ+.02+k*.112,FZ+.125+k*.112,'Teak',3)
    sector(mb,1.18,1.84,q0-.008,q1+.008,FZ+.58,FZ+.61,'Teak',3)
for a in np.linspace(A0+.02,A1-.02,8):p=pt(1.84,a,0);mb.cyl((p[0],p[1],FZ-.1),(p[0],p[1],FZ+.80),.022,'Teak',10)
mb.obj('Ronde bank',OT,bevel=.003);mb=MB();sector(mb,1.246,1.258,A0+.05,A1-.05,FZ+.108,FZ+.120,'LED');mb.obj('Licht onder bank',OT)
mb=MB();ns=6;w=(A1-A0-.16)/ns
for k in range(ns):sector(mb,1.24,1.775,A0+.08+k*w+.006,A0+.08+(k+1)*w-.006,FZ+.384,FZ+.475,'Kussen',10)
mb.obj('Zitkussens ronde bank',OT,bevel=.022)
def sierkussen(nm,a,mt,g=.42,r_=1.62,kantel=20,draai=0,n=12):
    v=[];f=[]
    for sd_ in (1,-1):
        b=len(v)
        for i in range(n+1):
            for j in range(n+1):
                x,y=2*i/n-1,2*j/n-1;h=((1-x**4)*(1-y**4))**.42;k=1-.07*(1-abs(x))*0-.06*(1-x*x)*(abs(y)>.99)-.06*(1-y*y)*(abs(x)>.99);v.append((sd_*.085*h,x*g/2*k,y*g/2*k))
        for i in range(n):
            for j in range(n):q=b+i*(n+1)+j;e=(q,q+n+1,q+n+2,q+1);f.append(e if sd_>0 else e[::-1])
    me=bpy.data.meshes.new(nm);me.from_pydata(v,[],f);me.uv_layers.new(name='UVMap');me.materials.append(M[mt]);me.shade_smooth();o=bpy.data.objects.new(nm,me);coll(OT).objects.link(o)
    o.matrix_world=Matrix.Translation(pt(r_,a,FZ+.475+g*.47))@Matrix.Rotation(a+math.radians(draai),4,'Z')@Matrix.Rotation(math.radians(kantel),4,'Y');return o
KK=['Kussen','Kussen bruin','Kussen zand','Kussen','Kussen bruin','Kussen','Kussen zand','Kussen bruin','Kussen zand','Kussen','Kussen bruin','Kussen zand','Kussen'];rr=random.Random(12)
for k,mt in enumerate(KK):sierkussen(f'Sierkussen {k+1}',A0+.20+(A1-A0-.40)*k/(len(KK)-1),mt,(.44,.38,.40)[k%3],1.64-.03*(k%2),rr.uniform(15,24),rr.uniform(-9,9))
# lage stalen vuurschaal
def draai(mb,prf,mt,n=56):
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        for (r0,z0),(r1,z1) in zip(prf,prf[1:]):
            q=[pt(r0,a,FZ+z0),pt(r0,b,FZ+z0),pt(r1,b,FZ+z1),pt(r1,a,FZ+z1)]
            if r0<1e-4:q=q[1:]
            if r1<1e-4:q=q[:3]
            mb.poly(q,mt)
mb=MB();draai(mb,[(.20,0),(.20,.035),(.17,.045),(.24,.075),(.33,.14),(.395,.22),(.42,.30),(.42,.312),(.395,.312),(.37,.25),(.0,.235)],'Vuurschaal');mb.obj('Vuurschaal',OT,smooth=False)
rr=random.Random(4);mb=MB()
for i in range(70):
    a=rr.uniform(0,6.28);q=.35*math.sqrt(rr.random());p=Vector(pt(q,a,FZ+.255+rr.uniform(0,.02)));e=rr.uniform(.018,.034);mb.box((-e,-e*.8,-e*.7),(e,e*.8,e*.7),'Lavasteen',rot=Matrix.Translation(p)@Matrix.Rotation(rr.uniform(0,3),4,'Z')@Matrix.Rotation(rr.uniform(0,3),4,'X'))
mb.obj('Lavastenen',OT,bevel=.008);cz=FZ+.34
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
for v in bm.verts:v.co=Vector((v.co.x*.34,v.co.y*.24,v.co.z*.20))*(1+.28*mn.noise(v.co*1.6)+.07*mn.noise(v.co*5))
me=bpy.data.meshes.new('Zwerfkei');bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.materials.append(M['Zwerfkei']);me.shade_smooth();o=bpy.data.objects.new('Zwerfkei',me);coll(OT).objects.link(o);o.location=(5.45,21.35,.02);o.rotation_euler=(0,0,.5)
v=[];f=[];ti=[];rr=random.Random(3)
for i in range(34):
    a=rr.uniform(0,6.28);d_=.20*math.sqrt(rr.random());h=rr.uniform(.16,.46)*(1.15-d_/.3);w=rr.uniform(.025,.06);o=rr.uniform(0,3.14);p=Vector((PC[0]+math.cos(a)*d_,PC[1]+math.sin(a)*d_,cz-.06));ph=rr.uniform(0,6)
    b=len(v);sd=Vector((math.cos(o),math.sin(o),0))
    for k in range(9):
        t=k/8;ww=w*(math.sin(math.pi*(t*.82+.14)))*(1-t*.55);q=p+Vector((0,0,h*t))+Vector((math.cos(ph+t*4),math.sin(ph+t*3),0))*.03*t
        v+=[q-sd*ww,q+sd*ww];ti+=[t,t]
    f+=[(b+2*k,b+2*k+1,b+2*k+3,b+2*k+2) for k in range(8)]
me=bpy.data.meshes.new('Vlammen');me.from_pydata([tuple(q) for q in v],[],f);at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'));me.materials.append(M['Vlam']);me.shade_smooth();coll(OT).objects.link(bpy.data.objects.new('Vlammen',me))
# ---------- moestuinbakken 0.90 x 1.20 x 0.40
BW=.75;BL=1.80;BEDS=[(9.96,18.50),(9.96,20.40)]
for i,(x,y) in enumerate(BEDS):
    z=min(verh(x,y),verh(x,y+BL))-.02;top=verh(x,y+.9)+.50;x1,y1=x+BW,y+BL;mb=MB();k=3;h=(top-z)/k
    for j in range(k):
        a,b=z+j*h+.002,z+(j+1)*h-.002
        wb(mb,(x,y,a),(x1,y+.035,b),'Tuinhout');wb(mb,(x,y1-.035,a),(x1,y1,b),'Tuinhout');wb(mb,(x,y+.035,a),(x+.035,y1-.035,b),'Tuinhout');wb(mb,(x1-.035,y+.035,a),(x1,y1-.035,b),'Tuinhout')
    for q in ((x-.01,y-.01,x1+.01,y+.075),(x-.01,y1-.075,x1+.01,y1+.01),(x-.01,y+.075,x+.075,y1-.075),(x1-.075,y+.075,x1+.01,y1-.075)):wb(mb,(q[0],q[1],top),(q[2],q[3],top+.022),'Tuinhout')
    mb.poly([(x+.03,y+.03,top-.05),(x1-.03,y+.03,top-.05),(x1-.03,y1-.03,top-.05),(x+.03,y1-.03,top-.05)],'Aarde');mb.obj(f'Moestuinbak {i+1}',OT,bevel=.003)
# ---------- houten berging 2.00 x 2.75 x 2.35 met groendak
m,N,L,b=mat('Lichtstraatglas',(.9,.95,.95),.05)
_t=N.new('ShaderNodeBsdfTransparent');_t.inputs[0].default_value=(.90,.94,.94,1);_g=N.new('ShaderNodeBsdfGlossy');_g.inputs['Roughness'].default_value=.03;_x=N.new('ShaderNodeMixShader');_x.inputs[0].default_value=.07
_o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];L.new(_t.outputs[0],_x.inputs[1]);L.new(_g.outputs[0],_x.inputs[2]);L.new(_x.outputs[0],_o.inputs['Surface']);M['Lichtstraatglas']=m
x0,y0,x1,y1=S2;H2=2.55;mb=MB();zb=-.06;FL=TZ
mb.box((xs+.03,y0+.03,zb),(x1,YS-.03,H2-.08),'Staal zwart')
def vert(face,val,a0,a1,o,skip=(),mt='Ceder',top=None):
    n=round((a1-a0)/.075);w=(a1-a0)/n
    for i in range(n):
        a,b=a0+i*w+.004,a0+(i+1)*w-.004;z0=zb+.05
        for s0,s1,sz in skip:
            if s0<(a+b)/2<s1:z0=sz
        P,Q=((val,a,z0),(val+o*.022,b,H2-.02)) if face=='x' else ((a,val,z0),(b,val+o*.022,H2-.02));wb(mb,P,Q,mt)
DR=(7.45,8.35,2.12);DV=(1.0,2.02,2.14);vert('x',xs+.03,y0,YS,-1,[DR]);vert('y',y0+.03,x0,3.06,-1,[DV]);vert('y',y0+.03,xi,xs,1,[DV]);vert('y',YS-.03,xs,x1,1)
for q in ((DV[0]-.03,DV[0]+.02),(DV[1]-.02,DV[1]+.03)):mb.box((q[0],y0-.005,zb),(q[1],y0+.065,DV[2]+.05),'Staal zwart')
mb.box((DV[0]+.02,y0-.005,DV[2]),(DV[1]-.02,y0+.065,DV[2]+.05),'Staal zwart')
wb(mb,(xs,y1-.14,zb),(xs+.14,y1,H2-.02),'Ceder');wb(mb,(xs,YS-.01,zb),(xs+.10,YS+.09,H2-.02),'Ceder')          # staanders
wb(mb,(xi,y1-.11,H2-.24),(x1,y1-.03,H2-.02),'Ceder');wb(mb,(xs+.03,YS+.09,H2-.24),(xs+.11,y1-.14,H2-.02),'Ceder');wb(mb,(x1-.06,YS,H2-.20),(x1,y1-.11,H2-.02),'Ceder');wb(mb,(xi,y0+.06,H2-.20),(xi+.06,y1-.11,H2-.02),'Ceder')
hx0,hx1,hy0,hy1=3.10,4.20,10.35,12.35;HOL=[(.92,1.76,7.60,12.35),(hx0,hx1,hy0,hy1)]                         # twee lichtstraten
n_=39;w=(x1-xi-.06)/n_
for i in range(n_):
    a,b=xi+.03+i*w+.002,xi+.03+(i+1)*w-.002;m_=(a+b)/2;ya=y0+.06 if m_<xs else YS;sg=[(ya,y1-.03)]
    for h0,h1,g0,g1 in HOL:
        if h0-.03<m_<h1+.03:sg=[(ya,g0),(g1,y1-.03)]
    for q0,q1 in sg:wb(mb,(a,q0,H2-.045),(b,q1,H2-.022),'Ceder')
rx0,ry0,rx1,ry1=.205,y0-.10,x1,y1+.18;k0,k1=HOL[0][:2]
for q in ((rx0,ry0,k0,ry1),(k1,ry0,hx0,ry1),(hx1,ry0,rx1,ry1)):mb.box((q[0],q[1],H2-.02),(q[2],q[3],H2+.15),'Staal zwart')
for h0,h1,g0,g1 in HOL:
    for q in ((h0,ry0,h1,g0),(h0,g1,h1,ry1)):mb.box((q[0],q[1],H2-.02),(q[2],q[3],H2+.15),'Staal zwart')
    for q in ((h0-.05,g0-.05,h0,g1+.05),(h1,g0-.05,h1+.05,g1+.05),(h0,g0-.05,h1,g0),(h0,g1,h1,g1+.05)):mb.box((q[0],q[1],H2+.10),(q[2],q[3],H2+.26),'Staal zwart')
    k=round((g1-g0)/.8)
    for i in range(1,k):y=g0+(g1-g0)*i/k;mb.box((h0,y-.02,H2+.20),(h1,y+.02,H2+.25),'Staal zwart')
    mb.poly([(h0,g0,H2+.24),(h1,g0,H2+.24),(h1,g1,H2+.24),(h0,g1,H2+.24)],'Lichtstraatglas')
mb.box((xs+.012,DR[0],zb+.05),(xs+.03,DR[1],DR[2]),'Deur antraciet');mb.cyl((xs-.02,DR[0]+.09,1.05),(xs-.02,DR[0]+.21,1.05),.01,'Zink');mb.cyl((xs+.02,DR[0]+.09,1.05),(xs-.02,DR[0]+.09,1.05),.01,'Zink')
wb(mb,(xi+.105,y0+.10,H2-.19),(xi+.127,y1-.12,H2-.045),'Ceder');mb.box((xi+.085,y0+.12,H2-.075),(xi+.104,y1-.14,H2-.062),'LED')
wb(mb,(xs+.10,YS+.115,H2-.17),(x1-.06,YS+.135,H2-.045),'Ceder');mb.box((xs+.12,YS+.096,H2-.075),(x1-.08,YS+.114,H2-.062),'LED')
mb.obj('Overkapping met schuurtje',OT,bevel=.002)
mb=MB();ye=y1+.14;VR=[(y0-1,y1+1,.085)];LZ0,LZ1=1.98,2.32;mb.box((x0+.022,y0+.03,-.35),(xi-.022,ye,LZ0),'Staal zwart');mb.box((x0+.022,y0+.03,LZ1),(xi-.022,ye,H2-.02),'Staal zwart')          # stijlwerk met betonnen/stalen voet

def delen(val,a0,a1,o):                                 # dichte planken onder en boven de open strook
    n=round((a1-a0)/.075);w=(a1-a0)/n
    for i in range(n):
        a,b=a0+i*w+.004,a0+(i+1)*w-.004
        for z0,z1 in ((.085,LZ0),(LZ1,H2-.02)):wb(mb,(val,a,z0),(val+o*.022,b,z1),'Ceder')
delen(x0+.022,y0+.008,ye,-1);delen(xi-.022,y0+.06,ye,1);vert('y',ye,x0,xi,1,[(-9,9,.085)])
for z0,z1 in ((LZ0,LZ0+.025),(LZ1-.025,LZ1)):wb(mb,(x0,y0+.008,z0),(xi,ye,z1),'Ceder')
n=round((ye-y0)/.092)
for i in range(1,n):y=y0+(ye-y0)*i/n;wb(mb,(x0+.045,y-.016,LZ0+.025),(x0+.095,y+.016,LZ1-.025),'Ceder')
for i in range(6):y=y0+.05+(ye-y0-.10)*i/5;mb.box((x0+.03,y-.03,LZ0),(xi-.03,y+.03,LZ1),'Staal zwart')
mb.obj('Houten wand straatzijde',OT,bevel=.002)
# deur naar de voortuin, naar binnen open tegen de muur
mb=MB();T_=Matrix.Translation((DV[0]+.03,y0+.075,0))@Matrix.Rotation(math.radians(80),4,'Z');dw=.94
for q in ((0,0,.03,.045,.045,2.11),(dw-.045,0,.03,dw,.045,2.11),(.045,0,.03,dw-.045,.045,.09),(.045,0,2.05,dw-.045,.045,2.11),(.045,0,1.02,dw-.045,.045,1.07)):mb.box((q[0],q[1],q[2]),(q[3],q[4],q[5]),'Staal zwart',rot=T_)
for i in range(12):a=.004+(dw-.008)*i/12;wb(mb,(a,-.022,.03),(a+(dw-.008)/12-.006,0,2.11),'Ceder',T_)
for y in (-.055,.085):mb.cyl(T_@Vector((dw-.10,y,1.05)),T_@Vector((dw-.24,y,1.05)),.010,'Zink',10);mb.cyl(T_@Vector((dw-.10,-.02 if y<0 else .045,1.05)),T_@Vector((dw-.10,y,1.05)),.010,'Zink',10)
mb.obj('Poortdeur voortuin',OT,bevel=.002)
mb=MB();uvf=lambda k,P:[(p[0]-TX0,p[1]-HY1) if k[0]=='z' else (p[0]+p[1],.3+p[2]) for p in P]
mb.box((xi-.01,YS-.02,-.30),(x1,HY1-.06,FL),'Terrastegel',uvf);mb.box((xi-.01,y0-.02,-.30),(xs+.03,YS-.02,FL),'Terrastegel',uvf);mb.box((.66,13.09,-.30),(1.30,13.62,FL),'Terrastegel',uvf);mb.obj('Vloer overkapping',OT)
gaten=[dens([(a-.05,c-.05),(b+.05,c-.05),(b+.05,d+.05),(a-.05,d+.05)],.2) for a,b,c,d in HOL];rnd_=dens([(rx0+.05,ry0+.05),(rx1-.01,ry0+.05),(rx1-.01,ry1-.05),(rx0+.05,ry1-.05)],.2)
sd=region('Groendak',[rnd_]+gaten,lambda x,y:pip(rnd_,x,y)&~pip(gaten[0],x,y)&~pip(gaten[1],x,y),'Aarde',lambda x,y:H2+.14,.2)
scatter(sd,'Sedum',src('Sedumpollen',[tuft(f'sedum{i}',40,.06,700+i,'Sedum',.05,.004) for i in range(4)]),420,.6,1.4,33)
# --- haardhout en zitbank langs de muur
mb=MB();hy_,hz_=(8.0,9.55),1.62;hd=.33
for y in (hy_[0],hy_[1]-.03):
    for x in (xi+.02,xi+hd):mb.box((x,y,FL),(x+.03,y+.03,hz_),'Staal zwart')
for z in (.10,hz_-.03):
    for x in (xi+.02,xi+hd):mb.box((x,hy_[0]+.03,z),(x+.03,hy_[1]-.03,z+.03),'Staal zwart')
    for y in (hy_[0],hy_[1]-.03):mb.box((xi+.05,y,z),(xi+hd,y+.03,z+.03),'Staal zwart')
rr=random.Random(21);rij=0;z=.19
while z<1.30+.0:
    y=hy_[0]+.10+(.055 if rij%2 else 0)
    while y<hy_[1]-.10:
        q=rr.uniform(.044,.054);l=rr.uniform(-.015,.02);zz=z+rr.uniform(-.004,.004);mb.cyl((xi+.03,y,zz),(xi+hd+.02+l,y,zz),q,'Schors hout',9);mb.cyl((xi+hd+.02+l,y,zz),(xi+hd+.023+l,y,zz),q*.86,'Kops hout',9);y+=.108
    z+=.094;rij+=1
mb.obj('Haardhout',OT)
mb=MB();b0,b1=9.90,12.50
for k in range(4):wb(mb,(xi+.03+k*.10,b0,FL+.39),(xi+.122+k*.10,b1,FL+.42),'Teak')
mb.box((xi+.03,b0+.02,FL+.05),(xi+.395,b1-.02,FL+.385),'Staal zwart');mb.box((xi+.03,b0+.05,FL),(xi+.34,b1-.05,FL+.05),'Staal zwart')
for i in range(3):                                      # drie kleppen: berging voor kussens, 2.6 m breed
    l_=(b1-b0-.04)/3;q=b0+.02+i*l_
    for j in range(4):wb(mb,(xi+.395,q+.005,FL+.06+j*.080),(xi+.415,q+l_-.005,FL+.06+j*.080+.076),'Ceder')
    mb.box((xi+.413,q+l_/2-.10,FL+.335),(xi+.428,q+l_/2+.10,FL+.352),'Staal zwart')
mb.obj('Wandbank',OT,bevel=.003);mb=MB();w=(b1-b0-.04)/3
for i in range(3):mb.box((xi+.03,b0+.02+i*w+.005,FL+.42),(xi+.42,b0+.02+(i+1)*w-.005,FL+.50),'Kussen')
for y,g_ in ((10.2,'Kussen groen'),(10.62,'Kussen zand'),(12.18,'Kussen bruin')):mb.box((-.06,-.21,-.21),(.06,.21,.21),g_,rot=Matrix.Translation((xi+.14,y,FL+.71))@Matrix.Rotation(math.radians(-14),4,'Y'))
mb.obj('Kussens wandbank',OT,bevel=.035)
R_.seed(77)
# --- lounge: houten bank tegen de gevel, poefs, tafel, kleed
mb=MB();mb.box((2.85,10.35,FL),(4.72,12.62,FL+.012),'Kleed');mb.obj('Buitenkleed',OT,bevel=.004)
mb=MB();a1,a0,b0,b1=x1-.08,x1-.90,10.15,12.65
for px_ in (a0,a1-.06):
    for y in (b0,b1-.06):wb(mb,(px_,y,FL),(px_+.06,y+.06,FL+.62),'Teak')
wb(mb,(a0,b0,FL+.20),(a1,b1,FL+.27),'Teak');wb(mb,(a0,b0,FL+.60),(a1,b0+.07,FL+.64),'Teak');wb(mb,(a0,b1-.07,FL+.60),(a1,b1,FL+.64),'Teak');wb(mb,(a1-.05,b0,FL+.60),(a1,b1,FL+.66),'Teak')
mb.obj('Houten bank',OT,bevel=.006);mb=MB();w=(b1-b0-.16)/3
for i in range(3):
    c=b0+.08+i*w;mb.box((a0+.01,c+.005,FL+.27),(a1-.10,c+w-.005,FL+.43),'Kussen');mb.box((a1-.24,c+.02,FL+.42),(a1-.06,c+w-.02,FL+.84),'Kussen',rot=Matrix.Translation((a1,0,FL+.4))@Matrix.Rotation(math.radians(9),4,'Y')@Matrix.Translation((-a1,0,-FL-.4)))
for y,g_ in ((b0+.30,'Kussen groen'),(b1-.32,'Kussen groen')):mb.box((-.07,-.22,-.22),(.07,.22,.22),g_,rot=Matrix.Translation((a1-.33,y,FL+.64))@Matrix.Rotation(math.radians(20),4,'Y')@Matrix.Rotation(math.radians(8),4,'X'))
for y in (10.75,12.10):mb.cyl((2.98,y,FL+.012),(2.98,y,FL+.40),.24,'Kussen',28)
mb.obj('Kussens en poefs',OT,bevel=.04);mb=MB();mb.cyl((3.62,11.42,FL+.36),(3.62,11.42,FL+.40),.42,'Teak',40);mb.cyl((3.62,11.42,FL+.012),(3.62,11.42,FL+.36),.05,'Staal zwart',16);mb.cyl((3.62,11.42,FL+.012),(3.62,11.42,FL+.03),.24,'Staal zwart',32);mb.obj('Ronde tafel',OT)
# --- buitenkeuken tegen de schuurwand
kx0,kx1,ky0,ky1=2.44,x1-.05,YS+.0,YS+.62;mb=MB();mb.box((kx0+.03,ky0,FL+.06),(kx1-.02,ky1-.05,FL+.88),'Staal zwart')
nk=3;w=(kx1-kx0)/nk
for i in range(nk):
    for j in range(5):wb(mb,(kx0+i*w+.012,ky1-.05,FL+.09+j*.158),(kx0+(i+1)*w-.012,ky1-.028,FL+.09+j*.158+.152),'Ceder')
    mb.box((kx0+i*w+.12,ky1-.028,FL+.80),(kx0+(i+1)*w-.12,ky1-.012,FL+.815),'Staal zwart')
mb.box((kx0-.02,ky0,FL+.88),(kx1,ky1,FL+.92),'Werkblad');mb.box((4.30,ky0+.14,FL+.915),(4.72,ky0+.48,FL+.925),'Staal zwart');mb.cyl((4.51,ky0+.09,FL+.92),(4.51,ky0+.09,FL+1.2),.012,'Staal zwart');mb.cyl((4.51,ky0+.09,FL+1.2),(4.51,ky0+.27,FL+1.2),.012,'Staal zwart')
for z in (1.42,1.76):wb(mb,(2.75,YS,z),(4.85,YS+.20,z+.03),'Teak')
rr=random.Random(6);pp=[]
for z in (1.45,1.79):
    x=2.87
    while x<4.78:
        h=rr.uniform(.09,.13);mb.cyl((x,YS+.105,z),(x,YS+.105,z+h),.040,'Terracotta',18,.055);pp.append((x,YS+.105,z+h-.01));x+=rr.uniform(.20,.42)
mb.obj('Buitenkeuken',OT,bevel=.002)
kx,ky=.98,13.36;bol('Kamado',(kx,ky,FL+.80),.235,'Kamado',1.22);mb=MB();mb.cyl((kx,ky,FL+.80),(kx,ky,FL+.835),.243,'Zink',36);mb.cyl((kx,ky,FL+1.06),(kx,ky,FL+1.14),.045,'Staal zwart',16);mb.box((kx-.10,ky+.25,FL+.88),(kx+.10,ky+.275,FL+.905),'Teak')
for a in (.78,2.35,3.92,5.5):mb.cyl((kx+.20*math.cos(a),ky+.20*math.sin(a),FL),(kx+.18*math.cos(a),ky+.18*math.sin(a),FL+.62),.013,'Staal zwart',8)
mb.cyl((kx,ky,FL+.60),(kx,ky,FL+.625),.20,'Staal zwart',28);mb.obj('Kamado onderstel',OT)
# --- hanglampen in de lichtstraat
PEN=[(3.62,11.42,1.86)];mb=MB();mb.box((3.58,hy0,H2+.0),(3.62+.02,hy1,H2+.04),'Staal zwart')          # een grote kap boven de tafel
if 'Cortenstaal' not in M:M['Cortenstaal']=M['Corten']
def kap(mb,c,prf,mt,n=48):
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        for (r0,z0_),(r1,z1_) in zip(prf,prf[1:]):
            q=[(c[0]+r0*math.cos(a),c[1]+r0*math.sin(a),c[2]+z0_),(c[0]+r0*math.cos(b),c[1]+r0*math.sin(b),c[2]+z0_),(c[0]+r1*math.cos(b),c[1]+r1*math.sin(b),c[2]+z1_),(c[0]+r1*math.cos(a),c[1]+r1*math.sin(a),c[2]+z1_)]
            if r0<1e-4:q=q[1:]
            if r1<1e-4:q=q[:3]
            mb.poly(q,mt)
simple('Kap binnen',(222,196,150),.5)
for x,y,z in PEN:
    kap(mb,(x,y,z),[(.30,0),(.292,.06),(.262,.12),(.20,.175),(.11,.21),(.035,.225),(.0,.23)],'Staal zwart');kap(mb,(x,y,z),[(.30,0),(.286,.058),(.256,.115),(.195,.168),(.105,.202),(.0,.21)],'Kap binnen');mb.cyl((x,y,z+.22),(x,y,H2+.02),.005,'Staal zwart',6);bol('Hanglamp',(x,y,z+.09),.055,'Lampglas')
mb.obj('Lampsnoeren',OT)
# ronde eettafel 1.30 m met 6 stoelen: past bij de ronde voorrand
ex,ey,z0=8.90,14.86,TZ;ER=.75;mb=MB();n_=9
for i in range(n_):
    a,b=-ER+2*ER*i/n_+.0015,-ER+2*ER*(i+1)/n_-.0015;c=R_.choice((0,1,2,3,4,6,7));o_=R_.random();ys=[a+(b-a)*k/6 for k in range(7)];w=[math.sqrt(max(0,ER**2-q*q)) for q in ys];U=lambda k,x:((c+.05+.9*k/6)/8,x/1.9+o_)
    for zz,sg in ((.75,1),(.722,-1)):
        P=[(ex+x,ey+q,z0+zz) for q,x in zip(ys,w)]+[(ex-x,ey+q,z0+zz) for q,x in list(zip(ys,w))[::-1]];uv=[U(k,w[k]) for k in range(7)]+[U(k,-w[k]) for k in range(6,-1,-1)];mb.poly(P[::sg],'Teak',uv[::sg])
    for k in range(6):
        for sg in (1,-1):q=[(ex+sg*w[k],ey+ys[k],z0+.722),(ex+sg*w[k+1],ey+ys[k+1],z0+.722),(ex+sg*w[k+1],ey+ys[k+1],z0+.75),(ex+sg*w[k],ey+ys[k],z0+.75)];mb.poly(q[::sg],'Teak',[U(0,0),U(6,0),U(6,.03),U(0,.03)])
mb.cyl((ex,ey,z0+.69),(ex,ey,z0+.722),.30,'Staal zwart',32);mb.cyl((ex,ey,z0+.02),(ex,ey,z0+.70),.05,'Staal zwart',20);mb.cyl((ex,ey,z0),(ex,ey,z0+.025),.33,'Staal zwart',40);mb.obj('Eettafel',OT)
def eetstoel(x,y,rot,nm):
    R=Matrix.Translation((x,y,z0))@Matrix.Rotation(rot,4,'Z');mb=MB()   # zitrichting -Y
    for a in (-.21,.18):
        mb.box((a,-.21,0),(a+.03,-.18,.44),'Staal zwart',rot=R);mb.box((a,.18,0),(a+.03,.21,.82),'Staal zwart',rot=R)
    wb(mb,(-.22,-.22,.44),(.22,.20,.465),'Teak',R)
    for z in (.58,.70):wb(mb,(-.21,.165,z),(.21,.182,z+.08),'Teak',R)
    mb.obj(nm,OT,bevel=.004)
for i in range(6):a=math.radians(47+60*i);eetstoel(ex+(ER+.17)*math.cos(a),ey+(ER+.17)*math.sin(a),a-math.pi/2,f'Eetstoel {i+1}')
# ---------- poort (spijlen, zwart) op de lijn uit de tekening
# ---------- zweefparasol, rond 3.0 m, voet tussen schutting en gevel
simple('Parasoldoek',(212,203,184),.95);MX,MY=10.22,13.56;RP_=1.5;zr=TZ+2.32;za=TZ+2.74;hub=Vector((ex,ey,0));d_=(hub-Vector((MX,MY,0)));lp=d_.length;d_.normalize();mb=MB()
for a in range(2):
    for c in range(2):mb.box((MX-.45+a*.455,MY-.45+c*.455,TZ),(MX-.005+a*.455,MY-.005+c*.455,TZ+.07),'Werkblad')
mb.obj('Parasolvoet',OT,bevel=.006);mb=MB();U_=lambda s,z:Vector((MX,MY,0))+d_*s+Vector((0,0,z))
mb.cyl(U_(0,TZ+.06),U_(0,2.62),.036,'Staal zwart',20);mb.cyl(U_(0,2.60),U_(.55,2.94),.028,'Staal zwart',16);mb.cyl(U_(.55,2.94),U_(lp,3.04),.026,'Staal zwart',16);mb.cyl(U_(lp,3.05),U_(lp,zr+.05),.024,'Staal zwart',16);mb.cyl(U_(0,1.95),U_(.34,2.80),.014,'Staal zwart',10)
hk_=[(ex+RP_*math.cos(math.pi*k/4),ey+RP_*math.sin(math.pi*k/4)) for k in range(8)]
for x,y in hk_:mb.cyl((ex,ey,za-.035),(x,y,zr-.022),.009,'Staal zwart',8);mb.cyl((ex,ey,zr+.08),(ex+(x-ex)*.52,ey+(y-ey)*.52,za-.035-(za-zr-.013)*.52),.007,'Staal zwart',8)
mb.obj('Parasolframe',OT);mb=MB()
for k in range(8):
    p,q=hk_[k],hk_[(k+1)%8];n_=6
    for i in range(n_):                                  # doek zakt licht door tussen de baleinen
        def P_(r,s):x,y=p[0]+(q[0]-p[0])*s,p[1]+(q[1]-p[1])*s;zk=.035*math.sin(math.pi*s)*r;return (ex+(x-ex)*r,ey+(y-ey)*r,za+(zr-za)*r-zk)
        s0,s1=i/n_,(i+1)/n_
        for r0,r1 in ((.0,.5),(.5,1.)):
            Q=[P_(r0,s0),P_(r1,s0),P_(r1,s1)]+([P_(r0,s1)] if r0 else []);mb.poly(Q,'Parasoldoek');mb.poly([(x,y,z-.006) for x,y,z in Q[::-1]],'Parasoldoek')
        a_,b_=P_(1,s0),P_(1,s1);e_=[a_,(a_[0],a_[1],a_[2]-.11),(b_[0],b_[1],b_[2]-.11),b_];mb.poly(e_,'Parasoldoek');mb.poly(e_[::-1],'Parasoldoek')
mb.obj('Parasoldoek',OT)
# hoge pot naast de pui, op de vrijgekomen plek
mb=MB();kap(mb,(5.52,13.50,TZ),[(0,.0),(.17,.0),(.25,.52),(.225,.52),(.21,.44),(0,.44)],'Terracotta');mb.obj('Pot terras',OT,smooth=True)
# ---------- hangmat tussen twee palen, 3.05 m
A_,B2=Vector((1.40,16.62,HZ)),Vector((1.22,19.62,HZ));mb=MB();ax=(B2-A_).normalized();hh=1.55;ends=[]
for p,s_ in ((A_,-1),(B2,1)):
    T_=Matrix.Translation(p)@Matrix.Rotation(-s_*math.radians(5),4,'X');wb(mb,(-.07,-.07,-.1),(.07,.07,1.95),'Ceder',T_);ends.append(T_@Vector((0,-s_*.07,hh)))
mb.obj('Hangmatpalen',OT,bevel=.008)
v=[];f=[];nu,nv=26,14;L0=(ends[1]-ends[0]);sdv=Vector((L0.y,-L0.x,0)).normalized();u0,u1=.17,.83;zc=lambda u:-.98*(1-(2*u-1)**2)
for i in range(nu+1):
    u=u0+(u1-u0)*i/nu;c=ends[0]+L0*u+Vector((0,0,zc(u)));wd=.52*(.70+.30*math.sin(math.pi*i/nu))
    for j in range(nv+1):t=2*j/nv-1;v.append(tuple(c+sdv*wd*t+Vector((0,0,.13*t*t+.006*math.sin(j*2.4+i)))))
for i in range(nu):
    for j in range(nv):k=i*(nv+1)+j;f.append((k,k+1,k+nv+2,k+nv+1))
me=bpy.data.meshes.new('Hangmat');me.from_pydata(v,[],f);me.uv_layers.new(name='UVMap');me.materials.append(M['Hangmatdoek']);me.shade_smooth();o=bpy.data.objects.new('Hangmat',me);coll(OT).objects.link(o);o.modifiers.new('d','SOLIDIFY').thickness=.006
mb=MB()
for e_,row in ((ends[0],0),(ends[1],nu)):
    for j in range(0,nv+1):mb.cyl(e_,v[row*(nv+1)+j],.0035,'Touw',5,caps=False)
mb.obj('Hangmattouw',OT)
# ================= BEPLANTING
def finish(name,v,f,ti,mi,mats):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'))
    for m in mats:me.materials.append(M[m])
    me.polygons.foreach_set('material_index',mi);me.shade_smooth();me.update();return me
def blade(v,f,ti,mi,p,d,L,w,bend,t,m,seg=4):
    d=d.normalized();h=Vector((d.x,d.y,0));h=h.normalized() if h.length>1e-3 else Vector((1,0,0));s=Vector((-h.y,h.x,0));q=Vector(p);b=len(v)
    for k in range(seg+1):
        ww=w*(1-(k/seg)**2*.92);v+=[q-s*ww,q+s*ww];ti+=[max(0,t-.25*(1-k/seg))]*2
        d=(d+h*bend*.25-Vector((0,0,bend*.28*(k/seg)))).normalized();q=q+d*(L/seg)
    for k in range(seg):f.append((b+2*k,b+2*k+1,b+2*k+3,b+2*k+2));mi.append(m)
    return q
def spike(v,f,ti,mi,p,d,L,rad,m,r,n=5):
    d=d.normalized();u=d.orthogonal().normalized();w=d.cross(u)
    for k in range(n):
        c=p+d*L*k/n;rr=rad*(1-.55*k/n)*r.uniform(.8,1.15);b=len(v);h=L/n*1.25;t=min(1,max(0,r.gauss(.5,.25)));o=r.uniform(0,1.5)
        v.append(c);v+=[c+d*h*.5+(u*math.cos(o+a*1.571)+w*math.sin(o+a*1.571))*rr for a in range(4)];v.append(c+d*h);ti+=[t]*6
        for a in range(4):f.append((b,b+1+(a+1)%4,b+1+a));f.append((b+5,b+1+a,b+1+(a+1)%4));mi.extend((m,m))
def lav(name,seed,fl='Lavendelbloem',H=.52,Rr=.27,n=150):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    for _ in range(n*2):
        a=r.uniform(0,6.283);q=math.sqrt(r.random());d=Vector((math.cos(a)*q*.9,math.sin(a)*q*.9,1));blade(v,f,ti,mi,Vector((math.cos(a)*q*Rr*.35,math.sin(a)*q*Rr*.35,0)),d,H*r.uniform(.35,.62),.0035,.25,r.random(),0,3)
    for _ in range(n):
        a=r.uniform(0,6.283);q=math.sqrt(r.random());d=Vector((math.cos(a)*q*.75,math.sin(a)*q*.75,1)).normalized();e=blade(v,f,ti,mi,Vector((math.cos(a)*q*Rr*.4,math.sin(a)*q*Rr*.4,0)),d,H*r.uniform(.72,.95),.0016,.12,.5,0,3);spike(v,f,ti,mi,e-d*.01,d+Vector((0,0,.3)),r.uniform(.06,.11),.011,1,r)
    return finish(name,v,f,ti,mi,['Lavendelblad',fl])
def grass(name,seed,H,n,mt='Siergras',pl=0,Rr=.10,w=.0034,lean=.55):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    for _ in range(n):a=r.uniform(0,6.283);q=math.sqrt(r.random());blade(v,f,ti,mi,Vector((math.cos(a)*q*Rr,math.sin(a)*q*Rr,0)),Vector((math.cos(a)*(q*lean+.05),math.sin(a)*(q*lean+.05),1)),H*r.uniform(.55,1.1),w*r.uniform(.7,1.2),r.uniform(.25,.9),r.random(),0,6)
    for _ in range(pl):
        a=r.uniform(0,6.283);q=math.sqrt(r.random());d=Vector((math.cos(a)*q*.42,math.sin(a)*q*.42,1)).normalized();e=blade(v,f,ti,mi,Vector((math.cos(a)*q*Rr,math.sin(a)*q*Rr,0)),d,H*r.uniform(1.1,1.35),.002,.16,.8,1,5);L=r.uniform(.12,.2);d2=(d+Vector((math.cos(a),math.sin(a),0))*.3).normalized()
        for k in range(46):u=r.random();c=e+d2*L*(u-.15);aa=r.uniform(0,6.283);blade(v,f,ti,mi,c,d2+Vector((math.cos(aa),math.sin(aa),0))*.7,.035*(1.1-u*.6),.0012,0,r.random(),1,1)
    return finish(name,v,f,ti,mi,[mt,'Pluim'])
def bush(name,seed,Rr,H,n,L,mt='Struik',fl=None,nf=0):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    lob=[(r.uniform(-.45,.45)*Rr,r.uniform(-.45,.45)*Rr,r.uniform(.45,.75)) for _ in range(5)]
    def surf():
        a=r.uniform(0,6.283);b=math.acos(r.uniform(0,1));o=Vector((math.cos(a)*math.sin(b),math.sin(a)*math.sin(b),math.cos(b)));l=r.choice(lob);return Vector((l[0],l[1],0))+Vector((o.x*Rr*l[2],o.y*Rr*l[2],o.z*H*(l[2]+.28))),o
    for _ in range(n):
        p,o=surf();p=p*r.uniform(.72,1.0);k=len(f);leafmesh(v,f,ti,p,Vector((o.x+r.gauss(0,.6),o.y+r.gauss(0,.6),r.gauss(-.05,.45))),(o+Vector((r.gauss(0,.4),r.gauss(0,.4),.6))).normalized(),L*r.uniform(.6,1.15),min(1,max(0,r.gauss(.4,.22)+.25*(p.z/H-.5))));mi+=[0]*(len(f)-k)
    for _ in range(nf):
        p,o=surf();o=(o+Vector((0,0,.8))).normalized();p=p+o*.025
        if o.z<.45:continue
        for _ in range(34):
            q=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();c=p+q*.032;u=q.orthogonal().normalized()*.009;w=q.cross(u);b=len(v);v+=[c-u,c-w,c+u,c+w];ti+=[r.random()]*4;f.append((b,b+1,b+2,b+3));mi.append(1)
    return finish(name,v,f,ti,mi,[mt,fl or mt])
def hosta(name,seed,n=30,L=.26,H=.30,mt='Hosta',wd=.36):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    for i in range(n):
        a=i*2.4+r.gauss(0,.25);q=.25+.75*(i/n);h=Vector((math.cos(a),math.sin(a),0));s=Vector((-h.y,h.x,0));l=L*r.uniform(.75,1.1);p0=h*.03;p1=h*(.05+.16*q)+Vector((0,0,H*(1.05-.62*q)));b=len(v);v+=[p0-s*.004,p0+s*.004,p1+s*.004,p1-s*.004];ti+=[.6]*4;f.append((b,b+1,b+2,b+3));mi.append(0)
        el=1.0-.95*q;d=(h*math.cos(el)+Vector((0,0,math.sin(el)))).normalized();c=Vector(p1);b=len(v);t=min(1,max(0,r.gauss(.42,.16)))
        for k in range(8):
            u=k/7;w=wd*l*(math.sin(math.pi*min(1,u**.72*.97+.03)))+.001;up=s.cross(d)*(1 if s.cross(d).z>0 else -1)
            for j in (-1,-.5,0,.5,1):v.append(c+s*w*j+up*(abs(j)**1.5*w*.38+.004*math.sin(j*9+k)));ti.append(min(1,t+.28*abs(j)**3-.10*(j==0)))
            d=(d-Vector((0,0,.24))).normalized();c=c+d*l/7
        for k in range(7):
            for j in range(4):e=b+k*5+j;f.append((e,e+1,e+6,e+5));mi.append(0)
    return finish(name,v,f,ti,mi,[mt])
def boom(name,seed,H,stems,nleaf,kaal=.34,schuin=.24,zij=1.):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[];tips=[]
    def seg(a,b,ra,rb):
        d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);k=len(v);n=8 if ra>.01 else 4
        for p,q in ((a,ra),(b,rb)):
            for t in range(n):v.append(p+(u*math.cos(t*6.2832/n)+w*math.sin(t*6.2832/n))*q);ti.append(0)
        for t in range(n):f.append((k+t,k+(t+1)%n,k+n+(t+1)%n,k+n+t));mi.append(1)
    def grow(p,d,l,ra,lev):
        n=max(3,int(l/.12))
        for i in range(n):
            q_=.10 if lev or schuin>.2 else .035;d=(d+Vector((r.gauss(0,q_),r.gauss(0,q_),.04 if lev==0 else .02))).normalized();q=p+d*(l/n);r0,r1=ra*(1-i/n*.75),ra*(1-(i+1)/n*.75);seg(p,q,r0,r1);p=q
            if lev<3 and i/n>(kaal if lev==0 else .15) and r.random()<(.95 if lev<2 else .7):
                a=r.uniform(0,6.283);grow(p,(d*.55+Vector((math.cos(a),math.sin(a),.35))*.75).normalized(),l*r.uniform(.30,.48)*(zij if lev==0 else 1.)*(1.15-i/n*.5),r1*.6,lev+1)
            if lev>=2 or (lev==1 and i/n>.4):tips.append((Vector(p),d.copy()))
    for k in range(stems):a=k*6.283/stems+r.uniform(-.3,.3);grow(Vector((math.cos(a)*.06,math.sin(a)*.06,0)),Vector((math.cos(a)*schuin,math.sin(a)*schuin,1)).normalized(),H*r.uniform(.78,1.),.030,0)
    for _ in range(nleaf):p,d=r.choice(tips);k=len(f);leafmesh(v,f,ti,p+Vector((r.gauss(0,.05),r.gauss(0,.05),r.gauss(0,.04))),Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(-.3,.5))),Vector((r.gauss(0,.4),r.gauss(0,.4),1)),r.uniform(.04,.068),min(1,max(0,r.gauss(.45,.25))));mi+=[0]*(len(f)-k)
    return finish(name,v,f,ti,mi,['Boomblad','Boomschors'])
PM={'lav':[lav(f'Lavendel {i}',i) for i in range(4)],'roze':[lav(f'Salvia roze {i}',30+i,'Bloem roze',.55,.24,95) for i in range(3)],'gras':[grass(f'Siergras {i}',40+i,.78,420,Rr=.09) for i in range(4)],'pluim':[grass(f'Pluimgras {i}',50+i,.85,300,pl=26) for i in range(3)],'fest':[grass(f'Festuca {i}',60+i,.27,330,'Festuca',Rr=.07,w=.0016,lean=.95) for i in range(3)],
 'hosta':[hosta(f'Hosta {i}',70+i) for i in range(3)],'struik':[bush(f'Struik {i}',80+i,.34,.48,900,.055) for i in range(3)],'wit':[bush(f'Bloeiheester wit {i}',90+i,.30,.42,620,.055,'Struik','Bloem wit',46) for i in range(3)],'laag':[bush(f'Bodembedekker {i}',100+i,.22,.16,420,.034,'Hosta') for i in range(3)],
 'sla':[hosta(f'Sla {i}',110+i,26,.13,.10,'Groente',.48) for i in range(3)],'loof':[bush(f'Bladgroente {i}',120+i,.15,.30,230,.055,'Groente') for i in range(3)],'prei':[grass(f'Prei {i}',130+i,.36,46,'Groente',Rr=.03,w=.008,lean=.5) for i in range(2)]}
def leivorm(name,seed,br,dik,z0,z1,nleaf,ra=.034,L=(.05,.082)):
    """leiboom: rechte stam, liggende takken langs Y en een platte kroon"""
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    def seg(a,b,r0,r1):
        d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);k=len(v);n=8
        for p,q in ((a,r0),(b,r1)):
            for t_ in range(n):v.append(p+(u*math.cos(t_*6.2832/n)+w*math.sin(t_*6.2832/n))*q);ti.append(0)
        for t_ in range(n):f.append((k+t_,k+(t_+1)%n,k+n+(t_+1)%n,k+n+t_));mi.append(1)
    P=[Vector((r.gauss(0,.006),r.gauss(0,.008),(z1-.06)*i/10)) for i in range(11)]
    for i in range(10):seg(P[i],P[i+1],ra*(1-.06*i),ra*(1-.06*(i+1)))
    for k in range(4):
        z=z0+.06+(z1-z0-.14)*k/3
        for s in (-1,1):
            q=Vector((0,0,z))
            for i in range(6):n_=Vector((r.gauss(0,.012),s*br/2*.94*(i+1)/6,z+r.gauss(0,.012)));seg(q,n_,.015*(1-i/8),.015*(1-(i+1)/8));q=n_
    for _ in range(nleaf):
        s=r.choice((-1,1));e=dik/2;x=s*e*(1-abs(r.gauss(0,.45)));y=r.uniform(-br/2,br/2)+r.gauss(0,.015);z=r.uniform(z0,z1)+r.gauss(0,.02);k=len(f)
        leafmesh(v,f,ti,Vector((x,y,z)),Vector((s*.5+r.gauss(0,.4),r.gauss(0,.7),r.gauss(-.35,.45))),Vector((s*.9+r.gauss(0,.4),r.gauss(0,.4),.8)),r.uniform(*L),min(1,max(0,r.gauss(.42,.24)+.2*((z-z0)/(z1-z0)-.5))));mi+=[0]*(len(f)-k)
    return finish(name,v,f,ti,mi,['Boomblad','Boomschors'])
BO=[boom('Meerstammige boom A',5,2.9,4,7500),boom('Meerstammige boom B',9,2.6,3,6000),boom('Vuurplekboom A',21,2.9,1,3600,.42,.03,.85),boom('Vuurplekboom B',27,2.75,2,3800,.42,.09,.80),boom('Vuurplekboom C',33,3.0,1,3600,.45,.03,.80)]+[leivorm(f'Leiboom {i}',140+i,1.72,.46,1.72,3.20,7400) for i in range(2)]+[leivorm(f'Leipeer {i}',150+i,1.62,.13,.52,1.32,1150,.020,(.038,.062)) for i in range(2)]
PLC='Beplanting';PTS=[];tel={}
def pl(kind,x,y,z,s=1.):
    o=put(R_.choice(PM[kind]),PLC,x,y,s*R_.uniform(.88,1.12),z,.05);tel[kind]=tel.get(kind,0)+1;PTS.append((x,y));return o
def free(x,y,d):return all((x-a)**2+(y-b)**2>d*d for a,b in PTS)
def edge(P,x,y):return min(math.hypot(x-a,y-b) for a,b in P)
import zlib
def _zaai(*a):R_.seed(zlib.crc32(repr([round(float(x),2) for q in a for x in np.ravel(q)]).encode()))
def fill(P,z,mix,n=600,m=.10,cond=lambda x,y:True):
    xs=[p[0] for p in P];ys=[p[1] for p in P];sp=dict(lav=.34,roze=.29,gras=.46,pluim=.48,fest=.22,hosta=.40,struik=.40,wit=.38,laag=.21);n*=4
    kinds=[k for k,w in mix.items() for _ in range(w)];_zaai(P,[z,len(kinds),n])
    for _ in range(n):
        x,y=R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))
        if not pip(P,[x],[y])[0] or not cond(x,y):continue
        k=R_.choice(kinds)
        if edge(P,x,y)<(m if k in('laag','fest') else m+.06) or not free(x,y,sp[k]*.92):continue
        pl(k,x,y,z)
def opvul(P,z,k='laag',n=900):
    _zaai(P,[z,7])
    xs=[p[0] for p in P];ys=[p[1] for p in P]
    for _ in range(n):
        x,y=R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))
        if pip(P,[x],[y])[0] and edge(P,x,y)>.11 and free(x,y,.19):pl(k,x,y,z,R_.uniform(.7,1.))
def tree(i,x,y,z,rot):
    o=bpy.data.objects.new(BO[i].name,BO[i]);coll(PLC).objects.link(o);o.location=(x,y,z);o.rotation_euler=(0,0,rot);PTS.append((x,y))
zt_=lambda n:PL_[n][1]-.05
TA=((2.62,17.02,'Bak 7 lavendel',2.2),)
for i,(x,y,k,ro) in enumerate(TA):tree(1,x,y,zt_(k),ro)
LB=[(.60,13.98),(.60,15.70)]                       # een derde (bij de hangmat) kost daar 3 uur zon en levert weinig extra privacy op
for i,(x,y) in enumerate(LB):tree(5+i,x,y,0,0)
for i,(x,y) in enumerate(BEDS):tree(7+i,x+.62,y+BL/2,verh(x,y+.9)+.42,0)
for x,y in (WG0:=[(8.86,19.55)]):PTS+=[(x+a,y+c) for a in (-.24,0,.24) for c in (-.24,0,.24)]
PTS+=[(2.42+a,14.86+c) for a in (-.32,0,.32) for c in (-.32,0,.32)]
TB=[(PC[0]+q*math.cos(math.radians(a)),PC[1]+q*math.sin(math.radians(a)),k,ro) for a,q,k,ro in ((74,2.12,3,1.9),(111,2.18,4,3.1),(146,2.50,2,4.4),(181,2.30,4,.9),(211,2.30,3,5.2))]
for x,y,k,ro in TB:tree(k,x,y,zt_('Bak 8 siergrassen') if pip(PL_['Bak 8 siergrassen'][0],[x],[y])[0] else G0,ro)
_zaai([6])
for q in (RB+.17,RB+.36,RB+.55,RB+.74):              # lage bodembedekker onder de boompjes, blijft onder de rugleuning
    for a in np.arange(36,236,math.degrees(.235/q)):
        x,y=PC[0]+q*math.cos(math.radians(a)),PC[1]+q*math.sin(math.radians(a))
        if .56<x and y<23.54 and free(x,y,.15) and not pip(PH,[x],[y])[0]:pl('laag',x,y,zt_('Bak 8 siergrassen') if pip(PL_['Bak 8 siergrassen'][0],[x],[y])[0] else G0,1.15)
fill(P1,zt_('Bak 1 terras'),dict(roze=4,pluim=2,laag=2),500);fill(P9,zt_('Bak 9 schaduwtuin'),dict(hosta=4,wit=3,struik=1,gras=1,laag=2),900)
Z3=zt_('Bak 3 schutting');fill(P3,Z3,dict(lav=4,roze=2,fest=1,laag=3),800)
fill(P4,zt_('Bak 4 terrashoek'),dict(lav=5,wit=1,gras=1,laag=1),700);
fill(P7,zt_('Bak 7 lavendel'),dict(lav=3,wit=2),500);fill(P8,zt_('Bak 8 siergrassen'),dict(gras=6),700,cond=lambda x,y:y<22.3);fill(P8,zt_('Bak 8 siergrassen'),dict(lav=3,gras=1,struik=1),700,cond=lambda x,y:y>=22.2 and x>5.15)
for n_ in PL_:opvul(PL_[n_][0],zt_(n_))
_zaai([3])
for y in np.arange(16.75,19.9,.40):pl(R_.choice(['pluim','gras','struik']),.68+R_.gauss(0,.03),float(y),HZ)
_zaai([4])
for i,(x,y) in enumerate(BEDS):
    top=verh(x,y+.9)+.45
    for a in range(3):
        for b in range(7):
            if a==2 and b==3:continue          # stam van de leipeer
            pl((('sla','loof','prei'),('loof','prei','sla'))[i][b//3 if b<6 else 1],x+.16+a*.215,y+.20+b*.233,top,1.0)
# kruiden en een bonenwigwam in de ronde border ervoor
WG=(8.86,19.55);zw=zt_('Bak 3 schutting')
for k in range(46):
    a=k*2.4;h=.12+1.25*(k/46);q=.27*(1-h/1.75)+.03;o=put(PM['loof'][k%3],PLC,WG[0]+q*math.cos(a),WG[1]+q*math.sin(a),.50-.18*k/46,zw+h,.25)
print('PLANTEN',tel,'flagstones',nst)
# ================= VERLICHTING
PLAN=[]                                             # (groep, x, y) voor de lichtplantekening
LP=[(7.27,22.75),(8.12,21.45),(6.86,20.1),(7.78,18.35),(5.80,18.40),(4.97,16.20),(2.42,13.72),(9.62,18.42),(3.76,17.78),(4.80,20.42)];mb=MB()
for x,y in LP:                                      # paddenstoellampen: kap schijnt alleen omlaag
    z=verh(x,y);mb.cyl((x,y,z-.05),(x,y,z+.44),.014,'Staal zwart',12);mb.cyl((x,y,z+.418),(x,y,z+.436),.045,'LED',18);mb.cyl((x,y,z+.436),(x,y,z+.485),.115,'Staal zwart',28,.03);PLAN.append(('route',x,y))
mb.obj('Padverlichting',OT);mb=MB()
for k in range(6):
    a=k*math.pi/3;mb.cyl((WG[0]+.30*math.cos(a),WG[1]+.30*math.sin(a),zw-.05),(WG[0]-.03*math.cos(a),WG[1]-.03*math.sin(a),zw+1.78),.011,'Tuinhout',8)
mb.obj('Bonenwigwam',OT)
# waterschaal in de schaduwtuin: zacht geluid dat het straatgeluid maskeert
WS=(2.42,14.86);zs=zt_('Bak 9 schaduwtuin');simple('Water',(16,26,28),.04);mb=MB();kap(mb,(*WS,zs),[(0,.02),(.16,.03),(.30,.12),(.385,.26),(.40,.34),(.385,.34),(.36,.27),(.0,.27)],'Cortenstaal');kap(mb,(*WS,zs),[(.375,.305),(.0,.305)],'Water');mb.obj('Waterschaal',OT,smooth=True)
AV='Avondlicht';W27=(1,.66,.36);W22=(1,.56,.25)
def li(name,kind,loc,e,col=W27,size=.05,look=None,ang=60,sy=None,blend=.6):
    l=bpy.data.lights.new(name,kind);l.energy=e;l.color=col
    if kind=='POINT':l.shadow_soft_size=size
    if kind=='AREA':
        l.size=size
        if sy:l.shape='RECTANGLE';l.size_y=sy
    if kind=='SPOT':l.spot_size=math.radians(ang);l.spot_blend=blend;l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l);coll(AV).objects.link(o);o.location=loc
    if look:o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
for i,(x,y) in enumerate(LP):li(f'Padlamp {i}','SPOT',(x,y,verh(x,y)+.41),15,W27,.04,(x,y,-2),158,blend=.35)
# --- vuurplek
li('Vuur','POINT',(PC[0],PC[1],cz+.30),42,(1,.42,.12),.16)
for i,a in enumerate(np.linspace(A0+.14,A1-.14,12)):p=pt(1.215,a,FZ+.10);li(f'Bank {i}','POINT',p,.85,W22,.03)
for a in np.linspace(A0+.1,A1-.1,9):p=pt(1.5,a,0);PLAN.append(('zit',p[0],p[1]))
def spotje(mb,x,y,z,look):
    d=(Vector(look)-Vector((x,y,z))).normalized();c=Vector((x,y,z));mb.cyl((x,y,z-.25),(x,y,z),.008,'Staal zwart',8);mb.cyl(c-d*.05,c+d*.04,.032,'Staal zwart',16);mb.cyl(c+d*.040,c+d*.042,.026,'LED',16)
mb=MB()
def _post(mb,x,y,z,h):mb.box((x-.035,y-.035,z-.1),(x+.035,y+.035,z+h),'Staal zwart')
zp=verh(*RP);mb.cyl((*RP,zp-.05),(*RP,zp+.018),.31,'Staal zwart',40);mb.cyl((*RP,zp+.018),(*RP,zp+.030),.285,'Werkblad',40)
for s_ in (-.11,.11):mb.box((RP[0]+s_-.04,RP[1]-.008,zp+.030),(RP[0]+s_+.04,RP[1]+.008,zp+.036),'Zink')
mb.cyl((xs+.07,y1+.045,-.15),(xs+.07,y1+.045,H2+.0),.036,'Zink',20)
for z in (.5,1.9):mb.cyl((xs+.07,y1+.045,z),(xs+.07,y1+.045,z+.03),.042,'Staal zwart',20)
mb.obj('Regenwatertank deksel en pijp',OT);mb=MB();KR=(10.42,22.50);zk_=verh(*KR);wb(mb,(KR[0]-.05,KR[1]-.05,zk_-.1),(KR[0]+.05,KR[1]+.05,zk_+.92),'Teak');mb.box((KR[0]-.055,KR[1]-.055,zk_+.92),(KR[0]+.055,KR[1]+.055,zk_+.935),'Staal zwart')
mb.cyl((KR[0]-.05,KR[1],zk_+.74),(KR[0]-.16,KR[1],zk_+.74),.013,'Zink',12);mb.cyl((KR[0]-.15,KR[1],zk_+.745),(KR[0]-.15,KR[1],zk_+.67),.012,'Zink',12);mb.cyl((KR[0]-.095,KR[1],zk_+.74),(KR[0]-.095,KR[1],zk_+.80),.008,'Zink',10);mb.cyl((KR[0]-.095,KR[1]-.035,zk_+.80),(KR[0]-.095,KR[1]+.035,zk_+.80),.008,'Zink',10)
gx,gy=KR[0]-.20,KR[1];kap(mb,(gx,gy,zk_),[(0,.0),(.12,.0),(.115,.27),(.10,.27),(.10,.20),(0,.20)],'Zink');mb.cyl((gx-.10,gy-.03,zk_+.06),(gx-.30,gy-.08,zk_+.33),.014,'Zink',10);mb.cyl((gx-.29,gy-.078,zk_+.32),(gx-.325,gy-.087,zk_+.35),.018,'Zink',14,.045)
for a,c in (((.09,0,.26),(.17,0,.20)),((.17,0,.20),(.12,0,.05))):mb.cyl((gx+a[0]*.7,gy+.02+a[0]*.5,zk_+a[2]),(gx+c[0]*.7,gy+.02+c[0]*.5,zk_+c[2]),.008,'Zink',8)
mb.obj('Kraan en gieter',OT);WATER=[RP,KR]
# stopcontacten: zwarte spatwaterdichte kastjes
STR=[(4.78,22.20),(8.66,SY0-.02),(2.62,YS+.10),(5.20,HY1+.02)];mb=MB();_post(mb,4.78,22.20,G0,.42)
for (x,y),z,s_ in zip(STR,(G0+.27,.62,1.10,.38),(-1,-1,1,1)):
    f_=y+(s_*.035 if z==G0+.27 else 0);mb.box((x-.045,min(f_,f_+s_*.05),z),(x+.045,max(f_,f_+s_*.05),z+.13),'Staal zwart');mb.box((x-.034,min(f_+s_*.05,f_+s_*.056),z+.02),(x+.034,max(f_+s_*.05,f_+s_*.056),z+.11),'Zink')
mb.obj('Stopcontacten',OT,bevel=.003);PLAN+=[('stroom',x,y) for x,y in STR]+[('water',x,y) for x,y in WATER];mb=MB()
def boomspot(nm,x,y,z,look,e,ang=60):spotje(mb,x,y,z,look);d=(Vector(look)-Vector((x,y,z))).normalized();li(nm,'SPOT',tuple(Vector((x,y,z))+d*.06),e,W27,.03,look,ang);PLAN.append(('sfeer',x,y))
for i,(x,y,k,ro) in enumerate(TB):
    dx,dy=PC[0]-x,PC[1]-y;l=math.hypot(dx,dy);tx,ty=-dy/l,dx/l;s_=1 if i%2 else -1;q=(x+dx/l*.07+tx*s_*.30,y+dy/l*.07+ty*s_*.30);boomspot(f'Spot vuurplekboom {i}',q[0],q[1],G0+.24,(x,y,G0+2.1),130,66)
for i,(x,y) in enumerate(LB):boomspot(f'Spot leiboom {i}',x+.42,y+.12,.42 if y<16.4 else .30,(x+.02,y,2.35),34,86)
for nm,(tx,ty),ps in (('B',(2.62,17.02),((3.16,17.12),)),):
    for i,(x,y) in enumerate(ps):boomspot(f'Spot boom {nm}{i}',x,y,.44,(tx,ty,1.95),105,72)
for i,(x,y) in enumerate(BEDS):boomspot(f'Spot leipeer {i}',x+.20,y+BL/2-.12,verh(x,y+.9)+.62,(x+.62,y+BL/2,.95),7,95)
mb.obj('Boomspots',OT)
# --- terras: twee wandlampen die omlaag en zacht omhoog schijnen, tafellamp en lantaarn
LX=(5.62,10.32);mb=MB();x=LX[0];mb.box((x-.045,HY1,2.08),(x+.045,HY1+.10,2.28),'Staal zwart');mb.obj('Wandlamp links',OT,bevel=.004)
for x in LX:li('Wandlamp','SPOT',(x,HY1+.14,2.06),34,W27,.03,(x,HY1+.30,0),105);li('Wandlamp omhoog','SPOT',(x,HY1+.12,2.31),9,W27,.03,(x,HY1+.10,5),70);PLAN.append(('zit',x,HY1+.10))
mb=MB();tz=TZ+.75;mb.cyl((ex,ey,tz),(ex,ey,tz+.012),.05,'Staal zwart',24);mb.cyl((ex,ey,tz+.012),(ex,ey,tz+.27),.008,'Staal zwart',10);mb.cyl((ex,ey,tz+.252),(ex,ey,tz+.268),.05,'LED',20);mb.cyl((ex,ey,tz+.268),(ex,ey,tz+.315),.085,'Staal zwart',28,.03)
lx,ly=9.62,16.12;mb.box((lx-.09,ly-.09,TZ),(lx+.09,ly+.09,TZ+.02),'Staal zwart');mb.box((lx-.09,ly-.09,TZ+.34),(lx+.09,ly+.09,TZ+.36),'Staal zwart')
for a in (-.085,.077):
    for c in (-.085,.077):mb.box((lx+a,ly+c,TZ+.02),(lx+a+.008,ly+c+.008,TZ+.34),'Staal zwart')
mb.cyl((lx,ly,TZ+.02),(lx,ly,TZ+.15),.035,'LED',18);mb.obj('Tafellamp en lantaarn',OT)
li('Tafellamp','SPOT',(ex,ey,tz+.245),9,W27,.03,(ex,ey,0),150,blend=.4);li('Lantaarn','POINT',(lx,ly,TZ+.22),3.5,W22,.04);PLAN+=[('zit',ex,ey),('zit',lx,ly)]
# --- overkapping en gang
ya,yb=y0+.12,y1-.14
for i in range(4):y=ya+(yb-ya)*(i+.5)/4;li(f'Koof straatwand {i}','AREA',(xi+.055,y,H2-.085),5.5,W27,.06,(xi+.03,y,0),sy=(yb-ya)/4);PLAN.append(('zit',xi+.10,y))
li('Koof keukenwand','AREA',((xs+x1)/2,YS+.065,H2-.085),6.5,W27,x1-xs-.25,((xs+x1)/2,YS+.05,0),sy=.05);PLAN+=[('zit',3.0,YS+.12),('zit',4.3,YS+.12)]
mb=MB();mb.box((2.78,YS+.09,1.412),(4.82,YS+.105,1.419),'LED');mb.obj('Licht onder plank',OT);li('Werkbladlicht','AREA',(3.8,YS+.12,1.405),4.5,W27,2.0,(3.8,YS+.16,0),sy=.04)
for x,y,z in PEN:li('Hanglamp','SPOT',(x,y,z+.06),42,W27,.06,(x,y,0),132,blend=.5);PLAN.append(('zit',x,y))
for y in (10.45,12.35):li('Gevellicht','SPOT',(x1-.10,y,2.40),11,W27,.02,(x1-.02,y,0),80)
li('Koof gang','AREA',(xs-.02-.10,7.1,H2-.06),3,W27,.10,(xs-.2,7.2,0))
# --- praktisch licht met bewegingssensor: voordeur gang, poort en schuurdeur
mb=MB();NL=[(2.32,y0-.005,-1,2.02),(8.86,SY0-.02,-1,2.02)]
for i,(x,y,s_,z) in enumerate(NL):mb.box((x-.045,min(y,y+s_*.09),z),(x+.045,max(y,y+s_*.09),z+.17),'Staal zwart');mb.box((x-.034,min(y+s_*.012,y+s_*.078),z-.004),(x+.034,max(y+s_*.012,y+s_*.078),z),'LED');li(f'Sensorlamp {i}','SPOT',(x,y+s_*.13,z-.03),34,W27,.03,(x,y+s_*.42,0),112);PLAN.append(('route',x,y+s_*.05))
mb.obj('Sensorlampen',OT,bevel=.002)
li('Woonkamer','AREA',(8,11.3,2.6),150,(1,.70,.42),2.6)
for w_ in (WL,WR):li('Slaapkamer','AREA',((w_[0]+w_[1])/2,HY1-.50,5.5),90,(1,.60,.28),.6,((w_[0]+w_[1])/2,HY1-.8,3.5))
import json as _js;_js.dump(PLAN,open(os.path.join(HERE,'exp/lichtplan7.json'),'w'))
def _md(A,B):return round(min(math.dist(a,b) for a in dens(A,.05) for b in dens(B,.05)),2)
rc=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
_bed=lambda i:rc(BEDS[i][0],BEDS[i][1],BEDS[i][0]+BW,BEDS[i][1]+BL)
print('MAAT pad langs terrasbak-schaduwtuin',_md(P4,P9),'| werkpad moestuin',_md(P3,_bed(0)),_md(P3,_bed(1)),'| moestuin m2',round(2*BW*BL,2),'kruidenborder m2',round(area(P3),1),'schaduwtuin m2',round(area(P9),1),'| bed-schuur',round(23.27-BEDS[1][1]-BL,2),'| overdekte gang',round(xs-xi,2),'| vrij langs haardhout',round(xs-xi-.36,2),'| deur voortuin',.96,'| tafel-treden',round(tfront(ex)-ey-1.14,2),'| tafel-gevel',round(ey-1.14-HY1,2),'| parasol-schutting',round(FXI-ex-RP_,2),'| parasol-gevel',round(ey-RP_-HY1,2),'| voor schuurdeur',_md(P3,[(9.2,23.2),(10.2,23.2)]),'| pad bak3-siergras',_md(P3,P8),'| tussen moestuinbakken',_md(_bed(0),_bed(1)),'| vuur-klimop',round(PC[0]-.4,2),'| vuur-dichtstbijzijnde stam',round(min(math.dist(PC,(q[0],q[1])) for q in TB),2),'| wand buitenkant',x0,'binnenmaat',round(x1-xi,2),'| hoogteverschil hangmat',round(HZ-G0,2),'| zitrand-vuurschaal',round(1.225-.42,2),'| rand-tafelstoel',round(min(math.dist((ex+1.02*math.cos(a),ey+1.02*math.sin(a)),(x_,tfront(x_))) for a in np.linspace(0,6.28,90) for x_ in np.linspace(TX0,TX1,120)),2),'| vuur-hangmat',round(math.dist(PC,(1.22,19.62)),2),'| hangmat',round(ax.dot(B2-A_),2))

_zaai([5])
for p in pp:put(R_.choice(PM['loof']+PM['laag']),PLC,p[0],p[1],R_.uniform(.35,.5),p[2],.05)

# ================= WOONKAMER (sober ingericht, alleen voor het zicht naar buiten)
R_.seed(91);mb=MB();n_=38;w=5.5/n_
for i in range(n_):
    y=7.0+R_.uniform(-1.6,0)
    while y<HY1-.15:
        a,b=max(7.0,y),min(HY1-.15,y+2.1)
        if b-a>.02:wb(mb,(5.2+i*w+.001,a+.001,.004),(5.2+(i+1)*w-.001,b-.001,.016),'Ceder')
        y+=2.1
mb.obj('Houten vloer woonkamer',OT)
mb=MB();yw=HY1-.15
for q in ((5.2,yw-.01,0,SLID[0]+.01,yw,2.71),(SLID[1]-.01,yw-.01,0,10.7,yw,2.71),(SLID[0]+.01,yw-.01,SLID[3]-.01,SLID[1]-.01,yw,2.71),(5.2,7,0,5.21,yw,2.71),(10.69,7,0,10.7,yw,2.71),(5.2,7,0,10.7,7.01,2.71),(5.2,7,2.70,10.7,yw,2.71)):mb.box(q[:3],q[3:],'Wand licht')
mb.obj('Binnenwanden',OT)
# helder glas voor de pui: weinig spiegeling recht erdoorheen, meer onder een schuine hoek
T_=M['Glas'].node_tree;N=T_.nodes;_o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];_t=N.new('ShaderNodeBsdfTransparent');_t.inputs[0].default_value=(.965,.98,.975,1);_g=N.new('ShaderNodeBsdfGlossy');_g.inputs['Roughness'].default_value=.01
_l=N.new('ShaderNodeLayerWeight');_p=N.new('ShaderNodeMath');_p.operation='POWER';_p.inputs[1].default_value=4.;_a=N.new('ShaderNodeMath');_a.operation='MULTIPLY_ADD';_a.inputs[1].default_value=.75;_a.inputs[2].default_value=.035;_x=N.new('ShaderNodeMixShader')
for a,b in ((_l.outputs['Facing'],_p.inputs[0]),(_p.outputs[0],_a.inputs[0]),(_a.outputs[0],_x.inputs[0]),(_t.outputs[0],_x.inputs[1]),(_g.outputs[0],_x.inputs[2]),(_x.outputs[0],_o.inputs['Surface'])):T_.links.new(a,b)
mb=MB()
for i in range(7):y=6.62-.62*i;mb.box((1.06,y-.50,-.06),(1.96,y,.035),'Terrastegel')
mb.obj('Tegelpad voortuin',OT,bevel=.004)
mb=MB();mb.box((6.5,9.9,.017),(9.2,12.1,.027),'Vloerkleed');mb.cyl((7.75,11.05,.36),(7.75,11.05,.39),.46,'Teak',44);mb.cyl((7.75,11.05,.03),(7.75,11.05,.36),.16,'Staal zwart',28);mb.obj('Kleed en salontafel',OT)
mb=MB();mb.box((9.78,9.9,.10),(10.62,12.2,.30),'Bank linnen');mb.box((10.40,9.9,.30),(10.62,12.2,.80),'Bank linnen')
for y in (9.9,12.02):mb.box((9.80,y,.30),(10.40,y+.18,.58),'Bank linnen')
for i in range(2):mb.box((9.79,10.09+i*.97,.30),(10.40,11.05+i*.97,.46),'Bank linnen');mb.box((10.22,10.11+i*.97,.46),(10.42,11.03+i*.97,.84),'Bank linnen')
mb.box((-.06,-.22,-.22),(.06,.22,.22),'Kussen bruin',rot=Matrix.Translation((10.14,11.72,.68))@Matrix.Rotation(math.radians(15),4,'Y'));mb.obj('Bank woonkamer',OT,bevel=.035)
mb=MB();wb(mb,(5.24,9.6,.16),(5.66,11.6,.58),'Teak');mb.box((5.28,9.7,.02),(5.6,11.5,.16),'Staal zwart');mb.cyl((5.62,12.32,.016),(5.62,12.32,.40),.17,'Terracotta',30,.20);mb.obj('Kast en pot',OT,bevel=.004)
put(PM['gras'][0],PLC,5.52,13.50,1.25,TZ+.42,.05);put(PM['wit'][0],PLC,5.60,13.42,.7,TZ+.42,.05);put(PM['hosta'][0],PLC,5.62,12.32,1.9,.38,.05);put(PM['gras'][1],PLC,5.62,12.32,1.0,.36,.05)

# ================= appartementengebouw op 100 m, naar de impressie: okergele baksteen, trapsgewijs tot 7 lagen, met een laag blok ernaast (exacte plek, draaiing en maten zijn een schatting)
OA='Omgeving';simple('App gevel',(188,150,84),.9);simple('App glas',(34,42,50),.12);simple('App balkon',(168,132,76),.8)
m,N,L,b=mat('App raam aan',srgb(60,58,54),.3);b.inputs['Emission Color'].default_value=(1,.66,.36,1);b.inputs['Emission Strength'].default_value=1.6;M['App raam aan']=m
AX=-100.6;mb=MB();ar=random.Random(5)
# (y0, y1, terugligging, diepte, lagen)
for y0,y1,dx,dp,nl in ((-4,2,0,16,5),(2,8,0,17,6),(8,22,0,18,7),(22,32,0,16,6),(22,32,-3.,13,7),(32,38,0,15,4),(48,74,-4.,11,3)):
    x=AX+dx;H=nl*3.+.6;mb.box((x-dp,y0,-.1),(x,y1,H),'App gevel');mb.box((x-dp+.3,y0+.3,H-.02),(x-.3,y1-.3,H+.03),'App glas')
    n=max(1,int((y1-y0)//4.6));st=(y1-y0)/n
    for v_ in range(nl):
        for u in range(n):
            y=y0+u*st+.7+ar.uniform(0,.5);z=v_*3.+.05;br=ar.choice((1.5,2.0,2.5));g='App raam aan' if ar.random()<.35 else 'App glas'
            mb.box((x-.02,y,z+.35),(x+.02,y+br,z+2.35),g)
            if v_ and dx==0 and u%2==0:
                mb.box((x,y-.2,z-.2),(x+1.5,y+3.0,z),'App balkon');mb.box((x+1.42,y-.2,z),(x+1.5,y+3.0,z+1.0),'App balkon')
mb.obj('Appartementen',OA)
