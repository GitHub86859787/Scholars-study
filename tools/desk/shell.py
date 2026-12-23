"""书房的墙、天花、书架、花窗、吊灯、壁灯、皮沙发。
尺寸都从原图量（图上像素坐标），再立到真实的位置上；每个面都记着自己在原图里的位置。"""
import numpy as np, cv2, sys, json, time
from cam import *; from geo import *; import geo
from brush import *; from model import Warp,mir,about
sys.path.insert(0,'../room'); import relief as RL
from scipy.optimize import least_squares
R_='../../'; rd=RL.rd; sh=(1672,941); poly=lambda P:RL.poly(sh,P)>.5
def hom(q,p): h=cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(1,0),(1,1),(0,1)])); return lambda X:cv2.perspectiveTransform(np.asarray(X,np.float64).reshape(1,-1,2),h)[0].reshape(np.shape(X))
def ap(H,X): X=np.asarray(X,float); return cv2.perspectiveTransform(X.reshape(1,-1,2),H.astype(np.float64))[0].reshape(X.shape)
def quad(q,nu,nv):
    "四角 左上 右上 右下 左下，按透视铺点"
    H=cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32(q)); return ap(H,np.stack(np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)),-1))
class Wall:
    "一面墙：图上四边形 <-> 真实的长方形；at(图上点, 凸出多少)"
    def __init__(s,name,O,E,Z,q,n):
        s.name=name; s.O=np.array([*O,0.]); e=np.array([*E,0.])-s.O; s.L=np.linalg.norm(e); s.e=e/s.L; s.n=np.array([*n,0.])/np.linalg.norm(n); s.Z=Z; s.H=cv2.getPerspectiveTransform(np.float32(q),np.float32([(0,Z),(s.L,Z),(s.L,0),(0,0)])); s.Hi=np.linalg.inv(s.H); s.q=q
    def sz(s,p): return ap(s.H,p)
    def pic(s,sz): return ap(s.Hi,sz)
    def w(s,sz,d=0.): sz=np.asarray(sz,float); return s.O+sz[...,:1]*s.e+sz[...,1:]*np.array([0,0,1.])+np.asarray(d,float)[...,None]*s.n if np.ndim(d) else s.O+sz[...,:1]*s.e+sz[...,1:]*np.array([0,0,1.])+d*s.n
    def at(s,p,d=0.): return s.w(s.sz(p),d)
    def frame(s): return s.n
def sheet(P,A,mat,out,H=None,**k):
    c=grid(P,mat,k.pop('obj','shell'),out=out,**k); 
    if A is not None: c['A']=np.asarray(A,float)
    c['H']=np.asarray(A if H is None else H,float); return c
def face(W,q,d,nu=2,nv=2,mat='wood',art=None,home=None,**k):
    p=quad(q,nu,nv); return sheet(W.at(p,d),p if art is None else quad(art,nu,nv),mat,W.n,wall=W.name,**k)
def edge(W,l0,d0,l1,d1,mat,out,a0=None,a1=None,m=1,**k):
    "两条折线之间的侧面；没有原画的就补画，在原图角度时缩成一条线"
    l0,l1=np.float64(l0),np.float64(l1); t=np.linspace(0,1,m+1)[:,None,None]; w0,w1=W.at(l0,d0),W.at(l1,d1); P=w0*(1-t)+w1*t; f=lambda a,b:np.float64(a)*(1-t)+np.float64(b)*t
    if a0 is None: return sheet(P,None,mat,out,H=f(l0,l1),wall=W.name,raw=1,**k)
    return sheet(P,f(a0,a1),mat,out,wall=W.name,**k)
def slab(W,q,d,mat='wood',nu=2,nv=2,d0=0.,**k):
    "贴在墙上凸出来的木条、线脚"
    face(W,q,d,nu,nv,mat,**k); c=W.at(np.mean(q,0),(d+d0)/2); q=[*q,q[0]]; k.pop('src',0)
    for a,b in zip(q[:-1],q[1:]): l=np.linspace(a,b,4); edge(W,l,d,l,d0,mat,('c',c),**k)
