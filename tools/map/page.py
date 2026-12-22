from geo import *
import json
def path(p):
    q=[xy(*a) for a in p]
    d=f"M{q[0][0]:.1f},{q[0][1]:.1f}"
    for i in range(len(q)-1):
        a=q[max(i-1,0)];b=q[i];c=q[i+1];e=q[min(i+2,len(q)-1)]
        d+=f" C{b[0]+(c[0]-a[0])/6:.1f},{b[1]+(c[1]-a[1])/6:.1f} {c[0]-(e[0]-b[0])/6:.1f},{c[1]-(e[1]-b[1])/6:.1f} {c[0]:.1f},{c[1]:.1f}"
    return d
R=[[(36,3),(42,11.5),(52,17.5),(62,25.5),(72,21),(77,12.5),(83,18.5),(91,23),(99,15),(104,4),(112,-5),(122,-8.8),(129,-12),(133,-17)],
[(36,3),(33,16),(33,28),(37,36),(29,41),(20,45),(9,47),(1,46)],
[(37,36),(50,36.5),(63,42),(78,51),(92,56),(112,61),(132,66),(152,67.5),(172,66),(190,65),(203,64.5)],
[(99,15),(107,24),(114,32),(118,39)],
[(203,64.5),(206,58.5),(220,57.5),(228,50),(235,42),(241,31),(254,17),(268,11.5),(279,4),(278,-6),(285,-18),(287.5,-31),(286,-40.5)]]
def T(lo,la,zh,en,c='land',s=54,dx=0,dy=0):
    x,y=xy(lo,la);x+=dx;y+=dy
    return f'<g class="{c}" text-anchor="middle"><text x="{x:.0f}" y="{y:.0f}" class="zh" font-size="{s}">{zh}</text><text x="{x:.0f}" y="{y+s*.72:.0f}" class="en" font-size="{s*.62:.0f}">{en}</text></g>'
def D(lo,la,t,a='middle'):
    x,y=xy(lo,la); return f'<text class="date" text-anchor="{a}" x="{x:.0f}" y="{y:.0f}">{t}</text>'
