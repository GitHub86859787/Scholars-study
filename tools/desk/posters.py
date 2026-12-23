"书房墙上的海报：内容都按真实的知识画。输出 study/w_*.png"
from ink import *
import sys
OUT='study/'; CREAM=(226,206,164); INK=(48,30,16); RED=(150,44,30); GR=(58,96,52); BL=(40,74,112)
def save(n,p,**k): cv2.imwrite(OUT+f'w_{n}.png',cv2.cvtColor(p.out(**k),cv2.COLOR_RGBA2BGRA)); print(n,p.w,p.h)
def frame(p,c=(96,78,40),m=8):
    for q in(m,m+5): p.line([(q,q),(p.w-q,q),(p.w-q,p.h-q),(q,p.h-q),(q,q)],.9 if q>m else 1.5,c,200)
def cosmos():
    p=Page(.70,.32,'dark',11); p.stars(1100,1); frame(p); w,h=p.w,p.h; y=h*.50
    neb=np.clip(fbm(p.H,p.W,300,4)*.5+.1,0,1)[...,None]*np.array([18,14,42]); p.add(neb*np.linspace(.1,1,p.W)[None,:,None])
    f=lambda u:np.interp(u,[0,.05,.12,.3,1],[2,52,74,92,122])   # 空间膨胀的外廓
    for sg in(-1,1): u=np.linspace(0,1,60); p.line(np.stack([92+u*(w-150),y+sg*f(u)],1),1.1,(120,96,50),170)
    for u in(.05,.12,.3,.5,.75,1.): t=np.linspace(0,2*np.pi,50); p.line(np.stack([92+u*(w-150)+np.cos(t)*f(u)*.16,y+np.sin(t)*f(u)],1),.8,(120,96,50),110)
    p.glow(92,y,34,(255,170,70),1.15,ray=1.); p.glow(92,y,60,(200,50,50),.55)
    for x in np.linspace(130,250,16): p.glow(x,y+rg.normal(0,20),7,(255,110,50),.45)
    p.glow(292,y,26,(255,130,60),.8); 
    for i in range(420): a=rg.uniform(0,6.28); r=abs(rg.normal(0,1)); p.ell(292+np.cos(a)*r*10,y+np.sin(a)*r*44,.8,c=[(255,140,60),(90,140,230),(250,200,120)][i%3],al=170)
    for x,q,s in((420,-26,11),(446,20,9),(470,-6,13)): p.glow(x,y+q,s,(150,190,255),1.,ray=.8)
    def gal(x,yy,r,t,c,sd):
        g=np.random.default_rng(sd); p.glow(x,yy,r*.35,(255,220,170),.9)
        for i in range(int(r*26)): a=g.random()*3.2; q=r*(.12+a*.30); b=a*2.2+np.pi*(i%2)+g.normal(0,.22); X,Y=np.cos(b)*q,np.sin(b)*q*.42; X,Y=X*np.cos(t)-Y*np.sin(t),X*np.sin(t)+Y*np.cos(t); p.ell(x+X,yy+Y,.6+.7*g.random(),c=c,al=int(90+120*g.random()))
    gal(585,y-34,34,.4,(130,170,255),2); gal(640,y+40,24,-.6,(255,200,150),3); gal(735,y+6,40,.2,(140,180,255),4); gal(800,y-62,22,1.,(190,170,255),5); gal(862,y+56,26,-.3,(150,190,255),6)
    p.glow(925,y-14,13,(255,215,120),1.2,ray=.5)
    for i,r in enumerate((24,34,45)): p.ell(925,y-14,r,r*.36,ol=(150,130,80),al=150,w=.7); p.ell(925+r*np.cos(i*2+1),y-14+r*.36*np.sin(i*2+1),2.2,c=[(180,150,110),(90,150,230),(210,110,70)][i])
    p.glow(1030,y+10,30,(70,130,220),.5); p.ell(1030,y+10,20,c=(36,84,140))
    for q in((1024,2,9,6),(1037,14,8,9),(1022,20,6,4)): p.ell(q[0],y+q[1],q[2],q[3],c=(66,112,60))
    p.line([(60,h-86),(w-44,h-86)],1.4,CREAM,210,.3)
    for x,a,b in((92,'138 亿年前','大爆炸'),(292,'+38 万年','光第一次自由穿行'),(446,'+1～2 亿年','第一批恒星'),(612,'+4 亿年','最早的星系'),(770,'约 130 亿年前','银河系开始形成'),(925,'46 亿年前','太阳系'),(1040,'38 亿年前','生命')):
        p.line([(x,h-92),(x,h-79)],1.3,CREAM); p.text(x,h-74,a,17,(236,190,110),a='mt'); p.text(x,h-53,b,16,CREAM,a='mt')
    p.text(20,18,'空间本身在膨胀',17,(180,160,120)); p.text(w-20,18,'宇宙微波背景：2.725 K',17,(180,160,120),a='rt'); save('cosmos',p,torn=0)
