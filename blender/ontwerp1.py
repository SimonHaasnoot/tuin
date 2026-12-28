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
PC=(2.75,21.33);PR,PT=2.20,.27;PRI=PR-2*PT               # vuurkuil: buitenstraal, aantrede, vloerstraal
circ=lambda r,n=72:[(PC[0]+r*math.cos(2*math.pi*i/n),PC[1]+r*math.sin(2*math.pi*i/n)) for i in range(n)]
fr_=lambda a,b,off=0,n=14:[(a+(b-a)*i/n,tfront(a+(b-a)*i/n,off)) for i in range(n+1)]
FXI=10.74
P1=fr_(8.30,10.70,.012)+[(FXI,17.5)]+spline([(FXI,17.5),(9.8,17.78),(8.95,17.72),(8.42,17.35),(8.30,16.9)])[1:]
P2=spline([(FXI,17.5),(9.8,17.80),(9.27,18.5),(9.22,19.4),(9.65,20.2),(FXI,20.55)])
P3=spline([(FXI,22.12),(10.0,22.02),(9.25,21.5),(8.72,20.6),(8.25,19.5),(8.02,18.4),(8.12,17.6),(8.30,16.95)])+spline([(8.30,16.95),(8.42,17.36),(8.95,17.73),(9.8,17.79)])[1:-1]+P2[4:]
P4=spline([(5.01,13.95),(4.72,14.05),(4.52,14.7),(4.50,15.6),(4.66,16.35),(5.10,16.86)])+[(5.115,16.05),(5.01,16.02)]
P5=spline([(5.01,13.55),(4.45,13.3),(4.22,12.4),(4.28,11.2),(4.18,9.8),(3.75,8.7),(3.32,7.7),(3.14,6.82)])+[(5.01,6.82)]
P7=spline([(1.95,16.55),(2.8,16.42),(3.42,16.62),(3.52,17.12),(3.05,17.48),(2.35,17.52),(1.92,17.15)],True)
aA=[(PC[0]+(PR+.01)*math.cos(a),PC[1]+(PR+.01)*math.sin(a)) for a in np.linspace(math.radians(78),math.radians(-22),26)]
P8=[(8.35,23.55)]+[(3.2,23.60)]+aA+spline([aA[-1],(5.45,20.12),(6.1,19.95),(6.48,20.25),(6.72,21.0),(7.2,21.9),(7.85,22.7),(8.35,23.2)])[1:]
PL_={'Bak 1 terras':(P1,.14),'Bak 2 boom':(P2,.20),'Bak 3 schutting':(P3,-.02),'Bak 4 terrashoek':(P4,.12),'Bak 5 zijgevel':(P5,.14),'Bak 7 lavendel':(P7,-.08),'Bak 8 siergrassen':(P8,-.02)}
LAWN=spline([(3.62,16.55),(4.02,17.25),(4.75,18.05),(5.55,18.62),(6.15,18.95),(6.42,19.4),(6.38,19.85),(6.1,19.96)])+[(5.45,20.12)]+[(PC[0]+PR*math.cos(a),PC[1]+PR*math.sin(a)) for a in np.linspace(math.radians(-22),math.radians(-158),36)]+[(.55,20.3),(.55,16.42),(1.9,16.42)]
S2=(.66,8.35,2.66,11.10)                                   # berging x0,y0,x1,y1
KL=spline([(9.67,22.9),(8.85,22.55),(7.95,21.75),(7.42,20.7),(7.2,19.6),(6.75,18.6),(5.75,17.98),(4.75,17.15),(4.05,16.0),(3.78,14.6),(3.68,13.0),(3.52,11.4),(3.40,9.8),(2.95,8.4),(2.25,7.5),(2.1,6.9)],d=.05)
def verh(x,y):return G0*ss(9.4,14.6,y)*(1-ss(20.2,22.9,y)*ss(5.3,6.6,x))
terP=[(TX0+.02,HY1)]+fr_(TX0+.02,TX1-.02,-.05,20)+[(TX1-.02,HY1)];trP=[(SXA+.02,HY1+2)]+fr_(SXA+.02,SXB-.02,NST*TREAD-.05,12)+[(SXB-.02,HY1+2)]
RND=[(.5,6.8),(3.08,6.8),(3.08,6.78),(5.02,6.78),(5.02,HY1),(FXI,HY1),(FXI,23.24),(8.44,23.24),(8.44,23.62),(.5,23.62)]
def inP(x,y):
    r=np.zeros(np.shape(x),bool)
    for P,_ in PL_.values():r|=pip(P,x,y)
    return r
