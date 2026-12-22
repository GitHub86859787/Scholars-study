import numpy as np, cv2
from cam import *; from geo import *; import geo
from scipy.optimize import least_squares
OBJ={}   # 名字: sym=对称变换（看不见的面去找对称的那一面取画），warp=在图上对齐的外框
WG={}; AF={}; OF={}
class Warp:
    "把模型上的几个标志点精确对到原图上，其余按位置平滑过渡"
    def __init__(s,M,loc,dst,proj):
        s.Mi=np.linalg.inv(M); s.proj=proj; loc=np.asarray(loc,float); s.c=loc.mean(0); s.k=np.ptp(loc,axis=0).max()/2; A=s.f(loc); r=np.asarray(dst,float)-proj(xf(M,loc)); s.w=np.linalg.solve(A.T@A+np.eye(A.shape[1])*2e-3,A.T@r); print('  校准残差',np.abs(A@s.w-r).max().round(1))
    def f(s,p): p=(p-s.c)/s.k; x,y,z=p.T; return np.stack([np.ones_like(x),x,y,z,x*y,x*z,y*z],1)
    def __call__(s,P): return s.proj(P)+s.f(np.clip(xf(s.Mi,P),s.c-1.6*s.k,s.c+1.6*s.k))@s.w
rng=np.random.default_rng(5)
c1=lambda P:[(165+x/4,1035+y/4) for x,y in P]
c2=lambda P:[(190+x/4,1295+y/4) for x,y in P]
cg=lambda P:[(715+(x-1010)/4,1195+y/4) for x,y in P]
def about(p,degs=(180,90,270,45,135)): return [T(*p[:2],0)@T(rz=a)@T(-p[0],-p[1],0) for a in degs]
def mir(p,yaw):
    "以过 p 点、朝向 yaw 的竖直面左右镜像"
    A=T(p[0],p[1],0,rz=yaw); return A@np.diag([-1.,1,1,1])@np.linalg.inv(A)
# ---------- 书桌 ----------
def desk_():
    o='desk'; OBJ[o]=dict(sym=[mir((0,0),0),np.diag([1.,-1,1,1]),T(rz=180)]); th=.052
    rbox(W,D,th,.014,'wood',o,T(0,0,H-th/2),n=1); rbox(W-.05,D-.05,.022,.01,'wood',o,T(0,0,H-th-.011),skip=('top',))
    zt=H-th-.022; ah=.185; zb=zt-ah; leg=.125; a=W/2-.045; b=D/2-.045
    rbox(2*a-.05,2*b-.05,ah,.008,'wood',o,T(0,0,zt-ah/2),skip=('top',))
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*(a-leg/2),sy*(b-leg/2); hb=ah+.035; rbox(leg,leg,hb,.012,'wood',o,T(x,y,zt-hb/2),skip=('top',)); z0=zt-hb
            pr=[(.040,z0+.002),(.052,z0-.012),(.054,z0-.026),(.036,z0-.040),(.034,z0-.052),(.050,z0-.078),(.066,z0-.125),(.069,z0-.165),(.058,z0-.21),(.036,z0-.245),(.033,z0-.258),(.050,z0-.272),(.051,z0-.286),(.034,z0-.300),(.044,z0-.335),(.052,z0-.375),(.046,z0-.42),(.030,z0-.452),(.040,z0-.468),(.042,.045),(.050,.028),(.044,.006),(.0,.0)]
            pr=[(r,max(z,0)) for r,z in pr]; lathe(pr,'wood',o,T(x,y,0),seg=28,sm=3,sym=about((x,y)))
    # 前后：抽屉；两侧：镶板
    yf=-b+.012; xs=[-.72,-.33,.03,.40]; 
    for s in(1,-1):
        R=T(rz=0 if s>0 else 180)
        for x0,x1 in zip(xs[:-1],xs[1:]):
            rbox(x1-x0-.022,.022,ah-.045,.007,'wood',o,R@T((x0+x1)/2,yf-.004,zt-ah/2)); pull(R@T((x0+x1)/2,yf-.017,zt-ah/2+.012),o)
        if s<0: rbox(.40,.022,ah-.045,.007,'wood',o,R@T(.62,yf-.004,zt-ah/2)); pull(R@T(.62,yf-.017,zt-ah/2+.012),o)
        for y0,y1 in((-.50,-.01),(.01,.50)): rbox(.022,y1-y0-.03,ah-.05,.007,'wood',o,T(s*(a-.018),(y0+y1)/2,zt-ah/2))
    for s in(-1,1): rbox(1.55,.02,.016,.006,'wood',o,T(0,s*(b-.018),zb+.006)); rbox(.02,1.0,.016,.006,'wood',o,T(s*(a-.018),0,zb+.006))
    return zt,zb,b
