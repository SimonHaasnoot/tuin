"""Blender -> compacte GLB voor three.js.  gebruik: web_export.py in.blend uit.glb meta.json"""
import bpy,sys,json,struct,base64,math,numpy as np
from collections import defaultdict,deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
SRC,OUT,META=sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.data.scenes.get('Dag') or bpy.context.scene
bpy.context.window.scene=sc;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
GROUND={'Tuin gras':'W gras','Gazon':'W gazon','Grind':'W grind','Groendak':'W sedum','Tuin buren gras':'W veld','Voortuinen buren':'W veld','Berm':'W veld','Grasveld':'W veld','Grasstrook weg':'W veld'}
GS={'W gras':2.0,'W gazon':1.6,'W grind':1.0,'W sedum':1.2,'W veld':2.4}
LEAF={}      # materiaal -> (c1,c2)
UVX={}       # materiaal -> 2x2 uv-matrix
MATS={}
for m in bpy.data.materials:
    N=m.node_tree.nodes if m.node_tree else []
    at=[n for n in N if n.type=='ATTRIBUTE' and n.attribute_name=='tint'];mx=[n for n in N if n.type=='MIX' and n.data_type=='RGBA' and n.blend_type=='MIX']
    mp=next((n for n in N if n.type=='MAPPING'),None);p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    d={}
    if at and mx:LEAF[m.name]=(np.array(mx[0].inputs[6].default_value[:3]),np.array(mx[0].inputs[7].default_value[:3]));d['leaf']=1
    if m.name=='Flagstone':LEAF[m.name]=(np.array(mx[0].inputs[6].default_value[:3]),np.array(mx[0].inputs[7].default_value[:3]))
    if mp:
        s=mp.inputs['Scale'].default_value;r=mp.inputs['Rotation'].default_value[2];c,q=math.cos(r),math.sin(r);UVX[m.name]=np.array([[c*s[0],-q*s[1]],[q*s[0],c*s[1]]])
    for n in N:
        if n.type=='TEX_IMAGE' and n.image:
            f=n.image.name
            if f.endswith(('_col.jpg','_diff.jpg')):d['map']=f.rsplit('.',1)[0]
        if n.type=='MIX' and n.data_type=='RGBA' and n.blend_type=='MULTIPLY' and not n.inputs[7].is_linked and not at:
            t=list(n.inputs[7].default_value[:3]);d['tint']=[a*b for a,b in zip(d.get('tint',[1,1,1]),t)]
    if p:
        i=p.inputs;d['rough']=round(i['Roughness'].default_value,3);d['metal']=round(i['Metallic'].default_value,3)
        if 'map' not in d and not d.get('leaf'):d['color']=[round(x,4) for x in i['Base Color'].default_value[:3]]
        if i['Emission Strength'].default_value>0 and max(i['Emission Color'].default_value[:3])>0:d['emit']=[round(x*i['Emission Strength'].default_value,3) for x in i['Emission Color'].default_value[:3]]
    MATS[m.name]=d

def raw(o):
    """corner-arrays per materiaal: pos,nor,uv,col (nd, lokaal)"""
    big=[m for m in o.modifiers if m.type=='BEVEL' and m.width>=.015]
    if big:
        e=o.evaluated_get(dg);me=e.to_mesh()
    else:me=o.data
    me.calc_loop_triangles();n=len(me.loop_triangles)
    if not n:return None
    g=lambda c,a,k,t='f':(lambda b:(c.foreach_get(a,b),b)[1])(np.empty(len(c)*k,t)).reshape(-1,k)
    V=g(me.vertices,'co',3);LV=g(me.loops,'vertex_index',1,'i')[:,0];TL=g(me.loop_triangles,'loops',3,'i');TM=g(me.loop_triangles,'material_index',1,'i')[:,0]
    CN=g(me.corner_normals,'vector',3);UV=g(me.uv_layers[0].data,'uv',2) if me.uv_layers else np.zeros((len(LV),2),'f')
    ti=me.attributes.get('tint');T=None
    if ti and len(ti.data)==len(V):T=g(ti.data,'value',1)[:,0]
    e_=g(me.edges,'vertices',2,'i')
    names=[m.name if m else 'Wit' for m in me.materials] or ['Wit']
    return V,LV,TL,TM,CN,UV,T,e_,names
