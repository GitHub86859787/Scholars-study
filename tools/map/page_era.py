# 每个时期：图上文字(html) + 放大后的文字 + 热点数据
import json,sys,re
from geo2 import *
from eras_b import ERAS
from layers import LAY
import page2
from at import AT
X=lambda lo,la:tuple(v/F for v in xy(lo,la)); T=page2.T
NAT='''喜马拉雅山脉 83 28 3.4 m -9999|天山 79 42.6 3.6 m -9999|阿尔泰山 90 48.5 3.6 m -9999|高加索山 44 42.7 3.8 m -9999|阿尔卑斯山 9 46.4 3.8 m -9999|乌拉尔山 59.5 63 3.4 m 1000|安第斯山脉 -71 -27 3.4 m 1700|落基山脉 -112 47 3.4 m 1700|东非大裂谷 36 -3 3.8 m 1890|乞力马扎罗山 37.4 -3.1 5 m 1850|埃塞俄比亚高原 39 9.5 4 m 1900|德干高原 77 16.5 4 m 1700|贝加尔湖 108 53.5 3.4 w 1650|咸海 60 45 4 w -9999|黑海 34.5 43.3 3.4 w -9999|里海 50.8 41 3.4 w -9999|地中海 18.5 34.3 2.6 w -9999|红海 37.6 21 3.8 w -9999|尼罗河 31 19.5 4 w -9999|黄河 109.5 40.3 3.8 w -9999|长江 108.5 30.6 3.8 w -9999|湄公河 105 15.8 4.2 w -9999|恒河 83 25.5 4.2 w -9999|印度河 69.5 28.5 4.2 w -9999|底格里斯河 43.5 35.5 5 w -9999|伏尔加河 46.5 50.5 4 w 900|多瑙河 21 45.4 4.6 w -9999|尼日尔河 3 13.5 4.2 w 1700|刚果河 20 1.5 4.4 w 1700|鄂毕河 72 62 4 w 1700|叶尼塞河 89 65 4 w 1700|勒拿河 125 64 4 w 1700|黑龙江 131 49 4 w 900|密西西比河 -90.8 35 4 w 1700|亚马孙河 -57 -2.4 4 w 1700|巴拉那河 -58.5 -30 4.2 w 1700|五大湖 -85.5 45 3.8 w 1800|维多利亚湖 33 -1.2 4.4 w 1880'''
def main(era):
    D=json.load(open(f'era/{era}.json')); ER=ERAS[era]; year=ER['year']
    if era=='modern': from modern import ents; ents=ents()
    else: ents=ER['ents']
    pos={}; big=[]; svg=''; path=''; Hs=[]; lab=[]
    for e in ents:
        i,zh,en,_,kind,sz,_,desc,at=e[:9]
        if i in D['hs'] and D['hs'][i] and not i.startswith('~'): Hs.append((i,zh,desc,None,D['hs'][i],en))
        at=AT.get(era,{}).get(i,at); p=X(*at) if at else D['pos'].get(i)
        if zh=='乌思藏（帕竹政权）': pass
        if not p or not zh: continue
        if sz: zs_=zh.split('（')[0] if len(zh)>7 else zh; svg+=T(p[0],p[1],zs_,en,sz,'p' if kind=='p' else ''); big.append((p[0],p[1],max(len(zs_)*1.14,len(en)*.36),sz)); lab.append([zs_,round(p[0]/1448*100,2),round(p[1]/1086*100,2),1.2,'S',sz])
        else: lab.append([zh,round(p[0]/1448*100,2),round((p[1])/1086*100,2),3.2,'s'])
    for n,zh,en,L,desc,at in ER.get('routes',[]):
        for q in L: path+='<path class=r d="M'+'L'.join('%.1f,%.1f'%tuple(v) for v in page2.cr([xy(*a) for a in q],10))+'"/>'
        import cv2; m=np.zeros((H,W),np.uint8)
        for q in L: cv2.polylines(m,[np.array([xy(*a) for a in q]).astype(np.int32)],False,1,15)
        c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea); c=cv2.approxPolyDP(c,1.5,True)[:,0]
        Hs.append((n,zh,desc,None,[[(round(x/W*100,2),round(y/H*100,2)) for x,y in c.tolist()]],en)); p=X(*at); svg+=T(*p,zh,en,12); big.append((*p,5,12)); lab.append([zh,round(p[0]/1448*100,2),round(p[1]/1086*100,2),1.2,'S',12])
    if era=='modern':
        for x,y,zh,en,s in ((490,508,'大西洋','Atlantic Ocean',21),(112,592,'太平洋','Pacific Ocean',21),(1312,560,'太平洋','Pacific Ocean',21),(960,745,'印度洋','Indian Ocean',21),(743,112,'北冰洋','Arctic Ocean',18),(690,935,'南极海','Southern Ocean',18),(900,1022,'南极洲','Antarctica',17)): svg+=T(x,y,zh,en,s); big.append((x,y,max(len(zh)*1.14,len(en)*.36),s)); lab.append([zh,round(x/14.48,2),round(y/10.86,2),1.2,'S',s])
    glow=''
    if era=='3000bce':
        for i in ('mesopotamia','egypt','aegean','indus','yellow_river','liangzhu','caral'):
            x,y=[v*F for v in D['pos'][i]]; glow+=f'<circle cx={x:.0f} cy={y:.0f} r={34*F} fill="url(#g)"/><circle cx={x:.0f} cy={y:.0f} r={2.2*F} fill="#fff6d8"/>'
    for n,(zh,ly,ps,rt,geo,desc) in LAY.get(era,{}).items():
        if D['hs'].get('@'+n): Hs.append((n,zh,desc,ly,D['hs']['@'+n],{'culture':'Cultural Region','trade':'Trade Network'}[ly]))
    bx,by=171,934; z,en=ER['plate']
    plate='' if era=='modern' else f'<g transform="translate({bx*F},{by*F})" fill=none stroke="#5a3f20" opacity=.85><rect x={-86*F} y={-25*F} width={172*F} height={50*F} fill="#b98f50" fill-opacity=.25 stroke-width=2.4 /><rect x={-82*F} y={-21*F} width={164*F} height={42*F} stroke-width=1.2 /></g>'+T(bx,by-1,z,en,17)
    h=lambda src,svg:f'''<!DOCTYPE html><meta charset=utf8><style>@font-face{{font-family:K;src:url(../fonts/KaiB.ttf)}}@font-face{{font-family:E;src:url(../fonts/EBG.ttf);font-weight:400 800}}
*{{margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative}}svg{{position:absolute;inset:0}}
.z{{font-family:K;letter-spacing:.1em;fill:#2a190a}}.e{{font-family:E;font-weight:500;fill:#33210f}}.p .z,.p .e{{fill:#402c14}}g text{{paint-order:stroke;stroke:#e2bf82;stroke-opacity:.38;stroke-width:3px;stroke-linejoin:round}}
.r{{fill:none;stroke:#5a2d14;stroke-width:4;stroke-dasharray:3 8;stroke-linecap:round;opacity:.85}}</style><img src={src} width={W} height={H} style="position:absolute;left:0;top:0">
<svg width={W} height={H} style="mix-blend-mode:screen"><defs><radialGradient id=g><stop offset=0 stop-color="#ffd27a" stop-opacity=.95 /><stop offset=.25 stop-color="#f0a23a" stop-opacity=.55 /><stop offset=1 stop-color="#c06a10" stop-opacity=0 /></radialGradient></defs>{glow}</svg><svg width={W} height={H}>{path}{plate}{svg}</svg>'''
    for k in('lo','hi'): open(f'era/{era}_{k}.html','w').write(h(f'{era}_{k}.png',svg if k=='lo' else ''))
    # ---- 放大后的文字：互不重叠 ----
    pt=lambda lo,la:(round(X(lo,la)[0]/1448*100,2),round(X(lo,la)[1]/1086*100,2))
    for n,lo,la,z,t in ER['env']: lab.append([n,*pt(lo,la),z,'e',t])
    for n,lo,la,z in ER['cities']: lab.append([n,*pt(lo,la),z,'c'])
    have={l[0] for l in lab}
    for it in NAT.split('|'):
        n,lo,la,z,k,y0=it.split()
        if year>=int(y0) and n not in have: lab.append([n,*pt(float(lo),float(la)),float(z),k])
    q=390/1448; zs=[round(1.2+.2*i,1) for i in range(35)]; CAP=14
    def bx_(a,z):
        x,y=a[1]/100*390*z,a[2]/100*292.5*z
        if a[4]=='S': t=min(CAP,a[5]*q*z); return x,y,len(a[0])*t*1.1/2,t*.56
        w,h=len(a[0])*{'e':13,'s':12.6}.get(a[4],11.9)/2,6.5
        if a[4][0]=='c': w=len(a[0])*10.6/2; h=6; dx,dy={'c':(0,9),'cu':(0,-9),'cr':(w+5,0),'cl':(-w-5,0)}[a[4]]; return x+dx*.85,y+dy*.7,w+abs(dx and 4),h+(3 if dy else 0)
        if a[4]=='e' and z>=a[6]: L=a[5].split('\n'); w=max(w,max(map(len,L))*9.6/2); h=7+len(L)*6.5; y+=len(L)*6.5
        return x,y,w,h
    hit=lambda a,b:a[2]+b[2]-abs(a[0]-b[0])>0 and a[3]+b[3]-abs(a[1]-b[1])>0
    done=[a for a in lab if a[4]=='S']
    def first(a,i,st):       # 从 st 起，之后一直不与别的字相碰的最小倍数
        old=a[i]; z=7.6
        a[i]=st if i==3 else st; ok=None
        for z in reversed([v for v in zs if v>=st]):
            a[i]=z
            if any(z>=b[3] and hit(bx_(a,z),bx_(b,z)) for b in done if b is not a): break
            ok=z
        a[i]=ok if ok and ok<=7.4 else old; return ok if ok and ok<=7.4 else None
    lost=[]
    NUD=[(0,0),(0,-1),(0,1),(-1.2,0),(1.2,0),(-1.2,-1.2),(1.2,1.2),(0,-2),(0,2),(-2.4,0),(2.4,0)]
    for K in ('s','c','e','mw'):
        for a in sorted([a for a in lab if a[4] in K],key=lambda a:a[3]):
            if K=='e': a.append(99)
            x0,y0,z0=a[1:4]; best=None
            for v in (('c','cr','cl','cu') if K=='c' else NUD):
                if K=='c': a[4]=v
                else: k_=.45 if K=='s' else .8 if K=='mw' else 1.3; a[1]=round(x0+v[0]*k_,2); a[2]=round(y0+v[1]*k_,2)
                a[3]=z0; t=first(a,3,z0)
                if t and (best is None or t<best[0]-.3): best=(t,a[1],a[2],a[4])
                if best and best[0]<=z0: break
            if best: a[3],a[1],a[2],a[4]=best; done.append(a)
            else: lost.append(a[0])
    for a in done:
        if a[4]=='e' and not first(a,6,max(3.0,a[3])): a[6]=99; lost.append('说明:'+a[0])
    bl=[]
    for i in range(len(big)):
        for j in range(i):
            (x,y,w,s),(u,v,w2,s2)=big[i],big[j]
            if (w*s+w2*s2)/2-abs(x-u)>1 and (s+s2)*.95-abs((y+s*.28)-(v+s2*.28))>1: bl.append((i,j))
    nm=[t for t in re.findall(r'<text class=z[^>]*>([^<]*)',svg)]
    json.dump(dict(hs=Hs,labels=done),open(f'era/{era}_out.json','w'),ensure_ascii=False)
    print(era,'热点',len(Hs),'放大文字',len(done),'放不下',lost,'图上重叠',[(nm[i],nm[j]) for i,j in bl])
if __name__=='__main__':
    for e in sys.argv[1:] or ERAS: main(e)
