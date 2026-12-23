"三本摊开的书：竖排、从右往左读"
from ink import *
T=dict(book1=('天問','曰遂古之初誰傳道之上下未形何由考之冥昭瞢闇誰能極之馮翼惟像何以識之明明闇闇惟時何為陰陽三合何本何化圜則九重孰營度之惟茲何功孰初作之斡維焉繫天極焉加八柱何當東南何虧九天之際安放安屬隅隈多有誰知其數天何所沓十二焉分日月安屬列星安陳出自湯谷次于蒙汜自明及晦所行幾里'),
 book2=('逍遙遊','北冥有魚其名為鯤鯤之大不知其幾千里也化而為鳥其名為鵬鵬之背不知其幾千里也怒而飛其翼若垂天之雲是鳥也海運則將徙於南冥南冥者天池也齊諧者志怪者也諧之言曰鵬之徙於南冥也水擊三千里摶扶搖而上者九萬里去以六月息者也野馬也塵埃也生物之以息相吹也天之蒼蒼其正色邪其遠而無所至極邪'),
 book3=('道德經','道可道非常道名可名非常名無名天地之始有名萬物之母故常無欲以觀其妙常有欲以觀其徼此兩者同出而異名同謂之玄玄之又玄眾妙之門天下皆知美之為美斯惡已皆知善之為善斯不善已故有無相生難易相成長短相較高下相傾音聲相和前後相隨是以聖人處無為之事行不言之教'))
for n,(t,s) in T.items():
    p=Page(.42,.27,'paper',70+len(t),ppm=2000); w,h=p.w,p.h; a=np.asarray(p.im).astype(np.float32); x=np.abs(np.linspace(-1,1,p.W)); a*=(1-.42*np.exp(-x/.035))[None,:,None]; p.im=Image.fromarray(a.astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA'); it=iter(s); nc,nr=8,10
    for side in(1,0):
        x0=w/2*side+(34 if side else 30); x1=x0+w/2-64; y0,y1=40,h-38; [p.line([(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e),(x0-e,y0-e)],l,(96,50,34)) for e,l in((0,.9),(5,2.))]; cw=(x1-x0)/nc; rh=(y1-y0)/nr
        for c in range(nc):
            X=x1-(c+.5)*cw; c and p.line([(X+cw/2,y0),(X+cw/2,y1)],.8,(130,76,54),190,.2)
            if side and c==0:
                for j,q in enumerate(t): p.text(X,y0+18+j*46+16,q,38,(120,30,22),'kai','mm')
                continue
            for r in range(nr):
                q=next(it,None)
                if q: p.text(X+rg.uniform(-.8,.8),y0+(r+.5)*rh,q,min(cw*.80,rh*.92),(38,24,14),'kai','mm'); r==nr-1 or (r*7+c*3)%13 or p.ell(X+cw*.36,y0+(r+.9)*rh,2.2,ol=(160,40,28),w=1)
    p.ell(w*.12,h-64,0) if 0 else None; q=(46,h-84); p.d.rectangle([q[0]*S,q[1]*S,(q[0]+34)*S,(q[1]+34)*S],fill=(160,36,26,215)); p.text(q[0]+17,q[1]+17,'學',26,(226,204,160),'kai','mm'); cv2.imwrite(f'study/w_{n}.png',cv2.cvtColor(p.out(torn=0,ink=.04),cv2.COLOR_RGBA2BGRA)); print(n,w,h)
