"""Blender -> compacte GLB voor three.js.  gebruik: web_export.py in.blend uit.glb meta.json"""
import time;T00=time.time()
STEEN=('Flagstone','Steenwand')   # kleur per losse steen
import os,time,bpy,sys,json,struct,base64,math,numpy as np
from collections import defaultdict,deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
SRC,OUT,META=sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.data.scenes.get('Dag') or bpy.context.scene
bpy.context.window.scene=sc;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
GROUND={'Tuin gras':'W gras','Gazon':'W gazon','Gazon hoog':'W gazon','Gazon naast pad':'W gazon','Split vuurplek':'W split','Grind':'W grind','Grind voor':'W grind','Groendak':'W sedum','Tuin buren gras':'W veld','Voortuinen buren':'W veld','Berm':'W veld','Grasveld':'W veld','Grasstrook weg':'W veld'}
GS={'W gras':2.0,'W gazon':1.6,'W grind':1.0,'W split':1.0,'W sedum':1.2,'W veld':2.4}
LEAF={}      # materiaal -> (c1,c2)
UVX={}       # materiaal -> 2x2 uv-matrix
MATS={}
for m in bpy.data.materials:
    N=m.node_tree.nodes if m.node_tree else []
    at=[n for n in N if n.type=='ATTRIBUTE' and n.attribute_name=='tint'];mx=[n for n in N if n.type=='MIX' and n.data_type=='RGBA' and n.blend_type=='MIX']
    mp=next((n for n in N if n.type=='MAPPING'),None);p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    d={}
    if at and mx:LEAF[m.name]=(np.array(mx[0].inputs[6].default_value[:3]),np.array(mx[0].inputs[7].default_value[:3]));d['leaf']=1
    if m.name in STEEN:LEAF[m.name]=(np.array(mx[0].inputs[6].default_value[:3]),np.array(mx[0].inputs[7].default_value[:3]))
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
    if 'emit' in m and p:d['emit']=[round(x*m['emit'],3) for x in p.inputs['Emission Color'].default_value[:3]];d['nacht']=1   # brandt alleen 's avonds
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
BLADTEX={'Boomblad','Struik','Haagblad','Haagblad strak','Haagblad rood','Hosta','Groente','Tomatenblad','Kruid grijs','Kruid donker'}
GROEN_=('Tomaatplant','Palmkoolplant','Snijbietplant','Slakrop','Aardbeiplant','Goudsbloemplant','Kersplant','Kruid ','Stokboon')   # stengels, vruchten en lange bladen blijven zoals ze zijn
def plant(d,mesh):
    """vereenvoudigt blad/sprietjes per los onderdeel"""
    V,LV,TL,TM,CN,UV,T,E,names=d
    if T is None:T=np.full(len(V),.5)
    vm=np.zeros(len(V),int);vm[LV[TL].ravel()]=np.repeat(TM,3)
    P=defaultdict(list);U=defaultdict(list);C=defaultdict(list);NN=defaultdict(list);ctr=V.mean(0);ctr[2]=V[:,2].max()*.35;rad=max(np.ptp(V[:,0]),np.ptp(V[:,1]),1e-3)
    groups=defaultdict(list)
    for isl in islands(V,E):groups[(names[vm[isl[0]]],len(isl))].append(isl)
    for (m,k),L in groups.items():
        uvs=None;I=np.array(L);X=V[I];c=X.mean(1,keepdims=True);tt=T[I].mean(1)
        if m in('Takken',):
            if mesh.startswith('Klimop'):continue
            if k==8:q=X[:,[0,2,6,4]]
            else:q=X[:,[0,1,3,2]] if k==4 else None
            if q is None:continue
            tri=q[:,[0,1,2,0,2,3]];col=None
        elif m=='Boomschors' or (mesh.startswith(GROEN_) and not (k==9 and m in BLADTEX)):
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
            if m in BLADTEX:
                e1,e2=ev[:,:,2],ev[:,:,1];l0,l1,w0,w1=[z[:,None] for z in(a1.min(1),a1.max(1),a2.min(1),a2.max(1))];K=lambda l,w:c[:,0]+e1*l+e2*w
                tri=np.stack([K(l0,w0),K(l1,w0),K(l1,w1),K(l0,w0),K(l1,w1),K(l0,w1)],1);uvs=np.tile(np.array([[.004,.004],[.996,.004],[.996,.996],[.004,.004],[.996,.996],[.004,.996]]),(len(I),1))
            else:tri=np.stack([p0,q0,p1,p0,p1,q1],1)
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
        P[m].append(p);NN[m].append(n);C[m].append(cl);U[m].append(uvs if uvs is not None else np.full((len(p),2),.5 if m in BLADTEX else 0.))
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
        if m in STEEN:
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
    if any(n in LEAF and n not in STEEN for n in d[8]) and o.name not in GROUND:return plant(d,nm)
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
    nt=sum(len(p[0]) for p in parts.values())//3;leafy=any(m in LEAF and m not in STEEN for m in parts)
    if len(obs)>=2 and leafy and 'Boomblad' not in parts:inst.append((key[0],parts,[np.array(o.matrix_world) for o in obs]))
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
def weld(m,p,n,uv,c):
    n=nrm(n);cols=[np.round(p*2000).astype('i4'),np.round(n*60).astype('i4'),np.round(uv*4000).astype('i4'),np.round(np.clip(c,0,1)*255).astype('i4')]
    k=np.ascontiguousarray(np.concatenate(cols,1));_,fi,inv=np.unique(k.view([('',k.dtype)]*k.shape[1]).ravel(),return_index=True,return_inverse=True);inv=inv.ravel().reshape(-1,3)
    inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]
    return p[fi],n[fi],uv[fi],c[fi],inv
