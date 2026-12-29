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
P2=spline([(FXI,18.0),(9.8,18.30),(9.30,18.9),(9.25,19.6),(9.65,20.3),(FXI,20.6)])
P3=spline([(FXI,22.12),(10.0,22.02),(9.25,21.5),(8.75,20.7),(8.32,19.7),(8.06,18.8),(8.02,18.1),(8.13,17.54)])+spline([(8.13,17.54),(8.38,17.94),(8.95,18.23),(9.8,18.29)])[1:-1]+P2[4:]
_op=lambda f_,o:(TM+(TR+o)*math.cos(f_),TCY+(TR+o)*math.sin(f_))
_fi=lambda o:math.acos((SXA-.015-TM)/(TR+o))
P4=[_op(f_,.012) for f_ in np.linspace(_fi(.012),math.pi,40)]+[(5.035,12.985),(TM-TR-.79,12.985)]+[_op(f_,.79) for f_ in np.linspace(math.pi,_fi(.79),44)]
P5=[(.53,7.05),(.86,7.05),(.86,13.1),(.72,13.4),(.53,13.4)]
P7=spline([(1.97,16.60),(2.8,16.55),(3.36,16.70),(3.46,17.12),(3.05,17.52),(2.35,17.54),(1.94,17.2)],True)
aA=[(PC[0]+q*math.cos(a),PC[1]+q*math.sin(a)) for a in np.linspace(math.radians(78),math.radians(-22),36) for q in [RB+.04 if a>math.radians(31) else PR+.03]]
P8=[(7.15,23.55),(3.0,23.60)]+aA+spline([aA[-1],(4.9,20.98),(5.6,20.92),(6.25,21.02),(6.7,21.4),(7.0,21.95),(7.15,22.6),(7.15,23.3)])[1:]
PL_={'Bak 1 terras':(P1,.14),'Bak 2 boom':(P2,.20),'Bak 3 schutting':(P3,-.02),'Bak 4 terrashoek':(P4,.12),'Bak 7 lavendel':(P7,HZ+.10),'Bak 8 siergrassen':(P8,-.02)}
LAWN=spline([(3.62,16.55),(3.98,17.05),(4.55,17.66),(5.4,18.16),(6.12,18.72),(6.62,19.5),(6.80,20.3),(6.72,20.95),(6.45,21.2)])+[(5.6,21.2),(4.9,21.2)]+[(PC[0]+(PR+.012)*math.cos(a),PC[1]+(PR+.012)*math.sin(a)) for a in np.linspace(math.radians(-22),math.radians(-116),24)]+[(1.7,19.3),(3.0,17.3)]
def ovaal(x,y,a,b,rot,n=22):return [(x+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot),y+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot)) for t in [2*math.pi*k/n for k in range(n)]]
S2=(.215,6.80,5.015,12.90);xs=1.56;xi=.36;YS=8.62                        # tegen de zijgevel: x0,y0,x1,y1; scheiding schuurtje/overkapping
S2P=[(S2[0]-.02,S2[1]-.02),(S2[2]+.02,S2[1]-.02),(S2[2]+.02,S2[3]+.045),(S2[0]-.02,S2[3]+.05)]
KL=spline([(9.72,22.80),(8.92,22.20),(8.28,21.35),(7.88,20.40),(7.56,19.45),(7.12,18.55),(6.62,17.86)]+[(TM+(TR+1.46)*math.cos(a),TCY+(TR+1.46)*math.sin(a)) for a in np.linspace(math.radians(121),math.pi,9)]+[(3.56,12.3)],d=.05);KL2=spline([(7.87,23.45),(7.86,23.0),(7.95,22.35)],d=.05)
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
# rand van het gazon: dezelfde ronde S als in Ontwerp 4, onderaan evenwijdig aan terrasbak en treden
HK=(.70,13.86,1.38,15.66)                              # dierenhok met ren langs de haag
_li=spline([(7.17,22.95),(7.31,22.45),(7.39,21.90),(7.35,21.32),(7.21,20.78),(7.04,20.22),(6.84,19.60),(6.50,18.95),(6.00,18.38)]+[(TM+(TR+2.15)*math.cos(a),TCY+(TR+2.15)*math.sin(a)) for a in np.linspace(math.radians(126),math.pi,9)],d=.1);_li[-1]=(_li[-1][0],12.99)
def _binnen(q_,o=.14):
    k=int(q_*(len(_li)-1));a,b=_li[max(0,k-1)],_li[min(len(_li)-1,k+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);return (_li[k][0]+dy/l*o,_li[k][1]-dx/l*o)
Z1=_li+[(.5,12.99),(.5,20.1),(1.5,20.1),(4.6,20.6),(4.9,21.2),(5.6,21.2),(6.3,21.4),(6.8,22.2),(7.05,22.9)]
_bk=[(x+.02,y+.02,x+.88,y+1.38) for y in () for x in ()]+[(HK[0],HK[1],HK[2],HK[3])];_bkP=[[(a,b),(c,b),(c,d),(a,d)] for a,b,c,d in _bk]
def zij(x,y):return pip(Z1,x,y)
def inbak(x,y):
    r=np.zeros(np.shape(x),bool)
    for P in _bkP:r|=pip(P,x,y)
    return r
_gz=lambda x,y:verh(x,y)+.012+.012*mn.noise(Vector((x*.8,y*.8,4)))
naast=region('Gazon naast pad',polysA+[dens(LAWN),dens(Z1)]+[dens(P) for P in _bkP],lambda x,y:pip(RND,x,y)&~blok(x,y)&~pip(LAWN,x,y)&~hoekP(x,y)&zij(x,y)&~inbak(x,y),'Bodem',_gz,.12)
for n_,L_ in (('links',_li),):corten('Padrand '+n_,[(x,y) for x,y in L_],0,False,-.16,.006)
for o_ in ('Padrand links',):                # rand volgt de helling van de tuin
    for q_ in bpy.data.objects[o_].data.vertices:
        z_=verh(q_.co.x,q_.co.y);q_.co.z+=z_+.022
print('NAAST m2',round(sum(p.area for p in naast.data.polygons),1))
grind=region('Grind',polysA+[dens(LAWN),dens(Z1)]+[dens(P) for P in _bkP],lambda x,y:pip(RND,x,y)&~blok(x,y)&~pip(LAWN,x,y)&~hoekP(x,y)&~zij(x,y)&~inbak(x,y),'Grind basis',lambda x,y:verh(x,y)-.004+.006*mn.noise(Vector((x*3,y*3,1))),.2)
gazon=region('Gazon',polysA+[dens(LAWN)],lambda x,y:pip(LAWN,x,y)&~blok(x,y),'Bodem',lambda x,y:verh(x,y)+.012+.012*mn.noise(Vector((x*.8,y*.8,4))),.15)
hoog=region('Gazon hoog',[dens(PH),dens(P7)],lambda x,y:pip(PH,x,y)&~pip(P7,x,y),'Bodem',lambda x,y:HZ-.02+.012*mn.noise(Vector((x*.8,y*.8,4))),.15)
corten('Keerrand hangmat',PH,HZ+.035);split=region('Split vuurplek',[circ(PR-.004)],lambda x,y:np.hypot(x-PC[0],y-PC[1])<PR,'Split basis',lambda x,y:G0+.004+.006*mn.noise(Vector((x*3,y*3,1))),.15);corten('Rand vuurplek',circ(PR+.004),G0+.03,bot=-.4,t=.008)
hk=region('Hoeken vuurkuil',polysA,lambda x,y:pip(RND,x,y)&~blok(x,y)&hoekP(x,y)&~pip(LAWN,x,y),'Aarde',lambda x,y:G0+.01,.2)
for n,(P,top) in PL_.items():
    region(n+' aarde',[P],lambda x,y,P=P:pip(P,x,y),'Aarde',lambda x,y,top=top:top-.05+.02*mn.noise(Vector((x*2,y*2,2))),.2);corten(n+' corten',P,top)
corten('Keerrand haag',[(3.05,6.9)][:0]+[(.5,13.45),(.5,16),(.5,23.62),(4,23.62),(7.26,23.62)],.02,False)
print('ONTWERP gazon m2',round(sum(p.area for p in gazon.data.polygons),1),'+ hoog',round(sum(p.area for p in hoog.data.polygons),1),'grind/pad m2',round(sum(p.area for p in grind.data.polygons),1),'beplanting m2',round(sum(area(P) for P,_ in PL_.values()),1),'vuurplek doorsnede',2*PR)
# ---------- flagstones: onregelmatige platen in het grind
r=random.Random(8);pts=[];cum=0;last=None;nx=0;side=1
for a,b in list(zip(KL,KL[1:]))+list(zip(KL2,KL2[1:])):
    cum+=math.dist(a,b)
    if cum>=nx:
        dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);n_=(-dy/l,dx/l);o=side*r.uniform(.14,.27);side*=-1;pts.append((a[0]+n_[0]*o,a[1]+n_[1]*o));nx=cum+r.uniform(.40,.56)
        for s_ in (-1,1):pts.append((a[0]+n_[0]*s_*1.02+r.gauss(0,.05),a[1]+n_[1]*s_*1.02+r.gauss(0,.05)))
vo=Voronoi(np.array(pts));KA=np.array(KL);mb=MB();nst=0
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
    if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any() or pip(LAWN,[q.x for q in S],[q.y for q in S]).any() or pip(Z1,[q.x for q in S],[q.y for q in S]).any():
        S=[c+(q-c)*.80 for q in S]
        if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any():continue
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
scatter(naast,'Gazon gras naast pad',src('Gazonpollen naast pad',[tuft(f'gazonn{i}',44,.055,900+i,'Gazon',.045,.0016) for i in range(5)]),1500,.7,1.15,36,vis=.05)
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
mb.obj('Ronde bank',OT,bevel=.003);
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
PAAL=[(PC[0]+1.99*math.cos(a),PC[1]+1.99*math.sin(a)) for a in map(math.radians,(42,128,226))];mb=MB();HP=2.35
for x,y in PAAL:wb(mb,(x-.055,y-.055,G0-.2),(x+.055,y+.055,G0+HP),'Ceder')
mb.obj('Palen lichtsnoer',OT,bevel=.006);mb=MB();SNOER=[]
for (x0_,y0_),(x1_,y1_) in zip(PAAL,PAAL[1:]):
    q=[Vector((x0_+(x1_-x0_)*t,y0_+(y1_-y0_)*t,G0+HP-.08-.34*4*t*(1-t))) for t in [k/30 for k in range(31)]]
    for a,b in zip(q,q[1:]):mb.cyl(a,b,.0045,'Staal zwart',6,caps=False)
    for k in range(2,30,3):
        p=q[k];SNOER.append(p);mb.cyl(p,p-Vector((0,0,.05)),.012,'Staal zwart',10);bol(f'Lampje {len(SNOER)}',tuple(p-Vector((0,0,.078))),.030,'Lampglas',1.2)
mb.obj('Lichtsnoer',OT)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
for v in bm.verts:v.co=Vector((v.co.x*.34,v.co.y*.24,v.co.z*.20))*(1+.28*mn.noise(v.co*1.6)+.07*mn.noise(v.co*5))
me=bpy.data.meshes.new('Zwerfkei');bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.materials.append(M['Zwerfkei']);me.shade_smooth();o=bpy.data.objects.new('Zwerfkei',me);coll(OT).objects.link(o);o.location=(5.45,21.35,-3);o.rotation_euler=(0,0,.5)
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
BL=1.40;BEDS=[]
for i,(x,y) in enumerate(BEDS):
    z=min(verh(x,y),verh(x,y+BL))-.02;top=verh(x,y+.70)+.42;x1,y1=x+.9,y+BL;mb=MB();k=3;h=(top-z)/k
    for j in range(k):
        a,b=z+j*h+.002,z+(j+1)*h-.002
        wb(mb,(x,y,a),(x1,y+.035,b),'Tuinhout');wb(mb,(x,y1-.035,a),(x1,y1,b),'Tuinhout');wb(mb,(x,y+.035,a),(x+.035,y1-.035,b),'Tuinhout');wb(mb,(x1-.035,y+.035,a),(x1,y1-.035,b),'Tuinhout')
    for q in ((x-.01,y-.01,x1+.01,y+.075),(x-.01,y1-.075,x1+.01,y1+.01),(x-.01,y+.075,x+.075,y1-.075),(x1-.075,y+.075,x1+.01,y1-.075)):wb(mb,(q[0],q[1],top),(q[2],q[3],top+.022),'Tuinhout')
    mb.poly([(x+.03,y+.03,top-.05),(x1-.03,y+.03,top-.05),(x1-.03,y1-.03,top-.05),(x+.03,y1-.03,top-.05)],'Aarde');mb.obj(f'Moestuinbak {i+1}',OT,bevel=.003)