blok=lambda x,y:pip(terP,x,y)|pip(trP,x,y)|(np.hypot(np.asarray(x)-PC[0],np.asarray(y)-PC[1])<PR)|inP(x,y)
hoekP=lambda x,y:(np.asarray(y)>20.2)&(np.asarray(x)<3.3)
polysA=[dens(RND)]+[dens(P) for P,_ in PL_.values()]+[circ(PR),dens(terP),dens(trP)]
_in=[(.5,6.75),(5.03,6.75),(5.03,HY1),(PW-.03,HY1),(PW-.03,OY0),(8.44,OY0),(8.44,23.62),(.5,23.62)]
region('Ondergrond ontwerp',[dens(_in,.3),circ(PR-.02)],lambda x,y:pip(_in,x,y)&~(np.hypot(x-PC[0],y-PC[1])<PR-.02),'Aarde',lambda x,y:verh(x,y)-.07,.3)
_uit=[(-.02,6.75),(.49,6.75),(.49,23.63),(8.44,23.63),(8.44,OY0),(-.02,OY0)];region('Haagstrook',[dens(_uit,.3)],lambda x,y:pip(_uit,x,y),'Aarde',lambda x,y:-.01,.25)
grind=region('Grind',polysA+[dens(LAWN)],lambda x,y:pip(RND,x,y)&~blok(x,y)&~pip(LAWN,x,y)&~hoekP(x,y),'Grind basis',lambda x,y:verh(x,y)-.004+.006*mn.noise(Vector((x*3,y*3,1))),.2)
gazon=region('Gazon',polysA+[dens(LAWN)],lambda x,y:pip(LAWN,x,y)&~blok(x,y),'Bodem',lambda x,y:verh(x,y)+.012+.012*mn.noise(Vector((x*.8,y*.8,4))),.15)
hk=region('Hoeken vuurkuil',polysA,lambda x,y:pip(RND,x,y)&~blok(x,y)&hoekP(x,y)&~pip(LAWN,x,y),'Aarde',lambda x,y:G0+.01,.2)
for n,(P,top) in PL_.items():
    region(n+' aarde',[P],lambda x,y,P=P:pip(P,x,y),'Aarde',lambda x,y,top=top:top-.05+.02*mn.noise(Vector((x*2,y*2,2))),.2);corten(n+' corten',P,top)
corten('Keerrand haag',[(3.05,6.9)][:0]+[(.5,9.2),(.5,16),(.5,23.62),(4,23.62),(8.42,23.62)],.02,False)
ln=LAWN[:LAWN.index((5.45,20.12))+1];corten('Gazonrand corten',ln,-.205,False,-.36,.006)
print('ONTWERP gazon m2',round(sum(p.area for p in gazon.data.polygons),1),'grind/pad m2',round(sum(p.area for p in grind.data.polygons),1),'beplanting m2',round(sum(area(P) for P,_ in PL_.values()),1),'vuurkuil doorsnede',2*PR,'vloer',round(2*PRI,2))
# ---------- flagstones: onregelmatige platen in het grind
r=random.Random(8);pts=[];cum=0;last=None;nx=0;side=1
for a,b in zip(KL,KL[1:]):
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
    if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any() or pip(LAWN,[q.x for q in S],[q.y for q in S]).any():
        S=[c+(q-c)*.80 for q in S]
        if blok(np.array([q.x for q in S]),np.array([q.y for q in S])).any():continue
    z=lambda q:verh(q.x,q.y)+.026;S3=[Vector((q.x,q.y,z(q))) for q in S];I3=[Vector((*(c.xy+(q-c)*.965),z(q)+.004)) for q in S]
    mb.poly(I3,'Flagstone')
    for j in range(m_):k=(j+1)%m_;mb.poly([S3[j],S3[k],I3[k],I3[j]],'Flagstone');mb.poly([S3[j]-Vector((0,0,.05)),S3[k]-Vector((0,0,.05)),S3[k],S3[j]],'Flagstone')
    nst+=1
