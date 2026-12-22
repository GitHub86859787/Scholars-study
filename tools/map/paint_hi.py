# 高清细节版：沿用 paint.py 的色调、冰盖和每一座山，海岸与地形改用更精细的高程，并加河湖
import numpy as np, math, json, pickle, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import geo2; from geo2 import *
import biome
from concurrent.futures import ThreadPoolExecutor
Q=2; W,H=geo2.W*Q,geo2.H*Q; f32=np.float32
def G(a,s): return cv2.GaussianBlur(a.astype(f32),(0,0),s)
low=np.load('low.npz')
def up(k,i=cv2.INTER_CUBIC):
    a=low[k].astype(f32); return cv2.resize(a,(W,H),interpolation=i)
M=np.zeros((8192,8192),f32)
def tile(t):
    x,y=t; a=np.asarray(Image.open(f'tiles5/{x}_{y}.png').convert('RGB')).astype(f32); M[y*256:y*256+256,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
with ThreadPoolExecutor(4) as ex: list(ex.map(tile,[(x,y) for x in range(32) for y in range(32)]))
S=F*Q; xs=(np.arange(W)+.5)/S; ys=(np.arange(H)+.5)/S
lon=(LL+(xs-XL)/PX); lat=inv(np.clip(ys,140,1058)); r=np.radians(lat)
mx=(((lon+180)%360)/360*8192-.5).astype(f32); my=((1-np.log(np.tan(r)+1/np.cos(r))/math.pi)/2*8192-.5).astype(f32)
E=cv2.remap(cv2.GaussianBlur(M,(0,0),.7),np.tile(mx,(H,1)),np.tile(my[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).copy(); del M; E=carve(E,Q)
LO=np.tile(lon.astype(f32),(H,1)); LA=np.tile(lat.astype(f32)[:,None],(1,W))
inside=(LO>=LL)&(LO<=LR)&(ys[:,None]>140)&(ys[:,None]<1058)
rng=np.random.default_rng(5); fine=G(rng.standard_normal((H,W)),2.2); fine/=fine.std(); grain=G(rng.standard_normal((H,W)),.8); grain/=grain.std()
sice=up('sice')*Q+fine*1.3; ice=sice>0
casp=(LO>46)&(LO<55.5)&(LA>36)&(LA<48)
land=((E>-120)|ice)&~(casp&(E<-29))&inside; land=G(land,1.0)>.5
def drop(m,n):
    k,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4); return m&(st[:,4][l]>n)
land=drop(land,40); land=~drop(~land,200); ice&=land
dt=lambda m: cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)
ds=dt(~land)/Q; dl=dt(land)/Q; di=dt(ice)/Q; edge=up('edgeA')
def C(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],f32)/255
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
tex=up('tex')+(grain*.012)[...,None]; lum=up('lum',cv2.INTER_LINEAR)[...,None]; yy,xx=np.mgrid[0:H,0:W].astype(f32)
im=up('paper')+(grain*.012*edge)[...,None]
sea=np.exp(-(ds/(30*F))**1.15)*.66*~land; im=mix(im,C('a39878')*lum+tex*1.05,sea*edge)
wv=np.sin((yy/Q+up('n1')*2.2+fine*.35)*2*math.pi/(3.0*F)); im=mix(im,C('5b5542'),np.clip(wv-.4,0,1)*np.exp(-ds/(26*F))*.36*~land*edge)
im*=1-(np.exp(-ds/(4.0*F))*.30*~land*edge)[...,None]
c=up('cbase'); icef=G(ice,1.6)
BI=biome.build(LO,LA,up('n1',cv2.INTER_LINEAR),Q)
lut=np.zeros((11,3),f32)
for k_,v_ in biome.TINT.items(): lut[k_]=C(v_)
tn=cv2.GaussianBlur(cv2.resize(lut[BI],(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4); c=mix(c,cv2.resize(tn,(W,H)),np.full((H,W),.62,f32))
c=mix(c,C('e2c68f'),icef*.96)
gx=cv2.Sobel(E,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(E,cv2.CV_32F,0,1,ksize=3)/8
sh=np.tanh((gx+gy)/120)*(1-icef); c=c*(1+sh[...,None]*.26)
c*=1-(np.exp(-di/(7*F))*.17*ice)[...,None]; c*=1-(np.exp(-dl/(5*F))*.17)[...,None]
im=mix(im,c*(lum*.75+.25)+tex*1.35,G(land,.8)*edge)
# 河流、湖泊（Natural Earth，今天的位置；冰盖下的不画）
rv=np.zeros((H,W),np.uint8); lk=np.zeros_like(rv)
def P(cs,off): return np.array([[(XL+(a+off-LL)*PX)*S*8,float(v)*S*8] for (a,b,*_),v in zip(cs,f(np.array([q[1] for q in cs])))]).astype(np.int32)
for ft in json.load(open('ne/ne_50m_rivers_lake_centerlines.json'))['features']:
    g=ft['geometry']; rk=ft['properties'].get('scalerank',6)
    if not g: continue
    for ln in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
        for off in (0,360):
            p=P(ln,off)
            if p[:,0].max()>0 and p[:,0].min()<W*8: cv2.polylines(rv,[p],False,255,2 if rk<=4 else 1,cv2.LINE_AA,3)
for ft in json.load(open('ne/ne_50m_lakes.json'))['features']:
    g=ft['geometry']; pr=ft['properties']
    if 'Reservoir' in str(pr.get('featurecla')) or any(n_ in str(pr.get('name')) for n_ in ('Caspian','Victoria','Chad','Great Salt','Aral','Utah')): continue
    for pg in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        for off in (0,360):
            p=P(pg[0],off)
            if p[:,0].max()>0 and p[:,0].min()<W*8: cv2.fillPoly(lk,[p],255,cv2.LINE_AA,3)
for cx,cy,rx,ry in ((-113.2,40.4,1.5,2.0),(139.5,-12.3,2.6,1.7)):   # 当时的大湖：邦纳维尔湖、卡奔塔利亚湖
    t_=np.linspace(0,2*math.pi,40); w_=1+.16*np.sin(3*t_+cx)+.1*np.sin(5*t_)
    cv2.fillPoly(lk,[P([(cx+rx*a_*np.cos(b_),cy+ry*a_*np.sin(b_)) for a_,b_ in zip(w_,t_)],0)],255,cv2.LINE_AA,3)
ok=(land&(sice<-2)&(dl>.8)).astype(f32)*edge
im=mix(im,C('5f6a5c'),rv.astype(f32)/255*ok*.72)
lf=lk.astype(f32)/255*ok; im=mix(im,C('8f8c72'),lf*.9); le=np.hypot(cv2.Sobel(lf,cv2.CV_32F,1,0),cv2.Sobel(lf,cv2.CV_32F,0,1))/4; im=mix(im,C('49331a'),np.clip(le,0,1)*.7)
# 山峰：原样重放
SS=2*Q; k=2; L=Image.new('RGBA',(W*2,H*2)); D=ImageDraw.Draw(L)
for t,p,fl,w in pickle.load(open('ops.pkl','rb')):
    p=[(a*Q,b*Q) for a,b in p]
    if t=='p': D.polygon(p,fill=fl)
    else: D.line(p,fill=fl,width=max(2,round(w*1.35)))
A=np.asarray(L.resize((W,H),Image.BOX)).astype(f32)/255; del L
mt=cv2.GaussianBlur((A[...,3]>.2).astype(f32),(0,0),2.5)
v=biome.glyphs(BI,land&(sice<-8)&(dl>5)&(edge>.8)&(mt<.08)&(rv==0)&(lk==0),E); im=mix(im,v[...,:3]*(lum*.6+.4),v[...,3]*.86)
a=A[...,3]*edge*.80*G(cv2.erode(land.astype(np.uint8),np.ones((5,5),np.uint8)),1)
im=mix(im,A[...,:3]*(lum*.6+.4)*(1+sh[...,None]*.12)+tex*.8,a)
sd=G(np.where(land,dl,-ds),1.0); ln=lambda c0,w_: np.clip(1-np.abs(sd-c0)/w_,0,1)
im=mix(im,C('4a3a22'),ln(-1.75*F,.7*F)*.6*edge); im=mix(im,C('ecd6a4'),ln(-.5*F,.85*F)*.84*edge); im=mix(im,C('49331a'),ln(.75*F,.62*F)*.82*edge)
fl=np.sin((di+up('n1')*5)*2*math.pi/(17*F)); im=mix(im,C('8d7146'),np.clip(fl-.86,0,1)*2.4*ice*np.clip(1-di/(95*F),0,1)*edge)
im=mix(im,C('6d5230'),np.clip(1-np.abs(G(sice,1)/Q)/(.8*F),0,1)*.6*(dl>3*F)*edge)
Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save('p_hi.png',compress_level=1); print(W,H)