# ---------- kippenhok 2,18 x 0,78 x 1,36 m: puntdak, nachthok met luikje, legnest opzij en een ren van gaas
def _hok():
    simple('Stro',(150,122,82),.95);simple('Dakleer',(50,52,56),.95)
    x0,y0,x1,y1=HK;g=min(verh(x0,y0),verh(x1,y1))-.01;t=.042;H=.96;ym=(y0+y1)/2;yd=y0+.74;ov=.10;top=1.36;hel=(top-.03-H-.02)/(ym-y0+ov);T='Tuinhout';mb=MB()
    zr=lambda y:g+top-.03-abs(y-ym)*hel                                           # onderkant dakplaat
    def plaat(yz,xa,xb,m):                                                         # profiel in het vlak van de voorkant, met dikte langs X
        A=[Vector((xb,y,z)) for y,z in yz];B=[Vector((xa,y,z)) for y,z in yz];n=len(yz);mb.poly(A,m);mb.poly(B[::-1],m)
        for k in range(n):q=(k+1)%n;mb.poly([B[k],B[q],A[q],A[k]],m)
    for x in (x0,x1-t):
        for y in (y0,yd,y1-t):wb(mb,(x,y,g-.03),(x+t,y+t,g+H),T)
        for z in (g,g+H-t):wb(mb,(x,y0+t,z),(x+t,y1-t,z+t),T)
        wb(mb,(x,y0+t,g+.40),(x+t,yd,g+.44),T)
    for y in (y0,y1-t):
        for z in (g,g+H-t):wb(mb,(x0+t,y,z),(x1-t,y+t,z+t),T)
    def rabat(rx,ry,za,zb_,as_,n):                                                 # liggende planken
        h=(zb_-za)/n
        for k in range(n):
            if as_=='x':wb(mb,(rx,ry[0],za+k*h+.0015),(rx+.018,ry[1],za+(k+1)*h-.0015),T)
            else:wb(mb,(ry[0],rx,za+k*h+.0015),(ry[1],rx+.018,za+(k+1)*h-.0015),T)
    rabat(x0-.004,(y0+.01,y1-.01),g+.02,g+H,'x',8)                                  # achterwand dicht, tegen wind en inkijk
    rabat(y0-.004,(x0+.01,x1-.01),g+.02,g+H,'y',8);rabat(yd+.012,(x0+t,x1-t),g+.60,g+H,'y',3);wb(mb,(x0+t,yd+.012,g+.42),(x0+.20,yd+.03,g+.60),T);wb(mb,(x0+.46,yd+.012,g+.42),(x1-t,yd+.03,g+.60),T)
    rabat(x1-.012,(y0+.004,y0+.345),g+.42,g+H,'x',5)
    wb(mb,(x0+t,y0+t,g+.40),(x1-t,yd,g+.42),T)
    for k in range(4):q=y0+.358+k*.092;wb(mb,(x1-.010,q,g+.455),(x1+.012,q+.089,g+H-.012),T)      # luikje van staande planken
    for z in (.53,.85):mb.box((x1+.010,y0+.335,g+z),(x1+.016,y0+.385,g+z+.035),'Zink')
    mb.box((x1+.012,y0+.69,g+.68),(x1+.022,y0+.75,g+.70),'Zink')
    for xa in (x0-.004,x1-.014):                                                    # topgevel van twee planken
        for za,zb_ in ((H,H+.13),(H+.134,top-.06)):
            f=lambda z:min(ym-y0,(g+top-.045-z)/hel);p,q=f(g+za),f(g+zb_);plaat([(ym-p,g+za),(ym+p,g+za),(ym+q,g+zb_),(ym-q,g+zb_)],xa,xa+.018,T)
    xa,xb=x0-.05,x1+.05                                                              # dak met dakleer en windveren
    for sg in (-1,1):
        e=ym+sg*(ym-y0+(ov if sg<0 else .12))
        for lo,hi,m,ex in ((0,.014,T,0),(.014,.021,'Dakleer',.004)):
            q=[(ym,zr(ym)+lo),(e,zr(e)+lo),(e,zr(e)+hi),(ym,zr(ym)+hi)];plaat(q if sg>0 else q[::-1],xa+.018-ex,xb-.018+ex,m)
        for x in (xa,xb-.018):q=[(ym,zr(ym)-.055),(e,zr(e)-.055),(e,zr(e)+.030),(ym,zr(ym)+.030)];plaat(q if sg>0 else q[::-1],x,x+.018,T)
    n0=y0-.26;nz=g+.44                                                                # legnest
    for k in range(2):
        wb(mb,(x0+.12,n0+.03,nz+k*.115),(x0+.138,y0,nz+k*.115+.112),T);wb(mb,(x1-.138,n0+.03,nz+k*.115),(x1-.12,y0,nz+k*.115+.112),T);wb(mb,(x0+.138,n0+.03,nz+k*.115),(x1-.138,n0+.048,nz+k*.115+.112),T)
    wb(mb,(x0+.12,n0+.03,nz-.02),(x1-.12,y0,nz),T)
    for x in (x0+.12,x1-.138):plaat([(n0+.03,nz+.227),(y0,nz+.227),(y0,nz+.31)],x,x+.018,T)
    for lo,hi,m,ex in ((0,.014,T,0),(.014,.021,'Dakleer',.003)):plaat([(n0,nz+.222+lo),(y0,nz+.315+lo),(y0,nz+.315+hi),(n0,nz+.222+hi)],x0+.09-ex,x1-.09+ex,m)
    A,B=Vector((x0+.33,yd+.72,g+.03)),Vector((x0+.33,yd+.03,g+.42));sd=Vector((.09,0,0));up=Vector((0,.012,.02))       # loopplank
    F=[A-sd,A+sd,B+sd,B-sd];mb.poly([p+up for p in F][::-1],T);mb.poly(F,T)
    for k in range(1,8):p=A.lerp(B,k/8)+up;mb.cyl(p-sd,p+sd,.008,T,6)
    for q in ((y1-.014,g+t+.01),):                                                    # deurtje in de kopse kant
        for a,b_,c,e in ((x0+t,x0+t+.04,.05,H-.05),(x1-t-.04,x1-t,.05,H-.05),(x0+t,x1-t,.05,.09),(x0+t,x1-t,H-.09,H-.05)):wb(mb,(a,q[0]+.012,g+c),(b_,q[0]+.030,g+e),T)
        mb.box((x0+.06,y1+.016,g+.45),(x0+.12,y1+.024,g+.47),'Zink')
    mb.poly([(x0+t,y0+t,g+.028),(x1-t,y0+t,g+.028),(x1-t,y1-t,g+.028),(x0+t,y1-t,g+.028)],'Stro');mb.obj('Kippenhok',OT,bevel=.002)
    mb=MB();rr=.0011;d_=.034;xg=x1-t/2                                               # gaas
    for a,b_,h in ((y0+t,yd,.40),(yd+t,y1-t,H-t)):
        for y in np.arange(a,b_,d_):mb.cyl((xg,y,g+t),(xg,y,g+h),rr,'Zink',4,caps=False)
        for z in np.arange(g+t,g+h,d_):mb.cyl((xg,a,z),(xg,b_,z),rr,'Zink',4,caps=False)
    for x in np.arange(x0+t,x1-t,d_):mb.cyl((x,y1-t/2,g+t),(x,y1-t/2,g+H-t),rr,'Zink',4,caps=False)
    for z in np.arange(g+t,g+H-t,d_):mb.cyl((x0+t,y1-t/2,z),(x1-t,y1-t/2,z),rr,'Zink',4,caps=False)
    mb.obj('Gaas kippenhok',OT);print('HOK totaal',round(y1+.12-n0,2),'x',round(xb-xa,2),'x',round(top,2),'| tot overkapping',round(n0-12.90,2),'| tot hangmatrand',round(16.55-y1-.12,2))
_hok()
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
DR=(7.35, 8.2, 2.12);DV=(.50,1.46,2.14);vert('x',xs+.03,y0,YS,-1,[DR]);vert('y',y0+.03,x0,3.06,-1,[DV]);vert('y',y0+.03,xi,xs,1,[DV]);vert('y',YS-.03,xs,x1,1)
for q in ((DV[0]-.03,DV[0]+.02),(DV[1]-.02,DV[1]+.03)):mb.box((q[0],y0-.005,zb),(q[1],y0+.065,DV[2]+.05),'Staal zwart')
mb.box((DV[0]+.02,y0-.005,DV[2]),(DV[1]-.02,y0+.065,DV[2]+.05),'Staal zwart')
wb(mb,(xs,y1-.14,zb),(xs+.14,y1,H2-.02),'Ceder');wb(mb,(xs,YS-.01,zb),(xs+.10,YS+.09,H2-.02),'Ceder')          # staanders
wb(mb,(xi,y1-.11,H2-.24),(x1,y1-.03,H2-.02),'Ceder');wb(mb,(xs+.03,YS+.09,H2-.24),(xs+.11,y1-.14,H2-.02),'Ceder');wb(mb,(x1-.06,YS,H2-.20),(x1,y1-.11,H2-.02),'Ceder');wb(mb,(xi,y0+.06,H2-.20),(xi+.06,y1-.11,H2-.02),'Ceder')
hx0,hx1,hy0,hy1=2.30,4.20,10.0,12.25;HOL=[(.62,1.30,7.20,12.35),(hx0,hx1,hy0,hy1)]                         # twee lichtstraten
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
mb=MB();ye=y1+.14;VR=[(y0-1,y1+1,.085)];mb.box((x0+.022,y0+.03,-.35),(xi-.022,ye,H2-.02),'Staal zwart')          # stijlwerk met betonnen/stalen voet
vert('x',x0+.022,y0+.008,ye,-1,VR);vert('x',xi-.022,y0+.06,ye,1,VR);vert('y',ye,x0,xi,1,[(-9,9,.085)]);mb.obj('Houten wand straatzijde',OT,bevel=.002)
# deur naar de voortuin, naar binnen open tegen de muur
mb=MB();T_=Matrix.Translation((DV[0]+.03,y0+.075,0))@Matrix.Rotation(math.radians(80),4,'Z');dw=.94
for q in ((0,0,.03,.045,.045,2.11),(dw-.045,0,.03,dw,.045,2.11),(.045,0,.03,dw-.045,.045,.09),(.045,0,2.05,dw-.045,.045,2.11),(.045,0,1.02,dw-.045,.045,1.07)):mb.box((q[0],q[1],q[2]),(q[3],q[4],q[5]),'Staal zwart',rot=T_)
for i in range(12):a=.004+(dw-.008)*i/12;wb(mb,(a,-.022,.03),(a+(dw-.008)/12-.006,0,2.11),'Ceder',T_)
for y in (-.055,.085):mb.cyl(T_@Vector((dw-.10,y,1.05)),T_@Vector((dw-.24,y,1.05)),.010,'Zink',10);mb.cyl(T_@Vector((dw-.10,-.02 if y<0 else .045,1.05)),T_@Vector((dw-.10,y,1.05)),.010,'Zink',10)
mb.obj('Poortdeur voortuin',OT,bevel=.002)
mb=MB();uvf=lambda k,P:[(p[0]-TX0,p[1]-HY1) if k[0]=='z' else (p[0]+p[1],.3+p[2]) for p in P]
mb.box((xi-.01,YS-.02,-.30),(x1,HY1-.06,FL),'Terrastegel',uvf);mb.box((xi-.01,y0-.02,-.30),(xs+.03,YS-.02,FL),'Terrastegel',uvf);mb.obj('Vloer overkapping',OT)
gaten=[dens([(a-.05,c-.05),(b+.05,c-.05),(b+.05,d+.05),(a-.05,d+.05)],.2) for a,b,c,d in HOL];rnd_=dens([(rx0+.05,ry0+.05),(rx1-.01,ry0+.05),(rx1-.01,ry1-.05),(rx0+.05,ry1-.05)],.2)
sd=region('Groendak',[rnd_]+gaten,lambda x,y:pip(rnd_,x,y)&~pip(gaten[0],x,y)&~pip(gaten[1],x,y),'Aarde',lambda x,y:H2+.14,.2)
scatter(sd,'Sedum',src('Sedumpollen',[tuft(f'sedum{i}',40,.06,700+i,'Sedum',.05,.004) for i in range(4)]),420,.6,1.4,33)
WAND='straat'
hy_=(8,9);hd=.33
def zitmeubel(nm,T_,br,n,groen,arm=(1,1)):                      # br breed (y), zit kijkt naar -x; achterkant op x=0
    mb=MB();d=.82;w2=br/2
    for px_ in (-d,-.06):
        for y,k in ((-w2,arm[0]),(w2-.06,arm[1])):mb.box((px_,y,0),(px_+.06,y+.06,.60 if k or px_>-.1 else .20),'Teak',rot=T_)
    mb.box((-d,-w2,.20),(0,w2,.27),'Teak',rot=T_);[mb.box((-d,q,.58),(0,q+.07,.62),'Teak',rot=T_) for q,k in ((-w2,arm[0]),(w2-.07,arm[1])) if k];mb.box((-.05,-w2,.58),(0,w2,.64),'Teak',rot=T_)
    mb.obj(nm,OT,bevel=.006);mb=MB();w=(br-.16)/n
    for i in range(n):
        c=-w2+.08+i*w;mb.box((-d+.01,c+.005,.27),(-.10,c+w-.005,.43),'Kussen',rot=T_)
        mb.box((-.24,c+.02,.42),(-.06,c+w-.02,.84),'Kussen',rot=T_@Matrix.Translation((0,0,.4))@Matrix.Rotation(math.radians(9),4,'Y')@Matrix.Translation((0,0,-.4)))
    for y,g_ in groen:mb.box((-.07,-.21,-.21),(.07,.21,.21),g_,rot=T_@Matrix.Translation((-.33,y,.64))@Matrix.Rotation(math.radians(20),4,'Y')@Matrix.Rotation(math.radians(8),4,'X'))
    mb.obj(nm+' kussens',OT,bevel=.04)