mb.obj('Flagstones',OT,smooth=True)
def pebble(i):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.011);sx,sy,sz=1+.35*math.sin(i*2.1),1,.62
    for v in bm.verts:v.co=Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))*(1+.25*mn.noise(v.co*90+Vector((i,0,0))))
    me=bpy.data.meshes.new(f'kiezel{i}');bm.to_mesh(me);bm.free();me.uv_layers.new(name='UVMap');me.materials.append(M['Kiezel']);return me
scatter(grind,'Kiezels',src('Kiezels',[pebble(i) for i in range(6)]),2300,.6,1.45,31,vis=.03,tilt=1.)
scatter(gazon,'Gazon gras',src('Gazonpollen',[tuft(f'gazon{i}',44,.055,900+i,'Gazon',.045,.0016) for i in range(5)]),1500,.7,1.15,32,vis=.05)
# ---------- terras: loungeset
mb=MB();R=Matrix.Translation((10.13,14.62,TZ-.02))
mb.box((-.46,-1.32,.03),(.46,1.32,.36),'Loungeset',rot=R);mb.box((.28,-1.32,.36),(.46,1.14,.70),'Loungeset',rot=R);mb.box((-.46,1.14,.36),(.46,1.32,.70),'Loungeset',rot=R);mb.obj('Loungebank',OT,bevel=.012)
mb=MB();R=Matrix.Translation((8.95,14.75,TZ-.02));mb.box((-.40,-.65,.03),(.40,.65,.30),'Loungeset',rot=R);mb.box((-.39,-.64,.30),(.39,.64,.306),'Tafelblad',rot=R);mb.obj('Loungetafel',OT,bevel=.006)
# ---------- vuurkuil: 2 ronde treden omlaag
mb=MB();n=96;zr=[G0+.02,G0-.12,G0-.26];an=[2*math.pi*i/n for i in range(n+1)]
pt=lambda r_,a,z:(PC[0]+r_*math.cos(a),PC[1]+r_*math.sin(a),z)
for i in range(n):
    a,b=an[i],an[i+1]
    mb.poly([pt(PR,a,zr[0]-.3),pt(PR,b,zr[0]-.3),pt(PR,b,zr[0]),pt(PR,a,zr[0])],'Terrastegel',[(a*PR,.3),(b*PR,.3),(b*PR,.6),(a*PR,.6)])
    for k in range(2):
        r0,r1=PR-k*PT,PR-(k+1)*PT;mb.poly([pt(r1,a,zr[k]),pt(r0,a,zr[k]),pt(r0,b,zr[k]),pt(r1,b,zr[k])],'Terrastegel',[(a*2,.1),(a*2,.1+PT),(b*2,.1+PT),(b*2,.1)]);mb.poly([pt(r1,b,zr[k+1]),pt(r1,a,zr[k+1]),pt(r1,a,zr[k]),pt(r1,b,zr[k])],'Terrastegel',[(b*2,.3),(a*2,.3),(a*2,.44),(b*2,.44)])
    mb.poly([(*PC,zr[2]),pt(PRI,a,zr[2]),pt(PRI,b,zr[2])],'Terrastegel',[(q[0],q[1]) for q in (PC,pt(PRI,a,0),pt(PRI,b,0))])
mb.obj('Vuurkuil',OT)
FZ=zr[2];mb=MB();mb.cyl((*PC,FZ),(*PC,FZ+.02),.40,'Corten',48);mb.cyl((*PC,FZ+.02),(*PC,FZ+.10),.16,'Corten',32)
br,cz=.37,FZ+.44;prf=[(br*math.cos(t),cz-br*.92*math.sin(t)) for t in np.linspace(math.radians(4),math.radians(82),9)]
for i in range(22):
    a0,a1=2*math.pi*i/22,2*math.pi*(i+.62)/22
    for (r0,z0),(r1,z1) in zip(prf,prf[1:]):mb.poly([pt(r1,a0,z1),pt(r1,a1,z1),pt(r0,a1,z0),pt(r0,a0,z0)],'Corten')
