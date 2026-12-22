import numpy as np
C=[]   # 每个面片：一张规则网格，正好对应贴图里的一个矩形
def rot(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]); X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Z@Y@X
def T(x=0,y=0,z=0,**r): m=np.eye(4); m[:3,:3]=rot(**r); m[:3,3]=(x,y,z); return m
I=np.eye(4)
def xf(M,P): return np.asarray(P)@M[:3,:3].T+M[:3,3]
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def put(P,N,mat,obj,M=I,**k):
    P=xf(M,P); N=nrm(np.asarray(N)@M[:3,:3].T); w=np.linalg.norm(np.diff(P,axis=1),axis=-1).sum(1).max(); h=np.linalg.norm(np.diff(P,axis=0),axis=-1).sum(0).max(); C.append(dict(P=P.astype(np.float64),N=N,mat=mat,obj=obj,w=w,h=h,**k)); return C[-1]
def normals(P,wrap=False):
    a=np.gradient(P,axis=1); b=np.gradient(P,axis=0)
    if wrap: a[:,0]=a[:,-1]=(P[:,1]-P[:,-2])/2
    n=np.cross(a,b); l=np.linalg.norm(n,axis=-1)
    for j in range(len(n)):   # 极点处借旁边一圈的方向
        if l[j].max()<1e-9: q=n[min(j+1,len(n)-1)] if j<len(n)/2 else n[j-1]; n[j]=nrm(nrm(q).mean(0))
    return nrm(n)
def grid(P,mat,obj,M=I,out=None,wrap=False,**k):
    "任意曲面；out 是大致的外法线方向，或 ('c',中心点)"
    P=np.asarray(P,float); N=normals(P,wrap)
    if out is not None:
        ref=P-np.asarray(out[1]) if isinstance(out[0],str) else np.asarray(out,float)
        if (N*ref).sum()<0: N=-N
    return put(P,N,mat,obj,M,**k)
def rbox(sx,sy,sz,r,mat,obj,M=I,seg=3,skip='',fn=None,n=1,**k):
    "圆角方块，中心在原点。fn 可以再把表面鼓起来（坐垫）"
    h=np.array([sx,sy,sz])/2; r=min(r,h.min()*.999); q=np.sin(np.linspace(0,np.pi/4,seg+1))*r*1.0
    def line(a):
        t=np.linspace(np.pi/4,0,seg+1); e=a-r+r*np.tan(t)*1.0; e=np.concatenate([[a],(a-r)+r*np.tan(np.linspace(np.pi/4,0,seg+1))[1:]]); mid=np.linspace(-(a-r),a-r,n+1)[1:-1]; return np.concatenate([-e,mid,e[::-1]])
    for name,(u,v,w,s) in dict(top=(0,1,2,1),bot=(0,1,2,-1),front=(0,2,1,-1),back=(0,2,1,1),left=(1,2,0,-1),right=(1,2,0,1)).items():
        if name in skip: continue
        A,B=np.meshgrid(line(h[u]),line(h[v])[::-1]); P=np.zeros(A.shape+(3,)); P[...,u]=A; P[...,v]=B; P[...,w]=s*h[w]; c=np.clip(P,-(h-r),h-r); N=nrm(P-c); P=c+N*r
        if fn: P=fn(P); N2=normals(P); N=N2 if (N2*N).sum()>0 else -N2
        put(P,N,mat,obj,M,**k)
def smooth(p,n):
    p=np.asarray(p,float)
    if n<=1 or len(p)<3: return p
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.arange(n)/n: a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def lathe(prof,mat,obj,M=I,seg=36,sm=1,**k):
    "车出来的东西：prof 是 (半径,高度)，从上到下"
    p=smooth(prof,sm); p[:,0]=np.maximum(p[:,0],0); a=np.linspace(-np.pi/2-np.pi,-np.pi/2+np.pi,seg+1); P=np.stack([p[:,:1]*np.cos(a),p[:,:1]*np.sin(a),np.repeat(p[:,1:],seg+1,1)],-1)
    t=np.gradient(p,axis=0); n=np.stack([-t[:,1],t[:,0]],-1); n=nrm(n)   # 从上往下走时外侧方向
    N=np.stack([n[:,:1]*np.cos(a),n[:,:1]*np.sin(a),np.repeat(n[:,1:],seg+1,1)],-1); return put(P,N,mat,obj,M,**k)