def pull(M,o,w=.05):
    for s in(-1,1): ball(.0085,'brass',o,M@T(s*w/2,-.002,0),seg=12,rows=8,ink=0)
    tube([(-w/2,-.004,0),(-w*.42,-.013,-.013),(0,-.016,-.021),(w*.42,-.013,-.013),(w/2,-.004,0)],.0042,'brass',o,M,seg=8,ink=0)
def drawer(zt):
    o='drawer'; OBJ[o]=dict(sym=[]); h=zt-.018; A,B=U(464,1355,h),U(560,1355,h); x0,x1,y=A[0],B[0],(A[1]+B[1])/2; hb=hz((x0,y),1393); hh=h-hb; ya=-D/2+.10; m=(x0+x1)/2; w=x1-x0; L=ya-y; OBJ[o]['sym']=[mir((m,0),0)]
    rbox(w,.026,hh,.006,'wood',o,T(m,y+.013,hb+hh/2)); k=.02
    for s in(-1,1): rbox(k,L,hh-.03,.004,'wood',o,T(m+s*(w/2-k/2-.008),y+L/2+.02,h-.012-(hh-.03)/2))
    rbox(w-.03,L,.012,.003,'wood',o,T(m,y+L/2+.02,hb+.022)); M=T(m,y-.004,hb+hh*.52); 
    for s in(-1,1): ball(.012,'brass',o,M@T(s*.052,0,.016),seg=14,rows=8,ink=0)
    tube([(-.052,-.006,.014),(-.047,-.022,-.010),(-.025,-.028,-.026),(.025,-.028,-.026),(.047,-.022,-.010),(.052,-.006,.014)],.0062,'brass',o,M,seg=9,ink=0)
    zf=hb+.032
    for i in range(5): t=.006+.004*(i%2); rbox(.20+.015*(i%3),L*.80,t,.002,'paper',o,T(m-.075+.008*i,y+L*.48,zf+.008+.011*i,rz=(-9,5,-4,8,-2)[i],rx=1.5))
    rbox(.19,.25,.034,.006,'cloth',o,T(m-.045,y+L*.54,zf+.086,rz=-10,rx=2)); rbox(.18,.24,.024,.002,'paper',o,T(m-.045,y+L*.54-.008,zf+.086,rz=-10,rx=2)); rbox(.15,.23,.005,.002,'paper',o,T(m+.10,y+L*.50,zf+.055,rz=12,ry=-4)); rbox(.14,.20,.005,.002,'paper',o,T(m+.115,y+L*.55,zf+.064,rz=3,ry=-5))
# ---------- 地图：边缘照原画的毛边走 ----------
def map_():
    o='map'; OBJ[o]=dict(sym=[]); a=cv2.imread('../../L_world_map.png',-1)[...,3]>140; ys=np.nonzero(a.any(1))[0]; y=np.linspace(ys[0]+.5,ys[-1]-.5,61); L=[];R=[]
    for q in y: n=np.nonzero(a[int(round(q))])[0]; L.append(n[0]+.6); R.append(n[-1]-.6)
    xs=[]; nu=80
    for l,r in zip(L,R): xs.append(np.linspace(l,r,nu+1))
    X=np.array(xs); Y=np.repeat(y[:,None],nu+1,1); 
    for j in range(nu+1):   # 上下沿的毛边
        n0=np.nonzero(a[:,int(round(X[0,j]))])[0]; n1=np.nonzero(a[:,int(round(X[-1,j]))])[0]
        if len(n0): Y[0,j]=max(Y[0,j],n0[0]+.5)
        if len(n1): Y[-1,j]=min(Y[-1,j],n1[-1]-.5)
    v=np.linspace(0,1,61)[:,None]; u=np.linspace(0,1,nu+1)[None]; e=np.minimum(np.minimum(u,1-u)*1.2,np.minimum(v,1-v)); z=H+.0035+.010*np.exp(-e/.035)*(.45+.55*np.sin(u*9+v*7)**2)+.0015*np.sin(u*13)*np.sin(v*11)
    P=U(X,Y,z+.002); grid(P,'paper',o,out=(0,0,1),ink=0,dens=1.6);
