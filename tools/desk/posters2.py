from ink import *
CREAM=(226,206,164); INK=(48,30,16); RED=(150,44,30); SEP=(96,62,32)
def save(n,p,**k): cv2.imwrite(f'study/w_{n}.png',cv2.cvtColor(p.out(**k),cv2.COLOR_RGBA2BGRA)); print(n,p.w,p.h)
def figure(p,x,y,H,st=0.,arm=1.,head=1.,brow=0.,leg=.48,hair=0,tool=None,c=(70,44,24),bulk=1.):
    "侧面走路的人形：st 前倾，arm 臂长，leg 腿占身高"
    hip=np.array([x,y-H*leg]); sh=hip+np.array([np.sin(st),-np.cos(st)])*H*(.80-leg); hd=sh+np.array([np.sin(st*1.5)+.10,-1.])*H*.115; u=H/100*bulk
    def cap(P,R):
        P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],40); Q=np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1); 
        k=np.ones(7)/7; Q=np.stack([np.convolve(np.r_[[Q[0,i]]*3,Q[:,i],[Q[-1,i]]*3],k,'valid') for i in(0,1)],1); r=np.interp(t,d,R)*u
        for q,w in zip(Q,r): p.ell(q[0],q[1],w,c=c)
        return Q
    b=st*.5
    cap([hip,(x-H*.05,y-H*leg*.5),(x-H*.15,y-H*.03),(x-H*.115,y-1)],[6.6,4.6,2.5,2]); cap([(x-H*.155,y-H*.015),(x-H*.075,y-1.5)],[1.9,1.5])
    a2=cap([sh+[0,H*.02],sh+[-H*.07,H*.17*arm],sh+[-H*.055+H*b*.2,H*.34*arm]],[3.7,2.8,2])
    cap([hip,(x+H*.085+H*b*.1,y-H*leg*.52),(x+H*.08,y-H*.035)],[7.4,5.1,2.7]); cap([(x+H*.07,y-H*.02),(x+H*.15,y-1.5)],[2.2,1.5])
    cap([hip,(hip+sh)/2+[H*.012,0],sh],[7.6,8.4,7.6]); cap([sh,hd],[4.6,3.8])
    a1=cap([sh+[0,H*.02],sh+[H*.055,H*.17*arm],sh+[H*.12,H*.31*arm]],[4.1,3.1,2.1]); q=min(1,brow/1.4); MOD=np.array([(0,-10.6),(-5.5,-9.6),(-9.6,-5),(-9.8,1),(-7,6.5),(-4.4,12),(3,12),(3.4,9.4),(8,10.4),(9,8.4),(8.6,7),(9.6,5.6),(9.2,4),(11.2,2.6),(9.2,-1),(9.1,-3.4),(8.4,-7),(5,-9.8)]); APE=np.array([(0,-7.2),(-5.5,-6.4),(-9.2,-2.4),(-9.2,2),(-7.4,6.5),(-5,12),(3.4,12),(4.4,9.8),(8.6,9.8),(12,8.6),(13.4,6.8),(13.6,5),(12.6,3.2),(11.4,1.6),(9.4,-.6),(10.9,-3),(8,-4.4),(4.6,-6.4)]); hp=(MOD*(1-q)+APE*q)*H*.0061*head; t=np.linspace(0,18,109)[:-1]; pp=np.r_[hp,hp[:1]]; hp=np.stack([np.interp(t,range(19),pp[:,i]) for i in(0,1)],1); hp=np.stack([np.convolve(np.r_[hp[-3:,i],hp[:,i],hp[:3,i]],np.ones(7)/7,'valid') for i in(0,1)],1); p.poly(hd+hp,c); p.ell(hd[0]-3.2*u*head*.8,hd[1]+1.2*u,1.1*u,1.6*u,c=tuple(int(v*1.35) for v in c))
    if hair: [p.line([hd+[-5*u+rg.normal(0,1.5)*u,-5*u+rg.uniform(0,7)*u],hd+[-7.5*u+rg.normal(0,1)*u,3*u+rg.uniform(0,8)*u]],1.1,c,230,.4) for _ in range(16)]
    h=a1[-1]
    if tool=='stone': p.poly(h+np.array([(-3,-1),(2,-6),(7,-2),(6,6),(0,8)])*u*.8,(120,104,84),ol=INK)
    if tool=='axe': p.poly(h+np.array([(-3,0),(1,-8),(5,0),(3,9),(-1,9)])*u*.8,(132,112,86),ol=INK)
    if tool=='spear': p.line([(h[0]-H*.10,y-2),(h[0]+H*.06,y-H*1.16)],1.9,(104,70,36),255,.3); q=np.array([h[0]+H*.06,y-H*1.16]); p.poly([q+[-2.2*u,3*u],q+[1.6*u,-7*u],q+[3.6*u,4*u]],(120,110,98),ol=INK)
    for _ in range(26): t=rg.uniform(.05,.95); q=hip*(1-t)+sh*t+[rg.uniform(-5,5)*u,0]; p.line([q,q+[2.4*u,3*u]],.7,tuple(int(v*1.6) for v in c),150,0)