def islands(V,E):
    k,l=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),len(V))));o=np.argsort(l,kind='stable');return np.split(o,np.cumsum(np.bincount(l))[:-1])
def nrm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def leafcol(m,t):
    a,b=LEAF[m];t=np.clip(t,0,1)[:,None];return a*(1-t)+b*t
def plant(d,mesh):
    """vereenvoudigt blad/sprietjes per los onderdeel"""
    V,LV,TL,TM,CN,UV,T,E,names=d
    if T is None:T=np.full(len(V),.5)
    vm=np.zeros(len(V),int);vm[LV[TL].ravel()]=np.repeat(TM,3)
    P=defaultdict(list);U=defaultdict(list);C=defaultdict(list);NN=defaultdict(list);ctr=V.mean(0);ctr[2]=V[:,2].max()*.35;rad=max(np.ptp(V[:,0]),np.ptp(V[:,1]),1e-3)
    groups=defaultdict(list)
    for isl in islands(V,E):groups[(names[vm[isl[0]]],len(isl))].append(isl)
    for (m,k),L in groups.items():
        I=np.array(L);X=V[I];c=X.mean(1,keepdims=True);tt=T[I].mean(1)
        if m in('Takken',):
            if mesh.startswith('Klimop'):continue
            if k==8:q=X[:,[0,2,6,4]]
            else:q=X[:,[0,1,3,2]] if k==4 else None
            if q is None:continue
            tri=q[:,[0,1,2,0,2,3]];col=None
        elif m=='Boomschors':
            tri=None
        elif k in(14,8) and m in('Siergras','Festuca','Lavendelblad','Gras','Gazon','Sedum'):
            a=(0,1,6,7,12,13) if k==14 else (0,1,4,5,6,7);w=(X[:,a[1]]-X[:,a[0]])*.25;A,B,M1,M2=X[:,a[0]]-w,X[:,a[1]]+w,X[:,a[2]],X[:,a[3]];w2=(M2-M1)*.2;M1=M1-w2;M2=M2+w2;tip=(X[:,a[4]]+X[:,a[5]])/2
            tri=np.stack([A,B,M2,A,M2,M1,M1,M2,tip],1)
        elif m=='Klimop':
            dn=X[:,6]-X[:,0];sd=(X[:,4]-X[:,8])
            K=lambda l,w:X[:,0]+dn*l+sd*w
            tri=np.stack([K(-.08,-.56),K(-.08,.56),K(1.06,.56),K(-.08,-.56),K(1.06,.56),K(1.06,-.56)],1);uvs=np.tile(np.array([[.002,0],[.002,1],[1,1],[.002,0],[1,1],[1,0]],float),(len(I),1))
        elif k>=22 or k<=4:tri=None
        else:
            # ruitvormig gevouwen blad: uitersten langs twee hoofdassen
            Y=X-c;cov=np.einsum('nij,nik->njk',Y,Y);w,ev=np.linalg.eigh(cov);a1=np.einsum('nij,nj->ni',Y,ev[:,:,2]);a2=np.einsum('nij,nj->ni',Y,ev[:,:,1]);r=np.arange(len(I))
            p0,p1=X[r,a1.argmin(1)],X[r,a1.argmax(1)];q0,q1=X[r,a2.argmin(1)],X[r,a2.argmax(1)];cc=(q0+q1)/2;wf=1.35;q0=cc+(q0-cc)*wf;q1=cc+(q1-cc)*wf
            tri=np.stack([p0,q0,p1,p0,p1,q1],1)
            if m in('Lavendelbloem','Bloem roze'):   # kruisje zodat aren vol blijven
                q2=c[:,0]+np.cross(ev[:,:,2],(q1-q0)*.5);q3=2*c[:,0]-q2;tri=np.concatenate([tri,np.stack([p0,q2,p1,p0,p1,q3],1)],1)
        if tri is None:
            idx=np.isin(LV[TL[:,0]],I.ravel());t=TL[idx];tri=V[LV[t]].reshape(1,-1,3);n=CN[t].reshape(-1,3);col=T[LV[t]].ravel()
            if m in LEAF:n=nrm(n*.5+np.array([0,0,.6]))
        else:
            f=tri.reshape(len(tri),-1,3,3);fn=nrm(np.cross(f[:,:,1]-f[:,:,0],f[:,:,2]-f[:,:,0]));fn=np.where(fn[...,2:]<0,-fn,fn)
            if mesh.startswith('Klimop'):
                fl=np.where((fn[...,0:1]*0+1)>0,1,1);out=nrm(fn+np.array([0,0,.35]))
            else:out=nrm(fn*.55+nrm(tri.reshape(len(tri),-1,3,3).mean(2)-ctr)*.6+np.array([0,0,.35]))
            n=np.repeat(out[:,:,None],3,2).reshape(-1,3);col=np.repeat(tt,tri.shape[1])
        p=tri.reshape(-1,3)
        if m in LEAF:
            cl=leafcol(m,col);h=np.clip((p[:,2]-V[:,2].min())/max(np.ptp(V[:,2]),1e-3),0,1);dd=np.linalg.norm((p-ctr)[:,:2],axis=1)/rad*2
            occ=1 if mesh.startswith('Klimop') else np.clip(.42+.75*np.maximum(h,dd*.6),.4,1.08)   # donkerder in de kern
            cl=cl*(occ[:,None] if not np.isscalar(occ) else 1)
        else:cl=np.ones((len(p),3))
        P[m].append(p);NN[m].append(n);C[m].append(cl);U[m].append(uvs if m=='Klimop' and k==13 else np.zeros((len(p),2)))
    return {m:(np.concatenate(P[m]),np.concatenate(NN[m]),np.concatenate(U[m]),np.concatenate(C[m])) for m in P}