for (rr,zz,h) in ((br+.004,cz-.03,.05),(prf[5][0]+.004,prf[5][1]-.02,.04)):
    for i in range(48):a,b=2*math.pi*i/48,2*math.pi*(i+1)/48;mb.poly([pt(rr,a,zz),pt(rr,b,zz),pt(rr,b,zz+h),pt(rr,a,zz+h)],'Corten')
mb.cyl((*PC,cz-.30),(*PC,cz-.14),.12,'Houtblok',14,.27)
for i in range(7):
    a=i*.9;q=Vector((math.cos(a),math.sin(a),0))*.24;mb.cyl(Vector((*PC,cz-.12))-q*.8,Vector((*PC,cz+.02))+q*.55,.038,'Houtblok',9)
mb.obj('Vuurschaal',OT)
v=[];f=[];ti=[];rr=random.Random(3)
for i in range(34):
    a=rr.uniform(0,6.28);d_=.23*math.sqrt(rr.random());h=rr.uniform(.16,.46)*(1.15-d_/.3);w=rr.uniform(.025,.06);o=rr.uniform(0,3.14);p=Vector((PC[0]+math.cos(a)*d_,PC[1]+math.sin(a)*d_,cz-.06));ph=rr.uniform(0,6)
    b=len(v);sd=Vector((math.cos(o),math.sin(o),0))
    for k in range(9):
        t=k/8;ww=w*(math.sin(math.pi*(t*.82+.14)))*(1-t*.55);q=p+Vector((0,0,h*t))+Vector((math.cos(ph+t*4),math.sin(ph+t*3),0))*.03*t
        v+=[q-sd*ww,q+sd*ww];ti+=[t,t]
    f+=[(b+2*k,b+2*k+1,b+2*k+3,b+2*k+2) for k in range(8)]
me=bpy.data.meshes.new('Vlammen');me.from_pydata([tuple(q) for q in v],[],f);at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'));me.materials.append(M['Vlam']);me.shade_smooth();coll(OT).objects.link(bpy.data.objects.new('Vlammen',me))
def chair(x,y,rot,nm):
    R=Matrix.Translation((x,y,FZ))@Matrix.Rotation(rot,4,'Z');mb=MB();g='Zink';uvw=lambda k,P:None
    def bx(a,b,mt,T=R):mb.box(a,b,mt,rot=T)
    for s in (-.29,.27):
        bx((s,-.30,0),(s+.02,.30,.025),g);bx((s,-.30,0),(s+.02,-.265,.60),g);bx((s,.23,0),(s+.02,.265,.60),g);bx((s-.02,-.31,.60),(s+.04,.30,.625),'Teak');bx((s,-.29,.37),(s+.02,.28,.40),g)
    for i in range(6):bx((-.27,-.27+i*.09,.40),(.27,-.27+i*.09+.075,.42),'Teak')
    B_=R@Matrix.Translation((0,.25,.42))@Matrix.Rotation(math.radians(-14),4,'X')
    for i in range(5):bx((-.27,-.01,.03+i*.09),(.27,.01,.03+i*.09+.075),'Teak',B_)
    for s in (-.29,.27):bx((s,-.012,-.05),(s+.02,.012,.49),g,B_)
    mb.obj(nm,OT,bevel=.003)
for i,deg in enumerate((158,52,-48)):   # rugleuning naar buiten
    a=math.radians(deg);chair(PC[0]+1.18*math.cos(a),PC[1]+1.18*math.sin(a),a-math.pi/2,f'Tuinstoel {i+1}')