def human():
    p=Page(.61,.86,'paper',21); w,h=p.w,p.h; p.text(w/2,44,'人类演化',44,INK,'brush','mm'); p.text(w/2,82,'同一时期，常有好几种人一起活着',21,(110,66,34),'hand','mm'); y=452
    p.line([(40,y),(w-40,y)],1.8,INK); M=175   # 每米多少点
    for x,n,a,H,k in((96,'地猿始祖种','440 万年前',1.2,dict(st=.30,arm=1.28,head=.86,brow=1.4,leg=.42,hair=1)),(232,'南方古猿','390～290 万',1.25,dict(st=.17,arm=1.18,head=.88,brow=1.3,leg=.44,hair=1)),(372,'能人','240～165 万',1.25,dict(st=.12,arm=1.1,head=.98,brow=1.,leg=.45,hair=1,tool='stone')),(516,'直立人','190～11 万',1.70,dict(st=.05,arm=1.,head=.94,brow=.9,leg=.49,hair=1,tool='axe')),(668,'尼安德特人','40～4 万',1.65,dict(st=.06,arm=.95,head=1.06,brow=.8,leg=.46,hair=1,tool='spear',bulk=1.16)),(836,'智人','30 万年前至今',1.72,dict(st=.03,arm=.97,head=1.02,brow=.1,leg=.50,hair=1,tool='spear'))):
        figure(p,x,y-2,H*M,c=(74+int(x*.03),46,26),**k); p.text(x+8,y+22,n,20,INK,a='mm'); p.text(x+8,y+46,a,15,RED,a='mm')
    for m in(0,.5,1.,1.5): p.line([(w-34,y-m*M),(w-24,y-m*M)],1.2,INK); p.text(w-38,y-m*M,f'{m:g}m',13,SEP,'fell','rm')
    x0,x1=70,w-70; X=lambda t:x1-(x1-x0)*(t/7.2)**.62; t0=596
    for t in(7,6,5,4,3,2,1,.5,.2,.05): p.line([(X(t),t0-20),(X(t),h-92)],.7,(150,120,80),150); p.text(X(t),t0-32,f'{t:g}' ,16,SEP,'fell','mm')
    p.text(x0-8,t0-58,'百万年前',17,SEP,a='lm')
    B=[('乍得沙赫人',7,6,(150,130,90)),('地猿',5.8,4.4,(134,120,72)),('阿法南方古猿  露西',3.9,2.9,(104,124,72)),('非洲南方古猿',3.3,2.1,(104,124,72)),('傍人',2.7,1.2,(96,112,110)),('能人',2.4,1.65,(170,120,60)),('直立人',1.9,.11,(176,98,54)),('海德堡人',.7,.2,(170,84,50)),('尼安德特人',.4,.04,(156,66,46)),('丹尼索瓦人',.3,.05,(146,70,70)),('弗洛勒斯人',.19,.05,(130,80,90)),('智人',.3,0,(160,40,28))]
    for i,(n,a,b,c) in enumerate(B): yy=t0+i*52; p.poly([(X(a),yy-9),(X(b),yy-9),(X(b),yy+9),(X(a),yy+9)],c,215,ol=INK,w=1.1); L=X(a)-10>x0+p.tw(n,19)+4; p.text(X(a)-10 if L else X(b)+10,yy,n,19,INK,a='rm' if L else 'lm')
    ev=[(3.3,'最早的石器'),(1.,'用火'),(.075,'贝壳项链')]; yb=h-78; p.line([(x0-10,yb),(x1+10,yb)],1.4,INK)
    for t,n in ev: p.ell(X(t),yb,4,c=RED); p.text(X(t),yb+20,n,17,RED,'hand','mm')
    p.pins([(12,12),(w-12,12),(12,h-12),(w-12,h-12)]); save('human',p)
