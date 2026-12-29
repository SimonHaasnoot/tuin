# ================= GEVEL, HAAG EN DAK: voor alle versies gelijk, naar de verkooptekening
def _gevel():
    H,G=_HG                                            # namen van de collecties; sommige ontwerpen gebruiken H voor een hoogte
    st_=random.getstate();random.seed(505)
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
    haag((9.56,.10),(10.85,.10),smal,.38) if VT else haag((9.56,.13),(10.85,.13),brd,.52)
    for x in BV:
        if x+5.35<NX1:haag((x+.05,.13),(x+3.7,.13),brd,.52);haag((x+4.8,.13),(x+5.3,.13),brd,.52)
    kern.obj('Haag kern',G)
    # rode voordeur met een smal raampje, zoals op de tekening
    simple('Voordeur rood',(142,22,34),.4);mb=MB();a,b_=FD[0]+.075,FD[1]-.075;y0,y1=HY0+.150,HY0+.196;xa_,xb_=a+.31,a+.51;za_,zb_=1.22,2.02
    for q in ((a,xa_,.085,2.40),(xb_,b_,.085,2.40),(xa_,xb_,.085,za_),(xa_,xb_,zb_,2.40)):mb.box((q[0],y0,q[2]),(q[1],y1,q[3]),'Voordeur rood')
    mb.box((xa_,y0+.015,za_),(xb_,y0+.025,zb_),'Kozijn rubber')
    x=b_-.09;mb.box((x-.018,y0-.006,.95),(x+.018,y0,1.17),'Zink');mb.cyl((x,y0-.05,1.10),(x-.12,y0-.05,1.10),.010,'Zink',10);mb.cyl((x,y0-.05,1.10),(x,y0,1.10),.010,'Zink',10);mb.box((a+.36,y0-.004,1.02),(a+.62,y0,1.08),'Zink')
    mb.obj('Voordeur rood',H);mb=MB();mb.box((8.87,HY0-.11,3.07),(9.00,HY0,3.58),'Kozijn creme');mb.obj('Gevellamp voordeur',H,bevel=.006)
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
    # zonnepanelen en dakraam op het schuine dak aan de straatkant (plekken uit het perspectief van de tekening)
    q=math.sqrt(1+SL*SL);n_=Vector((-SL/q,0,1/q));dp=lambda s_,y,o:Vector((RX-s_/q,y,RZ-s_*SL/q))+n_*o
    def plaat(s0,s1,y0,y1,o0,o1,mt):
        A=[dp(s1,y0,o1),dp(s1,y1,o1),dp(s0,y1,o1),dp(s0,y0,o1)];B_=[dp(s1,y0,o0),dp(s1,y1,o0),dp(s0,y1,o0),dp(s0,y0,o0)];mb.poly(A[::-1],mt)
        for i in range(4):j=(i+1)%4;mb.poly([A[i],A[j],B_[j],B_[i]],mt)
    def paneel_(k,rij):y=2.42+k*1.07;s_=.26+rij*1.735;plaat(s_,s_+1.72,y,y+1.055,.09,.135,'Staal zwart');plaat(s_+.012,s_+1.708,y+.012,y+1.043,.10,.137,'Zonnepaneel')
    mb=MB();P_=[(k,0) for k in range(9)]+[(k,1) for k in range(9)]+[(k,2) for k in range(4)]+[(0,3),(3,3)]
    for k,rij in P_:paneel_(k,rij)
    mb.obj('Zonnepanelen eigen dak',H);mb=MB();a0,a1,y0,y1=6.02,7.36,4.28,5.24
    plaat(a0-.10,a1+.14,y0-.12,y1+.12,.03,.10,'Zink');plaat(a0,a1,y0,y1,.08,.17,'Staal zwart');plaat(a0+.08,a1-.08,y0+.07,y1-.07,.10,.172,'Glas boven');mb.obj('Dakraam eigen dak',H)
    random.setstate(st_)
_gevel()