KRY=12.52;simple('Kleed rand',(92,82,70),.98);simple('Plaid',(150,84,52),.97);NAAR=lambda x,y,g=-90:Matrix.Translation((x,y,FL))@Matrix.Rotation(math.radians(g),4,'Z')
def kleed(a,b,c,d):mb=MB();mb.box((a,b,FL),(c,d,FL+.010),'Kleed rand');mb.box((a+.07,b+.07,FL+.004),(c-.07,d-.07,FL+.013),'Kleed');mb.obj('Buitenkleed',OT,bevel=.003)
def tafel(x,y,r,h=.40):
    mb=MB();mb.cyl((x,y,FL+h-.04),(x,y,FL+h),r,'Teak',40);mb.cyl((x,y,FL+.012),(x,y,FL+h-.04),.045,'Staal zwart',16);mb.cyl((x,y,FL+.012),(x,y,FL+.03),r*.6,'Staal zwart',32);mb.cyl((x,y,FL+h),(x,y,FL+h+.012),r*.45,'Staal zwart',32)
    for a,g in ((.4,.10),(2.5,.07),(4.6,.13)):q=(x+r*.22*math.cos(a),y+r*.22*math.sin(a));mb.cyl((*q,FL+h+.012),(*q,FL+h+.012+g),.032,'Kussen',18)
    mb.obj('Ronde tafel',OT)
def poef(*L):
    mb=MB()
    for x,y in L:mb.cyl((x,y,FL+.012),(x,y,FL+.40),.25,'Kussen',28)
    mb.obj('Poefs',OT,bevel=.04)
pp=[]
def keukenY(kx0,kx1,ky0,nk,plank=True):                    # langs de schuurwand
    mb=MB();ky1=ky0+.60;mb.box((kx0+.03,ky0,FL+.06),(kx1-.02,ky1-.05,FL+.88),'Staal zwart');w=(kx1-kx0)/nk
    for i in range(nk):
        for j in range(5):wb(mb,(kx0+i*w+.012,ky1-.05,FL+.09+j*.158),(kx0+(i+1)*w-.012,ky1-.028,FL+.09+j*.158+.152),'Ceder')
    mb.box((kx0-.02,ky0,FL+.88),(kx1,ky1,FL+.92),'Werkblad');mb.cyl((kx1-.5,ky0+.09,FL+.92),(kx1-.5,ky0+.09,FL+1.2),.012,'Staal zwart');mb.cyl((kx1-.5,ky0+.09,FL+1.2),(kx1-.5,ky0+.27,FL+1.2),.012,'Staal zwart')
    if plank:
        for z in (1.42,1.76):wb(mb,(kx0+.2,ky0,z),(kx1-.2,ky0+.20,z+.03),'Teak')
        for z in (1.45,1.79):
            for k in range(int((kx1-kx0-.6)/.34)):x=kx0+.34+k*.34;mb.cyl((x,ky0+.105,z),(x,ky0+.105,z+.11),.040,'Terracotta',18,.055);pp.append((x,ky0+.105,z+.10))
    mb.obj('Buitenkeuken',OT,bevel=.002)
def keukenX(y0_,y1_,nk):                                    # langs de gevel van het huis
    mb=MB();a=x1-.02;c=a-.60;mb.box((c+.05,y0_+.03,FL+.06),(a,y1_-.03,FL+.88),'Staal zwart');w=(y1_-y0_)/nk
    for i in range(nk):
        for j in range(5):wb(mb,(c+.028,y0_+i*w+.012,FL+.09+j*.158),(c+.05,y0_+(i+1)*w-.012,FL+.09+j*.158+.152),'Ceder')
    mb.box((c,y0_-.01,FL+.88),(a,y1_+.01,FL+.92),'Werkblad');wb(mb,(a-.20,y0_+.1,1.45),(a,y1_-.1,1.48),'Teak')
    for k in range(5):y=y0_+.25+k*.32;mb.cyl((a-.10,y,1.48),(a-.10,y,1.59),.040,'Terracotta',18,.055);pp.append((a-.10,y,1.58))
    mb.obj('Buitenkeuken',OT,bevel=.002)
def hout(x,y0_,y1_,h):                                      # haardhout tegen de houten wand
    mb=MB()
    for y in (y0_,y1_-.03):
        for q in (x,x+.31):mb.box((q,y,FL),(q+.03,y+.03,h+.12),'Staal zwart')
        mb.box((x,y,h+.09),(x+.34,y+.03,h+.12),'Staal zwart');mb.box((x,y,.10),(x+.34,y+.03,.13),'Staal zwart')
    z=.19;r_=0
    while z<h:
        y=y0_+.09+(.055 if r_%2 else 0)
        while y<y1_-.08:mb.cyl((x+.01,y,z),(x+.33,y,z),.050,'Schors hout',9);mb.cyl((x+.33,y,z),(x+.333,y,z),.043,'Kops hout',9);y+=.108
        z+=.094;r_+=1
    mb.obj('Haardhout',OT)

LTX,LTY=3.02,10.44;kleed(2.05,9.37,4.35,11.75)
zitmeubel('Hoekbank tuinzicht',NAAR(3.36,YS+.10),3.14,4,((-1.28,'Kussen groen'),(-.86,'Kussen zand'),(.55,'Kussen bruin'),(1.0,'Kussen zand')),(1,0))
zitmeubel('Hoekbank gevel',Matrix.Translation((x1-.08,10.53,FL)),1.98,2,((.70,'Kussen groen'),(.28,'Kussen bruin')),(0,1))
tafel(LTX,LTY,.48);poef((2.30,11.45));mb=MB()
for k in range(10):wb(mb,(xs+.02,YS+.06+k*.085,FL),(xs+.075,YS+.095+k*.085,H2-.20),'Ceder')
mb.obj('Lattenscherm',OT,bevel=.002)
# steenwand naar foto: onregelmatige gekloofde stenen van 18-45 cm, ronde hoeken, zandkleurige voeg
def steenwand():
    rs=random.Random(11);a_,b_={'achter':(xs+.115,x1),'huis':(YS+.012,y1-.01),'straat':(y0+.10,y1-.06)}[WAND];za,zb_=FL,H2-.05
    PT={'achter':lambda u,d,z:(u,YS+d,z),'huis':lambda u,d,z:(5.03-d,u,z),'straat':lambda u,d,z:(xi+d,u,z)}[WAND];ST=['Steenwand']
    for nm,c,e in zip(ST,((206,187,156),),((247,238,220),)):
        m_stone(nm,srgb(*c),srgb(*e),.9,False)
        for q in M[nm].node_tree.nodes:
            if q.type=='BUMP':q.inputs['Distance'].default_value=.035;q.inputs['Strength'].default_value=1
            if q.type=='TEX_NOISE' and abs(q.inputs['Scale'].default_value-9)<.01:q.inputs['Scale'].default_value=15;q.inputs['Roughness'].default_value=.62
    simple('Steenvoeg',(220,207,182),.98);mb=MB();mb.box(PT(a_,-.02,za),PT(b_,.013,zb_),'Steenvoeg');mb.obj('Steenvoeg',OT)
    pt=[];pg=0
    while pg<1800*(b_-a_):
        p=(rs.uniform(a_-.25,b_+.25),rs.uniform(za-.25,zb_+.25));pg+=1;rr=rs.choice((.155,.19,.225,.27))
        if all(((p[0]-q[0])*.82)**2+(p[1]-q[1])**2>((rr+q[2])/2)**2 for q in pt):pt.append((*p,rr))
    def knip(P,m,nn):                                     # halfvlak (p-m).nn<=0
        R=[]
        for u,w in zip(P,P[1:]+P[:1]):
            du=(u[0]-m[0])*nn[0]+(u[1]-m[1])*nn[1];dw=(w[0]-m[0])*nn[0]+(w[1]-m[1])*nn[1]
            if du<=0:R.append(u)
            if du*dw<0:f=du/(du-dw);R.append((u[0]+(w[0]-u[0])*f,u[1]+(w[1]-u[1])*f))
        return R
    mb=MB();nst_=0;opp=0;mt_=[]
    for c in pt:
        P=[(c[0]-.6,c[1]-.6),(c[0]+.6,c[1]-.6),(c[0]+.6,c[1]+.6),(c[0]-.6,c[1]+.6)];vg=rs.uniform(.007,.012)
        for q in pt:
            dx,dz=q[0]-c[0],q[1]-c[1];l=math.hypot(dx,dz)
            if q is c or l>1.1:continue
            t_=.5+(c[2]**2-q[2]**2)/(8*l*l);P=knip(P,(c[0]+dx*t_-dx/l*vg,c[1]+dz*t_-dz/l*vg),(dx/l,dz/l))
            if len(P)<3:break
        for m,nn in (((a_+.004,0),(-1,0)),((b_-.004,0),(1,0)),((0,za+.004),(0,-1)),((0,zb_-.004),(0,1))):
            if len(P)>2:P=knip(P,m,nn)
        if len(P)<3:continue
        A=abs(sum(u[0]*w[1]-w[0]*u[1] for u,w in zip(P,P[1:]+P[:1])))/2
        if A<.0015:continue
        for f_ in (.16,.22):P=[(u[0]*(1-f)+w[0]*f,u[1]*(1-f)+w[1]*f) for u,w in zip(P,P[1:]+P[:1]) for f in (f_,1-f_)]
        L_=[math.dist(u,w) for u,w in zip(P,P[1:]+P[:1])];tot=sum(L_);nn=max(14,min(30,int(tot/.032)));R=[]      # gelijkmatig verdelen
        for k in range(nn):
            d_=tot*k/nn;n_=0
            while d_>L_[n_]:d_-=L_[n_];n_+=1
            u,w=P[n_],P[(n_+1)%len(P)];f=d_/max(L_[n_],1e-6);R.append((u[0]+(w[0]-u[0])*f,u[1]+(w[1]-u[1])*f))
        mx=sum(p[0] for p in R)/nn;mz=sum(p[1] for p in R)/nn;h0=rs.uniform(.012,.020);tx,tz=rs.uniform(-.05,.05),rs.uniform(-.05,.05);sd_=rs.uniform(0,50);mt=rs.choice(ST);ringen=[]
        for k,hh_ in ((1,-.002),(.985,.75),(.955,1),(.80,1),(.60,1),(.40,1),(.20,1)):
            ring=[]
            for p in R:
                x=mx+(p[0]-mx)*k;z=mz+(p[1]-mz)*k;y=.010 if k==1 else .013+h0*hh_*(1+0)+(tx*(x-mx)+tz*(z-mz))*hh_*.5+(.008*mn.noise(Vector((x*10+sd_,z*10,sd_)))+.007*mn.noise(Vector((x*27,z*27,sd_))))*min(1,hh_);ring.append(PT(x,max(.008,y),z))
            ringen.append(ring)
        lk=sum(u[0]*w[1]-w[0]*u[1] for u,w in zip(R,R[1:]+R[:1]))*(-1 if WAND=='straat' else 1)>0                       # buitenkant naar +Y
        for A_,B_ in zip(ringen,ringen[1:]):
            for k in range(nn):
                q=(k+1)%nn;F_=[A_[q],A_[k],B_[k],B_[q]];mb.poly(F_ if lk else F_[::-1],mt)
        mb.poly(ringen[-1][::-1] if lk else ringen[-1],mt);nst_+=1;opp+=A
    mb.obj('Steenwand',OT,smooth=True);print('STEENWAND',nst_,'stenen, gemiddeld',round(math.sqrt(opp/nst_)*100),'cm, bedekking',round(opp/((b_-a_)*(zb_-za)),2),'wand',round((b_-a_),2),'x',round(zb_-za,2),'vlakken',len(mb.f))
steenwand()
# keukenblok tegen de houten wand aan de straatkant
KY0,KY1,KD=10.35,11.95,.55;mb=MB();a=xi+(.055 if WAND=='straat' else .02);mb.box((a,KY0+.03,FL+.06),(a+KD-.05,KY1-.03,FL+.88),'Staal zwart');w=(KY1-KY0)/2
for i in range(2):
    for j in range(5):wb(mb,(a+KD-.05,KY0+i*w+.012,FL+.09+j*.158),(a+KD-.028,KY0+(i+1)*w-.012,FL+.09+j*.158+.152),'Ceder')
    mb.box((a+KD-.028,KY0+i*w+.14,FL+.80),(a+KD-.012,KY0+(i+1)*w-.14,FL+.815),'Staal zwart')