FIJN={'Terrastegel beige 80x80':.17,'Flagstone':.3,'Steenvoeg':.15,'W gazon':.2,'W gras':.28,'W grind':.2,'W split':.2,'Baksteen':.33,'Klinkers waalformaat':.5}
def grens(q,f=.7):
    """gewenste lengte van een rand, afhankelijk van de plek"""
    x,y,z=q.T;dx=np.maximum(np.maximum(-.6-x,x-10.95),0);dy=np.maximum(np.maximum(5.5-y,y-24.2),0);d=np.hypot(dx,dy)+np.maximum(z-3.2,0)*.6
    return np.where(d<=0,f,np.where(d<2,np.maximum(f,.7),np.where(d<8,2.,8+d*1.5)))
def verdeel(p,n,uv,c,f=.7):
    A=np.concatenate([p,n,uv,c],1).reshape(-1,3,11);klaar=[]
    for _ in range(12):
        a,b,cc=A[:,0],A[:,1],A[:,2];L_=np.stack([np.linalg.norm(u[:,:3]-v[:,:3],axis=1)>grens((u[:,:3]+v[:,:3])/2,f) for u,v in((a,b),(b,cc),(cc,a))],1);k=L_.sum(1);klaar.append(A[k==0]);nieuw=[]
        if not (k>0).any():break
        for s_ in range(3):   # draai zodat de te splitsen rand vooraan staat
            o=[s_,(s_+1)%3,(s_+2)%3]
            if s_==0:
                q=A[k==3]
                if len(q):x,y,z=q[:,0],q[:,1],q[:,2];xy,yz,zx=(x+y)/2,(y+z)/2,(z+x)/2;nieuw+=[np.stack(t,1) for t in((x,xy,zx),(xy,y,yz),(zx,yz,z),(xy,yz,zx))]
            q=A[(k==1)&L_[:,s_]][:,o]
            if len(q):x,y,z=q[:,0],q[:,1],q[:,2];xy=(x+y)/2;nieuw+=[np.stack((x,xy,z),1),np.stack((xy,y,z),1)]
            q=A[(k==2)&~L_[:,(s_+2)%3]][:,o]
            if len(q):x,y,z=q[:,0],q[:,1],q[:,2];xy,yz=(x+y)/2,(y+z)/2;nieuw+=[np.stack((xy,y,yz),1),np.stack((x,xy,yz),1),np.stack((x,yz,z),1)]
        A=np.concatenate(nieuw)
    else:klaar.append(A)
    A=np.concatenate(klaar).reshape(-1,11);return A[:,:3],A[:,3:6],A[:,6:8],A[:,8:]