def roof(d):
    """dakpannen: van 27 naar 8 punten per pan"""
    V,LV,TL,TM,CN,UV,T,E,names=d;I=[i for i in islands(V,E) if len(i)==27]
    if len(I)*27<len(V)*.8:return None
    X=V[np.array(I)];k=[0,2,4,8];tr=[]
    for a,b in zip(k,k[1:]):
        A,B,Cc,D=X[:,9+a],X[:,9+b],X[:,18+b],X[:,18+a];tr+=[A,B,Cc,A,Cc,D]
    t=np.stack(tr,1).reshape(-1,3,3);n=nrm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]));n=np.where(n[:,2:]<0,-n,n)
    # winding naar boven
    f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]<0;t[f]=t[f][:,::-1];p=t.reshape(-1,3);return {names[0]:(p,np.repeat(n,3,0),p[:,:2]*0,np.ones((len(p),3)))}
def solid(d,name):
    V,LV,TL,TM,CN,UV,T,E,names=d;out={};isl=None
    for mi in np.unique(TM):
        m=names[min(mi,len(names)-1)];t=TL[TM==mi].ravel();p=V[LV[t]];n=CN[t];uv=UV[t];col=np.ones((len(p),3))
        if name in GROUND:m2=GROUND[name];uv=p[:,:2]/GS[m2];m=m2
        elif m in UVX:uv=uv@UVX[m].T
        if m=='Flagstone':
            lab=np.zeros(len(V),int)
            for i,q in enumerate(islands(V,E)):lab[q]=i
            r=np.random.default_rng(3).random(lab.max()+1);col=leafcol(m,r[lab[LV[t]]])
        elif m in LEAF:col=leafcol(m,T[LV[t]] if T is not None else np.full(len(p),.5))
        if m in out:out[m]=tuple(np.concatenate(z) for z in zip(out[m],(p,n,uv,col)))
        else:out[m]=(p,n,uv,col)
    return out

