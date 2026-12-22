"""把图片版的两个房间变成立体模型：画面用原图像素，不重画；这里只推算每个像素离镜头多远。
运行：python relief.py   （需要 numpy、opencv-python）
输出：room/<房间>.json、<房间>.bin（每层的 1/深度 网格）、room/<层名>.png（裁掉空白的原图层）
坐标：图中 (X,Y) 像素，焦距 f，视平线 y0，消失点 x0；深度单位是米。平面的 1/深度 在图上是线性的，所以存 1/深度。"""
import numpy as np, cv2, json, os, sys
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))+'/'; OUT=R+'room/'; os.makedirs(OUT,exist_ok=True)
rd=lambda n: cv2.cvtColor(cv2.imread(R+n+'.png',cv2.IMREAD_UNCHANGED),cv2.COLOR_BGRA2RGBA)
def poly(sh,P,blur=0):
    m=np.zeros(sh,np.float32); cv2.fillPoly(m,[np.round(np.array(P)*16).astype(np.int32)],1.0,cv2.LINE_AA,4); return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def rect(sh,a,b,c,d,blur=0): return poly(sh,[(a,b),(c,b),(c,d),(a,d)],blur)
def ell(sh,cx,cy,rx,ry): m=np.zeros(sh,np.float32); cv2.ellipse(m,((cx,cy),(2*rx,2*ry),0),1.0,-1,cv2.LINE_AA); return m
def puff(alpha,k,size):
    "从轮廓往里鼓起来：边上 0，离边 size 像素处最高 k 米"
    t=np.clip(cv2.distanceTransform((alpha>.5).astype(np.uint8),cv2.DIST_L2,5)/size,0,1); return k*np.sqrt(np.clip(1-(1-t)**2,0,1))