# ---------- moestuinbakken 0.90 x 1.20 x 0.40
def wuv(k,P):
    h=max(range(3),key=lambda i:max(p[i] for p in P)-min(p[i] for p in P));o=[i for i in range(3) if i!=h];c=wuv.i;q=[(p[h],p[o[0]]+p[o[1]]) for p in P];m0=min(a[1] for a in q);m1=max(a[1] for a in q);return [((c+.05+.9*(a[1]-m0)/max(1e-6,m1-m0))/8,a[0]/1.9+wuv.s) for a in q]
wuv.i=0;wuv.s=0
def wb(mb,a,b,mt,rot=None):wuv.i=R_.choice((0,1,2,3,4,6,7));wuv.s=R_.random();mb.box(a,b,mt,wuv,rot)
BEDS=[(x,y) for y in (11.65,13.30,14.95) for x in (.66,2.06)]
for i,(x,y) in enumerate(BEDS):
    z=min(verh(x,y),verh(x,y+1.2))-.02;top=verh(x,y+.6)+.42;x1,y1=x+.9,y+1.2;mb=MB();k=3;h=(top-z)/k
    for j in range(k):
        a,b=z+j*h+.002,z+(j+1)*h-.002
        wb(mb,(x,y,a),(x1,y+.035,b),'Tuinhout');wb(mb,(x,y1-.035,a),(x1,y1,b),'Tuinhout');wb(mb,(x,y+.035,a),(x+.035,y1-.035,b),'Tuinhout');wb(mb,(x1-.035,y+.035,a),(x1,y1-.035,b),'Tuinhout')
    for q in ((x-.01,y-.01,x1+.01,y+.075),(x-.01,y1-.075,x1+.01,y1+.01),(x-.01,y+.075,x+.075,y1-.075),(x1-.075,y+.075,x1+.01,y1-.075)):wb(mb,(q[0],q[1],top),(q[2],q[3],top+.022),'Tuinhout')
    mb.poly([(x+.03,y+.03,top-.05),(x1-.03,y+.03,top-.05),(x1-.03,y1-.03,top-.05),(x+.03,y1-.03,top-.05)],'Aarde');mb.obj(f'Moestuinbak {i+1}',OT,bevel=.003)
# ---------- houten berging 2.00 x 2.75 x 2.35 met groendak
x0,y0,x1,y1=S2;H2=2.35;mb=MB();zb=verh(1.6,11.1)-.05
mb.box((x0+.03,y0+.03,zb),(x1-.03,y1-.03,H2-.08),'Staal zwart')
def vert(face,val,a0,a1,o,skip=()):
    n=round((a1-a0)/.075);w=(a1-a0)/n
    for i in range(n):
        a,b=a0+i*w+.004,a0+(i+1)*w-.004;z0=zb+.04
        for s0,s1,sz in skip:
            if s0<(a+b)/2<s1:z0=sz
        P,Q=((val,a,z0),(val+o*.022,b,H2-.02)) if face=='x' else ((a,val,z0),(b,val+o*.022,H2-.02));wb(mb,P,Q,'Ceder')
DR=(9.55,10.45,2.10);vert('x',x1-.03,y0,y1,1,[(DR[0],DR[1],DR[2])]);vert('x',x0+.03,y0,y1,-1);vert('y',y0+.03,x0,x1,-1);vert('y',y1-.03,x0,x1,1)
mb.box((x0-.03,y0-.03,H2-.03),(x1+.03,y1+.03,H2+.07),'Staal zwart')
mb.box((x1-.03,DR[0],zb+.05),(x1-.012,DR[1],DR[2]),'Deur antraciet');mb.cyl((x1+.02,DR[0]+.09,1.02),(x1+.02,DR[0]+.21,1.02),.01,'Zink');mb.cyl((x1-.02,DR[0]+.09,1.02),(x1+.02,DR[0]+.09,1.02),.01,'Zink')
mb.obj('Houten berging',OT,bevel=.002)
sd=region('Groendak',[dens([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],.2)],lambda x,y:(x>x0)&(x<x1),'Aarde',lambda x,y:H2+.06,.2)
scatter(sd,'Sedum',src('Sedumpollen',[tuft(f'sedum{i}',40,.06,700+i,'Sedum',.05,.004) for i in range(4)]),420,.6,1.4,33)
# ---------- poort (spijlen, zwart) op de lijn uit de tekening
mb=MB();yg=6.80;gx=(.42,1.62,2.66,3.05)
for x in gx:mb.box((x-.03,yg-.03,-.1),(x+.03,yg+.03,1.82),'Staal zwart')
for a,b in zip(gx,gx[1:]):
    for z in (.10,1.72):mb.box((a+.03,yg-.015,z),(b-.03,yg+.015,z+.035),'Staal zwart')
    k=max(1,int((b-a)/.11))
    for i in range(1,k):x=a+(b-a)*i/k;mb.cyl((x,yg,.1),(x,yg,1.74),.007,'Staal zwart',8)
