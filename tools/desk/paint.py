import numpy as np, cv2, json, time, sys
sys.path.insert(0,'../room'); import relief as RL
import model; from model import *; import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
t0=time.time(); C=build(); DENS=float(sys.argv[1]) if len(sys.argv)>1 else 430
R_='../../'; rd=RL.rd; sh=(1672,941); G=lambda m:m.astype(bool)
dk,cel,mp,bg=rd('L_desk'),rd('L_celestial'),rd('L_world_map'),rd('L_bg')
pol=lambda P:RL.poly(sh,P)>.5
cuts=np.load('cuts.npz'); al=dk[...,3]>200
# ---------- 每件东西在原图里的范围 ----------
it=dict(lamp=G(cuts['lamp'])&~pol([(230,1040),(300,1040),(300,1089),(230,1089)]),books=pol(c1([(1385,325),(1480,262),(1580,315),(1592,440),(1500,532),(1382,455)])),cup=pol(c1([(1455,830),(1475,765),(1555,760),(1590,840),(1575,895),(1515,905),(1462,885)])),
 book1=pol(c1([(208,485),(355,502),(338,655),(162,648)])),book2=pol(c1([(170,715),(392,738),(368,915),(135,902)])),book3=pol(c1([(1003,287),(1212,306),(1196,443),(973,428)])),
 ball1=pol(c1([(1362,590),(1425,540),(1478,570),(1470,630),(1415,655),(1365,640)])),ball2=pol(c1([(1482,590),(1525,562),(1570,585),(1560,640),(1500,645)])),ink=pol(c1([(215,350),(240,330),(262,355),(265,400),(240,408),(214,398)])),
 shade=pol([(238,1048),(292,1048),(292,1088.5),(238,1088.5)])&G(cuts['lamp']),table=G(cuts['table']),drawer=G(cuts['drawer']),chair=G(cuts['chair']))