def over(base,top): a=top[...,3:]/255.; o=base.astype(float); o[...,:3]=top[...,:3]*a+o[...,:3]*(1-a); return np.round(o).astype(np.uint8)
class Room:
    def __init__(s,name,W,H,f,x0,y0,eye,top): s.n=name; s.W,s.H,s.f,s.x0,s.y0,s.E,s.T=W,H,f,x0,y0,eye,top; s.L=[]; s.buf=bytearray()
    def grid(s,P=0,Q=0): yy,xx=np.mgrid[-Q:s.H+Q,-P:s.W+P].astype(np.float32); return xx,yy
    def flat(s,h,yy): "高 h 的水平面"; v=(yy-s.y0)/(s.f*(s.E-h)); return np.where(v>1e-4,1/np.maximum(v,1e-4),1e4)
    def wall(s,p,q,xx):
        "竖直墙面：p、q 是墙根在图上的两点"
        A=[]
        for x,y in(p,q): Z=s.E*s.f/(y-s.y0); A.append(((x-s.x0)*Z/s.f,Z))
        (x1,z1),(x2,z2)=A; nx,nz=z1-z2,x2-x1; c=nx*x1+nz*z1; v=(nx*(xx-s.x0)/s.f+nz)/c; return np.where(v>1e-4,1/np.maximum(v,1e-4),1e4)
    def foot(s,y): return s.E*s.f/(y-s.y0)
    def add(s,name,img,d,ox=0,oy=0,step=3,crop=True,file=None,hide=0,**k):
        "img 与 d 同尺寸；ox,oy 是左上角在原图中的位置"
        h,w=img.shape[:2]; a=0;b=0;c=w;e=h
        if crop: x,y,ww,hh=cv2.boundingRect((img[...,3]>2).astype(np.uint8)); a,b,c,e=max(0,x-1),max(0,y-1),min(w,x+ww+1),min(h,y+hh+1)
        im=img[b:e,a:c]; dd=d[b:e,a:c].astype(np.float32); H,W=dd.shape; nx,ny=max(1,round(W/step)),max(1,round(H/step))
        gx,gy=np.meshgrid(np.linspace(0,W-1,nx+1),np.linspace(0,H-1,ny+1)); inv=cv2.remap(1/dd,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR)
        q=np.clip(np.round(inv*65535),1,65535).astype(np.uint16); off=len(s.buf); s.buf+=q.tobytes(); s.buf+=b'\0'*(-len(s.buf)%4); fn=file or (s.n+'_'+name if name in('sky','base','ring','ropes') else name)+('.jpg' if k.get('ring') else '.png')
        if im[...,3].min()==255: im=im[...,:3]
        if k.get('ring'): im=im[...,:3]
        cv2.imwrite(OUT+fn,cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA if im.shape[2]==4 else cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88] if k.get('ring') else [cv2.IMWRITE_PNG_COMPRESSION,9]); s.L.append(dict(name=name,tex=fn,x=a+ox,y=b+oy,w=c-a,h=e-b,nx=nx,ny=ny,off=off,hide=hide,**k))
    def save(s): open(OUT+s.n+'.bin','wb').write(s.buf); json.dump(dict(W=s.W,H=s.H,f=s.f,x0=s.x0,y0=s.y0,layers=s.L),open(OUT+s.n+'.json','w'),separators=(',',':')); print(s.n,len(s.L),'层',sum(l['nx']*l['ny']*2 for l in s.L),'面')
    def extend(s,img,room,P,Q):
        "原图四周接出一圈：地面和天花顺着透视镜像延伸，渐渐隐入黑暗（宽屏、长屏的边上才看得到）"
        xx,yy=s.grid(P,Q); d,pl=room(xx,yy); mx,my=xx.copy(),yy.copy()
        for k,h in((0,s.E),(1,-s.T)):
            m=pl==k; edge=s.H-1 if k==0 else 0; z0=h*s.f/(edge-s.y0); z=np.where(d<z0,2*z0-d,d); ny=s.y0+h*s.f/z; nx=s.x0+(xx-s.x0)*d/z; my[m]=ny[m]; mx[m]=nx[m]
        side=(pl>1); t=lambda v,n: np.abs((v%(2*n))-n); mx=np.where(side&(mx<0),t(mx+s.edge[0],s.edge[0]),mx); mx=np.where(side&(mx>s.W-1),s.W-1-t(mx-(s.W-1)+s.edge[1],s.edge[1]),mx); mx=np.abs(mx); mx=np.where(mx>s.W-1,2*(s.W-1)-mx,mx); my=np.abs(my); my=np.where(my>s.H-1,2*(s.H-1)-my,my); inn=(xx>=0)&(xx<s.W)&(yy>=0)&(yy<s.H); o=cv2.remap(img,np.clip(mx,0,s.W-1).astype(np.float32),np.clip(my,0,s.H-1).astype(np.float32),cv2.INTER_LINEAR)
        ex=np.maximum(np.maximum(-xx,xx-(s.W-1)),0)/P if P else 0*xx; ey=np.maximum(np.maximum(-yy,yy-(s.H-1)),0)/max(Q,1); fade=np.clip(1-ex*1.25,0,1)**1.5*np.clip(1-ey*.85,0,1)**1.2; o=(o*np.where(inn,1,fade)[...,None]); o[inn]=img.reshape(-1,img.shape[2]); o[...,3]=255; o=np.round(o).astype(np.uint8); a=o[Q:Q+s.H,P:P+s.W]; a[...,3]=img[...,3]; return o,d
def fill(img,mask,r=5):
    "把 mask 里的东西抹掉，用周围的画面补上（转动时才会露出窄窄一条）"
    s=img[...,:3].copy(); o=img.copy(); k=.5; h,w=mask.shape; keep=mask; mask=((mask>0)|(img[...,3]<250)).astype(np.uint8); sm=cv2.resize(s,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); mm=cv2.dilate(cv2.resize(mask.astype(np.uint8),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST),np.ones((3,3))); f=cv2.resize(cv2.inpaint(sm,mm,r,cv2.INPAINT_TELEA),(w,h),interpolation=cv2.INTER_CUBIC); g=np.random.default_rng(1).normal(0,2.2,(h,w,1)); o[...,:3]=np.where(keep[...,None]>0,np.clip(f+g,0,255),s).astype(np.uint8); return o