def galaxy():
    p=Page(.235,.305,'dark',12); p.stars(420,2); frame(p); cx,cy=p.w/2,p.h*.46; g=np.random.default_rng(8); p.glow(cx,cy,60,(70,100,190),.55)
    for i in range(9000):
        a=g.random()*4.4; r=16+a*34; arm=i%4; b=a*1.28+arm*np.pi/2+g.normal(0,.13+.05*(arm%2)); X=np.cos(b)*r+g.normal(0,3); Y=np.sin(b)*r+g.normal(0,3); y2=Y*.62; X,y2=X*.95-y2*.30,X*.30+y2*.95
        c=[(120,160,255),(160,190,255),(255,190,170),(210,215,255)][int(g.random()**2*4)]; p.ell(cx+X,cy+y2,.5+.8*g.random()**3,c=c,al=int(60+130*g.random()*(1-a/6)))
    p.glow(cx,cy,17,(255,205,130),1.15); sx,sy=cx+52,cy+58; p.ell(sx,sy,3,c=(255,226,120)); p.line([(sx+4,sy+4),(sx+36,sy+48)],1,(236,190,110)); p.text(sx+34,sy+50,'太阳',18,(236,190,110),a='mt'); p.text(cx,cy-134,'银心：人马座 A*',16,CREAM,a='mm')
    p.text(cx,p.h-64,'银河系 · 直径约 10 万光年',17,CREAM,a='mm'); p.text(cx,p.h-40,'太阳距银心 2.6 万光年',17,(236,190,110),a='mm'); p.text(cx,p.h-20,'绕一圈约 2.3 亿年',15,(170,150,112),a='mm'); save('galaxy',p,torn=0)