vis=[o for o in bpy.context.view_layer.objects if o.type in('MESH','CURVE') and not o.hide_render and o.visible_get()]
by=defaultdict(list)
for o in vis:by[(o.data.name,o.type,tuple(m.name for m in o.modifiers if m.type!='NODES'))].append(o)
PC={'Beplanting','Gaashek en haag'}
static=defaultdict(list);inst=[];trees=[];solids=[]
YUP=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def conv(o):
    if o.type=='CURVE' and 'gaas' in o.name:
        e=o.evaluated_get(dg);me=e.to_mesh();v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);a,b=v.min(0),v.max(0);h=0 if np.ptp(v[:,0])>np.ptp(v[:,1]) else 1;c=(a+b)/2
        q=[c.copy() for _ in range(4)]
        for r,(x,z) in zip(q,((a[h],a[2]),(b[h],a[2]),(b[h],b[2]),(a[h],b[2]))):r[h]=x;r[2]=z
        i=[0,1,2,0,2,3];p=np.array(q)[i].astype(float);n=np.zeros((6,3));n[:,1-h]=1;MATS['W gaas']={'rough':.5};return {'W gaas':(p,n,p[:,[h,2]]/.055+.001,np.ones((6,3)))}
    if o.type=='CURVE':
        e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e);q=bpy.data.objects.new('tmp',me);d=raw(q);return solid(d,o.name) if d else None
    d=raw(o)
    if d is None:return None
    nm=o.data.name
    if any(n in LEAF and n!='Flagstone' for n in d[8]) and o.name not in GROUND:return plant(d,nm)
    if o.name.startswith('Dak'):
        r=roof(d)
        if r:return r
    return solid(d,o.name)
for key,obs in by.items():
    if key[0].startswith('Boom ver'):
        i=int(key[0].split()[2])
        for o in obs:
            t=o.matrix_world.translation;trees.append([i,round(t.x,1),round(t.z,2),round(-t.y,1),round(o.matrix_world.to_scale().z,2)])
        continue
    parts=conv(obs[0])
    if not parts:continue
    nt=sum(len(p[0]) for p in parts.values())//3;leafy=any(m in LEAF and m!='Flagstone' for m in parts)
    if len(obs)>=2 and (leafy or nt*len(obs)>3000):inst.append((key[0],parts,[np.array(o.matrix_world) for o in obs]))
    else:
        for o in obs:
            M_=np.array(o.matrix_world);R=M_[:3,:3];Ni=np.linalg.inv(R).T;fl=np.linalg.det(R)<0
            for m,(p,n,uv,c) in parts.items():
                q=p@R.T+M_[:3,3];nn=nrm(n@Ni.T)
                if fl:q=q.reshape(-1,3,3)[:,::-1].reshape(-1,3);nn=nn.reshape(-1,3,3)[:,::-1].reshape(-1,3);uv=uv.reshape(-1,3,2)[:,::-1].reshape(-1,2);c=c.reshape(-1,3,3)[:,::-1].reshape(-1,3)
                static[m].append((q,nn,uv,c))
    for o in obs:
        if not leafy and 'Poort' not in o.name and 'poort' not in o.name:solids.append((o,parts))

# ---------- GLB schrijven
J=dict(asset=dict(version='2.0',generator='tuin web_export'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[],extensionsUsed=['EXT_mesh_gpu_instancing']);BIN=bytearray();mid={}
def acc(a,typ,ct,target=None,norm=False,mm=False):
    b=a.tobytes()
    while len(BIN)%4:BIN.append(0)
    bv=dict(buffer=0,byteOffset=len(BIN),byteLength=len(b))
    if target:bv['target']=target
    J['bufferViews'].append(bv);BIN.extend(b);x=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=typ)
    if norm:x['normalized']=True
    if mm:x['min']=a.min(0).tolist();x['max']=a.max(0).tolist()
    J['accessors'].append(x);return len(J['accessors'])-1