# ---------- 台灯 ----------
def lamp():
    o='lamp'; p=U(264.3,1137,H); q=(p[0],p[1]); s=1/pxm(p); OBJ[o]=dict(sym=about(q,(180,))+[mir(q,0)]); A=about(q); z=lambda y:hz(q,y)-H; k=lambda r,y:(r*s,z(y))
    f=lambda L,**kw: lathe([(r*s,h) for r,h in L],'brass',o,T(*q,H),sm=3,seg=36,sym=A,dens=1.5,**kw)
    zb=z(1118); f([(4,zb+.004),(7,zb),(9.5,zb-.012),(12,zb*.62),(16.5,zb*.45),(18.3,zb*.30),(18.6,zb*.18),(17.6,zb*.10),(18.2,.006),(17.5,0),(0,0)])
    zs=z(1088); f([(2.2,zs+.03),(2.1,zs-.01),(2.0,z(1096)),(3.6,z(1098)),(3.6,z(1100)),(2.0,z(1102)),(2.4,z(1105)),(4.2,z(1108)),(4.4,z(1111)),(2.6,z(1114)),(4.6,z(1116)),(5.2,z(1118)),(5,zb-.004)])
    p0=U(PX,1137,H); OF['lamp']=OF['shade']=(np.array([p[0]-p0[0],p[1]-p0[1],0.]),np.array([264.3-PX,0.]))
    # 绿玻璃灯罩：横放的半圆筒，两头收窄
    OBJ['shade']=dict(sym=[mir(q,90),mir(q,0),T(q[0],q[1],0,rz=180)@T(-q[0],-q[1],0)]); Lx=24.2*s; R=15.6*s; zc=z(1072.5); zs=zc; a=np.radians(np.linspace(-12,192,27)); t=np.linspace(-1,1,29); taper=1-.20*np.clip((np.abs(t)-.62)/.38,0,1)**1.4
    def sh(r): return np.stack([np.broadcast_to(t*Lx,(27,29)),-(np.cos(a)[:,None]*(r*1.18)*taper)*np.ones(29),zc+np.sin(a)[:,None]*r*taper*np.ones(29)],-1)
    M=T(*q,H); grid(sh(R),'green','shade',M,out=('c',(0,0,zc)),dens=2); In=sh(R-.004); ch=grid(In,'milk',o,M,out=('c',(0,0,zc)),dens=1.2,glow=1); ch['N']=-ch['N']
    for e in(-1,1):
        x=e*Lx; ring=sh(R)[:,0 if e<0 else -1]; c=np.array([x*.985,0,zc]); g=np.stack([c+(ring-c)*f for f in(1.,.55,0.)]); grid(g,'green','shade',M,out=(e,0,0),dens=2)
    tube([(0,0,z(1088)),(0,0,zc+R)],.007,'brass',o,M,seg=10,ink=0); zt=zc+R; ball(.6*4.2*s,'brass',o,M@T(0,0,zt+.004)@np.diag([1.4,1,.5,1]),seg=16,rows=10,dens=2,ink=0); lathe([(0,z(1047)),(1.3*s,z(1048)),(1.9*s,z(1050)),(1.0*s,z(1052.5)),(1.6*s,zt+.006),(0,zt)],'brass',o,M,seg=16,sm=3,dens=2,ink=0)
    for e in(-1,1): tube([(e*.8*s,0,zt+.012),(e*3.5*s,-.004,zt+.010),(e*6*s,-R*.45,zt-.012)],.0042,'brass',o,M,seg=8,dens=2,ink=0)
    ball(.030,'milk',o,M@T(0,0,zs+.035),seg=18,rows=12,glow=1,ink=0); tube([(0,0,zs),(0,0,zt)],.006,'brass',o,M,seg=8,ink=0)