# ---------- 平面布局：墙脚线从原图的地面反推 ----------
fl=lambda x,y:U(x,y,0)[:2]
BL,BR,LF,RF=fl(385,998),fl(728,998),fl(20,1085),fl(940,1240); YF=-2.07; HR=np.linalg.norm(BR-BL)*640/343
back=Wall('back',BL,BR,HR,[(385,358),(728,358),(728,998),(385,998)],(0,-1))
nl=lambda a,b:(lambda v:(v[1],-v[0]))(np.asarray(b)-np.asarray(a))   # 沿墙走时右手边是屋里
left=Wall('left',LF,BL,HR,[(20,281),(385,358),(385,990),(20,1087)],nl(LF,BL)); right=Wall('right',BR,RF,HR,[(728,358),(940,205),(940,1240),(728,998)],nl(BR,RF))
LE,RE=np.array([-2.35,YF]),np.array([3.1,YF]); lfr=Wall('lfront',LE,LF,HR,[(-460,-150),(20,281),(20,1087),(-460,1900)],nl(LE,LF)); rfr=Wall('rfront',RF,RE,HR,[(940,205),(1420,-300),(1420,2000),(940,1240)],nl(RF,RE))
FS=(2790,2008); frt=Wall('front',RE,LE,HR,[(0,0),(1,0),(1,1),(0,1)],(0,1)); PLAN=np.array([BL,BR,RF,RE,LE,LF])
def backwall():
    W=back; cols=[(391,457),(469,535),(548,614),(628,694)]; rows=[(409,451),(460,503),(512,558),(567,611),(619,663),(672,713),(722,764),(773,862),(873,918)]; xs=[385]+[v for c in cols for v in c]+[708]; y0,y1=409,975; R=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
    for a,b in zip(xs[::2],xs[1::2]): face(W,R(a,b,408,975),.0,1,6)
    ye=[y0]+[v for r in rows for v in r]+[935]
    for a,b in cols:
        for c,d in zip(ye[2::2],ye[3::2]): slab(W,R(a,b,c,d),.012 if d-c<15 else .035)
        for i,(c,d) in enumerate(rows):
            q=R(a,b,c,d); D_=-.24; m=8 if i==7 else 6; art=R(a+m,b-m,c+(m if i!=7 else 5),d-m+1); face(W,q,D_,2,2,art=art); ce=W.at(((a+b)/2,(c+d)/2),D_/2)
            for j in range(4): j2=(j+1)%4; edge(W,np.linspace(q[j],q[j2],3),0,np.linspace(q[j],q[j2],3),D_,'wood',W.at(((a+b)/2,(c+d)/2),D_/2)-W.at((np.array(q[j])+q[j2])/2,D_/2),np.linspace(q[j],q[j2],3),np.linspace(art[j],art[j2],3),m=2)
        # 顶上一排的拱形
        f=face(W,R(a,b,409,451),.0,2,2); mx,hw=(a+b)/2,(b-a)/2; f['cut']=lambda P,p,mx=mx,hw=hw:1-((((p[:,0]-mx)/hw)**2+(np.clip(446-p[:,1],0,99)/35)**2)<1)
        face(W,R(a,b,935,975),0,1,1); m=7; slab(W,R(a+m,b-m,935+m-1,975-m),.018)
    face(W,R(708,728,408,975),0,1,4); slab(W,R(709,727,415,970),.03); slab(W,R(385,728,358,378),.13); slab(W,R(385,728,378,395),.08); slab(W,R(385,728,395,409),.045); slab(W,R(385,728,975,998),.045)