def zend(m,W,ex={}):
    p,n,uv,c,inv=W
    if m not in mid:mid[m]=len(J['materials']);J['materials'].append(dict(name=m,doubleSided=True))
    q=(p@YUP.T).astype('f4');at=dict(POSITION=acc(q,'VEC3',5126,34962,mm=True),NORMAL=acc(nrm(n@YUP.T).astype('f4'),'VEC3',5126,34962))
    if uv.any():u=uv.astype('f4').copy();u[:,1]=1-u[:,1];at['TEXCOORD_0']=acc(u,'VEC2',5126,34962)
    if m in LEAF:at['COLOR_0']=acc(np.concatenate([(np.clip(c,0,1)*255).round().astype('u1'),np.full((len(p),1),255,'u1')],1),'VEC4',5121,34962,True)
    for k,v in ex.items():at[k]=acc(v,'VEC4',5121,34962,True)
    return dict(attributes=at,indices=acc(inv.ravel().astype('u4'),'SCALAR',5125,34963),material=mid[m]),len(inv)
NOBAK={'W gaas','Vlam'};S=[]
for m,L in static.items():
    a=[np.concatenate(z) for z in zip(*L)]
    if (m not in LEAF or m in STEEN) and m not in NOBAK and not m.startswith(('Glas','Dakpan')):a=verdeel(*a,FIJN.get(m,.7))
    S.append((m,weld(m,*a)))
print(sorted([(len(w[4]),m) for m,w in S],reverse=True)[:14]);print('VAST driehoeken',sum(len(w[4]) for _,w in S),'punten',sum(len(w[0]) for _,w in S))
# meetpunten bij planten die vaker voorkomen: 5 kleine vlakjes (boven + 4 zijkanten) op tophoogte
pv,pf=[],[];slot=[]
for name,parts,Ms in inst:
    A=np.concatenate([a[0] for a in parts.values()]);h=A[:,2].max();mx_,my_=(A[:,0].min()+A[:,0].max())/2,(A[:,1].min()+A[:,1].max())/2;ctr=[(mx_,my_,h*.95)]
    if name.startswith('Klimop'):ctr=[(mx_,y_,h*f) for y_ in(.24,-.24) for f in(.3,.75)]
    for M_ in Ms:
        st0=len(pf)
        for q in ctr:
            c=M_[:3,:3]@np.array(q)+M_[:3,3];e=.012
            for ax,sg in((2,1),(0,1),(0,-1),(1,1),(1,-1)):
                nn=np.zeros(3);nn[ax]=sg;u=np.roll(np.abs(nn),1);w=np.cross(nn,u);b=len(pv);o=c+nn*.03;pv+=[o-u*e-w*e,o+u*e-w*e,o+u*e+w*e,o-u*e+w*e];pf.append((b,b+1,b+2,b+3))
        slot.append((st0,len(pf)))