mb.box((a,KY0-.01,FL+.88),(a+KD,KY1+.01,FL+.92),'Werkblad');mb.box((a+.12,KY1-.55,FL+.915),(a+.44,KY1-.15,FL+.925),'Staal zwart');mb.cyl((a+.07,KY1-.35,FL+.92),(a+.07,KY1-.35,FL+1.2),.012,'Staal zwart');mb.cyl((a+.07,KY1-.35,FL+1.2),(a+.25,KY1-.35,FL+1.2),.012,'Staal zwart')
wb(mb,(a,KY0+.08,1.45),(a+.19,KY1-.08,1.48),'Teak')
for k in range(5):y=KY0+.25+k*.28;mb.cyl((a+.10,y,1.48),(a+.10,y,1.59),.040,'Terracotta',18,.055);pp.append((a+.10,y,1.58))
wb(mb,(a+.14,KY0+.22,FL+.92),(a+.40,KY0+.62,FL+.945),'Teak');mb.obj('Buitenkeuken',OT,bevel=.002)
print('LOOP keuken-scherm',round(math.hypot(xs+.02-(a+KD),KY0-(YS+.095+9*.085)),2),'keuken-poef',round(math.hypot(2.30-(a+KD),0)-.25,2),'keuken-paal',round(math.hypot(xs-(a+KD),y1-.14-KY1),2),'keuken-bank',round(1.79-(a+KD),2))
# buitenkraan met slang aan een haak, putrooster eronder en een gieter ernaast
wx=5.03;mb=MB();mb.cyl((wx,KRY,.60),(wx-.012,KRY,.60),.032,'Zink',20);mb.cyl((wx,KRY,.60),(wx-.11,KRY,.60),.013,'Zink',14);mb.cyl((wx-.10,KRY,.605),(wx-.10,KRY,.535),.012,'Zink',14);mb.cyl((wx-.10,KRY,.535),(wx-.10,KRY,.505),.016,'Zink',14)
mb.cyl((wx-.065,KRY,.605),(wx-.065,KRY,.645),.008,'Zink',10);mb.box((wx-.072,KRY-.035,.642),(wx-.058,KRY+.035,.654),'Staal zwart');mb.obj('Buitenkraan',OT)
mb=MB();mb.box((wx-.24,KRY-.12,FL),(wx-.02,KRY+.12,FL+.006),'Zink')
for k in range(7):mb.box((wx-.22,KRY-.098+k*.030,FL+.004),(wx-.04,KRY-.084+k*.030,FL+.009),'Staal zwart')
mb.obj('Putrooster',OT)
mb=MB();hz0=1.18;mb.box((wx-.10,KRY-.03,hz0),(wx,KRY+.03,hz0+.03),'Staal zwart')
for k in range(4):
    R0=.150+.006*(k%2);xk=wx-.025-.020*k
    for a in range(28):
        p,q=[(xk,KRY+R0*math.sin(2*math.pi*b/28),hz0-.115+R0*1.02*math.cos(2*math.pi*b/28)) for b in (a,a+1)];mb.cyl(p,q,.0095,'Kussen groen',8)
mb.obj('Tuinslang',OT,smooth=True)
R_.seed(78)
kx,ky=.70,12.36;bol('Kamado',(kx,ky,FL+.80),.235,'Kamado',1.22);mb=MB();mb.cyl((kx,ky,FL+.80),(kx,ky,FL+.835),.243,'Zink',36);mb.cyl((kx,ky,FL+1.06),(kx,ky,FL+1.14),.045,'Staal zwart',16);mb.box((kx-.10,ky+.25,FL+.88),(kx+.10,ky+.275,FL+.905),'Teak')
for a in (.78,2.35,3.92,5.5):mb.cyl((kx+.20*math.cos(a),ky+.20*math.sin(a),FL),(kx+.18*math.cos(a),ky+.18*math.sin(a),FL+.62),.013,'Staal zwart',8)
for a in (.78,2.35,3.92,5.5):x,y=kx+.20*math.cos(a),ky+.20*math.sin(a);mb.cyl((x-.012,y,FL+.035),(x+.012,y,FL+.035),.035,'Staal zwart',18)
mb.cyl((kx,ky,FL+.60),(kx,ky,FL+.625),.20,'Staal zwart',28);mb.obj('Kamado onderstel',OT)
# --- hanglampen in de lichtstraat
PEN=[(LTX,LTY,1.80)];mb=MB();mb.box((LTX-.02,hy0,H2+.0),(LTX+.02,hy1,H2+.04),'Staal zwart')          # een grote kap boven de tafel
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
def _sfeer():
    global OS,LAN,KLP
    OS=[];mb=MB();zk=2.36
    for (ax,ay),(bx,by),nb in (((4.93,12.70),(1.73,12.70),3),((1.48,12.70),(.46,12.70),1)):
        for b in range(nb):
            q=[Vector((ax+(bx-ax)*(b+t_)/nb,ay+(by-ay)*(b+t_)/nb,zk-.15*4*t_*(1-t_))) for t_ in [k/14 for k in range(15)]]
            for u,w in zip(q,q[1:]):mb.cyl(u,w,.004,'Staal zwart',6,caps=False)
            for k in (2,5,9,12):p=q[k];OS.append(p);mb.cyl(p,p-Vector((0,0,.045)),.011,'Staal zwart',10);bol(f'Overkaplampje {len(OS)}',tuple(p-Vector((0,0,.070))),.026,'Lampglas',1.2)
    LAN=[(1.92,12.40,.44,.20),(2.20,12.56,.29,.15)]
    for x,y,h,w in LAN:
        g=w/2
        for sx in (-1,1):
            for sy_ in (-1,1):mb.box((x+sx*g-.007,y+sy_*g-.007,FL),(x+sx*g+.007,y+sy_*g+.007,FL+h),'Staal zwart')
        mb.box((x-g-.012,y-g-.012,FL),(x+g+.012,y+g+.012,FL+.018),'Staal zwart');mb.box((x-g-.012,y-g-.012,FL+h),(x+g+.012,y+g+.012,FL+h+.016),'Staal zwart');mb.cyl((x,y,FL+h+.016),(x,y,FL+h+.05),g*.45,'Staal zwart',20)
        mb.cyl((x,y,FL+.018),(x,y,FL+h*.42),g*.46,'Kussen',22);bol('Kaarsvlam',(x,y,FL+h*.42+.026),.011,'Lampglas',2.0)
    KLP=(.58,11.18,FL+.92);x,y,z=KLP;mb.cyl((x,y,z),(x,y,z+.012),.055,'Staal zwart',24);mb.cyl((x,y,z+.012),(x,y,z+.24),.008,'Staal zwart',10);mb.cyl((x,y,z+.222),(x,y,z+.238),.05,'LED',20);mb.cyl((x,y,z+.238),(x,y,z+.285),.085,'Staal zwart',28,.03)
    KRS=[(LTX+.48*.22*math.cos(a),LTY+.48*.22*math.sin(a),FL+.412+g) for a,g in ((.4,.10),(2.5,.07),(4.6,.13))]
    for x,y,z in KRS:bol('Kaarsvlam tafel',(x,y,z+.022),.009,'Lampglas',2.0)
    mb.obj('Sfeerlampen overkapping',OT)
_sfeer()
# ronde eettafel 1.30 m met 6 stoelen: past bij de ronde voorrand
ex,ey,z0=8.06,14.72,TZ;mb=MB();n_=9
for i in range(n_):
    a,b=-.65+1.3*i/n_+.0015,-.65+1.3*(i+1)/n_-.0015;c=R_.choice((0,1,2,3,4,6,7));o_=R_.random();ys=[a+(b-a)*k/6 for k in range(7)];w=[math.sqrt(max(0,.65**2-q*q)) for q in ys];U=lambda k,x:((c+.05+.9*k/6)/8,x/1.9+o_)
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
for i in range(6):a=math.radians(47+60*i);eetstoel(ex+.80*math.cos(a),ey+.80*math.sin(a),a-math.pi/2,f'Eetstoel {i+1}')
# ---------- poort (spijlen, zwart) op de lijn uit de tekening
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
def bush(name,seed,Rr,H,n,L,mt='Struik',fl=None,nf=0,fr=.032):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[]
    lob=[(r.uniform(-.45,.45)*Rr,r.uniform(-.45,.45)*Rr,r.uniform(.45,.75)) for _ in range(5)]
    def surf():
        a=r.uniform(0,6.283);b=math.acos(r.uniform(0,1));o=Vector((math.cos(a)*math.sin(b),math.sin(a)*math.sin(b),math.cos(b)));l=r.choice(lob);return Vector((l[0],l[1],0))+Vector((o.x*Rr*l[2],o.y*Rr*l[2],o.z*H*(l[2]+.28))),o
    for _ in range(n):
        p,o=surf();p=p*r.uniform(.72,1.0);k=len(f);leafmesh(v,f,ti,p,Vector((o.x+r.gauss(0,.6),o.y+r.gauss(0,.6),r.gauss(-.05,.45))),(o+Vector((r.gauss(0,.4),r.gauss(0,.4),.6))).normalized(),L*r.uniform(.6,1.15),min(1,max(0,r.gauss(.4,.22)+.25*(p.z/H-.5))));mi+=[0]*(len(f)-k)
    for _ in range(nf):
        p,o=surf();o=(o+Vector((0,0,.8))).normalized();p=p+o*.025
        if o.z<.45:continue
        for _ in range(int(34*(fr/.032)**1.3)):
            q=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();c=p+q*fr;u=q.orthogonal().normalized()*.009*(fr/.032)**.5;w=q.cross(u);b=len(v);v+=[c-u,c-w,c+u,c+w];ti+=[r.random()]*4;f.append((b,b+1,b+2,b+3));mi.append(1)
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
BO=[boom('Meerstammige boom A',5,2.9,4,7500),boom('Meerstammige boom B',9,2.6,3,6000),boom('Vuurplekboom A',21,2.9,1,3600,.42,.03,.85),boom('Vuurplekboom B',27,2.75,2,3800,.42,.09,.80),boom('Vuurplekboom C',33,3.0,1,3600,.45,.03,.80)]
PM['hort']=[bush(f'Hortensia {i}',140+i,.27,1.02,1050,.075,'Struik','Bloem wit',40,.058) for i in range(3)];PM['groen']=[bush(f'Groene heester {i}',150+i,.26,.98,1100,.062,'Struik') for i in range(3)]
# ---- groenten met een eigen bouw (uitgevoerd in de naamruimte van het ontwerp)
class _G:
    def __init__(s,seed):s.r=random.Random(seed);s.v,s.f,s.ti,s.mi=[],[],[],[]
    def buis(s,a,b,ra,rb,m,n=6,t=.5):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);k=len(s.v)
        for p,q in ((a,ra),(b,rb)):
            for i in range(n):s.v.append(p+(u*math.cos(i*6.2832/n)+w*math.sin(i*6.2832/n))*q);s.ti.append(t)
        for i in range(n):s.f.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i));s.mi.append(m)
    def bol(s,c,rad,m,t=.5,pl=.92,fijn=(6,9)):
        c=Vector(c);k=len(s.v);R,S=fijn
        for i in range(R+1):
            for j in range(S):a=math.pi*i/R;b=6.2832*j/S;s.v.append(c+Vector((math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)*pl))*rad);s.ti.append(t)
        for i in range(R):
            for j in range(S):s.f.append((k+i*S+j,k+(i+1)*S+j,k+(i+1)*S+(j+1)%S,k+i*S+(j+1)%S));s.mi.append(m)
    def blaadje(s,c,d,up,L,t,m=0):n=len(s.f);leafmesh(s.v,s.f,s.ti,Vector(c),Vector(d),Vector(up),L,t);s.mi+=[m]*(len(s.f)-n)
    def lang(s,p,h,el,L,W,buig,t,m=0,golf=0.,vorm=.72,seg=9,kom=.3):
        """lang blad vanaf p in richting h, met middennerf, omgebogen top en gegolfde rand"""
        r=s.r;sd=Vector((-h.y,h.x,0));d=(h*math.cos(el)+Vector((0,0,math.sin(el)))).normalized();c=Vector(p);b=len(s.v);f0=r.uniform(0,6)
        for k in range(seg+1):
            u=k/seg;w=W*math.sin(math.pi*min(1,u**vorm*.95+.04))+.0015;up=sd.cross(d);up=up if up.z>0 else -up
            for j in (-1,-.5,0,.5,1):s.v.append(c+sd*w*j+up*(abs(j)**1.5*w*kom+golf*abs(j)*math.sin(f0+k*2.3+j*4)));s.ti.append(min(1,max(0,t+.22*(j==0)+.12*abs(j)**3)))
            d=(d-Vector((0,0,buig))).normalized();c=c+d*L/seg
        for k in range(seg):
            for j in range(4):e=b+k*5+j;s.f.append((e,e+1,e+6,e+5));s.mi.append(m)
    def bloem(s,c,rad,n,m,hart,op=.35):
        c=Vector(c)
        for i in range(n):
            a=i*6.2832/n;h=Vector((math.cos(a),math.sin(a),op)).normalized();q=Vector((-math.sin(a),math.cos(a),0));k=len(s.v);w=rad*2.6/n
            s.v+=[c,c+h*rad*.6-q*w,c+h*rad,c+h*rad*.6+q*w];s.ti+=[.3,.6,.8,.6];s.f.append((k,k+1,k+2,k+3));s.mi.append(m)
        s.bol(c+Vector((0,0,rad*.12)),rad*.26,hart,fijn=(4,6))
    def af(s,name,mats):return finish(name,s.v,s.f,s.ti,s.mi,mats)
