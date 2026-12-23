"""书房总装：把 model.py（书桌一组）和 shell.py（房间）用重描过的 4 倍画上色，海报、地图、地球仪、书页换成新画的内容。
用法：python study.py  →  study/ 下 room（房间）、paper（墙上的纸）、item（桌椅、地球仪、地毯）三套 .png 和 .npz"""
from ink import fbm
import numpy as np,cv2,json,os,sys,time
import shell as SH, geo, model
from brush import *; from cam import *; from geo import *
from model import OBJ,WG,AF,OF
import deskmask as DM
t0=time.time(); Z=lambda *a:print(*a,round(time.time()-t0,1),'s',flush=True); sh=(1672,941); one=np.ones(sh,np.float32)
def hi(n):
    "重描、补过细节的一层：颜色、透明、左上角"
    j=json.load(open('rich/s_box.json'))[n]; a=cv2.cvtColor(cv2.imread(f'rich/s_{n}.webp',-1),cv2.COLOR_BGRA2RGBA if j[4] else cv2.COLOR_BGR2RGB); return a[...,:3],(a[...,3] if j[4] else np.full(a.shape[:2],255,np.uint8)),j[:4]
def item4(a,al,b,m,lim,er=9):
    "m：原图精度的遮罩 → 4 倍精度的一块画"
    ys,xs=np.nonzero(m); g=int(lim)+4; x0,x1,y0,y1=max(b[0],xs.min()-g),min(b[2],xs.max()+g+1),max(b[1],ys.min()-g),min(b[3],ys.max()+g+1); s=np.s_[(y0-b[1])*4:(y1-b[1])*4,(x0-b[0])*4:(x1-b[0])*4]; q=cv2.resize(m[y0:y1,x0:x1].astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR); q=(cv2.GaussianBlur(q,(0,0),2)>.5)&(al[s]>125)
    if er: q=cv2.erode(q.astype(np.uint8),np.ones((er,er)))
    c,v=source(a[s].astype(np.float32),q>0,lim*4,False); return HR(c,x0,y0),HR(v,x0,y0)
rd=SH.rd
# ---------- 书桌一组 ----------
def desk_pictures():
    L={'desk':hi('desk'),'cel':hi('celestial')}; im={}; DM.it['chair']&=~cv2.dilate((DM.it['throw']|DM.it['throw2']).astype(np.uint8),np.ones((9,9))).astype(bool)
    al1={'desk':rd('L_desk')[...,3],'cel':rd('L_celestial')[...,3]}
    for k,m in DM.it.items():
        if k=='map': c=rd('L_world_map'); im[k]=source(c,m,3,False); continue
        n='cel' if k in('ball','globe') else 'desk'; a,al,b=L[n]; im[k]=item4(a,al,b,m&(al1[n]>120),{'desk':2.5,'chair':4,'table':8,'globe':6,'throw':12,'throw2':8}.get(k,7),0 if k=='desk' else 17 if k=='chair' else 9)
    return im,L['desk']
warp={}
def deskart(c,P):
    of=OF.get(c['obj']); p=P2(P) if of is None else P2(P-of[0])+of[1]; g=c.get('wg')
    if g: a,b,c0,d=warp[g]; return c0+(p-a)/(b-a)*(d-c0)
    return AF[c['obj']](P) if c['obj'] in AF else p
def lum(a,s):
    h,w=a.shape[:2]; k=min(1.,10/s); q=cv2.resize(a.astype(np.float32),(max(2,int(w*k)),max(2,int(h*k))),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),max(.6,s*k)),(w,h),interpolation=cv2.INTER_LINEAR)
def relight(T,O,s,lo=.12,hi_=1.5,tone=.5):
    "新画的内容 T 套上原画 O 的明暗走势（每个颜色分开算一点，保留灯光的暖色）"
    a,b=lum(O,s)+2,lum(T,s)+2; g=a.mean(2,keepdims=True)/b.mean(2,keepdims=True); c=a/b; return np.clip(T*np.clip(g*(1-tone)+c*tone,lo,hi_),0,255)
