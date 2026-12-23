"恐龙柜背景：把残留的半截脖子和前腿换成天空、远山和树林（只需运行一次）"
import cv2,numpy as np
p='rich/diorama_dinosaur_bg.webp'; a=cv2.imread(p).astype(np.float32); h,w=a.shape[:2]; s=w/495; Y,X=np.mgrid[0:h,0:w].astype(np.float32); x,y=X/s,Y/s
poly=np.array([(205,160),(178,176),(158,205),(143,250),(138,300),(150,330),(140,345),(137,460),(132,488),(215,488),(225,470),(222,165)],float)*s
m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[poly.astype(np.int32)],255); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))).astype(np.float32)/255,(0,0),4)
sky=cv2.remap(a,(x+92)*s,y*s,cv2.INTER_CUBIC); wood=cv2.remap(a,(272-x)*s,y*s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
t=np.clip((y-(262+10*np.sin(x/9)))/22,0,1)[...,None]; f=sky*(1-t)+wood*t; o=a*(1-m[...,None])+f*m[...,None]; cv2.imwrite(p,np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,95])
