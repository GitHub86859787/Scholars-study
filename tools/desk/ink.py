"画海报用的纸、墨、字"
import numpy as np,cv2,json,os
from PIL import Image,ImageDraw,ImageFont
FD=os.environ.get('FONTS','/tmp/claude-0/s/838176496188/scratchpad/fonts/'); UK=os.environ.get('UKAI','/tmp/claude-0/s/838176496188/scratchpad/sr/font/usr/share/fonts/truetype/arphic/ukai.ttc')
GEO=os.environ.get('GEO','/tmp/claude-0/s/838176496188/scratchpad/geo/')
FN=dict(brush=FD+'MaShanZheng-Regular.ttf',hand=FD+'LongCang-Regular.ttf',kai=UK,fell=FD+'IMFeENrm28P.ttf',it=FD+'IMFeENit28P.ttf'); _f={}
def font(n,s):
    k=(n,int(s)); _f[k]=_f.get(k) or ImageFont.truetype(FN[n],int(s)); return _f[k]
S=2   # 先画两倍大再缩小
rg=np.random.default_rng(3)
def fbm(h,w,s,seed=0,o=4):
    g=np.random.default_rng(seed); a=np.zeros((h,w),np.float32); k=1.
    for i in range(o): q=max(1.,s/2**i); n=g.normal(size=(int(h/q)+3,int(w/q)+3)).astype(np.float32); a+=k*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); k*=.55
    return a/a.std()
class Page:
    def __init__(s,w,h,bg='paper',seed=1,ppm=1600):
        s.w,s.h=int(round(w*ppm)),int(round(h*ppm)); s.W,s.H=s.w*S,s.h*S; s.seed=seed; a=np.zeros((s.H,s.W,3),np.float32)
        if bg=='paper':
            c=np.array([214,194,152],np.float32); f=fbm(s.H,s.W,260,seed); g=fbm(s.H,s.W,14,seed+1); a[:]=c*(1+.05*f+.022*g)[...,None]; y,x=np.mgrid[0:s.H,0:s.W]; e=np.minimum(np.minimum(x,s.W-x),np.minimum(y,s.H-y))/70.; a*=(1-.30*np.exp(-e)*(1+.35*f))[...,None]*np.array([1,.985,.95])
            st=np.clip(fbm(s.H,s.W,120,seed+7)-1.35,0,1)[...,None]; a*=1-st*np.array([.10,.16,.26]); 
            for q in (.5,):   # 折痕
                for ax in(0,1):
                    n=s.H if ax else s.W; p=int(n*q+rg.normal(0,6)); sl=[slice(None)]*2; sl[0 if ax else 1]=slice(p,p+2); a[tuple(sl)]*=.87; sl[0 if ax else 1]=slice(p+2,p+5); a[tuple(sl)]*=1.05
        else: a[:]=np.array([13,13,17]); a*=(1+.12*fbm(s.H,s.W,90,seed))[...,None]
        s.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); s.d=ImageDraw.Draw(s.im,'RGBA'); s.bg=bg
    def add(s,L):   # 加光（星光）
        a=np.asarray(s.im).astype(np.float32)+L; s.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); s.d=ImageDraw.Draw(s.im,'RGBA')
    def text(s,x,y,t,sz,c=(48,30,16),f='kai',a='lt',rot=0,al=235):
        if rot:
            F=font(f,sz*S); b=F.getbbox(t); q=Image.new('L',(b[2]+12,b[3]+12)); ImageDraw.Draw(q).text((6,4),t,255,F); q=q.rotate(rot,expand=True,resample=Image.BICUBIC); s.im.paste(Image.new('RGB',q.size,c),(int(x*S-q.width/2),int(y*S-q.height/2)),q.point(lambda v:v*al//255)); return
        s.d.text((x*S,y*S),t,fill=c+(al,),font=font(f,sz*S),anchor=a)
    def tw(s,t,sz,f='kai'): return font(f,sz*S).getlength(t)/S
    def line(s,P,w=1.2,c=(60,38,20),al=230,jit=.5,taper=0,seed=None):
        "手画的线：粗细、位置都有一点抖"
        P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(d[-1]/5)); t=np.linspace(0,d[-1],n); Q=np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1)
        if jit: z=np.random.default_rng(seed).normal(size=(n+8,2)); z=np.stack([np.convolve(z[:,i],np.ones(9)/3,'valid') for i in(0,1)],1); Q=Q+z*jit
        ws=w*(1+.22*np.sin(t*.13+d[-1])) if jit else np.full(n,w,float); ws=ws*(1-taper*np.linspace(0,1,n))
        for i in range(n-1): s.d.line([tuple(Q[i]*S),tuple(Q[i+1]*S)],fill=c+(al,),width=max(1,int(round(ws[i]*S))))
        return Q
    def poly(s,P,c,al=255,ol=None,w=1.): 
        s.d.polygon([tuple(p) for p in np.asarray(P,float)*S],fill=c+(al,)); 
        if ol: s.line(np.r_[np.asarray(P,float),np.asarray(P,float)[:1]],w,ol)
    def ell(s,x,y,rx,ry=None,c=None,al=255,ol=None,w=1.): ry=rx if ry is None else ry; s.d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=None if c is None else c+(al,),outline=None if ol is None else ol+(al,),width=max(1,int(w*S)))
    def glow(s,x,y,r,c,k=1.,ray=0):
        R=int(r*S*4); X,Y=int(x*S),int(y*S); x0,x1,y0,y1=max(0,X-R),min(s.W,X+R),max(0,Y-R),min(s.H,Y+R); yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-X,yy-Y)/(r*S); g=np.exp(-d*d*1.6)+.35*np.exp(-d*1.6)
        if ray: g=g+ray*(np.exp(-np.abs(xx-X)/(r*S*.05))*np.exp(-np.abs(yy-Y)/(r*S*1.1))+np.exp(-np.abs(yy-Y)/(r*S*.05))*np.exp(-np.abs(xx-X)/(r*S*1.1)))
        a=np.asarray(s.im).astype(np.float32); c=np.array(c,np.float32); q=np.clip(g*k,0,None)[...,None]; a=a.copy(); a[y0:y1,x0:x1]=np.minimum(255,a[y0:y1,x0:x1]+c*q+255*np.clip(q-.9,0,1)*.8); s.im=Image.fromarray(a.astype(np.uint8)); s.d=ImageDraw.Draw(s.im,'RGBA')
    def stars(s,n,seed=0,box=None):
        g=np.random.default_rng(seed); x0,y0,x1,y1=box or (0,0,s.w,s.h)
        for _ in range(n): x,y=g.uniform(x0,x1),g.uniform(y0,y1); r=.35+.9*g.random()**5; v=int(90+165*g.random()); s.ell(x,y,r,c=(v,v,int(min(255,v*g.uniform(.8,1.15)))),al=int(110+140*g.random()))
    def pins(s,P=None,m=9):
        for x,y in P or [(m,m),(s.w-m,m),(m,s.h-m),(s.w-m,s.h-m)]: s.ell(x+1.5,y+2.5,5,c=(20,12,6),al=120); s.ell(x,y,4.6,c=(150,104,36)); s.ell(x-1.3,y-1.4,1.6,c=(250,220,140))
    def out(s,torn=2.,ink=.05,dark=1.):
        a=np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS)).astype(np.float32); g=np.random.default_rng(s.seed+5); h,w=s.h,s.w
        if ink and s.bg=='paper': a*=(1+ink*.5*fbm(h,w,3,s.seed+3,2))[...,None]
        y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)).astype(np.float32)-torn*(1+.9*fbm(h,w,16,s.seed+9,3)); al=np.clip(e+.5,0,1)*255 if torn else np.full((h,w),255.)
        a=np.where((np.abs(e-1.5)<1.5)[...,None] if torn else False,a*.55,a); return np.dstack([np.clip(a*dark,0,255),al]).astype(np.uint8)
