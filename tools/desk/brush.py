"""给网格面片上色：看得见的面取原图的画；看不见的先找对称面；再不够就照原图的颜色和笔法补。"""
import numpy as np, cv2, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from geo import nrm,xf
BASE=dict(wood=(88,52,22),leather=(92,56,22),tan=(150,92,34),cloth=(82,86,84),brass=(176,122,34),green=(34,98,52),milk=(255,236,190),paper=(198,178,140),page=(206,188,152),pages=(190,172,138),china=(206,192,170),coffee=(84,50,26),amber=(150,72,22),red=(128,52,40),olive=(112,92,40),gold=(170,130,50),sea=(52,92,66),plaster=(30,27,22),stone=(74,64,66),iron=(40,34,30),maroon=(96,48,34),wax=(240,210,150),flame=(255,240,190),floor=(70,40,18),glass=(120,130,126),bone=(190,170,140),lampglass=(250,186,80),flag=(150,132,108),bronze=(96,66,30))
rg=np.random.default_rng(1)
class HR:
    "重描过的高清画：a 是 k 倍精度的一块，左上角对应原图的 (x,y)；外面当作没画"
    def __init__(s,a,x=0,y=0,k=4): s.a,s.x,s.y,s.k=a,x,y,float(k); s.ndim=a.ndim
    def at(s,p): return ((np.asarray(p,np.float32)-np.float32([s.x,s.y])+.5)*s.k-.5).astype(np.float32)
