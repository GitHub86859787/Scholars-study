"""藏品室：原图是正对后墙的规整透视，所以直接按这个镜头把每件东西立起来。"""
import numpy as np, cv2, sys, json, time, os
from geo import *; import geo
from brush import *; import brush
sys.path.insert(0,'../room'); import relief as RL
rd=RL.rd; SH=(887,1774); FX,PX,PY,CZ,CD=1100.,860.,330.,2.,7.
def proj(P): P=np.asarray(P,float); d=np.maximum(P[...,1]+CD,.4); return np.stack([PX+FX*P[...,0]/d,PY-FX*(P[...,2]-CZ)/d],-1)
def G(x,y,Y): x,y,Y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(Y,float)); d=Y+CD; return np.stack([(x-PX)*d/FX,Y,CZ-(y-PY)*d/FX],-1)
S0=lambda y:max(0.,y)
def quad(q,nu,nv): H=cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32(q)); g=np.stack(np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)),-1); return cv2.perspectiveTransform(g.reshape(1,-1,2),H.astype(float))[0].reshape(nv+1,nu+1,2)
def bil(q,nu,nv): q=np.asarray(q,float); u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); u,v=u[...,None],v[...,None]; return (1-u)*(1-v)*q[0]+u*(1-v)*q[1]+u*v*q[2]+(1-u)*v*q[3]
def F(W,A,src,mat,out,H=None,nu=2,nv=2,obj=None,**k):
    "一个四边形面：W 四角的真实位置，A 四角在原图里的位置（None=原图没画）"
    c=grid(bil(W,nu,nv),mat,obj or src,out=out,**k); c['src']=src
    if A is None: c['raw']=1
    else: c['A']=quad(A,nu,nv)
    c['H']=c['A'] if H is None and A is not None else bil(H,nu,nv); return c
def R(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def box(src,r,Yf,Yb,mat='wood',top=None,left=None,right=None,z=None,front=True,skip='',**k):
    "正面朝外的方块；top/left/right 给出原图里那一面的四角，没给就补画，并在原图角度时收成一条线"
    x0,y0,x1,y1=r; a=G(x0,y0,Yf); b=G(x1,y1,Yf); X0,Z1,X1,Z0=a[0],a[2],b[0],max(0,b[2]) if z is None else z; q=lambda x,y,w:(x,y,w); E=R(*r)
    if front: F([q(X0,Yf,Z1),q(X1,Yf,Z1),q(X1,Yf,Z0),q(X0,Yf,Z0)],E,src,mat,(0,-1,0),wall=k.get('wall'),**{**dict(nu=3,nv=3),**{i:j for i,j in k.items() if i!='wall'}})
    for n,W,A,e,o in(('t',[q(X0,Yb,Z1),q(X1,Yb,Z1),q(X1,Yf,Z1),q(X0,Yf,Z1)],top,[E[0],E[1],E[1],E[0]],(0,0,1)),('l',[q(X0,Yb,Z1),q(X0,Yf,Z1),q(X0,Yf,Z0),q(X0,Yb,Z0)],left,[E[0],E[0],E[3],E[3]],(-1,0,0)),('r',[q(X1,Yf,Z1),q(X1,Yb,Z1),q(X1,Yb,Z0),q(X1,Yf,Z0)],right,[E[1],E[1],E[2],E[2]],(1,0,0)),('b',[q(X0,Yf,Z0),q(X1,Yf,Z0),q(X1,Yb,Z0),q(X0,Yb,Z0)],None,[E[3],E[2],E[2],E[3]],(0,0,-1))):
        if n not in skip: F(W,A,src,mat,o,H=None if A is not None else e,**k)
    return X0,X1,Z0,Z1
def recess(src,r,Yf,Yb,back,floor=None,mat='wood',**k):
    "柜子里的一格：back 是里面那块板在原图里的范围"
    x0,y0,x1,y1=r; a,b=G(x0,y0,Yf),G(x1,y1,Yf); X0,X1,Z1,Z0=a[0],b[0],a[2],b[2]; E,B=R(*r),R(*back); w=[(X0,Z1),(X1,Z1),(X1,Z0),(X0,Z0)]; F([(x,Yb,z) for x,z in w],B,src,mat,(0,-1,0),nu=4,nv=3,**k)
    for i,o in enumerate([(0,0,-1),(-1,0,0),(0,0,1),(1,0,0)]): j=(i+1)%4; F([(w[i][0],Yf,w[i][1]),(w[j][0],Yf,w[j][1]),(w[j][0],Yb,w[j][1]),(w[i][0],Yb,w[i][1])],[E[i],E[j],B[j],B[i]],src,mat,o,nu=4,**k)
def ALP(n): return L[n][...,3].astype(np.float32)/255
HI={};H4={}
def hi4(n):
    "只重描、没加细节的四倍画：(颜色, 透明度, 范围)"
    if n not in H4:
        a=cv2.imread(f'hires/{n}.webp',-1); al=a[...,3] if a.shape[2]==4 else np.full(a.shape[:2],255,np.uint8); H4[n]=(a[...,2::-1].copy(),al,BOX[n])
        if n=='warfare' and os.path.exists('rich/w2.webp'):   # 步兵的新头盔和长矛也算进轮廓
            q=cv2.imread('rich/w2.webp')[...,::-1].astype(np.float32); x0,y0,x1,y1=json.load(open('rich/w2.json'))['box']; q=cv2.resize(q,((x1-x0)*4,(y1-y0)*4),interpolation=cv2.INTER_AREA); d=np.abs(q-np.median(q[16:60,40:260].reshape(-1,3),0)).max(-1); X=(np.arange(q.shape[1])+.5)/4+x0; Y=(np.arange(q.shape[0])+.5)/4+y0; ok=((X>1274)&(X<1339))[None]&((Y<541))[:,None]; t=np.where(ok,np.clip((d-22)/16,0,1)*255,0).astype(np.uint8); b=BOX[n]; A_=al.copy(); v=A_[(y0-b[1])*4:(y1-b[1])*4,(x0-b[0])*4:(x1-b[0])*4]; v[:]=np.where(ok,t,v); H4[n]=(H4[n][0],A_,b)
    return H4[n]
def hi(n):
    "补过细节的画：(颜色, 透明度, 范围, 每个原图像素几个点)；没有就用重描的"
    if n in HI: return HI[n]
    sf='_bg' if n.endswith('_bg') else ''; a,al,b=hi4(n.removesuffix('_bg')); w,h=b[2]-b[0],b[3]-b[1]; f=f'rich/{n}.webp'
    if n.startswith('warfare') and os.path.exists(f'rich/w3{sf}.webp'):
        k=8; o=cv2.resize(a,(w*k,h*k),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        for i in range(1,6):
            q=cv2.imread(f'rich/w{i}{sf}.webp' if os.path.exists(f'rich/w{i}{sf}.webp') else f'rich/w{i}.webp')[...,::-1].astype(np.float32); x0,y0,x1,y1=json.load(open(f'rich/w{i}.json'))['box']; q=cv2.resize(q,((x1-x0)*k,(y1-y0)*k),interpolation=cv2.INTER_AREA); L0,L1=dict([(1,(0,1271)),(2,(1271,1343)),(3,(1343,1436)),(4,(1436,1526)),(5,(1526,9999))])[i]; X=(np.arange(q.shape[1])+.5)/k+x0; m=np.clip(np.minimum(X-L0,L1-X)/1.2+.5,0,1).astype(np.float32)[None,:,None]; Y=slice((y0-b[1])*k,(y1-b[1])*k); Z=slice((x0-b[0])*k,(x1-b[0])*k); o[Y,Z]=o[Y,Z]*(1-m)+q*m
        a=np.clip(o,0,255).astype(np.uint8)
    elif os.path.exists(f): a=cv2.imread(f)[...,::-1].copy()
    if n in('double_cabinet','long_display','work_table','corner_cabinet','test_tube_shelf','arch','top_lights') and os.path.exists(f):
        q=cv2.resize(hi4(n)[0],a.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype(np.float32); m=np.full(a.shape[:2],.5,np.float32); K_=a.shape[1]/w
        for z,x0,y0,x1,y1 in(('double_cabinet',1209,337,1607,450),('double_cabinet',1209,471,1607,574),('test_tube_shelf',455,323,571,360),('test_tube_shelf',455,370,571,409),('test_tube_shelf',455,419,571,459)):
            if z==n:   # 背板：压缩留下的方块抹平，再补一层细笔触
                sl=(slice(int((y0-b[1])*K_),int((y1-b[1])*K_)),slice(int((x0-b[0])*K_),int((x1-b[0])*K_))); o=q[sl]; t=np.clip(o,0,255); t=cv2.bilateralFilter(cv2.bilateralFilter(t,0,22,11),0,14,9); g=np.random.default_rng(7).normal(0,1,o.shape[:2]).astype(np.float32); g=sum(w_*(lambda z_:z_/z_.std())(cv2.GaussianBlur(g,(0,0),sigmaX=sx,sigmaY=sy)) for w_,sx,sy in((.05,9,3),(.045,2.4,1.2),(.03,26,18))); q[sl]=t*(1+g[...,None])
            if z==n: m[int((y0-b[1])*K_):int((y1-b[1])*K_),int((x0-b[0])*K_):int((x1-b[0])*K_)]=0
        m=cv2.GaussianBlur(m,(0,0),3)[...,None]; a=np.clip(a*m+q*(1-m),0,255).astype(np.uint8)
    k=a.shape[1]/w; al=cv2.resize(al,a.shape[1::-1],interpolation=cv2.INTER_CUBIC) if al.shape!=a.shape[:2] else al; HI[n]=(a,al,b,k); return HI[n]
def HM(n,mult=None):
    "高清轮廓；mult 是原图大小的附加遮罩"
    _,al,b=hi4(n); a=al.astype(np.float32)/255
    if mult is not None: a=a*np.clip((cv2.resize(mult[b[1]:b[3],b[0]:b[2]].astype(np.float32),a.shape[::-1],interpolation=cv2.INTER_CUBIC)-.5)*2+.5,0,1)
    return HR(a,b[0],b[1])
def crop4(m,x0,y0,x1,y1):
    if not isinstance(m,HR): return cv2.resize(m[y0:y1,x0:x1],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
    if m.k!=4: X,Y=np.meshgrid((np.arange((x1-x0)*4)+.5)/4+x0-.5,(np.arange((y1-y0)*4)+.5)/4+y0-.5); return samp(m,np.stack([X,Y],-1).reshape(-1,2),False).reshape(X.shape).astype(np.float32)
    h,w=m.a.shape; X,Y=np.arange(int((x0-m.x)*4),int((x1-m.x)*4)),np.arange(int((y0-m.y)*4),int((y1-m.y)*4)); o=m.a[np.clip(Y,0,h-1)][:,np.clip(X,0,w-1)].copy(); o[(Y<0)|(Y>=h)]=0; o[:,(X<0)|(X>=w)]=0; return o
def puff(src,bb,Y,Rp,mask=None,step=1.6,flat=0,back=True,mat='bone',dens=1.5,ground=None,**k):
    "按轮廓鼓起来的小摆件：前后两面，边缘收拢，侧面也有厚度。Y 可以随高度变化"
    x0,y0,x1,y1=bb; m=HM(src) if mask is None else mask; k4=4; p=crop4(m,x0,y0,x1,y1); b=np.pad((p>.5).astype(np.uint8),2); dt=cv2.distanceTransform(b,cv2.DIST_L2,5)[2:-2,2:-2]/k4; h=np.sqrt(np.clip(dt*(2*Rp-dt),0,None)); h=np.where(dt>Rp,Rp,h); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),k4*.7)*(dt>.4)
    nx,ny=max(6,int((x1-x0)/step)),max(6,int((y1-y0)/step)); X,Yp=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1)); hh=samp(h,np.stack([(X-x0)*k4-.5,(Yp-y0)*k4-.5],-1).reshape(-1,2).astype(np.float32)).reshape(X.shape); Yv=Y(X,Yp) if callable(Y) else np.full(X.shape,float(Y)); s=(Yv+CD)/FX; o=G(X,Yp,Yv); A=np.stack([X-.5,Yp-.5],-1); cut=lambda P,a:np.clip((samp(m,a,False)-.5)*5+.5,0,1)
    if ground is not None: o[...,2]+=ground-o[-1,:,2].min()
    for sg in((-1,1) if back else(-1,)):
        P=o.copy(); P[...,1]+=sg*hh*s; c=grid(P,mat,src,out=(0,sg,0),cut=cut,dens=dens,ink=0,**k); c['A']=A; c['H']=A; c['src']=src