def mt_(n,col=(.8,.8,.8,1)):
    q=bpy.data.materials.new(n)
    if q.node_tree is None:q.use_nodes=True
    next(x for x in q.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=col;return q
import zlib
CACHE=os.environ.get('CACHE') or '/tmp/claude-0/s/991619665882/scratchpad/exp/cache_'+os.path.basename(META)[:-5]+'.npz'
def hsh(K):   # 64-bits sleutel per rij
    r=np.random.default_rng(5).integers(1,2**63-1,K.shape[1],dtype=np.uint64)|np.uint64(1)
    with np.errstate(over='ignore'):h=(K.astype(np.int64).astype(np.uint64)*r).sum(1);h^=h>>np.uint64(29);return h*np.uint64(0x9E3779B97F4A7C15)
def bak():
    """licht per punt; alleen punten in de buurt van een wijziging worden opnieuw berekend, de rest komt uit de vorige keer"""
    from scipy.spatial import cKDTree
    tt=time.time();SPP=int(os.environ.get('SPP','16'));vs=[];fs=[];mi=[];ns=[];ms=[];mv=[];off=0;stuk=[]
    for m,(p,n,uv,c,inv) in S:
        if m in NOBAK:continue
        q=bpy.data.materials.get(m)
        if m.startswith('W ') or q is None:q=mt_('bak '+m,dict(grind=(.2,.2,.21,1),split=(.44,.36,.26,1),sedum=(.12,.13,.04,1)).get(m[2:],(.075,.14,.025,1)))
        if m=='Boomblad':   # blad is in het echt open (doorzichtige randen in de textuur) en laat licht door: anders blijft een kroon van onderaf donker
            q=bpy.data.materials.new('bak Boomblad')
            if q.node_tree is None:q.use_nodes=True
            N,L=q.node_tree.nodes,q.node_tree.links;N.clear();o_=N.new('ShaderNodeOutputMaterial');d=N.new('ShaderNodeBsdfDiffuse');t=N.new('ShaderNodeBsdfTranslucent');tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');y=N.new('ShaderNodeMixShader')
            for z in(d,t):z.inputs[0].default_value=(.25,.4,.12,1)
            x.inputs[0].default_value=.5;y.inputs[0].default_value=.55
            for a_,b_ in((d.outputs[0],x.inputs[1]),(t.outputs[0],x.inputs[2]),(x.outputs[0],y.inputs[1]),(tr.outputs[0],y.inputs[2]),(y.outputs[0],o_.inputs[0])):L.new(a_,b_)
        ms.append(q);vs.append(p);fs.append(inv+off);ns.append(n);mi.append(np.full(len(inv),len(ms)-1));mv.append(np.full(len(p),zlib.crc32((m+('2' if m=='Boomblad' else '')).encode())));stuk.append((m,off,len(p)));off+=len(p)
    V=np.concatenate(vs);F=np.concatenate(fs);N_=np.concatenate(ns);MI=np.concatenate(mi);n0=len(V)
    H=hsh(np.concatenate([np.round(V*500),np.round(N_*20),np.concatenate(mv)[:,None]],1))
    SC=np.array([M_[:3,3]+M_[:3,2]*.2 for _,_,Ms in inst for M_ in Ms]).reshape(-1,3);SH=hsh(np.array([[zlib.crc32(n.encode()),*np.round(M_[:3,:4]*200).ravel()] for n,_,Ms in inst for M_ in Ms]).reshape(-1,13))
    dag=bpy.data.scenes.get('Dag') or sc;av=bpy.data.scenes.get('Avond');zon=bpy.data.objects['Zon'];L_=[o for o in bpy.data.objects if o.type=='LIGHT' and o is not zon]
    LC=np.array([o.matrix_world.translation for o in L_]).reshape(-1,3);LH=hsh(np.array([[zlib.crc32(o.data.type.encode()),*[round(x*200) for r_ in o.matrix_world for x in r_],*[round(x*500) for x in o.data.color],round(o.data.energy*50)] for o in L_]).reshape(-1,21))
    G_=str([[round(x,3) for r_ in zon.matrix_world for x in r_],round(zon.data.energy,3),sorted(m.name for m in ms)[:0],bool(av)])
    vuil=np.ones(n0,bool);vs_=np.ones(len(SH),bool);W={k:np.zeros((n0,3)) for k in('_DAG','_AVOND')};Z={k:np.zeros((len(SH),3)) for k in W}
    if os.path.exists(CACHE) and not os.environ.get('VOL'):
        c=np.load(CACHE,allow_pickle=False)
        if str(c['G'])==G_ and int(c['SPP'])>=SPP:
            o_=np.argsort(c['H']);hs=c['H'][o_];ix=np.minimum(np.searchsorted(hs,H),len(hs)-1);zelf=hs[ix]==H;src_=o_[ix]
            so=np.argsort(c['SH']) if len(c['SH']) else np.zeros(0,int);zs=np.zeros(len(SH),bool)
            if len(so) and len(SH):sh=c['SH'][so];sx=np.minimum(np.searchsorted(sh,SH),len(sh)-1);zs=sh[sx]==SH;ss_=so[sx]
            vuil=~zelf;vs_=~zs
            for P_,R_a in ((np.concatenate([V[~zelf],c['V'][~np.isin(c['H'],H)]]),.9),(np.concatenate([SC[~zs],c['SC'][~np.isin(c['SH'],SH)]]),.45),(np.concatenate([LC[~np.isin(LH,c['LH'])],c['LC'][~np.isin(c['LH'],LH)]]),3.)):
                if len(P_):
                    t=cKDTree(P_);vuil|=np.isfinite(t.query(V,distance_upper_bound=R_a,workers=4)[0])
                    if len(SC):vs_|=np.isfinite(t.query(SC,distance_upper_bound=R_a,workers=4)[0])
            for k in W:
                W[k][zelf]=c[k][src_[zelf]]
                if zs.any():Z[k][zs]=c['Z'+k][ss_[zs]]
    print('LICHT opnieuw',int(vuil.sum()),'van',n0,'punten en',int(vs_.sum()),'van',len(SH),'planten; voorbereiding',round(time.time()-tt,1),flush=True)
    if vuil.any() or vs_.any():
        fv=vuil[F].any(1);SL=[slot[i] for i in np.flatnonzero(vs_)]
        def mesh(naam,F_,M_i,extra=None):
            u,inv=np.unique(F_,return_inverse=True);P=V[u];Q=inv.reshape(-1,3);no=N_[F_.ravel()];mi_=M_i;mats=list(ms)
            if extra is not None and len(extra):
                q=np.concatenate([np.array(pf)[a:b] for a,b in extra]);e=np.array(pv)[q.ravel()].reshape(-1,3);k=np.arange(len(q))[:,None]*4+len(P);T=np.concatenate([k+[0,1,2],k+[0,2,3]],1).reshape(-1,3);d=e.reshape(-1,4,3);nn=np.cross(d[:,1]-d[:,0],d[:,2]-d[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]
                P=np.concatenate([P,e]);Q=np.concatenate([Q,T]);no=np.concatenate([no,np.repeat(nn,6,0)]);mi_=np.concatenate([mi_,np.full(len(T),len(mats))]);mats.append(mt_('meet'))
            me=bpy.data.meshes.new(naam);me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype('f4').ravel());me.loops.add(Q.size);me.loops.foreach_set('vertex_index',Q.ravel().astype('i4'));me.polygons.add(len(Q));me.polygons.foreach_set('loop_start',np.arange(0,Q.size,3,dtype='i4'))
            for q in mats:me.materials.append(q)
            me.polygons.foreach_set('material_index',mi_.astype('i4'));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool));me.normals_split_custom_set(no.tolist());me.uv_layers.new(name='UVMap');me.color_attributes.new('B','FLOAT_COLOR','CORNER');return bpy.data.objects.new(naam,me),u,len(F_)
        o,u,nf=mesh('bak',F[fv],MI[fv],SL);obs=[o]
        if (~fv).any():obs.append(mesh('rest',F[~fv],MI[~fv])[0])
        namen={n for n,_,_ in inst}          # originelen die in het vaste deel zitten verbergen
        for x in bpy.data.objects:
            if x.type in('MESH','CURVE') and x.data and x.data.name not in namen:x.hide_render=True
        for x in obs:x.hide_render=False
        lus=F[fv].ravel()
        def doe(sn,passes,spp):
            c=sn.cycles;c.samples=spp;c.use_adaptive_sampling=False;c.max_bounces=4;c.diffuse_bounces=4
            for x in list(bpy.context.selected_objects):x.select_set(False)
            o.select_set(True);bpy.context.view_layer.objects.active=o;a=o.data.color_attributes['B'];o.data.color_attributes.active_color=a;_t=time.time()
            bpy.ops.object.bake(type='DIFFUSE',pass_filter=passes,target='VERTEX_COLORS',use_clear=True);b=np.empty(len(a.data)*4,'f');o.data.color_attributes['B'].data.foreach_get('color',b);print('  bak',spp,round(time.time()-_t,1),flush=True);return b.reshape(-1,4)[:,:3].astype('f8')
        res={};bg=next(n for n in dag.world.node_tree.nodes if n.type=='BACKGROUND');sterk=bg.inputs[1].default_value
        bpy.context.window.scene=dag
        for x in obs:dag.collection.objects.link(x)
        bpy.context.view_layer.update()
        zon.hide_render=True;a=doe(dag,{'DIRECT','INDIRECT'},SPP);zon.hide_render=False;bg.inputs[1].default_value=0;b=doe(dag,{'INDIRECT'},SPP);bg.inputs[1].default_value=sterk;res['_DAG']=a+b
        if av:
            bpy.context.window.scene=av
            for x in obs:av.collection.objects.link(x)
        else:                                 # versies zonder tuinverlichting: alleen licht uit het huis
            av=dag;n=av.world.node_tree.nodes;next(x for x in n if x.type=='TEX_ENVIRONMENT').image=bpy.data.images.load('/tmp/claude-0/s/991619665882/scratchpad/assets/sky_avond.hdr');next(x for x in n if x.type=='MIX').inputs[7].default_value=(.62,.66,1,1);bg.inputs[1].default_value=.17;zon.hide_render=True
            with bpy.data.libraries.load('/home/user/tuin/tuin_ontwerp_v2.blend') as (src,dst):dst.objects=[n for n in src.objects if n.split('.')[0] in('Woonkamer','Slaapkamer','Wandlamp')]
            for x in dst.objects:av.collection.objects.link(x)
        bpy.context.view_layer.update();res['_AVOND']=doe(av,{'DIRECT','INDIRECT'},int(SPP*1.6))
        ij=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);ij=ij[(N_[ij[:,0]]*N_[ij[:,1]]).sum(1)>.9];ij=np.concatenate([ij,ij[:,::-1]]);ij=ij[vuil[ij[:,0]]];cnt=np.bincount(ij[:,0],minlength=n0);t=np.bincount(lus,minlength=n0)
        for k,a in res.items():
            w=W[k]
            for d_ in range(3):w[vuil,d_]=(np.bincount(lus,a[:nf*3,d_],n0)/np.maximum(t,1))[vuil]
            for _ in range(2):   # ruis gladstrijken tussen buurpunten
                g=np.stack([np.bincount(ij[:,0],w[ij[:,1],d_],n0) for d_ in range(3)],1)/np.maximum(cnt,1)[:,None];r_=vuil&(cnt>0);w[r_]=w[r_]*.5+g[r_]*.5
            f=a[nf*3:].reshape(-1,6,3).mean(1);q=0
            for i,(s0,s1) in zip(np.flatnonzero(vs_),SL):g=f[q:q+s1-s0].reshape(-1,5,3);q+=s1-s0;Z[k][i]=g[:,0].mean(0)*.5+g[:,1:].mean((0,1))*.5
    np.savez(CACHE,H=H,V=V.astype('f4'),SH=SH,SC=SC,LH=LH,LC=LC,G=G_,SPP=SPP,**{k:W[k].astype('f4') for k in W},**{'Z'+k:Z[k].astype('f4') for k in Z})
    st_={m:slice(o0,o0+n_) for m,o0,n_ in stuk}
    if 'Steenvoeg' in st_ and 'Steenwand' in st_:      # voegpunten liggen deels onder een steen en zouden zwart worden: licht van de steen ernaast nemen
        a_,b_=st_['Steenwand'],st_['Steenvoeg'];nw=N_[a_].mean(0);nw/=np.linalg.norm(nw);da=V[a_]@nw;dv=(V[b_]@nw).max();bron=np.flatnonzero((da>dv+.006)&(N_[a_]@nw>.8))+a_.start
        doel=np.concatenate([np.arange(b_.start,b_.stop),np.flatnonzero(da<dv+.004)+a_.start]);_,ix=cKDTree(V[bron]).query(V[doel],k=8)
        for k in W:W[k]=W[k].copy();W[k][doel]=W[k][bron[ix]].mean(1)*.82
    enc=lambda v:np.concatenate([(np.sqrt(np.clip(v/2.0,0,1))*255).round().astype('u1'),np.full((len(v),1),255,'u1')],1);out={}
    for k in W:
        for m,o0,n_ in stuk:out.setdefault(m,{})[k]=enc(W[k][o0:o0+n_]*(2.6 if m=='Boomblad' and k=='_AVOND' else 1))   # doorschijnend blad: gelijkgetrokken met de Blender-render
    return out,({k:enc(Z[k])[:,:3] for k in Z} if len(SH) else {})
