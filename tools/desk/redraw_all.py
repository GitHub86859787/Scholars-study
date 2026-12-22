import sys; from sr import *; import cv2,glob,os; from PIL import Image
R='/home/user/Scholars-study/'; part=int(sys.argv[1]); T=np.load(R+'tools/desk/gallery_truth.npz')['a'].astype(np.uint8); P,A=load('plus'),load('anime'); J=[]
for f in sorted(glob.glob(R+'G_*.png')):
    n=os.path.basename(f)[2:-4]
    if n=='bg': continue
    i=np.array(Image.open(f).convert('RGBA')); ys,xs=np.nonzero(i[...,3]>8); b=[max(0,xs.min()-4),max(0,ys.min()-4),min(1774,xs.max()+5),min(887,ys.max()+5)]; J.append((n,i,b))
J=[(n,i,b,(b[2]-b[0])*(b[3]-b[1])) for n,i,b in J]+[(f'full{k}',np.dstack([T,np.full(T.shape[:2],255,np.uint8)]),[k*444,0,min(1774,k*444+444),887],444*887) for k in range(4)]; J.sort(key=lambda j:-j[3]); L=[0,0]; M=[[],[]]
for j in J: q=int(L[1]<L[0]); L[q]+=j[3]; M[q].append(j)
def fix(r,c):
    "颜色按原图校正，再留一点原图的颗粒"
    h,w=c.shape[:2]; d=cv2.GaussianBlur(c.astype(np.float32)-cv2.resize(r,(w,h),interpolation=cv2.INTER_AREA),(0,0),1.5); b=cv2.resize(c.astype(np.float32),(w*4,h*4),interpolation=cv2.INTER_CUBIC); return np.clip(r+cv2.resize(d,(w*4,h*4),interpolation=cv2.INTER_CUBIC)+.22*(b-cv2.GaussianBlur(b,(0,0),5)),0,255)
for n,i,b,_ in M[part]:
    if os.path.exists(f'../out/{n}.npz'): continue
    t=time.time(); x0,y0,x1,y1=b; full=n.startswith('full'); m=12 if full else 0; X0,X1=max(0,x0-m),min(1774,x1+m); c=i[y0:y1,X0:X1]; rgb=c[...,:3]; a=c[...,3]
    if not full: rgb=cv2.inpaint(rgb.copy(),(a<120).astype(np.uint8),3,cv2.INPAINT_TELEA) if (a<120).any() else rgb
    r=fix(up(P,rgb),rgb); al=np.full(r.shape[:2],255,np.uint8) if (a>250).all() else np.clip((up(A,np.repeat(a[...,None],3,2),G=1.).mean(-1)/255-.5)*1.6*255+127,0,255).astype(np.uint8)
    if full: r=r[:,(x0-X0)*4:(x0-X0+x1-x0)*4]; al=al[:,:r.shape[1]]
    np.savez(f'../out/{n}.npz',im=np.round(r).astype(np.uint8),al=al,box=b); print(n,b,round(time.time()-t,1),flush=True)
print('完成')