def prim(m,p,n,uv,c):
    if m not in mid:mid[m]=len(J['materials']);J['materials'].append(dict(name=m,doubleSided=True))
    p=(p@YUP.T).astype('f4');n=nrm(n@YUP.T).astype('f4');uv=uv.astype('f4').copy();uv[:,1]=1-uv[:,1] if uv.any() else uv[:,1]
    cols=[np.round(p*2000).astype('i4'),np.round(n*60).astype('i4')];hasuv=bool(uv.any());hc=m in LEAF
    if hasuv:cols.append(np.round(uv*4000).astype('i4'))
    if hc:c8=(np.clip(c,0,1)*255).round().astype('u1');cols.append(c8.astype('i4'))
    k=np.ascontiguousarray(np.concatenate(cols,1));_,fi,inv=np.unique(k.view([('',k.dtype)]*k.shape[1]).ravel(),return_index=True,return_inverse=True);inv=inv.ravel().reshape(-1,3)
    inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]
    at=dict(POSITION=acc(p[fi],'VEC3',5126,34962,mm=True),NORMAL=acc(n[fi],'VEC3',5126,34962))
    if hasuv:at['TEXCOORD_0']=acc(uv[fi],'VEC2',5126,34962)
    if hc:at['COLOR_0']=acc(np.concatenate([c8[fi],np.full((len(fi),1),255,'u1')],1),'VEC4',5121,34962,True)
    return dict(attributes=at,indices=acc(inv.ravel().astype('u4'),'SCALAR',5125,34963),material=mid[m]),len(inv)
st=ut=0;rep=[]
for m,L in static.items():
    pr,n=prim(m,*[np.concatenate(z) for z in zip(*L)]);st+=n;J['meshes'].append(dict(name='S '+m,primitives=[pr]));J['nodes'].append(dict(name='S '+m,mesh=len(J['meshes'])-1));rep.append((n,m))
from mathutils import Matrix
Cc=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
for name,parts,Ms in inst:
    ps=[prim(m,*a) for m,a in parts.items()];n=sum(x[1] for x in ps);ut+=n;st+=n*len(Ms);rep.append((n*len(Ms),name,n,len(Ms)))
    T_,Q_,S_=[],[],[]
    for M_ in Ms:
        t,q,s=(Cc@Matrix(M_)@Cc.inverted()).decompose();T_.append(t);Q_.append((q.x,q.y,q.z,q.w));S_.append(s)
    J['meshes'].append(dict(name='I '+name,primitives=[x[0] for x in ps]))
    J['nodes'].append(dict(name='I '+name,mesh=len(J['meshes'])-1,extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=dict(TRANSLATION=acc(np.array(T_,'f4'),'VEC3',5126),ROTATION=acc(np.array(Q_,'f4'),'VEC4',5126),SCALE=acc(np.array(S_,'f4'),'VEC3',5126))))))
J['scenes'][0]['nodes']=list(range(len(J['nodes'])));
while len(BIN)%4:BIN.append(0)
J['buffers']=[dict(byteLength=len(BIN))];js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(OUT,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(BIN))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(BIN),b'BIN\0')+BIN)
rep.sort(key=lambda r:-r[0]);print('DRIEHOEKEN getekend',st,'meshes',len(J['meshes']),'MB',round(len(BIN)/1e6,1));print(rep[:22])

