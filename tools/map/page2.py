from geo2 import *
import base64
def cr(q,n=16):
    o=[]
    for i in range(len(q)-1):
        a,b,c,d=[np.array(q[min(max(j,0),len(q)-1)]) for j in (i-1,i,i+1,i+2)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[np.array(q[-1])])
def arrow(ll,head=True,w0=2.4,w1=7.5):
    p=cr([xy(*a) for a in ll]); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; hl=25*F
    k=np.searchsorted(L,L[-1]-hl) if head else len(p); k=max(k,2)
    w=(w0+(w1-w0)*np.minimum(L/ (L[-1]*.6),1))*F/2; A=p[:k]+n[:k]*w[:k,None]; Bb=p[:k]-n[:k]*w[:k,None]
    if head:
        b=p[k-1]; t=p[-1]; u=(t-b)/np.linalg.norm(t-b); v=np.array([-u[1],u[0]]); hw=11.5*F
        pts=[*A,b-u*5*F+v*hw,t,b-u*5*F-v*hw,*Bb[::-1]]
    else: pts=[*A,*Bb[::-1]]
    return '<path d="M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z"/>'
R=[([(36,2),(33.5,14),(33,27),(37,35),(48,40),(60,45),(69,51)],1),([(37,35),(29,41),(19,45.5),(7,47)],1),
([(75,54),(95,58.5),(118,63),(142,66.3),(163,66.8)],1),([(168,66.8),(181,65.8),(193,64.5)],1),
([(-167,64),(-157,58),(-144,58.3),(-133,53),(-126,45),(-120,33),(-107,19)],1),([(-104,16),(-93,11),(-83,4),(-83,-6),(-77,-18),(-75,-34)],1),
([(38,3),(43,11.5),(54,18),(64,25),(72.5,20),(77.5,13.5),(83,19.5),(91,23)],1),([(94,22),(100,14),(105,3),(114,-5.5),(124,-8.5),(133,-16)],1)]
def T(x,y,zh,en,s=22,c=''):
    return f'<g class="{c}" text-anchor="middle"><text class=z x="{(x+s*.06)*F}" y="{y*F}" font-size="{s*F}">{zh}</text><text class=e x="{x*F}" y="{(y+s*.98)*F}" font-size="{s*.76*F}">{en}</text></g>'
X=lambda lo,la:tuple(v/F for v in xy(lo,la))
t=''.join([T(743,122,'北冰洋','Arctic Ocean',21),T(338,462,'美洲','Americas'),T(490,508,'大西洋','Atlantic Ocean'),T(112,592,'太平洋','Pacific Ocean'),T(1312,560,'太平洋','Pacific Ocean'),T(690,560,'非洲','Africa'),T(903,362,'欧亚大陆','Eurasia',23),
T(1262,232,'白令陆桥','Beringia',20),T(973,745,'印度洋','Indian Ocean'),T(1180,800,'澳大利亚','Australia'),T(747,925,'南极海','Southern Ocean'),T(330,300,'冰盖','Ice Sheet',19,'i'),T(800,250,'冰盖','Ice Sheet',19,'i')])
bx,by=171,934
h=f'''<!DOCTYPE html><meta charset=utf8><style>@font-face{{font-family:K;src:url(fonts/KaiB.ttf)}}@font-face{{font-family:E;src:url(fonts/EBG.ttf);font-weight:400 800}}
*{{margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative}}svg{{position:absolute;inset:0}}
.z{{font-family:K;letter-spacing:.14em;fill:#33210f}}.e{{font-family:E;font-weight:500;fill:#3a2712}}.i .z,.i .e{{fill:#6b5433}}
.a path{{fill:#9a6a47;stroke:#6e4729;stroke-width:1.6;stroke-linejoin:round}}</style><img src=p_base.png style="position:absolute;left:0;top:0">
<svg width={W} height={H}><g class=a opacity=.8>{''.join(arrow(a,b) for a,b in R)}</g>
<g transform="translate({bx*F},{by*F})" fill=none stroke="#5a3f20" opacity=.85><rect x={-80*F} y={-25*F} width={160*F} height={50*F} fill="#b98f50" fill-opacity=.25 stroke-width=2.4 /><rect x={-76*F} y={-21*F} width={152*F} height={42*F} stroke-width=1.2 /></g>
{T(bx,by-1,'约2万年前','c. 20,000 years ago',17)}{t}</svg>'''
if __name__=="__main__": open("map2.html","w").write(h)