def samp(t,a,sharp=True):
    if isinstance(t,HR):
        q=t.at(a); o=samp(t.a,q,False)
        if t.ndim==2: h,w=t.a.shape; o=o*((q[:,0]>-1)&(q[:,1]>-1)&(q[:,0]<w)&(q[:,1]<h))
        return o
    if t.ndim==3 and sharp: i=np.floor(a); fr=a-i; a=(i+np.clip((fr-.5)*2.2+.5,0,1)).astype(np.float32)
    n=len(a); w=2048; h=-(-n//w); q=np.zeros((h*w,2),np.float32); q[:n]=a; q=q.reshape(h,w,2); o=cv2.remap(t,q[...,0],q[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return o.reshape((h*w,)+o.shape[2:])[:n]
def mkwood(n=1024,sd=3):
    g=np.random.default_rng(sd); z=lambda sx,sy:(lambda q:q/q.std())(cv2.GaussianBlur(g.normal(size=(n,n)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy)); t=1+.055*z(60,2.0)+.05*z(14,1.2)+.05*z(1.3,1.3)+.05*z(90,40); ink=np.zeros((n,n),np.float32); gd=ink.copy()
    for i in range(46):
        x,y=g.uniform(0,n,2); p=[(x,y)]; a=g.choice([0,0,0,np.pi/2.3,-np.pi/2.6])
        for _ in range(int(g.integers(4,16))): a2=a+g.normal(0,.35); x+=np.cos(a2)*13; y+=np.sin(a2)*13; p.append((x,y))
        p=np.round(np.array(p)*8).astype(np.int32); cv2.polylines(ink,[p],False,float(g.uniform(.35,.8)),2,cv2.LINE_AA,3)
        if g.random()<.35: cv2.polylines(gd,[p+[0,18]],False,float(g.uniform(.2,.6)),2,cv2.LINE_AA,3)
    gd*=np.clip(z(6,6),0,1); return np.repeat((t*(1-ink)+gd*1.1)[...,None],3,2)*np.where(gd[...,None]>.1,np.array([1.1,1.,.8]),1).astype(np.float32)
def mkbrass(n=512,sd=9):
    '铜件的笔触：细墨线、金色小点和大块明暗'
    g=np.random.default_rng(sd); z=lambda sx,sy:(lambda q:q/q.std())(cv2.GaussianBlur(g.normal(size=(n,n)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy)); t=.78+.20*z(16,7)+.10*z(4,3)+.09*z(1,1); ink=np.zeros((n,n),np.float32); gd=ink.copy()
    for i in range(150):
        x,y=g.uniform(0,n,2); a=g.uniform(0,3.14); p=[(x,y)]
        for _ in range(int(g.integers(3,8))): a+=g.normal(0,.5); x+=np.cos(a)*6; y+=np.sin(a)*4; p.append((x,y))
        p=np.round(np.array(p)*8).astype(np.int32); cv2.polylines(ink,[p],False,float(g.uniform(.4,.85)),2,cv2.LINE_AA,3)
        if g.random()<.6: cv2.polylines(gd,[p+[0,20]],False,float(g.uniform(.4,1)),2,cv2.LINE_AA,3)
    return ((np.clip(t,.25,1.5)*(1-ink))[...,None]*np.ones(3)+(gd*np.clip(z(3,3)*.7+.5,0,1))[...,None]*np.array([1.0,.95,.7])).astype(np.float32)
def tile(im,x0,y0,x1,y1,up=2.2):
    p=im[y0:y1,x0:x1,:3].astype(np.float32); lo=cv2.GaussianBlur(p,(0,0),9); d=(p+6)/(lo+6); d=np.vstack([np.hstack([d,d[:,::-1]]),np.hstack([d,d[:,::-1]])[::-1]]); return cv2.resize(d,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
def source(im,mask,lim=6,erode=True):
    "一层画：颜色向外借几个像素，再远算没画"
    m=mask.astype(np.uint8); m=cv2.erode(m,np.ones((3,3))) if erode and m.sum()>500 else m; d,lab=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(m); q=np.zeros(lab.max()+1,int); q[lab[ys,xs]]=np.arange(len(ys)); j=q[lab]; return im[ys[j],xs[j],:3].astype(np.float32),np.clip((lim+2.5-d)/2.5,0,1).astype(np.float32)
def exact(A,x,y):
    "网格顶点的值插到每个贴图点。不能用 cv2.remap：它只有 1/32 格的精度，大面上会出方块"
    A=np.asarray(A,np.float64); h,w=A.shape[:2]; f=lambda t,n:(lambda t:(lambda i:(i,t-i))(np.minimum(t.astype(int),max(n-2,0))))(np.clip(t.astype(np.float64),0,n-1)); (i,u),(j,v)=f(x,w),f(y,h); i1,j1=np.minimum(i+1,w-1),np.minimum(j+1,h-1); e=(None,)*(A.ndim-2); u=u[(slice(None),)+e]; v=v[(slice(None),None)+e]; R=A[:,i]*(1-u)+A[:,i1]*u; return (R[j]*(1-v)+R[j1]*v).astype(np.float32)
def tris(c,n=0):
    h,w=c['P'].shape[:2]; i=np.arange(h*w).reshape(h,w)+n; a,b,e,f=i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:]; return np.stack([a,b,e,b,f,e],-1).reshape(-1,3)
def lowf(col,w):
    o=None; h,wd=w.shape
    for s in(6,22,70,220):
        s=min(s,max(h,wd)*.8+1); k=min(1.,8/s); sz=(max(2,int(wd*k)),max(2,int(h*k))); g=max(s*k,.6); a=cv2.GaussianBlur(cv2.resize(col*w[...,None],sz,interpolation=cv2.INTER_AREA),(0,0),g); b=cv2.GaussianBlur(cv2.resize(w,sz,interpolation=cv2.INTER_AREA),(0,0),g); a=cv2.resize(a,(wd,h)); b=cv2.resize(b,(wd,h))
        if o is None: o=np.zeros_like(col); W=np.zeros_like(w)
        q=(1-W)*np.clip(b*6-.05,0,1); o+=q[...,None]*a/np.maximum(b,1e-4)[...,None]; W+=q
    return o,W
class Brush:
    def __init__(s,C,eye,art,IM,TL,sym,dens,off={},block=(),ink=1.,cth=.12):
        "art(c,P)->原图坐标；IM[obj]=(颜色,可信)；sym[obj]=对称变换；block=额外遮挡面片；透明的面片（cut）不参与遮挡"
        s.C,s.eye,s.art,s.IM,s.TL,s.sym,s.D,s.off,s.ink,s.cth=C,np.asarray(eye,float),art,IM,TL,sym,dens,off,ink,cth; V=[];F=[];n=0
        for c in list(C)+list(block):
            if c.get('cut') is not None or c.get('ghost') or c.get('wall')=='ceil': continue
            F.append(tris(c,n)); V.append(c['P'].reshape(-1,3)); n+=c['P'].shape[0]*c['P'].shape[1]
        s.RI=RayMeshIntersector(trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False))
    def occl(s,P,D,far=None):
        o=np.zeros(len(P),bool)
        for i in range(0,len(P),400000):
            q=slice(i,i+400000)
            if far is None: o[q]=s.RI.intersects_any(P[q],D[q])
            else: _,ray,loc=s.RI.intersects_id(P[q],D[q],return_locations=True,multiple_hits=False); d=np.linalg.norm(loc-P[q][ray],axis=1); t=np.zeros(len(P[q]),bool); t[ray[d<far]]=True; o[q]=t
        return o
    def seen(s,P,N,c,k=.003):
        v=s.eye+s.off.get(c['obj'],0)-P; L=np.linalg.norm(v,axis=1); v/=L[:,None]; cs=(v*N).sum(1); w=np.clip((cs-c.get('cth',s.cth))/.22,0,1); w=w*w*(3-2*w); ok=np.nonzero(w>0)[0]
        if len(ok) and not c.get('noocc'): w[ok[s.occl(P[ok]+N[ok]*k,v[ok],L[ok].min()*.995 if len(ok)<1 else None)]]=0
        return w
    def look(s,c,P,N):
        w=s.seen(P,N,c); a=s.art(c,P).astype(np.float32); im,val=s.IM[c.get('src',c['obj'])]; return np.clip(samp(im,a),0,255),w*samp(val,a)
    def ambient(s,P,N,k=20,far=.55):
        a=np.zeros(len(P))
        for _ in range(k): d=nrm(N+nrm(rg.normal(size=P.shape))*.98); a+=~s.occl(P+N*.002,d,far)
        return a/k
    def run(s):
        res=[]; stat={}
        for c in s.C:
            if c.get('same') is not None: continue
            k=s.D*c.get('dens',1); c['tw'],c['th']=c['sz'] if 'sz' in c else (max(6,int(np.ceil(c['w']*k))),max(4,int(np.ceil(c['h']*k)))); h,w=c['th'],c['tw']; gy,gx=c['P'].shape[:2]
            def arc(ax): d=np.linalg.norm(np.diff(c['P'],axis=ax),axis=-1).max(1-ax); q=np.r_[0,np.cumsum(d+1e-7)]; return q/q[-1]
            c['u'],c['v']=arc(1),arc(0); MX,MY=np.meshgrid(np.interp((np.arange(-2,w+2)+.5)/w,c['u'],np.arange(gx)).astype(np.float32),np.interp((np.arange(-2,h+2)+.5)/h,c['v'],np.arange(gy)).astype(np.float32)); g=lambda A:exact(A,MX[0],MY[:,0]); P=g(c['P']).reshape(-1,3).astype(float); N=nrm(g(c['N']).reshape(-1,3).astype(float)); S=(h+4,w+4); m=c['mat']; n=len(P)
            Ag=g(c['A']).reshape(-1,2).astype(np.float32) if 'A' in c else None
            if c.get('raw'): W=np.zeros(n); acc=np.zeros((n,3))
            elif Ag is not None: im,val=s.IM[c.get('src',c['obj'])]; W=samp(val,Ag).astype(float); acc=np.clip(samp(im,Ag),0,255)*W[:,None]
            else:
                col,W=s.look(c,P,N); acc=col*W[:,None]
                for M in ([] if c.get('nosym') else c.get('sym',[])+s.sym.get(c['obj'],[])):
                    if W.min()>.98: break
                    q=np.nonzero(W<.98)[0]; a,b=s.look(c,xf(M,P[q]),nrm(N[q]@M[:3,:3].T)); b=b*(1-W[q]); acc[q]+=a*b[:,None]; W[q]+=b
            acc=acc.reshape(S+(3,)); W=W.reshape(S); ao=np.ones(S)
            if W.min()<.98:
                st=max(1,int(np.sqrt(h*w/2500))) if h*w>4000 else 2; st=min(st,8); a=s.ambient(P.reshape(S+(3,))[::st,::st].reshape(-1,3),N.reshape(S+(3,))[::st,::st].reshape(-1,3)).reshape(MX[::st,::st].shape); ao=cv2.resize(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0),(S[1],S[0]))
            lit=np.maximum((.42+.38*np.clip(N[:,2]*.5+.5,0,1)+.42*np.clip(N@nrm(np.array([-.45,-.35,.82])),0,1)).reshape(S)*(.42+.58*ao),.36); f=np.array(BASE[m],np.float32)*(lit[...,None] if not c.get('glow') else np.ones(S+(1,))); t=s.TL.get(m)
            if t is not None:
                a,b=rg.integers(0,t.shape[1]),rg.integers(0,t.shape[0]); yy,xx=np.mgrid[0:S[0],0:S[1]]
                if m=='wood' and S[0]>S[1]*1.3: yy,xx=xx,yy
                f=f*t[(yy+b)%t.shape[0],(xx+a)%t.shape[1]]
            elif not c.get('glow'): f=f*(1+rg.normal(0,.04,S+(1,)))
            if m=='pages': ax=np.arange(S[0])[:,None] if S[0]<S[1] else np.arange(S[1])[None]; f=f*(1-.16*((ax//2)%3==0))[...,None]
            if not c.get('raw'):
                q=W>.8
                if q.sum()>30: stat.setdefault((c['obj'],m),[]).append((np.percentile((acc/np.maximum(W,1e-3)[...,None])[q],72 if m=='tan' else 50,0),np.median(f[q],0),q.sum()))
            al=np.ones(S,np.float32)
            if c.get('cut') is not None: al=np.clip(c['cut'](P,Ag if Ag is not None else s.art(c,P)),0,1).reshape(S)
            res.append((c,acc,W,f,lit,S,al))
        gain={k:np.clip(sum(a*n for a,b,n in v)/np.maximum(sum(b*n for a,b,n in v),1e-3),.12,4.) for k,v in stat.items()}; mg={}
        for (o,m),g in gain.items(): mg.setdefault(m,[]).append(g)
        for c,acc,W,f,lit,S,al in res:
            m=c['mat']; g=gain.get((c['obj'],m)); g=np.mean(mg[m],0) if g is None and m in mg else (np.ones(3) if g is None else g); h,w=S[0]-4,S[1]-4
            if not c.get('glow'): f=f*g*c.get('dim',1.)
            if W.max()>.5 and W.min()<.98 and not c.get('nolow'): lp,lw=lowf((acc/np.maximum(W,1e-3)[...,None]).astype(np.float32),(W*(W>.5)).astype(np.float32)); lf=cv2.GaussianBlur(f.astype(np.float32),(0,0),8); f=f*(1+lw[...,None]*(np.clip((lp+4)/(lf+4),.3,2.4)-1))
            k=s.D*c.get('dens',1)/430
            if c.get('tuft') and min(S)>30:
                v_,u_=np.mgrid[0:S[0],0:S[1]].astype(np.float32); nu=max(2,round(c['w']/.15)); nv=max(2,round(c['h']/.15)); a=u_/S[1]*nu; b=v_/S[0]*nv; d1=np.abs((a+b+.5)%1-.5); d2=np.abs((a-b+.5)%1-.5); px=S[1]/nu/1.45; d=np.minimum(d1,d2)*px; q=max(k,.5); f=f*(.62+.62*np.clip(d/(px*.42),0,1)**.7)[...,None]*(1-.55*np.clip(2.2*q-d,0,1))[...,None]; f=np.where((np.hypot(d1,d2)*px<3.0*q)[...,None],np.array(BASE[m])*1.15,f)
            if c.get('ink',1) and s.ink and W.min()<.98:
                q=max(k,.55); yy=np.minimum(np.arange(-2,h+2)+.5,h-.5-np.arange(-2,h+2)); xx=np.minimum(np.arange(-2,w+2)+.5,w-.5-np.arange(-2,w+2)); d=np.minimum.outer(np.maximum(yy,0),np.maximum(xx,0))/q; nz=cv2.GaussianBlur(rg.normal(size=S).astype(np.float32),(0,0),5*q+1); nz/=nz.std()+1e-6; f=f*(1-.85*np.clip(2.3-d,0,1)[...,None])+(np.clip(1.4-np.abs(d-3.4),0,1)*np.clip(nz*.9+.15,0,1)*np.clip(lit,.2,1))[...,None]*np.array([120,72,18])*(.75*c.get('dim',1.) if m in('wood','leather','tan') else .1)
            c['img']=np.clip(np.dstack([acc+f*(1-W)[...,None],al*255]),0,255).astype(np.uint8); c['cov']=float((W>.5).mean())
def layout(C,Wd=4096):
    L=[c for c in C if c.get('same') is None]
    for c in L:   # 又高又瘦的横过来放，省地方
        c['rot']=c['th']>c['tw']*1.2 and c['th']>120
    sky=[(0,0,Wd)]; H=0   # 天际线排法：每块放到能放下的最低处
    for c in sorted(L,key=lambda c:-(c['tw'] if c['rot'] else c['th'])):
        w,h=(c['th'],c['tw']) if c['rot'] else (c['tw'],c['th']); w+=4; h+=4; best=None
        for i,(x,_,_) in enumerate(sky):
            if x+w>Wd: break
            y=0; k=i; e=x
            while e<x+w: y=max(y,sky[k][1]); e=sky[k][0]+sky[k][2]; k+=1
            if best is None or (y,x)<best: best=(y,x)
        y,x=best; c['ax'],c['ay']=x,y; H=max(H,y+h); o=[]
        for a,b,l in sky:
            if a<x: o.append((a,b,min(l,x-a)))
            if a+l>x+w: q=max(a,x+w); o.append((q,b,a+l-q))
        o.append((x,y+h,w)); o.sort(); m=[o[0]]
        for a,b,l in o[1:]:
            if m[-1][1]==b: m[-1]=(m[-1][0],b,m[-1][2]+l)
            else: m.append((a,b,l))
        sky=m
    A=np.zeros((H,Wd,4),np.uint8)
    for c in L: i=np.rot90(c['img'],-1) if c['rot'] else c['img']; A[c['ay']:c['ay']+i.shape[0],c['ax']:c['ax']+i.shape[1]]=i
    return A
def bleed(A):
    '透明处填上邻近颜色，边缘不发黑'
    m=(A[...,3]>8).astype(np.uint8); d,lab=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(m); q=np.zeros(lab.max()+1,int); q[lab[ys,xs]]=np.arange(len(ys)); j=q[lab]; o=A.copy(); o[...,:3]=A[ys[j],xs[j],:3]; return o
def uvs(c,Wd,H):
    c=c if c.get('same') is None else c['same']; u,v=np.meshgrid(c['u'],c['v']); a,b=2+u*c['tw'],2+v*c['th']
    if c['rot']: a,b=(c['th']+4)-b,a
    return np.stack([(c['ax']+a)/Wd,(c['ay']+b)/H],-1).reshape(-1,2)