def H_(a):return Vector((math.cos(a),math.sin(a),0))
def g_tomaat(seed,h=1.35):
    g=_G(seed);r=g.r;P=[Vector((r.gauss(0,.012)*min(1,i),r.gauss(0,.012)*min(1,i),h*i/12)) for i in range(13)]
    for i in range(12):g.buis(P[i],P[i+1],.009-.0004*i,.0086-.0004*i,1)
    a=r.uniform(0,6)
    for i in range(3 if h>1 else 1,25):
        z=i/25*h*1.02;q=P[min(12,int(z/h*12))];a+=2.4+r.gauss(0,.2);L=(.27 if z<h*.8 else .16)*r.uniform(.8,1.12);d=(H_(a)+Vector((0,0,.45))).normalized();c=Vector((q.x,q.y,z))
        for k in range(6):
            n=c+d*L/6;g.buis(c,n,.0032,.0026,1,4);c=n;d=(d-Vector((0,0,.20))).normalized()
            if k>0:
                sd=d.cross(Vector((0,0,1))).normalized()
                for j in (-1,1):g.blaadje(c,sd*j+d*.55+Vector((0,0,r.gauss(-.15,.12))),Vector((r.gauss(0,.2),r.gauss(0,.2),1)),L*r.uniform(.27,.40),min(1,max(0,r.gauss(.42,.16))))
        g.blaadje(c,d,Vector((0,0,1)),L*.42,r.uniform(.4,.7))
    if h>1:
        for z,kl in ((.30,(2,2,2,2,3)),(.52,(2,2,3,2,3)),(.74,(3,3,4,3)),(.94,(4,4,4))):
            a=r.uniform(0,6);c=Vector((0,0,z))+H_(a)*.02
            for k,m in enumerate(kl):n=c+H_(a)*.030+Vector((0,0,-.022*(k+.3)));g.buis(c,n,.003,.0025,1,4);c=n;g.bol(c+Vector((r.gauss(0,.012),r.gauss(0,.012),-.027)),r.uniform(.022,.029),m)
    return g.af(f'Tomaatplant {seed}',['Tomatenblad','Groente','Tomaat','Tomaat oranje','Tomaat groen'])
def g_kool(seed):
    g=_G(seed);r=g.r;g.buis((0,0,0),(0,0,.26),.017,.014,1)
    for i in range(38):
        q=i/37;a=i*2.4+r.gauss(0,.22);p=H_(a)*.012+Vector((0,0,.08+.20*q));el=.62+.80*q+r.gauss(0,.06);e=p+(H_(a)*math.cos(el)+Vector((0,0,math.sin(el))))*.07;g.buis(p,e,.0045,.0035,1,5)
        g.lang(e,H_(a),el,(.36-.13*q)*r.uniform(.82,1.1),.030*r.uniform(.85,1.15),.17-.09*q+r.gauss(0,.02),r.gauss(.40,.16),0,.007,.92,13,.75)
    return g.af(f'Palmkoolplant {seed}',['Palmkool','Groente'])
def g_snij(seed,steel):
    g=_G(seed);r=g.r
    for i in range(13):
        q=i/12;a=i*2.4+r.gauss(0,.2);el=.85+.6*q;L=(.21-.05*q)*r.uniform(.85,1.1);d=(H_(a)*math.cos(el)+Vector((0,0,math.sin(el)))).normalized();p=H_(a)*.015;e=p+d*L;g.buis(p,e,.0085,.005,1,6);g.lang(e,H_(a),el*.92,.23*r.uniform(.85,1.1),.062,.17,r.gauss(.38,.13),0,.012,.62,9,.18)
    return g.af(f'Snijbietplant {seed}',['Snijbietblad',steel])
def g_sla(seed,mt):
    g=_G(seed);r=g.r
    for i in range(38):
        q=i/37;a=i*2.4+r.gauss(0,.15);g.lang(H_(a)*.008+Vector((0,0,.015+.025*q)),H_(a),.22+1.15*q,(.155-.06*q)*r.uniform(.9,1.1),.058-.012*q,-.05+.06*(1-q),r.gauss(.55-.12*(1-q),.10),0,.013,.95,8,.35)
    return g.af(f'Slakrop {seed}',[mt])
def g_aard(seed,bloei=False):
    g=_G(seed);r=g.r
    for i in range(38):
        a=i*2.4+r.gauss(0,.2);q=(i+1)/38;e=H_(a)*(.02+.14*q)+Vector((0,0,.15-.06*q+r.gauss(0,.012)));g.buis((0,0,.01),e,.0022,.0016,1,4);d=(H_(a)*.9+Vector((0,0,-.12))).normalized();t=min(1,max(0,r.gauss(.42,.15)))
        for j in (-1.15,0,1.15):dd=Vector((d.x*math.cos(j)-d.y*math.sin(j),d.x*math.sin(j)+d.y*math.cos(j),d.z+r.gauss(0,.12)));g.blaadje(e,dd,Vector((0,0,1)),.047*r.uniform(.8,1.12),t)
    for i in range(9):
        a=r.uniform(0,6.28);c=H_(a)*r.uniform(.15,.20)+Vector((0,0,.030 if not bloei else .15));g.buis((0,0,.05),c+Vector((0,0,.02)),.0014,.0012,1,4)
        if bloei:g.bloem(c+Vector((0,0,.02)),.016,5,3,4)
        else:g.bol(c,.0145,2 if r.random()<.75 else 3,.5,1.25)
    return g.af(f'Aardbeiplant {seed}',['Groente','Groente','Aardbei','Bloem wit','Bloemhart'])
def g_goud(seed):
    g=_G(seed);r=g.r
    for i in range(16):
        a=i*2.4;h=r.uniform(.14,.30);e=H_(a)*(.03+.008*i)+Vector((0,0,h));g.buis((0,0,0),e,.003,.002,0,4)
        for k in range(8):u=r.uniform(.1,.9);g.blaadje(e*u,H_(r.uniform(0,6.28))+Vector((0,0,.4)),Vector((0,0,1)),r.uniform(.05,.08),r.gauss(.45,.13))
        if i%3!=2:g.bloem(e+Vector((0,0,.01)),r.uniform(.024,.030),16,1,2,.25)
    return g.af(f'Goudsbloemplant {seed}',['Groente','Goudsbloem','Bloemhart'])
def g_kers(seed):
    """Oost-Indische kers: ronde bladeren die laag over de grond en de rand kruipen"""
    g=_G(seed);r=g.r
    for i in range(46):
        a=r.uniform(0,6.28);q=r.random()**.6*.25;c=H_(a)*q+Vector((0,0,r.uniform(.06,.17)*(1-q)));R=r.uniform(.020,.036);n=Vector((r.gauss(0,.3),r.gauss(0,.3),1)).normalized();u=n.orthogonal().normalized();w=n.cross(u);k=len(g.v);g.v.append(c-n*.004);g.ti.append(.85)
        for j in range(12):g.v.append(c+(u*math.cos(j*.5236)+w*math.sin(j*.5236))*R);g.ti.append(r.uniform(.35,.5))
        for j in range(12):g.f.append((k,k+1+j,k+1+(j+1)%12));g.mi.append(0)
        g.buis(H_(a)*q*.7,c,.0014,.0012,0,4)
        if i%5==0:g.bloem(c+Vector((r.gauss(0,.02),r.gauss(0,.02),.045)),.025,6,1,2,.6)
    return g.af(f'Kersplant {seed}',['Slablad','Goudsbloem','Bloemhart'])
def g_kruid(seed,soort):
    g=_G(seed);r=g.r
    if soort=='tijm':
        for i in range(70):
            a=r.uniform(0,6.28);e=H_(a)*r.uniform(.04,.17)+Vector((0,0,r.uniform(.06,.13)));g.buis(H_(a)*.02,e,.0012,.0008,0,3)
            for k in range(20):u=(k+1)/20;g.blaadje(H_(a)*.02*(1-u)+e*u,H_(r.uniform(0,6.28))+Vector((0,0,.4)),Vector((0,0,1)),.013,r.gauss(.45,.15))
    elif soort=='salie':
        for i in range(26):
            a=i*2.4;e=H_(a)*(.05+.006*i)+Vector((0,0,r.uniform(.17,.30)));g.buis((0,0,0),e,.003,.002,0,4)
            for k in range(11):u=.3+.7*k/10;g.blaadje(e*u,H_(k*1.57+a)+Vector((0,0,.55)),Vector((0,0,1)),r.uniform(.045,.066),r.gauss(.6,.14))
    elif soort=='roos':
        for i in range(24):
            a=i*2.4;p=Vector((0,0,0));e=H_(a)*(.03+.006*i)+Vector((0,0,r.uniform(.28,.50)));g.buis(p,e,.003,.0015,0,4)
            for k in range(58):u=.15+.85*k/57;g.blaadje(e*u,H_(k*2.4)+Vector((0,0,.75)),Vector((0,0,1)),.026,r.gauss(.4,.15))
    else:
        for i in range(150):a=r.uniform(0,6.28);blade(g.v,g.f,g.ti,g.mi,H_(a)*r.uniform(0,.05),H_(a)*r.uniform(.05,.38)+Vector((0,0,1)),r.uniform(.20,.32),.0016,.12,r.gauss(.5,.14),0)
        for i in range(9):a=r.uniform(0,6.28);e=H_(a)*r.uniform(.02,.10)+Vector((0,0,r.uniform(.27,.34)));g.buis((0,0,0),e,.0015,.0012,0,4);g.bol(e,.014,1)
    return g.af(f'Kruid {soort}',['Kruid grijs' if soort in('salie','tijm') else 'Kruid donker','Lavendelbloem'])
def g_boon(seed,H=1.72,R=.33,n=7,vol=1.):
    g=_G(seed);r=g.r
    for k in range(n):
        a=k*6.2832/n
        for i in range(int(46*vol)):
            u=i/46*r.uniform(.96,1.04);c=Vector((math.cos(a)*(R*(1-u)-.03*u),math.sin(a)*(R*(1-u)-.03*u),H*u));w=i*.75;p=c+Vector((math.cos(w),math.sin(w),0))*.016
            h=(H_(a+r.gauss(0,.9))+Vector((0,0,r.gauss(-.1,.25)))).normalized();e=p+h*r.uniform(.05,.11);g.buis(p,e,.0016,.0013,0,4);t=min(1,max(0,r.gauss(.45,.16)));L=r.uniform(.060,.090)*(1-.3*u)
            for j in (-1.3,0,1.3):g.blaadje(e,Vector((h.x*math.cos(j)-h.y*math.sin(j),h.x*math.sin(j)+h.y*math.cos(j),h.z-.45)),Vector((h.x*.4,h.y*.4,1)),L,t)
            if i%9==4 and u>.25:
                for q in range(4):g.bol(e+Vector((r.gauss(0,.012),r.gauss(0,.012),.02+q*.016)),.008,1,fijn=(4,6))
            if i%8==2 and u<.75:
                for q in range(2):s_=e+Vector((r.gauss(0,.02),r.gauss(0,.02),-.01));g.buis(s_,s_+Vector((r.gauss(0,.012),r.gauss(0,.012),-.13)),.005,.003,0,5,.7)
    return g.af(f'Stokboon {seed}',['Groente','Aardbei'])

simple('Tomaat',(196,38,22),.35);simple('Goudsbloem',(240,138,24),.7)
PLC='Beplanting';PTS=[];tel={}
STOK=[]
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
    if P is P8:return
    _zaai(P,[z,7])
    xs=[p[0] for p in P];ys=[p[1] for p in P]
    for _ in range(n):
        x,y=R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))
        if pip(P,[x],[y])[0] and edge(P,x,y)>.11 and free(x,y,.19):pl(k,x,y,z,R_.uniform(.7,1.))
def tree(i,x,y,z,rot):
    o=bpy.data.objects.new(BO[i].name,BO[i]);coll(PLC).objects.link(o);o.location=(x,y,z);o.rotation_euler=(0,0,rot);PTS.append((x,y))
zt_=lambda n:PL_[n][1]-.05
tree(0,10.05,19.4,zt_('Bak 2 boom'),.6);tree(1,10.15,21.45,zt_('Bak 3 grote border') if 'Bak 3 grote border' in PL_ else zt_([k for k in PL_ if k.startswith('Bak 3')][0]),2.2)
TB=[(PC[0]+q*math.cos(math.radians(a)),PC[1]+q*math.sin(math.radians(a)),k,ro) for a,q,k,ro in ((74,2.12,3,1.9),(111,2.18,4,3.1),(146,2.50,2,4.4),(181,2.30,4,.9),(211,2.30,3,5.2))]
for x,y,k,ro in TB:tree(k,x,y,zt_('Bak 8 siergrassen') if pip(PL_['Bak 8 siergrassen'][0],[x],[y])[0] else G0,ro)
_zaai([6])
def _achterbank():
  tel_=0;_n=0
  for a in np.arange(41,232,9.6):
      c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));ruim=min([RB+9]+([(PC[0]-.56)/-c_] if c_<-.05 else [])+([(23.56-PC[1])/s_] if s_>.05 else []))-RB       # diepte tot het hek
      k,w_,sc=(('hort',.27,1.12) if _n%3!=1 else ('groen',.26,1.1)) if ruim>.46 else (('hort',.22,.90) if _n%3!=1 else ('groen',.20,.9));q=RB+min(ruim-w_*.6,w_+.05);x,y=PC[0]+q*c_,PC[1]+q*s_;_n+=1
      if pip(PH,[x],[y])[0] or any((x-u)**2+(y-w)**2<.15**2 for u,w in [(b_[0],b_[1]) for b_ in TB]+PAAL):continue
      pl(k,x,y,zt_('Bak 8 siergrassen') if pip(PL_['Bak 8 siergrassen'][0],[x],[y])[0] else G0,sc);tel_+=1
      if ruim>.95:q=RB+.72;x,y=PC[0]+q*c_,PC[1]+q*s_;pl('groen' if _n%2 else 'hort',x,y,G0,1.25)
  print('ACHTER BANK',tel_)