def tube(path,r,mat,obj,M=I,seg=10,sm=4,cap=True,**k):
    p=np.asarray(path,float); r=np.broadcast_to(np.asarray(r,float),(len(p),)); q=smooth(np.column_stack([p,r]),sm); p,r=q[:,:3],q[:,3]; t=nrm(np.gradient(p,axis=0)); u=nrm(np.cross(t[0],[0,0,1] if abs(t[0][2])<.9 else [1,0,0])); R=[]
    for i in range(len(p)): u=nrm(u-t[i]*(u@t[i])); R.append((u.copy(),np.cross(t[i],u)))
    a=np.linspace(0,2*np.pi,seg+1); D=np.array([np.outer(np.cos(a),x)+np.outer(np.sin(a),y) for x,y in R]); P=p[:,None]+D*r[:,None,None]
    if cap: P=np.concatenate([p[:1,None].repeat(seg+1,1),P,p[-1:,None].repeat(seg+1,1)]); D=np.concatenate([-t[:1,None].repeat(seg+1,1),D,t[-1:,None].repeat(seg+1,1)])
    return put(P,D,mat,obj,M,**k)
def ball(r,mat,obj,M=I,seg=40,rows=24,fn=None,**k):
    a=np.linspace(-1.5*np.pi,.5*np.pi,seg+1); b=np.linspace(np.pi/2,-np.pi/2,rows+1); N=np.stack([np.cos(b)[:,None]*np.cos(a),np.cos(b)[:,None]*np.sin(a),np.sin(b)[:,None]*np.ones(seg+1)],-1); P=N*r
    if fn: P=P*fn(N)[...,None]; N2=normals(P,True); N=N2 if (N2*N).sum()>0 else -N2
    return put(P,N,mat,obj,M,**k)
def quadgrid(q,nu,nv,z=None):
    "四角 左上 右上 右下 左下 之间铺网格"
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); q=np.asarray(q,float); P=((1-u)*(1-v))[...,None]*q[0]+(u*(1-v))[...,None]*q[1]+(u*v)[...,None]*q[2]+((1-u)*v)[...,None]*q[3]
    if z is not None: P[...,2]+=z(u,v)
    return P,u,v

def refine(c,m=.13):
    "大块的面加密，转回原图角度时不会错位"
    import cv2
    P=c['P']; h,w=P.shape[:2]; a=[np.interp(np.linspace(0,n-1,(n-1)*max(1,int(np.ceil(e/m)))+1),np.arange(n),np.arange(n)) for n,e in((w,np.linalg.norm(np.diff(P,axis=1),axis=-1).max()),(h,np.linalg.norm(np.diff(P,axis=0),axis=-1).max()))]
    if len(a[0])==w and len(a[1])==h: return c
    X,Y=np.meshgrid(*a); i=np.minimum(X.astype(int),w-2); j=np.minimum(Y.astype(int),h-2); fx,fy=(X-i)[...,None],(Y-j)[...,None]; f=lambda A:(A[j,i]*(1-fx)+A[j,i+1]*fx)*(1-fy)+(A[j+1,i]*(1-fx)+A[j+1,i+1]*fx)*fy
    o=dict(c); o['P']=f(P); o['N']=f(c['N']); o['u']=np.interp(a[0],np.arange(w),c['u']); o['v']=np.interp(a[1],np.arange(h),c['v'])
    if 'H' in c: o['H']=f(c['H'])
    return o
