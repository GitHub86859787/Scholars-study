"""把每一幕里的人物、动物从重画好的画上勾出来，并让空背景只在勾掉的地方补画。
这样不管怎么转，正面拼回去永远等于原画，不会缺人缺腿。输出 rich/fig.npz（轮廓）和 rich/*_bg.webp。先跑 art_sam.py 勾轮廓。用法：art_figures.py <空背景来源目录> <SAM 轮廓目录> [预览图]"""
import cv2,numpy as np,json,sys,os
S=sys.argv[1]; bx=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; K=8
# 名字:(补背景用重画的吗,[(圈,脚下地面线(原图y),厚度)])，圈按整幅比例
f=lambda P,w,h:[(x/w,y/h) for x,y in P]
SC={'w1':(0,[(f([(110,850),(90,500),(170,250),(240,70),(350,70),(410,200),(425,420),(400,560),(400,850)],973,1024),584,4.5),([(.37,.86),(.41,.45),(.44,.2),(.47,.05),(.58,.05),(.62,.16),(.64,.24),(.70,.25),(.78,0),(.84,0),(.80,.25),(.70,.38),(.66,.5),(.74,.72),(.76,.86),(.60,.86),(.56,.70),(.52,.62),(.49,.66),(.46,.86)],585,4.5)]),
'w2':(0,[(f([(0,850),(30,480),(80,360),(130,150),(600,170),(625,380),(640,610),(610,860),(230,930),(20,910)],694,1024),586,4)]),
'w3':(1,[(f([(40,440),(80,385),(150,395),(200,400),(225,300),(280,255),(345,295),(375,370),(410,300),(465,250),(520,300),(520,370),(570,400),(575,480),(650,520),(710,590),(750,745),(690,760),(670,910),(480,915),(410,965),(345,960),(330,900),(130,915),(105,740),(50,610)],883,1024),590,6)]),
'w4':(0,[(bx(.11,.07,.80,.39),570,6),(bx(.17,.51,.47,.93),588,4.5),(bx(.53,.53,.81,.92),588,4.5)]),
'diorama_cambrian':(0,[(bx(.19,.27,.76,.55),505,8)]),
'diorama_dinosaur':(1,[(bx(.10,.70,.46,.89),526,4),(bx(.54,.67,.92,.89),526,4),(None,0,0)]),
'diorama_agriculture':(1,[(bx(.12,.64,.33,.86),519,4),(bx(.44,.60,.58,.80),505,4),(bx(.36,.66,.50,.80),504,3.5),(bx(.62,.70,.82,.85),508,3.5)])}
out={}; meta=[]; pv=[]
for n,(sd,fs) in SC.items():
    im=cv2.imread(f'rich/{n}.webp'); h,w=im.shape[:2]; b=json.load(open(f'rich/{n}.json'))['box']; g=(255*(im/255.)**.65).astype(np.uint8); al=np.zeros((h,w),np.float32); every=al.copy()
    for i,(p,gy,dp) in enumerate(fs):
        if p is None:   # 长颈龙：立体身体另做，这里只为补背景
            p=[(.36,.13),(.55,.10),(.62,.17),(.60,.30),(.72,.42),(.80,.55),(.97,.66),(.97,.72),(.75,.68),(.70,.80),(.42,.80),(.42,.55),(.46,.35),(.36,.22)]
        q=np.int32(np.array(p)*[w,h]); z=np.zeros((h,w),np.uint8); cv2.fillPoly(z,[q],1); s=.6; zs=cv2.resize(z,None,fx=s,fy=s,interpolation=0); gs=cv2.resize(g,zs.shape[::-1],interpolation=cv2.INTER_AREA); m=np.full(zs.shape,0,np.uint8); inn=cv2.erode(zs,np.ones((3,3)),iterations=max(3,int(.035*np.sqrt(zs.sum())))); m[zs>0]=2; m[inn>0]=3
        cv2.setRNGSeed(1); x0,y0,x1,y1=max(0,int(q[:,0].min()*s)-60),max(0,int(q[:,1].min()*s)-60),int(q[:,0].max()*s)+60,int(q[:,1].max()*s)+60; c=np.ascontiguousarray(gs[y0:y1,x0:x1]); mm=m[y0:y1,x0:x1].copy(); cv2.grabCut(c,mm,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); r=np.zeros(zs.shape,np.uint8); r[y0:y1,x0:x1]=(mm&1); e=np.ones((5,5),np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        if r.sum()<.25*zs.sum():   # 颜色和背景太像，自动勾不出来：中间一定是主体
            cy,cx=np.argwhere(zs>0).mean(0); hh,ww=(y1-y0-120)/2,(x1-x0-120)/2; e2=np.zeros_like(zs); cv2.ellipse(e2,(int(cx),int(cy)),(int(ww*.55),int(hh*.6)),0,0,360,1,-1); m[(e2>0)&(zs>0)]=1; mm=m[y0:y1,x0:x1].copy(); cv2.grabCut(c,mm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); r[y0:y1,x0:x1]=(mm&1); r=cv2.morphologyEx(cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); print('补勾',n,i,round(r.sum()/zs.sum(),2))
        N,l,st,_=cv2.connectedComponentsWithStats(r); r=np.isin(l,[j for j in range(1,N) if st[j,4]>.03*r.sum()]).astype(np.uint8); I=1-r; N,l,st,_=cv2.connectedComponentsWithStats(I); r|=np.isin(l,[j for j in range(1,N) if st[j,4]<.004*r.sum()]).astype(np.uint8)
        a=cv2.resize(cv2.GaussianBlur(r.astype(np.float32),(0,0),1.),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); sm=f'{sys.argv[2]}/{n}_{i}.png'
        if n not in('w2','w3') and gy and os.path.exists(sm):
            r=(cv2.imread(sm,0)>127).astype(np.uint8)
            if n=='w1': r&=z
            r=cv2.morphologyEx(cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); N,l,st,_=cv2.connectedComponentsWithStats(r); r=np.isin(l,[j for j in range(1,N) if st[j,4]>.03*r.sum()]).astype(np.uint8); a=cv2.GaussianBlur(r.astype(np.float32),(0,0),1.6)
        if not gy: a=z.astype(np.float32)
        if n=='w2': d=np.abs(im.astype(np.float32)-np.median(im[16:60,40:260].reshape(-1,3),0)).max(-1); Y=np.arange(h)[:,None]/h; X=np.arange(w)[None]/w; a=np.where(Y<.38,np.clip((d-20)/16,0,1)*(X>.2)*(X<.86)*(Y>.14),a).astype(np.float32)
        every=np.maximum(every,a)
        if gy:
            al=np.maximum(al,a); W,H=(b[2]-b[0])*K,(b[3]-b[1])*K; t=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); ys,xs=np.where(t>.3); k=f'{n}_{i}'; out[k]=(t*255).astype(np.uint8); meta.append([k,n,b[0],b[1],int(np.floor(xs.min()/K))+b[0]-1,int(np.floor(ys.min()/K))+b[1]-1,int(np.ceil(xs.max()/K))+b[0]+2,int(np.ceil(ys.max()/K))+b[1]+2,gy,dp])
    M=cv2.GaussianBlur(cv2.dilate((every>.12).astype(np.uint8),np.ones((11,11),np.uint8)).astype(np.float32),(0,0),2.5)[...,None]; hard=cv2.dilate((M[...,0]>.02).astype(np.uint8),np.ones((7,7),np.uint8))
    k=6; s=cv2.inpaint(cv2.resize(im,(w//k,h//k),interpolation=cv2.INTER_AREA),(cv2.resize(hard,(w//k,h//k),interpolation=cv2.INTER_NEAREST)>0).astype(np.uint8),6,cv2.INPAINT_TELEA); s=cv2.resize(cv2.GaussianBlur(s,(0,0),1.5),(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32); r=np.random.default_rng(3); t=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=8,sigmaY=2.5); s*=(1+.06*t/t.std())[...,None]
    if sd: s=.75*cv2.imread(f'{S}/{n}_bg.webp').astype(np.float32)+.25*s
    bg=(im*(1-M)+s*M).clip(0,255).astype(np.uint8); cv2.imwrite(f'rich/{n}_bg.webp',bg,[cv2.IMWRITE_WEBP_QUALITY,95]); v=(im*al[...,None]+np.array([120,40,120])*(1-al[...,None])); pv.append([cv2.resize(j.astype(np.uint8),(int(w*430/h),430),interpolation=cv2.INTER_AREA) for j in(v,bg)])
np.savez_compressed('rich/fig.npz',meta=json.dumps(meta),**out)
if len(sys.argv)>3: cv2.imwrite(sys.argv[3],(255*(np.vstack([np.hstack([j[i] for j in pv]) for i in(0,1)])/255.)**.75).astype(np.uint8))