_achterbank()
for q in (RB+.17,RB+.36,RB+.55,RB+.74):              # lage bodembedekker onder de boompjes, blijft onder de rugleuning
    for a in np.arange(36,236,math.degrees(.235/q)):
        x,y=PC[0]+q*math.cos(math.radians(a)),PC[1]+q*math.sin(math.radians(a))
        if .56<x and y<23.54 and free(x,y,.15) and not pip(PH,[x],[y])[0]:pl('laag',x,y,zt_('Bak 8 siergrassen') if pip(PL_['Bak 8 siergrassen'][0],[x],[y])[0] else G0,1.15)
fill(P1,zt_('Bak 1 terras'),dict(roze=4,pluim=2,laag=2),500);fill(P2,zt_('Bak 2 boom'),dict(struik=2,laag=3,gras=1,fest=1),600)
Z3=zt_('Bak 3 schutting');fill(P3,Z3,dict(hosta=3,pluim=1,laag=2),500,cond=lambda x,y:y<19.3);fill(P3,Z3,dict(lav=6,fest=1),700,cond=lambda x,y:19.3<=y<21.1 and x<9.75);fill(P3,Z3,dict(hosta=3,struik=2,laag=2),700,cond=lambda x,y:y>=20.4)
fill(P4,zt_('Bak 4 terrashoek'),dict(lav=5,wit=1,gras=1,laag=1),700);
fill(P7,zt_('Bak 7 lavendel'),dict(lav=3,wit=2),500);
zo=True
for n_,a_,b_,t_ in (('Tomatenblad',(46,86,34),(104,142,62),.4),('Palmkool',(40,62,48),(104,126,100),.2),('Snijbietblad',(34,84,30),(96,140,52),.35),('Slablad',(96,150,48),(172,204,96),.5),('Slablad rood',(92,40,42),(128,132,62),.45),('Kruid grijs',(104,122,92),(158,172,138),.25),('Kruid donker',(48,78,48),(112,140,92),.25)):m_leaf(n_,srgb(*a_),srgb(*b_),t_)
simple('Tomaat oranje',(222,112,34),.35);simple('Tomaat groen',(122,150,62),.4);simple('Aardbei',(190,24,26),.4);simple('Bloemhart',(206,150,40),.8);simple('Steel rood',(176,34,60),.45);simple('Steel geel',(226,178,52),.45);simple('Bloesem',(240,238,228),.7)
z=zt_('Bak 8 siergrassen');STAP=[(6.88,22.30,z),(6.38,22.38,z),(5.86,22.24,z),(5.36,22.24,z)];TX,TY=6.22,21.82;WIG=[(TX,TY,z)]
PM['g_tom']=[g_tomaat(2)];PM['g_kool']=[g_kool(4)];PM['g_snr']=[g_snij(6,'Steel rood')];PM['g_sng']=[g_snij(7,'Steel geel')];PM['g_sla']=[g_sla(q,'Slablad') for q in (8,)];PM['g_slr']=[g_sla(10,'Slablad rood')]
PM['g_aard']=[g_aard(q,not zo) for q in (11,12)];PM['g_goud']=[g_goud(14)];PM['g_kers']=[g_kers(16)];PM['g_boon']=[g_boon(18)]
for n_ in ('tijm','salie','roos','bies'):PM['g_'+n_]=[g_kruid(19,n_)]
for me_ in PM['g_aard']:
    for q_,m_ in enumerate(me_.materials):
        if m_ and m_.name.startswith('Bloem wit'):me_.materials[q_]=M['Bloesem']
def zet(k,L,sc=1.):
    for x,y in L:pl(k,x,y,z-.045,sc)
zet('g_aard',[(4.98,21.19),(5.28,21.12),(5.58,21.10),(5.88,21.13),(6.17,21.22),(6.43,21.42),(6.65,21.67),(4.93,21.50)])
zet('g_tijm',[(6.84,21.98)]);zet('g_salie',[(6.90,22.68)]);zet('g_roos',[(6.92,23.02)]);zet('g_bies',[(6.60,22.05),(6.60,22.68)])
zet('g_sla',[(5.24,21.43),(5.80,21.42),(5.30,21.72)],1. if zo else .72);zet('g_slr',[(5.52,21.42),(5.02,21.78),(6.06,21.49)],1. if zo else .72)
zet('g_kool',[(5.62,21.80),(5.06,22.10)],1. if zo else .38);zet('g_snr',[(4.80,22.32),(4.78,22.66),(5.10,22.78)],1. if zo else .5);zet('g_sng',[(5.06,22.48),(4.70,22.95)],1. if zo else .5)
for x,y in ((5.52,22.64),(6.02,22.72)):pl('g_tom',x,y,z-.045,1.);STOK.append((x,y,z))
pl('g_tom',6.36,22.86,z-.045,1.);STOK.append((6.36,22.86,z))
if zo:pl('g_boon',TX,TY,z-.045,1.);zet('g_goud',[(5.36,21.98),(5.78,22.55),(6.60,21.86)]);zet('g_kers',[(5.98,21.62),(6.30,22.62),(5.27,22.58)])
fill(P8,z,dict(lav=4,gras=2,struik=1),700,cond=lambda x,y:y>=23.02 and x>4.95)

mb=MB()
for x,y,z_ in STOK:mb.cyl((x+.03,y,z_-.1),(x+.03,y,z_+1.42),.009,'Tuinhout',8)
for k in range(7):a=k*6.2832/7;mb.cyl((TX+.33*math.cos(a),TY+.33*math.sin(a),z-.1),(TX-.04*math.cos(a),TY-.04*math.sin(a),z+1.85),.010,'Tuinhout',8)
mb.obj('Bonentipi en stokken',OT);mb=MB()
for x,y,z_ in STAP:mb.cyl((x,y,z_-.02),(x,y,z_+.035),.19,'Tuinhout',22)
mb.obj('Stapschijven',OT)

for n_ in PL_:opvul(PL_[n_][0],zt_(n_))
_zaai([3])
for y in np.arange(16.75,19.9,.40):pl(R_.choice(['pluim','gras','struik']),.68+R_.gauss(0,.03),float(y),HZ)
_zaai([4])
for i,(x,y) in enumerate(BEDS):
    top=verh(x,y+.70)+.37
    for a in range(3):
        for b in range(5):pl(('sla','loof','prei','sla','loof')[(b+2*i)%5],x+.20+a*.25,y+.20+b*.25,top,1.05)
print('PLANTEN',tel,'flagstones',nst)
# ================= VERLICHTING
PLAN=[]                                             # (groep, x, y) voor de lichtplantekening
LP=[(7.29,23.14),_binnen(.40),_binnen(.80)];mb=MB()
for x,y in LP:                                      # paddenstoellampen: kap schijnt alleen omlaag
    z=verh(x,y);mb.cyl((x,y,z-.05),(x,y,z+.44),.014,'Staal zwart',12);mb.cyl((x,y,z+.418),(x,y,z+.436),.045,'LED',18);mb.cyl((x,y,z+.436),(x,y,z+.485),.115,'Staal zwart',28,.03);PLAN.append(('route',x,y))
mb.obj('Padverlichting',OT)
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
def spotje(mb,x,y,z,look):
    d=(Vector(look)-Vector((x,y,z))).normalized();c=Vector((x,y,z));mb.cyl((x,y,z-.25),(x,y,z),.008,'Staal zwart',8);mb.cyl(c-d*.05,c+d*.04,.032,'Staal zwart',16);mb.cyl(c+d*.040,c+d*.042,.026,'LED',16)
mb=MB()
def boomspot(nm,x,y,z,look,e,ang=60):spotje(mb,x,y,z,look);d=(Vector(look)-Vector((x,y,z))).normalized();li(nm,'SPOT',tuple(Vector((x,y,z))+d*.06),e,W27,.03,look,ang);PLAN.append(('sfeer',x,y))
for i,(x,y,k,ro) in enumerate(TB):
    dx,dy=PC[0]-x,PC[1]-y;l=math.hypot(dx,dy);tx,ty=-dy/l,dx/l;s_=1 if i%2 else -1;q=(x+dx/l*.07+tx*s_*.30,y+dy/l*.07+ty*s_*.30);boomspot(f'Spot vuurplekboom {i}',q[0],q[1],G0+.24,(x,y,G0+2.1),130,66)
for nm,(tx,ty),ps in (('A',(10.05,19.4),((9.50,18.98),(9.62,19.95))),('B',(10.15,21.45),((9.62,20.98),(9.72,21.88)))):
    for i,(x,y) in enumerate(ps):boomspot(f'Spot boom {nm}{i}',x,y,zt_('Bak 3 schutting')+.42,(tx,ty,1.9),120,72)
mb.obj('Boomspots',OT)
for i,p in enumerate(SNOER[1::3]):li(f'Snoerlicht {i}','POINT',tuple(p-Vector((0,0,.14))),4.5,(1,.62,.30),.04)
for x,y in PAAL:PLAN.append(('zit',x,y))
# --- ledstrip onder langs de cortenstalen bloembakken: alleen waar je hem ziet, niet langs schutting, haag of gevel
STRIPS=[];GLOED=[];nstrip=0;STRIPW=.40;BK={**PL_,'Keerrand hangmat':(PH,HZ+.035)}
def _grond(x,y):return TZ if pip(terP,x,y) else HZ if pip(PH,x,y) else verh(x,y)
mb=MB()
for nm,(P,top) in BK.items():
    if nm=='Bak 7 lavendel':continue
    Q=dens(P,.06);Q=Q+[Q[0]];run=[]
    def klaar():
        global nstrip
        if sum(math.dist(u_[:2],w_[:2]) for u_,w_ in zip(run,run[1:]))>=.8:
            GLOED.append([[round(q_,3) for q_ in p] for k_,p in enumerate(run) if k_%3==0 or k_==len(run)-1])
            STRIPS.append([(round(p[0],3),round(p[1],3)) for p in run]);d_=0
            for u,w in zip(run,run[1:]):       # omgezette cortenrand van 24 mm met de led eronder, schijnt omlaag: van boven zie je alleen de gloed
                l=math.dist(u[:2],w[:2]);Na,Nb=Vector((u[3],u[4],0)),Vector((w[3],w[4],0));A,B=Vector((u[0],u[1],u[2]+.060)),Vector((w[0],w[1],w[2]+.060));Z=Vector((0,0,1))
                def vl(a0,h0,a1,h1,mt,naar):
                    F=[A+Na*a0+Z*h0,B+Nb*a0+Z*h0,B+Nb*a1+Z*h1,A+Na*a1+Z*h1];nn_=(F[1]-F[0]).cross(F[2]-F[0]);mb.poly(F if nn_.dot(naar)>0 else F[::-1],mt)
                vl(.004,.003,.024,.000,'Corten',Z);vl(.024,.000,.024,-.020,'Corten',Na);vl(.024,-.020,.0215,-.020,'Corten',-Z);vl(.0215,-.020,.0215,-.003,'Corten',-Na);vl(.0215,-.006,.006,-.006,'LED',-Z)
                d_+=l
                if d_>=.26:
                    c=(A+B)/2+(Na+Nb)*.5*.014+Z*(-.022);nstrip+=1;li(f'Strip {nstrip}','AREA',tuple(c),STRIPW,W27,d_,tuple(c+(Na+Nb)*.5*.55-Z),sy=.012);bpy.data.objects[f'Strip {nstrip}'].rotation_euler=Matrix((( (B-A).normalized() ),((Na*.55-Z).normalized().cross((B-A).normalized())*-1),(-(Na*.55-Z).normalized()))).transposed().to_euler();d_=0
        run.clear()
    for u,w in zip(Q,Q[1:]):
        l=math.dist(u,w)
        if l<1e-6:continue
        n_=(-(w[1]-u[1])/l,(w[0]-u[0])/l)
        if pip(P,u[0]+n_[0]*.03,u[1]+n_[1]*.03):n_=(-n_[0],-n_[1])
        x,y=u[0]+n_[0]*.09,u[1]+n_[1]*.09;g=_grond(x,y)
        ok=not pip(terP,x,y) and not (x<2.1 and y<16.75) and .62<x<10.62 and y>HY1+.03 and y<23.45 and top-g>.075 and not pip(trP,x,y) and math.hypot(x-PC[0],y-PC[1])>RB+.12 and not any(pip(v[0],x,y) for k,v in PL_.items() if k!=nm) and not any(bx-.1<x<bx+1 and by-.1<y<by+1.5 for bx,by in BEDS)
        if ok:run.append((u[0],u[1],g,n_[0],n_[1]))
        else:klaar()
    klaar()