def geo(p,x0,y0,w,h,lon0,land,sea=None,lat=(-58,84),tint=None,rv=True,coast=(84,54,30)):
    "把海岸线、河流画到纸上，返回 lon,lat -> 纸上坐标"
    f=natural(lon0); kx=w/2/f(np.array([[lon0+180.,0]]))[0,0]; ya,yb=f(np.array([[lon0,lat[1]*1.],[lon0,lat[0]*1.]]))[:,1]; ky=h/(ya-yb); g=lambda q:np.stack([x0+w/2+f(np.asarray(q,float))[...,0]*kx,y0+(ya-f(np.asarray(q,float))[...,1])*ky],-1)
    W,H=p.W,p.H; m=landmask(lambda q:g(np.stack([np.clip(q[:,0],lon0-180,lon0+180),q[:,1]],1))*S,W,H,lon0=lon0).astype(np.float32)/255; lk=landmask(lambda q:g(q)*S,W,H,'lakes_big',lon0).astype(np.float32)/255; box=np.zeros((H,W),np.float32); box[int(y0*S):int((y0+h)*S),int(x0*S):int((x0+w)*S)]=1; m=m*(1-lk)*box
    yy_,xx_=np.mgrid[0:H,0:W].astype(np.float32); la_=np.linspace(-89,89,179); e_=g(np.stack([np.full(179,lon0+180.),la_],1))*S; o_=np.argsort(e_[:,1]); xr=np.interp(np.arange(H),e_[o_,1],e_[o_,0]); xl=2*(x0+w/2)*S-xr; m=m*((xx_<xr[:,None]-7)&(xx_>xl[:,None]+7))
    a=np.asarray(p.im).astype(np.float32); 
    if sea is not None: q=(box*(1-m))[...,None]; a=a*(1-q)+a*np.array(sea,np.float32)/200*q
    d=cv2.distanceTransform((m<.5).astype(np.uint8),cv2.DIST_L2,5); 
    for k in(7,14,22): r=np.exp(-((d-k*S/2)/1.3)**2)*box*(m<.5)*(.40-.012*k); a*=1-r[...,None]*np.array([.6,.5,.35])   # 沿岸水纹
    yy,xx=np.mgrid[0:H,0:W]; col=np.zeros((H,W,3),np.float32); wt=np.full((H,W),1e-6,np.float32)
    for (lo,la,s,c) in tint or [(0,0,9e9,land)]: c0=g(np.array([[lo,la]]))[0]*S; e=np.exp(-(((xx-c0[0])**2+(yy-c0[1])**2)/(2*(s*S*w/360)**2))); col+=e[...,None]*np.array(c,np.float32); wt+=e
    col/=wt[...,None]; t=fbm(H,W,50,5); din=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); edge=np.exp(-din/(9*S))[...,None]; q=m[...,None]; a=a*(1-q)+q*(a/205*col*(1+.05*t[...,None])*(1.05-.28*edge)); E=cv2.morphologyEx((m*255).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)))/255.; a=a*(1-E[...,None]*.85)+np.array(coast)*E[...,None]*.85; p.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA')
    if rv:
        for t_ in json.load(open(GEO+'ne_50m_rivers_lake_centerlines.json'))['features']:
            G=t_['geometry']; 
            if not G or (t_['properties'].get('scalerank') or 9)>rv: continue
            for L in (G['coordinates'] if G['type'][0]=='M' else [G['coordinates']]): L=np.array(L)[:,:2]; Lx=(L[:,0]-lon0+180)%360-180+lon0; L=np.stack([Lx,L[:,1]],1); len(L)>1 and abs(np.diff(Lx)).max()<20 and p.d.line([tuple(v) for v in g(L)*S],fill=(70,92,112,190),width=2)
    return g
