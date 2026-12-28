import numpy as np
def R(yaw,pitch,roll):
    # camera looks toward -Y world; right = -X
    f=np.array([np.sin(yaw)*np.cos(pitch),-np.cos(yaw)*np.cos(pitch),np.sin(pitch)])
    r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f)
    c,s=np.cos(roll),np.sin(roll)
    return np.array([c*r+s*u,-s*r+c*u,f])
def proj(p,P):
    f,cx,cy,cz,yaw,pi,ro=p[:7]
    v=(np.atleast_2d(P)-[cx,cy,cz])@R(yaw,pi,ro).T
    return np.c_[1000+f*v[:,0]/v[:,2],563-f*v[:,1]/v[:,2]]
def unproj(p,uv,axis,val):
    f,cx,cy,cz,yaw,pi,ro=p[:7]
    d=np.array([(uv[0]-1000)/f,-(uv[1]-563)/f,1.])@R(yaw,pi,ro)
    c=np.array([cx,cy,cz]);t=(val-c[axis])/d[axis];return c+t*d
# f,cx,cy,cz,yaw,pitch,roll
CAM=[901.6879896516781, 4.291999591260891, 25.61479733223116, 1.910418424687884, 0.13835138851009054, -0.11934070309536594, -0.01676964847871146]