mb.obj('Ledstrip bloembakken',OT);print('STRIP',[(len(s),round(sum(math.dist(a,b) for a,b in zip(s,s[1:])),1)) for s in STRIPS],'totaal',round(sum(math.dist(a,b) for s in STRIPS for a,b in zip(s,s[1:])),1),'m,',nstrip,'lichtpunten')
import json as _j;_j.dump(STRIPS,open(os.path.join(HERE,'exp/lichtstrips4d.json'),'w'));_j.dump(GLOED,open(os.path.join(HERE,'exp/gloed_v4d.json'),'w'))
# --- terras: twee wandlampen die omlaag en zacht omhoog schijnen, tafellamp en lantaarn
LX=(5.62,10.32);mb=MB();x=LX[0];mb.box((x-.045,HY1,2.08),(x+.045,HY1+.10,2.28),'Staal zwart');mb.obj('Wandlamp links',OT,bevel=.004)
for x in LX:li('Wandlamp','SPOT',(x,HY1+.14,2.06),34,W27,.03,(x,HY1+.30,0),105);li('Wandlamp omhoog','SPOT',(x,HY1+.12,2.31),9,W27,.03,(x,HY1+.10,5),70);PLAN.append(('zit',x,HY1+.10))
mb=MB();tz=TZ+.75;mb.cyl((ex,ey,tz),(ex,ey,tz+.012),.05,'Staal zwart',24);mb.cyl((ex,ey,tz+.012),(ex,ey,tz+.27),.008,'Staal zwart',10);mb.cyl((ex,ey,tz+.252),(ex,ey,tz+.268),.05,'LED',20);mb.cyl((ex,ey,tz+.268),(ex,ey,tz+.315),.085,'Staal zwart',28,.03)
mb.obj('Tafellamp',OT)
li('Tafellamp','SPOT',(ex,ey,tz+.245),9,W27,.03,(ex,ey,0),150,blend=.4);PLAN+=[('zit',ex,ey)]
# --- overkapping en gang
ya,yb=y0+.12,y1-.14
for i in range(4):y=ya+(yb-ya)*(i+.5)/4;li(f'Koof straatwand {i}','AREA',(xi+.055,y,H2-.085),5.5,W27,.06,(xi+.03,y,0),sy=(yb-ya)/4);PLAN.append(('zit',xi+.10,y))
li('Koof keukenwand','AREA',((xs+x1)/2,YS+.065,H2-.085),6.5,W27,x1-xs-.25,((xs+x1)/2,YS+.05,0),sy=.05);PLAN+=[('zit',3.0,YS+.12),('zit',4.3,YS+.12)]
for x,y,z in PEN:li('Hanglamp','SPOT',(x,y,z+.06),42,W27,.06,(x,y,0),132,blend=.5);PLAN.append(('zit',x,y))
for i,p in enumerate(OS[::2]):li(f'Overkapsnoer {i}','POINT',tuple(p-Vector((0,0,.13))),3.4,(1,.62,.30),.04)
for p in OS[1::3]:PLAN.append(('zit',p.x,p.y))
for i,(x,y,h,w) in enumerate(LAN):li(f'Lantaarn {i}','POINT',(x,y,FL+h*.42+.05),2.2,W22,.03);PLAN.append(('zit',x,y))
li('Keukenlamp','SPOT',(KLP[0],KLP[1],KLP[2]+.215),6,W27,.03,(KLP[0],KLP[1],0),150,blend=.4);PLAN.append(('zit',KLP[0],KLP[1]))
li('Kaarsen tafel','POINT',(LTX,LTY,FL+.60),1.6,W22,.05)
for y in (10.85,12.50):li('Gevellicht','SPOT',(x1-.10,y,2.40),6,W27,.02,(x1-.02,y,0),80)
li('Koof gang','AREA',(xs-.02-.10,7.1,H2-.06),3,W27,.10,(xs-.2,7.2,0))
# --- praktisch licht met bewegingssensor: voordeur gang, poort en schuurdeur
mb=MB();NL=[(2.32,y0-.005,-1,2.02),(8.86,SY0-.02,-1,2.02)]
for i,(x,y,s_,z) in enumerate(NL):mb.box((x-.045,min(y,y+s_*.09),z),(x+.045,max(y,y+s_*.09),z+.17),'Staal zwart');mb.box((x-.034,min(y+s_*.012,y+s_*.078),z-.004),(x+.034,max(y+s_*.012,y+s_*.078),z),'LED');li(f'Sensorlamp {i}','SPOT',(x,y+s_*.13,z-.03),34,W27,.03,(x,y+s_*.42,0),112);PLAN.append(('route',x,y+s_*.05))
mb.obj('Sensorlampen',OT,bevel=.002)
li('Woonkamer','AREA',(8,11.3,2.6),150,(1,.70,.42),2.6)
for w_ in (WL,WR):li('Slaapkamer','AREA',((w_[0]+w_[1])/2,HY1-.50,5.5),90,(1,.60,.28),.6,((w_[0]+w_[1])/2,HY1-.8,3.5))
import json as _js;_js.dump(PLAN,open(os.path.join(HERE,'exp/lichtplan4d.json'),'w'))
def _md(A,B):return round(min(math.dist(a,b) for a in dens(A,.05) for b in dens(B,.05)),2)
rc=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
_bed=lambda i:rc(BEDS[i][0],BEDS[i][1],BEDS[i][0]+.9,BEDS[i][1]+BL)
for _k in ():print('MAAT pad langs terrasbak-moestuin',min(_md(P4,_bed(k)) for k in range(4)),'| overdekte gang',round(xs-xi,2),'| vrij langs haardhout',round(xs-xi-.36,2),'| deur voortuin',.96,'| tafel-treden',round(tfront(ex)-ey-1.02,2),'| voor schuurdeur',_md(P3,[(9.2,23.2),(10.2,23.2)]),'| pad bak3-siergras',_md(P3,P8),'| tussen moestuinbakken',_md(_bed(0),_bed(1)),_md(_bed(0),_bed(2)),'| vuur-klimop',round(PC[0]-.4,2),'| vuur-dichtstbijzijnde stam',round(min(math.dist(PC,(q[0],q[1])) for q in TB),2),'| wand buitenkant',x0,'binnenmaat',round(x1-xi,2),'| hoogteverschil hangmat',round(HZ-G0,2),'| zitrand-vuurschaal',round(1.225-.42,2),'| rand-tafelstoel',round(min(math.dist((ex+1.02*math.cos(a),ey+1.02*math.sin(a)),(x_,tfront(x_))) for a in np.linspace(0,6.28,90) for x_ in np.linspace(TX0,TX1,120)),2),'| vuur-hangmat',round(math.dist(PC,(1.22,19.62)),2),'| hangmat',round(ax.dot(B2-A_),2))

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
mb=MB();mb.box((6.5,9.9,.017),(9.2,12.1,.027),'Vloerkleed');mb.cyl((7.75,11.05,.36),(7.75,11.05,.39),.46,'Teak',44);mb.cyl((7.75,11.05,.03),(7.75,11.05,.36),.16,'Staal zwart',28);mb.obj('Kleed en salontafel',OT)
mb=MB();mb.box((9.78,9.9,.10),(10.62,12.2,.30),'Bank linnen');mb.box((10.40,9.9,.30),(10.62,12.2,.80),'Bank linnen')
for y in (9.9,12.02):mb.box((9.80,y,.30),(10.40,y+.18,.58),'Bank linnen')
for i in range(2):mb.box((9.79,10.09+i*.97,.30),(10.40,11.05+i*.97,.46),'Bank linnen');mb.box((10.22,10.11+i*.97,.46),(10.42,11.03+i*.97,.84),'Bank linnen')
mb.box((-.06,-.22,-.22),(.06,.22,.22),'Kussen bruin',rot=Matrix.Translation((10.14,11.72,.68))@Matrix.Rotation(math.radians(15),4,'Y'));mb.obj('Bank woonkamer',OT,bevel=.035)
mb=MB();wb(mb,(5.24,9.6,.16),(5.66,11.6,.58),'Teak');mb.box((5.28,9.7,.02),(5.6,11.5,.16),'Staal zwart');mb.cyl((5.62,12.32,.016),(5.62,12.32,.40),.17,'Terracotta',30,.20);mb.obj('Kast en pot',OT,bevel=.004)
put(PM['hosta'][0],PLC,5.66,12.32,.95,.38,.05);put(PM['gras'][1],PLC,5.62,12.32,1.0,.36,.05)

