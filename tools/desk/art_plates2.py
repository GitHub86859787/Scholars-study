"手工圈出主体，补空背景。坐标是占整幅的比例"
from rich import *
f=lambda P,w,h:[(x/w,y/h) for x,y in P]; bx=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
Q={'w3':([f([(40,440),(80,385),(150,395),(200,400),(225,300),(280,255),(345,295),(375,370),(410,300),(465,250),(520,300),(520,370),(570,400),(575,480),(650,520),(710,590),(750,745),(690,760),(670,910),(480,915),(410,965),(345,960),(330,900),(130,915),(105,740),(50,610)],883,1024)],'empty green meadow with grass in front of a grey stone castle wall with bricks'),
'w2':([f([(0,930),(30,480),(80,360),(130,150),(600,170),(625,380),(640,610),(610,890),(230,930)],694,1024)],'empty dark brown wall above empty stony ground'),
'w1':([f([(110,840),(90,500),(170,250),(240,70),(350,70),(410,200),(480,190),(520,60),(620,70),(660,210),(750,0),(810,0),(780,240),(700,470),(740,700),(780,870),(560,890),(400,920),(110,880)],973,1024),bx(.86,.1,1.01,.86)],'big empty flat rock against dark brown wall, empty stone floor'),
'w4':([f(bx(190,510,430,945),949,1024),f(bx(510,525,735,945),949,1024)],'empty trench with stacked sandbags and wooden planks, empty muddy ground'),
'diorama_cambrian':([bx(.19,.29,.76,.54)],'empty deep blue water with light rays, distant sand'),
'diorama_dinosaur':([bx(.10,.70,.46,.89),bx(.54,.67,.92,.89)],'empty grass meadow with ferns and small stones, no animals'),
'diorama_agriculture':([bx(.12,.64,.33,.86),bx(.36,.60,.57,.80),bx(.62,.72,.80,.84)],'empty dry earth farm yard with small grass tufts in front of mud brick house')}
import paintin; paintin.NEG+=', person, people, soldier, animal, horse, dinosaur, creature, net, mesh, grid'
p=pipe()
for n,(PP,q) in Q.items():
    src=OUT+(n+'_bg' if n=='diorama_dinosaur' else n)+'.webp'; im=cv2.imread(src)[...,::-1]; h,w=im.shape[:2]; m=np.zeros((h,w),np.uint8); [cv2.fillPoly(m,[np.int32(np.array(P)*[w,h])],255) for P in PP]
    k=6; f_=cv2.inpaint(cv2.resize(im,(w//k,h//k),interpolation=cv2.INTER_AREA),(cv2.resize(m,(w//k,h//k))>0).astype(np.uint8),4,cv2.INPAINT_TELEA); f_=cv2.resize(f_,(w,h),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),6)[...,None]; g=(im*(1-a)+f_*a).clip(0,255).astype(np.uint8); s=640/max(h,w)*1.3; s=min(1.,s); r=enrich(p,cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),q,st=.68,cs=.35,g=2.); r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC); cv2.imwrite(OUT+n+'_bg.webp',(im*(1-a)+r*a).clip(0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,95]); cv2.imwrite(OUT+n+'_gone.png',cv2.resize(m,(w//2,h//2))); print(n,'空背景二',flush=True)
for z in('diorama_oxygen','w5'):
    if os.path.exists(OUT+z+'_bg.webp'): os.remove(OUT+z+'_bg.webp')
print('二完成')