# ---------- 书堆、摊开的书、纸团 ----------
def stack():
    o='books'; OBJ[o]=dict(sym=[]); f=U(540,1166,H); h=hz(f,1131.5)-H; zt=H+h; F,Rr,L,B=U(540,1131,zt),U(559,1116.5,zt),U(514.5,1117.5,zt),U(534.5,1102.5,zt); c=(F+Rr+L+B)/4; e1=(Rr-F+B-L)/2; e2=(L-F+B-Rr)/2; yaw=np.degrees(np.arctan2(e1[1],e1[0])); w,d=np.linalg.norm(e1[:2]),np.linalg.norm(e2[:2]); OBJ[o]['sym']=[T(*c[:2],0,rz=180)@T(-c[0],-c[1],0),mir(c[:2],yaw)]; z=H
    for i,(m,g) in enumerate((('green',.25),('olive',.23),('red',.24),('red',.28))):
        t=h*g; k=(1.04,1.0,1.03,1.0)[i]; M=T(c[0]+(.006,-.004,.004,0)[i],c[1]+(0,.005,-.004,0)[i],z,rz=yaw+(3,-4,2.5,0)[i]); W_,D_=w*k,d*k; q=.0055
        for zz in(q/2,t-q/2): rbox(W_,D_,q,.0022,m,o,M@T(0,0,zz),dens=1.6)
        # 书脊在左前方，其余三面露出书页
        P=[]; 
        for a in np.radians(np.linspace(-90,90,9)): P.append([-W_/2+.002-np.cos(a)*.010,0,t/2+np.sin(a)*t/2*.98])
        P=np.array(P); grid(np.stack([P+[0,y,0] for y in np.linspace(-D_/2,D_/2,9)],1),m,o,M,out=(-1,0,0),dens=1.6)
        for r_ in(.12,.36,.64,.88): grid(np.stack([P*[1,1,1]+[-.0022,(r_-.5)*D_+y,0] for y in(-.004,0,.004)],1),'gold',o,M,out=(-1,0,0),dens=1.6,ink=0)
        rbox(W_-.022,D_-.016,t-2*q,.002,'pages',o,M@T(.004,0,t/2),skip=('top','bot'),dens=1.6); z+=t
def openbook(name,q,h=.030):
    OBJ[name]=dict(sym=[]); q=c1(q); cs=[U(x,y,H+h*.8) for x,y in q]; c=sum(cs)/4; OBJ[name]['sym']=[T(c[0],c[1],0,rz=180)@T(-c[0],-c[1],0)]
    prof=lambda u:h*(.42+.58*np.sin(np.pi*np.clip(np.abs(u-.5)*2,0,1)**.62))-.0*u; mid=lambda u:np.where(np.abs(u-.5)<.02,.35,1)
    P,u,v=quadgrid([p*[1,1,0]+[0,0,H+.006] for p in cs],36,14); P[...,2]+=prof(u)*mid(u); grid(P,'page',name,out=(0,0,1),dens=2.2)
    for e in(0,1,2,3):   # 书页的四边
        top=[P[0],P[-1],P[:,0],P[:,-1]][e]; low=top.copy(); low[:,2]=H+.005; S=np.stack([top*(1-t)+low*t for t in np.linspace(0,1,4)]); grid(S,'pages',name,out=top.mean(0)*[1,1,0]-c*[1,1,0],dens=2)
    cc=[c+(p-c)*1.045 for p in cs]; Q,_,_=quadgrid([p*[1,1,0]+[0,0,H+.0055] for p in cc],2,2); grid(Q,'leather',name,out=(0,0,1),dens=1); 
    S=np.concatenate([Q[0],Q[1:,-1],Q[-1,::-1][1:],Q[::-1,0][1:]]); grid(np.stack([S,S*[1,1,0]+[0,0,H]]),'leather',name,out=('c',c),dens=1.4,ink=0)
def crumple(x,y,r,name,sd):
    OBJ[name]=dict(sym=[]); x,y=165+x/4,1035+y/4; p=U(x,y+r*.5,H); R=r/pxm(p); OBJ[name]['sym']=about(p); g=np.random.default_rng(sd); D_=nrm(g.normal(size=(26,3))); k=g.uniform(.80,1.08,26)
    fn=lambda N:np.min(np.stack([k[i]/np.maximum(N@D_[i],.25) for i in range(26)]),0).clip(.72,1.18)
    ball(R*.95,'paper',name,T(p[0],p[1],H+R*.82),seg=44,rows=28,fn=fn,dens=2,ink=0)
def ink():
    o='ink'; p=U(225.5,1142,H); s=1/pxm(p); OBJ[o]=dict(sym=about(p)); lathe([(0,.115),(1.6*s,.112),(2.2*s,.104),(1.4*s,.094),(1.5*s,.080),(3.0*s,.070),(5.4*s,.055),(6.4*s,.034),(6.2*s,.010),(5.4*s,0),(0,0)],'amber',o,T(p[0],p[1],H),seg=24,sm=3,dens=1.8,ink=0)
def pens():
    for i,(a,b) in enumerate([((1318,968),(1392,850)),((1335,972),(1425,862)),((1352,975),(1440,885)),((1365,978),(1450,905))]):
        (xa,ya),(xb,yb)=c1([a,b]); A,B=U(xa,ya,H+.006),U(xb,yb,H+.006+.004*(i%2)); tube([A,A*.8+B*.2,A*.3+B*.7,B],[.0012,.0052,.0056,.0050],'brass' if i<3 else 'pages','desk',seg=8,sm=2,ink=0,dens=1.4)