# ---------- loopkaart (0.1 m): hoogte in cm +100, 255 = geblokkeerd
vv=[];ff=[];soil=set();q=0
for o,parts in solids:
    M_=np.array(o.matrix_world)
    for m,(p,n,uv,c) in parts.items():
        P=p@M_[:3,:3].T+M_[:3,3]
        k=len(P)//3;T3=P.reshape(-1,3,3);keep=((T3[:,:,0].max(1)>-3)&(T3[:,:,0].min(1)<13)&(T3[:,:,1].max(1)>-3)&(T3[:,:,1].min(1)<31)&(T3[:,:,2].min(1)<2.2));T3=T3[keep]
        vv.append(T3.reshape(-1,3));a=np.arange(len(T3)*3).reshape(-1,3)+q
        if m=='Aarde':soil|=set(range(len(np.concatenate(ff)) if ff else 0,(len(np.concatenate(ff)) if ff else 0)+len(T3)))
        ff.append(a);q+=len(T3)*3
VV=np.concatenate(vv);FF=np.concatenate(ff);bv=BVHTree.FromPolygons([tuple(x) for x in VV.tolist()],[tuple(x) for x in FF.tolist()],all_triangles=True)
X0,Y0,NX,NY=-1.0,0.0,130,300;H=np.full((NY,NX),np.nan);B=np.zeros((NY,NX),bool)
for j in range(NY):
    for i in range(NX):
        x,y=X0+(i+.5)*.1,Y0+(j+.5)*.1;r=bv.ray_cast(Vector((x,y,2.0)),Vector((0,0,-1)),4)
        if r[0] is None:B[j,i]=True;continue
        h=r[0].z;H[j,i]=h
        if (r[2] in soil and not 6.6<y<6.9) or h>.42:   # strook onder de poort is begaanbaar
            B[j,i]=True;continue
        for dz in(.45,.95,1.5):
            f=bv.find_nearest(Vector((x,y,h+dz)),.2)
            if f[0] is not None:B[j,i]=True;break
G=np.where(B|np.isnan(H),255,np.clip(np.nan_to_num(H)*100+100,0,254)).astype('u1')
R=np.zeros_like(B);dq=deque()
for sx,sy in((5.5,18.9),(6.5,18.0),(4.0,25.5)):   # tuin en oprit
    i,j=int((sx-X0)/.1),int((sy-Y0)/.1)
    if G[j,i]!=255:dq.append((j,i));R[j,i]=True
while dq:
    j,i=dq.popleft()
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        u,v=j+a,i+b
        if 0<=u<NY and 0<=v<NX and not R[u,v] and G[u,v]!=255 and abs(int(G[u,v])-int(G[j,i]))<=32:R[u,v]=True;dq.append((u,v))
G[~R]=255;print('LOOPBAAR m2',round(R.sum()*.01,1),'y-bereik',np.where(R.any(1))[0][[0,-1]]*.1)
# ---------- licht en standpunten
cams=[]
for o in bpy.data.objects:
    if o.type=='CAMERA':
        l=o.matrix_world.translation;d=o.matrix_world.to_quaternion()@Vector((0,0,-1));cams.append(dict(name=o.name,pos=[round(l.x,3),round(l.z,3),round(-l.y,3)],dir=[round(d.x,4),round(d.z,4),round(-d.y,4)],lens=o.data.lens))
lights=[];av=bpy.data.scenes.get('Avond')
if av:
    bpy.context.window.scene=av;bpy.context.view_layer.update()
    for o in av.objects:
        if o.type=='LIGHT':
            l=o.matrix_world.translation;d=o.matrix_world.to_quaternion()@Vector((0,0,-1));L=o.data;lights.append(dict(name=o.name,type=L.type,e=round(L.energy,2),c=[round(x,3) for x in L.color],pos=[round(l.x,3),round(l.z,3),round(-l.y,3)],dir=[round(d.x,3),round(d.z,3),round(-d.y,3)],angle=round(L.spot_size,3) if L.type=='SPOT' else 0))
json.dump(dict(walk=dict(x0=X0,y0=Y0,nx=NX,ny=NY,cell=.1,data=base64.b64encode(G.tobytes()).decode()),cams=cams,lights=lights,trees=trees,mats={m:MATS.get(m,{}) for m in mid}),open(META,'w'),separators=(',',':'))