mb.box((2.48,yg-.03,.95),(2.6,yg+.03,1.1),'Zink');mb.obj('Tuinpoort',OT)
# ---------- hangmat tussen twee palen, 3.05 m
A_,B2=Vector((1.40,16.62,G0)),Vector((1.22,19.62,G0));mb=MB();ax=(B2-A_).normalized();hh=1.55;ends=[]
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
def boom(name,seed,H,stems,nleaf):
    r=random.Random(seed);v,f,ti,mi=[],[],[],[];tips=[]
    def seg(a,b,ra,rb):
        d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);k=len(v);n=8 if ra>.01 else 4
        for p,q in ((a,ra),(b,rb)):
            for t in range(n):v.append(p+(u*math.cos(t*6.2832/n)+w*math.sin(t*6.2832/n))*q);ti.append(0)
        for t in range(n):f.append((k+t,k+(t+1)%n,k+n+(t+1)%n,k+n+t));mi.append(1)
    def grow(p,d,l,ra,lev):
        n=max(3,int(l/.12))
        for i in range(n):
            d=(d+Vector((r.gauss(0,.10),r.gauss(0,.10),.04 if lev==0 else .02))).normalized();q=p+d*(l/n);r0,r1=ra*(1-i/n*.75),ra*(1-(i+1)/n*.75);seg(p,q,r0,r1);p=q
            if lev<3 and i/n>(.34 if lev==0 else .15) and r.random()<(.95 if lev<2 else .7):
                a=r.uniform(0,6.283);grow(p,(d*.55+Vector((math.cos(a),math.sin(a),.35))*.75).normalized(),l*r.uniform(.30,.48)*(1.15-i/n*.5),r1*.6,lev+1)
            if lev>=2 or (lev==1 and i/n>.4):tips.append((Vector(p),d.copy()))
    for k in range(stems):a=k*6.283/stems+r.uniform(-.3,.3);grow(Vector((math.cos(a)*.06,math.sin(a)*.06,0)),Vector((math.cos(a)*.24,math.sin(a)*.24,1)).normalized(),H*r.uniform(.78,1.),.030,0)
    for _ in range(nleaf):p,d=r.choice(tips);k=len(f);leafmesh(v,f,ti,p+Vector((r.gauss(0,.05),r.gauss(0,.05),r.gauss(0,.04))),Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(-.3,.5))),Vector((r.gauss(0,.4),r.gauss(0,.4),1)),r.uniform(.04,.068),min(1,max(0,r.gauss(.45,.25))));mi+=[0]*(len(f)-k)
    return finish(name,v,f,ti,mi,['Boomblad','Boomschors'])
PM={'lav':[lav(f'Lavendel {i}',i) for i in range(4)],'roze':[lav(f'Salvia roze {i}',30+i,'Bloem roze',.55,.24,95) for i in range(3)],'gras':[grass(f'Siergras {i}',40+i,.78,420,Rr=.09) for i in range(4)],'pluim':[grass(f'Pluimgras {i}',50+i,.85,300,pl=26) for i in range(3)],'fest':[grass(f'Festuca {i}',60+i,.27,330,'Festuca',Rr=.07,w=.0016,lean=.95) for i in range(3)],
 'hosta':[hosta(f'Hosta {i}',70+i) for i in range(3)],'struik':[bush(f'Struik {i}',80+i,.34,.48,900,.055) for i in range(3)],'wit':[bush(f'Bloeiheester wit {i}',90+i,.30,.42,620,.055,'Struik','Bloem wit',46) for i in range(3)],'laag':[bush(f'Bodembedekker {i}',100+i,.22,.16,420,.034,'Hosta') for i in range(3)],
 'sla':[hosta(f'Sla {i}',110+i,26,.13,.10,'Groente',.48) for i in range(3)],'loof':[bush(f'Bladgroente {i}',120+i,.15,.30,230,.055,'Groente') for i in range(3)],'prei':[grass(f'Prei {i}',130+i,.36,46,'Groente',Rr=.03,w=.008,lean=.5) for i in range(2)]}