def leftwall():
    W=left; face(W,[(20,281),(385,358),(385,990),(20,1087)],0,8,8,'plaster')
    slab(W,[(20,281),(385,358),(385,372),(20,297)],.12,nu=6); slab(W,[(20,297),(385,372),(385,387),(20,313)],.07,nu=6); slab(W,[(20,1031),(385,957),(385,990),(20,1087)],.05,'stone',nu=6); slab(W,[(20,1028),(385,955),(385,967),(20,1044)],.065,'stone',nu=6)
    for i,(n,q) in enumerate(ITEMS.items()):   # 墙上每张纸都是重画的（posters.py），一张张钉上去
        t=n[0]=='t' or n in('c1','c2','c3'); q=np.float64(q); sz=W.sz(q); im=cv2.imread(f'study/w_{n}.png',-1); im=np.dstack([np.zeros((864,504,3),np.uint8),np.full((864,504),255,np.uint8)]) if im is None else im; d=.010+.003*(n[0]=='n')+.0035*(i%3)*(n[0]=='n') if not t else .006; c=face(W,q,d,6,6,'paper',src='wallall'); a=im[...,3].astype(np.float32)/255; h,w=a.shape; H=cv2.getPerspectiveTransform(np.float32(q),np.float32([(0,0),(w,0),(w,h),(0,h)])); c['poster']=n; c['sz']=(w,h) if not t else (w*3//4,h*3//4); c['cut']=lambda P,p,a=a,H=H,t=t:np.clip((samp(a,(ap(H,p)-.5).astype(np.float32),False)-(.0 if t else .3))*(1.6 if t else 3),0,1); c['noocc']=1
    # 看不见的前半段：同一面墙接着画
    W=lfr; g=W.w(np.stack(np.meshgrid(np.linspace(0,W.L,17),np.linspace(HR,0,13)),-1)); sz=np.stack(np.meshgrid(np.linspace(0,W.L,17),np.linspace(HR,0,13)),-1); H=W.pic(sz); mirr=left.pic(np.stack([left.L-.06-np.abs((sz[...,0]+.62)%1.24-.62),sz[...,1]],-1)); c=sheet(g,mirr,'plaster',W.n,H=H,wall=W.name,src='bgl')
    for z0,z1,d in((HR,HR-.10,.12),(HR-.10,HR-.2,.07)): strip(W,z0,z1,d,'wood')
    strip(W,.28,0,.05,'stone')
def strip(W,z0,z1,d,mat):
    s=np.linspace(0,W.L,9); P=np.stack([W.w(np.stack([s,0*s+z],-1),d) for z in(z0,z1)]); H=np.stack([W.pic(np.stack([s,0*s+z],-1)) for z in(z0,z1)]); sheet(P,None,mat,W.n,H=H,wall=W.name,raw=1)
    for z in(z0,z1): P=np.stack([W.w(np.stack([s,0*s+z],-1),e) for e in(d,0)]); h=W.pic(np.stack([s,0*s+z],-1)); sheet(P,None,mat,(0,0,1 if z==z0 else -1),H=np.stack([h,h]),wall=W.name,raw=1)
WL_o=np.float64([(768,912),(768,760),(768,620),(768,545),(774,500),(788,458),(806,425),(828,407),(846,403)]); WL_i=np.float64([(798,898),(798,760),(798,640),(798,575),(803,525),(813,485),(828,450),(841,425),(852,412)])
WR_o=np.float64([(910,1018),(910,850),(910,700),(910,560),(905,505),(893,465),(877,432),(860,411),(846,403)]); WR_i=np.float64([(909,980),(909,840),(909,700),(909,570),(903,515),(892,472),(878,440),(864,420),(852,412)])
def rightwall():
    W=right; hole=np.concatenate([WL_o,WR_o[::-1]]).astype(np.float32); m=np.zeros((1672*2,941*2),np.uint8); cv2.fillPoly(m,[np.round(hole*2).astype(np.int32)],255); m=m.astype(np.float32)/255
    c=face(W,[(728,358),(940,205),(940,1240),(728,998)],0,10,16); c['cut']=lambda P,p:samp(m,p*2,False)<.5
    N=6; sm=lambda q:smooth(q,3); Lo,Li,Ro,Ri=map(sm,(WL_o,WL_i,WR_o,WR_i)); D_=-.34; mid=W.at((840,700),0)
    ins=lambda q:W.sz(q)*[1,1]  # 窗在墙里的位置
    a,b=ins(Lo),ins(Ro); ctr=(a+b)/2; a2,b2=ctr+(a-ctr)*.95,ctr+(b-ctr)*.95; a2[0,1]+=.05; b2[0,1]+=.05
    t=np.linspace(0,1,9)[None,:,None]; P=W.w(a2[:,None]*(1-t)+b2[:,None]*t,D_); sheet(P,Li[:,None]*(1-t)+Ri[:,None]*t,'sea',W.n,wall=W.name,dens=1.3,nolow=1)
    t=np.linspace(0,1,5)[:,None,None]
    sheet(W.w(a,0)*(1-t)+W.w(a2,D_)*t,Lo*(1-t)+Li*t,'stone',('c',W.w(ctr.mean(0),D_/2)),wall=W.name)
    sheet(W.w(b,0)*(1-t)+W.w(b2,D_)*t,None,'stone',('c',W.w(ctr.mean(0),D_/2)),H=Ro*(1-t)+Ri*t,wall=W.name,raw=1)
    for g in C[-2:]: g['N']=-g['N']
    s0,s1=np.linspace(a[0],b[0],9),np.linspace(a2[0],b2[0],9); sheet(W.w(s0,0)*(1-t)+W.w(s1,D_)*t,np.linspace(Lo[0],Ro[0],9)*(1-t)+np.linspace(Li[0],Ri[0],9)*t,'stone',(0,0,1),wall=W.name)
    # 窗套与尖拱
    def trim(q,w,d,sgn):
        q=np.float64(q); tn=nrm(np.gradient(q,axis=0)); n=np.stack([tn[:,1],-tn[:,0]],-1)*sgn; o=q+n*w; t=np.linspace(0,1,3)[:,None,None]; A=q*(1-t)+o*t; sheet(W.at(A,d),A,'wood',W.n,wall=W.name)
        for l in(q,o): edge(W,l,d,l,0,'wood',('c',W.at(q.mean(0)+n.mean(0)*w/2,d/2)))
    trim(Lo[:-1],19,.06,1); trim(Ro[9:-1],13,.06,-1)
    slab(W,[(745,922),(910,1022),(910,1048),(745,944)],.12,nu=6); q=lambda x0,x1,t0,t1:[(x0,945+(x0-745)*.66+t0*(998+(x0-728)*1.14-945-(x0-745)*.66)) if 0 else (x0,LV(x0,t0)),(x1,LV(x1,t0)),(x1,LV(x1,t1)),(x0,LV(x0,t1))]
    LV=lambda x,t:(946+(x-745)*.64)*(1-t)+(1012+(x-745)*1.12)*t
    for x0,x1 in((752,789),(799,842),(853,904)): slab(W,q(x0,x1,.12,.74),.02)
    slab(W,q(730,938,.86,1.),.05,nu=6); slab(W,[(728,358),(940,205),(940,226),(728,374)],.13,nu=6); slab(W,[(728,374),(940,226),(940,250),(728,392)],.08,nu=6); slab(W,[(912,262),(939,244),(939,1236),(912,1200)],.05,nv=6)
    W=rfr; sz=np.stack(np.meshgrid(np.linspace(0,W.L,17),np.linspace(HR,0,17)),-1); fw=5.45; u=np.stack([(.02+np.clip(sz[...,0]/W.L,0,1)*.30)*FS[0],(1-sz[...,1]/HR)*FS[1]],-1); c=sheet(W.w(sz),u,'wood',W.n,H=W.pic(sz),wall=W.name,src='front'); c['noocc']=1
    W=frt; sz=np.stack(np.meshgrid(np.linspace(0,W.L,33),np.linspace(HR,0,25)),-1); u=np.stack([sz[...,0]/W.L*FS[0],(1-sz[...,1]/HR)*FS[1]],-1); P=W.w(sz); c=sheet(P,u,'wood',W.n,H=P2(P),wall='front',src='front'); c['noocc']=1
# ---------- 天花：主梁与横梁的交点对出透视 ----------
XB=lambda i:.34+.85*(i-2); YB=lambda k:float(BL[1])-.72*k
ys_=[318,277,228,168,100,12]; mx_={0:[None,110,75,38,None,None],1:[289,273,255,234,208,178],2:[441,440,439,438,436,434],3:[595,608,623,641,663,687],4:[746,771,803,841,885,None]}
_w,_p=zip(*[((XB(i),YB(k+1)),(x,ys_[k])) for i,l in mx_.items() for k,x in enumerate(l) if x is not None]); HC,_=cv2.findHomography(np.float64(_w),np.float64(_p)); print('天花误差px',np.abs(ap(HC,_w)-np.float64(_p)).max(0).round(1))
def mirror_in(p):
    x,y=p[...,0],p[...,1]; m=2*936; x=np.mod(x-2,m); x=2+np.where(x>936,m-x,x); return np.stack([x,np.abs(y-2)+2],-1)
def ceiling():
    f=lambda q:ap(HC,q); bw,bh=.085,.066; up=.15
    def flat(x0,x1,y0,y1,z,mat='wood',art=None,nu=2,nv=2,**k):
        g=np.stack(np.meshgrid(np.linspace(x0,x1,nu+1),np.linspace(y0,y1,nv+1)),-1); H=f(g); A=mirror_in(H) if art is None else mirror_in(art(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1))); return sheet(np.concatenate([g,np.full(g.shape[:2]+(1,),z)],-1),A,mat,(0,0,-1),H=H if art is None else art(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)),wall='ceil',**k)
    I0,I1,K0,K1=-1,7,-1,7
    for i in range(I0,I1): flat(XB(i)-bw,XB(i)+bw,YB(K1),YB(K0),HR-.02,nv=14)
    for k in range(K0,K1+1):
        for i in range(I0,I1-1): flat(XB(i)+bw,XB(i+1)-bw,YB(k)-bh,YB(k)+bh,HR)
    for k in range(K0,K1):
        for i in range(I0,I1-1):
            x0,x1,y0,y1=XB(i)+bw,XB(i+1)-bw,YB(k+1)+bh,YB(k)-bh   # y1 靠里
            L=lambda a,b:f(np.stack(np.broadcast_arrays(x0+(x1-x0)*a,y0+(y1-y0)*b),-1).astype(float))
            pu,pv=(.075,.925),(.02,.70); inner=lambda u,v:L((pu[0]+(pu[1]-pu[0])*u)[None,:],(pv[0]+(pv[1]-pv[0])*v)[:,None]); c=flat(x0,x1,y0,y1,HR+up,art=inner,nu=3,nv=3)
            t=np.linspace(0,1,3)
            for (a0,b0,a1,b1,pa0,pb0,pa1,pb1,o) in((0,1,1,1,pu[0],pv[1],pu[1],pv[1],(0,-1,0)),(0,0,0,1,pu[0],pv[0],pu[0],pv[1],(1,0,0)),(1,0,1,1,pu[1],pv[0],pu[1],pv[1],(-1,0,0)),(0,0,1,0,pu[0],pv[0],pu[1],pv[0],(0,1,0))):
                a,b=a0+(a1-a0)*t,b0+(b1-b0)*t; A=np.stack([L(a,b),L(pa0+(pa1-pa0)*t,pb0+(pb1-pb0)*t)]); w=np.stack([x0+(x1-x0)*a,y0+(y1-y0)*b],-1); P=np.stack([np.c_[w,0*t+HR],np.c_[w,0*t+HR+up]]); r=o[1]>0; sheet(P,None if r else mirror_in(A),'wood',o,H=A,wall='ceil',**(dict(raw=1) if r else {}))