def star():
    p=Page(.455,.305,'dark',13); p.stars(520,3); frame(p); w,h=p.w,p.h; m=h*.5
    for i in range(700): p.ell(66+rg.normal(0,18),m+rg.normal(0,26),1.1,c=[(170,90,150),(230,130,110),(110,110,200)][i%3],al=110)
    p.glow(66,m,14,(255,150,90),.5); p.text(66,m+66,'星云',18,CREAM,a='mm'); ar=lambda a,b:(p.line([a,b],1.3,(200,160,80)),p.poly([b,(b[0]-10*np.cos(q:=np.arctan2(b[1]-a[1],b[0]-a[0]))+5*np.sin(q),b[1]-10*np.sin(q)-5*np.cos(q)),(b[0]-10*np.cos(q)-5*np.sin(q),b[1]-10*np.sin(q)+5*np.cos(q))],(200,160,80)))
    ar((100,m-12),(160,m-84)); ar((100,m+12),(160,m+90)); a,b=m-96,m+100
    p.glow(190,a,13,(255,220,110),1.2); p.text(190,a+34,'类太阳恒星',16,CREAM,a='mm'); p.text(190,a+52,'约 100 亿年',15,(236,190,110),a='mm'); ar((222,a),(272,a)); p.glow(322,a,30,(255,90,40),1.05); p.text(322,a+56,'红巨星',17,CREAM,a='mm'); ar((374,a),(422,a))
    for i in range(900): t=rg.uniform(0,6.28); r=rg.normal(27,4); p.ell(472+np.cos(t)*r,a+np.sin(t)*r*.8,1.1,c=[(90,200,200),(230,110,130)][int(r>28)],al=130)
    p.glow(472,a,4,(210,230,255),1.2); p.text(472,a+50,'行星状星云',16,CREAM,a='mm'); ar((514,a),(566,a)); p.glow(604,a,6,(220,235,255),1.2,ray=1); p.text(604,a+50,'白矮星',17,CREAM,a='mm'); p.text(604,a+69,'地球大小',14,(170,150,112),a='mm')
    p.glow(190,b,20,(130,170,255),1.2); p.text(190,b+42,'大质量恒星',16,CREAM,a='mm'); p.text(190,b-46,'几百万年',15,(236,190,110),a='mm'); ar((228,b),(268,b)); p.glow(326,b,40,(255,70,30),1.); p.text(326,b+62,'红超巨星',16,CREAM,a='mm'); ar((388,b),(424,b))
    for i in range(70): t=rg.uniform(0,6.28); r=rg.uniform(18,50); p.line([(472+np.cos(t)*7,b+np.sin(t)*7),(472+np.cos(t)*r,b+np.sin(t)*r)],.8,[(255,210,120),(255,130,70),(150,180,255)][i%3],150,0)
    p.glow(472,b,16,(255,230,170),1.3,ray=.6); p.text(472,b+62,'超新星',17,CREAM,a='mm'); ar((524,b-10),(574,b-32)); ar((524,b+10),(574,b+36)); p.glow(606,b-36,5,(150,200,255),1.3,ray=1.2); p.text(620,b-14,'中子星',16,CREAM,a='mm'); p.ell(606,b+36,15,5,ol=(255,160,70),w=2); p.glow(606,b+36,9,(255,130,40),.6); p.ell(606,b+34,7.5,c=(0,0,0)); p.text(622,b+62,'黑洞',16,CREAM,a='mm'); save('star',p,torn=0)
EL='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split()
CN='氢氦锂铍硼碳氮氧氟氖钠镁铝硅磷硫氯氩钾钙钪钛钒铬锰铁钴镍铜锌镓锗砷硒溴氪铷锶钇锆铌钼锝钌铑钯银镉铟锡锑碲碘氙铯钡镧铈镨钕钷钐铕钆铽镝钬铒铥镱镥铪钽钨铼锇铱铂金汞铊铅铋钋砹氡钫镭锕钍镤铀镎钚镅锔锫锎锿镄钔锘铹'
def pos(z):
    for a,b,r in((1,2,1),(3,10,2),(11,18,3),(19,36,4),(37,54,5),(55,86,6),(87,118,7)):
        if a<=z<=b: break
    i=z-a
    if r==1: return r,1 if i==0 else 18
    if r<=3: return r,i+1 if i<2 else i+11
    if r<=5: return r,i+1
    if i<2: return r,i+1
    if i<17: return r+2.35,i+1+.0+1    # 镧系、锕系各 15 个，单独两行
    return r,i-14+0+1