def cup(o,x,y,h0,rc=10.6,rs=17.5,top=None,yb=None):
    "x,y 是杯底中心在图上的位置，h0 是台面高"
    p=U(x,y,h0); s=1/pxm(p); M=T(p[0],p[1],h0); A=about(p,(180,90,270)); OBJ[o]=dict(sym=[T(p[0],p[1],0,rz=180)@T(-p[0],-p[1],0)]); hc=hz((p[0],p[1]),top)-h0; r=rc*s; R=rs*s; w=.004
    lathe([(0,.006),(R*.55,.007),(R*.72,.010),(R*.98,.021),(R,.0225),(R*.985,.019),(R*.72,.005),(R*.5,0),(0,0)],'china',o,M,seg=36,sm=3,sym=A,dens=1.6,ink=0)
    lathe([(r*1.02,hc),(r*.97,hc*.86),(r*.93,hc*.60),(r*.88,hc*.36),(r*.70,hc*.16),(r*.58,.012),(r*.6,.007)],'china',o,M,seg=36,sm=3,sym=A,dens=1.8,ink=0); c=lathe([(r*1.02,hc),(r*.96,hc+.001),(r*.92,hc*.95),(r*.89,hc*.80)],'china',o,M,seg=36,sm=2,dens=1.6,ink=0); c['N']=-c['N']
    lathe([(r*.90,hc*.80),(r*.5,hc*.80),(0,hc*.80)],'coffee',o,M,seg=30,dens=1.6,ink=0); tube([(r*.92,0,hc*.76),(r*1.28,0,hc*.80),(r*1.55,0,hc*.60),(r*1.36,0,hc*.36),(r*.88,0,hc*.32)],.0058,'china',o,M@T(rz=12),seg=9,sm=5,dens=1.6,ink=0)
# ---------- 小圆桌 ----------
def table():
    o='table'; p=U(396,1455,0); h=hz(p,1371); s=1/pxm([p[0],p[1],h]); R=34.5*s; A=about(p); OBJ[o]=dict(sym=[T(p[0],p[1],0,rz=180)@T(-p[0],-p[1],0)]); M=T(p[0],p[1],0); WG['tabletop']=(361,1344,430.5,1412)
    lathe([(R*.965,h),(R*.99,h-.004),(R,h-.014),(R*.985,h-.022),(R*.955,h-.026),(R*.97,h-.034),(R*.94,h-.044),(R*.6,h-.046),(0,h-.046)],'wood',o,M,seg=56,sm=2,sym=A,wg='tabletop')
    q,u,v=quadgrid([(-1,1,0),(1,1,0),(1,-1,0),(-1,-1,0)],24,24); a,b=u*2-1,1-v*2; q[...,0]=a*np.sqrt(1-b*b/2)*R*.967; q[...,1]=b*np.sqrt(1-a*a/2)*R*.967; q[...,2]=h; grid(q,'wood',o,M,out=(0,0,1),ink=0,wg='tabletop')
    zf=.17; lathe([(.05,h-.044),(.056,h-.06),(.032,h-.085),(.024,h-.12),(.030,h-.16),(.044,h-.20),(.046,h-.225),(.030,h-.255),(.024,h-.28),(.036,h-.30),(.046,zf+.05),(.050,zf+.02),(.046,zf-.02),(.036,zf-.05),(.014,zf-.075),(0,zf-.08)],'wood',o,M,seg=26,sm=3,raw=1)
    for k in range(3): tube([(.02,0,zf+.03),(.07,0,zf+.035),(.125,0,zf-.045),(.160,0,.055),(.19,0,.024),(.215,0,.022)],[.030,.031,.026,.021,.022,.020],'wood',o,M@T(rz=-30+120*k),seg=12,sm=4,raw=1)
    cup('cup2',395,1366,h,rc=10.8,rs=17.8,top=1354)
