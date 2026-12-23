"哪些地方站着主体：给补空背景用"
import gallery as g,numpy as np,cv2,sys
for n in('diorama_oxygen','diorama_cambrian','diorama_dinosaur','diorama_agriculture','warfare'):
    b=g.BOX[n]; w,h=(b[2]-b[0])*4,(b[3]-b[1])*4; M=np.zeros((h,w),np.float32); X,Y=np.meshgrid((np.arange(w)+.5)/4+b[0]-.5,(np.arange(h)+.5)/4+b[1]-.5); A=np.stack([X,Y],-1).reshape(-1,2)
    for r in g.FIG.get(n,[]): M=np.maximum(M,g.samp(g.cutmask(n,r[:4]),A,False).reshape(h,w))
    for q in(g.BODY[n][2] if n in g.BODY else []):
        for (x0,y0,w0,_),(x1,y1,w1,_) in zip(q,q[1:]): 
            for t in np.linspace(0,1,12): cv2.circle(M,(int((x0+(x1-x0)*t)*4/6),int((y0+(y1-y0)*t)*4/6)),int((w0+(w1-w0)*t)*4/6),1.,-1)
    cv2.imwrite(sys.argv[1]+f'/m_{n}.png',(M>.4).astype(np.uint8)*255)