t0=time.time();print('TIJD lezen',round(t0-T00,1));BAK,PR=bak();print('BAKKEN s',round(time.time()-t0,1))
st=0;rep=[];INST=[]
from mathutils import Matrix
Cc=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
for m,W in S:
    pr,n=zend(m,W,BAK.get(m,{}));st+=n;J['meshes'].append(dict(name='S '+m,primitives=[pr]));J['nodes'].append(dict(name='S '+m,mesh=len(J['meshes'])-1));rep.append((n,m))
q=0
for name,parts,Ms in inst:
    ps=[zend(m,weld(m,*a)) for m,a in parts.items()];n=sum(x[1] for x in ps);st+=n*len(Ms);rep.append((n*len(Ms),name,n,len(Ms)));T_,Q_,S_=[],[],[]
    for M_ in Ms:
        t,qq,s_=(Cc@Matrix(M_)@Cc.inverted()).decompose();T_.append(t);Q_.append((qq.x,qq.y,qq.z,qq.w));S_.append(s_)
    J['meshes'].append(dict(name='I '+name,primitives=[x[0] for x in ps]))
    J['nodes'].append(dict(name='I%d'%len(INST),mesh=len(J['meshes'])-1,extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=dict(TRANSLATION=acc(np.array(T_,'f4'),'VEC3',5126),ROTATION=acc(np.array(Q_,'f4'),'VEC4',5126),SCALE=acc(np.array(S_,'f4'),'VEC3',5126))))))
    INST.append({k:base64.b64encode(PR[k][q:q+len(Ms)].tobytes()).decode() for k in PR});q+=len(Ms)