MT=[[(-150,62),(-138,60),(-125,54),(-117,49),(-112,43),(-107,38),(-105,33),(-103,25)],[(-122,47),(-121,42),(-119,37)],[(-82,35),(-78,39),(-72,44)],[(-76,8),(-78,0),(-77,-8),(-72,-15),(-68,-22),(-70,-32),(-72,-42),(-73,-50)],[(-5,33),(2,35),(8,36)],[(-1,43),(2,42.5)],[(6,45),(10,46.5),(14,47)],[(20,49),(25,46)],[(7,61),(13,65),(18,68)],[(59,52),(59,58),(61,64)],[(42,43),(47,42)],[(48,34),(52,30),(57,28)],[(70,36),(76,35),(82,30),(88,28),(95,29)],[(72,40),(80,42),(88,43)],[(82,36),(90,36),(98,38)],[(88,50),(95,50),(103,53),(112,56),(122,57)],[(128,64),(138,66),(146,65)],[(37,8),(39,11)],[(36,0),(35,-5),(35,-12)],[(28,-30),(24,-33)],[(147,-37),(150,-31),(147,-22)],[(137,36),(140,39)],[(100,27),(99,22)],[(170,-44),(172,-42)],[(138,-4),(145,-6)]]
def mountains(p,g,s=6,c=INK):
    for L in MT:
        q=g(np.array(L,float)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for t in np.arange(0,d[-1],s*1.7):
            x,y=np.interp(t,d,q[:,0])+rg.normal(0,s*.25),np.interp(t,d,q[:,1])+rg.normal(0,s*.25); k=s*rg.uniform(.8,1.25); p.poly([(x-k*.8,y),(x,y-k*1.25),(x+k*.8,y)],(190,164,116),190); p.line([(x-k*.8,y),(x,y-k*1.25),(x+k*.8,y)],1.,c,230,.15); [p.line([(x+k*.08*j,y-k*(1.1-.2*j)),(x+k*(.12+.13*j),y-k*.05)],.7,c,170,0) for j in range(1,4)]
def compass(p,x,y,R):
    for k in(R,R*.93,R*.62): p.ell(x,y,k,ol=INK,w=1)
    for i in range(32): a=np.pi*i/16; p.line([(x+np.sin(a)*R*.93,y-np.cos(a)*R*.93),(x+np.sin(a)*R*(.86 if i%2 else .8),y-np.cos(a)*R*(.86 if i%2 else .8))],.8,INK,220,0)
    for L,off,c in((.60,np.pi/4,(120,84,44)),(.98,0,(156,60,36))):
        for i in range(4):
            a=i*np.pi/2+off; t=np.array([np.sin(a),-np.cos(a)]); n=np.array([t[1],-t[0]]); o=np.array([x,y]); p.poly([o,o+t*R*L,o+(t+n)*R*.13],c,ol=INK,w=.8); p.poly([o,o+t*R*L,o+(t-n)*R*.13],(222,200,150),ol=INK,w=.8)
    p.ell(x,y,R*.07,c=(160,112,40),ol=INK)
    for t,a in(('N',0),('E',np.pi/2),('S',np.pi),('W',np.pi*1.5)): p.text(x+np.sin(a)*R*1.16,y-np.cos(a)*R*1.16,t,R*.26,INK,'fell','mm')
def ship(p,x,y,s,f=1):
    q=lambda P:np.array([(x+a*s*f,y+b*s) for a,b in P]); 
    p.poly(q([(-1.1,0),(-1.25,-.42),(-.8,-.30),(.55,-.28),(1.25,-.5),(.95,.12),(.6,.32),(-.75,.32)]),(128,82,42),ol=INK); [p.line(q([(-1.,-.1+.13*k),(.95,-.1+.13*k)]),.7,INK,180,.2) for k in range(3)]
    for m,h_ in((-.62,1.35),(.02,1.9),(.66,1.45)):
        p.line(q([(m,-.3),(m,-h_-.25)]),1.4,INK)
        for a,b,w in((.45,.62*h_,.40),(.66*h_,h_,.28)): p.poly(q([(m-w,-b),(m+w,-b),(m+w*1.18+.06,-(a+b)/2),(m+w,-a),(m-w,-a),(m-w*.72,-(a+b)/2)]),(228,210,166),ol=INK,w=.9); p.line(q([(m+.02,-b+.05),(m+.10,-a-.04)]),.6,INK,140)
        p.poly(q([(m,-h_-.25),(m+.36,-h_-.18),(m,-h_-.10)]),(156,48,32))
    for k in range(3): t=np.linspace(-1.7,1.7,30); p.line(np.stack([x+t*s,y+(.42+.13*k)*s+np.sin(t*5+k)*s*.05],1),.8,(80,92,96),190)
def serpent(p,x,y,s):
    for i in range(4): t=np.linspace(np.pi,2*np.pi,16); r=s*(.42-.06*i); a=np.stack([x+i*s*.86+np.cos(t)*r,y+np.sin(t)*r*1.25],1); p.line(a,s*.17,(86,104,80),255,.2); p.line(a,.9,INK,220); [p.line([(q[0],q[1]-s*.08),(q[0]+(q[0]-x-i*s*.86)*.2,q[1]-s*.2)],1.,INK,220,0) for q in a[2:-2:2]]
    h=np.array([x-s*.62,y-s*.62]); p.line([(x-s*.42,y),h+[s*.05,s*.12]],s*.16,(86,104,80),255,.2); p.poly(h+np.array([(-.42,.10),(-.1,-.16),(.16,-.02),(.10,.18),(-.38,.2)])*s,(86,104,80),ol=INK); p.ell(h[0]-s*.06,h[1]-s*.02,s*.03,c=(230,200,110))
    for k in range(2): t=np.linspace(-.7,3.2,40); p.line(np.stack([x+t*s,y+(.08+.12*k)*s+np.sin(t*9+k)*s*.04],1),.8,(80,92,96),190)
def arrow(p,P,c,w=2.4,al=235):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],50); Q=np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1); k=np.ones(11)/11
    for _ in range(2): Q[5:-5]=np.stack([np.convolve(Q[:,i],k,'valid') for i in(0,1)],1)
    p.line(Q,w,c,al,.15); e=Q[-1]-Q[-5]; e/=np.linalg.norm(e); n=np.array([-e[1],e[0]]); p.poly([Q[-1]+e*w*2.6,Q[-1]-e*w*1.4+n*w*2.1,Q[-1]-e*w*1.4-n*w*2.1],c,al)
def worldmap():
    p=Page(.62,.52,'paper',22); w,h=p.w,p.h; m=26; g=geo(p,m,m+34,w-2*m,h-2*m-62,11,(186,138,88),(136,176,186),lat=(-57,80),tint=[(20,5,26,(206,150,84)),(-100,45,45,(190,150,104)),(-60,-15,30,(178,148,96)),(100,50,50,(190,152,100)),(135,-25,24,(192,132,92))],rv=2)
    for a in((m,m+34,w-m,h-m-28),(m-5,m+29,w-m+5,h-m-23)): p.line([(a[0],a[1]),(a[2],a[1]),(a[2],a[3]),(a[0],a[3]),(a[0],a[1])],1.3,INK)
    p.text(w/2,30,'走出非洲',36,INK,'brush','mm'); G=lambda *L:g(np.array(L,float)); c=(166,38,28)
    for L in([(36,8),(43,12.5),(50,17),(57,24),(68,25),(78,20),(88,22),(98,16),(104,4),(115,-6),(127,-12),(134,-20)],[(37,9),(34,22),(36,32),(34,39),(24,43),(12,47),(0,46)],[(58,25),(66,38),(78,46),(92,53),(108,55)],[(98,17),(106,25),(113,34),(117,40)],[(118,42),(130,54),(150,63),(170,66),(189,65)],[(-170,65),(-152,64),(-134,57),(-124,46),(-114,35),(-101,22),(-88,14),(-78,4),(-74,-14),(-71,-32),(-72,-46)],[(35,5),(30,-8),(26,-22),(22,-32)],[(33,8),(18,10),(2,12)]): arrow(p,G(*L),c)
    for L in([(121,23),(121,14),(128,3),(142,-5),(155,-8),(168,-16),(179,-18)],[(-170,-14),(-158,-17),(-150,-17)]): arrow(p,G(*L),(30,84,110),1.9)
    for lo,la,t,dx,dy in((36,4,'30 万年前',52,16),(48,30,'约 6 万年前',54,-4),(134,-24,'约 5 万年前',0,18),(4,49,'4.5 万年前',-34,-16),(100,57,'4.5 万年前',0,-14),(112,37,'约 4 万年前',-44,-12),(-168,68,'约 2 万年前',78,-14),(-73,-40,'1.45 万年前',-52,2),(172,-22,'3 千年前',-8,18),(-150,-18,'1 千年前',4,16)): q=G((lo,la))[0]; p.text(q[0]+dx,q[1]+dy,t,15,INK,a='mm')
    q=G((37,7))[0]; p.ell(*q,6,c=c,ol=INK); compass(p,86,h-128,30); p.line([(w-268,h-26),(w-236,h-26)],2.4,c); p.text(w-230,h-26,'步行',15,INK,a='lm'); p.line([(w-176,h-26),(w-144,h-26)],2.,(30,84,110)); p.text(w-138,h-26,'划船：南岛语族',15,INK,a='lm'); p.text(m,h-26,'日期来自化石、石器和基因，仍在修正',15,(110,66,34),a='lm'); p.pins(); save('worldmap',p)
