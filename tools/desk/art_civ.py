"改正文明图里画错的两处：黄河要是黄的；苏美尔神庙是平顶，去掉补细节时多出来的小圆顶"
import cv2,numpy as np
f='rich/s_civ3b.webp'; a=cv2.imread(f).astype(np.float32); h,w=a.shape[:2]; y0=int(h*.35); s=a.max(2)-a.min(2)
m=((s<62)&(a.max(2)>70)).astype(np.uint8); m[:y0]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); n,l,st,_=cv2.connectedComponentsWithStats(m); k=1+st[1:,4].argmax(); r=(l==k).astype(np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((9,9))); print('河面占',r.mean().round(3),st[k])
if r.mean()>.05: g=a.mean(2,keepdims=True)/a[r>0].mean(); t=np.array([88,152,196],np.float32)*(1+(g-1)*1.35); q=cv2.GaussianBlur(r.astype(np.float32),(0,0),1.2)[...,None]*np.clip((90-s)/28,0,1)[...,None]; cv2.imwrite(f,(a*(1-q)+t*q).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,95])
f='rich/s_civ1b.webp'; a=cv2.imread(f); h,w=a.shape[:2]; X=lambda v:int(w*v); Y=lambda v:int(h*v); d=X(.17); g=np.zeros((h,w),np.float32); g[Y(.205):Y(.2715),X(.43):X(.57)]=1; g=cv2.GaussianBlur(g,(0,0),4)[...,None]; g[Y(.2715):]=0; a=(a*(1-g)+np.roll(a,d,1)*g).astype(np.uint8)
S=4; b=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); R=lambda x0,y0,x1,y1,c:cv2.rectangle(b,(int(w*S*x0),int(h*S*y0)),(int(w*S*x1),int(h*S*y1)),c,-1); K=(34,40,52); B=[(150,104,56),(164,116,64),(138,94,50)]; rg=np.random.default_rng(4)
R(.4525,.2385,.5465,.2712,K); R(.4555,.2405,.5435,.2712,B[0]); ys=np.linspace(.2465,.2712,7)
for k in range(6):
    xs=np.linspace(.4555,.5435,12)+(k%2)*.004
    for x0,x1 in zip(xs[:-1],xs[1:]): R(x0,ys[k]+.0004,min(x1-.0008,.5435),ys[k+1]-.0002,B[rg.integers(3)])
R(.4495,.2375,.5495,.2385,K); R(.4495,.2385,.5495,.2435,(172,190,206)); R(.4495,.2435,.5495,.2447,K); R(.4885,.2520,.5115,.2712,K); R(.4910,.2535,.5090,.2712,(28,40,60))
a=cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA); cv2.imwrite(f,a,[cv2.IMWRITE_WEBP_QUALITY,95])
