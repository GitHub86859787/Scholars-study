import numpy as np, math, re, cv2, sys
from PIL import Image
from scipy import ndimage as nd
from geo2 import *
G=nd.gaussian_filter; rng=np.random.default_rng(11)
M=np.zeros((4096,4096),np.float32)
for x in range(16):
  for y in range(16):
    a=np.asarray(Image.open(f'tiles/{x}_{y}.png').convert('RGB')).astype(np.float32); M[y*256:y*256+256,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
xs=(np.arange(W)+.5)/F; ys=(np.arange(H)+.5)/F
lon=LL+(xs-XL)/PX; lat=inv(np.clip(ys,140,1058)); LO,LA=np.meshgrid(lon,lat)
inside=(LO>=LL)&(LO<=LR)&(ys[:,None]>140)&(ys[:,None]<1058)
def sample(A):
    r=np.radians(LA); return nd.map_coordinates(A,[(1-np.log(np.tan(r)+1/np.cos(r))/math.pi)/2*4096-.5,((LO+180)%360)/360*4096-.5],order=1,mode='grid-wrap')
E=sample(G(M,.9)); rug=sample(np.sqrt(np.maximum(G(M*M,7)-G(M,7)**2,0))); Es=sample(G(M,5)); del M
def noise(s):
    n=G(rng.standard_normal((H,W)),s); return n/n.std()
n1=noise(16)*.6+noise(6)*.35+noise(2)*.15
src=open('prep.py').read()
for k in ('na','gr','eu','ic','pa','al'): exec(re.search(rf'(?m)^{k}=\[.*$',src)[0])
def poly(p):
    S=np.zeros((H,W),np.uint8)
    for o in (-360,0,360): cv2.fillPoly(S,[np.array([xy(a+o,b) for a,b in p]).astype(np.int32)],1)
    return S>0
ice=np.zeros((H,W),bool)
for p,amp in ((na,4),(gr,2.5),(eu,4),(ic,1.5),(pa,3),(al,.8)):
    S=poly(p); ice|=(nd.distance_transform_edt(S)-nd.distance_transform_edt(~S)+n1*amp)>0
ant=(LA<-62)&(G(E,2)>-650); ice|=ant; ice&=~((E<-900)&(LA>0)); ice=nd.median_filter(ice.astype(np.uint8),5)>0
casp=(LO>46)&(LO<55.5)&(LA>36)&(LA<48)
def mkland(E):
    land=((E>-120)|ice)&~(casp&(G(E,1)<-29))&inside
    land=G(land.astype(np.float32),1.1)>.5
    lab,n=nd.label(land); sz=np.bincount(lab.ravel()); land&=sz[lab]>22
    lab,n=nd.label(~land); sz=np.bincount(lab.ravel()); return land|((sz[lab]<90)&(lab>0))
land0=mkland(E); dl0=nd.distance_transform_edt(land0)   # 山峰位置按这个算，保持不变
E=carve(E); land=mkland(E)
ice&=land
ds=nd.distance_transform_edt(~land); dl=nd.distance_transform_edt(land)
# ---- 羊皮纸：来自原图 ----
o0=np.asarray(Image.open('orig.jpg').convert('RGB')).astype(np.float32)/255
o=np.clip(cv2.resize(o0,(W,H),interpolation=cv2.INTER_CUBIC),0,1)
def boxes(L,pad=0):
    m=np.zeros((H,W),bool)
    for a,b,c,d in L: m[int((b-pad)*F):int((d+pad)*F),int((a-pad)*F):int((c+pad)*F)]=1
    return m
clean=[(60,60,640,120),(840,40,1380,130),(960,840,1090,900),(240,930,340,1010),(500,640,570,900),(1180,920,1380,1010),(60,900,300,1030),(560,850,680,1000),(860,860,1090,960),(1280,600,1370,680),(100,400,160,560),(480,560,560,640),(520,380,612,480),(560,700,670,850),(880,640,1010,715),(1240,425,1390,520),(860,800,1080,900)]
cm=boxes(clean); wt=G(cm.astype(np.float32),45)
low=np.dstack([G(o[...,c]*cm,45)/np.maximum(wt,1e-6) for c in range(3)])
far=np.clip(wt/.05,0,1)[...,None]; mean=o[cm].mean(0); low=low*far+mean*far*0+mean*(1-far)
low=np.dstack([G(low[...,c],30) for c in range(3)])
hp=o-np.dstack([G(o[...,c],14) for c in range(3)])
P=132; sr=[b for b in clean if (b[2]-b[0])*F>P+8 and (b[3]-b[1])*F>P+8]; win=np.hanning(P+2)[1:-1]; w2=np.outer(win,win)[...,None]
T=np.zeros((H+2*P,W+2*P,3),np.float32); S=np.zeros((H+2*P,W+2*P,1),np.float32)
for y in range(0,H+P,P//2):
  for x in range(0,W+P,P//2):
    b=sr[rng.integers(len(sr))]; x0=rng.integers(int(b[0]*F),int(b[2]*F)-P); y0=rng.integers(int(b[1]*F),int(b[3]*F)-P)
    T[y:y+P,x:x+P]+=hp[y0:y0+P,x0:x0+P]*w2; S[y:y+P,x:x+P]+=w2**2
tex=(T/np.sqrt(np.maximum(S,1e-5)))[P//2:P//2+H,P//2:P//2+W]; del T,S
low=np.clip(low*np.array([1.05,1.04,1.02],np.float32),0,1); tex*=1.12; base=low+tex
yy,xx=np.mgrid[0:H,0:W]; de=np.minimum.reduce([xx,yy,W-1-xx,H-1-yy]).astype(np.float32)/F
wf=np.clip((62-de+n1*3)/34,0,1)
keep=np.clip(G(boxes([(84,722,258,892)]).astype(np.float32),6)*1.05,0,1)[...,None]
kb=boxes([(78,715,264,898)]); ref=np.dstack([cv2.GaussianBlur(cv2.medianBlur((o[...,c]*255).astype(np.uint8),151),(0,0),30) for c in range(3)]).astype(np.float32)/255
base=base*(1-keep)+np.clip(low*o/np.maximum(ref,.05),0,1)*keep
paper=base*(1-wf[...,None])+o*wf[...,None]
edgeA=np.clip((de-26+n1*2.5)/26,0,1)          # 墨线靠近烧焦边时淡出
def C(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
lum=low.mean(2,keepdims=True)/mean.mean()     # 让陆地跟着纸张明暗走
# ---- 近岸海水 ----
sea=np.exp(-(ds/ (30*F))**1.15)*.66*~land
im=mix(paper,C('a39878')*lum+tex*1.05,sea*edgeA)
wx=noise(9)*2.2; wave=np.sin((yy+wx+noise(3)*.9)*2*math.pi/(4.1*F)); wave=np.clip(wave-.35,0,1)*np.exp(-ds/(26*F))*(.55+.45*np.clip(noise(7)+.4,0,1))*~land
im=mix(im,C('5b5542'),np.clip(wave,0,1)*.42*edgeA)
im*=1-(np.exp(-ds/(4.5*F))*.30*~land*edgeA)[...,None]
# ---- 陆地底色（冰期气候，沿用原图的赭黄/橄榄绿）----
def B(lo,la,sx,sy):
    d=(LO-lo+180)%360-180; return np.exp(-(d/sx)**2-((LA-la)/sy)**2)
dry=np.clip(B(8,24,28,10)+B(28,24,16,9)+B(47,24,12,9)+B(62,38,16,8)+B(90,41,18,6)+B(105,42,10,5)+B(134,-25,14,8)*.8+B(-110,33,9,8)+B(-70,-24,4,9)+B(-68,-44,5,8)+B(19,-24,8,8)+n1*.08,0,1)
wet=np.clip(np.exp(-(LA/12)**2)*.95+B(110,24,14,9)*.9+B(-86,34,10,6)*.7+B(135,36,6,5)*.5-B(42,5,9,12)*.7+B(80,16,9,10)*.6+B(15,45,30,5)*.35+n1*.1,0,1)
c=np.broadcast_to(C('b8904e'),(H,W,3)).copy()
c=mix(c,C('86783f'),wet*.8); c=mix(c,C('d0a05a'),dry*.9); c=mix(c,C('ad9152'),np.clip((np.abs(LA)-45)/20+n1*.1,0,1)*.7)
c=mix(c,C('c69a62'),np.clip((Es-1300)/2500,0,1)*.85); c=mix(c,C('dcbd86'),np.clip((Es-3600)/1500,0,1)*.7)
icef=G(ice.astype(np.float32),1.4); c=mix(c,C('e2c68f'),icef*.96)
gx=cv2.Sobel(E,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(E,cv2.CV_32F,0,1,ksize=3)/8
sh=np.clip((gx+gy)/260,-1,1)*(1-icef); cbase=c.copy()
c=c*(1+sh[...,None]*.20)
di=nd.distance_transform_edt(ice); c*=1-(np.exp(-di/(7*F))*.17*ice)[...,None]
c*=1-(np.exp(-dl/(5*F))*.17)[...,None]
lt=c*(lum*.75+.25)+tex*1.35
im=mix(im,lt,G(land.astype(np.float32),.7)*edgeA)
# ---- 山峰：真实起伏大的地方才画 ----
SS=2; ink=np.zeros((H*SS,W*SS),np.uint8); lite=np.zeros_like(ink); dark=np.zeros_like(ink); body=np.zeros_like(ink)
score=np.clip((rug-260)/560,0,1)*np.clip((Es-350)/900,0,1); score=np.where(ice|~land0|(dl0<3.5*F),0,score)
cand=np.argwhere(score>.12); rng.shuffle(cand); occ=np.zeros((H,W),bool); pk=[]
for y,x in cand:
    if occ[y,x]: continue
    s=score[y,x]; hgt=(3.2+12.5*s**.8*(.6+.4*min(Es[y,x]/4200,1)))*F; hgt*=rng.uniform(.65,1.3)
    r=int(hgt*.62); rx=int(hgt*.78); occ[max(y-int(r*.62),0):y+int(r*.62)+1,max(x-int(rx*1.25),0):x+int(rx*1.25)+1]=1; pk.append((y,x,hgt,s))
pk.sort(); print('peaks',len(pk))
pilu=[]
from PIL import ImageDraw
L=Image.fromarray(np.zeros((H*SS,W*SS,4),np.uint8),'RGBA'); D=ImageDraw.Draw(L)
class Rec:                       # 记录每一笔，供高清版原样重放
    ops=[]
    def __init__(s,d): s.d=d
    def polygon(s,p,fill): s.ops.append(('p',p,fill,0)); s.d.polygon(p,fill=fill)
    def line(s,p,fill,width): s.ops.append(('l',p,fill,width)); s.d.line(p,fill=fill,width=width)
D=Rec(D)
def jit(p,q,n,a):
    t=np.linspace(0,1,n+1); q_=[(p[0]+(q[0]-p[0])*u+(rng.normal(0,a) if 0<u<1 else 0),p[1]+(q[1]-p[1])*u+(rng.normal(0,a*.7) if 0<u<1 else 0)+math.sin(u*math.pi)*a*1.3) for u in t]; return q_
for y,x,h_,s in pk:
    h2=h_*SS; X,Y=x*SS,y*SS+h2*.4; wL=h2*rng.uniform(1.0,1.55); wR=h2*rng.uniform(1.0,1.6); top=(X+rng.normal(0,h2*.06),Y-h2)
    l=jit((X-wL,Y+h2*.08),top,4,h2*.05); r=jit(top,(X+wR,Y+h2*.1),4,h2*.05); rid=jit(top,(X+h2*.12,Y+h2*.05),3,h2*.07)
    D.polygon(l+r[1:],fill=(200,160,102,150)); D.polygon(r+rid[::-1],fill=(132,92,54,int(70+80*s)))
    D.polygon(l+rid[1:],fill=(226,190,132,170))
    for k in range(2 if h_>8 else 1):   # 背光面排线
        u=.28+.24*k; a=r[min(int(u*4),4)]; D.line([a,(a[0]-h2*.16,Y-h2*(.12-.05*k))],fill=(84,54,30,100),width=2)
    D.line(l,fill=(92,60,32,150),width=2); D.line(r,fill=(74,46,22,205),width=3); D.line(rid,fill=(84,54,28,120),width=2)
A=np.asarray(L.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; a=A[...,3]*edgeA*.84*G(nd.binary_erosion(land,iterations=2).astype(np.float32),.8)
im=mix(im,A[...,:3]*(lum*.6+.4)+tex*.8,a)
# ---- 海岸线：深-浅-深 三层描边 ----
sd=np.where(land,dl-.5,-(ds-.5)); sd=G(sd,.9)
def ln(c0,w_): return np.clip(1-np.abs(sd-c0)/w_,0,1)
sharp=edgeA
im=mix(im,C('4a3a22'),ln(-2.4*F,1.05*F)*.62*sharp); im=mix(im,C('ecd6a4'),ln(-.6*F,1.15*F)*.86*sharp); im=mix(im,C('49331a'),ln(1.1*F,.95*F)*.80*sharp)
fl=np.sin((di+noise(20)*7)*2*math.pi/(17*F)); im=mix(im,C('8d7146'),np.clip(fl-.86,0,1)*2.6*ice*np.clip(1-di/(95*F),0,1)*sharp)
# 冰盖边缘与今日海岸线（极淡）
si=G(np.where(ice,di,-nd.distance_transform_edt(~ice)),1); im=mix(im,C('6d5230'),np.clip(1-np.abs(si)/(1.0*F),0,1)*.6*(dl>3*F)*sharp)
now=G((E>0).astype(np.float32),1.3); g=np.hypot(*np.gradient(now)); dash=(np.sin((xx+yy)*2*math.pi/(5*F))>.0)
shelf=nd.binary_dilation(land&(E<=0)&~ice,iterations=3)&~ant&(dl>3*F)&~casp
im=mix(im,C('5a4222'),np.clip(g*3.4-.15,0,1)*.6*shelf*dash*sharp)
Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save('p_base.png')
np.savez_compressed('masks2.npz',land=land,ice=ice,LO=LO.astype(np.float32),LA=LA.astype(np.float32))

import pickle
pickle.dump(Rec.ops,open('ops.pkl','wb'))
np.savez('low.npz',paper=paper,cbase=cbase,lum=lum.astype(np.float32),tex=tex.astype(np.float32),n1=n1.astype(np.float32),sice=G(np.where(ice,di,-nd.distance_transform_edt(~ice)),1).astype(np.float32),edgeA=edgeA,ant=ant)
