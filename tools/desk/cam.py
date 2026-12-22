import numpy as np
from scipy.optimize import least_squares
W,H=1.90,.76; PX,PY=400.,1270.   # 画面中心
def mk(q):
    p,f,x,y,z=q; c,s=np.cos(p),np.sin(p); return dict(R=np.array([[1,0,0],[0,s,c],[0,-c,s]]),C=np.array([x,y,z]),f=f)  # 行: 右, 上, 朝后
def proj(K,P):
    q=(np.asarray(P,float)-K['C'])@K['R'].T; d=-q[...,2]; return np.stack([PX+K['f']*q[...,0]/d,PY-K['f']*q[...,1]/d,d],-1)
def unproj(K,x,y,h):
    v=np.stack([(np.asarray(x,float)-PX)/K['f'],(PY-np.asarray(y,float))/K['f'],-np.ones_like(np.asarray(x,float))],-1)@K['R']; return K['C']+v*((h-K['C'][2])/v[...,2])[...,None]
# 世界：X 右，Y 往屋里，Z 上；原点在桌子正中的地面
PITCH=np.radians(47.)
def desk(D,H): return np.array([[-W/2,-D/2,H],[W/2,-D/2,H],[-W/2,D/2,H],[W/2,D/2,H],[-W/2+.05,-D/2+.05,0],[W/2-.05,-D/2+.05,0]])
T=np.array([[173,1300],[588,1300],[201,1106],[570,1106],[193,1412],[569,1412]],float)
r=least_squares(lambda q:(proj(mk([PITCH,*q[:4]]),desk(q[4],q[5]))[:,:2]-T).ravel(),[1500,0,-5,5.5,1.25,.78],x_scale=[100,.1,1,1,.1,.1])
K=mk([PITCH,*r.x[:4]]); D,H=map(float,r.x[4:])
def U(x,y,h=0.): return unproj(K,x,y,h)
def P2(p): return proj(K,p)[...,:2]
def hz(p,y):
    "站在 p(x,y) 处、画面高度为 y 的点有多高"
    a,b=-1.,4.
    for _ in range(40):
        m=(a+b)/2; a,b=(m,b) if P2([p[0],p[1],m])[1]>y else (a,m)
    return (a+b)/2
def pxm(p): return K['f']/proj(K,p)[...,2]   # 该处每米多少像素
if __name__=='__main__': print('焦距',r.x[0].round(),'镜头',K['C'].round(2),'桌深',round(D,3),'桌高',round(H,3),'误差px',np.abs(r.fun).max().round(2),'每米像素',pxm([0,0,H]).round())