labs=''.join([T(19,17,'非洲','Africa',s=64),T(84,65.5,'欧亚大陆','Eurasia',s=64),T(134.5,-27,'萨胡尔大陆','Sahul',s=46),T(261,35.5,'北美洲','North America',s=46),T(300,-9,'南美洲','South America',s=50),
T(186,72.6,'白令陆桥','Beringia','key',50),T(124,8,'巽他大陆','Sundaland','key',42,95,0),
T(262,60,'北美冰盖','North American Ice Sheets','ice',50),T(30,69.5,'欧亚冰盖','Eurasian Ice Sheet','ice',42),T(100,-74.5,'南极冰盖','Antarctic Ice Sheet','ice',46),
T(192,18,'太平洋','Pacific Ocean','sea',66),T(78,-24,'印度洋','Indian Ocean','sea',56),T(325,30,'大西洋','Atlantic Ocean','sea',50),T(-11,-28,'大西洋','Atlantic','sea',46,22),T(160,-57,'南冰洋','Southern Ocean','sea',48),T(150,80,'北冰洋','Arctic Ocean','sea',44)])
dates=''.join([D(65,1,'约 7万–5万 年前'),D(150,-9,'约 6.5万–5万 年前','start'),D(-20,51.6,'约 4.5万 年前','start'),D(125,55.5,'约 4.5万 年前'),D(229.5,50,'约 2.3万–1.6万 年前','end'),D(280,-37,'约 1.45万 年前','end')])
arrows=''.join(f'<path d="{path(r)}" class="ro"/><path d="{path(r)}" class="ri" marker-end="url(#a)"/>' for r in R)
o=xy(36,3)
cx,cy=xy(214,-33)
ticks=''.join(f'<line x1="0" y1="-104" x2="0" y2="{-92 if i%6 else -84}" transform="rotate({i*5})"/>' for i in range(72))
star=''.join(f'<g transform="rotate({a})"><path d="M0,{-l} L{b},{-b} L0,0Z" fill="#e3c27a"/><path d="M0,{-l} L{-b},{-b} L0,0Z" fill="#7a5a2c"/></g>' for l,b,aa in ((62,9,(45,135,225,315)),(118,13,(0,90,180,270))) for a in aa)
ly=Y1+88
def leg(x,sw,t): return f'<g transform="translate({x},{ly})">{sw}<text x="76" y="13" class="lg">{t}</text></g>'
html=f'''<!DOCTYPE html><meta charset=utf8><style>
@font-face{{font-family:S;src:url(fonts/NotoSerifSC.ttf);font-weight:200 900}}@font-face{{font-family:C;src:url(fonts/Cormorant.ttf);font-weight:300 700}}@font-face{{font-family:CI;src:url(fonts/CormorantI.ttf);font-weight:300 700}}
*{{margin:0}}body{{width:{W}px;height:{H}px;background:#0f0c08;position:relative;overflow:hidden}}
.m,.v{{position:absolute;left:{X0}px;top:{Y0}px;width:{X1-X0}px;height:{Y1-Y0}px}}
.m{{filter:sepia(.24) saturate(1.06) contrast(1.03)}}.v{{box-shadow:inset 0 0 130px 20px rgba(18,12,5,.62)}}svg{{position:absolute;inset:0}}
.zh{{font-family:S;font-weight:700;letter-spacing:.14em}}.en{{font-family:CI;font-weight:600;letter-spacing:.05em}}
text{{paint-order:stroke;stroke-linejoin:round}}
.land text{{fill:#2b1a0b;stroke:rgba(246,226,176,.62);stroke-width:7px}}.key text{{fill:#fff0c4;stroke:rgba(52,28,6,.9);stroke-width:9px}}
.ice text{{fill:#2c4654;stroke:rgba(240,246,248,.75);stroke-width:6px}}.sea text{{fill:#d9cda6;stroke:rgba(10,28,36,.55);stroke-width:5px}}.sea .zh{{font-weight:500;letter-spacing:.3em}}
.ro{{fill:none;stroke:rgba(40,12,4,.75);stroke-width:15;stroke-linecap:round}}.ri{{fill:none;stroke:#ff7a45;stroke-width:8;stroke-linecap:round}}
.date{{font-family:S;font-weight:700;font-size:35px;fill:#ffd3ae;stroke:rgba(48,14,4,.92);stroke-width:9px}}
.lg{{font-family:S;font-weight:500;font-size:36px;fill:#d8c79a}}</style>
<img class=m src=r.png><img class=m style="filter:none" src=coast.png><div class=v></div>
<svg width={W} height={H}><defs><marker id=a viewBox="0 0 10 10" refX=4 refY=5 markerWidth=36 markerHeight=36 markerUnits=userSpaceOnUse orient=auto><path d="M0,0L10,5L0,10L2.6,5Z" fill="#ff7a45" stroke="#280c04" stroke-width=.7 /></marker></defs>
<rect x={X0} y={Y0} width={X1-X0} height={Y1-Y0} fill=none stroke="#c9a45c" stroke-width=3 /><rect x={X0-16} y={Y0-16} width={X1-X0+32} height={H-2*Y0+32} fill=none stroke="#8a6a35" stroke-width=2 /><rect x={X0-28} y={Y0-28} width={X1-X0+56} height={H-2*Y0+56} fill=none stroke="#c9a45c" stroke-width=5 />
{arrows}<circle cx={o[0]} cy={o[1]} r=17 fill="#ff7a45" stroke="#280c04" stroke-width=5 /><circle cx={o[0]} cy={o[1]} r=6 fill="#fff0d0"/>
{labs}{dates}
<g transform="translate({cx},{cy})"><circle r=110 fill="rgba(8,24,31,.35)" stroke="#c9a45c" stroke-width=3 /><circle r=80 fill=none stroke="#c9a45c" stroke-width=1.5 /><g stroke="#c9a45c" stroke-width=2>{ticks}</g>{star}<text y=-128 text-anchor=middle font-family=C font-weight=700 font-size=40 fill="#e3c27a">N</text></g>
<text x={X0+22} y={ly+20} font-family=S font-weight=700 font-size=58 letter-spacing=6 fill="#e8cc8a">冰河时代 · 约2万年前</text>
{leg(840,'<rect y=-20 width=56 height=40 rx=4 fill="#d9a94c" stroke="#8a6a35" stroke-width=2 />','当时露出的陆地')}
{leg(1225,'<rect y=-20 width=56 height=40 rx=4 fill="#dfe9ec" stroke="#8a6a35" stroke-width=2 />','冰盖')}
{leg(1430,'<path d="M0,0H46" stroke="#3e2c1a" stroke-width=8 /><path d="M0,0H46" stroke="#a88a5c" stroke-width=3 />','今日海岸线')}
{leg(1745,'<path d="M2,0H44" class="ri" marker-end="url(#a)"/>','智人迁徙（跨越数万年）')}
</svg>'''
open('map.html','w').write(html)
