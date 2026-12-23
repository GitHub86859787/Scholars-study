"把重画时画错的小地方改对：坦克只留一根炮管；钞票上乱码似的字换成清楚的 1 和花纹"
import cv2,numpy as np,sys
o=sys.argv[1]
im=cv2.imread(o+'/w4.webp'); h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8); s=w/695; cv2.fillPoly(m,[np.int32(np.array([(394,122),(394,166),(450,172),(560,172),(566,122),(520,118)])*s)],255); r=cv2.inpaint(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),(cv2.resize(m,(w//4,h//4))>0).astype(np.uint8),5,cv2.INPAINT_TELEA); r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC); bgc=np.median(im[int(180*s):int(215*s),int(560*s):int(600*s)].reshape(-1,3),0); a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),3)[...,None]; cv2.imwrite('rich/w4.webp',(im*(1-a)+(.3*r+.7*bgc)*a).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,97])
im=cv2.imread(o+'/paper_money.webp'); h,w=im.shape[:2]; s=w/1050; S=3; I=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); f=S*s; m=np.zeros(I.shape[:2],np.uint8)
for p in([(338,215),(400,215),(400,318),(338,318)],[(655,176),(772,176),(786,325),(812,340),(818,378),(752,374),(672,364),(648,325)]): cv2.fillPoly(m,[np.int32(np.array(p)*f)],255)
q=cv2.resize(cv2.inpaint(cv2.resize(I,(w//2,h//2),interpolation=cv2.INTER_AREA),(cv2.resize(m,(w//2,h//2))>0).astype(np.uint8),5,cv2.INPAINT_TELEA),I.shape[1::-1],interpolation=cv2.INTER_CUBIC); pc0=np.median(I[int(200*f):int(330*f),int(400*f):int(430*f)].reshape(-1,3),0); q=np.full_like(I,1)*pc0*(1+.05*cv2.resize(np.random.default_rng(2).normal(0,1,(24,34)).astype(np.float32),I.shape[1::-1],interpolation=cv2.INTER_CUBIC))[...,None]; a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),5)[...,None]; I=(I*(1-a)+q*a).clip(0,255).astype(np.uint8); ink=(8,13,16); pap=(110,150,170)
def one(c,z,t): c=np.array(c)*f; cv2.putText(I,'1',tuple(int(v) for v in(c-[z*10*f,-z*11*f])),cv2.FONT_HERSHEY_TRIPLEX,z*f*1.0,ink,int(t*f),cv2.LINE_AA)
def ring(c,r,n):
    for i in range(n):
        t=np.linspace(0,2*np.pi,200); R=r*(.72+.28*np.cos(t*n/2+i*2*np.pi/n)); cv2.polylines(I,[np.int32(np.stack([c[0]+R*np.cos(t+i),c[1]+R*np.sin(t+i)],-1)*f)],True,ink,max(1,int(.8*f)),cv2.LINE_AA)
ring((722,268),52,12); cv2.circle(I,tuple(int(v*f) for v in(722,268)),int(27*f),tuple(int(v) for v in np.median(q[int(180*f):int(330*f),int(660*f):int(780*f)].reshape(-1,3),0)),-1,cv2.LINE_AA); cv2.circle(I,tuple(int(v*f) for v in(722,268)),int(27*f),ink,int(2*f),cv2.LINE_AA); one((722,268),1.7,3.4); ring((370,266),22,8)
pc=tuple(int(v) for v in np.median(q[int(180*f):int(330*f),int(660*f):int(780*f)].reshape(-1,3),0)*.97)
for c in((203,136),(822,136),(168,392),(884,398)): cv2.circle(I,tuple(int(v*f) for v in c),int(27*f),pc,-1,cv2.LINE_AA); cv2.circle(I,tuple(int(v*f) for v in c),int(27*f),ink,int(2*f),cv2.LINE_AA); one(c,1.35,3)
cv2.imwrite('rich/paper_money.webp',cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,97])