# ================= VOORTUIN: hetzelfde pad als achter, ronde cortenbakken, boompje op de hoek en een containerplek met klimop
def _voortuin():
    global mb
    st_=random.getstate();random.seed(404);R_.seed(404);rv=random.Random(21)
    FT=[(.40,.40),(8.50,.40),(8.50,.0),(9.49,.0),(9.49,.30),(10.83,.30),(10.83,2.29),(3.09,2.29),(3.09,6.77),(.40,6.77)]
    b1=spline([(.45,.45),(3,.43),(6,.43),(8.30,.45),(8.26,.62),(7.2,.68),(5.9,.93),(4.5,.84),(3.05,1.02),(1.95,1.62),(1.36,2.65),(1.02,3.9),(.78,4.95),(.52,5.6),(.43,5.0)],True)
    b2=spline([(3.25,2.26),(8.2,2.26),(8.0,1.86),(7.2,1.82),(5.9,2.05),(4.4,1.98),(3.45,2.10),(2.86,2.62),(2.42,3.6),(2.12,4.9),(1.95,5.8),(2.4,6.35),(3.04,6.35),(3.04,4.4),(3.05,2.6)],True)
    CB=(9.62,.33,10.62,2.29);cb=[(CB[0],CB[1]),(CB[2],CB[1]),(CB[2],CB[3]),(CB[0],CB[3])];top=.13
    vol=lambda x,y:pip(b1,x,y)|pip(b2,x,y)|pip(cb,x,y)
    region('Ondergrond voortuin',[dens(FT,.3)],lambda x,y:pip(FT,x,y),'Aarde',lambda x,y:-.07,.3)
    g_=region('Grind voor',[dens(FT),dens(b1),dens(b2),dens(cb)],lambda x,y:pip(FT,x,y)&~vol(x,y),'Grind basis',lambda x,y:.004+.006*mn.noise(Vector((x*3,y*3,1))),.2)
    scatter(g_,'Kiezels voor',src('Kiezels voor',[pebble(i) for i in range(6)]),2300,.6,1.45,41,vis=.03,tilt=1.)
    for n,P in (('Bak voor',b1),('Bak gevel',b2)):
        region(n+' aarde',[P],lambda x,y,P=P:pip(P,x,y),'Aarde',lambda x,y:top-.05+.02*mn.noise(Vector((x*2,y*2,2))),.2);corten(n+' corten',P,top)
    # platen: zelfde manier als in de achtertuin
    La=spline([(8.99,.02),(8.96,1.1),(8.78,2.26)],d=.05);Lb=spline([(8.10,1.23),(7.3,1.24),(5.9,1.48),(4.5,1.40),(3.2,1.62),(2.28,2.35),(1.80,3.5),(1.50,4.9),(1.10,5.95),(.98,6.72)],d=.05);H0=[];Hh=[]
    for L in (La,Lb):
        cum=0;nx=.12;side=1
        for a,b in zip(L,L[1:]):
            cum+=math.dist(a,b)
            if cum>=nx:
                dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);n_=(-dy/l,dx/l);o=side*rv.uniform(.12,.22);side*=-1;H0.append((a[0]+n_[0]*o,a[1]+n_[1]*o));nx=cum+rv.uniform(.40,.54);Hh+=[(a[0]+n_[0]*s_*.90+rv.gauss(0,.04),a[1]+n_[1]*s_*.90+rv.gauss(0,.04)) for s_ in (-1,1)]
    Hh=[h for h in Hh if all(math.dist(h,q)>.52 for q in H0)]+[(8.7,-.45),(9.25,-.42),(8.5,2.72),(9.05,2.7),(.7,7.2),(1.3,7.2)];vo=Voronoi(np.array(H0+Hh));mb=MB();ns=0
    for i,c in enumerate(H0):
        reg=vo.regions[vo.point_region[i]]
        if -1 in reg or not reg:continue
        c=Vector(c);Q=[Vector(vo.vertices[k]) for k in reg];Q.sort(key=lambda q:math.atan2(q.y-c.y,q.x-c.x));Q=[c+(q-c)*min(1,.58/max(.01,(q-c).length)) for q in Q];D_=[]
        for a,b in zip(Q,Q[1:]+Q[:1]):
            k=max(1,int((b-a).length/.07));D_+=[a.lerp(b,j/k) for j in range(k)]
        m_=len(D_);D_=[(D_[(j-1)%m_]+D_[j]*2+D_[(j+1)%m_])/4 for j in range(m_)];S=[]
        for q in D_:
            v_=q-c;s=c+v_*(1-.045/max(.1,v_.length))+Vector((mn.noise(Vector((q.x*9,q.y*9,1))),mn.noise(Vector((q.x*9,q.y*9,5)))))*.014
            for _ in range(12):                                     # randen die een bak raken schuiven naar binnen
                w=c+(s-c)*(1+.03/max(.05,(s-c).length))
                if bool(vol(np.array([w.x]),np.array([w.y]))[0]) or not bool(pip(FT,[w.x],[w.y])[0]):s=c+(s-c)*.94
                else:break
            S.append(s)
        z=.030;S3=[Vector((q.x,q.y,z)) for q in S];I3=[Vector((*(c.xy+(q-c)*.965),z+.004)) for q in S];mb.poly(I3,'Flagstone')
        for j in range(m_):k=(j+1)%m_;mb.poly([S3[j],S3[k],I3[k],I3[j]],'Flagstone');mb.poly([S3[j]-Vector((0,0,.05)),S3[k]-Vector((0,0,.05)),S3[k],S3[j]],'Flagstone')
        ns+=1
    mb.obj('Flagstones voor',OT,smooth=True)
    # beplanting: laag voor de ramen, boompje op de hoek
    z=top-.05;TV=(1.22,1.36);tree(3,*TV,z,2.4)
    for x,y in ((.80,.80),(.74,1.95),(1.75,.78)):pl('hort',x,y,z,.80)
    vrij=lambda x,y:math.dist((x,y),TV)>.42
    fill(b1,z,dict(lav=5,gras=1,wit=1,laag=1),900,cond=vrij);fill(b2,z,dict(lav=3,roze=3,fest=1,laag=2),900,m=.05,cond=lambda x,y:y<6.2)
    for P in (b1,b2):opvul(P,z)
    # haag: strak geknipt en groen, om de voortuin heen en buiten langs overkapping en hekwerk tot achteraan
    for o in list(coll(G).objects):
        if o.name.startswith('Haagplant'):bpy.data.objects.remove(o)
    HH=.86;simple('Haagkern',(26,34,18),1.)
    m_leaf('Haagblad strak',srgb(46,74,30),srgb(120,140,66),.35)
    for n_ in M['Haagblad strak'].node_tree.nodes:
        if n_.type=='OBJECT_INFO':                    # geen kleurverschil per blok: de haag is een geheel
            for l_ in [l_ for l_ in M['Haagblad strak'].node_tree.links if l_.from_node==n_]:
                q_=l_.to_socket;M['Haagblad strak'].node_tree.links.remove(l_)
                if hasattr(q_,'default_value') and isinstance(q_.default_value,float):q_.default_value=.5
    def haagblok(nm,L_,D,seed):
        r=random.Random(seed);v,f,ti=[],[],[]
        for (n_,ar) in (((0,0,1),L_*D),((0,-1,0),L_*HH),((0,1,0),L_*HH),((-1,0,0),D*HH),((1,0,0),D*HH)):
            n_=Vector(n_)
            for _ in range(int(ar*(1500 if abs(n_.x)<.5 else 900))):
                p=Vector((r.uniform(0,L_),r.uniform(-D/2,D/2),r.uniform(.04,HH)))
                if n_.z:p.z=HH
                elif n_.y:p.y=n_.y*D/2
                else:p.x=L_ if n_.x>0 else 0
                p+=n_*(r.gauss(-.02,.022)+.02*math.sin(p.x*9+seed)*math.cos(p.z*7))
                t_=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.25,.8)));t_-=n_*t_.dot(n_)*.65
                leafmesh(v,f,ti,p,t_,(n_+Vector((r.gauss(0,.45),r.gauss(0,.45),r.gauss(.25,.4)))).normalized(),r.uniform(.034,.055),min(1,max(0,r.gauss(.22,.2))))
        me=bpy.data.meshes.new(nm);me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'));me.materials.append(M['Haagblad strak']);me.update();return me
    Lh=.8;brd=[haagblok(f'Haagblok breed {i}',Lh,.52,700+i) for i in range(3)];smal=[haagblok(f'Haagblok smal {i}',Lh,.38,710+i) for i in range(3)];kern=MB()
    def haag(a,b,ms,D):
        a,b=Vector(a),Vector(b);L=(b-a).length;n=max(1,round(L/Lh));d=(b-a)/L;w=Vector((-d.y,d.x))*(D/2-.05);ro=math.atan2(d.y,d.x)
        for i in range(n):
            o=bpy.data.objects.new(f'Haag {len(coll(G).objects)}',random.choice(ms));coll(G).objects.link(o);o.location=(*(a+d*(L*i/n)),0);o.rotation_euler=(0,0,ro);o.scale=(L/n/Lh,1,random.uniform(.985,1.015))
        P=[a+d*.05-w,b-d*.05-w,b-d*.05+w,a+d*.05+w];Z=HH-.05
        kern.poly([(*p,Z) for p in P],'Haagkern')
        for i in range(4):p,q=P[i],P[(i+1)%4];kern.poly([(*p,-.05),(*q,-.05),(*q,Z),(*p,Z)],'Haagkern')
    haag((-.12,.13),(8.44,.13),brd,.52);haag((.13,.39),(.13,6.62),brd,.52);haag((-.02,6.62),(-.02,23.82),smal,.38)
    haag((9.56,.10),(10.85,.10),smal,.38)
    for x in BV:
        if x+5.35<NX1:haag((x+.05,.13),(x+3.7,.13),brd,.52);haag((x+4.8,.13),(x+5.3,.13),brd,.52)
    kern.obj('Haag kern',G)
    # containerplek: houten palen, gaas met klimop links, rechts en achter; open aan de kant van het pad
    mb=MB();wb(mb,(CB[0],CB[1]+.02,-.05),(CB[2],CB[3],.022),'Terrastegel')
    mb.obj('Vloer containers',OT);mb=MB();hp=1.32;t=.06;xa,xb,ya,yb=9.66,10.55,.33,2.22
    for x,y in ((xa,ya),(xb,ya),(xa,yb),(xb,yb),(xb,(ya+yb)/2)):wb(mb,(x,y,-.3),(x+t,y+t,hp),'Tuinhout')
    for a,b in (((xa+t,ya+.012,hp-.075),(xb,ya+t-.012,hp-.015)),((xa+t,yb+.012,hp-.075),(xb,yb+t-.012,hp-.015)),((xb+.012,ya+t,hp-.075),(xb+t-.012,yb,hp-.015)),((xa+t,ya+.012,.05),(xb,ya+t-.012,.11)),((xa+t,yb+.012,.05),(xb,yb+t-.012,.11)),((xb+.012,ya+t,.05),(xb+t-.012,yb,.11))):wb(mb,a,b,'Tuinhout')
    mb.obj('Containerplek palen',OT,bevel=.004);mb=MB();rr=.0016
    for y in (ya+t/2,yb+t/2):
        for x in np.arange(xa+t+.04,xb,.075):mb.cyl((x,y,.11),(x,y,hp-.07),rr,'Staal zwart',4,caps=False)
        for q in np.arange(.16,hp-.08,.075):mb.cyl((xa+t,y,q),(xb,y,q),rr,'Staal zwart',4,caps=False)
    for y in np.arange(ya+t+.04,yb,.075):mb.cyl((xb+t/2,y,.11),(xb+t/2,y,hp-.07),rr,'Staal zwart',4,caps=False)
    for q in np.arange(.16,hp-.08,.075):mb.cyl((xb+t/2,ya+t,q),(xb+t/2,yb,q),rr,'Staal zwart',4,caps=False)
    mb.obj('Gaas containerplek',OT);kv=[ivy(f'Klimop scherm {i}',.9,1.34,2100,610+i,.18) for i in range(3)]
    def paneel(i,x,y,rot,sx,sd=.62):o=bpy.data.objects.new(f'Klimop containers {i}',kv[i%3]);coll(G).objects.link(o);o.location=(x,y,0);o.rotation_euler=(0,0,rot);o.scale=(sx,sd,1)
    paneel(0,xa+.02,ya+t/2,0,1.02);paneel(1,xa+.02,yb+t/2-.03,0,1.02,.40);paneel(2,xb+t/2,ya+.04,math.pi/2,1.06);paneel(3,xb+t/2,ya+1.0,math.pi/2,1.06)
    # drie containers van 58 x 74 x 107 cm, handgreep aan de kant van het pad
    simple('Kliko',(98,103,106),.55);simple('Klikodeksel groen',(52,84,56),.5);simple('Klikodeksel blauw',(48,70,104),.5);simple('Klikodeksel oranje',(176,96,40),.5);w=.58;s0=(yb-ya-t-3*w)/4;kx=9.78
    for i,m in enumerate(('Klikodeksel groen','Klikodeksel blauw','Klikodeksel oranje')):
        mb=MB();y=ya+t+s0+i*(w+s0);v=lambda a,b,c:Vector((kx+a,y+b,.022+c));O_=[(.10,.06),(.62,.06),(.62,w-.06),(.10,w-.06)];U=[(.02,.015),(.70,.015),(.70,w-.015),(.02,w-.015)]
        for j in range(4):
            k=(j+1)%4;c0,c1,c2,c3=v(*O_[j],.05),v(*O_[k],.05),v(*U[k],.95),v(*U[j],.95);bi=lambda s,t:c0.lerp(c1,s).lerp(c3.lerp(c2,s),t)
            for a in range(4):
                for b in range(6):mb.poly([bi(a/4,b/6),bi((a+1)/4,b/6),bi((a+1)/4,(b+1)/6),bi(a/4,(b+1)/6)],'Kliko')
        mb.poly([v(*p,.05) for p in O_][::-1],'Kliko');mb.box(tuple(v(-.01,.0,.93)),tuple(v(.72,w,.965)),'Kliko')
        D=[(.0,.005,.965),(.73,.005,.965),(.73,w-.005,.965),(.0,w-.005,.965)];T=[(.04,.05,1.045),(.68,.05,1.015),(.68,w-.05,1.015),(.04,w-.05,1.045)]
        for j in range(4):k=(j+1)%4;mb.poly([v(*D[j]),v(*D[k]),v(*T[k]),v(*T[j])],m)
        mb.poly([v(*p) for p in T],m);mb.cyl(v(-.035,.09,1.0),v(-.035,w-.09,1.0),.014,'Kliko',10)
        for b in (.09,w-.115):mb.box(tuple(v(-.045,b,.965)),tuple(v(.02,b+.025,1.012)),'Kliko')
        for b in (.0,w-.05):mb.cyl(v(.10,b,.10),v(.10,b+.05,.10),.10,'Kozijn rubber',22)
        mb.obj(f'Container {i+1}',OT,bevel=.006)
    # rode voordeur met een smal raampje, zoals op de tekening
    simple('Voordeur rood',(142,22,34),.4);mb=MB();a,b_=FD[0]+.075,FD[1]-.075;y0,y1=HY0+.150,HY0+.196;xa_,xb_=a+.31,a+.51;za_,zb_=1.22,2.02
    for q in ((a,xa_,.085,2.40),(xb_,b_,.085,2.40),(xa_,xb_,.085,za_),(xa_,xb_,zb_,2.40)):mb.box((q[0],y0,q[2]),(q[1],y1,q[3]),'Voordeur rood')
    mb.box((xa_,y0+.015,za_),(xb_,y0+.025,zb_),'Kozijn rubber')
    x=b_-.09;mb.box((x-.018,y0-.006,.95),(x+.018,y0,1.17),'Zink');mb.cyl((x,y0-.05,1.10),(x-.12,y0-.05,1.10),.010,'Zink',10);mb.cyl((x,y0-.05,1.10),(x,y0,1.10),.010,'Zink',10);mb.box((a+.36,y0-.004,1.02),(a+.62,y0,1.08),'Zink')
    mb.obj('Voordeur rood',OT);mb=MB();mb.box((8.87,HY0-.11,3.07),(9.00,HY0,3.58),'Kozijn creme');mb.obj('Gevellamp voordeur',OT,bevel=.006)
    # voorkant van de buren: donkere gevelbekleding, ramen en deuren
    simple('Gevelbekleding',(40,40,42),.65);mb=MB()
    for k,x0 in enumerate(BV):
        for nm,(u0,u1,v0,v1),pn in (('bg',(.9,2.7,1.03,2.48),2),('b1',(.15,1.12,3.8,5.35),1),('b2',(2.2,2.73,3.8,5.35),1)):window(f'Raam buren voor {k}{nm}','Buren','y',HY0,x0+u0,x0+u1,v0,v1,panes=pn,ratio=[.27,.73] if pn==2 else None,opening=0,out=-1)
        window(f'Deur buren voor {k}','Buren','y',HY0,x0+3.75,x0+4.75,0,2.48,panes=1,out=-1,depth=.15,sill=False,glass='Voordeur rood')
        x=x0+1.18
        while x<x0+5.30:
            gat=[(3.8,5.35)] if x0+2.13<x<x0+2.75 else [];zs=2.72
            for a_,b2_ in gat+[(5.86,5.86)]:
                if a_>zs:mb.box((x,HY0-.035,zs),(x+.055,HY0+.0,a_),'Gevelbekleding');mb.box((x+.055,HY0-.012,zs),(x+.105,HY0+.0,a_),'Gevelbekleding')
                zs=b2_
            x+=.105
        mb.cyl((x0+5.33,HY0-.07,.02),(x0+5.33,HY0-.07,5.9),.04,'Zink',10)
    mb.box((HX1+.02,HY0-.30,5.86),(NX1,HY0,6.12),'Kozijn creme');mb.obj('Voorgevel buren',"Buren")
    # licht: drie padlampen, een lamp naast de voordeur en een spot onder het boompje
    mb=MB();LV=[(8.18,1.73),(4.62,.93),(2.62,2.92)]
    for x,y in LV:
        q=.0;mb.cyl((x,y,q-.05),(x,y,q+.44),.014,'Staal zwart',12);mb.cyl((x,y,q+.418),(x,y,q+.436),.045,'LED',18);mb.cyl((x,y,q+.436),(x,y,q+.485),.115,'Staal zwart',28,.03)
    mb.obj('Padverlichting voor',OT)
    for i,(x,y) in enumerate(LV):li(f'Padlamp voor {i}','SPOT',(x,y,.41),15,W27,.04,(x,y,-2),158,blend=.35)
    li('Gevellamp voordeur','SPOT',(8.935,HY0-.16,3.05),45,W27,.05,(8.95,HY0-.75,0),105)
    mb=MB();boomspot('Spot boompje voor',1.62,1.02,z+.16,(TV[0],TV[1],1.9),80,70);mb.obj('Boomspot voor',OT)
    print('VOORTUIN platen',ns,'grind m2',round(sum(p.area for p in g_.data.polygons),1),'bakken m2',round(area(b1)+area(b2),1),'pad min',round(min(math.dist(a,b) for a in dens(b1,.05) for b in dens(b2,.05)),2),'vrij per container',round(s0,3))
    random.setstate(st_)
_voortuin()
