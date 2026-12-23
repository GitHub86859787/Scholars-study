"把藏品室装配成软件用的文件：room/gallery3d.json、.bin 和贴图（手机一份小的，电脑一份大的）"
import base64,json,cv2,numpy as np
import packgal as g
B=[];n=0
def put(s):
    global n
    b=base64.b64decode(s); o=n; b+=b'\0'*(-len(b)%4); B.append(b); n+=len(b); return o
F=dict(g.F,art=g.f([3.47,-.09,2.7],-.2,.04,[760,330],3.2)); sc=dict(g.o['scene'],focus=F); M=[]
for m in g.o['mesh']:
    m=dict(m); c=len(base64.b64decode(m['hd']))//4; m['n']=c
    for k in('pos','uv','hm','hd'): m[k]=put(m[k])
    m['idx']={k:[len(base64.b64decode(v))//4,put(v)] for k,v in m['idx'].items()}; M.append(m)
# 原图没画到的墙和地板要用的取样：世界坐标 → 贴图坐标（一次函数）
z=np.load('gal_room.npz'); P,U=z['ps'],z['uv']
def fit(a,b,m,box,dim):
    A=np.c_[P[m][:,a],P[m][:,b],np.ones(m.sum())]; B=U[m]; g=np.random.default_rng(1); best=max((np.abs(A@np.linalg.lstsq(A[i],B[i],rcond=None)[0]-B).max(1)<2e-4 for i in (g.choice(len(A),3,False) for _ in range(3000)) if abs(np.linalg.det(A[i]))>.05),key=lambda k:np.ptp(A[k,0])*np.ptp(A[k,1])*(k.sum()>12)); A,B=A[best],B[best]; print('范围',A.min(0).round(2),A.max(0).round(2)); u=np.linalg.lstsq(A,B,rcond=None)[0]; print('取样点',m.sum(),'误差',np.abs(A@u-B).max()); return dict(u=u[:,0].tolist(),v=u[:,1].tolist(),box=box,dim=dim)
L=np.zeros(len(P),bool); L[z['ix_left']]=1
sc['fold']=dict(floor=fit(0,1,(abs(P[:,2])<.002)&(abs(P[:,0])<2.3)&(P[:,1]<-.95)&(P[:,1]>-2.85),[-2.2,-2.75,2.2,-1.],'.62'),wall=fit(1,2,L&(abs(P[:,0]+3.98364)<.003)&(P[:,1]<-2.3),[-3.6,.0,-2.4,3.6],'1.25'))
R='../../room/'; open(R+'gallery3d.bin','wb').write(b''.join(B)); __import__('gzip').open(R+'gallery3d.bin.gz','wb',9).write(b''.join(B)); json.dump(dict(scene=sc,mesh=M),open(R+'gallery3d.json','w'),separators=(',',':'))
for t,s in g.X.items():
    b=base64.b64decode(s.split(',')[1]); open(f'{R}gallery3d_{t}.webp','wb').write(b); i=cv2.imdecode(np.frombuffer(b,np.uint8),-1); i=cv2.resize(i,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA); cv2.imwrite(f'{R}gallery3d_{t}_m.webp',i,[cv2.IMWRITE_WEBP_QUALITY,88])