BO=[boom('Meerstammige boom A',5,2.9,4,7500),boom('Meerstammige boom B',9,2.6,3,6000)]
PLC='Beplanting';PTS=[];tel={}
def pl(kind,x,y,z,s=1.):
    o=put(R_.choice(PM[kind]),PLC,x,y,s*R_.uniform(.88,1.12),z,.05);tel[kind]=tel.get(kind,0)+1;PTS.append((x,y));return o
def free(x,y,d):return all((x-a)**2+(y-b)**2>d*d for a,b in PTS)
def edge(P,x,y):return min(math.hypot(x-a,y-b) for a,b in P)
def fill(P,z,mix,n=600,m=.10,cond=lambda x,y:True):
    xs=[p[0] for p in P];ys=[p[1] for p in P];sp=dict(lav=.34,roze=.29,gras=.46,pluim=.48,fest=.22,hosta=.40,struik=.40,wit=.38,laag=.21);n*=4
    kinds=[k for k,w in mix.items() for _ in range(w)]
    for _ in range(n):
        x,y=R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))
        if not pip(P,[x],[y])[0] or not cond(x,y):continue
        k=R_.choice(kinds)
        if edge(P,x,y)<(m if k in('laag','fest') else m+.06) or not free(x,y,sp[k]*.92):continue
        pl(k,x,y,z)
def opvul(P,z,k='laag',n=900):
    xs=[p[0] for p in P];ys=[p[1] for p in P]
    for _ in range(n):
        x,y=R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))
        if pip(P,[x],[y])[0] and edge(P,x,y)>.11 and free(x,y,.19):pl(k,x,y,z,R_.uniform(.7,1.))
def tree(i,x,y,z,rot):
    o=bpy.data.objects.new(BO[i].name,BO[i]);coll(PLC).objects.link(o);o.location=(x,y,z);o.rotation_euler=(0,0,rot);PTS.append((x,y))
zt_=lambda n:PL_[n][1]-.05
tree(0,10.05,19.0,zt_('Bak 2 boom'),.6);tree(1,4.62,10.7,zt_('Bak 5 zijgevel'),2.2)
fill(P1,zt_('Bak 1 terras'),dict(roze=4,pluim=2,laag=2),500);fill(P2,zt_('Bak 2 boom'),dict(struik=2,laag=3,gras=1,fest=1),600)
Z3=zt_('Bak 3 schutting');fill(P3,Z3,dict(hosta=3,pluim=1,laag=2),500,cond=lambda x,y:y<19.0);fill(P3,Z3,dict(lav=6,fest=1),700,cond=lambda x,y:19.0<=y<21.1 and x<9.75);fill(P3,Z3,dict(hosta=3,struik=2,laag=2),700,cond=lambda x,y:y>=20.4)
fill(P4,zt_('Bak 4 terrashoek'),dict(lav=4,gras=1,laag=1),400);fill(P5,zt_('Bak 5 zijgevel'),dict(wit=2,roze=2,gras=1,laag=2,struik=1),900)
fill(P7,zt_('Bak 7 lavendel'),dict(lav=3,wit=2),500);fill(P8,zt_('Bak 8 siergrassen'),dict(gras=6),700,cond=lambda x,y:y<22.3);fill(P8,zt_('Bak 8 siergrassen'),dict(lav=3,gras=1,struik=1),700,cond=lambda x,y:y>=22.2)
for n_ in PL_:opvul(PL_[n_][0],zt_(n_))
HK=[(.55,22.0),(1.2,23.1),(2.4,23.58),(.55,23.58)];fill(HK,G0,dict(pluim=2,gras=2),400,.05,lambda x,y:math.hypot(x-PC[0],y-PC[1])>PR+.2)
for y in np.arange(16.75,20.3,.42):pl(R_.choice(['pluim','gras','struik']),.66+R_.gauss(0,.03),float(y),G0)
for i,(x,y) in enumerate(BEDS):
    top=verh(x,y+.6)+.37;k=('sla','loof','prei','loof','sla','loof')[i]
    for a in range(3):
        for b in range(4):pl(k,x+.20+a*.25,y+.20+b*.265,top,1.05)
