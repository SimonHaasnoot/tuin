"""Huidige situatie tuin + huis, op schaal (1 unit = 1 m).
X: 0 = haagzijde .. 10.85 = buren;  Y: 0 = straat/voorkant .. 27.3 = achterkant oprit."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
A=os.path.join(HERE,'assets'); T=os.path.join(A,'tex')
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'scene.blend')
from campar import CAM, proj, unproj      # camera opgelost uit de foto
rng=np.random.default_rng(7); random.seed(7)

# ---------------- maten uit de plattegrond (m)
ONTW=bool(os.environ.get('ONTWERP'));V7=os.environ.get('ONTWERP')=='7';V6=V7 or os.environ.get('ONTWERP')=='6';V5=V6 or os.environ.get('ONTWERP')=='5';V4=V5 or os.environ.get('ONTWERP')=='4';V3=V4 or os.environ.get('ONTWERP')=='3';POORT=V4 or not ONTW;V2=V3 or os.environ.get('ONTWERP')=='2'
if ONTW:os.environ['TERRAS']='1'
PW,PL=10.85,27.30
HX0,HX1=5.03,10.85           # hoofdhuis breedte
HY0,HY1=2.30,13.02           # voorgevel / achtergevel
EX0,EY1=3.08,6.77            # zijaanbouw
SX0,SY0=8.50,23.27           # schuur
OY0=23.82                    # oprit begint
HAAG=0.39
# ---------------- hoogtes uit de foto
EAVE=6.12; SL=1.53; RX=(HX0+HX1)/2; RZ=EAVE+SL*(RX-HX0)
NEAVE,NRIDGE=6.20,10.10; NRY=(HY0+HY1)/2

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.unit_settings.system='METRIC'
cols={}
def coll(n,parent=None):
    if n not in cols:
        c=bpy.data.collections.new(n); (parent or sc.collection).children.link(c); cols[n]=c
    return cols[n]

# ================= materialen
def mat(name,col=(.5,.5,.5),rough=.6,metal=0,**kw):
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    m.diffuse_color=(*col,1)
    return m,m.node_tree.nodes,m.node_tree.links,b
def srgb(r,g,b): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92 for c in (r,g,b))
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def texn(N,p,nc=False,vec=None,L=None):
    t=N.new('ShaderNodeTexImage');t.image=img(p,nc)
    if vec:L.new(vec,t.inputs[0])
    return t
def uvmap(N,L,sx,sy,rot=0):
    u=N.new('ShaderNodeUVMap');u.uv_map='UVMap';m=N.new('ShaderNodeMapping');m.inputs['Scale'].default_value=(sx,sy,1);m.inputs['Rotation'].default_value=(0,0,rot);L.new(u.outputs[0],m.inputs[0]);return m.outputs[0]
def mul(N,L,a,fac,col2):
    x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY'
    x.inputs[0].default_value=1
    L.new(a,x.inputs[6]);
    if isinstance(col2,tuple):x.inputs[7].default_value=(*col2,1)
    else:L.new(col2,x.inputs[7])
    return x.outputs[2]
def noise_tint(N,L,scale,lo,hi,detail=4):
    g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    L.new(g.outputs['Position'],n.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi
    L.new(n.outputs[0],r.inputs[0]);return r.outputs[0]

M={}
def brick(name,tint=(1,1,1)):
    m,N,L,b=mat(name,srgb(62,55,57),.85)
    v=uvmap(N,L,1/4.44,1/3.968)
    c=texn(N,T+'/brick_col.jpg',vec=v,L=L);h=texn(N,T+'/brick_h.jpg',True,v,L)
    x=mul(N,L,c.outputs[0],1,noise_tint(N,L,.6,.88,1.15)); x=mul(N,L,x,1,tint)
    L.new(x,b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.006;bp.inputs['Strength'].default_value=.8
    L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.3
    M[name]=m
brick('Baksteen')
brick('Rollaag',(.75,.72,.75))
def simple(n,c,r,met=0,**k): M[n]=mat(n,srgb(*c),r,met,**k)[0]
simple('Kozijn creme',(222,219,204),.35); simple('Kozijn rubber',(25,25,26),.6)
simple('Zink',(150,158,166),.42,.55); simple('Zink donker',(92,98,106),.5,.5)
simple('Loungeset',(38,39,43),.75); simple('Tafelblad',(60,63,68),.12)
simple('Staal zwart',(18,19,21),.45,.2); simple('Verlichting',(28,27,28),.5)
simple('Rubber dak',(48,48,50),.8); simple('Gordijn',(172,170,160),.9); simple('Interieur wand',(120,112,102),.9)
simple('Interieur vloer',(110,92,72),.5); simple('Bank mosterd',(150,122,60),.9); simple('Vloerkleed',(196,190,178),.95)
simple('Rood',(196,34,30),.45); simple('Wit',(232,232,230),.45); simple('Bord grijs',(140,146,150),.4,.5)
simple('Deur antraciet',(52,55,58),.45); simple('Rolgordijn',(176,208,214),.8)
def m_roof():
    m,N,L,b=mat('Dakpan antraciet',srgb(62,62,68),.5)
    x=noise_tint(N,L,1.1,.75,1.25);y=noise_tint(N,L,25,.85,1.12)
    c=N.new('ShaderNodeRGB');c.outputs[0].default_value=(*srgb(66,64,69),1)
    L.new(mul(N,L,mul(N,L,c.outputs[0],1,x),1,y),b.inputs['Base Color']);M['Dakpan']=m
m_roof()
def m_glass(name,tint=(.9,.95,.96),ior=1.9):
    # dun glas: Fresnel-reflectie + doorzicht (snel en ruisarm)
    m=bpy.data.materials.new(name)
    if m.node_tree is None:m.use_nodes=True
    N,L=m.node_tree.nodes,m.node_tree.links;N.clear()
    o=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');t=N.new('ShaderNodeBsdfTransparent');g=N.new('ShaderNodeBsdfGlossy')
    t.inputs[0].default_value=(*tint,1);g.inputs['Roughness'].default_value=.0
    f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=ior
    L.new(f.outputs[0],mx.inputs[0]);L.new(t.outputs[0],mx.inputs[1]);L.new(g.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);M[name]=m
m_glass('Glas'); m_glass('Glas boven',(.45,.52,.60),2.6)
m,N,L,b=mat('Zonnepaneel',srgb(24,27,36),.10);b.inputs['Coat Weight'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.9;M['Zonnepaneel']=m
def pbr(name,f,scale,tint=(1,1,1),rot=0,nstr=1.,rough=None,var=(.85,1.12),vs=.5):
    m,N,L,b=mat(name);v=uvmap(N,L,1/scale,1/scale,rot)
    c=texn(N,f'{T}/{f}_diff.jpg',vec=v,L=L);x=mul(N,L,c.outputs[0],1,tint);x=mul(N,L,x,1,noise_tint(N,L,vs,*var))
    L.new(x,b.inputs['Base Color'])
    if rough is None:L.new(texn(N,f'{T}/{f}_rough.jpg',True,v,L).outputs[0],b.inputs['Roughness'])
    else:b.inputs['Roughness'].default_value=rough
    n=N.new('ShaderNodeNormalMap');n.uv_map='UVMap';n.inputs[0].default_value=nstr;L.new(texn(N,f'{T}/{f}_nor.jpg',True,v,L).outputs[0],n.inputs[1]);L.new(n.outputs[0],b.inputs['Normal']);M[name]=m
pbr('Klinkers oprit','herringbone_pavement',1.9,(1.25,1.22,1.2)); pbr('Klinkers weg','herringbone_pavement',1.9,(2.25,2.3,2.4),math.pi/4)
pbr('Zand','coast_sand_01',3.,(.60,.52,.50),vs=.12,var=(.6,1.2)); pbr('Beton','concrete_floor_02',1.6,(1.0,.98,.92)); pbr('Beton antraciet','concrete_floor_02',1.3,(.13,.14,.155),rough=.8)
pbr('Bodem','grass_ground',2.,(.45,.5,.3)); pbr('Beton tegel','concrete_floor_02',1.1,(.85,.80,.70))
def m_paver():
    m,N,L,b=mat('Klinkers waalformaat',srgb(110,98,92),.88);v=uvmap(N,L,1/4.08,1/4.08)
    c=texn(N,T+'/paver_col.jpg',vec=v,L=L);h=texn(N,T+'/paver_h.jpg',True,v,L)
    L.new(mul(N,L,mul(N,L,c.outputs[0],1,(1.08,1.0,.90)),1,noise_tint(N,L,.7,.95,1.4)),b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=.3
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.006;bp.inputs['Strength'].default_value=.8;L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);M['Klinkers']=m
m_paver()
def m_tegel():
    m,N,L,b=mat('Terrastegel beige 80x80',srgb(197,187,171),.62);v=uvmap(N,L,1/3.2,1/3.2)
    c=texn(N,T+'/tegel_col.jpg',vec=v,L=L);h=texn(N,T+'/tegel_h.jpg',True,v,L);L.new(mul(N,L,c.outputs[0],1,noise_tint(N,L,.5,.92,1.04)),b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.003;bp.inputs['Strength'].default_value=.6;L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);M['Terrastegel']=m
    m,N,L,b=mat('Traplicht (LED)',srgb(255,214,160),.5);b.inputs['Emission Color'].default_value=(1,.62,.28,1);b.inputs['Emission Strength'].default_value=6;M['LED']=m
m_tegel()
def m_wood(name,tint):
    m,N,L,b=mat(name,srgb(170,140,110),.75);v=uvmap(N,L,1,1)
    c=texn(N,T+'/wood_col.jpg',vec=v,L=L);h=texn(N,T+'/wood_h.jpg',True,v,L)
    at=N.new('ShaderNodeObjectInfo');L.new(mul(N,L,mul(N,L,c.outputs[0],1,tint),1,noise_tint(N,L,1.6,.9,1.1)),b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.002;bp.inputs['Strength'].default_value=.5;L.new(h.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);M[name]=m
m_wood('Grenen schutting',(1.35,1.38,1.45)); m_wood('Schuur rabat antraciet',(.115,.165,.265))
def m_leaf(name,c1,c2,trans=.45,rough=.45):
    m=bpy.data.materials.new(name)
    if m.node_tree is None:m.use_nodes=True
    N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial')
    d=N.new('ShaderNodeBsdfPrincipled');d.inputs['Roughness'].default_value=rough;d.inputs['Specular IOR Level'].default_value=.35;t=N.new('ShaderNodeBsdfTranslucent')
    at=N.new('ShaderNodeAttribute');at.attribute_name='tint';oi=N.new('ShaderNodeObjectInfo')
    r=N.new('ShaderNodeMix');r.data_type='RGBA';r.inputs[6].default_value=(*c1,1);r.inputs[7].default_value=(*c2,1)
    a=N.new('ShaderNodeMath');a.operation='ADD';a.use_clamp=True;k=N.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';k.inputs[1].default_value=.6;k.inputs[2].default_value=-.3
    L.new(oi.outputs['Random'],k.inputs[0]);L.new(at.outputs['Fac'],a.inputs[0]);L.new(k.outputs[0],a.inputs[1]);L.new(a.outputs[0],r.inputs[0])
    v=mul(N,L,r.outputs[2],1,noise_tint(N,L,1.1,.62,1.32))
    L.new(v,d.inputs['Base Color'])
    tt=mul(N,L,v,1,(1.25,1.35,.7));L.new(tt,t.inputs[0])
    x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=trans;L.new(d.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);M[name]=m
m_leaf('Gras',srgb(54,92,30),srgb(142,182,80)); m_leaf('Gras dor',srgb(150,140,80),srgb(190,176,120),.3)
m_leaf('Haagblad',srgb(52,70,36),srgb(150,146,88),.35); m_leaf('Haagblad rood',srgb(110,38,34),srgb(160,82,60),.35); simple('Takken',(74,58,46),.9);simple('Dakplaat',(118,122,126),.5,.3)
m_leaf('Klimop',srgb(46,70,34),srgb(150,164,84),.32,.42)

# ================= mesh-hulpjes
class MB:
    """verzamelt vlakken met uv en materiaal"""
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.mi=[];s.mats=[]
    def m(s,n):
        if n not in s.mats:s.mats.append(n)
        return s.mats.index(n)
    def poly(s,P,mt,uv=None):
        P=[Vector(p) for p in P];i=len(s.v);s.v+=P;s.f.append(tuple(range(i,i+len(P))));s.mi.append(s.m(mt))
        if uv is None:
            n=Vector((0,0,0))
            for a,b in zip(P,P[1:]+P[:1]): n+=a.cross(b)
            n=[abs(c) for c in n]
            k=n.index(max(n))
            uv=[((p.y,p.z) if k==0 else (p.x,p.z) if k==1 else (p.x,p.y)) for p in P]
        s.uv+=uv
    def box(s,a,b,mt,uvf=None,rot=None,skip=''):
        x0,y0,z0=[min(p,q) for p,q in zip(a,b)];x1,y1,z1=[max(p,q) for p,q in zip(a,b)]
        F={'x-':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'x+':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
           'y-':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'y+':[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],
           'z-':[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],'z+':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]}
        for k,P in F.items():
            if k in skip.split(',') : continue
            uv=uvf(k,P) if uvf else None
            if rot is not None:P=[rot@Vector(p) for p in P]
            s.poly(P,mt,uv)
    def cyl(s,a,b,r,mt,n=14,r2=None,caps=True):
        a,b=Vector(a),Vector(b);d=(b-a);l=d.length;d.normalize();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2
        A=[a+(u*math.cos(t)+w*math.sin(t))*r for t in [2*math.pi*i/n for i in range(n)]];B=[b+(u*math.cos(t)+w*math.sin(t))*r2 for t in [2*math.pi*i/n for i in range(n)]]
        for i in range(n):
            j=(i+1)%n;s.poly([A[i],A[j],B[j],B[i]],mt,[(i/n*2*math.pi*r,0),((i+1)/n*2*math.pi*r,0),((i+1)/n*2*math.pi*r,l),(i/n*2*math.pi*r,l)])
        if caps:s.poly(A[::-1],mt);s.poly(B,mt)
    def tube(s,pts,r,mt,n=12):
        for a,b in zip(pts,pts[1:]):s.cyl(a,b,r,mt,n)
    def obj(s,name,c,smooth=False,bevel=0):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in s.v],[],s.f)
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.array(s.uv,'f').ravel())
        for n in s.mats:me.materials.append(M[n])
        me.polygons.foreach_set('material_index',s.mi)
        if smooth or bevel:
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(name,me);coll(c).objects.link(o)
        if smooth:me.shade_smooth() if hasattr(me,'shade_smooth') else None;me.set_sharp_from_angle(angle=math.radians(35))
        if bevel:
            b=o.modifiers.new('Afronding','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.harden_normals=True
        me.update();return o

def wall(mb,plane,val,poly,holes,mt='Baksteen',reveal=.10,out=1):
    """gevelvlak (convexe polygoon in (h,z)) met rechthoekige openingen; plane 'x' of 'y'; out = buitenrichting"""
    zs=sorted({z for h,z in poly}|{z for a in holes for z in (a[2],a[3])})
    def span(z,eps):
        xs=[];z+=eps
        for (h0,z0),(h1,z1) in zip(poly,poly[1:]+poly[:1]):
            if min(z0,z1)<=z<=max(z0,z1) and abs(z1-z0)>1e-9:xs.append(h0+(h1-h0)*(z-z0)/(z1-z0))
        return min(xs),max(xs)
    P=lambda h,z,d=0:((h,val-out*d,z) if plane=='y' else (val-out*d,h,z))
    flip=(out>0)==(plane=='y')
    def q(p):mb.poly([P(*a) for a in (p[::-1] if flip else p)],mt,[(a[0],a[1]) for a in (p[::-1] if flip else p)])
    for z0,z1 in zip(zs,zs[1:]):
        if z1-z0<1e-6:continue
        a0,b0=span(z0,1e-7);a1,b1=span(z1,-1e-7)
        hs=sorted([h for h in holes if h[2]<=z0+1e-6 and h[3]>=z1-1e-6])
        l0,l1=a0,a1
        for h in hs:q([(l0,z0),(h[0],z0),(h[0],z1),(l1,z1)]);l0=l1=h[1]
        q([(l0,z0),(b0,z0),(b1,z1),(l1,z1)])
    for x0,x1,z0,z1 in holes:
        for p0,p1 in (((x0,z0),(x0,z1)),((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0))):
            mb.poly([P(*p0),P(*p1),P(*p1,reveal+.12),P(*p0,reveal+.12)],mt,[(p0[1]+p0[0],0),(p1[1]+p1[0],0),(p1[1]+p1[0],.2),(p0[1]+p0[0],.2)])

def window(name,c,plane,val,x0,x1,z0,z1,panes=2,opening=None,glass='Glas boven',out=1,sill=True,blind=None,depth=.06,fw=.075,ratio=None,backing=True):
    """kunststof kozijn met glas in een opening. opening = index van het draaiende deel"""
    mb=MB();sd=out
    def bx(a0,a1,b0,b1,d0,d1,mt):
        if plane=='y':mb.box((a0,val-sd*d0,b0),(a1,val-sd*d1,b1),mt)
        else:mb.box((val-sd*d0,a0,b0),(val-sd*d1,a1,b1),mt)
    d=depth;F='Kozijn creme'
    bx(x0,x1,z0,z0+fw,d,d+.08,F);bx(x0,x1,z1-fw,z1,d,d+.08,F);bx(x0,x0+fw,z0+fw,z1-fw,d,d+.08,F);bx(x1-fw,x1,z0+fw,z1-fw,d,d+.08,F)
    W=x1-x0;ed=[x0+W*r for r in ([0]+list(np.cumsum(ratio or [1/panes]*panes)))]
    for e in ed[1:-1]:bx(e-fw*.55,e+fw*.55,z0+fw,z1-fw,d,d+.08,F)
    for i in range(panes):
        a=ed[i]+(fw if i==0 else fw*.55);b=ed[i+1]-(fw if i==panes-1 else fw*.55);g=0
        if opening is not None and i in (opening if isinstance(opening,(tuple,list)) else (opening,)):
            s=.055;g=s
            for r in ((a,b,z0+fw,z0+fw+s),(a,b,z1-fw-s,z1-fw),(a,a+s,z0+fw+s,z1-fw-s),(b-s,b,z0+fw+s,z1-fw-s)):bx(*r,d-.018,d+.06,F)
        a+=g;b-=g;c0=z0+fw+g;c1=z1-fw-g
        for r in ((a,b,c0,c0+.012),(a,b,c1-.012,c1),(a,a+.012,c0,c1),(b-.012,b,c0,c1)):bx(*r,d+.012,d+.03,'Kozijn rubber')
        bx(a,b,c0,c1,d+.030,d+.034,glass)
        if blind:bx(a-.02,b+.02,c0+(c1-c0)*blind[0],c0+(c1-c0)*blind[1],d+.10,d+.103,'Rolgordijn')
    if backing: bx(x0,x1,z0,z1,d+.9,d+.92,'Interieur wand')
    if sill:
        # rollaag-dorpel onder het raam
        bx(x0-.03,x1+.03,z0-.10,z0-.001,-.035,.10,'Rollaag')
    return mb.obj(name,c,bevel=.003)

# ---- dakvlak met echte pannen
def tiles(name,c,O,U,V,w,l,cut=None,tw=.30,tl=.335):
    """O=hoek bij goot, U langs goot, V langs helling omhoog; cut(u,v)->bool zichtbaar"""
    O,U,V=Vector(O),Vector(U).normalized(),Vector(V).normalized();Nn=U.cross(V).normalized()
    if Nn.z<0:Nn=-Nn
    prof=[(0,.010),(.08,.036),(.18,.046),(.28,.036),(.38,.010),(.48,.0),(.70,-.002),(.92,.0),(1,.010)]
    vs=[];fs=[];nu=int(math.ceil(w/tw));nv=int(math.ceil(l/tl));r=random.Random(3)
    for j in range(nv):
        for i in range(nu):
            uc,vc=(i+.5)*tw,(j+.5)*tl
            if cut and not cut(uc,vc):continue
            b=len(vs);dz=r.uniform(-.002,.002)
            for t,(vv,h) in enumerate(((j*tl,-.006),(j*tl,.028),(j*tl+tl+.02,.0))):
                for u,pz in prof:
                    vs.append(tuple(O+U*min((i+u)*tw,w)+V*min(vv,l+.02)+Nn*((pz if t else pz-.01)+h+dz)))
            k=len(prof)
            for t in range(2):
                for q in range(k-1):
                    f=(b+t*k+q,b+t*k+q+1,b+(t+1)*k+q+1,b+(t+1)*k+q);fs.append(f)
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.uv_layers.new(name='UVMap');me.materials.append(M['Dakpan']);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(50))
    o=bpy.data.objects.new(name,me);coll(c).objects.link(o);return o
def verge(mb,A,B,out,step=.335,h=.20,t=.045):
    """gevelpannen langs de dakrand van A (laag) naar B (hoog)"""
    A,B=Vector(A),Vector(B);d=(B-A);L=d.length;d.normalize();out=Vector(out);up=out.cross(d);up=up if up.z>0 else -up
    n=int(round(L/step));s=L/n
    for i in range(n):
        a=A+d*(i*s);p=[];lift0,lift1=.055,.025
        for (dd,l) in ((0,lift0),(s*1.06,lift1)):
            for (o,z) in ((-.10,l),(t,l),(t,l-h),(t-.02,l-h),(t-.02,l-.03),(-.10,l-.03)):
                p.append(a+d*dd+out*(o+(.012 if dd==0 else 0))+up*z)
        k=6
        for q in range(k):mb.poly([p[q],p[(q+1)%k],p[k+(q+1)%k],p[k+q]],'Dakpan')
        mb.poly(p[:k][::-1],'Dakpan');mb.poly(p[k:],'Dakpan')

# ================= HUIS
H='Huis'
mb=MB()
SLID=(6.18,9.95,.02,2.65);WL=(8.78,10.10,3.95,5.66);WR=(6.06,7.40,3.95,5.66);WT=(7.82,8.36,6.94,8.55)
gable=[(HX0,-.4),(HX1+.14,-.4),(HX1+.14,EAVE-.1),(RX,RZ-.05),(HX0,EAVE-.1)]
wall(mb,'y',HY1,gable,[SLID,WL,WR,WT],out=1)
wall(mb,'x',HX0,[(EY1-.5,-.4),(HY1,-.4),(HY1,EAVE),(EY1-.5,EAVE)],[(9.30,10.35,4.92,5.62)],out=-1)  # FZ2
# zijaanbouw met doorlopend dakvlak
EZ=EAVE-SL*(HX0-EX0)
wall(mb,'y',EY1,[(EX0,-.1),(HX0+.05,-.1),(HX0+.05,EAVE),(EX0,EZ)],[],out=1)
VT=V5 and not V6 and os.environ.get('VARIANT')=='4';FZ=(3.75,5.32,1.03,2.48)
wall(mb,'x',EX0,[(HY0,-.1),(EY1,-.1),(EY1,EZ),(HY0,EZ)],[FZ],out=-1)
# voorgevel (aanname: geen foto van de voorkant)
FD=(8.45,9.53,0,2.40);FW1=(5.2,7.6,.75,2.45);FW2=(5.9,7.2,3.95,5.66);FW3=(8.7,10.0,3.95,5.66);FWT=(7.67,8.21,6.94,8.45)
FD=(8.26,9.28,0,2.48);FW1=(5.87,7.44,1.03,2.48);FW2=(6.25,7.11,3.17,5.64);FW3=(8.53,9.06,3.94,5.61);FWT=(7.60,8.14,5.95,8.43)   # gemeten uit het perspectief van de tekening
fr=[(EX0,-.1),(HX1+.0,-.1),(HX1,EAVE-.1),(RX,RZ-.05),(HX0,EAVE-.08),(EX0,EZ)]
wall(mb,'y',HY0,fr,[FD,FW1,FW2,FW3,FWT],out=-1,reveal=.10)
mb.obj('Gevels',H)
# dilatatievoegen (zichtbaar in de foto)
mb=MB()
for x in (5.36,HX1+.045):mb.box((x,HY1-.02,0),(x+.012,HY1+.0015,EAVE+(.45 if x<6 else 0)),'Kozijn rubber')
mb.box((5.97,HY1-.01,2.13),(6.03,HY1+.03,2.20),'Bord grijs')
for x in (5.62,5.42):mb.box((x,HY1-.01,.22),(x+.09,HY1+.004,.25),'Kozijn rubber')
mb.obj('Gevel details',H)
window('Raam boven links',H,'y',HY1,*WL,opening=1,blind=(0.08,.72));window('Raam boven rechts',H,'y',HY1,*WR,opening=0)
window('Raam zolder',H,'y',HY1,*WT,panes=1,opening=0)
window('Raam zijgevel boven',H,'x',HX0,9.30,10.35,4.92,5.62,panes=2,opening=0,out=-1);window('Raam zijkant uitbouw',H,'x',EX0,*FZ,panes=2,ratio=[.27,.73],opening=0,out=-1)
window('Voordeur (aanname)',H,'y',HY0,*FD,panes=1,out=-1,depth=.17,sill=False,glass='Deur antraciet')
if 1:
    window('Raam voor BG',H,'y',HY0,*FW1,panes=2,ratio=[.27,.73],opening=0,out=-1);window('Raam voor smal',H,'y',HY0,*FW3,panes=1,opening=0,out=-1)
    for n,w in (('Raam voor hoog',FW2),('Raam zolder voor',FWT)):
        window(n,H,'y',HY0,*w,panes=1,opening=0,out=-1);mb=MB();zt_=w[2]+1.13;ya=HY0+.012
        mb.box((w[0]+.02,ya,zt_-.05),(w[1]-.02,ya+.03,zt_),'Kozijn creme');mb.box((w[0]+.02,ya,w[2]+.05),(w[1]-.02,ya+.03,w[2]+.09),'Kozijn creme');k=round((w[1]-w[0]-.04)/.095)
        for i in range(k+1):x=w[0]+.03+i*(w[1]-w[0]-.06)/k;mb.box((x-.010,ya+.005,w[2]+.09),(x+.010,ya+.025,zt_-.05),'Kozijn creme')
        mb.obj(n+' hekje',H)
    mb=MB();mb.box((FW1[0]-.10,HY0-.006,2.482),(FD[1]+.10,HY0+.05,2.582),'Rollaag');mb.obj('Rollaag voorgevel',H)
else:
    for n,w,o in (('Raam voor BG (aanname)',FW1,None),('Raam voor 1 (aanname)',FW2,0),('Raam voor 2 (aanname)',FW3,1),('Raam voor zolder (aanname)',FWT,0)):window(n,H,'y',HY0,*w,panes=1 if w is FWT else 2,opening=o,out=-1)
# schuifpui: 4 delen, middelste twee schuiven
window('Schuifpui',H,'y',HY1,*SLID,panes=4,opening=(1,2),glass='Glas',sill=False,backing=False,fw=.075)
mb=MB();cx=(SLID[0]+SLID[1])/2
for s in (-1,1):
    x=cx+s*.075;mb.box((x-.012,HY1-.045,.95),(x+.012,HY1+.03,1.22),'Zink');mb.box((x-.006,HY1-.05,.9),(x+.006,HY1-.03,1.27),'Zink')
mb.box((SLID[0]-.02,HY1-.10,-.08),(SLID[1]+.02,HY1+.05,.02),'Beton antraciet');mb.obj('Pui grepen en dorpel',H,bevel=.004)
# interieur
mb=MB();zi=2.72
mb.poly([(5.2,HY1-.15,.01),(10.7,HY1-.15,.01),(10.7,7,.01),(5.2,7,.01)][::-1],'Interieur vloer')
for P in ([(5.2,7,0),(10.7,7,0),(10.7,7,zi),(5.2,7,zi)],[(5.2,7,0),(5.2,HY1-.2,0),(5.2,HY1-.2,zi),(5.2,7,zi)],[(10.7,7,0),(10.7,HY1-.2,0),(10.7,HY1-.2,zi),(10.7,7,zi)],[(5.2,7,zi),(10.7,7,zi),(10.7,HY1-.2,zi),(5.2,HY1-.2,zi)]):mb.poly(P,'Interieur wand')
if not V4:mb.box((6.4,9.6,.012),(9.0,12.2,.022),'Vloerkleed');mb.box((8.2,11.7,.0),(9.3,12.4,.42),'Bank mosterd');mb.box((5.4,9.4,0),(6.3,12.0,.45),'Loungeset');mb.box((5.3,9.4,.0),(5.55,12.0,.85),'Loungeset');mb.box((7.0,10.4,.33),(8.1,11.2,.37),'Tafelblad')
for a in () if V4 else ((7.1,10.5),(8.0,10.5),(7.1,11.1),(8.0,11.1)):mb.cyl((*a,0),(*a,.33),.02,'Staal zwart',8)
mb.obj('Interieur woonkamer',H,bevel=.02)
def curtain(x0,x1,n):
    vs=[];fs=[];k=int((x1-x0)/.012);r=random.Random(int(x0*100));ph=0
    for i in range(k+1):
        x=x0+(x1-x0)*i/k;ph+=.012*2*math.pi/.115*(1+.35*math.sin(i*.11));y=HY1-.36+.045*math.sin(ph)
        vs+=[(x,y,.03),(x+.01*math.sin(ph*.5),y+.012*math.sin(ph*1.3),2.64)]
    for i in range(k):fs.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new('Gordijn');me.from_pydata(vs,[],fs);me.uv_layers.new(name='UVMap');me.materials.append(M['Gordijn']);me.shade_smooth();o=bpy.data.objects.new('Gordijn',me);coll(H).objects.link(o)
il=bpy.data.lights.new('Interieurlicht','AREA');il.energy=55;il.size=3;io=bpy.data.objects.new('Interieurlicht',il);io.location=(8,11.2,2.65);coll('Licht en camera').objects.link(io)
if not V4:curtain(6.2,7.28,0);curtain(8.72,9.95,0)
# daken
ang=math.atan(SL);ov=.03;dy=HY1-HY0
VW=Vector((1,0,SL));lw=(RX-HX0)*math.sqrt(1+SL*SL);le=(RX-EX0)*math.sqrt(1+SL*SL)
tiles('Dak west achter',H,(HX0-.04,EY1,EAVE-.05),(0,1,0),VW,HY1-EY1-.02,lw+.03)
tiles('Dak west voor',H,(EX0-.06,HY0+.02,EZ-.08),(0,1,0),VW,EY1-HY0-.04,le+.05)
def cutE(u,v):
    z=EAVE-.05+v*math.sin(ang);x=HX1+.04-v*math.cos(ang);return True
tiles('Dak oost',H,(HX1+.04,HY0+.02,EAVE-.05),(0,1,0),(-1,0,SL),dy-.04,lw+.03)
mb=MB()
for y,o in ((HY1,1),(HY0,-1)):
    for a in ((HX0-.04,EAVE),(HX1+.18,EAVE-.12)):
        if y==HY0 and a[0]<HX0:a=(EX0-.05,EZ-.03)
        verge(mb,(a[0],y,a[1]-.02),(RX,y,RZ+.0),(0,o,0))
verge(mb,(EX0-.05,EY1,EZ-.03),(HX0-.02,EY1,EAVE-.02),(0,1,0))
n=int(dy/.4)
for i in range(n):
    y=HY0+i*dy/n;mb.cyl((RX,y,RZ+.0),(RX,y+dy/n*1.05,RZ-.012),.125,'Dakpan',12,.115)
mb.obj('Gevelpannen en nok',H,smooth=True)
# bakgoot + regenpijpen
mb=MB()
mb.box((HX0-.22,EY1+.02,EAVE-.36),(HX0,HY1+.03,EAVE-.05),'Zink donker');mb.box((HX0-.235,EY1+.0,EAVE-.07),(HX0+.01,HY1+.045,EAVE-.035),'Zink')
mb.tube([(HX0-.10,HY1+.045,EAVE-.32),(HX0-.06,HY1+.08,EAVE-.48),(HX0-.045,HY1+.02,EAVE-.62),(HX0-.045,HY1-.01,.02)],.040,'Zink')
for z in (1,2.4,3.8,5.1):mb.cyl((HX0-.045,HY1-.01,z),(HX0-.045,HY1-.01,z+.03),.047,'Zink')
mb.box((EX0-.16,HY0,EZ-.22),(EX0,EY1+.02,EZ-.06),'Zink')
mb.tube([(EX0-.08,EY1-.06,EZ-.2),(EX0-.045,EY1-.05,EZ-.4),(EX0-.045,EY1-.05,.02)],.040,'Zink')
mb.obj('Goot en regenpijpen',H,smooth=True)
mb=MB();mb.box((10.18,HY1,2.20),(10.46,HY1+.10,2.29),'Verlichting');mb.poly([(10.18,HY1,2.20),(10.46,HY1,2.20),(10.46,HY1+.08,2.15),(10.18,HY1+.08,2.15)],'Zink');mb.obj('Buitenlamp',H,bevel=.004)

# ================= BUREN
B='Buren';NX1=34.;mb=MB()
def nwin(k): # patroon per woning van 5.45 breed, gespiegeld
    b=HX1+5.45*k
    return [(b+.80,b+2.09,3.96,5.67),(b+3.51,b+4.78,3.96,5.67)]
wh=[w for k in range(4) for w in nwin(k)]
gw=[(19.0,20.85,.05,2.62)]
wall(mb,'y',HY1-.005,[(HX1+.05,-.1),(NX1,-.1),(NX1,NEAVE-.25),(HX1+.05,NEAVE-.25)],wh+gw,out=1)
BV=[HX1+5.35*k for k in range(4)]
wall(mb,'y',HY0,[(HX1,-.1),(NX1,-.1),(NX1,NEAVE),(HX1,NEAVE)],[h for x in BV for h in ((x+.9,x+2.7,1.03,2.48),(x+3.75,x+4.75,0,2.48),(x+.15,x+1.12,3.8,5.35),(x+2.2,x+2.73,3.8,5.35))],out=-1)
# aanbouw eerste buren
AX0,AX1,AY,AZ=10.72,16.05,14.46,3.36
aw=(12.55,14.75,.05,2.68)
wall(mb,'y',AY,[(AX0,-.1),(AX1,-.1),(AX1,AZ),(AX0,AZ)],[aw],out=1);wall(mb,'x',AX0,[(HY1,-.1),(AY,-.1),(AY,AZ),(HY1,AZ)],[],out=-1);wall(mb,'x',AX1,[(HY1,-.1),(AY,-.1),(AY,AZ),(HY1,AZ)],[],out=1)
wall(mb,'y',AY,[(22.0,-.1),(27.3,-.1),(27.3,AZ-.0),(22.0,AZ-.0)],[],out=1);wall(mb,'x',22.0,[(HY1,-.1),(AY,-.1),(AY,AZ),(HY1,AZ)],[],out=-1)
for a,b in ((AX0,AX1),(22.0,27.3)):mb.box((a-.03,HY1,AZ),(b+.03,AY+.04,AZ+.06),'Rubber dak')
mb.obj('Gevels buren',B)
for i,w in enumerate(wh):window(f'Raam buren {i}',B,'y',HY1-.005,*w,opening=1-i%2)
window('Pui buren 1',B,'y',AY,*aw,opening=1,glass='Glas boven',sill=False);window('Pui buren 2',B,'y',HY1-.005,*gw[0],opening=1,glass='Glas boven',sill=False)
mb=MB();mb.box((11.45,AY,2.78),(15.4,AY+.22,2.90),'Staal zwart')
for x in (11.55,15.1):mb.box((x,AY,2.25),(x+.10,AY+.10,2.80),'Staal zwart')
mb.box((15.1,AY,2.28),(15.36,AY+.10,2.37),'Verlichting')
# hwa aanbouw + goten
mb.box((10.95,AY,2.95),(11.13,AY+.13,3.10),'Zink');mb.cyl((11.04,AY+.06,2.95),(11.04,AY+.06,0),.04,'Zink')
mb.box((HX1+.10,HY1,NEAVE-.10),(NX1,HY1+.17,NEAVE+.02),'Zink');mb.box((HX1+.10,HY1-.02,NEAVE-.28),(NX1,HY1+.10,NEAVE-.10),'Zink donker')
for x in (HX1+.30,HX1+5.5,HX1+10.95):mb.tube([(x,HY1+.09,NEAVE-.1),(x,HY1+.05,NEAVE-.35),(x,HY1+.05,AZ if x<17 else 0)],.04,'Zink')
mb.obj('Goten en luifel buren',B,smooth=True)
ns=(NRIDGE-NEAVE)/(HY1+.14-NRY);NV=Vector((0,-1,ns));nl=(HY1+.14-NRY)*math.sqrt(1+ns*ns)
EY=HY1+.14
def zdak(x): return EAVE+SL*(HX1-x) # eigen dak oost
def cutN(u,v): return True
tiles('Dak buren achter',B,(HX1+.02,EY,NEAVE),(1,0,0),NV,NX1-HX1,nl)
# doorlopend stuk dat ons dak insnijdt
tiles('Dak buren kil',B,(RX+.2,EY,NEAVE),(1,0,0),NV,HX1-RX-.2,nl,cut=lambda u,v:v>.45)
tiles('Dak buren voor',B,(HX1+.02,HY0-.14,NEAVE),(1,0,0),(0,1,ns),NX1-HX1,nl)
tiles('Dak buren kil voor',B,(RX+.2,HY0-.14,NEAVE),(1,0,0),(0,1,ns),HX1-RX-.2,nl,cut=lambda u,v:v>.45)
mb=MB()
for i in range(int((NX1-RX-.5)/.4)):
    x=RX+.5+i*.4;mb.cyl((x,NRY,NRIDGE+.02),(x+.43,NRY,NRIDGE+.005),.12,'Dakpan',12,.11)
mb.obj('Nok buren',B,smooth=True)
# zonnepanelen + dakramen: hoekpunten uit de foto teruggeprojecteerd op het dakvlak
nP=Vector((0,ns,1)).normalized()
def toroof(uv,off):
    c=Vector(CAM[1:4]);a=Vector(unproj(CAM,uv,2,0.0));d=a-c
    P0=Vector((0,EY,NEAVE))+nP*off;return c+d*((P0-c).dot(nP)/d.dot(nP))
def panelrect(quad,nc,nr,name,off=.13):
    P=[toroof(q,off) for q in quad] # linksonder rechtsonder rechtsboven linksboven (foto)
    x1=(P[0].x+P[3].x)/2;x0=(P[1].x+P[2].x)/2;y0=(P[0].y+P[1].y)/2;y1=(P[2].y+P[3].y)/2
    print(name,'x',round(x0,2),round(x1,2),'y',round(y0,2),round(y1,2),'paneel',round((x1-x0)/nc,2),'x',round((y0-y1)*math.sqrt(1+ns*ns)/nr,2))
    return x0,x1,y0,y1
def solar(quad,nc,nr,name):
    x0,x1,y0,y1=panelrect(quad,nc,nr,name);mb=MB();w=(x1-x0)/nc;h=(y0-y1)/nr
    z=lambda y,o:NEAVE+(EY-y)*ns+o
    for i in range(nc):
        for j in range(nr):
            a,b=x0+i*w+.01,x0+(i+1)*w-.01;c,d=y1+j*h+.01,y1+(j+1)*h-.01
            for (p,q,r,s,o0,o1,mt) in ((a,b,c,d,.09,.135,'Staal zwart'),(a+.012,b-.012,c+.012,d-.012,.10,.137,'Zonnepaneel')):
                T=[(p,r,z(r,o1)),(q,r,z(r,o1)),(q,s,z(s,o1)),(p,s,z(s,o1))];Bt=[(p,r,z(r,o0)),(q,r,z(r,o0)),(q,s,z(s,o0)),(p,s,z(s,o0))]
                mb.poly(T,mt)
                for k in range(4):mb.poly([Bt[k],Bt[(k+1)%4],T[(k+1)%4],T[k]],mt)
    mb.obj(name,B)
solar([(107,176),(290,164),(485,59),(334,70)],3,3,'Zonnepanelen A')
solar([(303,160),(500,149),(560,107),(380,119)],3,1,'Zonnepanelen B')
solar([(508,109),(627,102),(673,68),(558,76)],2,1,'Zonnepanelen C')
solar([(447,85),(620,71),(687,41),(487,57)],4,1,'Zonnepanelen D')
solar([(-150,176),(0,152),(157,88),(30,97)],3,2,'Zonnepanelen E')
for i,q in enumerate(([(143,141),(193,140),(247,111),(205,115)],[(455,112),(487,111),(505,94),(480,96)],[(18,153),(62,149),(125,121),(75,125)])):
    x0,x1,y0,y1=panelrect(q,1,1,f'Dakraam {i}');mb=MB();z=lambda y,o:NEAVE+(EY-y)*ns+o
    for a,b,c,d,o,mt in ((x0-.06,x1+.06,y1-.06,y0+.06,.09,'Zink donker'),(x0,x1,y1,y0,.095,'Zonnepaneel')):
        P=[(a,c,z(c,o)),(b,c,z(c,o)),(b,d,z(d,o)),(a,d,z(d,o))];mb.poly(P,mt)
        for k in range(4):p,q2=P[k],P[(k+1)%4];mb.poly([(p[0],p[1],p[2]-.09),(q2[0],q2[1],q2[2]-.09),q2,p],mt)
    mb.obj(f'Dakraam {i}',B)

# ================= SCHUTTING (panelen 2.16 h.o.h., uit foto)
S='Schutting';FX=10.80;posts=[14.46,16.62,18.78,20.94,23.10];mb=MB();mp=MB();FH=2.0
def plank(mb,a,b,mt='Grenen schutting',i=None,face='x'):
    i=random.randrange(8) if i is None else i;fl=random.random()<.5;o=random.random()*.0
    def f(k,P):
        r=[]
        for p in P:
            h=p[1] if face=='x' else p[0];h0,h1=(a[1],b[1]) if face=='x' else (a[0],b[0]);d=p[0] if face=='x' else p[1];d0,d1=(a[0],b[0]) if face=='x' else (a[1],b[1])
            u=(h-min(h0,h1))/abs(h1-h0) if k[0]==({'x':'x','y':'y'}[face]) else .1+.1*(d-min(d0,d1))/max(1e-6,abs(d1-d0));u=1-u if fl else u
            v=(p[2]-min(a[2],b[2]))/1.8;r.append(((i+.02+.96*u)/8,v*.98+.01))
        return r
    mb.box(a,b,mt,f)
last=-1
for y0,y1 in zip(posts,posts[1:]):
    a,b=y0+.05,y1-.05;n=11;st=(b-a)/n
    for k in range(n):
        c=a+(k+.5)*st;i=random.choice([q for q in range(8) if q!=last]);last=i
        dz=random.uniform(-.004,.004);plank(mb,(FX-.032+random.uniform(-.002,.002),c-.077,.24+dz),(FX-.014,c+.077,FH-.045),i=i)
        if k<n-1:plank(mb,(FX+.012,c+st/2-.077,.24),(FX+.03,c+st/2+.077,FH-.045))
    for z in (.42,1.05,1.72):plank(mb,(FX-.014,a,z),(FX+.012,b,z+.07))
    def capuv(k,P):return [((7+.1+.8*(p[0]-FX+.06)/.12)/8,(p[1]-a)/2.1) for p in P]
    mb.box((FX-.055,a,FH-.045),(FX+.055,b,FH-.012),'Grenen schutting',capuv)
    mp.box((FX-.025,a-.02,-.1),(FX+.025,b+.02,.235),'Beton antraciet')
for y in posts:
    mp.box((FX-.05,y-.05,-.1),(FX+.05,y+.05,FH+.02),'Beton antraciet')
plank(mb,(FX-.032,23.16,.24),(FX-.014,23.26,FH-.045));mp.box((FX-.025,23.12,-.1),(FX+.025,23.27,.235),'Beton antraciet')
mb.obj('Schuttingplanken',S,bevel=.004);mp.obj('Betonpalen',S,bevel=.008)

# ================= GAASHEK + HAAG
G='Gaashek en haag';GX=.25;gp=[13.10 if V5 else 10.27]+([] if V5 else [13.32])+[16.37,19.42,21.60,23.80];GH=1.78;HY=23.80;ox=[.25,2.60,4.95,7.30] if POORT else [.25,2.95,5.65,8.36]
def hek(name,pts,ax):
    # ax='y': langs Y op X=GX;  ax='x': langs X op Y=HY
    P=lambda a,z,d=0:(GX+d,a,z) if ax=='y' else (a,HY+d,z)
    mb=MB()
    for a in pts[(0 if ax=='y' else 1):]:mb.cyl(P(a,-.1),P(a,GH+.01),.032,'Staal zwart',16)
    mb.cyl(P(pts[0],GH-.02),P(pts[-1],GH-.02),.021,'Staal zwart',12)
    for z in (.05,.9):mb.cyl(P(pts[0],z,.034),P(pts[-1],z,.034),.0018,'Staal zwart',5)
    mb.obj(name+' palen',G,smooth=True)
    cu=bpy.data.curves.new(name+' gaas','CURVE');cu.dimensions='3D';cu.bevel_depth=.0014;cu.bevel_resolution=1;p=.0275
    nw=int((pts[-1]-pts[0])/p)-1;nz=int((GH-.06)/p)
    for i in range(nw):
        sp=cu.splines.new('POLY');sp.points.add(nz)
        sp.points.foreach_set('co',np.array([(*P(pts[0]+i*p+(p*1.04 if (k+i)%2 else -.04*p),.03+k*p,.030+(.003 if k%2 else -.003)),1) for k in range(nz+1)],'f').ravel())
    cu.materials.append(M['Staal zwart']);coll(G).objects.link(bpy.data.objects.new(name+' gaas',cu))
hek('Hek straatzijde',gp,'y');hek('Hek oprit-tuin',ox,'x')
if V4 and not V5:hek('Hek straatzijde overkapping',[6.80,8.55,10.20],'y')
def poort(name,x0,x1,y,c,h=1.80,slot=1):
    # enkele spijlenpoort tussen twee palen, slot aan de x1-kant (slot=1) of x0-kant
    mb=MB();S='Staal zwart'
    for x in (x0,x1):mb.box((x-.035,y-.035,-.1),(x+.035,y+.035,h+.06),S)
    a,b=x0+.05,x1-.05
    for q in ((a,a+.04),(b-.04,b)):mb.box((q[0],y-.02,.06),(q[1],y+.02,h),S)
    for z in (.06,.95,h-.04):mb.box((a+.04,y-.018,z),(b-.04,y+.018,z+.04),S)
    k=round((b-a-.08)/.105)
    for i in range(1,k):x=a+.04+(b-a-.08)*i/k;mb.cyl((x,y,.08),(x,y,h-.02),.007,S,8)
    sx=b-.05 if slot>0 else a+.05
    mb.box((sx-.035,y-.032,.98),(sx+.035,y+.032,1.18),S)
    for d in (-1,1):mb.cyl((sx,y+d*.03,1.10),(sx,y+d*.075,1.10),.009,'Zink',10);mb.cyl((sx,y+d*.07,1.10),(sx-.11*slot,y+d*.07,1.10),.009,'Zink',10)
    for z in (.35,1.45):mb.box(((a-.02) if slot>0 else (b-.01),y-.026,z),((a+.01) if slot>0 else (b+.02),y+.026,z+.10),'Zink')
    return mb.obj(name,c,bevel=.002)
if POORT:
    poort('Poort oprit',7.33,8.44,HY,G)
    mb=MB();mb.box((7.30,23.46,-.10),(8.47,23.94,.016),'Beton');mb.obj('Drempel oprit',G,bevel=.004)
# klimop: panelen van 0,9 m breed met gelobd blad en ranken door het gaas
def ivy(name,W_,H_,n,seed,thin):
    r=random.Random(seed);v=[];f=[];ti=[];mi=[]
    lobes=[(0,0),(.10,.30),(-.02,.52),(.34,.36),(.52,.50),(.62,.20),(1,0),(.62,-.20),(.52,-.50),(.34,-.36),(-.02,-.52),(.10,-.30)]
    for _ in range(max(6,n//70)):      # ranken
        p=Vector((r.uniform(0,W_),r.gauss(0,.03),0));d=Vector((r.gauss(0,.3),0,1)).normalized();L=H_*r.uniform(.45,1.05);k=int(L/.09)
        for i in range(k):
            d=(d+Vector((r.gauss(0,.30),r.gauss(0,.12)-p.y*2,r.gauss(.1,.12)))).normalized();q=p+d*.09;w=.004*(1-i/k*.7)
            sd=d.cross(Vector((0,1,0))).normalized()
            for ss in (sd,Vector((0,1,0))):
                b=len(v);v+=[p-ss*w,p+ss*w,q+ss*w,q-ss*w];ti+=[0]*4;f.append((b,b+1,b+2,b+3));mi.append(1)
            p=q
    bl=[(r.uniform(0,W_),r.uniform(.1,H_*.95),r.uniform(.12,.34)) for _ in range(9)]
    m=0
    while m<n:
        x=r.uniform(0,W_);z=H_*(1-(1-r.random())**.9)
        if r.random()<thin*(z/H_)**1.5:continue
        if any((x-a)**2+(z-b_)**2<(c*.5)**2 for a,b_,c in bl[:int(9*thin)]) and r.random()<.75:continue
        side=1 if r.random()<.5 else -1;out=abs(r.gauss(.07,.045))*(1-.35*z/H_)+.012
        c=Vector((x,side*out,z));nr=Vector((r.gauss(0,.7),side,r.gauss(.45,.55))).normalized();dn=Vector((r.gauss(0,.9),side*.25,r.gauss(-.8,.5)));dn=(dn-nr*dn.dot(nr)).normalized();sd=dn.cross(nr);L=r.uniform(.022,.054);t=min(1,max(0,r.gauss(.38,.24)+.16*(out>.12)));b=len(v)
        for (l,w) in lobes:v.append(c+dn*l*L+sd*w*L-nr*(abs(w)*.18*L+l*l*.12*L));ti.append(t)
        v.append(c+dn*.35*L);ti.append(max(0,t-.1))
        for i in range(12):f.append((b+i,b+(i+1)%12,b+12));mi.append(0)
        m+=1
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'));me.materials.append(M['Klimop']);me.materials.append(M['Takken']);me.polygons.foreach_set('material_index',mi);me.update();return me
dicht=[ivy(f'Klimop dicht {i}',.9,1.80,3000,300+i,.18) for i in range(5)];dun=[ivy(f'Klimop dun {i}',.9,1.45,800,320+i,.85) for i in range(5)]
def ivyrow(ms,a0,a1,ax,name):
    a=a0;i=0
    while a<a1-.05:
        o=bpy.data.objects.new(f'{name} {i}',ms[i%5]);coll(G).objects.link(o);w=min(.9,a1-a);o.scale=(w/.9*1.06,random.uniform(.9,1.2),random.uniform(.93,1.03))
        if ax=='x':o.location=(a,HY,0)
        else:o.location=(GX,a,0);o.rotation_euler=(0,0,math.pi/2)
        a+=.9;i+=1
XE=7.28 if POORT else 8.45;ivyrow(dicht,.25,XE,'x','Klimop oprit');ivyrow(dicht if V2 else dun,13.12 if V5 else 10.3,23.8,'y','Klimop straat')
if V2:ivyrow(dicht[2:]+dicht[:2],13.3 if V5 else 10.75,23.75,'y','Klimop straat extra');ivyrow(dicht[3:]+dicht[:3],.7,min(XE,8.4),'x','Klimop oprit extra')
if V4 and not V5:ivyrow(dicht[1:]+dicht[:1],6.9,10.25,'y','Klimop straat voor');ivyrow(dicht[4:]+dicht[:4],7.35,10.2,'y','Klimop straat voor extra')
# haagplantjes: eigen takken met blad, transparant/sparrig zoals in november
def leafmesh(verts,faces,tint,c,dirn,up,L,t):
    d=dirn.normalized();s=d.cross(up);s=s.normalized() if s.length>1e-4 else d.orthogonal().normalized();n=s.cross(d)
    b=len(verts)
    for (l,w,h) in ((0,0,0),(.25,.34,.05),(.55,.40,.02),(.8,.2,-.05),(1,0,-.14),(.8,-.2,-.05),(.55,-.40,.02),(.25,-.34,.05),(.5,0,-.03)):verts.append(c+d*l*L+s*w*L+n*h*L);tint.append(t)
    for i in range(8):faces.append((b+i,b+(i+1)%8,b+8))
def hedgeplant(name,h,mt,seed,nl):
    r=random.Random(seed);v=[];f=[];ti=[];mi=[]
    def twig(a,b,ra,rb):
        d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);k=len(v)
        for p,q in ((a,ra),(b,rb)):
            for t in range(4):v.append(p+(u*math.cos(t*1.571)+w*math.sin(t*1.571))*q);ti.append(0)
        for t in range(4):f.append((k+t,k+(t+1)%4,k+4+(t+1)%4,k+4+t));mi.append(1)
    def grow(p,d,l,ra,lev):
        n=max(3,int(l/.06))
        for i in range(n):
            d=(d+Vector((r.gauss(0,.16),r.gauss(0,.16),r.gauss(.03,.08)))).normalized();q=p+d*(l/n);twig(p,q,ra*(1-i/n*.7),ra*(1-(i+1)/n*.7))
            if lev<(3 if nl==0 else 2) and i>0 and r.random()<(.8 if nl==0 else .62):grow(q,(d+Vector((r.gauss(0,.8),r.gauss(0,.8),r.uniform(-.1,.5)))).normalized(),l*r.uniform(.3,.55),ra*.55,lev+1)
            for _ in range(nl if lev else nl//2):
                if r.random()<.75:
                    a=Vector((r.gauss(0,1),r.gauss(0,1),r.uniform(-.5,.5)));k=len(f);leafmesh(v,f,ti,q,a,Vector((r.gauss(0,.4),r.gauss(0,.4),1)),r.uniform(.028,.055),min(1,max(0,r.gauss(.45,.28))));mi.extend([0]*(len(f)-k))
            p=q
    for _ in range(3):grow(Vector((r.gauss(0,.03),r.gauss(0,.03),0)),Vector((r.gauss(0,.35),r.gauss(0,.35),1)).normalized(),h*r.uniform(.7,1.05),.005,0)
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'))
    me.materials.append(M[mt]);me.materials.append(M['Takken']);me.polygons.foreach_set('material_index',mi);me.update();return me
gm=[hedgeplant(f'Haagplant {i}',.95,'Haagblad',i,2) for i in range(7)];rm=[hedgeplant(f'Haagplant rood {i}',.6,'Haagblad rood',50+i,3) for i in range(4)]
def put(me,c,x,y,s,z=0,tilt=.12,sx=1):
    o=bpy.data.objects.new(me.name,me);coll(c).objects.link(o);o.location=(x,y,z);o.rotation_euler=(random.gauss(0,tilt),random.gauss(0,tilt),random.uniform(0,6.28));o.scale=(s*sx,s*sx,s);return o
y=13.3 if V5 else 10.35
while y<OY0:
    put(random.choice(gm),G,GX-.02+random.gauss(0,.07),y,random.uniform(.4,.8))
    if random.random()<.08:put(random.choice(rm),G,GX+.05,y,random.uniform(.6,1.1))
    y+=random.uniform(.35,.6)
y=.2
while y<(6.55 if V5 else 10.2):put(random.choice(rm if random.random()<.75 else gm),G,.2+random.gauss(0,.05),y,random.uniform(.6,1.));y+=random.uniform(.2,.32)*(.4 if V2 else 1)
x=.3
while x<PW-.05:
    if not 8.50<x<9.49:put(random.choice(rm if random.random()<.75 else gm),G,x,.2+random.gauss(0,.05),random.uniform(.6,1.))
    x+=random.uniform(.2,.32)

# ================= TERREIN
TT='Terrein'
from mathutils import noise as mn
def zt(x,y):
    v=.035*mn.noise(Vector((x*.55,y*.55,3)))+.018*mn.noise(Vector((x*1.9,y*1.9,8)));return v
# ================= TERRAS (TERRAS=1): huisbreed, 3,0 m diep aan de zijkanten, 3,5 m in het midden, ronde treden
TERRAS=bool(os.environ.get('TERRAS'));TX0,TX1=HX0,10.70;TD0,TD1=(3.6,4.1) if V2 else (3.0,3.5);TZ=.012;RIS,TREAD,NST=.08,.38,2;SXA,SXB=5.13,8.25
TM=(TX0+TX1)/2;_c=(TX1-TX0)/2;_s=TD1-TD0;TR=(_c*_c+_s*_s)/(2*_s);TCY=HY1+TD1-TR   # cirkelboog van de voorrand
if V4:TM,TR,TX0=8.75,3.70,5.051;TCY=HY1;SXA,SXB=6.10,8.10   # ronde rand die eindigt op de hoek van de woning
def tfront(x,off=0):return TCY+math.sqrt(max(0,(TR+off)**2-(x-TM)**2))
def interras(x,y,e=0):return TERRAS and TX0-e<x<TX1+e and HY1-.05<y<tfront(min(max(x,TX0),TX1))+e
def intrede(x,y,e=0):return TERRAS and SXA-e<x<SXB+e and HY1<y<tfront(min(max(x,TX0),TX1),NST*TREAD)+e
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(1,max(0,(v-a)/(b-a))))
def verlaagd(x,y):   # gazon loopt flauw af naar de voet van de treden
    if not TERRAS:return 0
    return -(NST+1)*RIS*ss(.6,3.4,x)*(1-ss(8.5,10.4,x))*ss(12.9,14.8,y)*(1-ss(17.6,22.0,y))
_zt=zt
def zt(x,y):
    v=_zt(x,y)+verlaagd(x,y)
    if TERRAS and (interras(x,y,.35) or intrede(x,y,.35)):v=min(v,verlaagd(x,y)*.98-.035)
    return v
def grid(name,x0,x1,y0,y1,st,mt,zf,c=TT,hole=None,uvs=1):
    nx,ny=max(1,int(round((x1-x0)/st))),max(1,int(round((y1-y0)/st)));X=np.linspace(x0,x1,nx+1);Y=np.linspace(y0,y1,ny+1);v=[(a,b,zf(a,b)) for b in Y for a in X];f=[]
    for j in range(ny):
        for i in range(nx):
            cx_,cy_=(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2
            if hole and hole(cx_,cy_):continue
            k=j*(nx+1)+i;f.append((k,k+1,k+nx+2,k+nx+1))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);l=me.uv_layers.new(name='UVMap');vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);l.data.foreach_set('uv',np.array(v,'f')[vi][:,:2].ravel())
    me.materials.append(M[mt]);me.shade_smooth();o=bpy.data.objects.new(name,me);coll(c).objects.link(o);return o
inhouse=lambda x,y:(HX0-.02<x<HX1+.2 and HY0<y<HY1+.0) or (EX0<x<=HX0 and HY0<y<EY1)
path=lambda x,y:8.55<x<9.44 and y<HY0
tuin=grid('Tuin gras',.0,PW-.05,.0,OY0,.1,'Bodem',zt,hole=lambda x,y:inhouse(x,y) or path(x,y) or (x>SX0 and y>SY0) or interras(x,y,.05) or intrede(x,y,.05) or (VT and (y>.40 and x>.40 or 8.5<x<9.49 or x>9.49 and y>.10)) or (ONTW and y>6.75) or (V4 and 1.0<x<2.0 and 2.4<y<6.66 and (6.62-y)%.62<.52))
if TERRAS:
    if not ONTW:grid('Grond onder terrasrand',TX0-.3,TX1+.03,HY1,HY1+4.6,.1,'Bodem',lambda x,y:zt(x,y)-.004,hole=lambda x,y:not(interras(x,y,.3) or intrede(x,y,.3)) or interras(x,y,-.3))
    def plaat(name,x0,x1,off,z,dik,achter,voor=.02,led=True):
        # plaat met gebogen voorkant; achter(x) = y van de achterrand
        mb=MB();n=48;X=[x0+(x1-x0)*i/n for i in range(n+1)]
        if V4:n=110;q0,q1=(math.acos((q-TM)/(TR+off)) for q in (x0,x1));X=[TM+(TR+off)*math.cos(q0+(q1-q0)*i/n) for i in range(n+1)]   # gelijke stappen langs de boog
        F=[(x,tfront(x,off)) for x in X];Q=[(x,achter(x)) for x in X];th=.04
        # voorrand loopt loodrecht op de boog: neus steekt voor 2 cm uit
        for i in range(n):
            a,b=i,i+1;P=[Q[a],Q[b],F[b],F[a]]
            mb.poly([(*p,z) for p in P],'Terrastegel',[(p[0]-TX0,p[1]-HY1) for p in P])
            l0,l1=X[a],X[b]
            mb.poly([(*F[b],z),(*F[b],z-th),(*F[a],z-th),(*F[a],z)],'Terrastegel',[(l1,.4),(l1,.44),(l0,.44),(l0,.4)])
            f=lambda k,d:(X[k],tfront(X[k],off-d))
            mb.poly([(*F[b],z-th),(*f(b,.03),z-th),(*f(a,.03),z-th),(*F[a],z-th)],'Terrastegel',[(l1,.4),(l1,.43),(l0,.43),(l0,.4)])
            mb.poly([(*f(b,.03),z-th),(*f(b,.03),z-dik),(*f(a,.03),z-dik),(*f(a,.03),z-th)],'Terrastegel',[(l1,.3),(l1,.6),(l0,.6),(l0,.3)])
            if led and SXA+.05<=X[a] and X[b]<=SXB-.05:mb.poly([(*f(b,.010),z-th-.001),(*f(b,.024),z-th-.001),(*f(a,.024),z-th-.001),(*f(a,.010),z-th-.001)],'LED')
        for i,s_ in ((0,1),(n,-1)):
            q=[(*Q[i],z),(*Q[i],z-dik),(*F[i],z-dik),(*F[i],z)];mb.poly(q if s_>0 else q[::-1],'Terrastegel',[(p[1]-HY1,p[2]+.45) for p in (q if s_>0 else q[::-1])])
        return mb.obj(name,'Terras')
    plaat('Terras',TX0,TX1,0,TZ,.34,lambda x:HY1+.001 if not V4 or x>HX0 else HY1-.058)
    for k in range(1,NST+1):plaat(f'Trede {k}',SXA,SXB,k*TREAD,TZ-k*RIS,.34-k*RIS+.02,lambda x,k=k:tfront(x,(k-1)*TREAD-.031))
    print('TERRAS breed',round(TX1-TX0,2),'diep',round(tfront(TX0)-HY1,2),round(tfront(TM)-HY1,2),round(tfront(TX1)-HY1,2),'m2',round(sum((tfront(TX0+(i+.5)*(TX1-TX0)/500)-HY1)*(TX1-TX0)/500 for i in range(500)),1))
buurt=grid('Tuin buren gras',PW,NX1,HY1-.05,PL,.4,'Bodem',zt,hole=lambda x,y:False)
BY1=30.35 # oprit buren ernaast (sfeer)
def klink(name,x0,x1,y0,y1,z,lengte='y',c=TT):
    mb=MB();uv=(lambda x,y:(y,x)) if lengte=='y' else (lambda x,y:(x,y));P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    mb.poly([(x,y,z) for x,y in P],'Klinkers',[uv(*p) for p in P]);return mb.obj(name,c)
klink('Oprit klinkers',-1.35,SX0+.05,OY0+.24,PL-.035,.02);klink('Oprit streklaag haag',-1.35,SX0+.05,OY0+.104,OY0+.24,.021,'x')
klink('Scheiding buren',-1.35,SX0+.3,PL-.035,PL+.033,.021,'x');klink('Oprit buren',-1.35,SX0+.3,PL+.033,BY1,.02,c='Omgeving')
if not VT:grid('Voorpad',8.55,9.44,-.0,HY0+.05,.25,'Klinkers oprit',lambda x,y:.02)
mb=MB();mb.box((-1.35,OY0+.02,-.1),(SX0,OY0+.10,.024),'Beton tegel');mb.box((-1.49,OY0,-.1),(-1.35,BY1,.024),'Beton');VT or (mb.box((8.49,0,-.1),(8.55,HY0,.03),'Beton'),mb.box((9.44,0,-.1),(9.50,HY0,.03),'Beton'));mb.obj('Opsluitbanden',TT,bevel=.006)

# ================= SCHUUR 2.34 x 3.99 m, rabat antraciet, lessenaarsdak (hoogtes uit foto)
C='Schuur';ZL,ZH=2.71,2.98;mb=MB();r=random.Random(11);pit=.135
ztop=lambda y:ZH+(ZL-ZH)*(y-SY0)/(PL-SY0)
def rabat(face,val,a0,a1,o):
    z=.05;i=0
    while z<ZH:
        zz=z+pit-.010
        def top(a):return min(zz,(ztop(a) if face=='x' else ztop(val))-.02)
        if max(top(a0),top(a1))>z+.01:
            # schuin afgezaagde bovenste planken
            e0,e1=a0,a1
            if face=='x':
                lim=SY0+(ZH-.02-z)/(ZH-ZL)*(PL-SY0)   # hier raakt de onderkant de daklijn
                e1=min(a1,lim)
                br=SY0+(ZH-.02-zz)/(ZH-ZL)*(PL-SY0)
                pts=[(e0,z),(e1,z)]+([(e1,top(e1))] if top(e1)>z+1e-4 else [])+([(br,zz)] if e0<br<e1 else [])+[(e0,top(e0))]
            else:pts=[(e0,z),(e1,z),(e1,top(e1)),(e0,top(e0))]
            k=r.choice((0,1,2,3,4,6,7));sh=r.random();uv=[((k+.03+.94*(q[1]-z)/pit)/8,(q[0]-a0)/2.0+sh) for q in pts]
            P=(lambda q,d:(val+o*d,q[0],q[1])) if face=='x' else (lambda q,d:(q[0],val+o*d,q[1]))
            F=[P(q,.024) for q in pts];Bk=[P(q,0) for q in pts];n=len(pts);fl=(o>0) if face=='x' else (o<0)
            mb.poly(F if fl else F[::-1],'Schuur rabat antraciet',uv if fl else uv[::-1])
            for j in range(n):
                q=[Bk[j],Bk[(j+1)%n],F[(j+1)%n],F[j]];mb.poly(q if fl else q[::-1],'Schuur rabat antraciet',[(k/8+.02,0),(k/8+.02,.3),(k/8+.03,.3),(k/8+.03,0)])
        z+=pit;i+=1
rabat('x',SX0+.03,SY0+.02,PL-.02,-1);rabat('x',PW-.03,SY0+.02,PL-.02,1);rabat('y',SY0+.03,SX0+.02,PW-.02,-1);rabat('y',PL-.03,SX0+.02,PW-.02,1)
i0=[(SY0+.035,-.05),(PL-.035,-.05),(PL-.035,ZL-.03),(SY0+.035,ZH-.03)]
for x in (SX0+.031,PW-.031):mb.poly([(x,a,b) for a,b in i0],'Staal zwart')
for y,z in ((SY0+.031,ZH-.03),(PL-.031,ZL-.03)):mb.poly([(SX0+.03,y,-.05),(PW-.03,y,-.05),(PW-.03,y,z),(SX0+.03,y,z)],'Staal zwart')
# windveer en hoeklatten
for x0,x1 in ((SX0-.02,SX0+.012),(PW-.012,PW+.02)):
    a,b=SY0-.12,PL+.06;t=[(a,ztop(a)-.13),(b,ztop(b)-.13),(b,ztop(b)+.0),(a,ztop(a)+.0)]
    for x in (x0,x1):mb.poly([(x,*q) for q in t],'Schuur rabat antraciet',[(.01+.1*(k>1),q[0]/2) for k,q in enumerate(t)])
    mb.poly([(x0,*t[0]),(x1,*t[0]),(x1,*t[1]),(x0,*t[1])],'Staal zwart')
for x in (SX0-.004,PW-.03):
    for y in (SY0,PL-.034):mb.box((x,y,.0),(x+.034,y+.034,ztop(y)-.05),'Staal zwart')
mb.box((SX0+.01,SY0+.01,-.05),(PW-.01,PL-.01,.05),'Beton');mb.obj('Schuur',C)
mb=MB()   # schroeven
for i in range(8):
    y=SY0+.10+i*(PL-SY0-.2)/7;z=.09
    while z<ztop(y)-.18:
        for dz in (0,.055):mb.box((SX0+.001,y-.003,z+dz),(SX0+.0065,y+.003,z+dz+.006),'Zink')
        z+=pit
mb.obj('Schuur schroeven',C)
# deur aan de huiszijde (plek, breedte en uitvoering: aanname)
DX,DW,DH=(SX0+PW)/2,.93,2.12;d0,d1=DX-DW/2,DX+DW/2;yf=SY0+.006;mb=MB()
for q in ((d0-.07,d0,.03,DH+.07),(d1,d1+.07,.03,DH+.07),(d0,d1,DH,DH+.07)):mb.box((q[0],yf-.030,q[2]),(q[1],yf+.02,q[3]),'Staal zwart')
mb.box((d0-.07,yf-.05,-.02),(d1+.07,yf+.02,.03),'Beton antraciet')
mb.box((d0,yf-.008,.03),(d1,yf+.01,DH),'Staal zwart');n=7;w=(DW-.012)/n
for i in range(n):plank(mb,(d0+.006+i*w+.002,yf-.022,.04),(d0+.006+(i+1)*w-.002,yf-.004,DH-.006),'Schuur rabat antraciet',i=(0,2,4,1,6,3,7)[i],face='y')
hx=d0+.075;mb.box((hx-.02,yf-.028,.97),(hx+.02,yf-.020,1.19),'Zink');mb.cyl((hx,yf-.02,1.12),(hx,yf-.075,1.12),.010,'Zink');mb.cyl((hx-.008,yf-.07,1.12),(hx+.12,yf-.07,1.12),.010,'Zink')
for z in (.3,1.1,1.85):mb.cyl((d1+.004,yf-.036,z),(d1+.004,yf-.036,z+.09),.009,'Zink')
mb.obj('Schuurdeur',C,bevel=.002)
# damwand-dak
v=[];f=[];a,b=SY0-.28,PL+.09;prof=[(0,0),(.03,.03),(.09,.03),(.12,0),(.18,0)];x=SX0-.05;row=[]
while x<PW+.03:
    for u,h in prof[:-1]:row.append((min(x+u,PW+.05),h))
    x+=.18
for y in (a,b):
    for (X_,h) in row:v.append((X_,y,ztop(y)+.012+h))
k=len(row);f=[(i,i+1,k+i+1,k+i) for i in range(k-1)]
me=bpy.data.meshes.new('Schuurdak');me.from_pydata(v,[],f);me.uv_layers.new(name='UVMap');me.materials.append(M['Dakplaat']);o=bpy.data.objects.new('Schuurdak',me);coll(C).objects.link(o);o.modifiers.new('Dikte','SOLIDIFY').thickness=.004
mb=MB()
for x0 in (SX0-.065,PW+.045):   # zetwerk zijkant
    t=[(a,ztop(a)),(b,ztop(b)),(b,ztop(b)+.05),(a,ztop(a)+.05)]
    for x in (x0,x0+.02):mb.poly([(x,*q) for q in t],'Dakplaat')
    for q0,q1 in zip(t,t[1:]+t[:1]):mb.poly([(x0,*q0),(x0+.02,*q0),(x0+.02,*q1),(x0,*q1)],'Dakplaat')
# mastgoot + regenpijp
gy,gz,n=PL+.075,ZL-.03,10
for i in range(n):
    p=[(gy+.062*math.cos(math.pi+math.pi*q/n),gz+.062*math.sin(math.pi+math.pi*q/n)) for q in (i,i+1)]
    mb.poly([(SX0-.08,*p[0]),(PW+.05,*p[0]),(PW+.05,*p[1]),(SX0-.08,*p[1])],'Bord grijs')
c=[(SX0-.08,gy+.062*math.cos(math.pi+math.pi*i/n),gz+.062*math.sin(math.pi+math.pi*i/n)) for i in range(n+1)];mb.poly(c,'Bord grijs')
mb.tube([(SX0+.02,gy,gz-.05),(SX0+.02,PL+.035,gz-.18),(SX0+.02,PL+.035,.02)],.035,'Bord grijs')
mb.obj('Schuur goot en zetwerk',C)
# poortje en schutting van de buren naast de schuur (sfeer)
O='Omgeving';mb=MB();fx=8.85;y=27.95;random.seed(21)
while y<BY1-.1:
    plank(mb,(fx,y,.08),(fx+.018,y+.145,1.92));plank(mb,(fx+.04,y+.08,.08),(fx+.058,y+.225,1.92));y+=.172
for z in (.35,1.0,1.65):plank(mb,(fx+.018,27.95,z),(fx+.04,BY1,z+.07))
mb.box((fx-.02,27.9,1.92),(fx+.08,BY1,1.95),'Grenen schutting',lambda k,P:[(.9+.05*(p[0]-fx),p[1]/3) for p in P]);mb.obj('Poort buren',O,bevel=.003)
mb=MB()
for y in (27.88,29.05):mb.box((fx-.01,y-.04,0),(fx+.07,y+.04,2.0),'Staal zwart')
mb.obj('Poortpalen',O)
o=bpy.data.objects.new('Klimop naast schuur',dicht[2]);coll(G).objects.link(o);o.location=(8.95,27.36,0);o.rotation_euler=(0,0,math.pi/2);o.scale=(.55,1.,.98)
# buurhuis achterzijde (sfeer)
mb=MB();ny=30.6;gA=[(.6,-.1),(8.9,-.1),(8.9,5.7),(4.75,9.9),(.6,5.7)]
wall(mb,'y',ny,gA,[],out=-1);wall(mb,'x',8.9,[(ny,-.1),(ny+9,-.1),(ny+9,5.7),(ny,5.7)],[],out=1);wall(mb,'x',.6,[(ny,-.1),(ny+9,-.1),(ny+9,5.7),(ny,5.7)],[],out=-1);mb.obj('Buurhuis achter',O)
sl=4.2/4.15;L_=math.hypot(4.15,4.2)+.45
tiles('Dak buurhuis W',O,(.25,ny-.2,5.42),(0,1,0),(1,0,sl),9.4,L_);tiles('Dak buurhuis O',O,(9.25,ny-.2,5.42),(0,1,0),(-1,0,sl),9.4,L_)
mb=MB()
for sx,x0 in ((1,.25),(-1,9.25)):
    xm=4.75;z0,z1=5.38,5.38+abs(xm-x0)*sl;Q=[(x0,z0-.22),(xm,z1-.22),(xm,z1),(x0,z0)]
    mb.poly([(q[0],ny-.22,q[1]) for q in Q],'Wit');mb.poly([(x0,ny-.22,z0-.2),(xm,ny-.22,z1-.2),(xm,ny,z1-.2),(x0,ny,z0-.2)],'Wit')
mb.obj('Windveren buurhuis',O)
# ================= GRAS via geometry nodes
SRC=coll('Bronnen (niet verplaatsen)')
def tuft(name,n,h,seed,mt='Gras',spread=.05,wid=.0032):
    r=random.Random(seed);v=[];f=[];ti=[]
    for _ in range(n):
        a=r.uniform(0,6.283);rad=spread*math.sqrt(r.random());p=Vector((math.cos(a)*rad,math.sin(a)*rad,0));L=h*r.uniform(.45,1.1);lean=r.uniform(.1,.95);da=r.uniform(0,6.283);d=Vector((math.cos(da),math.sin(da),0));s=Vector((-d.y,d.x,0));w=wid*r.uniform(.7,1.3);t=min(1,max(0,r.gauss(.45,.25)));b=len(v);tw=r.uniform(-.5,.5)
        q=Vector(p);an=r.uniform(0,.25)
        for k in range(5):
            ww=w*(1,.95,.8,.5,.05)[k];ss=(s+d*tw*k/4).normalized();v+=[q-ss*ww,q+ss*ww];ti+=[max(0,t-.35*(1-k/2)) if k<2 else t]*2
            an+=lean*.42;q=q+(Vector((0,0,1))*math.cos(an)+d*math.sin(an))*(L/4)
        for k in range(4):f.append((b+2*k,b+2*k+1,b+2*k+3,b+2*k+2))
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');at=me.attributes.new('tint','FLOAT','POINT');at.data.foreach_set('value',np.array(ti,'f'));me.materials.append(M[mt]);me.shade_smooth()
    return me
def src(cname,meshes):
    c=bpy.data.collections.new(cname);SRC.children.link(c)
    for i,me in enumerate(meshes):o=bpy.data.objects.new(f'{cname} {i}',me);c.objects.link(o);o.location=(0,0,0)
    return c
CG=src('Graspollen',[tuft(f'pol{i}',46,.15+.02*(i%3),i) for i in range(7)]+[tuft('pol dor',30,.12,77,'Gras dor')])
CH=src('Graspollen hoog',[tuft(f'hoog{i}',60,.25,20+i,spread=.07,wid=.0038) for i in range(4)])
def append(a,names,scale=1):
    p=f'{A}/{a}/{a}.blend'
    with bpy.data.libraries.load(p) as (s,d):d.objects=[n for n in s.objects if n in names]
    r=[]
    for o in d.objects:
        for ms in o.data.materials:
            for nd in ms.node_tree.nodes:
                if nd.type=='TEX_IMAGE' and nd.image and nd.image.filepath:nd.image.filepath=bpy.path.abspath(nd.image.filepath)
        o.location=(0,0,0);r.append(o.data)
    return r
CW=src('Onkruid',append('nettle_plant',[f'nettle_plant_{k}_LOD1' for k in ('medium_a','medium_b','tall_b')])+append('weed_plant_02',[f'weed_plant_02_{k}_LOD1' for k in 'abc']))
CD=src('Paardenbloem',append('dandelion_01',[f'dandelion_01_{k}_LOD1' for k in 'abcd']))
for o in [o for o in bpy.data.objects if o.name.startswith(('nettle','weed_plant','dandelion')) and not o.users_collection]:bpy.data.objects.remove(o)
def scatter(o,name,c,dens,smin,smax,seed,clump=None,vis=.06,tilt=.18):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    ds=g.interface.new_socket('Dichtheid per m2',in_out='INPUT',socket_type='NodeSocketFloat');ds.default_value=dens
    g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N,L=g.nodes,g.links
    i=N.new('NodeGroupInput');ou=N.new('NodeGroupOutput');d=N.new('GeometryNodeDistributePointsOnFaces');d.inputs['Seed'].default_value=seed
    iv=N.new('GeometryNodeIsViewport');sw=N.new('GeometryNodeSwitch');sw.input_type='FLOAT';L.new(iv.outputs[0],sw.inputs[0]);sw.inputs[1].default_value=1;sw.inputs[2].default_value=vis
    m=N.new('ShaderNodeMath');m.operation='MULTIPLY';L.new(i.outputs[1],m.inputs[0]);L.new(sw.outputs[0],m.inputs[1]);den=m.outputs[0]
    if clump:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=clump[0];mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=clump[1];mr.inputs[2].default_value=clump[2];mr.inputs[3].default_value=clump[3];mr.inputs[4].default_value=1
        ps=N.new('GeometryNodeInputPosition');L.new(ps.outputs[0],n.inputs['Vector']);L.new(n.outputs[0],mr.inputs[0]);m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY';L.new(den,m2.inputs[0]);L.new(mr.outputs[0],m2.inputs[1]);den=m2.outputs[0]
    L.new(i.outputs[0],d.inputs['Mesh']);L.new(den,d.inputs['Density'])
    ci=N.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=c;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    ip=N.new('GeometryNodeInstanceOnPoints');ip.inputs['Pick Instance'].default_value=True
    rv=N.new('FunctionNodeRandomValue');rv.data_type='FLOAT_VECTOR';rv.inputs[0].default_value=(-tilt,-tilt,0);rv.inputs[1].default_value=(tilt,tilt,6.283)
    rs=N.new('FunctionNodeRandomValue');rs.data_type='FLOAT'
    fs=[s for s in rs.inputs if s.type=='VALUE' and s.enabled];fs[0].default_value=smin;fs[1].default_value=smax;rs.inputs['Seed'].default_value=5
    L.new(d.outputs['Points'],ip.inputs['Points']);L.new(ci.outputs[0],ip.inputs['Instance']);L.new(rv.outputs[0],ip.inputs['Rotation']);L.new(next(s for s in rs.outputs if s.enabled),ip.inputs['Scale'])
    j=N.new('GeometryNodeJoinGeometry');L.new(i.outputs[0],j.inputs[0]);L.new(ip.outputs[0],j.inputs[0]);L.new(j.outputs[0],ou.inputs[0])
    md=o.modifiers.new(name,'NODES');md.node_group=g;return md
DENS=float(os.environ.get('GRAS','420'))
scatter(tuin,'Gras',CG,DENS,.6,1.15,1,(1.6,.3,.62,.35));scatter(tuin,'Gras pollen hoog',CH,55,.5,1.2,2,(2.0,.46,.60,0.04));scatter(tuin,'Onkruid',CW,5.0,1.1,2.2,3,(.9,.45,.62,0.05));scatter(tuin,'Paardenbloemen',CD,1.3,.8,1.2,4,(.7,.42,.6,0.1))
scatter(buurt,'Gras buren',CG,70,1,1.6,1)

_HG=(H,G)
if ONTW:exec(compile(open(os.path.join(HERE,'ontwerp6.py' if V7 else 'ontwerp5.py' if V6 else 'ontwerp_nikki_2.py' if V5 and os.environ.get('VARIANT')=='4' else 'ontwerp4_variant3.py' if V5 and os.environ.get('VARIANT')=='3' else 'ontwerp4_variant2.py' if V5 and os.environ.get('VARIANT')=='2' else 'ontwerp4.py' if V5 else 'ontwerp3.py' if V4 else 'ontwerp2.py' if V3 else 'ontwerp2.py' if V2 else 'ontwerp1.py')).read(),'ontwerp','exec'))
exec(compile(open(os.path.join(HERE,'gevel.py')).read(),'gevel','exec'))
# ================= OMGEVING (sfeer, geen exacte maten)
O='Omgeving'
grid('Berm',-1.6,0,-12.15,39.85,.4,'Bodem',lambda x,y:-.02+zt(x,y),hole=lambda x,y:23.85<y<30.4);grid('Ondergrond',-1.6,0,23,31,.4,'Bodem',lambda x,y:-.12,O);grid('Inrit',-2.6,-1.45,23.2,31,.5,'Klinkers oprit',lambda x,y:.005);bm_=bpy.data.objects['Berm'];scatter(bm_,'Gras berm',CG,120,.5,1.,8)
vb=grid('Voortuinen buren',PW,NX1,0,HY0+.05,.4,'Bodem',zt);scatter(vb,'Gras voor buren',CG,60,.8,1.4,12)
grid('Weg',-9.5,-1.75,-14,45,.5,'Klinkers weg',lambda x,y:-.05,O)
grid('Straat voor',-9.5,45,-9,-1.6,.5,'Klinkers weg',lambda x,y:-.045,O);grid('Stoep voor',-1.6,45,-1.6,0,.4,'Klinkers oprit',lambda x,y:-.01,O)
mb=MB();mb.box((-1.75,-1.6,-.12),(-1.62,45,.02),'Beton');mb.box((-9.62,-14,-.12),(-9.5,45,.02),'Beton');mb.box((-3.6,8,-.055),(-3.5,40,-.047),'Wit');mb.obj('Trottoirbanden en belijning',O)
grid('Achterland',-150,120,-190,-9,3.,'Zand',lambda x,y:-.08,O);grid('Zijland',-150,-9.6,-9,140,3.,'Zand',lambda x,y:-.08,O);grid('Achter',-9.6,120,45,140,4.,'Bodem',lambda x,y:-.08,O);grid('Achter naast',PL and 34.,120,-9,45,4.,'Bodem',lambda x,y:-.08,O);grid('Achterland buren',-.1,34,PL-.1,45,.6,'Bodem',lambda x,y:-.03,O)
gv=grid('Grasveld',-32,3,-46,-11,1.,'Bodem',lambda x,y:-.03,O);scatter(gv,'Gras veld',CG,22,2.,3.2,9)
gv=grid('Grasstrook weg',-14,-9.7,-6,12,.5,'Bodem',lambda x,y:-.03,O);scatter(gv,'Gras strook',CG,60,1,1.6,10)
def mound(name,x,y,rx,ry,h,seed):
    n=48;v=[];f=[]
    for j in range(n+1):
        for i in range(n+1):
            a,b=2*i/n-1,2*j/n-1;d=math.sqrt(a*a+b*b);p=Vector((x+a*rx,y+b*ry,seed));k=min(1,max(0,(1-d)*1.6+.18*mn.noise(p*.25)));k=k*k*(3-2*k) if k<1 else 1
            v.append((p.x,p.y,-.1+h*k*(1+.10*mn.noise(p*.18))+k*(.25*mn.noise(p*.6)+.1*mn.noise(p*1.7))))
    for j in range(n):
        for i in range(n):k=j*(n+1)+i;f.append((k,k+1,k+n+2,k+n+1))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);l=me.uv_layers.new(name='UVMap');vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);l.data.foreach_set('uv',np.array(v,'f')[vi][:,:2].ravel());me.materials.append(M['Zand']);me.shade_smooth();o=bpy.data.objects.new(name,me);coll(O).objects.link(o)
mound('Zandhoop 1',-46,-14,17,9,4.2,1);mound('Zandhoop 2',-62,2,18,12,4.6,2);mound('Zandhoop 3',-52,-42,24,9,4.0,3);mound('Zandhoop 4',-30,-78,34,9,3.6,4);mound('Zandhoop 5',-24,-26,14,5,2.0,5)
def pipe(x,y,a,L=2.4,r=.42):
    mb=MB();d=Vector((math.cos(a),math.sin(a),0))*L/2;c=Vector((x,y,r-.06));n=28
    def ring(p,q):return [p+(d.normalized().cross(Vector((0,0,1)))*math.cos(t)+Vector((0,0,1))*math.sin(t))*q for t in [2*math.pi*i/n for i in range(n)]]
    A,B_,C_,D_=ring(c-d,r),ring(c+d,r),ring(c-d,r*.8),ring(c+d,r*.8)
    for i in range(n):
        j=(i+1)%n;u0,u1=i/n*2.6,(i+1)/n*2.6
        mb.poly([A[i],A[j],B_[j],B_[i]],'Beton',[(u0,0),(u1,0),(u1,L),(u0,L)]);mb.poly([C_[j],C_[i],D_[i],D_[j]],'Beton',[(u1,0),(u0,0),(u0,L),(u1,L)]);mb.poly([A[j],A[i],C_[i],C_[j]],'Beton');mb.poly([B_[i],B_[j],D_[j],D_[i]],'Beton')
    mb.obj('Betonbuis',O,smooth=True)
for p in ((-14.2,3.2,.25),(-15.5,-.8,.7),(-14.6,-3.4,.35),(-13.2,-9,.05),(-9.0,-13.0,.1),(-4.5,-13.2,.05),(-1.2,-13.0,.1)):pipe(*p)
def sign(x,y,h=2.4,kids=2):
    mb=MB();d=Vector((-.12,1,0)).normalized()
    for s in (-.13,.13):mb.cyl((x+s,y,0),(x+s,y,h),.024,'Zink')
    for k in range(kids):
        z=h-.25-k*.62;c=Vector((x,y,z))
        mb.cyl(c+d*.03,c+d*.045,.29,'Rood',32);mb.cyl(c+d*.045,c+d*.049,.215,'Wit',32)
        if k==0:
            mb.box((x-.03,y+.075,z-.02),(x+.03,y+.082,z+.09),'Staal zwart')
            for a in (-.05,.04):mb.box((x+a,y+.075,z-.15),(x+a+.025,y+.082,z-.02),'Staal zwart')
            mb.cyl((x,y+.075,z+.13),(x,y+.082,z+.13),.028,'Staal zwart',12)
    mb.box((x-.28,y+.03,h-1.62),(x+.28,y+.04,h-1.22),'Wit');mb.obj('Verkeersbord',O)
sign(-.6,-11.5);sign(-11.2,-3.2)
def barrier(x,y,w=2.2):
    mb=MB()
    for z in (.35,.85):
        n=8
        for i in range(n):mb.box((x+i*w/n,y,z),(x+(i+1)*w/n,y+.03,z+.24),'Rood' if i%2==0 else 'Wit')
    for a in (.1,w-.14):mb.box((x+a,y-.03,0),(x+a+.04,y,1.1),'Zink');mb.box((x+a-.05,y-.35,-.04),(x+a+.09,y+.35,.06),'Staal zwart')
    mb.obj('Afzethek',O)
barrier(-4.7,-11.);barrier(-9.3,-10.2);barrier(-7.0,-10.5,1.6)
mb=MB();mb.cyl((-.95,-9.8,0),(-.95,-9.8,4.0),.055,'Zink donker',14,.035);mb.cyl((-.95,-9.8,4.0),(-.95,-9.8,4.32),.10,'Wit',16,.19);mb.cyl((-.95,-9.8,4.32),(-.95,-9.8,4.38),.25,'Staal zwart',20,.10);mb.obj('Lantaarnpaal',O,smooth=True)
# verre bomenrij: kale silhouetten uit haagmeshes
bark=[hedgeplant(f'Boom ver {i}',1.0,'Haagblad',200+i,0) for i in range(5)]
for i in range(260):
    x=random.uniform(-150,30);put(random.choice(bark),O,x,-135+random.uniform(-14,14),random.uniform(3.5,7.5),0,.05,1.2)

for i in range(330):
    a=random.uniform(-.6,3.3);d=random.uniform(125,150);x,y=math.cos(a)*d,20+math.sin(a)*d
    put(random.choice(bark),O,x,y,random.uniform(4,9),0,.05,1.2)
# ================= poort/erfafscheiding uit tekening: staat (nog) niet op foto -> verborgen
mb=MB();mb.box((.39,EY1-.04,0),(EX0,EY1+.04,1.8),'Grenen schutting',lambda k,P:[(p[0]*.8,p[2]/1.8) for p in P]);o=mb.obj('Afscheiding zijkant (wel op tekening, niet op foto)','Plattegrond-lijn');o.hide_render=True;o.hide_set(True)

# ================= bron-collectie onzichtbaar maken
def layer(lc,n):
    if lc.name==n:return lc
    for c in lc.children:
        r=layer(c,n)
        if r:return r
layer(bpy.context.view_layer.layer_collection,SRC.name).exclude=True

# ================= LICHT + CAMERA'S
w=bpy.data.worlds.new('Zonnig');sc.world=w
if w.node_tree is None:w.use_nodes=True
N,L=w.node_tree.nodes,w.node_tree.links;N.clear();o=N.new('ShaderNodeOutputWorld');bg=N.new('ShaderNodeBackground');e=N.new('ShaderNodeTexEnvironment');e.image=img(A+'/sky_zon.hdr');mp_=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord')
mp_.inputs['Rotation'].default_value=(0,0,0);L.new(tc.outputs['Generated'],mp_.inputs[0]);L.new(mp_.outputs[0],e.inputs[0]);L.new(mul(N,L,e.outputs[0],1,(1.,1.0,1.0)),bg.inputs[0]);L.new(bg.outputs[0],o.inputs[0]);bg.inputs[1].default_value=1.0
ZON=Vector((-math.cos(math.radians(34.2)),math.sin(math.radians(34.2)),0))*math.cos(math.radians(47.9))+Vector((0,0,math.sin(math.radians(47.9))))   # richting naar de zon, gelijk aan de lucht
su=bpy.data.lights.new('Zon','SUN');su.energy=4.8;su.color=(1.0,.95,.86);su.angle=math.radians(.6);so=bpy.data.objects.new('Zon',su);coll('Daglicht').objects.link(so);so.rotation_euler=(-ZON).to_track_quat('-Z','Y').to_euler()
def cam(name,loc,look=None,lens=None,M3=None):
    c=bpy.data.cameras.new(name);c.sensor_width=36;c.lens=lens;c.clip_end=600;c.clip_start=.05;o=bpy.data.objects.new(name,c);coll('Licht en camera').objects.link(o);o.location=loc
    if M3 is not None:o.matrix_world=Matrix.Translation(loc)@M3.to_4x4()
    else:o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
from campar import R as RR
q=RR(*CAM[4:7]);m3=Matrix([[q[0][i],q[1][i],-q[2][i]] for i in range(3)])
c0=cam('Camera 0 - ijkfoto (staat achter het hek)',CAM[1:4],lens=CAM[0]/2000*36,M3=m3)
c1=cam('Camera 1 - vanaf achter in de tuin',(CAM[1],23.35,1.75),lens=CAM[0]/2000*36,M3=m3)
from cam2 import R as R2
CAM2=[1529.316,-2.7423,24.4431,1.3767,.162648,-.158287,-.01356]
q=R2(*CAM2[4:7]);c6=cam('Camera 6 - oprit vanaf de straat',CAM2[1:4],lens=CAM2[0]/2212*36,M3=Matrix([[q[0][i],q[1][i],-q[2][i]] for i in range(3)]))
cam('Camera 2 - vogelvlucht',(-7.5,31.5,13.5),(6.0,14.5,0),26)
cam('Camera 3 - vanuit de pui',(8.0,13.4,1.7),(5.2,24.5,.9),20)
cam('Camera 8 - terras zoals schets',(6.7,22.6,4.4),(7.3,14.6,.1),28)
cam('Camera 9 - terras ooghoogte',(3.3,20.2,1.65),(7.4,14.7,.35),24)
if ONTW:
    cam('Camera 10 - overzicht zoals ontwerpbeeld',*(((5.55,25.4,5.9),(5.15,16.9,0),18) if V5 else ((5.0,25.3,5.1),(5.45,16.4,.1),17)));cam('Camera 11 - vanaf het terras',(8.2,13.5,1.7),(4.3,20.5,.1),20);cam('Camera 12 - bij het vuur',*(((5.35,19.25,1.62),(2.55,21.9,.62),21) if V5 else ((4.95,18.95,1.62),(2.15,22.1,.55),21) if V4 else ((4.6,23.0,1.55),(6.0,15.0,.5),20)));cam('Camera 13 - pad langs het huis',*(((3.95,17.4,1.65),(3.45,11.0,1.1),22) if V3 else ((4.15,17.6,1.65),(2.75,10.5,.85),22) if V2 else ((4.35,17.0,1.6),(2.9,9.5,.7),22)))
if V7:cam('Camera 23 - terras met parasol',(5.05,17.35,1.65),(9.0,14.3,1.12),23);cam('Camera 24 - zitbank met opberging',(4.05,12.35,1.55),(.45,10.55,.95),19);cam('Camera 25 - kraan bij de moestuin',(8.35,21.2,1.6),(10.45,22.35,.45),24)
if V5 and os.environ.get('VARIANT')=='4':cam('Camera 28 - moestuin naast de ronde bank',(5.15,18.95,1.75),(5.62,22.0,.42),25);cam('Camera 29 - kippenhok',(3.95,16.05,1.55),(1.10,14.70,.48),24)
if V5 and os.environ.get('VARIANT') in ('3','4'):cam('Camera 25 - buitenkraan',(3.25,12.70,1.50),(4.98,12.30,.30),19);cam('Camera 26 - vanaf de bank',(2.15,9.12,1.20),(3.15,17.0,.50),17);cam('Camera 27 - keuken en steenwand',(4.55,12.45,1.72),(.75,10.75,.85),18)
if V5 and os.environ.get('VARIANT')=='2':cam('Camera 25 - buitenkraan',(3.25,12.70,1.50),(4.98,12.30,.30),19)
if V6:cam('Camera 20 - vanaf het appartement, 7e laag',(-99.4,17.0,19.6),(5.0,18.3,.4),190);cam('Camera 21 - terras naar de straat',*(((10.05,15.35,1.28),(1.0,15.75,1.50),19) if V7 else ((8.75,15.15,1.22),(1.0,15.55,1.75),19)));cam('Camera 22 - moestuin',(7.0,17.7,1.65),(10.3,20.9,.55),22)
if V5:cam('Camera 19 - vanaf de straat',(-4.6,3.4,1.7),(1.1,10.2,1.25),24)
if V4:cam('Camera 18 - vanuit de woonkamer',(8.35,9.35,1.55),(7.55,16.0,.95),19)
if V4:cam('Camera 16 - hangmat',(5.1,18.9,1.6),(1.3,17.9,.25),21);cam('Camera 17 - poort naar de oprit',(6.9,19.6,1.65),(8.0,23.8,.85),22)
if V3:_v3=V5 and os.environ.get('VARIANT') in ('3','4');cam('Camera 14 - onder de overkapping',*(((3.35,15.55,1.62),(2.72,9.0,1.02),19) if _v3 else ((3.15,14.15,1.55),(3.75,9.6,1.12),18)));cam('Camera 15 - doorgang naar de voorkant',*(((1.27,12.62,1.62),(1.0,7.2,1.02),18) if _v3 else ((1.62,14.1,1.65),(1.62,8.0,1.05),20)))
cam('Camera 7 - schuur',(6.6,18.2,1.65),(9.0,23.3,1.25),28)
cam('Camera 4 - voortuin',(3.9,-4.9,4.3),(5.15,2.1,.55),21) if VT else cam('Camera 4 - langs het huis',(1.7,3.4,1.7),(5.4,20,1.0),20)
cam('Camera 32 - voorgevel',(-3.4,-8.3,2.6),(6.9,2.3,4.3),19)
if VT:cam('Camera 33 - groene container',(1.05,3.35,1.72),(2.35,6.5,.62),24);cam('Camera 30 - containers',(7.35,-1.55,1.72),(9.95,1.55,.72),24);cam('Camera 31 - van de overkapping naar voren',(1.02,6.62,1.72),(2.25,1.5,.62),18)
ct=cam('Camera 5 - bovenaanzicht',(PW/2,PL/2,60),(PW/2,PL/2,0),50);ct.data.type='ORTHO';ct.data.ortho_scale=30;ct.rotation_euler=(0,0,0)
sc.camera=c1
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=128;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=4;cy.transparent_max_bounces=12;cy.caustics_reflective=False;cy.caustics_refractive=False
sc.render.resolution_x=2000;sc.render.resolution_y=1126;sc.render.use_persistent_data=True
sc.view_settings.exposure=.6;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.name for l in sc.view_settings.bl_rna.properties['look'].enum_items] else 'None'
if ONTW:
    sc.name='Dag';w2=w.copy();w2.name='Schemering';bpy.context.window.scene=sc;bpy.ops.scene.new(type='LINK_COPY');s2=bpy.context.window.scene;s2.name='Avond';s2.world=w2;s2.use_fake_user=True;bpy.context.window.scene=sc
    print('SCENES',[x.name for x in bpy.data.scenes],s2 is sc)
    n2=w2.node_tree;m2=next(n for n in n2.nodes if n.type=='MIX');m2.inputs[7].default_value=(.62,.66,1.0,1);next(n for n in n2.nodes if n.type=='TEX_ENVIRONMENT').image=img(A+'/sky_avond.hdr');next(n for n in n2.nodes if n.type=='BACKGROUND').inputs[1].default_value=.17
    s2.collection.children.unlink(cols['Daglicht']);sc.collection.children.unlink(cols['Avondlicht']);s2.view_settings.exposure=1.7
    for sc_ in (sc,s2):sc_.camera=next(o for o in bpy.data.objects if o.name.startswith('Camera 10'))
if V5:
    sc['avond']=0.;s2['avond']=1.
    for n_ in ('LED','Lampglas')+(('App raam aan',) if V6 else ()):          # lampen branden alleen in de avondscene
        m=M[n_];m.name=n_+' avond';i_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'];m['emit']=float(i_.default_value)
        d_=i_.driver_add('default_value').driver;d_.type='SCRIPTED';x_=d_.variables.new();x_.name='av';x_.type='CONTEXT_PROP';x_.targets[0].context_property='ACTIVE_SCENE';x_.targets[0].data_path='["avond"]';d_.expression='av*%g'%m['emit']
bpy.context.preferences.filepaths.save_version=0   # geen reservekopieen
if os.environ.get('PACK'):
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
else:bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=False)
print('klaar',len(bpy.data.objects),'objecten')
