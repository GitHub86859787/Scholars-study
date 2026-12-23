"空背景里不许多出东西的几幕：只用周围颜色补平，加一点笔触纹理"
import cv2,numpy as np
O='../rich/'
for n in('w1','w2','diorama_cambrian'):
    im=cv2.imread(O+n+'.webp'); h,w=im.shape[:2]; m=cv2.resize(cv2.imread(O+n+'_gone.png',0),(w,h)); m=cv2.dilate(m,np.ones((9,9)))
    k=8; s=cv2.inpaint(cv2.resize(im,(w//k,h//k),interpolation=cv2.INTER_AREA),(cv2.resize(m,(w//k,h//k))>0).astype(np.uint8),5,cv2.INPAINT_NS); s=cv2.resize(cv2.GaussianBlur(s,(0,0),3),(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    r=np.random.default_rng(3); t=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=9,sigmaY=2.2); t/=t.std(); u=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1); u/=u.std(); s*=(1+.07*t+.04*u)[...,None]
    a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),7)[...,None]; cv2.imwrite(O+n+'_bg.webp',(im*(1-a)+s*a).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,95])
