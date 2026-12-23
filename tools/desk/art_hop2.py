from rich import *; from PIL import Image
T={j[0]:j for j in J}; A,B2=[np.load(f'hop{i}.npy').astype(np.float32) for i in(1,2)]; h,w=A.shape[:2]; Y=np.arange(h)[:,None,None]; m=np.clip((Y-296)/14,0,1); a=A*(1-m)+B2*m
S=4; I=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8).copy(); bgc=np.median(a[20:90,60:380].reshape(-1,3),0); M=np.zeros(I.shape[:2],np.uint8); M[100*S:246*S,66*S:372*S]=255
for x,y in((87,281),(151,281),(213,281),(273,278),(328,274)): cv2.ellipse(M,(int((x+2)*S),int((y-6)*S)),(28*S,32*S),0,0,360,0,-1)
M=cv2.GaussianBlur(M,(0,0),6)[...,None]/255.; I=(I*(1-M)+bgc*M).astype(np.uint8).copy(); H_=I.copy()
for x,y in((100,117),(134,117),(168,117),(209,122),(247,126),(288,128),(318,136),(350,138)):
    e=(x-6,262); cv2.line(I,(x*S,(y+16)*S),(e[0]*S,250*S),(34,18,6),18,cv2.LINE_AA); cv2.line(I,(x*S,(y+16)*S),(e[0]*S,250*S),(132,88,40),11,cv2.LINE_AA)
    P=np.int32(np.array([(x+1,y-12),(x+6,y+5),(x+2,y+18),(x-2,y+18),(x-5,y+5)])*S); cv2.fillPoly(I,[P],(172,168,150),cv2.LINE_AA); cv2.polylines(I,[P],True,(30,20,10),5,cv2.LINE_AA); cv2.line(I,(int((x+1)*S),(y-8)*S),(x*S,(y+16)*S),(90,84,70),4,cv2.LINE_AA)
q=np.zeros(I.shape[:2],np.uint8)
for x,y in((87,281),(151,281),(213,281),(273,278),(328,274)): cv2.ellipse(q,(int((x+2)*S),int((y-6)*S)),(27*S,31*S),0,0,360,255,-1)
q=cv2.GaussianBlur(q,(0,0),4)[...,None]/255.; I=I*(1-q)+H_*q; a=cv2.resize(I.astype(np.float32),(int(w*1.6),int(h*1.6)),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
p=pipe(); r=enrich(p,a,'row of ancient greek hoplites, bronze corinthian helmets with red horsehair crests, large oval bronze shields with embossed rims, spears with iron tips, bronze greaves, stony ground',st=.3,cs=1.); _,b=art('w2',T['w2'][1])
cv2.imwrite(OUT+'w2.webp',r[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,97]); u=cv2.resize(np.load('pk_w30.npy').astype(np.float32),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8); print('w2',flush=True); v=enrich(p,u,'two medieval knights in plate armor and chainmail riding horses, red banner with white cross, stone castle with bricks, green meadow',st=.3,cs=1.); cv2.imwrite(OUT+'w3.webp',v[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,97])
O=Image.new('RGB',(1650,1030)); O.paste(Image.fromarray(r),(0,0)); O.paste(Image.fromarray(v),(710,0)); O.point(lambda v:int(255*(v/255)**.75)).save('../../sr.png'); print('ok')
