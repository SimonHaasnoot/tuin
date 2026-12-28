import numpy as np
from scipy.optimize import least_squares
W,H=1659,2212
def R(yaw,p,r):   # kijkt naar +X; rechts = -Y
    f=np.array([np.cos(yaw)*np.cos(p),np.sin(yaw)*np.cos(p),np.sin(p)]);a=np.cross(f,[0,0,1.]);a/=np.linalg.norm(a);u=np.cross(a,f)
    c,s=np.cos(r),np.sin(r);return np.array([c*a+s*u,-s*a+c*u,f])
def proj(q,P):
    v=(np.atleast_2d(P)-q[1:4])@R(*q[4:7]).T;return np.c_[W/2+q[0]*v[:,0]/v[:,2],H/2-q[0]*v[:,1]/v[:,2]]
def un(q,uv,ax,val):
    d=np.array([(uv[0]-W/2)/q[0],-(uv[1]-H/2)/q[0],1.])@R(*q[4:7]);return q[1:4]+d*(val-q[1+ax])/d[ax]
def run(fixY):
    def res(q):
        yL,H2,s=q[7:10]
        P=[(8.51,yL,0),(8.51,23.31,0),(.25,23.82,H2),(.25+s,23.82,H2),(.25+2*s,23.82,H2)];uv=[(785,1047),(1243,1050),(1435,603),(1238,745),(1175,790)]
        w=np.array([1,1,1,1,.3])
        e=((proj(q,P)-uv)*w[:,None]).ravel()
        a=un(q,(1108,1060),2,0)[1]-un(q,(1270,2150),2,0)[1] # opsluitband evenwijdig aan X
        v=un(q,(785,1047),0,8.51)[1]-un(q,(780,700),0,8.51)[1]
        b=un(q,(1108,1060),2,0)[1]-23.95
        return np.r_[e,a*60,v*60,b*40,(q[0]-1534)*.05,(H2-1.85)*60,(s-3.0)*20,(q[7]-27.3)*(200 if fixY else 0),(q[3]-1.6)*15]
    best=min((least_squares(res,[1534,x,25.5,1.6,0,-.05,0,27.3,1.85,3.],loss='soft_l1',x_scale=[100,1,1,1,.1,.1,.1,1,1,1]) for x in(-5,-3)),key=lambda s:s.cost)
    q=best.x;print(round(best.cost,1),dict(zip('f x y z yaw pitch roll yL H s'.split(),q.round(2))))
    print(' schuur laag/hoog',un(q,(790,676),0,8.51).round(2),un(q,(1243,620),0,8.51).round(2),'dakrand',un(q,(775,675),0,8.51).round(2),un(q,(1273,607),0,8.51).round(2))
    print(' poort top/voet',un(q,(690,765),0,8.7).round(2),un(q,(690,1010),0,8.7).round(2),' klinkervoorrand',un(q,(400,2100),2,0).round(2),'steen',(un(q,(415,1857),2,0)-un(q,(300,1845),2,0)).round(3),(un(q,(1000,1500),2,0)-un(q,(1000,1600),2,0)).round(3))
    return q
if __name__=='__main__':
    q=run(False);print([float(x) for x in q[:7]])
    for uv in ((390,325),(200,0),(335,325),(305,765),(365,800)):print(uv,un(q,uv,1,30.6).round(2))