J['scenes'][0]['nodes']=list(range(len(J['nodes'])));
while len(BIN)%4:BIN.append(0)
J['buffers']=[dict(byteLength=len(BIN))];js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(OUT,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(BIN))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(BIN),b'BIN\0')+BIN)
rep.sort(key=lambda r:-r[0]);print('DRIEHOEKEN getekend',st,'meshes',len(J['meshes']),'MB',round(len(BIN)/1e6,1));print(rep[:22])

print('TIJD glb',round(time.time()-T00,1))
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
BINNEN='Binnenwanden' in bpy.data.objects   # dan kun je door de schuifpui naar binnen lopen
X0,Y0,NX,NY=-1.0,0.0,130,300;H=np.full((NY,NX),np.nan);B=np.zeros((NY,NX),bool)
for j in range(NY):
    for i in range(NX):
        x,y=X0+(i+.5)*.1,Y0+(j+.5)*.1
        if BINNEN and 7.3<x<8.8 and 12.7<y<13.2:H[j,i]=.015;continue
        r=bv.ray_cast(Vector((x,y,2.0)),Vector((0,0,-1)),4)
        if r[0] is None:B[j,i]=True;continue
        h=r[0].z;H[j,i]=h
        if (r[2] in soil and not 6.6<y<6.9) or h>.42:   # strook onder de poort is begaanbaar
            B[j,i]=True;continue
        for dz in(.50,.95,1.5):   # tot 30 cm hoog kun je opstappen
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
GL=os.path.join(os.path.dirname(CACHE),'gloed_'+os.path.basename(META));GL=dict(gloed=json.load(open(GL))) if os.path.exists(GL) else {}   # smalle lichtstroken: te fijn voor licht per punt
json.dump(dict(**GL,walk=dict(x0=X0,y0=Y0,nx=NX,ny=NY,cell=.1,data=base64.b64encode(G.tobytes()).decode()),cams=cams,inst=INST,trees=trees,mats={m:MATS.get(m,{}) for m in mid}),open(META,'w'),separators=(',',':'))

print('TIJD klaar',round(time.time()-T00,1))
