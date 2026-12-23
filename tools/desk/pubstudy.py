"把书房装配成软件用的文件：room/study3d.json、.bin 和贴图（_m 是手机用的小一号）"
import gzip,json,cv2,numpy as np,sys
from cam import P2,proj,K
from packroom import fit
R='../../room/study3d'; d=np.load('study/item.npz'); s=np.load('study/room.npz'); w=np.load('study/paper.npz'); W=json.load(open('study/walls.json')); inn=lambda h:(h[:,0]>0)&(h[:,0]<941)&(h[:,1]>0)&(h[:,1]<1672)
fr=np.zeros(len(s['ps']),bool); fr[s['ix_front']]=1; rg=np.zeros(len(d['ps']),bool); rg[d['ix_rug']]=1
a,c=inn(s['hm'])&~fr,inn(d['hm'])&~rg; q=fit(np.r_[s['ps'][a],d['ps'][c][::4]],np.r_[s['hm'][a],d['hm'][c][::4]],[.3,1700,.5,-7,3,470,836]); p,f,x,y,z,px,py=map(float,q); D=(-y+.6)/np.cos(p)
dep=lambda P:(P[:,1]-y)*np.cos(p)-(P[:,2]-z)*np.sin(p); b_=float(np.median(dep(d['ps'][~rg])-d['hd'][~rg])); hs=np.where(s['hd']>0,s['hd']+b_,dep(s['ps'])); hd=d['hd']+b_; hd[rg]-=.03
B=[];n=0
def put(v):
    global n
    v=v.tobytes(); v+=b'\0'*(-len(v)%4); o=n; B.append(v); n+=len(v); return o
def mesh(s,tex,hd):
    ps,hm=s['ps'],np.clip(s['hm'],-3000,4500); lo,hi=ps.min(0)-1e-4,ps.max(0)+1e-4; hl,hh=hm.min(0),hm.max(0); k=lambda a,l,h:put(np.round((a-l)/(h-l)*65535).astype('<u2')); return dict(tex=tex,n=len(ps),pos=k(ps,lo,hi),lo=lo.tolist(),hi=hi.tolist(),uv=k(np.clip(s['uv'],0,1),0,1),hm=k(hm,hl,hh),hlo=hl.tolist(),hhi=hh.tolist(),hd=put(hd.astype('<f4')),idx={str(k):[len(s['ix_'+k]),put(s['ix_'+k].astype('<u4'))] for k in s['names']})
M=[mesh(s,'room',hs),mesh(w,'paper',dep(w['ps'])),mesh(d,'item',hd)]; sc=dict(gam=1/.55,cam=dict(t=[x,y+D*np.cos(p),z-D*np.sin(p)],d=D,az=0.,el=p,f=f,px=px,py=py,box=[941,1672],ctr=[470.5,836],boxp=[941,1672],ctrp=[470.5,836]),walls=W); 
import shell as SH,model
from wallitems import Q
I={}; L=SH.left; ps=d['ps']
def item(k,at,w,h,n,**o): I[k]=dict(at=[round(float(v),3) for v in at],w=round(float(w),3),h=round(float(h),3),n=[round(float(v),3) for v in np.array(n,float)/np.linalg.norm(n)],**o)
NM=dict(cosmos='board_cosmos',star='board_stars',elements='board_elements',earth='board_earth',life='board_life',human='board_human',worldmap='board_world_map',planet='board_planet')
G=lambda ks:np.concatenate([L.sz(np.float64(Q[k])) for k in ks]); 
for k,ks in [(NM.get(k,k),[k]) for k in Q if k[0]!='t' and k not in('c1','c2','c3','civ1','civ2','civ3','galaxy')]+[('board_civilization',['civ1','civ2','civ3','c1','c2','c3']),('galaxy',['galaxy'])]:
    z=G(ks); a,b=z.min(0),z.max(0); item(k,L.w((a+b)/2,.02),*(b-a),L.n,q=[np.float64(Q[t]).round(1).tolist() for t in ks])
box=lambda C,o:(lambda p:(p.min(0),p.max(0)))(np.concatenate([c['P'].reshape(-1,3) for c in C if c['obj']==o])); C_=list(model.build()); S_=list(SH.build())
pol=lambda P:[[list(map(float,q)) for q in P]]; from cam import P2 as _P
def flat(k,o,n,grow=1.,z=None): a,b=box(C_,o); c=(a+b)/2; item(k,[c[0],c[1],b[2]],(b[0]-a[0])*grow,(b[1]-a[1])*grow,n,lean=1,q=[_P(np.array([[a[0],b[1],b[2]],[b[0],b[1],b[2]],[b[0],a[1],b[2]],[a[0],a[1],b[2]]])).round(1).tolist()])
flat('map','map',[0,-.42,1]); [flat(k,k,[0,-.38,1],1.05) for k in('book1','book2','book3')]
a,b=box(C_,'ball'); c=(a+b)/2; item('celestial',c+[0,-.28,.05],.68,.8,[-.25,-1,.35]); 
for k in('psychology','philosophy','sociology'): a,b=box(S_,k+'_book'); c=(a+b)/2; item(k,c,.34,.42,[0,-1,.15])
a,b=box(S_,'armchair'); item('sofa',(a+b)/2,.9,1.,[-.75,-.9,.45],q=[_P(np.array([[a[0],a[1],b[2]],[b[0],a[1],b[2]],[b[0],a[1],a[2]],[a[0],a[1],a[2]]])).round(1).tolist()])
q=np.float64([(768,403),(910,403),(910,1018),(768,912)]); z=SH.right.sz(np.float64([(768,912),(768,620),(846,403),(910,700),(910,1018)])); a,b=z.min(0),z.max(0); item('window',SH.right.w((a+b)/2),b[0]-a[0],b[1]-a[1],SH.right.n,q=[q.tolist()])
item('door',[.375,SH.YF,1.5],1.7,2.6,[0,1,0]); sc['items']=I; sc['plan']=SH.PLAN.round(3).tolist(); open(R+'.bin','wb').write(b''.join(B)); open(R+'.bin.gz','wb').write(gzip.compress(b''.join(B),9,mtime=0)); json.dump(dict(scene=sc,mesh=M),open(R+'.json','w'),separators=(',',':')); print('相机',q.round(2),'字节',n)
for t in('room','paper','item'):
    k=.75 if t=='paper' else .6; i=cv2.imread(f'study/{t}.png',-1).astype(np.float32); al=i[...,3]; o=255*(i[...,:3]/255)**.55+cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,i.shape[:2]).astype(np.float32),(0,0),.7)[...,None]*3.5; i=np.dstack([o,al]).clip(0,255).round().astype(np.uint8); cv2.imwrite(f'{R}_{t}.webp',i,[1 if 0 else cv2.IMWRITE_WEBP_QUALITY,88]); j=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); cv2.imwrite(f'{R}_{t}_m.webp',j,[cv2.IMWRITE_WEBP_QUALITY,87]); print(t,i.shape,j.shape)