print('PLANTEN',tel,'flagstones',nst)
# ================= VERLICHTING
LP=[(8.05,21.35),(6.62,19.55),(8.02,19.0),(4.40,17.72),(4.42,13.72),(2.86,11.35),(6.95,22.05)];mb=MB()
for x,y in LP:
    z=verh(x,y);mb.box((x-.03,y-.03,z-.05),(x+.03,y+.03,z+.42),'Staal zwart');mb.box((x-.026,y-.026,z+.42),(x+.026,y+.026,z+.47),'LED');mb.box((x-.035,y-.035,z+.47),(x+.035,y+.035,z+.485),'Staal zwart')
mb.obj('Padverlichting',OT)
AV='Avondlicht'
def li(name,kind,loc,e,col=(1,.62,.30),size=.05,look=None,ang=60):
    l=bpy.data.lights.new(name,kind);l.energy=e;l.color=col
    if kind=='POINT':l.shadow_soft_size=size
    if kind=='AREA':l.size=size
    if kind=='SPOT':l.spot_size=math.radians(ang);l.spot_blend=.6;l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l);coll(AV).objects.link(o);o.location=loc
    if look:o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
for i,(x,y) in enumerate(LP):
    for sx,sy in ((.08,0),(-.08,0)):li(f'Padlamp {i}','POINT',(x+sx,y+sy,verh(x,y)+.44),2.2)
li('Vuur','POINT',(PC[0],PC[1],cz+.30),55,(1,.42,.12),.16)
li('Woonkamer','AREA',(8,11.3,2.6),190,(1,.70,.42),2.6);li('Wandlamp','SPOT',(10.32,HY1+.14,2.18),45,(1,.68,.38),.03,(10.32,HY1+.35,0),110)
for w_ in (WL,WR):li('Slaapkamer','AREA',((w_[0]+w_[1])/2,HY1-.50,5.5),150,(1,.60,.28),.6,((w_[0]+w_[1])/2,HY1-.8,3.5))
li('Spot boom A','SPOT',(9.6,19.45,.22),40,(1,.70,.40),.03,(10.1,18.95,2.0),75);li('Spot boom B','SPOT',(4.4,11.35,.16),35,(1,.70,.40),.03,(4.7,10.6,2.0),75);li('Lamp berging','SPOT',(S2[2]+.12,10.0,2.25),30,(1,.68,.38),.03,(S2[2]+.25,10.0,0),100)

def _md(A,B):return round(min(math.dist(a,b) for a in dens(A,.05) for b in dens(B,.05)),2)
rc=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
_bed=lambda i:rc(BEDS[i][0],BEDS[i][1],BEDS[i][0]+.9,BEDS[i][1]+1.2)
print('MAAT pad langs terrasbak-moestuin',_md(P4,_bed(5)),'| berging-gevelbak',_md(P5,rc(*S2)),'| voor schuurdeur',_md(P3,[(9.2,23.2),(10.2,23.2)]),'| pad bak3-siergras',_md(P3,P8),'| tussen moestuinbakken',_md(_bed(0),_bed(1)),_md(_bed(0),_bed(2)),'| vuur-klimop',round(PC[0]-.4,2),'| vuur-hangmat',round(math.dist(PC,(1.22,19.62)),2),'| hangmat',round(ax.dot(B2-A_),2))
