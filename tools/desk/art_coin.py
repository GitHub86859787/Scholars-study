"铜钱：把假字磨平，刻上 開元通寶（上下右左读）"
import cv2,numpy as np,sys; from PIL import Image,ImageDraw,ImageFont
f='../rich/copper_coin.webp'; a=cv2.imread(f)[...,::-1].astype(np.float32); P=dict(開=(298,142),元=(293,462),通=(443,300),寶=(141,300)); h,w=a.shape[:2]; m=np.zeros((h,w),np.uint8)
for x,y in P.values(): cv2.ellipse(m,(x,y),(60,56),0,0,360,255,-1)
Y,X=np.mgrid[0:h,0:w]; r=np.hypot(X-293,(Y-300)); m[(r>222)|((abs(X-293)<92)&(abs(Y-300)<92))]=0
b=cv2.inpaint(a.astype(np.uint8),m,9,cv2.INPAINT_TELEA).astype(np.float32); g=np.random.default_rng(4); nz=cv2.GaussianBlur(g.normal(size=(h,w)).astype(np.float32),(0,0),1.6); nz2=cv2.GaussianBlur(g.normal(size=(h,w)).astype(np.float32),(0,0),9); b*=(1+.09*nz/nz.std()+.08*nz2/nz2.std())[...,None]; s=cv2.GaussianBlur(m/255.,(0,0),4)[...,None]; a=a*(1-s)+b*s
G=Image.new('L',(w,h)); d=ImageDraw.Draw(G); F=ImageFont.truetype(sys.argv[1],92)
for c,(x,y) in P.items(): d.text((x,y),c,font=F,fill=255,anchor='mm',stroke_width=1)
t=np.array(G).astype(np.float32)/255; wob=lambda k:cv2.GaussianBlur(g.normal(size=(h,w)).astype(np.float32),(0,0),6)*18; t=cv2.remap(t,(X+wob(1)).astype(np.float32),(Y+wob(2)).astype(np.float32),1); t=np.clip((cv2.GaussianBlur(t,(0,0),1.6)-.35)*3,0,1); sh=lambda dx,dy:cv2.warpAffine(t,np.float32([[1,0,dx],[0,1,dy]]),(w,h)); hi=np.clip(t-sh(3,3),0,1); lo=np.clip(cv2.GaussianBlur(sh(4,4),(0,0),1.5)-t,0,1); ol=np.clip(cv2.dilate(t,np.ones((5,5)))-t,0,1)
face=np.array([150,112,44.])*(1+.1*nz/nz.std())[...,None]; a=a*(1-.75*np.maximum(lo,ol*.8))[...,None]; a=a*(1-t[...,None]*.85)+face*t[...,None]*.85; a+=hi[...,None]*np.array([95,75,38.]); cv2.imwrite(f,np.clip(a,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,97]); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('../../sr.png')
