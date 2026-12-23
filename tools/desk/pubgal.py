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
R='../../room/'; open(R+'gallery3d.bin','wb').write(b''.join(B)); json.dump(dict(scene=sc,mesh=M),open(R+'gallery3d.json','w'),separators=(',',':'))
for t,s in g.X.items():
    b=base64.b64decode(s.split(',')[1]); open(f'{R}gallery3d_{t}.webp','wb').write(b); i=cv2.imdecode(np.frombuffer(b,np.uint8),-1); i=cv2.resize(i,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA); cv2.imwrite(f'{R}gallery3d_{t}_m.webp',i,[cv2.IMWRITE_WEBP_QUALITY,88])