# ---------- 真实海岸线 ----------
def rings(f='ne_50m_land'):
    o=[]
    for t in json.load(open(GEO+f+'.json'))['features']:
        g=t['geometry']; 
        if not g: continue
        c=g['coordinates']; o+= {'Polygon':lambda:[c],'MultiPolygon':lambda:c,'LineString':lambda:[[c]],'MultiLineString':lambda:[[q] for q in c]}[g['type']]()
    return o
_L={}
def landmask(proj,w,h,f='ne_50m_land',lon0=0.):
    m=np.zeros((h,w),np.uint8)
    for p in _L.setdefault(f,rings(f)):
        for sh in(-360,0,360):
            R=[np.array(r,float)[:,:2]+[sh,0] for r in p]
            if R[0][:,0].max()<lon0-181 or R[0][:,0].min()>lon0+181: continue
            cv2.fillPoly(m,[np.round(proj(r)*16).astype(np.int32) for r in R],255,cv2.LINE_AA,4)
    return m
def natural(lon0=0.):
    "Natural Earth 投影：lon,lat(度) -> x[-1,1]*0.8707.., y"
    def f(p):
        l=np.radians(p[...,0]-lon0); a=np.radians(np.clip(p[...,1],-90,90)); a2=a*a; a4=a2*a2; return np.stack([l*(.8707-.131979*a2+a4*(-.013791+a4*(.003971*a2-.001529*a4))),a*(1.007226+a2*(.015085+a4*(-.044475+.028874*a2-.005916*a4)))],-1)
    return f
