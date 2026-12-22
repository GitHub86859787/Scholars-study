# 历史时期各图：同一张今日海岸线的羊皮纸底图，叠加各时期的植被、农田、湖泊河道与疆界
import more_eras
import numpy as np, math, json, pickle, cv2, sys, os
from PIL import Image, ImageDraw
import geo2; from geo2 import *
import biome, nemask
from eras_b import ERAS, C as COL
from concurrent.futures import ThreadPoolExecutor
import multiprocessing as mp
cv2.setNumThreads(1)
Q=2; W,H=geo2.W*Q,geo2.H*Q; f32=np.float32; S=F*Q
def G(a,s): return cv2.GaussianBlur(a.astype(f32),(0,0),s)
low=np.load('low_now.npz')
def up(k,i=cv2.INTER_CUBIC): return cv2.resize(low[k].astype(f32),(W,H),interpolation=i)
def C(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],f32)/255
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
dt=lambda m: cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)
M=np.zeros((8192,8192),f32)
def tile(t):
    x,y=t; a=np.asarray(Image.open(f'tiles5/{x}_{y}.png').convert('RGB')).astype(f32); M[y*256:y*256+256,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
with ThreadPoolExecutor(4) as ex: list(ex.map(tile,[(x,y) for x in range(32) for y in range(32)]))
xs=(np.arange(W)+.5)/S; ys=(np.arange(H)+.5)/S
lon=(LL+(xs-XL)/PX); lat=inv(np.clip(ys,140,1058)); r=np.radians(lat)
mx=(((lon+180)%360)/360*8192-.5).astype(f32); my=((1-np.log(np.tan(r)+1/np.cos(r))/math.pi)/2*8192-.5).astype(f32)
E=cv2.remap(cv2.GaussianBlur(M,(0,0),.7),np.tile(mx,(H,1)),np.tile(my[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).copy(); del M
LO=np.tile(lon.astype(f32),(H,1)); LA=np.tile(lat.astype(f32)[:,None],(1,W))
inside=(LO>=LL)&(LO<=LR)&(ys[:,None]>140)&(ys[:,None]<1058)
rng=np.random.default_rng(5); grain=G(rng.standard_normal((H,W)),.8); grain/=grain.std(); fine=G(rng.standard_normal((H,W)),2.2); fine/=fine.std()
land=nemask.landmask(Q)&inside
k,l,st,_=cv2.connectedComponentsWithStats(land.astype(np.uint8),connectivity=8); land&=st[:,4][l]>14
sice=up('sice')*Q; ice=(sice>0)&land
ds=dt(~land)/Q; dl=dt(land)/Q; di=dt(ice)/Q; edge=up('edgeA'); n1=up('n1',cv2.INTER_LINEAR)
tex=up('tex')+(grain*.012)[...,None]; lum=up('lum',cv2.INTER_LINEAR)[...,None]; yy,xx=np.mgrid[0:H,0:W].astype(f32)
SEA=up('paper')+(grain*.012*edge)[...,None]
SEA=mix(SEA,C('a39878')*lum+tex*1.05,np.exp(-(ds/(30*F))**1.15)*.66*~land*edge)
wv=np.sin((yy/Q+n1*2.2+fine*.35)*2*math.pi/(3.0*F)); SEA=mix(SEA,C('5b5542'),np.clip(wv-.4,0,1)*np.exp(-ds/(26*F))*.36*~land*edge)
SEA*=1-(np.exp(-ds/(4.0*F))*.30*~land*edge)[...,None]
c0=up('cbase'); icef=G(ice,1.6)
sh=np.tanh((cv2.Sobel(E,cv2.CV_32F,1,0,ksize=3)+cv2.Sobel(E,cv2.CV_32F,0,1,ksize=3))/960)*(1-icef)
SHADE=((1+sh*.26)*(1-np.exp(-di/(7*F))*.17*ice)*(1-np.exp(-dl/(5*F))*.17))[...,None]
L=Image.new('RGBA',(W*2,H*2)); D=ImageDraw.Draw(L)
for t,p,fl,w in pickle.load(open('ops_now.pkl','rb')):
    p=[(a*Q,b*Q) for a,b in p]; D.polygon(p,fill=fl) if t=='p' else D.line(p,fill=fl,width=max(2,round(w*1.35)))
A=np.asarray(L.resize((W,H),Image.BOX)).astype(f32)/255; del L,D
mt=G(A[...,3]>.2,2.5); pk=A[...,3]*edge*.80*G(cv2.erode(land.astype(np.uint8),np.ones((5,5),np.uint8)),1)
sd=G(np.where(land,dl,-ds),1.0); ln=lambda c,w_: np.clip(1-np.abs(sd-c)/w_,0,1)
fl_=np.clip(np.sin((di+n1*5)*2*math.pi/(17*F))-.86,0,1)*2.4*ice*np.clip(1-di/(95*F),0,1)*edge
def P(cs,off=0): return np.array([[(XL+(a+off-LL)*PX)*S*8,float(v)*S*8] for (a,b,*_),v in zip(cs,f(np.array([q[1] for q in cs])))]).astype(np.int32)
RIV=json.load(open('ne/ne_50m_rivers_lake_centerlines.json'))['features']; LAK=json.load(open('ne/ne_50m_lakes.json'))['features']
# 近现代才有的湖（水库、人工湖）不画进历史时期
NEWLAKE=('Salton','Gatun','IJsselmeer','Tharthar','Razzaza','Sarygamysh','Barsakelmes','Cedar Lake','Hammar','Cabonga','Hongze','Gaoyou','Weishan')
def water(year):
    rv=np.zeros((H,W),np.uint8); lk=np.zeros_like(rv)
    for ft in RIV:
        g=ft['geometry']; rk=ft['properties'].get('scalerank',6); nm=str(ft['properties'].get('name'))
        if not g or 'anal' in nm: continue
        for q in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
            if nm in('Huang','Huang He','Yellow') and 1194<year<1855:      # 1194—1855年黄河夺淮，从江苏入黄海
                q=[p for p in q if p[0]<114.2]
                if len(q)<2: continue
            for off in (0,360):
                p=P(q,off)
                if p[:,0].max()>0 and p[:,0].min()<W*8: cv2.polylines(rv,[p],False,255,2 if rk<=4 else 1,cv2.LINE_AA,3)
    if 1194<year<1855: cv2.polylines(rv,[P([(114,34.9),(115.3,34.7),(116.4,34.6),(117.2,34.3),(118.2,33.9),(119,33.6),(119.8,34.05),(120.3,34.3)])],False,255,2,cv2.LINE_AA,3)
    for ft in LAK:
        g=ft['geometry']; pr=ft['properties']; nm=str(pr.get('name'))
        if year<1900 and ('Reservoir' in str(pr.get('featurecla')) or any(n in nm for n in NEWLAKE)): continue
        if year<1900 and 'Aral' in nm: continue
        for pg in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
            for off in (0,360):
                p=P(pg[0],off)
                if p[:,0].max()>0 and p[:,0].min()<W*8: cv2.fillPoly(lk,[p],255,cv2.LINE_AA,3)
    if year<1900: cv2.fillPoly(lk,[P([(58.3,45.6),(59.5,46.3),(61.5,46.8),(61.7,46),(60.9,45),(60.5,44.2),(59.3,43.6),(58.3,43.7),(58.2,44.6)])],255,cv2.LINE_AA,3)   # 咸海（20世纪60年代前的大小）
    if year<1900: cv2.fillPoly(lk,[P([(13.2,13.9),(14.2,14.2),(15.3,13.4),(14.9,12.6),(14,12.5),(13.3,13)])],255,cv2.LINE_AA,3)  # 乍得湖
    return rv,lk
def entities(era):
    e=ERAS[era]
    if era!='modern': return e['ents']+more_eras.get(era)
    from modern import ents; return ents()
def wm(polys,amp,geom=None):
    m=np.zeros((H,W),np.uint8)
    if geom is not None:
        for g in geom: nemask.fill(m,g,Q)
        return m>110
    for p in polys:
        if len(p)<=5:                      # 小块区域磨圆角，不画成方块
            for _ in range(3): p=[tuple(a[k]*(1-t)+b[k]*t for k in (0,1)) for a,b in zip(p,p[1:]+p[:1]) for t in (.25,.75)]
        for off in (0,360): cv2.fillPoly(m,[P(p,off)],255,cv2.LINE_8,3)
    s=amp*Q; return cv2.remap(m,xx+(n1*.7+fine*.12)*s,yy+(np.roll(n1,(H//3,W//4),(0,1))*.7)*s,cv2.INTER_NEAREST)>0
def rings(m,eps=1.7,mn=60):
    m=cv2.resize(m.astype(np.uint8),(W//Q,H//Q),interpolation=cv2.INTER_AREA) if Q>1 else m
    cs=sorted(cv2.findContours((m>0).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea,reverse=True)
    o=[]
    for i,c in enumerate(cs[:14]):
        if i and cv2.contourArea(c)<max(mn,.02*cv2.contourArea(cs[0])): break
        a=cv2.approxPolyDP(c,eps,True)[:,0]
        if len(a)>2: o.append([(round(x/W*Q*100,2),round(y/H*Q*100,2)) for x,y in a.tolist()])
    return o
def paint(era):
    year=ERAS[era]['year']; ents=entities(era)
    ID=np.zeros((H,W),np.int16); hs={}; pos={}
    for i,e in enumerate(ents,1):
        m=wm(e[6],3.6 if e[0] not in more_eras.NEWIDS else 2,e[9] if len(e)>9 else None)&land; full=m.sum()
        if e[0] in more_eras.NEWIDS and e[0] not in more_eras.OVER:
            m&=ID==0
            if m.sum()<.5*full: print(era,'被盖',e[0],round(m.sum()/max(full,1),2))
        if e[4]!='h': ID[m]=i
        else: hs[e[0]]=rings(m)
    ID=np.where(ice&(LA<-60),0,ID)
    col=np.zeros((H,W,3),f32); st=np.zeros((H,W),f32)
    for i,e in enumerate(ents,1):
        m=ID==i
        if e[4]=='h': continue
        if m.sum()<4: print(era,'空',e[0]); continue
        hs[e[0]]=rings(m); col[m]=C(COL.get(e[3],e[3])); st[m]=.52 if e[4]=='s' else .2
        z=cv2.resize(m.astype(np.uint8),(W//8,H//4),interpolation=cv2.INTER_AREA); z=cv2.copyMakeBorder(z,1,1,1,1,cv2.BORDER_CONSTANT); d=cv2.distanceTransform(z,cv2.DIST_L2,5); y,x=np.unravel_index(d.argmax(),d.shape); pos[e[0]]=((x-1)*8/S,(y-1)*4/S)
    b=np.zeros((H,W),bool); b[:,1:]|=ID[:,1:]!=ID[:,:-1]; b[1:]|=ID[1:]!=ID[:-1]; b&=(dl>1.2)&(cv2.dilate((st>.4).astype(np.uint8),np.ones((3,3),np.uint8))>0)
    db=dt(~b)/Q
    Zs=biome.ZH+(biome.GREEN if year<-2000 else [])+[(11,p) for y0,ps in biome.FARM if year>=y0 for p in ps]
    base=np.where(LA>66.5,2,np.where(LA>50,3,np.where(np.abs(LA)>23,4,6))).astype(np.uint8)
    BI=biome.build(LO,LA,n1,Q,Zs,base)
    lut=np.zeros((12,3),f32)
    for k_,v_ in biome.TINT.items(): lut[k_]=C(v_)
    tn=cv2.resize(cv2.GaussianBlur(cv2.resize(lut[BI],(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4),(W,H))
    c=mix(c0,tn,np.full((H,W),.36,f32))
    ps=(st>0)&(st<.4); sts=G(np.where(ps,0,st),1.2); stp=G(np.where(ps,st,0),9*Q)*land; cp=cv2.GaussianBlur(col*ps[...,None],(0,0),9*Q)/np.maximum(G(ps,9*Q),1e-3)[...,None]
    c=mix(c,cp,stp*1.25*(1-icef*.75)); c=mix(c,col,sts*(1-icef*.75)); c*=1-(np.exp(-db/(5*F))*.20*(st>.4))[...,None]
    c=mix(c,C('e2c68f'),icef*.96*(1-.18*(st>0)))
    im=mix(SEA,c*SHADE*(lum*.75+.25)+tex*1.35,G(land,.8)*edge)
    rv,lk=water(year); ok=(land&(sice<-2)&(dl>.8)).astype(f32)*edge
    im=mix(im,C('5f6a5c'),rv.astype(f32)/255*ok*.72)
    lf=lk.astype(f32)/255*ok; im=mix(im,C('8f8c72'),lf*.92); le=np.hypot(cv2.Sobel(lf,cv2.CV_32F,1,0),cv2.Sobel(lf,cv2.CV_32F,0,1))/4; im=mix(im,C('49331a'),np.clip(le,0,1)*.7)
    im=mix(im,C('4a2f16'),np.clip(1.15-db/(.62*F),0,1)*.62*edge*(lk==0))
    def finish(im):
        im=mix(im,A[...,:3]*(lum*.6+.4)*(1+sh[...,None]*.12)*(1-.28*G(st,1.2)[...,None])+col*(.28*G(st,1.2)[...,None])+tex*.8,pk)
        im=mix(im,C('4a3a22'),ln(-1.75*F,.7*F)*.6*edge); im=mix(im,C('ecd6a4'),ln(-.5*F,.85*F)*.84*edge); im=mix(im,C('49331a'),ln(.75*F,.62*F)*.82*edge)
        return (np.clip(mix(im,C('8d7146'),fl_),0,1)*255).astype(np.uint8)
    lo=finish(im); Image.fromarray(cv2.resize(lo,(W//Q,H//Q),interpolation=cv2.INTER_AREA)).save(f'era/{era}_lo.png'); del lo
    v=biome.glyphs(BI,land&(sice<-8)&(dl>5)&(edge>.8)&(mt<.08)&(rv==0)&(lk==0)&(db>3),E); im=mix(im,v[...,:3]*(lum*.6+.4),v[...,3]*.72)
    Image.fromarray(finish(im)).save(f'era/{era}_hi.png',compress_level=1)
    # 文化圈与商路（只做可点区域）
    from layers import LAY
    for n,(zh,ly,ps,rt,geo,desc) in LAY.get(era,{}).items():
        if rt:
            m=np.zeros((H,W),np.uint8)
            for q in rt: cv2.polylines(m,[P(q)],False,255,int(9*S/F),cv2.LINE_8,3)
            hs['@'+n]=rings(m>0,1.2)
        elif geo: hs['@'+n]=rings(wm(None,0,[c['geometry'] for c in nemask.CO if c['properties']['ADM0_A3'] in geo]),2)
        else: hs['@'+n]=rings(wm(ps,1.6)&land,2)
    json.dump(dict(hs=hs,pos=pos),open(f'era/{era}.json','w')); return era
if __name__=='__main__':
    os.makedirs('era',exist_ok=True); L_=sys.argv[1:] or list(ERAS)
    with mp.get_context('fork').Pool(3) as p:
        for e in p.imap_unordered(paint,L_): print('完成',e,flush=True)