def flatcut(src,bb,Y,mat='paper',n=(8,8),mask=None,bend=None,dens=1.6,both=False,**k):
    x0,y0,x1,y1=bb; m=HM(src) if mask is None else mask; X,Yp=np.meshgrid(np.linspace(x0,x1,n[0]+1),np.linspace(y0,y1,n[1]+1)); Yv=(Y(X,Yp) if callable(Y) else np.full(X.shape,float(Y)))
    for sg in((-1,1) if both else(-1,)): c=grid(G(X,Yp,Yv)+np.array([0,sg*.006*both,0]),mat,src,out=(0,sg,0),cut=lambda P,a:np.clip((samp(m,a,False)-.5)*4+.5,0,1),dens=dens,ink=0,**k); c['A']=c['H']=np.stack([X-.5,Yp-.5],-1); c['src']=src
def cutmask(src,rect,it=4):
    "把小人、恐龙这类主体从景片里勾出来（直接在高清画上勾）"
    x0,y0,x1,y1=rect; im,_,b=hi4(src); p=6; X0,Y0,X1,Y1=[int(v) for v in((x0-p-b[0])*4,(y0-p-b[1])*4,(x1+p-b[0])*4,(y1+p-b[1])*4)]; X0,Y0=max(X0,0),max(Y0,0); c=(np.clip((im[Y0:Y1,X0:X1]/255.)**.6,0,1)*255).astype(np.uint8); m=np.zeros(c.shape[:2],np.uint8); cv2.setRNGSeed(1); cv2.grabCut(c,m,((x0-b[0])*4-X0,(y0-b[1])*4-Y0,min((x1-x0)*4,c.shape[1]-1),min((y1-y0)*4,c.shape[0]-1)),np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_RECT); q=((m==1)|(m==3)).astype(np.uint8); e=np.ones((7,7),np.uint8); q=cv2.morphologyEx(cv2.morphologyEx(q,cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e); n,l,st,_=cv2.connectedComponentsWithStats(q); q=np.isin(l,[i for i in range(1,n) if st[i,4]>.06*q.size]) if n>1 else q; return HR(cv2.GaussianBlur(q.astype(np.float32),(0,0),1.8),b[0]+X0/4,b[1]+Y0/4)
def lat(src,cx,Y,pr,mat='brass',seg=26,**k):
    "车出来的圆件：pr 是原图里的 (半径px, 高度px)"
    s=(Y+CD)/FX; o=G(cx,0,Y); return lathe([(r*s,CZ-(y-PY)*s) for r,y in pr],mat,src,T(o[0],Y,0),seg=seg,**{**dict(sm=3,ink=0,dens=1.5,sym=[T(o[0],Y,0,rz=180)@T(-o[0],-Y,0)]),**k})
def limb(src,Y,pts,mat='brass',dz=0.,seg=18,sm=4,tilt=0.,wall=None,pre=None,flat=1.):
    "圆的部件：pts 是原图里的 (x,y,粗细px,前后px)。转到背面也有画"
    s=(Y+CD)/FX; p=[(q+(0,))[:4] if len(q)<4 else q for q in map(tuple,pts)]; o=np.array([G(x,y,Y)+[0,d*s,0] for x,y,_,d in p]); o[:,0]=(np.array([q[0] for q in p])-PX)*s; o[:,2]=CZ-(np.array([q[1] for q in p])-PY)*s; c=tube(o,[q[2]*s for q in p],mat,src,seg=seg,sm=sm if len(p)>2 else 1,ink=0); ym=np.interp(c['P'][...,0],np.sort(o[:,0]),o[np.argsort(o[:,0]),1]) if flat!=1 else 0; return skin(c,src,Y,dz,tilt,wall,flat,ym)
def skin(c,src,Y,dz=0.,tilt=0.,wall=None,flat=1.,ym=0):
    s=(Y+CD)/FX; P=c['P']; A=np.stack([PX+P[...,0]/s,PY-(P[...,2]-CZ)/s-tilt*(P[...,1]-Y)/s],-1); c['A']=A; c['H']=A.copy(); c['src']=src; c['ink']=0
    if flat!=1: P[...,1]=ym+(P[...,1]-ym)*flat
    P[...,2]+=dz
    if wall: c['wall']=wall
    return c
def turn(src,cx,Y,pr,mat='brass',dz=0.,tilt=0.,seg=36,sm=3,wall=None): c=lat(src,cx,Y,pr,mat,seg=seg,sm=sm,sym=[]); return skin(c,src,Y,dz,tilt,wall)
HR_=CZ+(PY-76)*CD/FX; XL,XR=(234-PX)*CD/FX,(1625-PX)*CD/FX; YF=-3.7
def mir_(d,a,b): t=np.mod(d-a,2*(b-a)); return a+np.where(t>b-a,2*(b-a)-t,t)
def plane(P,mat,out,src,wall,rng,**k):
    "大面：镜头外的部分用镜像接着画"
    c=grid(P,mat,'shell',out=out,wall=wall,**k); Q=P.copy(); Q[...,1]=mir_(P[...,1]+CD,*rng)-CD; A=proj(Q); A[...,0]=np.clip(A[...,0],3,1770); A[...,1]=np.clip(A[...,1],3,883); c['A']=A; c['H']=np.clip(proj(P),-3000,4000); c['src']=src; return c
def shell():
    X=np.linspace(XL,XR,41); Z=np.linspace(HR_,0,17); g=np.stack(np.meshgrid(X,[0.],Z,indexing='ij'),-1)[:,0].transpose(1,0,2); plane(g,'plaster',(0,-1,0),'wallb','back',(3,7)); Y=np.linspace(0,YF,23)
    g=np.stack(np.meshgrid(X,Y,[0.],indexing='ij'),-1)[...,0,:].transpose(1,0,2); plane(g,'floor',(0,0,1),'floorb',None,(4.0,6.6)); g=g.copy(); g[...,2]=HR_; plane(g,'wood',(0,0,-1),'ceilb','ceil',(5.45,6.95))
    # 横梁、墙顶线、踢脚线
    for y0,y1,Yf,dz in((78,93,-.20,.0),(93,110,-.12,0)): box('ceilb',(234,y0,1625,y1),Yf,0,wall='back',nu=12)
    for y0,y1 in((50,64),(23,38)):
        d=(HR_-.10-CZ)*FX/(PY-y1); z=HR_-.10; Yf=d-CD; x=lambda p:(p-PX)*d/FX; q0,q1=XL,XR; e=[proj(np.array([v,Yf,z])) for v in(q0,q1)]; a0,a1=max(e[0][0],4),min(e[1][0],1770); F([(q0,Yf,HR_),(q1,Yf,HR_),(q1,Yf,z),(q0,Yf,z)],[(a0,y0),(a1,y0),(a1,y1),(a0,y1)],'ceilb','wood',(0,-1,0),nu=12,wall='ceil'); F([(q0,Yf,z),(q1,Yf,z),(q1,Yf+.14,z),(q0,Yf+.14,z)],None,'bg','wood',(0,0,-1),H=[(a0,y1),(a1,y1),(a1,y1),(a0,y1)],wall='ceil'); F([(q0,Yf+.14,HR_),(q1,Yf+.14,HR_),(q1,Yf+.14,z),(q0,Yf+.14,z)],None,'bg','wood',(0,1,0),H=[(a0,y1),(a1,y1),(a1,y1),(a0,y1)],wall='ceil')
    for Y_ in(-2.1,-2.7,-3.3): box_w(XL,XR,Y_,Y_+.14,HR_-.10,HR_,'ceil')
    box('wallb',(234,621,1625,647),-.035,0,wall='back',nu=16)
    # 左右墙；左墙留出拱门
    for s,Xw,w in((1,XL,'left'),(-1,XR,'right')):
        Y=np.linspace(YF,0,29); g=np.stack(np.meshgrid([Xw],Y,np.linspace(HR_,0,17),indexing='ij'),-1)[0].transpose(1,0,2); c=plane(g,'plaster',(s,0,0),'wallb',w,(6.55,6.98) if s>0 else (5.95,6.9))
        c['H']=np.clip(proj(g),-3000,4000)
        if s>0: hole=[(float(y_),float(z_)) for y_,z_ in ARCH_IN]; hp=np.array(hole); c['cut']=lambda P,a:~inside(hp,P[:,1:])
        for z1,z0,t in((HR_-.015,HR_-.12,.20),(HR_-.12,HR_-.23,.12),(.17,0,.04)):
            YY=np.linspace(YF,0,15); spans=[(YF,0.)] if s<0 or z0>1 else [(YF,ARCH_Y0-.12),(ARCH_Y1+.16,0.)]
            for a,b in spans:
                y_=np.linspace(a,b,9); f=lambda x,z:np.stack([0*y_+x,y_,0*y_+z],-1)
                for l0,l1,o in((f(Xw+s*t,z1),f(Xw+s*t,z0),(s,0,0)),(f(Xw+s*t,z1),f(Xw,z1),(0,0,1)),(f(Xw+s*t,z0),f(Xw,z0),(0,0,-1))): plane(np.stack([l0,l1]),'wood',o,'bg',w,(5.0,6.95) if s>0 else (5.86,6.95))
def box_w(x0,x1,y0,y1,z0,z1,w):
    for q,o in(([(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)],(0,-1,0)),([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],(0,1,0)),([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,-1))): F(q,None,'ceilb','wood',o,H=np.clip(proj(np.array(q)),-3000,4000),wall=w,nu=10,nv=1,ink=0)
def inside(pl,q):
    o=np.zeros(len(q),bool); j=len(pl)-1
    for i in range(len(pl)): a,b=pl[i],pl[j]; k=((a[1]>q[:,1])!=(b[1]>q[:,1])); o^=k&(q[:,0]<(b[0]-a[0])*(q[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]); j=i
    return o
# ---------- 拱门 ----------
def onleft(p,dx=0.): p=np.float64(p); d=(XL+dx)*FX/(p[:,0]-PX); return np.stack([np.full(len(p),XL+dx),d-CD,CZ-(p[:,1]-PY)*d/FX],-1)
_far=[(157,683),(157,500),(157,300),(155,250),(147,205),(131,166),(112,141)]; _near=[(35,735),(35,500),(36,285),(44,240),(58,200),(80,164),(112,141)]
_fo=[(196,665),(196,500),(196,297),(193,262),(180,205),(150,147),(112,110)]; _no=[(12,765),(12,500),(13,290),(18,240),(36,180),(66,135),(112,110)]; _rv=[(125,683),(125,500),(126,300),(126,255),(120,212),(110,176),(97,151)]
AF_,AN_=onleft(_far),onleft(_near); AF_[0,2]=AN_[0,2]=0; ARCH_IN=np.concatenate([AF_[:,1:],AN_[::-1][1:,1:]]); ARCH_Y1,ARCH_Y0=AF_[0,1],AN_[0,1]
def arch():
    n='arch'; sm=lambda p:smooth(np.asarray(p,float),4); t=np.linspace(0,1,4)[:,None,None]; w='left'
    for i,o in((_far,_fo),(_near,_no)):
        I,O=sm(i),sm(o); wi,wo=sm(onleft(i,.07)),sm(onleft(o,.07)); wi[0,2]=wo[0,2]=0; A=I*(1-t)+O*t; c=grid(wi*(1-t)+wo*t,'wood',n,out=(1,0,0),wall=w); c['A']=c['H']=A
        for a,b in((wi,I),(wo,O)): q=b[None]*np.ones((2,1,1)); c=grid(np.stack([a,a-[.07,0,0]]),'wood',n,out=('c',(wi+wo).mean(0)/2),wall=w,raw=1); c['H']=q
    D_=.32; I=sm(_far); V=sm(_rv); wi=sm(AF_); wo=wi-[D_,0,0]; c=grid(wi*(1-t)+wo*t,'wood',n,out=(0,-1,-.2),wall=w); c['A']=c['H']=I*(1-t)+V*t; I=sm(_near); wi=sm(AN_); c=grid(np.stack([wi,wi-[D_,0,0]]),'wood',n,out=(0,1,-.2),wall=w,raw=1); c['H']=np.stack([I,I])
    # 门里的过道：昏暗的墙和地
    a=XL-D_; y0,y1=ARCH_Y0-1.2,ARCH_Y1+.5; q=[(a-1.1,y0,HR_),(a-1.1,y1,HR_),(a-1.1,y1,0),(a-1.1,y0,0)]; 
    def f(W,o,m,**k):
        c=F(W,None,'hall',m,o,H=np.clip(proj(np.array(W)),-3000,4000),nu=16,nv=16,wall=w); c.pop('raw'); c['H']=np.clip(proj(c['P']),-3000,4000); c['A']=c['H']
        if k.get('dim'): c['dim']=k['dim']
    f(q,(1,0,0),'plaster'); f([(a-1.1,y1,HR_),(a,y1,HR_),(a,y1,0),(a-1.1,y1,0)],(0,-1,0),'plaster',dim=None); f([(a-1.1,y0,0),(a-1.1,y1,0),(a+.33,y1,0),(a+.33,y0,0)],(0,0,1),'floor'); f([(a-1.1,y0,HR_),(a-1.1,y1,HR_),(a,y1,HR_),(a,y0,HR_)],(0,0,-1),'plaster',dim=.3)
    # 柱头与柱脚
    def cap(y,z0,z1,d,W,b): 
        y0_,y1_=y-W/2,y+W/2; X1=XL+d; e=.0
        for q,o in(([(X1,y0_,z1),(X1,y1_,z1),(X1,y1_,z0),(X1,y0_,z0)],(1,0,0)),([(XL-.3,y0_,z1),(X1,y0_,z1),(X1,y0_,z0),(XL-.3,y0_,z0)],(0,-1,0)),([(X1,y1_,z1),(XL,y1_,z1),(XL,y1_,z0),(X1,y1_,z0)],(0,1,0)),([(XL-.3,y0_,z1),(XL-.3,y1_,z1),(X1,y1_,z1),(X1,y0_,z1)],(0,0,1)),([(XL-.3,y0_,z0),(XL-.3,y1_,z0),(X1,y1_,z0),(X1,y0_,z0)],(0,0,-1))): 
            p0,p1,p2,q0,q1=b; hh={(1,0,0):[(p2,q0),(p1,q0),(p1,q1),(p2,q1)] if 0 else ([(p2,q0),(p1,q0),(p1,q1),(p2,q1)] if p2>150 else [(p1,q0),(p2,q0),(p2,q1),(p1,q1)]),(0,-1,0):[(p0,q0),(p1,q0),(p1,q1),(p0,q1)],(0,1,0):[(p2,q0)]*2+[(p2,q1)]*2,(0,0,1):[(p0,q0),(p2,q0),(p2,q0),(p0,q0)],(0,0,-1):[(p0,q1),(p2,q1),(p2,q1),(p0,q1)]}[o]
            if p2>150 and o==(1,0,0): hh=[(p1,q0),(p2,q0),(p2,q1),(p1,q1)]
            c=F(q,hh if o==(1,0,0) or (o==(0,-1,0) and p2>150) else None,n,'wood',o,H=hh,nu=3,nv=3,wall=w)
    yf=(AF_[1,1]+onleft([(196,500)])[0,1])/2; z=lambda y,Y:CZ-(y-PY)*(Y+CD)/FX; cap(yf,z(326,yf),z(300,yf),.13,.44,(118,157,204,298,326)); cap(yf,0,z(650,yf),.12,.42,(120,157,200,652,683)); yn=(AN_[1,1]+onleft([(12,500)])[0,1])/2; cap(yn,z(322,yn),z(290,yn),.13,.24,(7,8,38,290,322)); cap(yn,0,z(712,yn),.12,.22,(6,7,38,705,765))
def flag():
    n='flag'; Y=-.33; lat(n,267,Y,[(0,268),(1.5,272),(3.5,280),(1.5,287),(2.5,291),(7,299),(6,306),(3.5,311),(5.5,316),(5,322),(7,326),(4.5,331),(3.6,335),(3.6,480),(3.6,632),(6,636),(6,641),(4,645),(12,650),(20,655),(24,660),(29,665),(30,670),(0,671)],seg=30)
    s=(Y+CD)/FX; g=lambda x,y,dy=0:G(x,y,Y+dy); tube([g(232,365,-.03),g(311,365,-.03)],2*s,'brass',n,seg=10,sm=1,ink=0); [ball(3.6*s,'brass',n,T(*g(x,365,-.03)),seg=14,rows=10,ink=0) for x in(231,311)]
    for x in(236,305): tube([g(267,331,-.01),g(x,362,-.03)],.8*s,'brass',n,seg=6,sm=1,ink=0)
    m=ALP(n).copy(); im=L[n].astype(float); yy,xx=np.mgrid[0:SH[0],0:SH[1]]; cloth=cv2.morphologyEx(((im[...,0]>70)&(im[...,0]-im[...,2]<95)|(im[...,0]>75)&(yy<560)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m1=np.where((yy>=363)&(yy<606)&(xx>=238)&(xx<=304)&(cloth>0),1.,0).astype(np.float32); m1[366:560,240:303]=1; m1[555:606]=cv2.morphologyEx(m1[555:606],cv2.MORPH_CLOSE,np.ones((9,5),np.uint8)); m1=cv2.dilate(m1,np.ones((3,3))); m1[:363]=0; m=HM(n,m1)
    wv=lambda X,Yp:Y-.045-.018*np.sin((X-238)/66*9.4+Yp*.01)*np.clip((Yp-363)/90,0.15,1); flatcut(n,(237,363,305,606),wv,'cloth',(22,30),m,both=True)
def bell(src,cx,y0,k,Y,wall='back'):
    p=lambda r,y:(r*k,y0+(y-0)*k); c=lat(src,cx,Y,[p(0,0),p(2.4,1),p(3,4),p(2.4,8),p(4,12),p(9,16),p(12.5,24),p(14,32),p(17,37),p(16.6,39.5)],seg=28,wall=wall); lat(src,cx,Y,[p(16.6,39.5),p(12,32),p(6,24),p(0,20)],'lampglass',seg=22,glow=1,wall=wall); lat(src,cx,Y,[p(0,34),p(4,36),p(5,40),p(2.5,43),p(0,44)],'milk',seg=14,glow=1,wall=wall); s=(Y+CD)/FX; o=G(cx,y0+5*k,Y); tube([o,o+[0,-Y*.35,.02],o+[0,-Y*.75,-.02],o+[0,-Y,-.05]],1.5*k*s,'brass',src,seg=8,ink=0,wall=wall)
def table():
    n='work_table'; Yf=-.53; box(n,(313,537,566,556),Yf,-.03,top=[(370,508.5),(592,509),(566,537),(313,533)],right=[(566,537),(592,510),(591,535),(566,556)],nu=6); box(n,(322,556,560,568),Yf+.03,-.05,right=[(560,557),(583,538),(583,549),(560,568)],skip='t',nu=5)
    for x0,x1,rs in((322,387,[(387,568),(417,556),(417,628),(387,650)]),(510,561,[(561,568),(583,549),(583,628),(561,650)])):
        box(n,(x0,568,x1,651),Yf+.04,-.05,right=rs,skip='tb'); m=(x0+x1)/2
        for a,b in((573,606),(611,645)): box(n,(x0+16,a,x1-11,b),Yf+.025,Yf+.04,nu=1,nv=1); s=(Yf+CD)/FX; ball(3.4*s,'brass',n,T(*G(m+3,(a+b)/2-1,Yf+.02)),seg=12,rows=8,ink=0)
        box(n,(x0-4,650,x1+2,671),Yf,-.05,right=[(x1+2,652),(x1+30,628),(x1+30,640),(x1+2,671)],skip='b')
    m='microscope'; Y=-.36; gz=G(0,533,-.53)[2]; s_=(Y+CD)/FX; dz=G(0,515,-.36)[2]-(CZ-(531-PY)*s_)
    limb(m,Y,[(374.6,438.4,4.6),(375,439.4,6.4),(377,444.5,6.5),(377.3,445.4,5.6),(380.6,453,5.6),(381,453.8,7),(382.4,457,7.2),(382.8,458,6.6),(390.6,477.6,6.8),(391,478.4,8.2),(392.4,481.8,8.2),(393,483,6),(395,487,4.4),(396,490,3.4),(398.6,496.6,2.4),(399,498,1.6)],dz=dz,seg=26,sm=1)
    limb(m,Y,[(371.5,458.6,2.4,2),(374,466,2.6,3),(377,474,3,3),(378,483,4.6,2),(375,491,4.4,2),(376.4,500,4.4,2),(380,506,4.6,2),(383,513,4.4,2),(386,521,5,2)],dz=dz,flat=1.2)
    for a,b_ in((-13,-8),(8,13)): limb(m,Y,[(374,478,3.4,a),(374,478,5.6,a+.8),(374,478,5.6,b_-.8),(374,478,3.4,b_)],dz=dz,sm=1,seg=22); limb(m,Y,[(378.4,508,1.6,a*.62),(378.4,508,2.6,b_*.62)],dz=dz,sm=1,seg=16)
    limb(m,Y,[(374,478,2,-9),(374,478,2,9)],dz=dz,sm=1,seg=10); limb(m,Y,[(394,480,3.2),(400,480.4,3.6),(403.4,481.6,4.2),(405,482.4,3)],dz=dz); limb(m,Y,[(401,508,2.2),(405,508,3.8),(408,507,2)],dz=dz)
    for t0,t1 in((0,3.4),):
        q=[(388,503),(414,496.5),(413,503),(390,508.5)]; o=lambda i,h,d:np.array([(q[i][0]-PX)*s_,Y+d*s_,CZ-(q[i][1]+h-PY)*s_+dz]); w=[o(0,0,8),o(1,0,8),o(2,0,-8),o(3,0,-8)]; v=[p-[0,0,t1*s_] for p in w]; F(w,q,m,'brass',(0,0,1)); F([w[3],w[2],v[2],v[3]],[q[3],q[2],(413,506.4),(390,512)],m,'brass',(0,-1,0)); F([w[2],w[1],v[1],v[2]],[q[2],q[1],(414,500),(413,506.4)],m,'brass',(1,0,0)); F([w[0],w[3],v[3],v[0]],[q[0],q[3],(390,512),(388,507)],m,'brass',(-1,0,0)); F([v[0],v[1],v[2],v[3]],None,m,'brass',(0,0,-1),H=[(388,507),(414,500),(413,506),(390,512)])
    turn(m,392,Y,[(0,518.6),(20,518.8),(23.4,519.8),(24,521.5),(23.4,527),(24,529.5),(22.6,531),(0,531)],dz=dz,tilt=.13,seg=44,sm=1)
    for x in(448,489,530): turn(m,x,Y,[(15.6,515.4),(16.2,516),(16.2,524.6),(15.6,526.6),(0,526.8)],'glass',tilt=.2,sm=1,seg=40); turn(m,x,Y,[(15.6,515.6),(15.2,522.6),(0,523)],'glass',tilt=.2,sm=1,seg=40)
def wallshelf():
    n='test_tube_shelf'; Y=-.26; box(n,(433,304,598,321),Y-.05,0,nu=5,wall='back'); box(n,(440,321,453,460),Y,0,wall='back',skip='tb'); box(n,(573,321,594,460),Y,0,wall='back',skip='tb'); box(n,(436,460,598,473),Y-.04,0,nu=5,wall='back')
    for a,b,f in((321,361,356),(368,410,405),(417,460,454)): recess(n,(453,a,573,b),Y,-.02,(459,a+4,567,f),wall='back')
    for y0,y1 in((361,368),(410,417)): box(n,(453,y0,573,y1),Y,-.02,wall='back',nu=4,skip='lr')
    for x0,x1 in((442,455),(575,590)): box(n,(x0,473,x1,490),Y+.05,0,wall='back')
    def bot(src,x,r,y0,y1): h=y1-y0; lat(src,x,-.14,[(0,y0),(r*.55,y0+.5),(r*.62,y0+h*.07),(r*.42,y0+h*.12),(r*.42,y0+h*.24),(r*.7,y0+h*.33),(r*.97,y0+h*.45),(r,y0+h*.6),(r,y1-1.5),(r*.85,y1),(0,y1)],'glass',seg=18,dens=2.2,wall='back')
    for x,r,a in((485,8.3,325),(505,5.7,336),(528,9,331),(550,7,333)): bot('bottle_top',x,r,a,358)
    for x,r,a in((534,5.3,385),(552,9,376)): bot('bottle_middle',x,r,a,407)
    for x,r,a in((476,9.5,425),(502,9.3,428),(527,7.2,422),(552,7,421)): bot('bottle_bottom',x,r,a,457)
    for x in(474.5,484.5,494.5,504.5,514.5): lat('bottle_middle',x,-.14,[(3,373),(2.6,376),(2.6,400),(1.6,403),(0,404)],'glass',seg=12,dens=2.2,wall='back')
    for y0,y1 in((387,390),(403,407)): box('bottle_middle',(466,y0,522,y1),-.17,-.11,wall='back',nu=1,nv=1)
    for x in(467,520): box('bottle_middle',(x-1,388,x+2,406),-.17,-.11,wall='back',nu=1,nv=1)
def longcab():
    n='long_display'; Yf=-.47; box(n,(584,556,1182,572),Yf-.04,-.02,top=[(600,541),(1170,541),(1182,556),(584,556)],nu=10); box(n,(592,572,1174,650),Yf+.02,-.02,skip='tb',nu=10)
    for x0,x1 in((610,695),(709,795),(810,920),(935,1035),(1053,1155)):
        for y0,y1 in((578,610),(619,645)): box(n,(x0,y0,x1,y1),Yf,Yf+.02,nu=2,nv=1); ball(3.5*(Yf+CD)/FX,'brass',n,T(*G((x0+x1)/2-.5,(y0+y1)/2+2,Yf-.005)),seg=12,rows=8,ink=0)
    for x0,x1 in((593,606),(696,708),(796,809),(921,934),(1036,1052),(1156,1173)): box(n,(x0,573,x1,650),Yf-.005,Yf+.02,nu=1)
    box(n,(588,650,1176,668),Yf-.03,-.02,skip='b',nu=10)
def tanks():
    Yf,Yb=-.40,-.08; zt=G(0,556,-.51)[2]
    D_=[('diorama_oxygen',604,738,[(622,363),(749,363),(738,377),(604,378)],None,[(738,377),(750,364),(750,528),(738,543)],(600,746),384,470),('diorama_cambrian',757,880,[(771,362),(887,362),(880,375),(757,376)],None,[(880,376),(887,363),(887,530),(880,540)],(753,888),384,470),('diorama_dinosaur',897,1032,[(904,360),(1026,360),(1032,373),(897,374)],None,None,(895,1039),384,468),('diorama_agriculture',1046,1166,[(1040,359),(1145,359),(1166,373),(1046,373)],[(1040,360),(1046,374),(1046,540),(1040,528)],None,(1041,1172),384,455)]
    for n,x0,x1,top,lf,rt,(b0,b1),yi,yg in D_:
        box(n,(b0,535,b1,546),Yf-.02,Yb+.03,z=zt,nu=3); 
        for r in((x0,374,x1,383),(x0,533,x1,537)): box(n,r,Yf,Yf+.02,nu=2,nv=1)
        for a in(x0,x1-4): box(n,(a,383,a+4,533),Yf,Yf+.02,nu=1)
        X0,X1,Z=G(x0,374,Yf)[0],G(x1,374,Yf)[0],G(0,374,Yf)[2]; z0=G(0,533,Yf)[2]; F([(X0,Yb,Z),(X1,Yb,Z),(X1,Yf,Z),(X0,Yf,Z)],top,n,'glass',(0,0,1),nu=3)
        for A,X,o,e in((lf,X0,(-1,0,0),(x0,x0)),(rt,X1,(1,0,0),(x1,x1))): W=[(X,Yf,Z),(X,Yb,Z),(X,Yb,z0),(X,Yf,z0)] if o[0]>0 else [(X,Yb,Z),(X,Yf,Z),(X,Yf,z0),(X,Yb,z0)]; q=x1-2 if o[0]>0 else x0+6; F(W,A if A is not None else R(*((x1-30,383,x1-5,533) if o[0]>0 else (x0+5,383,x0+30,533))),n,'glass',o,H=A if A is not None else [(e[0],376),(e[0],376),(e[0],535),(e[0],535)],nu=3,nv=5)
        # 玻璃柜里的景：背景一层、斜着的地面一层
        xa,xb=x0+4,x1-4; YY=lambda X,Yp,yg=yg:np.where(Yp<yg,Yb+.02,Yb+.02+(Yf+.03-Yb-.02)*np.clip((Yp-yg)/(533-yg),0,1)); X_,Yp=np.meshgrid(np.linspace(xa,xb,13),np.r_[np.linspace(yi,yg,6),np.linspace(yg,533,9)[1:]]); X0_=G(xa,0,Yf)[0]; W=G(X_,Yp,YY(X_,Yp)); u=(X_-xa)/(xb-xa); W[...,0]=X0+.004+(X1-X0-.008)*u; c=grid(W,'paper',n,out=(0,-1,.2),dens=1.5,ink=0); c['A']=c['H']=np.stack([X_,Yp],-1); c['src']=PL(n)
        zi=G(0,yi,Yb+.02)[2]; dy=(Z-zi)*FX/(Yb+.02+CD); F([(X0,Yb+.02,Z),(X1,Yb+.02,Z),(X1,Yb+.02,zi),(X0,Yb+.02,zi)],[(xa,yi+dy),(xb,yi+dy),(xb,yi),(xa,yi)],PL(n),'paper',(0,-1,0),nu=3)   # 背板一直接到柜顶，抬头看不会露出后墙
        for s_,X in((1,X0+.004),(-1,X1-.004)): c=F([(X,Yf,Z),(X,Yb+.02,Z),(X,Yb+.02,z0),(X,Yf,z0)],R(*((xa,yi,xa+14,530) if s_>0 else (xb-14,yi,xb,530))),n,'glass',(s_,0,0),H=[(xa if s_>0 else xb,yi)]*2+[(xa if s_>0 else xb,530)]*2,nu=3,nv=5)
        if n in BODY:
            b=BOX[n]; g_,fl,Ls=BODY[n]; yb=float(YY(0,np.float64(g_)))-.05
            for q in Ls: limb(n,yb,[(b[0]+x/6,b[1]+y/6,w/6,d/6) for x,y,w,d in q],'bone',seg=22,flat=fl)
        figs(n,lambda y:float(YY(0,np.float64(y)))-.02)
        for r in FIG.get(n,[]):
            m=cutmask(n,r[:4]); f=r[5] if len(r)>5 else None; yf_=float(YY(0,np.float64(r[3] if f is None else f)))-.02; puff(n,tuple(r[:4]),yf_,r[4],mask=m,mat='bone',step=1.)
FIG={'diorama_oxygen':[(614,462,645,489,5),(643,473,673,498,5),(610,491,651,524,6)],'warfare':[(1530,483,1592,560,9,572)]}
FZ=np.load('rich/fig.npz'); FM=json.loads(str(FZ['meta']))
def figs(n,Y,**k):
    "一幕里的人物、动物：轮廓来自 art_figures.py，每个都是立着的、有厚度的"
    for key,s,bx,by,x0,y0,x1,y1,g,d in FM:
        if s==n: m=HR(FZ[key].astype(np.float32)/255,bx,by,8); puff('warfare' if n[0]=='w' else n,(x0,y0,x1,y1),Y(g),d,mask=m,mat='bone',step=1.,**k)
BODY={'diorama_dinosaur':(488,1.,[[(492,375,14,0),(470,366,27,0),(440,350,31,0),(405,347,30,0),(360,375,33,0),(322,430,36,0),(304,500,40,0),(310,570,50,0),(345,630,72,0),(410,650,104,0),(480,640,108,0),(545,665,84,0),(600,705,52,0),(660,755,30,0),(715,788,18,0),(765,780,8,0)],[(405,690,52,-50),(412,770,40,-56),(415,840,33,-56),(415,890,38,-58),(414,903,30,-60)],[(330,680,46,44),(300,760,36,48),(300,840,29,48),(298,882,32,46)],[(505,690,56,-46),(512,760,40,-52),(505,820,32,-52),(512,868,32,-54)],[(465,720,40,46),(455,800,30,48),(462,850,28,48)]]),
 'diorama_cambrian':(505,1.25,[[(1140-0,440,30,0),(1185,432,52,0),(1260,425,62,0),(1340,420,60,0),(1420,412,46,0),(1480,412,30,0),(1530,415,14,0)]])}
del BODY['diorama_cambrian']   # 奇虾改用整只勾出来的轮廓，眼睛和腿都在
def PL(n): return n+'_bg' if os.path.exists(f"rich/{'w3' if n=='warfare' else n}_bg.webp") else n
def bigcab():
    n='double_cabinet'; Yf=-.45; Yb=-.04; box(n,(1187,304,1632,321),Yf-.06,0,nu=8,wall='back'); box(n,(1192,321,1625,335),Yf-.02,0,nu=8,wall='back',skip='t'); box(n,(1192,335,1207,635),Yf,0,nv=5,wall='back',skip='tb'); box(n,(1609,335,1625,635),Yf,0,nv=5,wall='back',skip='tb'); box(n,(1207,450,1609,469),Yf,Yb,nu=8,wall='back',skip='lr'); box(n,(1207,599,1609,634),Yf,Yb,nu=8,wall='back',skip='lr'); box(n,(1190,633,1628,653),Yf-.03,0,z=0,nu=8,wall='back',skip='b')
    recess(n,(1207,335,1609,450),Yf,Yb,(1213,339,1603,437),wall='back'); recess(n,(1207,469,1609,599),Yf,Yb,(1213,473,1603,571),wall='back')
    zs=G(0,450,Yf)[2]; w='back'; Y=-.27
    for x,a,b,src in((1261,1240,1283,'shell'),(1332,1312,1353,'knife_coin'),(1406,1386,1427,'copper_coin'),(1480,1459,1501,'gold_coin'),(1552,1531,1576,'paper_money')): box(src,(a,430,b,443),Y-.05,Y+.06,wall=w,z=zs,nu=2); 
    for x,src in((1406,'copper_coin'),(1480,'gold_coin'),(1552,'paper_money'),(1261,'shell')): lat(src,x,Y,[(2.4,416),(2.4,430)],'wood',seg=10,wall=w)
    for x,y,rx,ry in((1255,390,10.5,7.5),(1280,390,11.5,8.5),(1240,403,11,8.5),(1264,402,11,8.5),(1282,407,12,9.5),(1257,417,12.5,9.5)): s=(Y+CD)/FX; o=G(x,y,Y-.015*(y>400)); ball(1.,'bone','shell',T(*o)@np.diag([rx*s,7.5*s,ry*s,1]),seg=26,rows=16,ink=0,dens=2,wall=w); skin(C[-1],'shell',Y,wall=w)
    puff('knife_coin',(1311,367,1360,431),Y,3.2,mat='bronze',wall=w)
    for n2,x,y,r,mt in(('copper_coin',1407,400,24,'olive'),('gold_coin',1479.5,400,24,'gold')):
        s=(Y+CD)/FX; o=G(x,y,Y); a=np.linspace(0,2*np.pi,49); th=.022
        for sg in(-1,1):
            q=np.stack([np.stack([o[0]+np.cos(a)*r*s*f,0*a+o[1]+sg*(th if f<.97 else th*.6),o[2]+np.sin(a)*r*s*f],-1) for f in((.36,.6,.8,.93,1.) if mt=='olive' else (0,.4,.7,.93,1.))]); c=grid(q,mt,n2,out=(0,sg,0),dens=2,ink=0,wall=w); A=np.stack([np.stack([x+np.cos(a)*r*f,y-np.sin(a)*r*f],-1) for f in((.36,.6,.8,.93,1.) if mt=='olive' else (0,.4,.7,.93,1.))])
            if mt=='olive': u=np.stack([np.cos(a),-np.sin(a)],-1); u=u/np.abs(u).max(1,keepdims=True)*7.8; A[0]=u+[x-.5,y]; q2=c['P']; q2[0,:,0]=o[0]+u[:,0]*s; q2[0,:,2]=o[2]-u[:,1]*s
            c['A']=c['H']=A; c['src']=n2
        q=np.stack([np.stack([o[0]+np.cos(a)*r*s,0*a+o[1]+v,o[2]+np.sin(a)*r*s],-1) for v in(-th*.6,th*.6)]); c=grid(q,mt,n2,out=('c',o),raw=1,ink=0,wall=w); c['H']=np.stack([np.stack([x+np.cos(a)*r,y-np.sin(a)*r],-1)]*2)
    flatcut('paper_money',(1510,383,1600,428),lambda X,Yp:Y-.02+.02*np.cos((X-1555)/45*3.1),'paper',(14,4),both=True,wall=w)
    # 五幕战争场景：立着的景片 + 向前铺开的地面 + 站出来的主体
    yg=563; m=HM('warfare'); gone=lambda a:np.clip(((a[:,0]>1271.5)&(a[:,0]<1342.5))+(a[:,0]>1262)*(a[:,0]<1272)*1.,0,1)*(a[:,1]<yg-1)*1.+(a[:,0]>1437.5)*(a[:,0]<1525)*(a[:,1]<527)*1.*(PL('warfare')!='warfare'); X_,Yp=np.meshgrid(np.linspace(1209,1609,41),np.r_[np.linspace(479,yg,9),np.linspace(yg,598,6)[1:]]); f=lambda yp:np.where(yp<yg,-.14,-.14+(Yf+.05+.14)*np.clip((yp-yg)/(598-yg),0,1)); c=grid(G(X_,Yp,f(Yp)),'paper','warfare',out=(0,-1,.1),dens=1.5,ink=0,wall=w,cut=lambda P,a:np.clip((np.maximum(samp(m,a,False)*(1-gone(a)),((a[:,0]>1526)&(a[:,0]<1603)&(a[:,1]>500)))-.45)*5,0,1)); c['A']=c['H']=np.stack([X_,Yp],-1); c['src']=PL('warfare')
    for i in(1,2,3,4): figs(f'w{i}',lambda y:float(f(np.float64(y)))-.03,wall=w)
    for r in FIG['warfare']:
        k=cutmask('warfare',r[:4]); y=r[5] if len(r)>5 else r[3]; puff('warfare',tuple(r[:4]),float(f(np.float64(y)))-.03,r[4],mask=k,step=1.,wall=w)
def pics():
    for n,o,i in(('mona_lisa',(1247,153,1350,285),(1258,167,1338,271)),('cave_painting',(1402,153,1566,285),(1415,167,1551,270))):
        w='back'; Y=-.09
        for r in((o[0],o[1],o[2],i[1]),(o[0],i[3],o[2],o[3]),(o[0],i[1],i[0],i[3]),(i[2],i[1],o[2],i[3])): box(n,r,Y,0,wall=w,nu=3)
        W=[G(i[0],i[1],Y)*[1,0,1]-[0,.035,0],G(i[2],i[1],Y)*[1,0,1]-[0,.035,0],G(i[2],i[3],Y)*[1,0,1]-[0,.035,0],G(i[0],i[3],Y)*[1,0,1]-[0,.035,0]]; F(W,R(*i),n,'paper',(0,-1,0),nu=4,nv=4,wall=w,dens=1.4)
def lights():
    box('rail',(608,320,1172,333),-.09,0,nu=10,wall='back')
    for x in(681.5,766.5,849.5,929,1006.5,1085.5): bell('top_lights',x,312,.63,-.17)
    bell('left_lamp',395,320,1.0,-.2)
def corner():
    n='corner_cabinet'
    def prism(V,z0,z1,out=0.,**k):
        V=np.array(V,float); c=V.mean(0); V=c+(V-c)*(1+out); N=len(V)
        for i in range(N):
            a,b=V[i],V[(i+1)%N]; e=b-a; o=np.array([e[1],-e[0],0]); o=o if (o[:2]@((a+b)/2-c))>0 else -o; q=[(*a,z1),(*b,z1),(*b,z0),(*a,z0)]; g=grid(bil(q,3,4),'wood',n,out=o,cth=-.2,**k); g['H']=proj(g['P'])
        for z,o in((z1,1),(z0,-1)): g=grid(bil([(*V[0],z),(*V[3],z),(*V[2],z),(*V[1],z)],3,3),'wood',n,out=(0,0,o),cth=-.2,**k); g['H']=proj(g['P'])
    A=[(4.66,-.33),(4.41,-.97),(4.86,-.97),(4.86,-.33)]; B=[(4.49,-1.05),(4.18,-1.70),(4.86,-1.70),(4.86,-1.05)]; zz=lambda y,d:CZ-(y-PY)*d/FX
    prism(A,.0,zz(695-17,6.03),.06); prism(A,.1,zz(583,6.03)); prism(A,zz(583,6.03),zz(571,6.03),.05); prism(A,zz(470,6.03),zz(461,6.03),-.02); prism(A,zz(388,6.03),zz(373,6.03)); prism(A,zz(373,6.03),zz(361,6.03),.06)
    prism(B,0,zz(722,5.3),.06); prism(B,.1,zz(626,5.3)); prism(B,zz(626,5.3),zz(613,5.3),.05)
    z0,z1=zz(571,6.03),zz(388,6.03)
    for q,o in(([(4.62,-.36,z1),(4.85,-.36,z1),(4.85,-.36,z0),(4.62,-.36,z0)],(0,-1,0)),([(4.85,-.36,z1),(4.85,-.97,z1),(4.85,-.97,z0),(4.85,-.36,z0)],(-1,0,0))): g=grid(bil(q,4,6),'wood',n,out=o); g['H']=proj(g['P'])
    for x,y in((4.835,-.95),(4.64,-.36)): prism([(x-.02,y+.03),(x-.02,y-.03),(x+.02,y-.03),(x+.02,y+.03)],z0,z1)
    # 望远镜、皇冠、思考者（原图层里“望远镜”和“思考者”两个名字是对调的）
    n='thinker'; Y=6.2-CD; s_=6.2/FX; dz=zz(571,6.03)+.002-(CZ-(561-PY)*s_)
    limb(n,Y,[(1651.8,523.4,6.6),(1652.6,522.9,8.),(1655.4,521,8.2),(1656,520.6,7.3),(1665.5,514.2,7.6),(1666,513.9,8.6),(1669,511.8,8.6),(1669.6,511.4,7.8),(1674,508.4,8.),(1674.6,508,8.7),(1677,506.4,8.7),(1677.6,506,8.3),(1689.5,497.8,9.2),(1690,497.5,10.4),(1697,492.6,10.6),(1697.6,492.2,9.4)],dz=dz,seg=30,sm=1)
    turn(n,1677.5,Y,[(4.2,512),(4.6,519),(5.4,521),(4,523),(4.4,529),(5.4,534),(8.6,535.6),(9.2,537.6),(8.4,540),(5.6,541.5),(8,546),(12,549),(17,551.5),(20.5,554),(21.4,557),(20.4,560),(0,561)],dz=dz,tilt=.16)
    limb(n,Y,[(1677,515,2.6,-11),(1677,515,3.4,-10),(1677,515,3.4,10),(1677,515,2.6,11)],dz=dz,seg=14,sm=1); limb(n,Y,[(1672,546,1.4),(1666.5,546,1.6),(1665.5,546,2.6),(1663.6,546,2.4)],dz=dz,seg=12,sm=1)
    n='crown'; Y=6.25-CD; s_=6.25/FX; dz=zz(461,6.03)+.003-(CZ-(454.5-PY)*s_); cx=1684
    turn(n,cx,Y,[(0,423.4),(5,424),(9.4,426.6),(11,431),(10.2,435.5),(9.4,439)],'red',dz); turn(n,cx,Y,[(11.6,438.6),(12.8,439.4),(12.8,440.6),(12.2,441),(12.4,444.6),(13,445),(13,446.4),(11.5,446.8)],'gold',dz,sm=1); turn(n,cx,Y,[(11,445.6),(15,446.8),(18.6,448.6),(19.4,450.2),(18.4,451.6)],'red',dz,tilt=.1); turn(n,cx,Y,[(18,449.2),(21.6,449.8),(22.4,451.4),(21.6,453.4),(0,454.4)],'wood',dz,tilt=.1)
    for k in range(4):
        a=k*np.pi/2; limb(n,Y,[(cx+np.cos(a)*q,y,w,np.sin(a)*q) for q,y,w in((12,439,1.5),(13.2,434,1.6),(13.4,429,1.6),(10.8,425,1.5),(6,422.6,1.5),(1.5,422.6,1.5))],'gold',dz,seg=10)
    for k in range(16): a=k*np.pi/8+.1; q=12.7; limb(n,Y,[(cx+np.cos(a)*q,437.4-(k%2)*1.2,.9,np.sin(a)*q),(cx+np.cos(a)*q,439.4,1.1,np.sin(a)*q)],'gold',dz,seg=8,sm=1)
    limb(n,Y,[(1683,423,1.2),(1683,421.6,1.9),(1683,420,1.7),(1683,419,.9)],'gold',dz,seg=12); limb(n,Y,[(1683,420,.8),(1683,416,.75),(1683,411.6,1.05)],'gold',dz,seg=8,sm=1); limb(n,Y,[(1680.2,416,1.05),(1683,416,.75),(1685.8,416,1.05)],'gold',dz,seg=8,sm=1); hoop('crown',1683,6.25,20.5,393,454,zz(461,6.03),CR)
    n='telescope'; Y=5.6-CD; dz=zz(613,5.3)+.045-(CZ-(598-PY)*5.6/FX); b=lambda *p,**k:limb(n,Y,p,'bronze',dz,seg=20,**k)
    b((1728,543,2.4),(1729,537,5.2),(1732,533,6.2),(1735,531.5,5.4),(1737,531,3)); b((1735,537,3.6),(1741,540,4.4),(1746,544,7))
    b((1743,539,5),(1749,544,8.6),(1753,552,9.4),(1754,561,8.6),(1753,569,9),(1752,575,7),flat=1.35)
    b((1746,541,4.6,-7),(1748,547,4.8,-9),(1744,554,4.2,-9),(1739,560,3.6,-8),(1731,564,3.2,-6),(1725,567,2.8,-5),(1721,569,1.8,-4)); b((1743,541,4,7),(1739,549,3.8,7),(1734,559,3.4,5),(1730,553,3.1,2),(1728.5,547,2.8,0),(1729,543,2,0))
    b((1754,570,6.6,-5),(1746,568,7,-6),(1737,569,6,-6),(1732.5,572,5,-6),(1735,581,4.7,-6),(1737.5,590,3.4,-6),(1737,595,3,-6),(1732,597.5,2,-7)); b((1752,568,6,5),(1738,567,5.4,6),(1726,567,5,6),(1722,570,4.4,6),(1726,581,4.4,5),(1730.5,589,3.2,4),(1730,593.5,2.8,3),(1726.5,596,1.8,2))
    limb(n,Y,[(1752,574,8),(1753,580,11),(1754,590,12),(1754,598,12)],'stone',dz,seg=9,flat=1.2); c=lat('telescope',1738,5.6-CD,[(0,597),(33,599),(35.5,603),(35,611),(0,612)],'wood',seg=32,sm=1); c['A']=c['H']=proj(c['P']); c['P'][...,2]+=zz(613,5.3)-c['P'][...,2].min(); c['hb']=-.45; c['ghost']=1; hoop('telescope',1738,5.6,31.5,504,600,zz(613,5.3)+.045,TH)
def hoop(src,cx,d,r,y0,y1,zb,body):
    "玻璃罩：只留下原图画出来的反光和边线，其余是透明的"
    s=d/FX; o=G(cx,0,d-CD); h=(y1-y0)*s; R_=r*s; i=L[src]; l=i[...,:3].mean(-1)*(i[...,3]>150); hi=np.clip((l-cv2.GaussianBlur(l,(0,0),5))/9,0,1)*(cv2.dilate(body,np.ones((3,3)))<.3); hi=np.maximum(hi,np.clip((l-46)/12,0,1)*(cv2.dilate(body,np.ones((3,3)))<.3)); hi=(hi*np.clip((y0+(y1-y0)*.30-np.arange(SH[0]))/4,0,1)[:,None]*np.clip((.86-np.abs(np.arange(SH[1])-cx)/r)*12,0,1)[None]).astype(np.float32)
    def shine(P,b): u=(b[:,0]-cx)/r; v=(b[:,1]-y0)/(y1-y0); g=lambda c,w,a,z:np.exp(-((u-c(v))/w)**2)*np.clip((v-a)/.12,0,1)*np.clip((z-v)/.2,0,1); e=lambda k:(lambda v:k*np.sqrt(np.clip(1-np.clip((.42-v)/.42,0,1)**2,0,1))); return np.clip(.42*g(e(-.80),.045,.10,.86)+.30*g(e(.70),.09,.12,.5)+.12*g(e(.86),.03,.2,.95),0,1).astype(np.float32)*(P[:,1]<o[1]+.02)
    t=np.linspace(0,np.pi/2,9); pr=[(R_*np.sin(a),h-R_+R_*np.cos(a)) for a in t]+[(R_,(h-R_)*f) for f in(.75,.5,.25,0)]
    a=np.linspace(np.pi,2*np.pi,33); P=np.stack([np.stack([np.cos(a)*q,np.sin(a)*q,0*a+z],-1) for q,z in pr])+[o[0],o[1],zb]; c=grid(P,'rim',src,out=('c',[o[0],o[1],zb+h*.4]),cut=shine,dens=2,ink=0,raw=1,glow=1); A=np.stack([np.stack([cx+np.cos(a)*q/s,0*a+y1-z/s],-1) for q,z in pr]); c['A']=c['H']=A; c['src']=src; c['ghost']=1; c['hb']=-.3
    for g in(0,90): t=np.linspace(0,np.pi,21); q=[(-R_,0,0)]+[(-np.cos(b)*R_,0,h-R_+np.sin(b)*R_) for b in t]+[(R_,0,0)]; c=tube(np.array(q),.0016,'rim',src,T(o[0],o[1],zb)@T(rz=g),seg=5,sm=1,ink=0,raw=1,glow=1); c['ghost']=1; c['H']=np.stack([cx+(c['P'][...,0]-o[0])/s,y1-(c['P'][...,2]-zb)/s],-1)
    t=np.linspace(0,2*np.pi,33); tube(np.stack([np.cos(t)*R_,np.sin(t)*R_,0*t+.004],-1),.0022,'rim',src,T(o[0],o[1],zb),seg=5,sm=1,ink=0,raw=1,glow=1)
def flying():
    n='flying_machine'; Y=-1.0; k1=np.ones(SH,np.float32); k1[:128]=0; m=HM(n,k1); wing=lambda X,Yp:Y+.55*np.clip((np.abs(X-978)-95)/220,0,1)**1.4-.10*np.sin(np.clip((np.abs(X-978)-95)/220,0,1)*np.pi)-(Yp-150)*.0022*np.clip((np.abs(X-978)-60)/60,0,1)
    puff(n,(652,128,1252,272),wing,2.6,mask=m,step=2.6,mat='wood',dens=1.4)
    # 机身后侧再搭一副同样的骨架，用横杆连起来
    k1[:, :835]=0; k1[:,1085:]=0; k1[:172]=0; k=HM(n,k1); X_,Yp=np.meshgrid(np.linspace(835,1085,97),np.linspace(172,272,39)); P=G(X_,Yp,Y)+[0,.42,0]
    for sg in(-1,1): c=grid(P+[0,sg*.012,0],'wood',n,out=(0,sg,0),dens=1.4,ink=0,cut=lambda P,a:np.clip((samp(k,a,False)-.5)*5+.5,0,1)); c['A']=np.stack([X_,Yp],-1); c['H']=c['A']; c['src']=n; c['hb']=.45
    s=(Y+CD)/FX
    for x,y in((877,229),(911,239),(985,242),(1025,241),(968,183),(1012,183),(953,265),(885,255)): o=G(x,y,Y); c=tube([o,o+[0,.42,0]],1.8*s,'wood',n,seg=8,sm=1,ink=0,raw=1); c['H']=np.full(c['P'].shape[:2]+(2,),0.)+[x,y]
    for x,y in((877,138),(1079,138)): o=G(x,y,float(wing(np.float64(x),np.float64(y)))); a=G(x,2,o[1]); tube([[o[0],o[1],HR_],o],1.1*s,'brass',n,seg=7,sm=1,ink=0)
    for x in(923,1032): o=G(x,176,Y+.42); tube([[o[0],o[1],HR_],o],1.0*s,'brass','ropes',seg=7,sm=1,ink=0)
def art(c,P): return proj(P)
BOX=json.load(open('hires/box.json'))
L={n:rd('G_'+n) for n in 'arch bottle_bottom bottle_middle bottle_top cave_painting copper_coin corner_cabinet crown diorama_agriculture diorama_cambrian diorama_dinosaur diorama_oxygen double_cabinet flag flying_machine gold_coin knife_coin left_lamp long_display microscope mona_lisa paper_money shell telescope test_tube_shelf thinker top_lights warfare work_table'.split()}
_c=np.zeros(SH,np.uint8); cv2.fillPoly(_c,[np.int32([(1680,409),(1686,409),(1688,421),(1696,426),(1699,434),(1696,444),(1699,456),(1667,456),(1670,444),(1667,434),(1671,426),(1678,421)])],255); CR=cv2.GaussianBlur((_c/255.).astype(np.float32),(0,0),.7); _t=L['telescope']; _p=np.zeros(SH,np.uint8); cv2.fillPoly(_p,[np.int32([(1722,533),(1730,527),(1741,528),(1745,536),(1757,547),(1759,565),(1752,572),(1760,582),(1758,598),(1722,600),(1727,585),(1718,570),(1720,563),(1732,553),(1724,547)])],255); TH=cv2.GaussianBlur((_p/255.).astype(np.float32),(0,0),.8)
_w=L['warfare']; _f=np.load('gallery_truth.npz')['a'].astype(np.float32); _w[500:598,1524:1603,:3]=_f[500:598,1524:1603]; _w[500:598,1524:1603,3]=255
ROOM={'bg','wallb','floorb','ceilb','hall','shell','rail','ropes','arch','work_table','long_display','double_cabinet','corner_cabinet','test_tube_shelf','top_lights','left_lamp'}; KK={}; BG=('diorama_oxygen','diorama_cambrian','diorama_dinosaur','diorama_agriculture','warfare')
def pictures():
    F4=np.concatenate([hi(f'full{k}')[0] for k in range(4)],1); FB=HR(F4)
    bg=rd('G_bg').copy(); cov=np.zeros(SH,np.uint8); ROPE=np.zeros(SH,np.float32); ROPE[:180]=np.isin(np.arange(1774),np.concatenate([np.arange(c-9,c+10) for c in(877,923,1032,1080)]))
    for n,i in L.items(): cov|=(i[...,3]>25).astype(np.uint8)
    full=np.load('gallery_truth.npz')['a'].astype(np.float32); cov=cv2.dilate(cov,np.ones((3,3),np.uint8)); one=np.ones(SH,np.float32); vis=1-cov.astype(np.float32); im={}
    solid=cv2.dilate(cov,np.ones((3,3),np.uint8)); im['bg']=(full,one); w=vis.copy(); w[:112]=1; w[0:760,0:236]*=1; im['wallb']=(full,cv2.erode(w,np.ones((3,3)))); im['floorb']=(full,cv2.erode(vis,np.ones((3,3)))); im['ceilb']=(full,cv2.erode(vis*(1-ROPE),np.ones((3,3)))); h_=np.zeros(SH,np.uint8); cv2.fillPoly(h_,[np.int32([(37,733),(37,300),(46,240),(60,202),(82,166),(98,153),(109,178),(119,214),(124,256),(123,300),(123,682)])],1); im['hall']=(full,h_.astype(np.float32)); im['shell']=im['bg']; im['ropes']=(full,one)
    cov2=cov.copy(); cov2[568:645,424:503]=0; vis=1-cov2.astype(np.float32); im['wallb']=(full,im['wallb'][1]*(1-ROPE))
    for k in('wallb','floorb'): a=im[k][1].copy(); a[568:645,424:503]=1; im[k]=(full,a)
    for n,i in L.items():
        same=np.abs(i[...,:3]-full).max(-1)<34; same&=cv2.dilate(sum((q[...,3]>25).astype(np.uint8) for z,q in L.items() if z!=n).clip(0,1),np.ones((5,5),np.uint8))==0; j=i.copy(); g=cv2.GaussianBlur((same&(i[...,3]>200)).astype(np.float32),(0,0),1.2)[...,None]; j[...,:3]=i[...,:3]*(1-g)+full*g; im[n]=source(j,i[...,3]>140,4,False)
    i=L['top_lights']; m=i[...,3]>140; X=np.arange(1774)
    for c in(681.5,766.5,849.5,929,1006.5,1085.5): m=m&(np.abs(X-c)>13)[None]
    im['rail']=source(i,m,4,False); w=L['warfare']; im['warfare']=source(w,w[...,3]>140,4,False)
    for k in('bg','wallb','floorb','ceilb','hall','shell','ropes'): im[k]=(FB,im[k][1])
    # 天花板：绳子盖住的几条，用旁边的木纹补上，不留空
    FC=F4.copy(); H4_=112*4; v=np.maximum(im['ceilb'][1],cv2.dilate(ROPE,np.ones((1,9)))*(np.arange(SH[0])<108)[:,None])
    for c_ in(877,923,1032,1080):
        a0,a1=(c_-12)*4,(c_+13)*4; e=np.clip(np.minimum(np.arange(a1-a0),np.arange(a1-a0)[::-1])/10,0,1)[None,:,None]; FC[:H4_,a0:a1]=(FC[:H4_,a0:a1]*(1-e)+F4[:H4_,a0-104:a1-104]*e).astype(FC.dtype)
    im['ceilb']=(HR(FC),v.astype(np.float32))
    for n in list(L)+['rail']:
        z='top_lights' if n=='rail' else n; a,al,b,K=hi(z); m=al>140; q=a.astype(np.float32)
        if n=='rail':
            X=(np.arange(m.shape[1])+.5)/K+b[0]
            for c in(681.5,766.5,849.5,929,1006.5,1085.5): m=m&(np.abs(X-c)>13)[None]
        i=L[z]; oth=cv2.dilate(sum((w[...,3]>25).astype(np.uint8) for y,w in L.items() if y!=z).clip(0,1),np.ones((5,5),np.uint8)); d=(full-i[...,:3]); g=((np.abs(d).max(-1)<40)&(i[...,3]>200)&(oth==0)).astype(np.float32)
        if n=='warfare': g[:]=0; q0=hi4(z)[0]
        sg=6 if n in('double_cabinet','long_display','work_table','corner_cabinet','test_tube_shelf','arch','rail') else 1.6; d=(cv2.GaussianBlur(d*g[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(g,(0,0),sg),.25)[...,None])[b[1]:b[3],b[0]:b[2]]; q=np.clip(q+cv2.resize(d,m.shape[::-1],interpolation=cv2.INTER_LINEAR),0,255)
        if n=='warfare': Y,X=np.mgrid[0:m.shape[0],0:m.shape[1]]; m=m|((X/K+b[0]>1526)&(X/K+b[0]<1603)&(Y/K+b[1]>500)&(Y/K+b[1]<598))
        c,v=source(q,m,4*K,False); im[n]=(HR(c,b[0],b[1],K),HR(v,b[0],b[1],K)); KK[n]=K
    for n in BG:
        if PL(n)!=n: a,al,b,K=hi(n+'_bg'); im[n+'_bg']=(HR(a.astype(np.float32),b[0],b[1],K),np.ones(SH,np.float32)); KK[n+'_bg']=K*.85
    return im,full
def build(): geo.C.clear(); shell(); arch(); flag(); table(); wallshelf(); longcab(); tanks(); bigcab(); pics(); lights(); corner(); flying(); return geo.C
if __name__=='__main__':
    t0=time.time(); dens=float(sys.argv[1]) if len(sys.argv)>1 else 200; C=list(build()); im,full=pictures(); print('面片',len(C),round(time.time()-t0,1),'s'); wood=mkwood(); TL=dict(wood=wood,brass=mkbrass(),plaster=tile(full,440,140,600,290,1.6),floor=tile(full,300,700,900,860,1.5))
    for c in C:
        if c.get('wall') is None: c.pop('wall',None)
    
    for c in C:
        if c.get('raw'): continue
        A=c['A'] if 'A' in c else proj(c['P']); l=lambda ax:np.linalg.norm(np.diff(A,axis=ax),axis=-1).sum(ax).max(); big=c.get('wall') in('back','left','right','ceil') and c['src' if 'src' in c else 'obj'] in('wallb','ceilb','bg','hall','floorb') or c.get('src')=='floorb'; lim=(1600 if min(c['w'],c['h'])<.3 else 480) if big else 2400; K=KK.get(c.get('src') or c['obj'],4); q=lambda a,b:int(np.clip(max(a*K*1.02,b*170),6,min(4080,max(b*lim,24)))); z=dict(hall=.34,ceilb=.6,floorb=.8,wallb=.72 if c.get('wall')=='back' else .5).get(c.get('src') or c['obj'],1.) if max(c['w'],c['h'])>1 else 1.; z*=.6 if c['N'][...,1].mean()>.6 and 'A' in c else 1.; z*=.72 if (c.get('src') or c['obj']) in ROOM else .8; z=1. if big and min(c['w'],c['h'])<.3 and (c.get('src') or c['obj'])=='ceilb' else z; c['sz']=(max(6,int(z*q(l(1),c['w']))),max(4,int(z*q(l(0),c['h']))))
    BASE['rim']=(84,82,70); BASE['plaster']=(38,30,18); BASE['floor']=(62,34,12); B=Brush(C,(0,-CD,CZ),art,im,TL,{},dens); B.run(); print('上色',round(time.time()-t0,1),'s'); m_=json.loads('{}')
    for t in('room','item'):
        D=[c for c in C if ((c.get('src') or c['obj']) in ROOM)==(t=='room')]; A=bleed(layout(D)); print('贴图',t,A.shape,len(D)); cv2.imwrite(f'gal_{t}.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA)); ps=[];uv=[];hm=[];hd=[];ix={};n=0
        for c in D:
            c=refine(c,.2); P=c['P'].reshape(-1,3); H=c['H'].reshape(-1,2) if 'H' in c else proj(P); ps.append(P); uv.append(uvs(c,A.shape[1],A.shape[0])); hm.append(H); hd.append(P[:,1]+CD+c.get('hb',0)); T_=tris(c,n); q=T_-n; fn=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]); nn=c['N'].reshape(-1,3)[q].sum(1)
            if (fn*nn).sum()<0: T_=T_[:,::-1]
            ix.setdefault(c.get('wall','free'),[]).append(T_.reshape(-1)); n+=len(P)
        np.savez(f'gal_{t}.npz',ps=np.concatenate(ps).astype(np.float32),uv=np.concatenate(uv).astype(np.float32),hm=np.concatenate(hm).astype(np.float32),hd=np.concatenate(hd).astype(np.float32),names=list(ix),**{'ix_'+k:np.concatenate(v).astype(np.uint32) for k,v in ix.items()}); print('面',{k:len(np.concatenate(v))//3 for k,v in ix.items()},round(time.time()-t0,1),'s')
    json.dump(dict(back=dict(p=[0,0,0],n=[0,-1,0]),left=dict(p=[XL,0,0],n=[1,0,0]),right=dict(p=[XR,0,0],n=[-1,0,0]),ceil=dict(p=[0,0,HR_+.3],n=[0,0,-1])),open('gal.json','w'))
