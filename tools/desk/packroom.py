"""把书桌一组和房间合成一个网页；并求出最接近原图构图的真实镜头。"""
import numpy as np,json,base64,cv2,sys
from scipy.optimize import least_squares
from cam import P2,proj,K
b=lambda x:base64.b64encode(x).decode()
def im(f,q,k=1.):
    i=cv2.imread(f,-1); i=i if k==1 else cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); return 'data:image/webp;base64,'+b(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes())
def mesh(ps,uv,hm,idx,tex,hd,**k):
    lo,hi=ps.min(0)-1e-4,ps.max(0)+1e-4; hm=np.clip(hm,-3000,4500); hl,hh=hm.min(0),hm.max(0); q=lambda a,l,h:b(np.round((a-l)/(h-l)*65535).astype('<u2').tobytes()); return dict(hd=b(np.asarray(hd,np.float32).astype('<f4').tobytes()),tex=tex,pos=q(ps,lo,hi),lo=lo.tolist(),hi=hi.tolist(),uv=q(np.clip(uv,0,1),0,1),hm=q(hm,hl,hh),hlo=hl.tolist(),hhi=hh.tolist(),idx={n:b(v.astype('<u4').tobytes()) for n,v in idx.items()},**k)
def fit(P,H,z0):
    r_=np.random.default_rng(0); i=r_.choice(len(P),min(len(P),9000),False); P,H=P[i],H[i]
    def pr(q):
        p,f,x,y,z,px,py=q; c,s=np.cos(p),np.sin(p); d=P-[x,y,z]; u=d[:,0]; v=d[:,1]*s+d[:,2]*c; w=np.maximum(d[:,1]*c-d[:,2]*s,.3); return np.stack([px+f*u/w,py-f*v/w],1)
    r=least_squares(lambda q:np.r_[(pr(q)-H).ravel(),(q[5]-470)*3,(q[6]-836)*3,(q[1]-1700)*.5],z0,x_scale=[.1,100,.3,1,.3,50,50],loss='soft_l1',f_scale=60); e=np.linalg.norm(pr(r.x)-H,axis=1); print('主镜头',r.x.round(2),'离原图的平均偏移px',e.mean().round(1)); return r.x
if __name__=='__main__':
    d=np.load('mesh.npz'); s=np.load('shell.npz'); sc=json.load(open('scene.json')); W=json.load(open('shell.json')); inn=lambda h:(h[:,0]>0)&(h[:,0]<941)&(h[:,1]>0)&(h[:,1]<1672)
    a,c=inn(s['hm']),inn(d['hm']); P=np.r_[s['ps'][a],d['ps'][c][::4]]; H=np.r_[s['hm'][a],d['hm'][c][::4]]; q=fit(P,H,[.3,1700,.5,-7,3,470,836]); p,f,x,y,z,px,py=q; D=(y*-1+.6)/np.cos(p); t=[x,y+D*np.cos(p),z-D*np.sin(p)]
    dep=lambda P:(P[:,1]-y)*np.cos(p)-(P[:,2]-z)*np.sin(p)
    a_,b_=1.,np.median(dep(d['ps'])-d['hd']); print('深度对应',round(float(b_),2)); lin=lambda h:a_*h+b_; hs=np.where(s['hd']>0,lin(s['hd']),dep(s['ps']))
    x0,x1,y0,y1=sc['rug']; g=np.stack(np.meshgrid(np.linspace(x0,x1,17),np.linspace(y1,y0,17)),-1).reshape(-1,2); ps=np.c_[g,np.full(len(g),.013)]; uv=np.stack([(g[:,0]-x0)/(x1-x0),(y1-g[:,1])/(y1-y0)],1); i=np.arange(289).reshape(17,17); k=[i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[1:,1:]]; ri=np.stack([k[0],k[1],k[2],k[1],k[3],k[2]],-1).reshape(-1)
    F=dict(desk=dict(t=[0,0,.8],d=5,az=.5,el=.6,f=1700,box=[800,680]),shelf=dict(t=[1.05,2.6,1.7],d=4.6,az=0,el=.05,f=1700,box=[900,1100]),wall=dict(t=[-1.1,2.1,2.0],d=4.4,az=.37,el=.05,f=1700,box=[900,1000]),window=dict(t=[2.55,1.6,2.0],d=2.6,az=-1.1,el=.02,f=960,box=[900,1300]),lamp=dict(t=[.34,.46,2.95],d=4.2,az=.35,el=-.08,f=1700,box=[620,720]),sofa=dict(t=[1.9,1.85,.5],d=2.3,az=-.75,el=.42,f=1000,box=[560,620]),globe=dict(t=[2.08,-.75,.75],d=4.4,az=-.55,el=.3,f=1700,box=[520,760]))
    o=dict(scene=dict(cam=dict(t=t,d=D,az=0.,el=p,f=f,px=px,py=py),walls=W,focus=F),mesh=[mesh(s['ps'],s['uv'],s['hm'],{n:s['ix_'+n] for n in s['names']},'shell',hs),mesh(d['ps'],d['uv'],d['hm'],dict(desk=d['ix']),'desk',lin(d['hd'])),mesh(ps,uv,P2(ps),dict(rug=ri),'rug',lin(proj(K,ps)[:,2]),blend=1)],tex=dict(shell=im('shell.png',88),desk=im('atlas.png',88),rug=im('rug.png',86)))
    h=open('page_room.html').read().replace('/*VIEW*/',open('room.js').read()).replace('/*DATA*/',json.dumps(o)).replace('/*THREE*/',open('../../three.min.js').read()); open('room3d.html','w').write(h); print('页面',round(len(h)/1e6,1),'MB')