# ---------- 皮椅 ----------
def chair():
    o='chair'; L=dict(btl=(199,1308),btr=(276,1343),brr=(281,1459),brl=(211,1424),fr=(281,1510),fl=(216,1461),ar=(350,1356),al=(272,1308),ff=(347,1474)); keys=list(L)
    def pts(q): 
        x,y,yaw,wd,dp,hb,ha,lean,lg=q; M=T(x,y,0,rz=yaw*57.3); w=wd/2; return xf(M,np.array([[-w,-lean,hb],[w,-lean,hb],[w,0,lg],[-w,0,lg],[w-.05,.04,0],[-w+.05,.04,0],[w,dp,ha],[-w,dp,ha],[w-.05,dp-.04,0]]))
    r=least_squares(lambda q:np.concatenate([((P2(pts(q))-np.array([L[k] for k in keys]))*np.array([1,1,1,1,1,1,.6,.6,.5])[:,None]).ravel(),(np.array(q)[[3,4,5,6,7,8]]-[.62,.60,1.06,.63,.06,.27])*[500,120,160,60,200,90]]),[-.7,-1.2,-.5,.6,.6,1.,.6,.1,.24],x_scale=.1); x,y,yaw,wd,dp,hb,ha,lean,lg=r.x; print('椅子',np.round(r.x,2),'误差',np.abs(P2(pts(r.x))-np.array([L[k] for k in keys])).max(1).round(1))
    M=T(x,y,0,rz=yaw*57.3); w=wd/2; AF['chair']=Warp(M,xf(np.linalg.inv(M),pts(r.x)),[L[k] for k in keys],P2); AF['throw']=AF['throw2']=AF['chair']; OBJ[o]=dict(sym=[mir((x,y),yaw*57.3)]); tk=.115; sl=lean/(hb-lg); hs=ha-.11
    B=M.copy(); S=np.eye(4); S[1,2]=-sl; S[1,3]=sl*lg; B=M@S   # 靠背后仰
    hc=hb-.045; bz=(lg+hc)/2; bh=hc-lg
    rbox(wd-.02,tk,bh,.02,'leather',o,B@T(0,tk/2,bz),n=1)
    def tuft(P):
        P=P.copy(); m=P[...,1]>0; u=P[...,0]/(wd-.17); v=(P[...,2])/(bh*.62); f=np.abs(np.sin(np.pi*(u*2.5+v*2.0)))*np.abs(np.sin(np.pi*(u*2.5-v*2.0))); e=np.clip((.5-np.abs(u))*6,0,1)*np.clip((.5-np.abs(v))*6,0,1); P[...,1]+=np.where(m,(.010+.034*f**.45)*e,0); return P
    zb0,zb1=hs+.02,hb-.10; bh2=zb1-zb0; bh=bh2/.62*1.0
    rbox(wd-.17,.06,bh2,.022,'tan',o,B@T(0,tk+.012,(zb0+zb1)/2),fn=tuft,n=34,skip=('front',),tuft=1)
    rr=.048; tube([(-w-.004,0,0),(-w*.5,0,.003),(0,0,.004),(w*.5,0,.003),(w+.004,0,0)],rr,'tan',o,B@T(0,tk*.52,hc),seg=26,sm=5)
    for s in(-1,1):
        tube([(s*(w-.006),.012,lg+.01),(s*(w-.006),.012,hc)],.0085,'tan',o,B,seg=8,ink=0)
        for t in np.linspace(.03,.97,26): ball(.0068,'brass',o,B@T(s*(w-.030),-.0005,lg+.02+(hc-lg-.05)*t),seg=9,rows=6,ink=0,dens=.7)
        for t in np.linspace(.05,.95,14): ball(.0068,'brass',o,B@T(s*(w-.010),.03+.0*t,lg+.02+(hc-lg-.05)*t),seg=9,rows=6,ink=0,dens=.7)
    for t in np.linspace(.04,.96,20): ball(.0068,'brass',o,B@T((t-.5)*(wd-.05),-.0005,hc-.052),seg=9,rows=6,ink=0,dens=.7)
    rbox(wd-.03,dp-.03,.13,.018,'leather',o,M@T(0,dp/2+.01,lg+.065)); 
    cu=lambda P:P+np.where(P[...,2:]>0,1,0)*np.array([0,0,1.])*(.028*np.clip(1-(P[...,:1]/(w-.09))**2,0,1)*np.clip(1-(P[...,1:2]/((dp-.10)/2))**4,0,1))
    rbox(wd-.20,dp-.10,hs-lg-.12,.035,'tan',o,M@T(0,dp/2+.06,(hs+lg+.12)/2),fn=cu,n=14,tuft=1); ar=.058
    for s in(-1,1):
        X=s*(w-.052); rbox(.092,dp-.02,ha-ar-lg,.014,'leather',o,M@T(X,dp/2+.02,(lg+ha-ar)/2)); tube([(X,.03,ha-ar),(X,dp*.35,ha-ar*.94),(X,dp*.75,ha-ar*.94),(X,dp+.035,ha-ar)],ar,'tan',o,M,seg=26,sm=5)
        lathe([(0,.006),(.020,.006),(.024,.002),(.040,.002),(.044,-.002),(.044,-.01)],'leather',o,M@T(X,dp+.036,ha-ar)@T(rx=-90),seg=24)
        for t in np.linspace(0,1,16,endpoint=False): ball(.0055,'brass',o,M@T(X+.050*np.cos(6.283*t),dp+.036,ha-ar+.050*np.sin(6.283*t)),seg=8,rows=6,ink=0,dens=.7)
        for yy in(.045,dp-.03): p=xf(M,np.array([s*(w-.05),yy,0.])); lathe([(.034,lg+.01),(.036,lg-.01),(.022,lg-.03),(.030,lg-.055),(.037,lg-.09),(.034,lg-.125),(.021,lg-.155),(.027,lg-.17),(.021,.045),(.026,.028),(.022,.004),(0,0)],'wood',o,M@T(s*(w-.05),yy,0),seg=20,sm=3,raw=1,sym=about(p))
    # 搭在扶手上的灰毯
    def throw(s,y0,y1,din,dout,fr):
        n='throw' if s>0 else 'throw2'; OBJ[n]=dict(sym=[mir((x,y),yaw*57.3)]); X=s*(w-.052); rr=ar+.008; a=np.radians(np.linspace(180,0,17)); prof=[(-rr,ha-ar-t) for t in np.linspace(din,0,5)[:-1]]+[(np.cos(t)*rr,ha-ar+np.sin(t)*rr) for t in a]+[(rr+.004+.004*np.sin(t*40),ha-ar-t) for t in np.linspace(0,dout,18)[1:]]; Pr=np.array(prof); yy=np.linspace(y0,y1,22)
        P=np.stack([np.stack([X+s*(Pr[:,0]+.006*np.sin((q-y0)*62)*np.clip((ha-ar-Pr[:,1])/.15,0,1)),np.full(len(Pr),q)+.012*np.sin(Pr[:,1]*14+3),Pr[:,1]],-1) for q in yy],1); g=grid(P,'cloth',n,M,out=('c',(X,(y0+y1)/2,ha-ar-.05)),ink=1); g2=dict(g); g2['P']=g['P']-g['N']*.004; g2['N']=-g['N']; g2['dens']=.5; C.append(g2)
        for j in range(len(yy)-1) if fr else []:
            b=P[-1,j]*.5+P[-1,j+1]*.5; k=.055+.02*rng.random(); tube([b+[0,0,.004],b+[s*.003,.002,-k*.5],b+[s*.004,rng.normal(0,.004),-k]],[.0042,.0036,.0018],'cloth',n,M,seg=6,sm=2,ink=0)
    throw(1,dp*.38,dp*.80,.05,.36,True); throw(-1,dp*.62,dp*.93,.05,.10,False)
    return M