def beside(img,mask,span=60):
    "把 mask 里的东西抹掉：每一行用紧挨着的左右画面镜像补上（地毯花纹才不会糊），够不着的再晕染"
    o=img.copy(); left=mask.copy().astype(np.uint8); W=mask.shape[1]
    for y in np.nonzero(mask.any(1))[0]:
        m=mask[y]>0; e=np.diff(np.r_[0,m.astype(np.int8),0])
        for a,b in zip(np.nonzero(e==1)[0],np.nonzero(e==-1)[0]):
            for k in range(min(span,(b-a+1)//2)):
                for t,q in((a+k,a-1-k),(b-1-k,b+k)):
                    if 0<=q<W and not m[q] and img[y,q,3]>200: o[y,t]=img[y,q]; left[y,t]=0
    return fill(o,left,4)
def cutout(i,P,sure=True):
    "按大致轮廓精确抠出一件东西（GrabCut），返回 0/1 蒙版"
    h,w=i.shape[:2]; b=(255*(cv2.cvtColor(i[...,:3],cv2.COLOR_RGB2BGR)/255.)**.6).astype(np.uint8); m=np.zeros((h,w),np.uint8); a=poly((h,w),P)>.5; m[a]=3; m[cv2.erode(a.astype(np.uint8),np.ones((9,9)))>0]=1 if sure else 3
    x,y,ww,hh=cv2.boundingRect(a.astype(np.uint8)); s=np.s_[y-25:y+hh+25,x-25:x+ww+25]; mm=m[s].copy(); cv2.setRNGSeed(1); cv2.grabCut(b[s].copy(),mm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); r=np.zeros((h,w),np.uint8); r[s]=mm&1; r&=(i[...,3]>8).astype(np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((3,3))); n,l,st,_=cv2.connectedComponentsWithStats(r); return (l==1+st[1:,4].argmax()).astype(np.uint8)
def only(i,m): o=i.copy(); o[...,3]=np.where(m>0,o[...,3],0); return o

def study():
    s=Room('study',941,1672,1090,443,660,2.23,1.87); s.edge=(20,24); xx,yy=s.grid(); sh=xx.shape; back=s.foot(1000)
    def room(xx,yy):
        c=np.stack([s.flat(0,yy),np.where(yy<s.y0-1,s.T*s.f/np.maximum(s.y0-yy,1),1e4),np.full_like(xx,back),s.wall((22,1082),(385,1000),xx),s.wall((0,1102),(22,1082),xx),s.wall((738,1000),(941,1222),xx)]); return c.min(0),c.argmin(0)
    base=over(rd('L_bg'),rd('L_bookshelf')); src=base.copy(); src[835:955,900:]=src[715:835,900:][::-1]; ext,D=s.extend(src,room,640,400); ext[400:400+s.H,640:640+s.W,:3]=base[...,:3]; d=D[400:400+s.H,640:640+s.W].copy(); _,pl=room(xx,yy)
    # 天花藻井：梁之间凹进去 18 厘米
    Xc=(xx-s.x0)*d/s.f; beam=np.zeros(sh,np.float32)
    for k in range(-5,6): beam=np.maximum(beam,(np.abs(Xc+.03-.765*k)<.085).astype(np.float32))
    for y,t in((2,9),(104,8),(167,7),(232,7),(291,6),(334,6)): beam=np.maximum(beam,(np.abs(yy-y)<t).astype(np.float32))
    ce=(pl==1)&(yy<340); rec=cv2.GaussianBlur(np.where(ce,1-beam,0).astype(np.float32),(0,0),2.2); d=np.where(ce,d*(1+rec*.09/s.T),d)
    # 书架：柜体比墙靠前，格子凹进去
    sf=rect(sh,378,398,712,992,1.2); inner=np.zeros(sh,np.float32); ys=[(405,449),(459,501),(511,553),(564,607),(618,660),(670,710),(720,761),(774,861),(872,919)]
    for a,b in((390,450),(466,531),(547,609),(625,692)):
        for i,(y1,y2) in enumerate(ys): inner=np.maximum(inner,rect(sh,a,y1,b,y2))
    inner=cv2.GaussianBlur(cv2.erode(inner,np.ones((5,5))),(0,0),3); cab=np.zeros(sh,np.float32)
    for a,b in((394,448),(470,528),(550,606),(628,688)): cab=np.maximum(cab,rect(sh,a,940,b,975,1.5))
    d=d*(1-sf)+sf*(back-.36+.42*inner+.05*cab)
    # 窗：夜空挪到远处，窗棂留在窗洞里
    r,g,b=[base[...,i].astype(int) for i in range(3)]; sky=((b>r+3)&(b>18)&(xx>752)&(yy>385)&(yy<1012)).astype(np.uint8); sky=cv2.morphologyEx(sky,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); hull=cv2.fillPoly(np.zeros(sh,np.uint8),[cv2.convexHull(cv2.findNonZero(cv2.morphologyEx(sky,cv2.MORPH_OPEN,np.ones((4,4),np.uint8))))],1)
    win=cv2.GaussianBlur(cv2.dilate(hull,np.ones((9,9))).astype(np.float32),(0,0),3); d=d+.22*win; rim=cv2.GaussianBlur(cv2.dilate(hull,np.ones((70,70))).astype(np.float32),(0,0),4)-cv2.GaussianBlur(cv2.dilate(hull,np.ones((34,34))).astype(np.float32),(0,0),3); d-=np.clip(rim,0,1)*.09*(xx<905)
    warm=cv2.dilate(((r>b-6)&(r>38)&(xx>850)&(yy>820)&(yy<985)).astype(np.uint8),np.ones((13,13))); sm=sky*hull*(1-warm); bx=cv2.boundingRect(hull); x,y,w,h=bx; skyimg=base.copy(); skyimg[...,3]=255; hole=((hull>0)&(sm==0)).astype(np.uint8); skyimg=fill(skyimg,hole,4)
    # 壁灯挡住的那块天：用左边的天镜像补上
    ys,xs=np.nonzero(warm*hull); c0=int(xs.min())-2
    for q in range(ys.min()-3,ys.max()+4):
        n=np.nonzero(hull[q])[0]
        if len(n)==0 or c0-n[0]<8: continue
        w0=c0-n[0]-4; t=np.arange(sh[1]-c0)%(2*w0); skyimg[q,c0:,:3]=skyimg[q,c0-1-np.where(t<w0,t,2*w0-1-t),:3]
     # 夜空向四周镜像铺开，镜头移到边上也看得到天
    X0,X1,Y0,Y1=500,1260,300,1100; big=np.zeros((Y1-Y0,X1-X0,4),np.uint8); big[...,3]=255; L=[np.nonzero(hull[q])[0] for q in range(sh[0])]; okr=[q for q in range(sh[0]) if len(L[q])>95]
    for Y in range(Y0,Y1):
        q=min(okr,key=lambda t:abs(t-Y)); a,b=L[q][0]+3,L[q][-1]-3; n=b-a; X=np.arange(X0,X1); t=(X-a)%(2*n); big[Y-Y0,:,:3]=skyimg[q,a+np.where(t>n,2*n-t,t),:3]
        if len(L[Y]): a,b=L[Y][0],L[Y][-1]+1; big[Y-Y0,a-X0:b-X0,:3]=skyimg[Y,a:b,:3]
    s.add('sky',big,np.full(big.shape[:2],18.,np.float32),X0,Y0,step=40,crop=False); s.add('ring',ext,D,-640,-400,step=16,crop=False,ring=1)
    e=ext[400:400+s.H,640:640+s.W]; e[...,3]=np.where(sm>0,0,255)
    for (a,b_,c,dd),k in(((160,388,208,452),.34),((720,664,752,736),.20),((900,850,937,942),.18)): m=cv2.GaussianBlur(ell(sh,(a+c)/2,(b_+dd)/2,(c-a)/2.2,(dd-b_)/2.2),(0,0),4); d-=m*k
    full=D.copy(); full[400:400+s.H,640:640+s.W]=d
    core=e.copy(); s.add('base',core,d,step=4,crop=False)
    ring=ext.copy()
    lw=s.wall((22,1082),(385,1000),xx)
    for n,k in(('L_papers',.012),('L_wall_cosmos',.02),('L_wall_elements',.02),('L_wall_earth',.02),('L_wall_evolution',.035),('L_wall_human',.022),('L_wall_civilization',.022)): s.add(n,rd(n),lw-k,step=24)
    for n in('psychology','sociology','philosophy'): i=rd(f'L_{n}_book'); s.add(f'L_{n}_book',i,back-.22-puff(i[...,3]/255.,.05,7))
    i=rd('L_chair'); a=i[...,3]/255.; s.add('L_chair',i,s.foot(1106)-puff(a,.42,40)+.10*np.clip((1040-yy)/80,0,1))
    i=rd('L_celestial'); a=i[...,3]/255.; dg=s.foot(1478)-puff(a,.05,10); q=1-((xx-810)**2+(yy-1300)**2)/76.**2; dg=np.where(q>0,s.foot(1478)-.05-.22*np.sqrt(np.maximum(q,0)),dg); rg=((xx-810)/82)**2+((yy-1322)/36)**2; ringm=cv2.GaussianBlur(((rg<1)&(rg>.62)&(yy>1322)).astype(np.float32),(0,0),2); dg=dg*(1-ringm)+ringm*(s.foot(1478)-.30); s.add('L_celestial',i,dg)
    # 书桌这一层：拆成地毯、书桌、抽屉、椅子、小圆桌、台灯、书堆、茶杯，各在各的位置
    i=rd('L_desk'); df=s.foot(1412); ht=s.E-(1298-s.y0)*df/s.f; tp=s.flat(ht,yy); on=lambda y:float(tp[int(y),400])
    C={k:cutout(i,p,k!='cup') for k,p in dict(
        lamp=[(238,1040),(294,1040),(294,1090),(276,1096),(274,1116),(290,1132),(287,1150),(243,1150),(241,1132),(256,1116),(254,1096),(236,1090)],
        books=[(510,1100),(568,1098),(571,1162),(541,1173),(511,1163)], cup=[(527,1222),(564,1222),(566,1260),(546,1268),(527,1260)],
        drawer=[(460,1312),(565,1310),(566,1396),(460,1398)], table=[(359,1372),(364,1342),(396,1336),(424,1342),(435,1372),(428,1396),(412,1408),(412,1450),(428,1494),(368,1494),(384,1450),(384,1408),(366,1396)],
        chair=[(197,1302),(216,1300),(250,1314),(268,1300),(280,1306),(276,1332),(294,1352),(342,1342),(358,1350),(357,1442),(340,1468),(304,1462),(296,1474),(294,1512),(270,1514),(268,1476),(210,1450),(202,1404)]).items()}
    C['books']=((poly(sh,[(506,1098),(574,1098),(574,1166),(541,1174),(506,1166)])>.5)&(i[...,3]>8)).astype(np.uint8)
    up=C['lamp']|C['books']|C['cup']; lo=C['chair']|C['table']|C['drawer']; body=(poly(sh,[(201,1104),(571,1104),(589,1300),(586,1338),(576,1346),(576,1412),(548,1412),(548,1346),(212,1346),(212,1412),(186,1412),(186,1346),(176,1338),(173,1300)])>.5).astype(np.uint8)
    rug=beside(i,body|lo); rug[...,3]=np.where((yy<1106)|((yy<1114)&(body>0)),0,rug[...,3]); rug[...,3]=np.where((up>0)&(yy<1112),0,rug[...,3]); s.add('L_desk_rug',rug,s.flat(.01,yy),step=10)
    near=rect(sh,140,1070,625,1440)>0; bad=near&~((cv2.erode(body,np.ones((5,5)))>0)&(i[...,3]>250)&(cv2.dilate(up|lo,np.ones((3,3)))==0)); dk=beside(i,bad.astype(np.uint8),28); keep=(body>0)&((up|lo)==0); dk[keep]=i[keep]; dk[(body>0)&~keep,3]=255; m=cv2.GaussianBlur((yy<1299).astype(np.float32),(0,0),.8); s.add('L_desk_body',only(dk,body),df*(1-m)+tp*m)
    dr=C['drawer']; s.add('L_desk_drawer',only(i,dr),df-.30+.17*rect(sh,470,1322,557,1353,2))
    z=s.foot(1490); m=(ell(sh,397,1371,35,31)>.5); tz=s.E-(1371-s.y0)*z/s.f; cupm=cv2.GaussianBlur(ell(sh,397,1364,17,17),(0,0),3); s.add('L_desk_table',only(i,C['table']),np.where(m,s.flat(tz,yy)-.07*cupm,z-.03))
    s.add('L_desk_chair',only(i,C['chair']),s.foot(1500)-puff(C['chair'],.36,46))
    for k,y,q,g in(('lamp',1142,.12,14),('books',1163,.13,20),('cup',1259,.05,11)): s.add('L_desk_'+k,only(i,C[k]),on(y)-puff(C[k],q,g))
    s.add('L_world_map',rd('L_world_map'),tp-.012,step=8)
    i=rd('L_chandelier'); a=i[...,3]/255.; dc=4.68-puff(a,.10,12)-.34*np.exp(-((xx-444)/42.)**2)*(yy>335)*np.clip((yy-335)/60,0,1)-.16*np.clip((yy-425)/50,0,1)*(np.abs(xx-444)<70); s.add('L_chandelier',i,cv2.GaussianBlur(dc.astype(np.float32),(0,0),1.5)); s.save()

def gallery():
    s=Room('gallery',1774,887,1100,860,330,2.05,1.55); s.edge=(6,20); xx,yy=s.grid(); sh=xx.shape; back=s.foot(640)
    LW=((235,640),(0,772)); RW=((1622,640),(1774,742))
    def room(xx,yy):
        c=np.stack([s.flat(0,yy),np.where(yy<s.y0-1,s.T*s.f/np.maximum(s.y0-yy,1),1e4),np.full_like(xx,back),s.wall(*LW,xx),s.wall(*RW,xx)]); return c.min(0),c.argmin(0)
    base=rd('G_bg'); mask=np.zeros(sh,np.uint8); F='G_arch G_double_cabinet G_corner_cabinet G_work_table G_long_display G_test_tube_shelf'.split()
    for n in F+['G_flag','G_left_lamp']: mask|=(rd(n)[...,3]>250).astype(np.uint8)
    rope=((np.abs(xx-923)<6)|(np.abs(xx-1033)<6))&(yy<217); mask|=rope.astype(np.uint8); ropes=only(base,rope)
    clean=fill(base,mask,6); ext,D=s.extend(clean,room,300,420); d=D[420:420+s.H,300:300+s.W].copy(); _,pl=room(xx,yy)
    lum=cv2.GaussianBlur(base[...,:3].max(2).astype(np.float32),(0,0),2.5); ce=(pl==1)&(yy<92); rec=np.where(ce,np.clip((34-lum)/14,0,1),0).astype(np.float32); d=d*(1+cv2.GaussianBlur(rec,(0,0),2)*.16/s.T)
    hole=poly(sh,[(28,690),(28,300),(34,235),(54,185),(84,155),(114,190),(128,245),(134,300),(134,672)],3); d=d+hole*1.3
    e=ext[420:420+s.H,300:300+s.W].copy(); s.add('ring',ext,D,-300,-420,step=16,crop=False,ring=1); s.add('base',e,d,step=4,crop=False); ring=ext.copy()
    def A(n): i=rd(n); return i,i[...,3]/255.
    lw=s.wall(*LW,xx)
    i,a=A('G_arch'); s.add('G_arch',i,lw-puff(a,.12,16)-.04)
    i,a=A('G_top_lights'); s.add('G_top_lights',i,back-.18-puff(a,.12,9)); i,a=A('G_left_lamp'); s.add('G_left_lamp',i,back-.22-puff(a,.12,14))
    for n in('G_mona_lisa','G_cave_painting'): i,a=A(n); x,y,w,h=cv2.boundingRect((a>.5).astype(np.uint8)); s.add(n,i,back-.10+.05*rect(sh,x+14,y+14,x+w-14,y+h-14,1.5))
    i,a=A('G_flag'); s.add('G_flag',i,s.foot(668)-puff(a,.05,8)-.04*np.sin((xx-240)/9.)*((yy>362)&(yy<600)&(np.abs(xx-271)<33)))
    i,a=A('variant_flag_1'); s.add('G_flag_1',i,s.foot(696)-puff(a,.05,8)-.04*np.sin((xx-240)/9.)*((yy>300)&(yy<600)&(np.abs(xx-258)<62)),hide=1)
    # 家具
    i,a=A('G_double_cabinet'); f=s.foot(650); r=np.maximum(rect(sh,1210,338,1609,440),rect(sh,1210,470,1609,584)); r=cv2.GaussianBlur(r,(0,0),4); s.add('G_double_cabinet',i,f-.10+.42*r)
    i,a=A('G_corner_cabinet'); f1,f2=s.foot(690),s.foot(744); ped=poly(sh,[(1688,588),(1774,588),(1774,749),(1688,745)],1.5); d=f1-.25*np.clip((1730-xx)/60,0,1)*0+(np.abs(xx-1693)/60.)*.22+.25*cv2.GaussianBlur(rect(sh,1640,392,1722,452)+rect(sh,1640,470,1722,556),(0,0),4); dp=f2-.02+(np.abs(xx-1728)/50.)*.14; s.add('G_corner_cabinet',i,d*(1-ped)+dp*ped)
    def furn(n,yb,ye,yt,**k): i,a=A(n); f=s.foot(yb); h=s.E-(ye-s.y0)*f/s.f; t=s.flat(h,yy); m=cv2.GaussianBlur((yy<ye).astype(np.float32),(0,0),1); return i,a,np.minimum(f*(1-m)+m*np.minimum(t,back-.02),back-.02),f,h
    i,a,d,ft,ht=furn('G_work_table',668,536,508); k=poly(sh,[(390,566),(504,566),(504,640),(414,640),(390,664)],3); s.add('G_work_table',i,d+k*.45*(yy>545))
    i,a,d,fd,hd=furn('G_long_display',664,556,529); pan=np.zeros(sh,np.float32)
    for u,v in((610,696),(712,792),(812,918),(938,1032),(1050,1152)):
        for y1,y2 in((576,610),(618,652)): pan=np.maximum(pan,rect(sh,u,y1,v,y2,1.2))
    s.add('G_long_display',i,d+.05*pan)
    i,a=A('G_test_tube_shelf'); r=cv2.GaussianBlur(rect(sh,452,322,572,358)+rect(sh,452,370,572,407)+rect(sh,452,420,572,458),(0,0),2.5); s.add('G_test_tube_shelf',i,back-.36+.28*r)
    # 柜里的东西
    i,a=A('G_warfare'); g=np.clip((590-yy)/70,0,1); s.add('G_warfare',i,s.foot(650)-.04+.24*g-.05*cv2.GaussianBlur((lum*0+np.clip((i[...,:3].max(2)-70)/70.,0,1)).astype(np.float32),(0,0),2.5))
    for n in 'shell knife_coin copper_coin gold_coin paper_money'.split(): i,a=A('G_'+n); s.add('G_'+n,i,s.foot(650)+.10-puff(a,.06,10))
    for n in 'top middle bottom'.split(): i,a=A('G_bottle_'+n); s.add('G_bottle_'+n,i,back-.24-puff(a,.05,7))
    i,a=A('G_microscope'); tt=s.flat(ht,np.full_like(yy,531)); s.add('G_microscope',i,np.minimum(tt,back-.1)-puff(a,.09,9))
    # 玻璃柜：前面是玻璃，里面的景往后退，地面向前
    for n,(x1,y1,x2,y2) in dict(oxygen=(609,384,745,532),cambrian=(766,382,882,531),dinosaur=(903,382,1030,530),agriculture=(1052,382,1163,531)).items():
        i,a=A('G_diorama_'+n); inn=rect(sh,x1,y1,x2,y2,2.2); dep=.10+.42*np.clip((y2-yy)/((y2-y1)*.55),0,1); tone=i[...,:3].astype(np.float32); hp=cv2.GaussianBlur(tone.max(2),(0,0),3)-cv2.GaussianBlur(tone.max(2),(0,0),22); fig=cv2.GaussianBlur(np.clip(np.abs(hp)/26,0,1),(0,0),2.5); s.add('G_diorama_'+n,i,fd+.02+inn*(dep-.12*fig*np.clip((yy-y1-20)/40,0,1)))
    for n,z,k in(('crown',s.foot(690)-.02,12),('telescope',s.foot(744)-.05,24),('thinker',s.foot(690)-.03,12)): i,a=A('G_'+n); s.add('G_'+n,i,z-puff(a,.10,k))
    s.add('ropes',ropes,np.full(sh,5.0,np.float32),step=40); i,a=A('G_flying_machine'); wing=np.clip(np.abs(xx-958)/290,0,1); s.add('G_flying_machine',i,5.0-puff(a,.06,10)-.5*wing**1.3+.25*np.exp(-((xx-958)/70.)**2)); s.save()
if __name__=='__main__': study(); gallery()
