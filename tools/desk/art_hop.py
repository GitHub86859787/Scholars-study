from rich import *; from PIL import Image
T={j[0]:j for j in J}; im,b=art('w2',T['w2'][1]); h,w=im.shape[:2]; z=640/max(h,w); im=np.clip(cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),0,255); S=4; I=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.uint8).copy(); bgc=tuple(int(v) for v in np.median(im[20:90,60:380].reshape(-1,3),0))
def E(c,ax,an,a0,a1,col,t): cv2.ellipse(I,(int(c[0]*S),int(c[1]*S)),(int(ax[0]*S),int(ax[1]*S)),an,a0,a1,col,t if t<0 else int(t*S),cv2.LINE_AA)
def Pg(p,col): cv2.fillPoly(I,[np.int32(np.array(p)*S)],col,cv2.LINE_AA)
for x,y in((87,281),(151,281),(213,281),(273,278),(328,274)):
    Pg([(x-22,y-52),(x+22,y-52),(x+20,y+12),(x-20,y+12)],bgc)
for x,y in((100,117),(134,117),(168,117),(209,122),(247,126),(288,128),(318,136),(350,138)):   # 矛
    cv2.line(I,(int(x*S),int((y+18)*S)),(int((x-5)*S),int(255*S)),(120,78,34),int(3.2*S),cv2.LINE_AA); Pg([(x+1,y-10),(x+6,y+8),(x+1,y+20),(x-4,y+8)],(190,188,175))
for x,y in((87,281),(151,281),(213,281),(273,278),(328,274)):
    E((x+2,y-6),(20,24),0,170,365,(24,8,4),13); E((x+2,y-6),(20,24),0,172,362,(178,30,18),10)   # 盔冠
    E((x,y),(14.5,19),0,0,360,(26,14,4),-1); E((x,y),(13,17.5),0,0,360,(196,136,48),-1); E((x-4,y-7),(4,7),20,0,360,(240,196,110),-1)
    Pg([(x-9,y+1),(x+9,y+1),(x+7,y+6),(x+2,y+5),(x+2,y+17),(x-2,y+17),(x-2,y+5),(x-7,y+6)],(30,16,8))
a=cv2.resize(I,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA); Image.fromarray(a).save('hop0.png'); np.save('hop0.npy',a); p=pipe()
q='row of ancient greek hoplites wearing bronze corinthian helmets with tall red horsehair crests, eye slits, large oval bronze shields with embossed rims, long wooden spears with iron leaf tips, bronze greaves, stony ground, plain dark brown background'
for i,(st,cs,sd) in enumerate(((.38,.95,7),(.48,.85,3))): r=enrich(p,a,q,st=st,cs=cs,steps=10,seed=sd); np.save(f'hop{i+1}.npy',r)
O=Image.new('RGB',(1320,640))
for i in range(3): O.paste(Image.fromarray(np.load(f'hop{i}.npy')),(i*440,0))
O.point(lambda v:int(255*(v/255)**.75)).save('../../sr.png'); print('ok')