# ---------- 地球仪 ----------
def globe():
    o='globe'; p=U(810,1433,0); M=T(p[0],p[1],0); s=1/pxm([p[0],p[1],.6]); A=about(p); sy=[T(p[0],p[1],0,rz=180)@T(-p[0],-p[1],0),mir(p,0)]; OBJ[o]=dict(sym=sy); p0=U(PX,1433,0); s=1/pxm([p0[0],p0[1],.6]); hr=hz(p0,1313); OF['globe']=OF['ball']=(np.array([p[0]-p0[0],p[1]-p0[1],0.]),np.array([810.-PX,0])); R=65*s; e=1.16; cz=hr+.09; E_=np.diag([1.,1,e,1]); Ri,Ro=66.5*s,81*s; print('地球仪 半径',round(R,2),'环高',round(hr,2)); WG['ball']=(745.5,1229,874.5,1392)
    OBJ['ball']=dict(sym=[mir(p,0),T(p[0],p[1],0,rz=180)@T(-p[0],-p[1],0),mir(p,90)]); fz=T(0,0,cz)@np.diag([1.,1,-1,1])@T(0,0,-cz); OBJ['ball']['sym']+=[fz]+[fz@m for m in OBJ['ball']['sym']]; ball(R,'sea','ball',M@T(0,0,cz)@E_,seg=80,rows=44,dens=1.3,ink=0,wg='ball')
    t=.034; lathe([(Ri,hr-t),(Ri,hr+.0),(Ri+.004,hr+.004),(Ro-.010,hr+.004),(Ro-.002,hr),(Ro,hr-.008),(Ro-.008,hr-t*.55),(Ro-.004,hr-t*.8),(Ro-.014,hr-t),(Ri,hr-t)],'wood',o,M,seg=84,sm=1,sym=A,db=-.3)
    # 经圈：立着的环，朝镜头这一面看得到它的宽边
    a=np.radians(np.linspace(0,360,97)); r0,r1=R+.012,R+.052; w=.014; prof=[(r0,-w),(r1,-w),(r1,w),(r0,w),(r0,-w)]
    for (ra,ya),(rb,yb) in zip(prof[:-1],prof[1:]):
        q=np.stack([np.stack([np.cos(a)*r,np.full(97,yy),np.sin(a)*r],-1) for r,yy in((ra,ya),(rb,yb))]); mid=((ra+rb)/2-(r0+r1)/2,(ya+yb)/2); ref=np.stack([np.cos(a)*mid[0],np.full(97,mid[1]),np.sin(a)*mid[0]],-1); grid(q,'wood',o,M@T(0,0,cz)@E_,out=ref[None].repeat(2,0))
    lathe([(0,.115),(.006,.108),(.011,.090),(.006,.074),(.014,.060),(.016,.046),(.007,.034),(.012,.018),(.020,.006),(.012,-.006),(.008,-.05)],'brass',o,M@T(0,0,cz+r1*e),seg=18,sm=3,dens=1.4,ink=0,sym=A); lathe([(.02,.0),(.03,-.014),(.024,-.032),(0,-.036)],'brass',o,M@T(0,0,cz+R*e+.030),seg=18,sm=2,ink=0)
    rb=46.5/pxm(p); zb=.13; q=cz-r1*e
    lathe([(.0,zb+.03),(rb*.18,zb+.028),(rb*.30,zb+.012),(rb*.34,zb+.016),(rb*.52,zb+.004),(rb*.56,zb+.008),(rb*.74,zb-.006),(rb*.78,zb-.002),(rb*.95,zb-.008),(rb,zb-.018),(rb*.985,zb-.034),(rb*.9,zb-.040),(0,zb-.040)],'wood',o,M,seg=60,sm=2,sym=A)
    lathe([(.030,q+.01),(.040,q-.012),(.022,q-.03),(.020,(q+zb)/2+.04),(.034,(q+zb)/2),(.022,(q+zb)/2-.05),(.030,zb+.07),(.050,zb+.045),(.058,zb+.026)],'wood',o,M,seg=24,sm=3,sym=A); lathe([(.05,zb-.036),(.055,zb-.055),(.03,zb-.08),(0,zb-.085)],'wood',o,M,seg=20,sm=2)
    m_=xf(M,np.array([[-Ro,0,hr],[Ro,0,hr],[0,-Ro,hr],[0,0,cz+r1*e],[0,0,cz+r1*e+.115],[0,-(Ri+Ro)/2,0],[-(Ri+Ro)/2,0,0],[(Ri+Ro)/2,0,0]])); d_=np.array([[730,1313],[890,1313],[810,1368],[810,1218],[810,1210],[810,1486],[741,1437],[881,1437]]); AF['globe']=Warp(I,m_,d_,lambda P:P2(P-OF['globe'][0])+OF['globe'][1])
    rl=(Ri+Ro)/2; H_=hr-t
    for k in range(4):
        N=M@T(rz=-90+90*k)@T(rl,0,0); pp=xf(N,np.zeros(3)); lathe([(.021,H_+.004),(.026,H_-.012),(.014,H_-.03),(.018,H_-.06),(.021,H_-.11),(.013,H_-.16),(.016,H_*.62),(.022,H_*.55),(.024,H_*.52),(.014,H_*.47),(.017,H_*.36),(.013,H_*.24),(.022,.13),(.026,.105),(.016,.08),(.021,.05),(.015,.015),(0,.0)],'wood',o,N,seg=18,sm=3,raw=1); tube([(0,0,zb-.026),(-(rl-rb)*.55,0,zb-.030),(-(rl-rb)-.03,0,zb-.026)],[.012,.010,.013],'wood',o,N,seg=10)
def build():
    zt,zb,b=desk_(); drawer(zt); map_(); lamp(); stack(); ink(); pens()
    openbook('book1',[(212,488),(352,508),(332,652),(168,642)]); openbook('book2',[(172,722),(388,742),(364,912),(140,898)]); openbook('book3',[(1008,292),(1207,308),(1192,440),(978,424)]); crumple(1424,602,12.5,'ball1',3); crumple(1526,606,10.5,'ball2',8)
    cup('cup',545.3,1250,H,rc=11,rs=16.8,top=1231); table(); chair(); globe(); return geo.C
if __name__=='__main__': C=build(); print(len(C),'片',sum((c['P'].shape[0]-1)*(c['P'].shape[1]-1)*2 for c in C),'面')