def rd4(f): i=cv2.imread('study/'+f,-1); return cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA) if i.shape[2]==4 else i[...,::-1]
def fitto(T,c):
    "把画铺到面片上：按网格的行列对应，不按弧长（毛边那几行弧长会偏大）"
    h,w=c['th'],c['tw']; gy,gx=c['P'].shape[:2]; T=T[...,:3].astype(np.float32); H_,W_=T.shape[:2]; k=min(1.,1.05*max(w/W_,h/H_)); T=cv2.resize(T,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else T; H_,W_=T.shape[:2]
    u=np.interp((np.arange(-2,w+2)+.5)/w,c['u'],np.arange(gx))/(gx-1)*W_-.5; v=np.interp((np.arange(-2,h+2)+.5)/h,c['v'],np.arange(gy))/(gy-1)*H_-.5; X,Y=np.meshgrid(u.astype(np.float32),v.astype(np.float32)); return cv2.remap(T,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ballart(c):
    T=rd4('w_globe.webp').astype(np.float32); h,w=c['th'],c['tw']; gy,gx=c['P'].shape[:2]; H_,W_=T.shape[:2]; u=np.interp((np.arange(-2,w+2)+.5)/w,c['u'],np.arange(gx))/(gx-1); v=np.interp((np.arange(-2,h+2)+.5)/h,c['v'],np.arange(gy))/(gy-1); lon=78+(u-.5)*360   # 正对镜头的是非洲、亚洲和印度洋
    x=((lon+180)%360)/360*W_-.5; y=np.clip(v*H_-.5,0,H_-1); X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); return cv2.remap(np.concatenate([T,T[:,:8]],1),X,Y,cv2.INTER_LINEAR)
def rug_floor(C,D,desk4,dens):
    "地毯：原画能看见的部分直接取，被桌椅挡住的用另一半和花纹补"
    a,al,b=desk4; d4=HR(a.astype(np.float32),b[0],b[1]); a4=HR(al.astype(np.float32)/255,b[0],b[1]); pol=DM.pol; body,low,up=DM.body,DM.low,DM.up
    q=np.array([U(121,1122,.012),U(640,1122,.012),U(715,1535,.012),U(40,1535,.012)]); cx=q[:,0].mean(); rw=(np.linalg.norm(q[0]-q[1])+np.linalg.norm(q[2]-q[3]))/2; y1=(q[0,1]+q[1,1])/2; y0=(q[2,1]+q[3,1])/2; rr=np.array([[cx-rw/2,y1],[cx+rw/2,y1],[cx+rw/2,y0],[cx-rw/2,y0]]); HM=cv2.getPerspectiveTransform(rr.astype(np.float32),np.array([[121,1122],[640,1122],[715,1535],[40,1535]],np.float32))
    RD=dens; f_=RD/430; mg=.085; w,h=int((rw+2*mg)*RD),int((y1-y0+2*mg)*RD); X,Y=np.meshgrid(cx-rw/2-mg+(np.arange(w)+.5)/RD,y1+mg-(np.arange(h)+.5)/RD); p=cv2.perspectiveTransform(np.stack([X,Y],-1).reshape(1,-1,2).astype(np.float64),HM)[0].astype(np.float32)
    hid=cv2.dilate((body|low|up).astype(np.uint8),np.ones((7,7))); vm=((DM.dk[...,3]>200)&(hid==0)).astype(np.float32); vm=np.clip(cv2.GaussianBlur(vm,(0,0),.7)*2-1,0,1); wt=samp(vm,p).reshape(h,w); im=samp(d4,p,False).reshape(h,w,3); a=np.clip((samp(a4,p,False).reshape(h,w)-.35)*3,0,1); body2=samp(hid.astype(np.float32),p).reshape(h,w)
    inn=(X>cx-rw/2)&(X<cx+rw/2)&(Y>y0)&(Y<y1); al_=np.where(inn,1.,np.where(body2>.1,0,a)).astype(np.float32); edge=np.minimum(np.minimum(X-(cx-rw/2),cx+rw/2-X),np.minimum(Y-y0,y1-Y)); shade=samp((cv2.dilate(pol([(180,1335),(600,1335),(600,1440),(440,1500),(180,1500)]).astype(np.uint8),np.ones((9,9)))).astype(np.float32),p).reshape(h,w); k_=int(25*f_)|1; shade=np.clip(cv2.GaussianBlur(cv2.dilate(shade,np.ones((k_,k_))),(0,0),16*f_),0,1); wt=wt*np.where(edge>.42,1-shade,1); out=im*wt[...,None]; W=wt.copy(); good=wt*(shade<.1)
    for f in(lambda t:t[:,::-1],lambda t:t[::-1],lambda t:t[::-1,::-1]): q=f(good)*(1-W)*np.clip((.50-edge)/.04,0,1); out+=np.clip(f(im),0,255)*q[...,None]; W+=q; al_=np.maximum(al_,np.where(inn,0,f(a)*(f(body2)<.05)*(~inn)))
    ya,yb=int(.22*h),int(.78*h); cl=(wt[ya:yb]*(shade[ya:yb]<.1)).min(0)>.9; cl[:int(.55*w)]=0; cl[int(.905*w):]=0; k=np.nonzero(cl)[0]; xa,xb=k[0]+6,k[-1]; t=np.clip(im[ya:yb,xa:xb],0,255); s_=lum(t,40*f_); t=t/(s_.mean(2,keepdims=True)+4)*np.median(s_.mean(2)); t=np.hstack([t,t[:,::-1]]); t=np.vstack([t,t[::-1]]); yy,xx=np.mgrid[0:h,0:w]; q=(1-W)*inn; row=xx//t.shape[1]; out+=t[(yy+row*int(137*f_))%t.shape[0],xx%t.shape[1]]*q[...,None]; W+=q; out/=np.maximum(W,.02)[...,None]
    st=int(8*f_); g=np.stack([X[::st,::st],Y[::st,::st],np.full(X[::st,::st].shape,.014)],-1); ao=D.ambient(g.reshape(-1,3),np.tile([0,0,1.],(g[...,0].size,1)),40,1.1).reshape(g.shape[:2]).astype(np.float32); ga=.10+.90*cv2.resize(cv2.GaussianBlur(ao,(0,0),1.5),(w,h))**1.6; fil=np.clip(1-wt,0,1); out*=(1-fil+fil*ga)[...,None]
    gx=np.linspace(X[0,0],X[0,-1],17); gy=np.linspace(Y[0,0],Y[-1,0],17); G=np.stack([*np.meshgrid(gx,gy),np.full((17,17),.013)],-1); c=grid(G,'cloth','rug',out=(0,0,1)); C.pop(); c.update(img=np.pad(np.clip(np.dstack([out,al_*255]),0,255).astype(np.uint8),((2,2),(2,2),(0,0)),'edge'),tw=w,th=h,u=np.linspace(0,1,17),v=np.linspace(0,1,17),H=P2(G)); Z('地毯',w,h); return c
def facing(c,eye): v=eye-c['P']; return float(((v*c['N']).sum(-1)>0).mean())
def desk(dens=780):
    geo.C.clear(); C=list(model.build()); im,d4=desk_pictures(); Z('桌面取画')
    for g,(x0,y0,x1,y1) in WG.items(): p=np.concatenate([(P2(c['P'].reshape(-1,3)) if c['obj'] not in OF else P2(c['P'].reshape(-1,3)-OF[c['obj']][0])+OF[c['obj']][1]) for c in C if c.get('wg')==g]); warp[g]=(p.min(0),p.max(0),np.array([x0,y0]),np.array([x1,y1]))
    a,al,b=d4; L=a.astype(np.float32); T=lambda x0,y0,x1,y1,u:tile(L,(x0-b[0])*4,(y0-b[1])*4,(x1-b[0])*4,(y1-b[1])*4,u); leath=T(204,1360,268,1412,.9); TL=dict(wood=cv2.resize(mkwood(),None,fx=1.6,fy=1.6),leather=leath,tan=leath,cloth=T(318,1375,340,1425,.9),brass=mkbrass())
    fl=dict(P=np.array([[[-9,-9,0],[9,-9,0]],[[-9,9,0],[9,9,0.]]],float)); B=Brush(C,K['C'],deskart,im,TL,{o:v['sym'] for o,v in OBJ.items()},dens,off={o:v[0] for o,v in OF.items()},block=[fl])
    for c in C:
        o=c['obj']; k=dens*min(c.get('dens',1),1.15)*(1 if not c.get('raw') and facing(c,K['C']+(OF[o][0] if o in OF else 0))>.1 else .5); k*=.55 if o=='desk' and c['w']*c['h']<.3 and c['N'][...,1].mean()>.5 else 1
        if o=='map': k=1500; c['h']=.98; c['w']=1.14
        if o=='ball': k=1200; c['cth']=.20
        if c['mat']=='page': k=2600
        if o=='desk' and c['w']>1.5 and c['h']>1 and c['N'][...,2].mean()>.5: c['nosym']=1; k=1000
        c['sz']=(int(np.clip(np.ceil(c['w']*k),6,3000)),int(np.clip(np.ceil(c['h']*k),4,3000))); c['dens']=k/dens
    B.run(); Z('桌面上色',len(C))
    for c in C:
        o=c['obj']; O=c['img'][...,:3].astype(np.float32); T=None
        if o=='map': T=fitto(rd4('w_desk.png')[9:-9,9:-9],c); s=.10*1500; tone=.95
        elif o=='ball': T=ballart(c); T=np.clip(T*np.array([1.,1.02,.72]),0,255); s=.07*1200; tone=.75
        elif c['mat']=='page' and o in('book1','book2','book3'): T=fitto(rd4(f'w_{o}.png')[4:-4,4:-4],c); s=.05*2600; tone=.95
        if T is not None: c['img'][...,:3]=relight(T,O,s,tone=tone)
        if o=='ball': g=np.interp(np.arange(O.shape[0])/O.shape[0],[0,.52,.72,1],[1,1,.5,.25])[:,None,None]; c['img'][...,:3]=c['img'][...,:3]*g
    for c in C: c['hd']=lambda c:proj(K,c['P'].reshape(-1,3)-(OF[c['obj']][0] if c['obj'] in OF else 0))[:,2]+c.get('db',0); c['HM']=lambda c:deskart(c,c['P'].reshape(-1,3))
    r=rug_floor(C,B,d4,640); r['hd']=lambda c:proj(K,c['P'].reshape(-1,3))[:,2]; r['HM']=lambda c:P2(c['P'].reshape(-1,3)); r['wall']='rug'; return C+[r]
# ---------- 房间 ----------
def room_pictures():
    F,_,_=hi('bg'); F=F.astype(np.float32); bg=rd('L_bg').copy(); im=SH.pictures(); lam={n:im[n][1]>.9 for n in('s1','s2','wlamp')}; hole=np.zeros(sh,np.uint8)
    for m in lam.values(): hole|=cv2.dilate(m.astype(np.uint8),np.ones((5,5)))
    lam4=F.copy(); f1=im['shell'][0]; g=cv2.GaussianBlur(cv2.resize(hole.astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR),(0,0),3)[...,None]; nz=np.roll(F-cv2.GaussianBlur(F,(0,0),20),(280,0),(0,1)); ys=np.nonzero(hole.any(1))[0]
    F4=F*(1-g)+np.clip(cv2.GaussianBlur(cv2.resize(f1,None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR),(0,0),6)+nz*.7,0,255)*g
    # 海报投在墙上的影子
    s4=np.zeros(F.shape[:2],np.float32)
    for n,q in SH.ITEMS.items():
        if n[0]!='t' and n not in('c1','c2','c3'): cv2.fillPoly(s4,[np.round((np.float64(q)+[1.6,2.4])*4).astype(np.int32)],1.)
    F4*=(1-.55*cv2.GaussianBlur(s4,(0,0),9))[...,None]; W4=HR(F4); im['shell']=im['bgl']=im['floor']=(W4,one)
    for n,m in lam.items(): im[n]=item4(lam4.astype(np.uint8),np.full(F.shape[:2],255,np.uint8),[0,0,941,1672],m,4,0)
    for n in('psychology_book','philosophy_book','sociology_book'): a,al,b=hi(n); im[n]=item4(a,al,b,rd('L_'+n)[...,3]>150,3,0)
    a,al,b=hi('chair'); im['armchair']=item4(a,al,b,rd('L_chair')[...,3]>170,5,5); a,al,b=hi('chandelier'); s_=item4(a,al,b,rd('L_chandelier')[...,3]>150,3,3)
    for n in SH.VIEW:
        if n=='cbody' or n.startswith('arm') and n!='armchair': im[n]=s_
    w=bg[...,:3].astype(np.float32)
    for n in('papers','wall_cosmos','wall_elements','wall_earth','wall_evolution','wall_human','wall_civilization'): i=SH.PO[n]; k=i[...,3:].astype(np.float32)/255; w=w*(1-k)+i[...,:3]*k
    im['wallall']=(w,one); f=hi('front')[0].astype(np.float32); im['front']=(f*.62,np.ones(f.shape[:2],np.float32)); return im,F4
def room(dens=400):
    C=list(SH.build()); im,F4=room_pictures(); Z('房间取画'); T=lambda x0,y0,x1,y1,u:tile(F4,x0*4,y0*4,x1*4,y1*4,u); ch,_,b=hi('chair'); TL=dict(wood=cv2.resize(mkwood(),None,fx=1.3,fy=1.3),brass=mkbrass(),plaster=T(60,600,330,900,.7),stone=T(60,600,330,900,.7),maroon=tile(ch.astype(np.float32),(708-b[0])*4,(985-b[1])*4,(745-b[0])*4,(1020-b[1])*4,.9))
    for c in C:
        if c.get('raw') and 'sz' not in c: c['dens']=c.get('dens',1)*.5
        if c.get('cover'): c['sz']=(300,1120) if 'spine' in c['cover'] else (560,1120)
        if 'sz' in c or c.get('raw'): continue
        s=c.get('src') or c['obj']; A=c['A'] if 'A' in c else SH.art(c,c['P'].reshape(-1,3)).reshape(c['P'].shape[:2]+(2,)); l=lambda ax:np.linalg.norm(np.diff(A,axis=ax),axis=-1).sum(ax).max(); k=1. if s=='front' else 4.; big=c['w']*c['h']>1.5; lim=dict(floor=370,bgl=300,front=400).get(s,(480 if c['mat']=='plaster' else 700) if big else 1300); q=lambda a,b:int(np.clip(max(a*k*1.02,b*170),6,min(4080,max(b*lim,16)))); z=.40 if c.get('wall')=='ceil' else .62 if c['w']*c['h']<.12 and s=='shell' else .8 if s=='shell' and c['mat']!='sea' else 1; z=.6 if c.get('wall')=='rfront' else z; c['sz']=(max(6,int(z*q(l(1),c['w']))),max(4,int(z*q(l(0),c['h']))))
    B=Brush(C,K['C'],SH.art,im,TL,SH.SY,dens); s0=B.seen
    def seen(P,N,c,k=.003): B.eye=K['C'] if c['obj'] not in SH.VIEW else P+SH.VIEW[c['obj']][5]*6; return s0(P,N,c,k)
    B.seen=seen; B.run(); Z('房间上色',len(C)); LT=im['wallall'][0]
    for c in C:
        if c.get('cover'): c['img'][...,:3]=np.clip(relight(fitto(rd4(f"w_{c['cover']}.png"),c),c['img'][...,:3].astype(np.float32),c['tw']*.35,lo=.3,hi_=1.6,tone=.9)*1.08,0,255)
        if c['mat']=='lampglass' and c.get('glow'):   # 灯罩玻璃：中间火苗最亮，上下收成琥珀色
            h=c['img'].shape[0]; v=np.linspace(0,1,h); z=c['P'][...,2].mean(1); v=v if z[0]>z[-1] else v[::-1]; v=np.interp(v,[0,1],[0,1]); q=np.stack([np.interp(v,[0,.25,.5,.72,1],k) for k in([92,214,255,255,150],[44,132,226,206,70],[8,34,140,92,12])],-1); g=fbm(h,c['img'].shape[1],14,3); c['img'][...,:3]=np.clip(q[:,None]*(.93+.14*g[...,None]),0,255)
        n=c.get('poster')
        if not n: continue
        O=c['img'][...,:3].astype(np.float32); f={'civ1':'civ1b','civ2':'civ2','civ3':'civ3b'}.get(n); T=fitto(cv2.imread(f'rich/s_{f}.webp')[...,::-1] if f else rd4(f'w_{n}.png'),c); w=c['tw']; ti=n[0]=='t' or n in('c1','c2','c3')
        if ti: q=int(max(1,c['th']/62)); k=cv2.getStructuringElement(2,(2*q+1,)*2); al=c['img'][...,3]; T=np.where((al>90)[...,None],T,cv2.dilate(T*(al>90)[...,None],k)); c['img'][...,3]=cv2.dilate(al,k)   # 标题描粗一点，远看不断笔
        if n[0]=='t' or n in('c1','c2','c3'): c['img'][...,:3]=np.clip(T*np.clip((lambda q:q/q.max())(lum(O,w*.3).mean(2,keepdims=True)),.55,1)*(1. if n!='t_map' else .6),0,255)
        else: c['img'][...,:3]=relight(T,O,w*.32,lo=.2,hi_=1.6,tone=.9)
    dep=lambda c:proj(K,c['P'].reshape(-1,3))[:,2] if c.get('src')=='floor' or c['obj']=='armchair' else np.full(c['P'].shape[0]*c['P'].shape[1],-1.)
    for c in C: c['hd']=dep; c['HM']=lambda c:SH.art(c,c['P'].reshape(-1,3))
    return C
def save(t,C):
    A=bleed(layout(C)); Z('贴图',t,A.shape); cv2.imwrite(f'study/{t}.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA)); ps=[];uv=[];hm=[];hd=[];ix={};n=0
    for c in C:
        if c.get('same') is not None: c['u'],c['v']=c['same']['u'],c['same']['v']
        c=refine(c); P=c['P'].reshape(-1,3); ps.append(P); uv.append(uvs(c,A.shape[1],A.shape[0])); hm.append(c['H'].reshape(-1,2) if 'H' in c else c['HM'](c)); hd.append(c['hd'](c)); T_=tris(c,n); q=T_-n; fn=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]); nn=c['N'].reshape(-1,3)[q].sum(1)
        if (fn*nn).sum()<0: T_=T_[:,::-1]
        ix.setdefault(c.get('wall') or 'free',[]).append(T_.reshape(-1)); n+=len(P)
    np.savez(f'study/{t}.npz',ps=np.concatenate(ps).astype(np.float32),uv=np.concatenate(uv).astype(np.float32),hm=np.concatenate(hm).astype(np.float32),hd=np.concatenate(hd).astype(np.float32),names=list(ix),**{'ix_'+k:np.concatenate(v).astype(np.uint32) for k,v in ix.items()}); print({k:len(np.concatenate(v))//3 for k,v in ix.items()})
if __name__=='__main__':
    w=sys.argv[1:] or ['item','room']
    if 'item' in w: save('item',desk())
    if 'room' in w: C=room(); save('room',[c for c in C if not c.get('poster')]); save('paper',[c for c in C if c.get('poster')]); json.dump({k:dict(p=w.O.tolist(),n=w.n.tolist()) for k,w in SH.WALLS.items()}|dict(ceil=dict(p=[0,0,SH.HR+.3],n=[0,0,-1])),open('study/walls.json','w'))