def elements():
    p=Page(.64,.56,'paper',14); w,h=p.w,p.h; x0,y0=34,104; cw=(w-2*x0)/18; ch=76
    p.text(w/2,30,'每一种元素都有来历',34,INK,'brush','mm')
    org={'大爆炸':((214,176,92),[1,2]),'宇宙射线':((150,120,170),[4,5]),'小质量恒星':((206,132,84),[3,6,7]+list(range(38,42))+[48,50,56,57,58,59,60,80,81,82]),'大质量恒星爆发':((120,152,176),[8,9,10,11,12,13,14,15,16,17,18,19,20,30,31,32,33,34,35,36,37]),'白矮星爆发':((214,206,190),list(range(21,30))),'中子星并合':((186,110,96),[42,44,45,46,47,49]+list(range(51,56))+[62]+list(range(63,80))+[83,90,92]),'人造或极短寿':((172,168,150),[43,61]+list(range(84,90))+[91]+list(range(93,119)))}
    col={z:c for c,l in org.values() for z in l}
    for i,(k,(c,_)) in enumerate(org.items()): x=236+(i%4)*156; y=60+(i//4)*26+0; p.d.rectangle([x*S,y*S,(x+20)*S,(y+17)*S],fill=c+(255,),outline=INK+(255,),width=2); p.text(x+27,y+9,k,18,INK,a='lm')
    for z in range(1,119):
        r,c=pos(z); x,y=x0+(c-1)*cw,y0+(r-1)*ch*.0+(r-1)*ch; k=.94+.12*rg.random(); q=tuple(int(v*k) for v in col[z]); p.d.rectangle([(x+1.5)*S,(y+1.5)*S,(x+cw-1.5)*S,(y+ch-1.5)*S],fill=q+(215,)); p.line([(x+1,y+1),(x+cw-1,y+1),(x+cw-1,y+ch-1),(x+1,y+ch-1),(x+1,y+1)],1.,INK,220,.25)
        p.text(x+5,y+4,str(z),13,INK,'fell'); p.text(x+cw/2,y+ch*.47,EL[z-1],27,INK,'fell','mm'); 
        if z<=103: p.text(x+cw/2,y+ch*.82,CN[z-1],15,(70,46,26),'kai','mm')
    for r,t in((6,'57–71'),(7,'89–103')): x,y=x0+2*cw,y0+(r-1)*ch; p.text(x+cw/2,y+ch/2,t,14,RED,'fell','mm')
    p.line([(x0+2.5*cw,y0+6.75*ch),(x0+2.5*cw,y0+7.3*ch)],1,RED,180); p.text(w/2,h-22,'我们身上的碳、氧、铁，都曾在恒星里待过。',21,(96,58,30),'hand','mm'); p.pins(); save('elements',p)
def earth():
    p=Page(.485,.455,'dark',15); p.stars(120,5); frame(p); R=int(p.h*.365); cx,cy=R+24,p.h//2; n=2*R*S; yy,xx=np.mgrid[0:n,0:n]; u,v=(xx/n*2-1),(1-yy/n*2); r=np.hypot(u,v); w=np.sqrt(np.clip(1-r*r,0,1)); la0,lo0=np.radians(12),np.radians(-40)
    y2=v*np.cos(la0)+w*np.sin(la0); z2=w*np.cos(la0)-v*np.sin(la0); lat=np.degrees(np.arcsin(np.clip(y2,-1,1))); lon=np.degrees(lo0+np.arctan2(u,z2)); W=3600; m=landmask(lambda q:np.stack([(q[:,0]+180)*10,(90-q[:,1])*10],1),W,1800); q=cv2.remap(m,((lon+180)%360*10).astype(np.float32),((90-lat)*10).astype(np.float32),cv2.INTER_LINEAR)/255.
    sh=(.35+.65*np.clip(u*-.35+v*.45+w*.8,0,1))[...,None]; t=fbm(n,n,60,3)[...,None]; ice=np.clip((np.abs(lat)-66)/6,0,1)[...,None]*(q[...,None]); a=(np.array([34,84,142])*(1+.06*t))*(1-q[...,None])+np.where(np.abs(lat[...,None])<28,np.array([82,124,58]),np.array([122,124,70]))*(1+.12*t)*q[...,None]; a=a*(1-ice)+np.array([215,220,222])*ice; e=cv2.dilate((q*255).astype(np.uint8),np.ones((5,5)))/255.-q; a*=1-.7*np.clip(e,0,1)[...,None]; a*=sh
    cut=(u>0)&(v>0); rk=r*6371; L=[(6371,(120,92,56)),(6336,(168,66,34)),(5711,(196,84,34)),(3480,(232,146,44)),(1221,(255,224,130))]; c=np.zeros(a.shape)
    for k,(rad,cc) in enumerate(L): c[rk<=rad]=cc
    c*=(1+.05*t+.05*np.sin(np.arctan2(v,u)*30+t[...,0]*2)[...,None])*(.72+.28*(1-r))[...,None]
    for rad,_ in L: c[np.abs(rk-rad)<14]*=.35
    a=np.where(cut[...,None],c,a); a[(cut)&((u<.012)|(v<.012))]*=.4; al=(r<.998); o=np.asarray(p.im).astype(np.float32).copy(); Y,X=int(cy*S-n/2),int(cx*S-n/2); s=o[Y:Y+n,X:X+n]; o[Y:Y+n,X:X+n]=np.where(al[...,None],a,s); p.im=Image.fromarray(np.clip(o,0,255).astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA')
    X=cx+R+22
    for (rad,yy_,a,b,tt) in((6350,.10,'地壳','厚 5～70 千米',''),(6000,.27,'上地幔','到 660 千米',''),(4600,.44,'下地幔','到 2890 千米',''),(2350,.61,'外核 · 液态铁','到 5150 千米',''),(700,.78,'内核 · 固态铁','到 6371 千米','')):
        y=p.h*yy_+14; an=np.radians(np.clip(72-(yy_-.1)*110,8,75)); q=(cx+np.cos(an)*R*rad/6371,cy-np.sin(an)*R*rad/6371); p.ell(*q,2.4,c=(255,240,200)); p.line([q,(X-14,y+2),(X-5,y+2)],1.,(220,120,70),220,.2); p.text(X,y-15,a,18,CREAM); p.text(X,y+9,b,15,(236,176,100),al=230)
    p.text(X,p.h-52,'外核流动，',16,(170,150,112)); p.text(X,p.h-32,'生出地球磁场',16,(170,150,112)); save('earth',p,torn=0)
def planet():
    p=Page(.395,.315,'dark',16); p.stars(150,6); frame(p); w,h=p.w,p.h; X=lambda f:70+(np.log10(f)-np.log10(3))/(np.log10(.15)-np.log10(3))*(w-120); Y=lambda T:h-62-(T-2300)/(6600-2300)*(h-120)
    T=np.linspace(2300,6600,30); a=np.r_[[(X(1.05*(.82+.18*(t-2300)/4300)),Y(t)) for t in T],[(X(.36*(.62+.38*(t-2300)/4300)),Y(t)) for t in T[::-1]]]; p.poly(a,(40,110,70),90); 
    for q in(a[:30],a[30:]): p.line(q,1.4,(110,190,110),220)
    p.line([(62,28),(62,h-60),(w-26,h-60)],1.6,CREAM,230)
    for f in(2,1,.5,.25): p.line([(X(f),h-60),(X(f),h-54)],1.2,CREAM); p.text(X(f),h-50,str(f),14,CREAM,'fell','mt')
    for t in(3000,4000,5000,6000): p.line([(56,Y(t)),(62,Y(t))],1.2,CREAM); p.text(53,Y(t),str(t),13,CREAM,'fell','rm')
    p.text(w/2,h-16,'接收到的星光（地球 = 1）',15,(236,190,110),a='mm'); p.text(70,16,'恒星温度 K',14,(236,190,110)); 
    for n,f,t,r,c,dx,dy in(('金星',1.91,5772,7,(226,190,120),0,-16),('地球',1.,5772,8,(90,150,230),0,-18),('火星',.43,5772,5,(214,110,70),0,-15),('开普勒-452b',1.10,5757,10,(170,150,120),-44,24),('开普勒-442b',.70,4402,8,(150,170,130),0,20),('TRAPPIST-1e',.65,2566,6,(120,160,190),4,-15),('比邻星 b',.65,3050,7,(200,130,100),0,-16)): p.glow(X(f),Y(t),r*1.2,c,.35); p.ell(X(f),Y(t),r,c=c); p.ell(X(f)-r*.3,Y(t)-r*.35,r*.3,c=(255,245,225),al=120); p.text(X(f)+dx,Y(t)+dy,n,14,CREAM,a='mm')
    p.text(X(.62),Y(5150),'液态水可以存在',17,(150,220,150),'hand','mm'); save('planet',p,torn=0)
TREE=['生命',['细菌',['蓝细菌'],['变形菌'],['放线菌'],['厚壁菌']],['古菌',['产甲烷古菌'],['嗜热古菌'],['阿斯加德古菌']],['真核生物',['原生生物',['纤毛虫'],['硅藻'],['变形虫']],['植物',['绿藻'],['苔藓'],['蕨类'],['裸子植物',['银杏'],['松柏']],['被子植物',['玉兰'],['禾草'],['豆类']]],['真菌',['酵母'],['蘑菇'],['霉菌']],['动物',['海绵'],['水母'],['两侧对称动物',['节肢动物',['三叶虫†'],['昆虫'],['蟹']],['软体动物',['章鱼'],['蜗牛']],['环节动物'],['棘皮动物',['海星']],['脊椎动物',['鲨鱼'],['硬骨鱼'],['两栖类'],['爬行类',['龟'],['蜥蜴'],['鳄'],['恐龙†'],['鸟类']],['哺乳类',['鸭嘴兽'],['有袋类'],['象'],['蝙蝠'],['鲸'],['猫'],['灵长类',['猿'],['人']]]]]]]]
def life():
    p=Page(.50,1.27,'paper',17); w,h=p.w,p.h; p.text(w/2,46,'生命之树',52,INK,'brush','mm'); p.text(w/2,86,'不是往上爬的梯子，是不断分岔的树',22,(110,66,34),'hand','mm')
    BR=(74,44,22); g=np.random.default_rng(9)
    def branch(a,b,w0,w1,bend=0,c=BR):
        a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.array([-d[1],d[0]]); t=np.linspace(0,1,16)[:,None]; P=a*(1-t)+b*t+n*bend*4*t*(1-t); ws=np.linspace(w0,w1,16); e=np.gradient(P,axis=0); e/=np.linalg.norm(e,axis=1)[:,None]; q=np.stack([-e[:,1],e[:,0]],1); z=g.normal(0,.05,(16,1)); L=P+q*(ws[:,None]/2)*(1+z); R=P-q*(ws[:,None]/2)*(1-z); p.poly(np.r_[L,R[::-1]],c); 
        if w0>5: 
            for k in(-.25,.1,.32): p.line(P+q*ws[:,None]*k,.8,(130,86,44) if k<0 else (40,24,12),150,.4)
        return P
    def twigs(P,n,L):
        for _ in range(n):
            i=int(g.integers(3,15)); a=P[i]; e=P[i]-P[i-1]; th=np.arctan2(e[1],e[0])+g.choice([-1,1])*g.uniform(.45,1.1); l=L*g.uniform(.5,1.2); q=a+np.array([np.cos(th),np.sin(th)-.35])*l; B=branch(a,q,2.4,.9,g.normal(0,.12))
            for j in range(3): t=a+(q-a)*(.45+.27*j); s_=th+g.choice([-1,1])*g.uniform(.5,1.1); leaf(*t,s_,g.uniform(8,14),tuple(int(v*g.uniform(.8,1.25)) for v in (96,108,48)))
            if g.random()<.5: branch(a+(q-a)*.55,a+(q-a)*.55+np.array([np.cos(th+.8),np.sin(th+.8)-.3])*l*.5,1.4,.7)
    def leaf(x,y,a,s,c): t=np.linspace(0,np.pi,9); d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); u=(1-np.cos(t))/2; q=np.sin(t)*.32; P=np.array([x,y])+np.r_[u[:,None]*d+q[:,None]*n,(u[:,None]*d-q[:,None]*n)[::-1]]*s; p.poly(P,c,225); p.line([(x,y),np.array([x,y])+d*s*.9],.7,(50,50,20),180,0)
    COL={'细菌':(110,92,60),'古菌':(142,80,50),'原生生物':(74,110,112),'植物':(82,110,48),'真菌':(150,104,60),'动物':(150,60,40)}
    X0=w/2; base=h-128; K=1.22; branch((X0,base+34),(X0,base-210),46,34,.01)
    for s in(-1,1):
        for k in range(4): branch((X0+s*(6+k*4),base+18),(X0+s*(38+k*34),base+48+rg.uniform(-4,8)),12-k*2,2,.12*s)
    def tip(x,y,name,c,side,sz=19): 
        for k in range(5): leaf(x+g.normal(0,9),y+g.normal(0,8),g.uniform(-2.8,-.3),g.uniform(12,20),tuple(int(v*g.uniform(.85,1.2)) for v in c))
        nm=name.replace('†',''); w_=p.tw(nm,sz); p.text(x+side*24,y,nm,sz,INK,'kai','lm' if side>0 else 'rm'); '†' in name and p.text(x+side*(30+w_),y,'†',sz,RED,'fell','mm')
    # 细菌、古菌：最低的两根大枝
    def fan(root,ctrl,node,names,c,side,x,ys,title,w0):
        P=branch(root,ctrl,w0,w0*.55,.12*side); twigs(P,7,46)
        for i,(nm,y) in enumerate(zip(names,ys)): q=(x+side*(i%2)*14,y); branch(P[-1],q,w0*.38,2.2,.10*side*(1 if i%2 else -1)); twigs(np.linspace(P[-1],q,16),2,24); tip(*q,nm,c,side)
        p.text(ctrl[0]-side*4,ctrl[1]+30,title,30,c,'brush','mm')
    fan((X0-10,base-60),(X0-150,base-190),0,['变形菌','蓝细菌','放线菌','厚壁菌'],COL['细菌'],-1,X0-216,[base-110,base-170,base-232,base-292],'细菌',26)
    fan((X0+10,base-100),(X0+140,base-215),0,['产甲烷古菌','嗜热古菌','阿斯加德古菌'],COL['古菌'],1,X0+190,[base-150,base-220,base-288],'古菌',22)
    P=branch((X0,base-205),(X0+4,base-1130),34,17,.015); twigs(P,10,60); at=lambda y:np.array([np.interp(-y,-P[:,1],P[:,0]),y]); p.text(X0+30,base-332,'真核',26,(96,54,26),'brush','lm')
    p.text(X0-26,base-332,'内共生：线粒体',17,RED,'hand','rm')
    fan(at(base-360),(X0-128,base-440),0,['变形虫','纤毛虫','硅藻'],COL['原生生物'],-1,X0-210,[base-372,base-432,base-490],'原生生物',16)
    fan(at(base-400),(X0+126,base-500),0,['绿藻','苔藓','蕨类','银杏','松柏','玉兰','禾草'],COL['植物'],1,X0+224,[base-388,base-438,base-488,base-538,base-588,base-638,base-688],'植物',18)
    fan(at(base-560),(X0-120,base-620),0,['酵母','霉菌','蘑菇'],COL['真菌'],-1,X0-208,[base-560,base-616,base-672],'真菌',14)
    p.text(X0+34,base-742,'动物',30,COL['动物'],'brush','lm')
    G=[(-1,770,[('海绵',-232,-744),('水母',-250,-800)]),(1,800,[('蛙',236,-770),('龟',254,-826),('蜥蜴',240,-882)]),(-1,860,[('章鱼',-240,-872),('蜗牛',-256,-928),('蚯蚓',-240,-984)]),(1,910,[('鳄',252,-944),('恐龙†',244,-1002),('鸟',256,-1060)]),(-1,960,[('三叶虫†',-236,-1050),('蟹',-256,-1108),('昆虫',-240,-1166),('蜘蛛',-246,-1224)]),(1,1010,[('鸭嘴兽',240,-1126),('袋鼠',256,-1182),('象',244,-1238),('树懒',250,-1294)]),(-1,1070,[('海星',-226,-1290),('鲨鱼',-214,-1348),('腔棘鱼',-186,-1406),('鳟鱼',-150,-1464)]),(1,1100,[('鲸',222,-1356),('猫',206,-1414),('蝙蝠',178,-1470)]),(1,1130,[('狐猴',104,-1530),('猿',66,-1590),('人',18,-1640)]),(-1,1130,[('鼠',-92,-1528),('兔',-66,-1588)])]
    for sd,f,L in G:
        r=at(base-f); cx=np.mean([l[1] for l in L]); cy=np.mean([l[2] for l in L]); c=(X0+cx*.50,base+cy+16); B=branch(r,c,12,5,.13*sd); twigs(B,9,52)
        for i,(nm,x,y) in enumerate(L): e=(X0+x,base+y); D=branch(B[-1],e,4.4,1.6,.12*sd*(1 if i%2 else -1)); twigs(D,4,30); tip(*e,nm,(84,108,46) if '†' not in nm else (130,120,96),1 if x>0 else -1,19)
    p.text(X0,base+74,'共同祖先  LUCA',26,INK,'kai','mm'); p.text(X0,base+102,'约 42 亿～38 亿年前',18,(110,66,34),'kai','mm'); p.text(30,h-28,'†',20,RED,'fell','lm'); p.text(46,h-28,'已经灭绝',16,(110,84,60),'kai','lm'); p.pins([(12,12),(w-12,12),(w/2,12),(12,h-12),(w-12,h-12)]); save('life',p)
def notes():
    from wallitems import Q
    from shell import left
    T=dict(n0=['抬头看见的','是过去的光'],n1=['光走一年','约 9.46 万亿','千米'],n2=['哈勃','1929','','星系都在','远离我们','越远越快'],n3=['达尔文 1837','笔记本上','画了棵小树','「我想」'],n4=['化石只是','偶然留下','的几页'],n5=['拉密达猿人','440 万年前','已能直立'],n6=['现代人身上','有 1～2% 的','尼安德特人','基因'],n7=['门捷列夫 1869','给没发现的元素','留了空位'],n8=['金','不是炼出来','的，是两颗','中子星','撞出来的'],n9=['走出非洲','不止一次','','最后一次','约 6 万年前'],n10=['氧气从哪来？','','蓝细菌','24 亿年前','开始改变','整个天空'],n11=['五次','大灭绝','','现在？'],n12=['寒武纪','5.39 亿年前','','眼睛出现了','世界从此','有了捕食者'],n13=['农业','不止发明','了一次：','西亚 中国','中美洲 …'],n14=['大陆每年','漂几厘米','','和指甲长得','差不多快'],n15=['魏格纳','1912','','南美和非洲','的海岸线','像撕开的','两张纸','','当时没人信'],n16=['查：','板块边界','的地震'],n17=['文字','最早记的','是账目','','乌鲁克','前 3300 年'])
    for i,(k,L) in enumerate(T.items()):
        s=left.sz(np.float64(Q[k])); W=np.linalg.norm(s[1]-s[0]); H=(np.linalg.norm(s[3]-s[0])+np.linalg.norm(s[2]-s[1]))/2; p=Page(W,H,'paper',40+i); m=max(len([c for c in l]) - .45*sum(c.isascii() for c in l) for l in L); sz=min((p.w-26)/m,(p.h-40)/len(L)/1.12); y=22+max(0,(p.h-34-sz*1.12*len(L))/2)
        for j,l in enumerate(L): p.text(14+rg.uniform(-2,3),y+j*sz*1.12+rg.uniform(-1,1),l,sz,INK if j or i%3 else RED,'hand')
        if i%4==1: p.line([(16,p.h-16),(p.w*.7,p.h-18)],1.6,RED,190,1)
        p.pins([(p.w/2,9)]); save(k,p,torn=2.4)
def titles():
    "墙上的粉笔字标题，照原画写清楚（透明底）"
    from wallitems import Q
    from shell import left
    for k,t in dict(t_cosmos='宇宙演化时间轴',t_galaxy='星系结构',t_star='恒星生命周期',t_elements='恒星核合成与元素周期表',t_earth='地球剖面与板块时间线',t_planet='行星的宜居范围',t_map='人类迁徙',t_civ='大河文明',c1='美索不达米亚',c2='尼罗河',c3='黄河').items():
        s=left.sz(np.float64(Q[k])); W=np.linalg.norm(s[1]-s[0]); H=(np.linalg.norm(s[3]-s[0])+np.linalg.norm(s[2]-s[1]))/2; w,h=int(W*3200),int(H*3200); F=font('brush',h*.86); 
        z=min(h*.86,h*.86*(w-20)/F.getlength(t)); im=Image.new('L',(w,h)); ImageDraw.Draw(im).text((8,h/2),t,255,font('brush',z),anchor='lm'); a=np.asarray(im).astype(np.float32); a*=np.clip(.86+.16*fbm(h,w,3,5,2),.3,1); c=np.zeros((h,w,4),np.uint8); c[...,:3]=(58,30,18)[:3] if k=='t_map' else (150,186,206); c[...,3]=a; cv2.imwrite(OUT+f'w_{k}.png',c)
    print('titles')
if __name__=='__main__':
    import posters2
    F=dict(cosmos=cosmos,galaxy=galaxy,star=star,elements=elements,earth=earth,planet=planet,life=life,notes=notes,titles=titles,civ=posters2.civ,human=posters2.human,worldmap=posters2.worldmap,desk=posters2.deskmap,globe=posters2.globe)
    for n in sys.argv[1:] or F: F[n]()