def deskmap():
    p=Page(1.02,.80,'paper',23,ppm=1500); w,h=p.w,p.h; m=64; gx,gy=m+22,m+22; g=geo(p,gx,gy,w-2*gx,h-2*gy,11,(190,170,120),(188,184,152),lat=(-62,84),rv=4,tint=[(-100,58,26,(150,166,168)),(-98,34,18,(160,166,176)),(-60,-12,22,(158,172,166)),(-66,-38,14,(186,172,150)),(-42,74,14,(170,184,186)),(12,50,14,(188,166,140)),(20,15,18,(196,184,132)),(24,-14,18,(204,154,128)),(60,62,26,(172,178,130)),(100,60,28,(178,180,134)),(75,24,14,(202,166,122)),(104,33,16,(192,190,134)),(45,27,12,(206,184,128)),(134,-25,18,(170,140,146)),(110,2,12,(186,176,120))])
    for lo in range(-150,181,30): L=np.stack([np.full(40,lo+11.),np.linspace(-60,82,40)],1); p.d.line([tuple(v) for v in g(L)*S],fill=(110,80,48,80),width=2)
    for la,c_ in[(l,(110,80,48,80)) for l in range(-60,81,20)]+[(0,(140,50,34,150)),(23.44,(140,50,34,110)),(-23.44,(140,50,34,110)),(66.56,(140,50,34,110))]: L=np.stack([np.linspace(-168,190,80),np.full(80,float(la))],1); p.d.line([tuple(v) for v in g(L)*S],fill=c_,width=2)
    mountains(p,g,8.5)
    for i,q in enumerate((m-18,m-6,m+10,m+16)): p.line([(q,q),(w-q,q),(w-q,h-q),(q,h-q),(q,q)],[2.4,1.,1.,1.8][i],INK)
    n=48
    for i in range(n):
        for a,b,cc,d in((m-6+(w-2*m+12)*i/n,m-6,m-6+(w-2*m+12)*(i+1)/n,m+10),(m-6+(w-2*m+12)*i/n,h-m-10,m-6+(w-2*m+12)*(i+1)/n,h-m+6)): i%2 and p.poly([(a,b),(cc,b),(cc,d),(a,d)],(70,42,22),215)
    for i in range(36):
        for a,cc in((m-6,m+10),(w-m-10,w-m+6)): b,d=[m-6+(h-2*m+12)*(i+k)/36 for k in(0,1)]; i%2 and p.poly([(a,b),(cc,b),(cc,d),(a,d)],(70,42,22),215)
    G=lambda lo,la:g(np.array([[lo,la]],float))[0]
    for t,s_,lo,la,sz,r in(('太平洋','Mare Pacificum',-138,8,36,0),('大西洋','Oceanus Atlanticus',-42,28,32,0),('印度洋','Oceanus Indicus',78,-22,32,0),('北冰洋','Oceanus Septentrionalis',10,79.5,22,0),('南大洋','Oceanus Australis',60,-54,24,0)): q=G(lo,la); p.text(*q,t,sz,(64,70,72),'brush','mm'); p.text(q[0],q[1]+sz*.78,s_,sz*.52,(84,84,80),'it','mm')
    for t,s_,lo,la in(('北美洲','America Septentrionalis',-101,47),('南美洲','America Meridionalis',-58,-11),('欧洲','Europa',22,51.5),('非洲','Africa',20,9),('亚洲','Asia',92,52),('大洋洲','Oceania',134,-25)): q=G(lo,la); p.text(*q,t,28,(110,38,24),'brush','mm'); p.text(q[0],q[1]+21,s_,14,(96,54,32),'it','mm')
    for t,lo,la in(('尼罗河',37,23),('亚马孙河',-63,1),('长江',113,27.5),('黄河',110,42),('撒哈拉',8,24),('喜马拉雅',86,25),('安第斯',-79,-19),('落基山',-124,40),('格陵兰',-41,73),('西伯利亚',105,65),('刚果河',22,-5),('阿拉伯海',64,14),('地中海',17,35),('加勒比海',-74,15),('马达加斯加',56,-19),('新西兰',163,-43),('巴塔哥尼亚',-55,-46),('密西西比河',-82,31),('伏尔加河',47,56),('恒河',80,28)): p.text(*G(lo,la),t,14.5,INK,'kai','mm',al=215)
    for lo,la,s_,f in((-30,8,21,1),(88,-38,20,-1),(-150,-33,20,1),(-150,36,17,-1)): ship(p,*G(lo,la),s_,f)
    serpent(p,*G(96,-47),28); serpent(p,*G(-14,-40),22); compass(p,*G(-118,-17),56)
    # 右下角的题签
    x,y=m+206,h-190; p.poly([(x-140,y-54),(x+140,y-54),(x+152,y-40),(x+140,y+58),(x-140,y+58),(x-152,y+44)],(222,202,156),245,ol=INK,w=2); p.line([(x-130,y-46),(x+130,y-46),(x+130,y+50),(x-130,y+50),(x-130,y-46)],.9,INK); p.text(x,y-14,'寰宇全图',42,INK,'brush','mm'); p.text(x,y+28,'山川 · 河流 · 海洋',18,(110,66,34),'kai','mm')
    st=fbm(p.H,p.W,340,77); a=np.asarray(p.im).astype(np.float32)*(1+.05*st)[...,None]; d=np.abs(np.hypot(*np.meshgrid(np.arange(p.W)-p.W*.79,np.arange(p.H)-p.H*.17))-62*S); a*=(1-.26*np.exp(-(d/(3.2*S))**2)*(.6+.4*np.clip(fbm(p.H,p.W,60,8),-1,1)))[...,None]*np.array([1,1,1.]); p.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); save('desk',p,torn=3.)
