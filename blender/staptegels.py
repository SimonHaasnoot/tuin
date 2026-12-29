# Vierkante staptegels in het grind (Ontwerp Nikki 3).  Legt tegels langs een looplijn: ze draaien mee met de bocht,
# houden overal een voeg over en blijven binnen het grind.  Wordt aangeroepen vanuit ontwerp_nikki_2.py met TEGELS=1.
def st_hoek(c,h,s):
    ux,uy=math.cos(h),math.sin(h);return [(c[0]+ux*a*s/2-uy*b*s/2,c[1]+uy*a*s/2+ux*b*s/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def st_afstand(A,B):
    """afstand tussen twee tegels; negatief als ze elkaar raken (scheidende as)"""
    best=-9
    for P in (A,B):
        for k in range(4):
            a,b=P[k],P[(k+1)%4];l=math.dist(a,b);n=((b[1]-a[1])/l,-(b[0]-a[0])/l)
            best=max(best,min(q[0]*n[0]+q[1]*n[1] for q in (B if P is A else A))-(a[0]*n[0]+a[1]*n[1]))
    return best
def st_leg(L,s,vrij,voeg,liggen,begin=0.,eind=None,marge=.05):
    """L looplijn, s maat, vrij(x,y) = hier mag een tegel liggen, liggen = tegels die er al zijn"""
    cum=[0]
    for a,b in zip(L,L[1:]):cum.append(cum[-1]+math.dist(a,b))
    T=cum[-1] if eind is None else eind
    def op(t):
        x=np.interp([t-.3,t,t+.3],cum,[p[0] for p in L]);y=np.interp([t-.3,t,t+.3],cum,[p[1] for p in L]);return (x[1],y[1]),math.atan2(y[2]-y[0],x[2]-x[0])
    uit=[];t=begin+s/2
    while t<=T-s/2+.001:
        c,h=op(t);goed=None
        for o in sorted(np.arange(-.30,.301,.02),key=abs):
            q=(c[0]-math.sin(h)*o,c[1]+math.cos(h)*o);R=dens(st_hoek(q,h,s+2*marge),.08)
            if vrij(np.array([p[0] for p in R]),np.array([p[1] for p in R])).all():goed=(q,h);break
        if goed and all(st_afstand(st_hoek(*goed,s),V)>=voeg-.001 for V in liggen):
            uit.append((*goed,s));liggen.append(st_hoek(*goed,s));t+=s
        t+=.01
    return uit
def st_mesh(naam,tegels,hoogte):
    mb=MB();rt=random.Random(5)
    for c,h,s in tegels:
        P=st_hoek(c,h,s);Q=st_hoek(c,h,s-.010);z=lambda p:hoogte(p[0],p[1]);u0,v0=rt.randrange(4)*.8,rt.randrange(4)*.8;e=.012
        uv=[(u0+e,v0+e),(u0+.8-e,v0+e),(u0+.8-e,v0+.8-e),(u0+e,v0+.8-e)]
        mb.poly([(*q,z(q)) for q in Q],'Terrastegel',uv)
        for k in range(4):
            j=(k+1)%4;w=[(u0+.3,v0+.3),(u0+.5,v0+.3),(u0+.5,v0+.35),(u0+.3,v0+.35)]
            mb.poly([(*P[k],z(P[k])-.005),(*P[j],z(P[j])-.005),(*Q[j],z(Q[j])),(*Q[k],z(Q[k]))],'Terrastegel',w)
            mb.poly([(*P[k],z(P[k])-.06),(*P[j],z(P[j])-.06),(*P[j],z(P[j])-.005),(*P[k],z(P[k])-.005)],'Terrastegel',w)
    return mb.obj(naam,OT)
def st_meld(n,T,liggen):
    d=[min(st_afstand(a,b) for j,b in enumerate(liggen) if j!=i) for i,a in enumerate(liggen)]
    print('STAPTEGELS',n,len(T),'maten',sorted({t[2] for t in T}),'voeg cm',round(min(d)*100,1),'-',round(max(d)*100,1),'m2',round(sum(t[2]**2 for t in T),1))