bgr=cv2.cvtColor(dk[...,:3],cv2.COLOR_RGB2HSV); gray=(bgr[...,1]<115)&(bgr[...,2]>28); thr=pol(c2([(405,350),(560,235),(612,260),(622,560),(600,650),(465,680),(440,400)])); it['throw']=thr&(cv2.morphologyEx((gray&thr).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7)))>0); th2=pol(c2([(225,120),(300,35),(335,45),(330,95),(270,145)])); it['throw2']=th2
it['cup2']=pol(c2([(740,300),(765,215),(860,212),(870,290),(890,300),(850,350),(780,350)])); it['table']&=~it['cup2']; it['table']&=(np.mgrid[0:sh[0],0:sh[1]][0]<1409)|pol([(388,1400),(404,1400),(405,1490),(387,1490)]); it['chair']&=pol(c2([(12,60),(60,32),(340,178),(520,235),(600,198),(662,230),(662,480),(610,490),(455,590),(358,662),(78,518)]))|pol(c2([(338,640),(385,640),(385,870),(340,870)]))|pol(c2([(80,510),(130,540),(130,670),(82,670)])); it['chair']&=~(it['throw']|th2)
body=pol([(172,1300),(201,1104),(571,1104),(589,1300),(586,1340),(576,1348),(573,1412),(545,1412),(545,1346),(216,1346),(214,1412),(188,1412),(186,1346),(175,1338)])&al
low=it['table']|it['drawer']|it['chair']|it['throw']|it['throw2']|it['cup2']; up=np.zeros(sh,bool)
for k in 'lamp shade books cup book1 book2 book3 ball1 ball2 ink'.split(): up|=it[k]
omap=pol(c1([(436,450),(1305,452),(1310,1026),(1100,1030),(318,1026),(400,690)])); it['desk']=body&~cv2.dilate((up|low|omap).astype(np.uint8),np.ones((3,3))).astype(bool); it['map']=mp[...,3]>140
ca=cel[...,3]>150; bl=pol(cg([(1140,430),(1150,330),(1200,230),(1280,165),(1390,140),(1500,165),(1580,230),(1640,350),(1645,460),(1600,540),(1520,600),(1390,630),(1260,605),(1180,540)]))|pol(cg([(1190,662),(1250,692),(1390,712),(1530,692),(1585,662),(1540,735),(1470,772),(1390,786),(1300,768),(1230,722)])); bl&=~pol(cg([(1362,60),(1422,60),(1424,205),(1360,205)])); bl&=~pol(cg([(1378,660),(1404,660),(1404,800),(1378,800)])); it['ball']=bl&ca; it['globe']=ca&~cv2.dilate(bl.astype(np.uint8),np.ones((3,3))).astype(bool)
src={k:dk for k in it}; src.update(map=mp,ball=cel,globe=cel)
IM={}
for k,m in it.items():   # 轮廓外只借最近的几个像素，再远就算“原图没画”
    m=m&(src[k][...,3]>120); m=cv2.erode(m.astype(np.uint8),np.ones((5,5)))>0 if k=='chair' else m; er=cv2.erode(m.astype(np.uint8),np.ones((3,3))) if m.sum()>500 and k not in('desk','map') else m.astype(np.uint8); d,lab=cv2.distanceTransformWithLabels(1-er,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(er); q=np.zeros(lab.max()+1,int); q[lab[ys,xs]]=np.arange(len(ys)); j=q[lab]; im=src[k][ys[j],xs[j],:3].astype(np.float32); lim={'desk':2.5,'map':3,'chair':4,'table':8,'globe':6,'throw':12,'throw2':8}.get(k,7); IM[k]=(im,np.clip((lim+2.5-d)/2.5,0,1).astype(np.float32),m)
# ---------- 从原图取底纹 ----------
def tile(im,x0,y0,x1,y1,n=512,up=2.2,amp=1.):
    p=im[y0:y1,x0:x1,:3].astype(np.float32); lo=cv2.GaussianBlur(p,(0,0),9); d=(p+6)/(lo+6); d=1+(d-1)*amp; d=np.vstack([np.hstack([d,d[:,::-1]]),np.hstack([d,d[:,::-1]])[::-1]]); return cv2.resize(d,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
def mkwood(n=1024,sd=3):
    g=np.random.default_rng(sd); z=lambda sx,sy:(lambda q:q/q.std())(cv2.GaussianBlur(g.normal(size=(n,n)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)); t=1+.055*z(60,2.0)+.05*z(14,1.2)+.05*z(1.3,1.3)+.05*z(90,40); ink=np.zeros((n,n),np.float32); gd=ink.copy()
    for i in range(46):
        x,y=g.uniform(0,n,2); p=[(x,y)]; a=g.choice([0,0,0,np.pi/2.3,-np.pi/2.6])
        for _ in range(int(g.integers(4,16))): a2=a+g.normal(0,.35); x+=np.cos(a2)*13; y+=np.sin(a2)*13; p.append((x,y))
        p=np.round(np.array(p)*8).astype(np.int32); cv2.polylines(ink,[p],False,float(g.uniform(.35,.8)),2,cv2.LINE_AA,3)
        if g.random()<.35: cv2.polylines(gd,[p+[0,18]],False,float(g.uniform(.2,.6)),2,cv2.LINE_AA,3)
    gd*=np.clip(z(6,6),0,1); return np.repeat((t*(1-ink)+gd*1.1)[...,None],3,2)*np.where(gd[...,None]>.1,np.array([1.1,1.,.8]),1).astype(np.float32)
wood=mkwood(); leath=tile(dk,204,1360,268,1412); clot=tile(dk,318,1375,340,1425); TL=dict(wood=wood,leather=leath,tan=leath,cloth=clot); print('底纹',{k:v.shape for k,v in TL.items()})
BASE=dict(wood=(88,52,22),leather=(92,56,22),tan=(150,92,34),cloth=(82,86,84),brass=(176,122,34),green=(34,98,52),milk=(255,236,190),paper=(198,178,140),page=(206,188,152),pages=(190,172,138),china=(206,192,170),coffee=(84,50,26),amber=(150,72,22),red=(128,52,40),olive=(112,92,40),gold=(170,130,50),sea=(52,92,66))
# ---------- 场景（求遮挡和环境光） ----------
V=[];F=[];own=[];n=0
for c in C:
    h,w=c['P'].shape[:2]; i=np.arange(h*w).reshape(h,w)+n; a,b,e,f=i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:]; t=np.concatenate([np.stack([a,b,e],-1).reshape(-1,3),np.stack([b,f,e],-1).reshape(-1,3)]); V.append(c['P'].reshape(-1,3)); F.append(t); n+=h*w
fl=np.array([[-9,-9,0],[9,-9,0],[9,9,0],[-9,9,0.]]); V.append(fl); F.append(np.array([[0,1,2],[0,2,3]])+n); mesh=trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False); RI=RayMeshIntersector(mesh)
def occl(P,Dv,far=None):
    o=np.zeros(len(P),bool)
    for i in range(0,len(P),400000):
        s=slice(i,i+400000)
        if far is None: o[s]=RI.intersects_any(P[s],Dv[s])
        else:
            _,ray,loc=RI.intersects_id(P[s],Dv[s],return_locations=True,multiple_hits=False); d=np.linalg.norm(loc-P[s][ray],axis=1); q=np.zeros(len(P[s]),bool); q[ray[d<far]]=True; o[s]=q
    return o
KEY=np.array([-.62,.42,1.32])   # 台灯的位置附近
rg=np.random.default_rng(1)
def ambient(P,N,k=20,far=.55):
    a=np.zeros(len(P))
    for _ in range(k): d=nrm(rg.normal(size=P.shape)); d=nrm(N+d*.98); a+=~occl(P+N*.002,d,far)
    return a/k
def light(P,N):
    l=np.array([-.45,-.35,.82]); hemi=.42+.38*np.clip(N[:,2]*.5+.5,0,1); return hemi+.42*np.clip(N@nrm(l),0,1)
# ---------- 排版 ----------
for c in C:
    k=DENS*c.get('dens',1); c['tw'],c['th']=max(6,int(np.ceil(c['w']*k))),max(4,int(np.ceil(c['h']*k)))
def layout(Wd):
    x=y=row=0
    for c in sorted(C,key=lambda c:-c['th']):
        w,h=c['tw']+4,c['th']+4
        if x+w>Wd: x=0; y+=row; row=0
        c['ax'],c['ay']=x+2,y+2; x+=w; row=max(row,h)
    return y+row
AW=4096; AH=layout(AW); print('贴图',AW,AH,round(time.time()-t0,1),'s'); atlas=np.zeros((AH,AW,3),np.float32)
warp={}
for g,(x0,y0,x1,y1) in WG.items():
    p=np.concatenate([(P2(c['P'].reshape(-1,3)) if c['obj'] not in OF else P2(c['P'].reshape(-1,3)-OF[c['obj']][0])+OF[c['obj']][1]) for c in C if c.get('wg')==g]); a,b=p.min(0),p.max(0); warp[g]=(a,b,np.array([x0,y0]),np.array([x1,y1]))
def uvart(c,P):
    of=OF.get(c['obj']); p=P2(P) if of is None else P2(P-of[0])+of[1]; g=c.get('wg')
    if g: a,b,c0,d=warp[g]; return c0+(p-a)/(b-a)*(d-c0)
    if c['obj'] in AF: return AF[c['obj']](P)
    return p
def samp(t,a):
    if t.ndim==3: i=np.floor(a); fr=a-i; a=(i+np.clip((fr-.5)*2.2+.5,0,1)).astype(np.float32)
    n=len(a); w=2048; h=-(-n//w); q=np.zeros((h*w,2),np.float32); q[:n]=a; q=q.reshape(h,w,2); o=cv2.remap(t,q[...,0],q[...,1],cv2.INTER_LINEAR); return o.reshape((h*w,)+o.shape[2:])[:n]
def look(c,P,N):
    "从原图镜头看过去：颜色与可信度"
    v=K['C']+(OF[c['obj']][0] if c['obj'] in OF else 0)-P; dist=np.linalg.norm(v,axis=1); v/=dist[:,None]; cs=(v*N).sum(1); w=np.clip((cs-(.20 if c['obj']=='ball' else .12))/.22,0,1); w=w*w*(3-2*w); ok=np.nonzero(w>0)[0]
    if len(ok): w[ok[occl(P[ok]+N[ok]*.003,v[ok])]]=0
    a=uvart(c,P).astype(np.float32); im,val,_=IM[c['obj']]; m=lambda t:samp(t,a); return np.clip(m(im),0,255),w*m(val)
def lowf(col,w):
    "只用可信处的颜色，推出整片的明暗走势"
    o=None; W=0; h,wd=w.shape
    for s in(6,22,70,220):
        s=min(s,max(h,wd)*.8+1); k=min(1.,8/s); sz=(max(2,int(wd*k)),max(2,int(h*k))); a=cv2.resize(col*w[...,None],sz,interpolation=cv2.INTER_AREA); b=cv2.resize(w,sz,interpolation=cv2.INTER_AREA); g=max(s*k,.6); a=cv2.GaussianBlur(a,(0,0),g); b=cv2.GaussianBlur(b,(0,0),g); a=cv2.resize(a,(wd,h),interpolation=cv2.INTER_LINEAR); b=cv2.resize(b,(wd,h),interpolation=cv2.INTER_LINEAR)
        if o is None: o=np.zeros_like(col); W=np.zeros_like(w)
        q=(1-W)*np.clip(b*6-.05,0,1); o+=q[...,None]*a/np.maximum(b,1e-4)[...,None]; W+=q
    return o,W
stat={}; res=[]
for ci,c in enumerate(C):
    h,w=c['th'],c['tw']; gy,gx=c['P'].shape[:2]
    # 贴图坐标按弧长均匀分布
    def arc(ax): d=np.linalg.norm(np.diff(c['P'],axis=ax),axis=-1).max(1-ax); s=np.r_[0,np.cumsum(d+1e-7)]; return s/s[-1]
    c['u'],c['v']=arc(1),arc(0); mx=np.interp((np.arange(-2,w+2)+.5)/w,c['u'],np.arange(gx)); my=np.interp((np.arange(-2,h+2)+.5)/h,c['v'],np.arange(gy)); MX,MY=np.meshgrid(mx.astype(np.float32),my.astype(np.float32)); s=lambda A:cv2.remap(A.astype(np.float32),MX,MY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); P=s(c['P']).reshape(-1,3).astype(float); N=nrm(s(c['N']).reshape(-1,3).astype(float)); S=(h+4,w+4)
    col,wt=look(c,P,N) if not c.get('raw') else (np.zeros((len(P),3)),np.zeros(len(P))); acc=col*wt[:,None]; W=wt.copy()
    for M in (c.get('sym',[])+OBJ[c['obj']]['sym'] if not c.get('raw') else []):
        if W.min()>.98: break
        q=np.nonzero(W<.98)[0]; a,b=look(c,xf(M,P[q]),nrm(N[q]@M[:3,:3].T)); b=b*(1-W[q]); acc[q]+=a*b[:,None]; W[q]+=b
    acc=acc.reshape(S+(3,)); W=W.reshape(S)
    ao=np.ones(S) 
    if 1: 
        st=3 if h*w>4000 else 2; Ps=P.reshape(S+(3,))[::st,::st]; a=ambient(Ps.reshape(-1,3),N.reshape(S+(3,))[::st,::st].reshape(-1,3)).reshape(Ps.shape[:2]); ao=cv2.resize(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0),(S[1],S[0]),interpolation=cv2.INTER_LINEAR)
    lit=np.maximum(light(P,N).reshape(S)*(.42+.58*ao),.36); m=c['mat']; f=np.array(BASE[m],np.float32)[None,None]*lit[...,None]
    if c.get('glow'): f=np.broadcast_to(np.array(BASE[m],np.float32),S+(3,)).copy()
    if m in TL:
        t=TL[m]; a,b=rg.integers(0,t.shape[1]),rg.integers(0,t.shape[0]); yy,xx=np.mgrid[0:S[0],0:S[1]]; 
        if m=='wood' and S[0]>S[1]*1.3: yy,xx=xx,yy
        f=f*t[(yy+b)%t.shape[0],(xx+a)%t.shape[1]]
    else: f=f*(1+rg.normal(0,.035,S+(1,)))
    if m=='pages': rows=np.arange(S[0])[:,None]; f=f*(1-.16*((rows//2)%3==0))[...,None] if S[0]<S[1] else f*(1-.16*((np.arange(S[1])[None]//2)%3==0))[...,None]
    c['cov']=float((W>.5).mean()); res.append((c,acc,W,f,lit,S))
    g=W>.8
    if g.sum()>30: stat.setdefault((c['obj'],m),[]).append((np.percentile((acc/np.maximum(W,1e-3)[...,None])[g],72 if m=='tan' else 50,0),np.median(f[g],0),g.sum()))
print('投影',round(time.time()-t0,1),'s')
gain={k:np.clip(sum(a*n for a,b,n in v)/np.maximum(sum(b*n for a,b,n in v),1e-3),.12,4.) for k,v in stat.items()}
matg={}
for (o,m),g in gain.items(): matg.setdefault(m,[]).append(g)
for c,acc,W,f,lit,S in res:
    m=c['mat']; g=gain.get((c['obj'],m)); g=np.mean(matg[m],0) if g is None and m in matg else (np.ones(3) if g is None else g)
    if not c.get('glow'): f=f*g
    pc=acc/np.maximum(W,1e-3)[...,None]
    if W.max()>.5 and W.min()<.98:
        lp,lw=lowf(pc.astype(np.float32),(W*(W>.5)).astype(np.float32)); lfil=cv2.GaussianBlur(f.astype(np.float32),(0,0),8); f=f*(1+lw[...,None]*(np.clip((lp+4)/(lfil+4),.4,2.4)-1))
    if c.get('tuft') and min(S)>60:   # 菱格软包：墨线压缝，交点一颗铜扣
        v_,u_=np.mgrid[0:S[0],0:S[1]].astype(np.float32); nu=max(2,round(c['w']/.15)); nv=max(2,round(c['h']/.15)); a=u_/S[1]*nu; b=v_/S[0]*nv; d1=np.abs((a+b+.5)%1-.5); d2=np.abs((a-b+.5)%1-.5); px=S[1]/nu/1.45; d=np.minimum(d1,d2)*px; dm=np.maximum(d1,d2)*px; f=f*(.62+.62*np.clip(d/(px*.42),0,1)**.7)[...,None]*(1-.8*np.clip(2.6-d,0,1))[...,None]; f=f+np.clip(1.3-np.abs(d-4.5),0,1)[...,None]*np.clip(np.sin(a*9+b*7),0,1)[...,None]*np.array([95,60,18]); f=np.where((np.hypot(d1,d2)*px<3.0)[...,None],np.array([150,98,30.]),f)
    if c.get('ink',1):   # 棱边的墨线与金色高光，和原画的画法一致
        h,w=S[0]-4,S[1]-4; k=DENS*c.get('dens',1)/430; yy=np.minimum(np.arange(-2,h+2)+.5,h-.5-np.arange(-2,h+2)+0.); xx=np.minimum(np.arange(-2,w+2)+.5,w-.5-np.arange(-2,w+2)+0.); d=np.minimum.outer(np.maximum(yy,0),np.maximum(xx,0))/k; nz=cv2.GaussianBlur(rg.normal(size=S).astype(np.float32),(0,0),5*k+1); nz/=nz.std()+1e-6; dark=np.clip(2.3-d,0,1); hi=np.clip(1.4-np.abs(d-3.4),0,1)*np.clip(nz*.9+.15,0,1)*np.clip(lit,.2,1); f=f*(1-.85*dark[...,None])+hi[...,None]*np.array([120,72,18])*(.75 if m in('wood','leather','tan') else .15)
    if m=='wood': cr=0
    o=acc+f*(1-W)[...,None]; atlas[c['ay']-2:c['ay']+c['th']+2,c['ax']-2:c['ax']+c['tw']+2]=o
atlas=np.clip(atlas,0,255).astype(np.uint8); cv2.imwrite('atlas.png',atlas[...,::-1]); print('上色',round(time.time()-t0,1),'s')
# ---------- 地毯与地板 ----------
q=np.array([U(121,1122,.012),U(640,1122,.012),U(715,1535,.012),U(40,1535,.012)]); cx=q[:,0].mean(); rw=(np.linalg.norm(q[0]-q[1])+np.linalg.norm(q[2]-q[3]))/2; y1=(q[0,1]+q[1,1])/2; y0=(q[2,1]+q[3,1])/2; print('地毯',q[:,:2].round(2).tolist(),'宽',round(rw,2),'长',round(y1-y0,2))
rr=np.array([[cx-rw/2,y1],[cx+rw/2,y1],[cx+rw/2,y0],[cx-rw/2,y0]]); HM=cv2.getPerspectiveTransform(rr.astype(np.float32),np.array([[121,1122],[640,1122],[715,1535],[40,1535]],np.float32))
RD=max(DENS,300)*1.0; mg=.085; w,h=int((rw+2*mg)*RD),int((y1-y0+2*mg)*RD); X,Y=np.meshgrid(cx-rw/2-mg+(np.arange(w)+.5)/RD,y1+mg-(np.arange(h)+.5)/RD); p=cv2.perspectiveTransform(np.stack([X,Y],-1).reshape(1,-1,2).astype(np.float64),HM)[0].astype(np.float32)
hid=cv2.dilate((body|low|up).astype(np.uint8),np.ones((7,7))); vm=((dk[...,3]>200)&(hid==0)).astype(np.float32); vm=cv2.GaussianBlur(vm,(0,0),.7); vm=np.clip(vm*2-1,0,1); wt=samp(vm,p).reshape(h,w); im=samp(dk[...,:3].astype(np.float32),p).reshape(h,w,3); a=samp(dk[...,3].astype(np.float32)/255,p).reshape(h,w); body2=samp(hid.astype(np.float32),p).reshape(h,w)
inn=(X>cx-rw/2)&(X<cx+rw/2)&(Y>y0)&(Y<y1); out=im*wt[...,None]; W=wt.copy(); al_=np.where(inn,1.,np.where(body2>.1,0,a)).astype(np.float32); sg=.45*RD
def lowp(i,wm): b=cv2.GaussianBlur(cv2.resize(wm,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),sg/8); return cv2.resize(cv2.GaussianBlur(cv2.resize(i*wm[...,None],None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),sg/8)/(b[...,None]+1e-3),(w,h))
edge=np.minimum(np.minimum(X-(cx-rw/2),cx+rw/2-X),np.minimum(Y-y0,y1-Y)); shade=samp((cv2.dilate(pol([(180,1335),(600,1335),(600,1440),(440,1500),(180,1500)]).astype(np.uint8),np.ones((9,9)))).astype(np.float32),p).reshape(h,w); shade=np.clip(cv2.GaussianBlur(cv2.dilate(shade,np.ones((25,25))),(0,0),16),0,1); sk=np.where(edge>.42,1-shade,1); wt=wt*sk; out=im*wt[...,None]; W=wt.copy(); good=wt*(shade<.1)
for f in(lambda t:t[:,::-1],lambda t:t[::-1],lambda t:t[::-1,::-1]):
    q=f(good)*(1-W)*np.clip((.50-edge)/.04,0,1); out+=np.clip(f(im),0,255)*q[...,None]; W+=q; al_=np.maximum(al_,np.where(inn,0,f(a)*(f(body2)<.05)*(~inn)))
# 毯心：取右侧露出来、光线正常的那一片，镜像铺开
ya,yb=int(.22*h),int(.78*h); cl=(wt[ya:yb]*(shade[ya:yb]<.1)).min(0)>.9; cl[:int(.55*w)]=0; cl[int(.905*w):]=0; k=np.nonzero(cl)[0]; xa,xb=k[0]+6,k[-1]; print('花纹取样宽',xb-xa,'共',w); t=np.clip(im[ya:yb,xa:xb],0,255); t=t/(cv2.GaussianBlur(t,(0,0),40).mean(2,keepdims=True)+4); t=t*np.median(cv2.GaussianBlur(np.clip(im[ya:yb,xa:xb],0,255),(0,0),40).mean(2)); t=np.hstack([t,t[:,::-1]]); t=np.vstack([t,t[::-1]]); yy,xx=np.mgrid[0:h,0:w]; q=(1-W)*inn; row=xx//t.shape[1]; out+=t[(yy+row*137)%t.shape[0],xx%t.shape[1]]*q[...,None]; W+=q
out/=np.maximum(W,.02)[...,None]; print('地毯可见',round(float(wt[inn].mean()),2))
def groundao(X,Y,z,st): g=np.stack([X[::st,::st],Y[::st,::st],np.full(X[::st,::st].shape,z)],-1); a=ambient(g.reshape(-1,3),np.tile([0,0,1.],(g[...,0].size,1)),40,1.1).reshape(g.shape[:2]).astype(np.float32); return cv2.resize(cv2.GaussianBlur(a,(0,0),1.5),(X.shape[1],X.shape[0]))**1.6
ga=.10+.90*groundao(X,Y,.014,8); fil=np.clip(1-wt,0,1); out*=(1-fil+fil*ga)[...,None]
cv2.imwrite('rug.png',cv2.cvtColor(np.dstack([np.clip(out,0,255),np.clip(al_*255,0,255)]).astype(np.uint8),cv2.COLOR_RGBA2BGRA)); rug=[cx-rw/2-mg,cx+rw/2+mg,y0-mg,y1+mg]
FL_=4.2; fc=(cx+.25,(y0+y1)/2); n_=1700; X,Y=np.meshgrid(fc[0]-FL_+(np.arange(n_)+.5)*2*FL_/n_,fc[1]+FL_-(np.arange(n_)+.5)*2*FL_/n_); a=P2(np.stack([X,Y,0*X],-1).reshape(-1,3)); xx,yy=a[:,0],a[:,1]; lo,hi=1120.,1668.; t=np.mod(yy-lo,2*(hi-lo)); yy=lo+np.where(t>hi-lo,2*(hi-lo)-t,t); t=np.mod(xx-40,2*820); xx=40+np.where(t>820,1640-t,t); im=samp(bg[...,:3].astype(np.float32),np.stack([xx,yy],-1).astype(np.float32)).reshape(n_,n_,3)
rad=np.hypot(X-fc[0],Y-fc[1])/FL_; im*=(np.clip((1-rad)/.45,0,1)**1.3*(.3+.7*groundao(X,Y,.001,10)))[...,None]; cv2.imwrite('floor.jpg',np.clip(im,0,255).astype(np.uint8)[...,::-1],[1,86]); json.dump(dict(rug=rug,floor=[fc[0]-FL_,fc[0]+FL_,fc[1]-FL_,fc[1]+FL_],cam=dict(C=K['C'].tolist(),pitch=float(PITCH),f=float(K['f']),px=PX,py=PY),desk=[W_ if False else 1.9,D,H]),open('scene.json','w')); print('地面',round(time.time()-t0,1),'s')
# ---------- 导出 ----------
ps=[];uv=[];ix=[];n=0; C=[refine(c) for c in C]; hd=np.concatenate([proj(K,c['P'].reshape(-1,3)-(OF[c['obj']][0] if c['obj'] in OF else 0))[:,2]+c.get('db',0) for c in C]).astype(np.float32)
for c in C:
    h,w=c['P'].shape[:2]; u,v=np.meshgrid(c['u'],c['v']); ps.append(c['P'].reshape(-1,3)); uv.append(np.stack([(c['ax']+u*c['tw'])/AW,(c['ay']+v*c['th'])/AH],-1).reshape(-1,2)); i=np.arange(h*w).reshape(h,w)+n; a,b,e,f=i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:]; ix.append(np.stack([a,b,e,b,f,e],-1).reshape(-1)); n+=h*w
ps=np.concatenate(ps).astype(np.float32); uv=np.concatenate(uv).astype(np.float32); ix=np.concatenate(ix).astype(np.uint32)
hm=np.concatenate([uvart(c,c['P'].reshape(-1,3)) for c in C]).astype(np.float32); np.savez('mesh.npz',ps=ps,uv=uv,ix=ix,hm=hm,hd=hd); cov={}
for c in C: cov.setdefault(c['obj'],[]).append((c['cov'],c['tw']*c['th']))
print({k:f"{100*sum(a*b for a,b in v)/sum(b for a,b in v):.0f}%" for k,v in cov.items()},'顶点',n,'面',len(ix)//3)