def civ():
    "三条大河的底稿，细节交给重画"
    SZ=(.21,.36); 
    def base(seed,sky,hills,field,river,bend):
        p=Page(*SZ,'paper',seed,ppm=2400); w,h=p.w,p.h; a=np.asarray(p.im).astype(np.float32)*0; yy=np.linspace(0,1,p.H)[:,None,None]; a+=np.array(sky[0])*(1-np.clip(yy/.36,0,1))+np.array(sky[1])*np.clip(yy/.36,0,1); p.im=Image.fromarray(np.clip(a*(1+.04*fbm(p.H,p.W,150,seed))[...,None],0,255).astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA'); hz=h*.36; x=np.linspace(0,w,60)
        for k,c in enumerate(hills): y=hz-26+k*12+np.interp(x,np.linspace(0,w,9),np.random.default_rng(seed+k).uniform(-34,10,9)); p.poly(np.r_[np.stack([x,y],1),[(w,h),(0,h)]],c)
        p.poly([(0,hz),(w,hz),(w,h),(0,h)],field[0]); g=np.random.default_rng(seed)
        for i in range(13):
            u=(i/13)**1.7; y0=hz+u*(h-hz); y1=hz+((i+1)/13)**1.7*(h-hz)
            for j in range(-5,6): X=lambda q,y:w/2+(q*(.10+.95*(y-hz)/(h-hz)))*w*.42; p.poly([(X(j,y0),y0),(X(j+1,y0),y0),(X(j+1,y1),y1),(X(j,y1),y1)],field[g.integers(len(field))],255,ol=(70,58,24),w=.7)
        t=np.linspace(0,1,40); cy=hz+t**1.5*(h-hz); cx=w/2+np.sin(t*5.2+bend)*w*.16*(.3+t); ww=5+t**1.4*w*.22; L=np.stack([cx-ww,cy],1); R=np.stack([cx+ww,cy],1); p.poly(np.r_[L-[5,0],(R+[5,0])[::-1]],(120,90,44)); p.poly(np.r_[L,R[::-1]],river,ol=(40,50,50)); 
        for k in range(16): i=g.integers(6,39); q=g.uniform(-.7,.7); p.line([(cx[i]+q*ww[i]-ww[i]*.2,cy[i]),(cx[i]+q*ww[i]+ww[i]*.2,cy[i])],1.1,tuple(min(255,v+50) for v in river),170)
        return p,w,h,hz,g,(cx,cy,ww)
    def palm(p,x,y,s): p.line([(x,y),(x+s*.08,y-s)],s*.07,(96,62,30)); [p.line([(x+s*.08,y-s),(x+s*.08+np.cos(a)*s*.25,y-s-np.sin(a)*s*.22-s*.04),(x+s*.08+np.cos(a)*s*.45,y-s-np.sin(a)*s*.12+s*.10)],s*.055,(58,92,36)) for a in np.linspace(-.3,3.4,9)]
    def boat(p,x,y,s): p.poly([(x-s,y-s*.35),(x-s*.7,y),(x+s*.7,y),(x+s,y-s*.35),(x+s*.6,y-s*.12),(x-s*.6,y-s*.12)],(110,70,34),ol=INK); p.line([(x,y-s*.1),(x,y-s*1.5)],1.4,INK); p.poly([(x+1,y-s*1.45),(x+s*.75,y-s*.4),(x+1,y-s*.3)],(232,214,172),ol=INK)
    # 美索不达米亚：两河、塔庙、泥砖城墙
    p,w,h,hz,g,R=base(61,((112,146,166),(232,196,140)),[(168,150,120)],[(150,144,62),(176,158,76),(118,128,52),(190,160,90)],(96,134,142),.4); cx=w*.50; y=hz+16
    for i in range(3): a=118-i*34; b=y-i*31; p.poly([(cx-a,b),(cx-a+9,b-31),(cx+a-9,b-31),(cx+a,b)],(196-i*8,142-i*6,84),ol=INK,w=1.5); [p.line([(cx-a+9+q*(2*a-18)/14,b-30),(cx-a+4+q*(2*a-8)/14,b-1)],1.1,(120,78,40),200) for q in range(15)]
    p.poly([(cx-13,y),(cx+13,y),(cx+6,y-93),(cx-6,y-93)],(224,178,112),ol=INK); p.poly([(cx-22,y-93),(cx+22,y-93),(cx+22,y-118),(cx-22,y-118)],(66,96,140),ol=INK); 
    for x0,x1 in((0,cx-120),(cx+122,w)): p.poly([(x0,y+6),(x1,y+6),(x1,y-20),(x0,y-20)],(186,136,82),ol=INK); [p.poly([(x,y-20),(x+7,y-20),(x+7,y-27),(x,y-27)],(186,136,82),ol=INK) for x in np.arange(x0+3,x1-8,14)]
    for x,yy,s in((46,h*.62,74),(78,h*.66,60),(w-52,h*.58,70),(w-86,h*.80,104),(38,h*.88,110),(w-30,h*.92,96)): palm(p,x,yy,s)
    boat(p,R[0][26],R[1][26],24); save('civ1_base',p,torn=0)
    # 尼罗河：金字塔、神庙塔门、三角帆
    p,w,h,hz,g,R=base(62,((104,148,178),(240,206,146)),[(208,172,112),(214,176,112)],[(92,122,44),(120,138,54),(150,148,64),(80,106,40)],(74,122,140),2.2); y=hz+2
    for x,s in((w*.72,118),(w*.40,92),(w*.17,52)): a=s*.62; p.poly([(x-a,y),(x,y-s*.80),(x+a,y)],(226,184,112),ol=INK,w=1.4); p.poly([(x+a*.18,y),(x,y-s*.80),(x+a,y)],(168,122,66),ol=INK); [p.line([(x-a*(1-k/9),y-s*.8*k/9),(x+a*(1-k/9),y-s*.8*k/9)],.7,(120,84,44),160) for k in range(1,9)]
    for x in(66,136): p.poly([(x-28,y+56),(x-21,y-4),(x+21,y-4),(x+28,y+56)],(214,170,104),ol=INK,w=1.4)
    p.poly([(90,y+56),(112,y+56),(112,y+12),(90,y+12)],(70,44,22),ol=INK)
    for x,yy,s in((40,h*.66,82),(w-40,h*.60,78),(w-72,h*.64,64),(w-34,h*.88,112),(30,h*.92,104)): palm(p,x,yy,s)
    boat(p,R[0][20],R[1][20],22); boat(p,R[0][31],R[1][31],38); save('civ2_base',p,torn=0)
    # 黄河：黄土塬、夯土台上的茅顶大殿（商代没有瓦、没有塔）
    p,w,h,hz,g,R=base(63,((130,150,158),(228,204,158)),[(150,140,112),(186,152,96),(196,156,92)],[(170,146,66),(196,162,80),(132,130,56),(178,140,72)],(150,136,96),4.); y=hz+44
    cx,cy,ww=R
    for k in range(150): i=int(g.integers(3,38)); q=g.uniform(-.85,.85); m=ww[i]*.12+2; t=np.linspace(-1,1,9); p.line(np.stack([cx[i]+q*ww[i]+t*m,cy[i]+np.sin(t*4+k)*1.1],1),.9,[(206,196,156),(112,96,60),(188,178,140)][k%3],200)
    for x,s in((w*.70,1.),(w*.27,.62)): b=96*s; p.poly([(x-b,y),(x+b,y),(x+b*.94,y-13*s),(x-b*.94,y-13*s)],(190,146,88),ol=INK); p.poly([(x-b*.8,y-13*s),(x+b*.8,y-13*s),(x+b*.8,y-42*s),(x-b*.8,y-42*s)],(150,96,54),ol=INK); [p.line([(x+q*b*.8,y-13*s),(x+q*b*.8,y-42*s)],3*s,(96,40,24)) for q in np.linspace(-1,1,9)]; p.poly([(x-b,y-39*s),(x+b,y-39*s),(x+b*.55,y-84*s),(x-b*.55,y-84*s)],(186,152,86),ol=INK,w=1.4); [p.line([(x+q*b*.55,y-84*s),(x+q*b,y-39*s)],.8,(120,88,44),190) for q in np.linspace(-1,1,26)]
    for x,yy,s in((36,h*.60,48),(w-36,h*.64,56),(28,h*.84,76),(w-34,h*.86,84)): p.line([(x,yy),(x,yy-s*.6)],s*.09,(84,54,28)); [p.ell(x+g.normal(0,s*.2),yy-s*.8+g.normal(0,s*.16),s*.15,c=[(92,108,44),(112,122,52),(74,92,38)][i%3]) for i in range(22)]
    boat(p,R[0][29],R[1][29],26); save('civ3_base',p,torn=0)
def globe():
    "地球仪的贴面：经纬方格展开，-180..180"
    W,H=3600,1800; m=landmask(lambda q:np.stack([(q[:,0]+180)*10,(90-q[:,1])*10],1),W,H).astype(np.float32)/255; lk=landmask(lambda q:np.stack([(q[:,0]+180)*10,(90-q[:,1])*10],1),W,H,'lakes_big').astype(np.float32)/255; m*=1-lk; lo,la=np.meshgrid(np.linspace(-180,180,W),np.linspace(90,-90,H)); t=fbm(H,W,120,6); t2=fbm(H,W,16,7,3)
    sea=np.array([62,98,78],np.float32)*(1+.09*t+.03*t2)[...,None]; col=np.zeros((H,W,3),np.float32); wt=np.full((H,W),1e-5,np.float32)
    for x,y,s_,c in((-100,52,24,(206,158,88)),(-98,33,14,(216,176,104)),(-60,-12,20,(196,132,86)),(-68,-38,12,(214,170,104)),(-42,74,14,(220,206,172)),(12,50,12,(196,138,92)),(10,20,16,(220,182,108)),(24,-14,16,(198,130,84)),(60,60,22,(204,166,98)),(105,60,24,(212,176,110)),(78,22,12,(200,136,86)),(104,34,14,(216,168,94)),(45,26,10,(222,188,120)),(134,-25,16,(202,140,92)),(0,-85,30,(222,210,180))): e=np.exp(-(((lo-x)*np.cos(np.radians(la)))**2+(la-y)**2)/(2*s_*s_)); col+=e[...,None]*np.array(c,np.float32); wt+=e
    col/=wt[...,None]; din=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); dout=cv2.distanceTransform((m<.5).astype(np.uint8),cv2.DIST_L2,5); a=sea*(1-m[...,None])+col*(1+.06*t+.05*t2)[...,None]*(1.04-.3*np.exp(-din/22))[...,None]*m[...,None]
    for k in(6,13): a*=1-(np.exp(-((dout-k)/1.6)**2)*(m<.5)*.35)[...,None]
    E=cv2.morphologyEx((m*255).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)))/255.; a=a*(1-.9*E[...,None])+np.array([40,24,12])*.9*E[...,None]; p=Page.__new__(Page); p.W,p.H,p.w,p.h=W,H,W//S,H//S; p.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA'); g=lambda q:np.stack([(np.asarray(q,float)[...,0]+180)*5,(90-np.asarray(q,float)[...,1])*5],-1)
    for x in range(-180,181,15): p.d.line([(g((x,75))*S)[0],(g((x,75))*S)[1],(g((x,-75))*S)[0],(g((x,-75))*S)[1]],fill=(196,150,72,120),width=2)
    for y in(-60,-45,-30,-15,15,30,45,60): p.d.line([0,(90-y)*10,W,(90-y)*10],fill=(196,150,72,110),width=2)
    for i in range(72): p.d.rectangle([i*50,892,i*50+50,908],fill=(214,170,84,255) if i%2 else (70,34,18,255))
    for y in(23.44,-23.44): [p.d.line([i*40,(90-y)*10,i*40+22,(90-y)*10],fill=(170,60,36,230),width=3) for i in range(90)]
    for t_ in json.load(open(GEO+'ne_50m_rivers_lake_centerlines.json'))['features']:
        G=t_['geometry']
        if G and (t_['properties'].get('scalerank') or 9)<=4:
            for L in (G['coordinates'] if G['type'][0]=='M' else [G['coordinates']]): L=np.array(L)[:,:2]; len(L)>1 and p.d.line([tuple(v) for v in g(L)*S],fill=(58,92,84,220),width=3)
    mountains(p,g,5.5,(50,28,14))
    for t_,x,y,sz in(('太平洋',-150,6,20),('太平洋',160,20,18),('大西洋',-36,24,18),('印度洋',78,-20,18),('南大洋',-20,-58,14),('北冰洋',0,82,12)): p.text(*g((x,y)),t_,sz,(214,186,120),'brush','mm')
    for t_,x,y in(('北美洲',-101,45),('南美洲',-58,-10),('欧洲',24,52),('非洲',20,8),('亚洲',92,50),('大洋洲',134,-25),('南极洲',60,-80)): p.text(*g((x,y)),t_,14,(92,30,18),'brush','mm')
    for x,y,s_ in((-34,2,8),(85,-36,8),(-128,-30,9),(-165,36,8)): ship(p,*g((x,y)),s_)
    cv2.imwrite('study/w_globe.webp',np.asarray(p.im)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,95]); print('globe')
