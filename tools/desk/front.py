"书房朝外那面墙的底稿（原画没画到）：一整面书架，中间是两扇橡木门。细节交给重画"
from ink import *
INK=(16,8,4); W,H=2790,2008; PX=512   # 每米 512 点，画布按一半的坐标画
def main():
    p=Page.__new__(Page); S_=S; p.W,p.H,p.w,p.h=W,H,W//S,H//S; p.seed=1; p.bg='x'; w,h=p.w,p.h
    a=np.zeros((H,W,3),np.float32)+np.array([58,32,14]); a*=(1+.10*cv2.resize(fbm(H//12,W,30,3),(W,H)))[...,None]; p.im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); p.d=ImageDraw.Draw(p.im,'RGBA'); g=np.random.default_rng(4); R=lambda x0,y0,x1,y1,c,ol=(16,8,4),lw=1.2:p.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,255,ol,lw)
    cx=w*.5; dw=196; bays=[]   # 门宽 196（约 0.77 米一扇）
    for s in(-1,1):
        x=cx+s*(dw+26); n=3; b=(w/2-dw-26-8)/n
        for i in range(n): a0,a1=sorted((x+s*i*b,x+s*(i+1)*b)); bays.append((a0+5,a1-5))
    pal=[(110,34,26),(46,74,50),(96,72,34),(36,48,78),(120,84,44),(70,34,30),(84,90,72),(140,110,64),(52,40,60),(90,46,24)]
    for x0,x1 in bays:
        R(x0-5,60,x1+5,h-20,(84,48,22)); y=78; rows=[86,88,90,92,96,100,104]
        for r in rows:
            R(x0+3,y,x1-3,y+r,(20,11,6)); x=x0+5
            while x<x1-12:
                t=g.uniform(5,14); hh=g.uniform(.62,.94)*r
                if g.random()<.08 and x<x1-46: 
                    yy=y+r
                    for k in range(int(g.integers(2,5))): c=pal[g.integers(10)]; R(x,yy-9,x+g.uniform(34,44),yy,c,lw=.8); yy-=9
                    x+=47; continue
                if g.random()<.06: x+=g.uniform(8,26); continue
                c=tuple(int(v*g.uniform(.8,1.25)) for v in pal[g.integers(10)]); R(x,y+r-hh,x+t,y+r,c,lw=.9)
                for f in(.14,.2,.8): p.line([(x+1,y+r-hh+hh*f),(x+t-1,y+r-hh+hh*f)],1.,(196,154,72),200,0)
                t>9 and R(x+2,y+r-hh*.62,x+t-2,y+r-hh*.44,(176,136,70),lw=.5); x+=t+.4
            R(x0-1,y+r,x1+1,y+r+9,(112,66,30)); y+=r+9
        for a0,a1 in((x0+4,(x0+x1)/2-2),((x0+x1)/2+2,x1-4)): R(a0,y+8,a1,h-34,(92,52,24)); R(a0+9,y+18,a1-9,h-44,(74,40,18)); p.ell((a1-6) if a0<(x0+x1)/2-5 else a0+6,(y+h)/2,3,c=(206,160,70),ol=INK)
    # 门套、门
    R(cx-dw-26,150,cx+dw+26,h-14,(96,56,26),lw=2); R(cx-dw-10,176,cx+dw+10,h-14,(66,36,16),lw=2); R(cx-dw-44,118,cx+dw+44,152,(116,68,32),lw=2); R(cx-dw-30,60,cx+dw+30,118,(80,45,20),lw=1.5); [p.ell(cx+q*46,90,15,ol=(180,130,60),w=1.6) or p.ell(cx+q*46,90,6,c=(170,120,54),ol=INK) for q in range(-4,5)]
    for s in(-1,1):
        a0,a1=sorted((cx+s*2,cx+s*(dw-2))); R(a0,186,a1,h-16,(104,60,28),lw=2)
        for y0,y1 in((204,430),(446,560),(576,840),(856,h-34)):
            for b0,b1 in((a0+14,(a0+a1)/2-6),((a0+a1)/2+6,a1-14)): R(b0,y0,b1,y1,(86,48,22),lw=1.8); R(b0+9,y0+9,b1-9,y1-9,(120,70,34),lw=1.2)
        p.ell(cx+s*20,568+0,7,c=(214,168,76),ol=INK); R(cx+s*20-6,548,cx+s*20+6,592,(190,142,58),lw=1.); p.ell(cx+s*20,566,8,c=(230,186,92),ol=INK); [R(a0 if s<0 else a1-10,yy,a0+10 if s<0 else a1,yy+42,(176,130,54),lw=1.) for yy in(250,640,900)]
    for y0,y1,c in((0,30,(100,58,27)),(30,46,(78,44,20)),(46,58,(110,64,30)),(h-18,h,(74,42,20))): R(0,y0,w,y1,c)
    a=np.asarray(p.im).astype(np.float32); y,x=np.mgrid[0:H,0:W]; L=.62+.5*np.exp(-(((x/W-.5)/.33)**2+((y/H-.42)/.45)**2)); cv2.imwrite('study/w_front_base.png',np.clip(a*L[...,None],0,255).astype(np.uint8)[...,::-1]); print('底稿')
main()
