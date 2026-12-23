import numpy as np,json,cv2
from packroom import mesh,im
W=json.load(open('gal.json')); f=lambda t,az,el,box,d=3.4:dict(t=t,d=d,az=az,el=el,f=1100,box=box)
F=dict(tanks=f([.1,-.4,1.05],.35,.18,[1150,560],3.6),table=f([-2.7,-.3,1.1],.35,.22,[620,760],3.4),cabinet=f([3.5,-.3,1.15],-.3,.14,[900,640],3.6),war=f([3.5,-.3,.72],-.25,.2,[560,230],3.),corner=f([4.5,-1,1.],-.75,.24,[520,620],3.),flying=f([.75,-.9,2.8],.5,-.02,[1050,560],3.8),arch=f([-3.7,-1.2,1.5],.95,.08,[820,900],3.6))
M=[];X={}
for t in('room','item'): i=cv2.imread(f'gal_{t}.png',-1).astype(np.float32); i[...,:3]=np.round(255*(i[...,:3]/255.)**.55); i[...,:3]=np.clip(i[...,:3]+cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,i.shape[:2]).astype(np.float32),(0,0),.7)[...,None]*4.5,0,255); cv2.imwrite('galg.png',i.astype(np.uint8)); X[t]=im('galg.png',88); s=np.load(f'gal_{t}.npz'); M.append(mesh(s['ps'],s['uv'],s['hm'],{n:s['ix_'+n] for n in s['names']},t,s['hd']))
o=dict(scene=dict(gam=1/.55,cam=dict(t=[0,-.9,2.],d=6.1,az=0.,el=0.,f=1100.,px=860,py=330,box=[1774,887],ctr=[887,443],boxp=[680,887],ctrp=[890,430]),walls=W,focus=F),mesh=M,tex=X)
nav=dict(all='全景',tanks='玻璃柜',flying='飞行器',cabinet='货币',war='战争',table='工作台',corner='角柜',arch='拱门'); h=open('page_room.html').read(); i,j=h.index('<nav>'),h.index('</nav>'); h=h[:i]+'<nav>'+''.join(f'<button data-k="{k}"{" class=on" if k=="all" else ""}>{t}</button>' for k,t in nav.items())+h[j:]; h=h.replace('立体书房','立体藏品室')
h=h.replace('/*VIEW*/',open('room.js').read()).replace('/*DATA*/',json.dumps(o)).replace('/*THREE*/',open('../../three.min.js').read()); open('gallery3d.html','w').write(h); print('页面',round(len(h)/1e6,1),'MB')