def floor():
    x=np.linspace(-2.5,3.2,29); y=np.linspace(2.75,YF,29); g=np.stack(np.meshgrid(x,y),-1); H=P2(np.concatenate([g,np.zeros(g.shape[:2]+(1,))],-1)); A=H.copy(); A[...,0]=2+np.abs(A[...,0]-2); A[...,0]=936-np.abs(936-A[...,0]); A[...,1]=np.clip(A[...,1],0,1668)
    c=sheet(np.concatenate([g,np.zeros(g.shape[:2]+(1,))],-1),A,'floor',(0,0,1),H=H,src='floor'); ct=PLAN.mean(0); pl=(ct+(PLAN-ct)*1.05).astype(np.float32); c['cut']=lambda P,p:inside(pl,P[:,:2])
def inside(pl,q):
    o=np.zeros(len(q),bool); j=len(pl)-1
    for i in range(len(pl)): a,b=pl[i],pl[j]; k=((a[1]>q[:,1])!=(b[1]>q[:,1])); o^=k&(q[:,0]<(b[0]-a[0])*(q[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]); j=i
    return o
# ---------- 单件：各有一个取画的方向 ----------
VIEW={}   # 名字: (真实位置, 图上位置, 每米像素, 横轴, 俯视斜率, 眼睛方向)
def view(n,P0,px,s,e=(1,0,0),tau=0.,n_=(0,-1,0)): VIEW[n]=(np.array(P0,float),np.array(px,float),s,np.array(e,float),tau,nrm(np.array([n_[0],n_[1],tau+0.])))
AF2={}
def art(c,P):
    o=c['obj']
    if o in AF2: return AF2[o](P)
    if o in VIEW: P0,px,s,e,tau,n=VIEW[o]; q=P-P0; return np.stack([px[0]+s*(q@e),px[1]-s*q[:,2]+tau*s*(q@np.array([n[0],n[1],0]))/max(np.hypot(n[0],n[1]),1e-6)],-1)
    return P2(P)
SY={}
from wallitems import Q as ITEMS
def chandelier():
    s=190.; X,Y=XB(2),YB(3); z=lambda y:HR-.02-(y-222)/s; M=T(X,Y,0); tau=.42
    def V(n,dy=0): view(n,(X,Y,z(440)),(441.5,440+dy),s,tau=tau); SY[n]=[mir((X,Y),0)]
    V('cbody'); A=about((X,Y)); L=lambda pr,mat='brass',o='cbody',m=M,**k: lathe([(r/s,z(y)) for r,y in pr],mat,o,m,**{**dict(seg=26,sm=3,ink=0,dens=2.2),**k})
    L([(0,222),(13,224),(14,229),(8,232),(3,236)],sym=A); y=236
    for i in range(11): a=np.linspace(0,2*np.pi,13); q=np.stack([np.cos(a)*3.0/s*(i%2==0),np.cos(a)*3.0/s*(i%2),z(y+4.7)+np.sin(a)*5.6/s],-1); tube(q,1.05/s,'brass','cbody',M,seg=6,sm=1,cap=False,ink=0,dens=2); y+=9.4
    a=np.linspace(0,2*np.pi,25); tube(np.stack([np.cos(a)*8/s,0*a,z(347)+np.sin(a)*8/s],-1),1.6/s,'brass','cbody',M,seg=8,sm=1,cap=False,ink=0,dens=2)
    L([(3,354),(8,357),(14,362),(16.5,369),(14,378),(8,386),(6,392),(10,397),(12,403),(7,410),(14,415),(12,418),(6,421),(8,426),(10.5,436),(8,447),(4,455),(7,459),(13,463),(17.5,470),(18.3,478),(15.5,487),(8,493),(2,495),(1.6,500),(1.6,510),(0,512)],sym=A)
    fix={0:10,180:10,-45:-6,-135:-6,45:-10,135:-10,90:-4}
    for g,dy in fix.items():
        i0=len(C)
        o=f'arm{g}'; V(o,dy); R=T(X,Y,0,rz=g); r=80/s; tube([(p/s,0,z(q)) for p,q in((8,436),(20,424),(33,428),(40,446),(50,462),(64,464),(76,456),(80,444))],np.array([2.6,2.8,3.2,3.4,3.2,2.8,2.4,2.4])/s,'brass',o,R,seg=9,sm=5,ink=0,dens=2.2)
        for p,q,w in((28,444,9),(46,470,8)): a=np.linspace(-.5,4.2,14); rr=np.linspace(w,2.,14)/s; tube(np.stack([p/s+np.cos(a)*rr,0*a,z(q)+np.sin(a)*rr],-1),np.linspace(1.9,1.0,14)/s,'brass',o,R,seg=7,sm=2,ink=0,dens=2)
        Q=R@T(r,0,0); L([(0,440),(4,440.5),(10,439),(10.5,440.5),(6,443),(3,446),(2.5,450),(0,451)],o=o,m=Q,seg=20); L([(0,418),(4.6,418),(5.5,419),(5.6,422),(5.3,440)],'wax',o,Q,seg=16,glow=1); L([(0,405),(1.1,409),(2.2,413.5),(1.8,417),(0,418.5)],'flame',o,Q,seg=10,glow=1)
        if g==0:
            base=C[i0:]; S0=about(xf(Q,np.zeros(3)))
            for c in base[3:]: c['sym']=S0
            for c in base[:3]: c['sym']=[T(X,Y,0,rz=180)@T(-X,-Y,0)]
        else:
            for c,q_ in zip(C[i0:],base): c['same']=q_
def sconce(name,W,x,y,k,dy,plate):
    P0=W.at(plate,.0); s=W.pic(W.sz(np.float64([[x,y]]))+[0,.5])-np.float64([[x,y]]); s=np.linalg.norm(s)/.5; n=W.n; C0=P0+n*.15; view(name,(*C0[:2],P0[2]+(plate[1]-y)/s),(x,y),s,e=(1,0,0)); SY[name]=[mir(C0[:2],0)]; Z=lambda q:P0[2]+(plate[1]-q)/s; u=lambda q:y+(q-690)*k; M=T(C0[0],C0[1],0); L=lambda pr,mat='brass',**a: lathe([(r*k/s,Z(u(q))) for r,q in pr],mat,name,M,seg=22,sm=3,ink=0,dens=2,wall=W.name,**a)
    L([(0,663),(1.2,666),(2,670),(4,673),(11.5,676),(11,679),(8,681),(8,683)]); L([(7.8,683),(7.6,690),(8.6,697),(11,703),(9,706),(4,708)],'lampglass',glow=1); L([(4,706),(5,709),(2.4,713),(3,718),(1.8,724),(3,728),(0,732)])
    q=lambda r,yy:(*(C0[:2]-n[:2]*r),Z(u(yy))); tube([q(0,727),q(.03,732),q(.08,729),q(.11,718),q(.15,714)],[.007,.008,.008,.008,.01],'brass',name,seg=8,sm=4,ink=0,dens=2,wall=W.name); a=np.arctan2(n[1],n[0])*57.3; lathe([(0,.02),(.03,.018),(.045,.006),(.045,0)],'brass',name,T(P0[0],P0[1],Z(u(716)))@T(rz=a)@T(ry=90)@np.diag([1.5,1,1,1]),seg=20,ink=0,dens=2,wall=W.name)
def walllamp():
    W=left; x,y=183.5,436; s=W.Z and np.linalg.norm(W.pic(W.sz(np.float64([[x,y]]))+[0,.5])-np.float64([[x,y]]))/.5; P0=W.at((x,y),.17); view('wlamp',P0,(x,y),s,e=(1,0,0)); SY['wlamp']=[mir(P0[:2],0)]; Z=lambda q:P0[2]+(y-q)/s; M=T(P0[0],P0[1],0); L=lambda pr,mat='brass',**a: lathe([(r/s,Z(q)) for r,q in pr],mat,'wlamp',M,seg=28,sm=3,ink=0,dens=2,wall=W.name,**a)
    L([(0,389),(1.5,391),(3.5,395),(2,399),(3.5,402),(5,405),(12,411),(16,419),(18,428),(21.5,436),(21,438.5)]); c=L([(21,438.5),(17,430),(14,420),(8,413),(0,411)],'lampglass',glow=1); c['N']=c['N']; L([(0,428),(5,431),(7.5,438),(5,445),(2,450),(0,452)],'milk',glow=1); n=W.n
    q=lambda r,yy:(*(P0[:2]-n[:2]*r),Z(yy)); tube([q(0,400),q(.05,393),q(.11,398),q(.17,412)],[.01,.011,.011,.013],'brass','wlamp',seg=8,sm=4,ink=0,dens=2,wall=W.name); a=np.arctan2(n[1],n[0])*57.3; lathe([(0,.02),(.04,.018),(.055,.006),(.055,0)],'brass','wlamp',T(*q(.17,412))@T(rz=a)@T(ry=90),seg=20,ink=0,dens=2,wall=W.name)
def books():
    W=back
    for n,m,sp,fr in(('psychology_book','red',(483,495),(495,520.5)),('philosophy_book','olive',(566,577),(577,600.5)),('sociology_book','green',(640,650),(650,678.5))):
        x0,x1,x2=sp[0],sp[1],fr[1]; yb,yt=858.5,801.5; yaw=np.radians(24 if n[1]!='h' else 30); s=163.3; w=(x2-x1)/s/np.cos(yaw); t=.105 if n[1]!='h' else .09; h=(yb-yt)/s; o=n; SY[o]=[]; c0=W.at((x1,862),-.045); ex=np.array([np.cos(yaw),np.sin(yaw),0])if 1 else 0; ey=np.array([-np.sin(yaw),np.cos(yaw),0]); K_=np.array([0,0,1.]); q=lambda a,b,c:c0+ex*a+ey*b+K_*c
        def F(p,A,mat,out,**k): sheet(np.array([[p[0],p[1]],[p[3],p[2]]]),None if A is None else np.array([[A[0],A[1]],[A[3],A[2]]],float),mat,out,obj=o,wall='back',dens=2.6,**k)
        f=.006; F([q(0,0,h),q(w,0,h),q(w,0,0),q(0,0,0)],[(x1,yt),(x2,yt-.5),(x2,yb-1),(x1,yb)],m,-ey,src=n,cover=n); F([q(0,t,h),q(0,0,h),q(0,0,0),q(0,t,0)],[(x0,yt-.5),(x1,yt),(x1,yb),(x0,yb-1)],m,-ex,src=n,cover=n+'_spine'); F([q(0,t,h),q(w,t,h),q(w,0,h),q(0,0,h)],[(x0+3,797.5),(x2-2,797.5),(x2-.5,yt-.5),(x1,yt)],'pages',K_,src=n)
        z=[(x2,yt),(x2,yt),(x2,yb),(x2,yb)]
        for p,mm,ou in(([q(w,0,h),q(w,t,h),q(w,t,0),q(w,0,0)],'pages',ex),([q(w,t,h),q(0,t,h),q(0,t,0),q(w,t,0)],m,ey)): F(p,None,mm,ou,raw=1,H=np.array([[z[0],z[1]],[z[3],z[2]]],float))
def armchair():
    L=dict(tr=(703,959),tl=(757,985),ar=(657,1012),al=(705,1042),arl=(749,1026),fr=(657,1090),fl=(699,1112),bl=(746,1083)); T_=np.array(list(L.values()),float)
    def pts(q): x,y,yaw,wd,dp,hb,ha,lean=q; w=wd/2; return xf(T(x,y,0,rz=yaw*57.3),np.array([[w,-lean,hb],[-w,-lean,hb],[w,dp,ha],[-w,dp,ha],[-w,.14,ha],[w-.04,dp-.05,0],[-w+.04,dp-.05,0],[-w+.04,.05,0]]))
    r=least_squares(lambda q:np.concatenate([(P2(pts(q))-T_).ravel(),(np.array(q)[3:]-[.56,.55,.95,.55,.10])*[90,90,260,160,200]]),[1.9,1.9,2.6,.5,.5,.9,.5,.1],x_scale=.1); x,y,yaw,wd,dp,hb,ha,lean=r.x; print('沙发',r.x.round(2)); M=T(x,y,0,rz=yaw*57.3); o='armchair'; AF2[o]=Warp(M,xf(np.linalg.inv(M),pts(r.x)),T_,P2); SY[o]=[mir((x,y),yaw*57.3)]; w=wd/2; lg=.17; hs=ha-.13; k=dict(dens=1.7)
    S=np.eye(4); sl=lean/(hb-lg); S[1,2]=-sl; S[1,3]=sl*lg; B=M@S
    rbox(wd,.13,hb-lg,.035,'maroon',o,B@T(0,.065,(hb+lg)/2),n=2,**k); h=hb-hs-.03; wi=wd-.12
    def tuft(P):
        P=P.copy(); m=P[...,1]>0; u=P[...,0]/wi; v=P[...,2]/h; f=np.abs(np.sin(np.pi*(u*2+v*2)))*np.abs(np.sin(np.pi*(u*2-v*2))); e=np.clip((.5-np.abs(u))*8,0,1)*np.clip((.5-np.abs(v))*8,0,1); P[...,1]+=np.where(m,(.006+.022*f**.45)*e,0); return P
    rbox(wi,.06,h,.02,'maroon',o,B@T(0,.14,hs+h/2),fn=tuft,n=26,skip=('front',),tuft=1,**k)
    rbox(wd-.02,dp-.02,hs-lg-.09,.02,'maroon',o,M@T(0,dp/2,(lg+hs-.09)/2),**k); cu=lambda P:P+np.where(P[...,2:]>0,1,0)*np.array([0,0,1.])*(.02*np.clip(1-(P[...,:1]/(w-.07))**2,0,1)*np.clip(1-(P[...,1:2]/(dp/2-.05))**4,0,1)); rbox(wd-.17,dp-.12,.12,.035,'maroon',o,M@T(0,dp/2+.075,hs-.05),fn=cu,n=12,tuft=1,**k)
    for s in(-1,1):
        X=s*(w-.045); rbox(.066,dp-.06,ha-lg-.04,.02,'maroon',o,M@T(X,dp/2+.02,(lg+ha-.04)/2),**k); tube([(X,.10,ha-.035),(X,dp*.5,ha-.035),(X,dp*.85,ha-.038),(X,dp+.01,ha-.055),(X,dp+.02,ha-.12)],[.036,.037,.039,.037,.026],'maroon',o,M,seg=18,sm=4,**k)
        for yy in(.05,dp-.05): lathe([(.030,lg+.02),(.030,lg),(.024,lg-.05),(.018,.04),(.022,.015),(.018,0),(0,0)],'maroon',o,M@T(s*(w-.04),yy,0),seg=14,sm=3,dim=.8,**k)
# ---------- 原画 ----------
def pictures():
    bg=rd('L_bg').copy(); lam=dict(s1=[(731,662),(738,671),(746,676),(743,690),(746,704),(737,713),(738,724),(746,706),(752,712),(751,736),(743,738),(738,732),(730,733),(727,712),(718,704),(721,690),(718,676)],wlamp=[(184,387),(191,398),(202,420),(207,436),(204,441),(188,455),(178,450),(162,441),(161,433),(170,414),(163,405),(172,402),(178,396)]); lam['s2']=[((x-731)*1.13+912,(y-690)*1.13+883) for x,y in lam['s1']]
    im={}; hole=np.zeros(sh,np.uint8)
    for n,p in lam.items(): m=poly(p); im[n]=source(bg,m,4,False); hole|=cv2.dilate(m.astype(np.uint8),np.ones((5,5)))
    # 灯取下来以后，墙上那一块按周围的颜色和颗粒补好
    a=bg[...,:3].copy(); f=cv2.inpaint(a,hole,7,cv2.INPAINT_TELEA); g=np.random.default_rng(2); nz=np.roll(a.astype(np.float32)-cv2.GaussianBlur(a.astype(np.float32),(0,0),5),(70,0),(0,1)); f=np.where(hole[...,None]>0,np.clip(cv2.GaussianBlur(f.astype(np.float32),(0,0),2)+nz*.8,0,255),a).astype(np.float32); one=np.ones(sh,np.float32); im['shell']=im['bgl']=im['floor']=(f,one)
    for n in PO: im[n]=source(PO[n],PO[n][...,3]>150,3,False)
    im['armchair']=source(rd('L_chair'),rd('L_chair')[...,3]>170,5); ch=rd('L_chandelier'); lum=ch[...,:3].max(-1); m=ch[...,3]>150; s_=source(ch,m,3,False)
    for n in VIEW:
        if n=='cbody' or n.startswith('arm'): im[n]=s_
    return im
PO={n:rd('L_'+n) for n in('papers','wall_civilization','wall_cosmos','wall_earth','wall_elements','wall_evolution','wall_human','psychology_book','philosophy_book','sociology_book')}
WALLS=dict(front=frt,back=back,left=left,right=right,lfront=lfr,rfront=rfr)
def build():
    geo.C.clear(); backwall(); leftwall(); rightwall(); ceiling(); floor(); chandelier(); sconce('s1',right,732,690,1.,0,(747,718)); sconce('s2',right,912,883,1.13,0,(929,915)); walllamp(); books(); armchair(); return geo.C
if __name__=='__main__':
    t0=time.time(); dens=float(sys.argv[1]) if len(sys.argv)>1 else 250; C=list(build()); im=pictures(); wood=mkwood(); bg=rd('L_bg').astype(np.float32); TL=dict(wood=wood,brass=mkbrass(),plaster=tile(bg,60,600,330,900,1.5),stone=tile(bg,60,600,330,900,1.5),maroon=tile(rd('L_chair').astype(np.float32),708,985,745,1020))
    import trimesh; B=Brush(C,K['C'],art,im,TL,SY,dens)
    class Eye:   # 每件东西从自己的取画方向看
        pass
    seen0=B.seen
    def seen(P,N,c,k=.003):
        B.eye=K['C'] if c['obj'] not in VIEW else P+VIEW[c['obj']][5]*6; return seen0(P,N,c,k)
    B.seen=seen; print('面片',len(C),round(time.time()-t0,1),'s'); B.run(); print('上色',round(time.time()-t0,1),'s'); A=bleed(layout(C)); print('贴图',A.shape); cv2.imwrite('shell.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA)); ps=[];uv=[];hm=[];hd=[];ix={};n=0
    for c in C:
        if c.get('same') is not None: c['u'],c['v']=c['same']['u'],c['same']['v']
        c=refine(c); P=c['P'].reshape(-1,3); hd.append(proj(K,P)[:,2] if c.get('src')=='floor' or c['obj']=='armchair' else np.full(len(P),-1.)); H=c['H'].reshape(-1,2) if 'H' in c else art(c,P); ps.append(P); uv.append(uvs(c,A.shape[1],A.shape[0])); hm.append(H); t=tris(c,n); p=c['P'].reshape(-1,3); q=t-n; fn=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]); nn=c['N'].reshape(-1,3)[q].sum(1)
        if (fn*nn).sum()<0: t=t[:,::-1]
        ix.setdefault(c.get('wall','free'),[]).append(t.reshape(-1)); n+=len(P)
    np.savez('shell.npz',ps=np.concatenate(ps).astype(np.float32),uv=np.concatenate(uv).astype(np.float32),hm=np.concatenate(hm).astype(np.float32),hd=np.concatenate(hd).astype(np.float32),names=list(ix),**{'ix_'+k:np.concatenate(v).astype(np.uint32) for k,v in ix.items()}); json.dump({k:dict(p=w.O.tolist(),n=w.n.tolist()) for k,w in WALLS.items()}|dict(ceil=dict(p=[0,0,HR+.3],n=[0,0,-1])),open('shell.json','w')); print('顶点',n,{k:len(np.concatenate(v))//3 for k,v in ix.items()},round(time.time()-t0,1),'s')
