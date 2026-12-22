import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from geo import *
M=np.zeros((4096,4096),np.float32)
for x in range(16):
  for y in range(16):
    a=np.asarray(Image.open(f'tiles/{x}_{y}.png').convert('RGB')).astype(np.float32)
    M[y*256:y*256+256,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
w,h=X1-X0,Y1-Y0; print(w,h)
xs=np.arange(w)+.5; ys=np.arange(h)+.5
lon=L0+np.degrees(xs/K); lat=np.degrees(2.5*(np.arctan(np.exp((mil(LT)-ys/K)/1.25))-math.pi/4))
LO,LA=np.meshgrid(lon,lat)
mx=((LO+180)%360)/360*4096-.5; r=np.radians(LA); my=(1-np.log(np.tan(r)+1/np.cos(r))/math.pi)/2*4096-.5
Ms=nd.gaussian_filter(M,.6,mode=['nearest','wrap'])
E=nd.map_coordinates(Ms,[my,mx],order=1,mode='grid-wrap')
rng=np.random.default_rng(7)
def noise(s): 
    n=nd.gaussian_filter(rng.standard_normal((h,w)),s,mode='wrap'); return n/n.std()
n1=noise(14)*.6+noise(5)*.35+noise(2)*.15
def poly(pts):
    S=np.zeros((h,w),bool)
    for off in (-360,0,360):
        im=Image.new('L',(w,h)); ImageDraw.Draw(im).polygon([(K*math.radians(lo+off-L0),K*(mil(LT)-mil(la))) for lo,la in pts],fill=1); S|=np.asarray(im)>0
    return S
na=[(-160,54.5),(-152,57),(-146,59.5),(-138,58),(-133,54.5),(-129,50.5),(-125,47.8),(-117,48),(-112,48.5),(-105,48),(-100,46.5),(-97,44),(-93,43),(-89,39.8),(-84,39.3),(-80,41),(-75,41),(-71,41),(-66,42),(-60,44),(-52,45.5),(-50,48),(-54,53),(-59,58),(-61,63),(-60,67),(-62,72),(-66,75),(-62,82.3),(-75,83.2),(-92,81.5),(-110,79.3),(-123,76),(-127,72),(-131,69.6),(-136,68.3),(-131,65),(-137,62.3),(-143,62.3),(-150,63.5),(-155,61.5),(-159,58.5),(-164,55.2)]
gr=[(-44,59.3),(-52,63.5),(-57,69),(-62,75),(-73,77.3),(-64,81.5),(-32,83.9),(-10,81.5),(-16,76),(-19,71),(-27,68),(-37,65),(-41,61)]
eu=[(-10.5,52),(-11,55),(-8,59),(-1,61.8),(4,63.2),(10,66.5),(14,70),(15,74),(8,78),(12,81),(35,82),(60,81.7),(74,79),(72,75.5),(64,71.5),(55,69.3),(48,66.5),(45,64.5),(41,61.5),(38,59),(32,56),(28,54.6),(20,52.8),(14,52.2),(10,53.5),(8.5,56),(5,57.6),(1.5,56.5),(0,53.5),(-2.5,52.6),(-5,51.6)]
ic=[(-25,64),(-25,66.5),(-20,67),(-13,66),(-13,64.3),(-19,63)]
pa=[(-73,-38.5),(-74.5,-42),(-76,-47),(-76,-51),(-73,-54.5),(-68,-55.3),(-69.5,-52),(-71.2,-48),(-71.3,-42)]
al=[(5.8,45),(6.5,46.6),(9,47.4),(13.5,47.6),(14,46.8),(10,46),(7.5,45.3)]
ice=np.zeros((h,w),bool)
for p,amp in ((na,5),(gr,3),(eu,5),(ic,2),(pa,4),(al,1)):
    S=poly(p); d=nd.distance_transform_edt(S)-nd.distance_transform_edt(~S); ice|=(d+n1*amp)>0
ice|=(LA<-62)&(nd.gaussian_filter(E,2)>-650)
ice&=~((E<-900)&(LA>0))
ice=nd.median_filter(ice.astype(np.uint8),5)>0
land=(E>-120); land|=ice
lab,n=nd.label(land); sz=np.bincount(lab.ravel()); land&=(sz[lab]>5)
# 内陆封闭洼地不算海
lab,n=nd.label(~land); sz=np.bincount(lab.ravel()); land|=(sz[lab]<60)&(lab>0)
casp=(LO>46)&(LO<55.5)&(LA>36)&(LA<48)
land&=~(casp&(nd.gaussian_filter(E,1)<-29))
now=(E>0)|((LO>44)&(LO<60)&(LA>35)&(LA<51))
# 高度场
di=nd.distance_transform_edt(ice)
dome=2600*(1-np.exp(-di/55.))
Ei=np.where(ice,np.maximum(np.maximum(E,0)*.35+dome,250)+n1*25,E+0.)
Z=np.where(land,.9+np.sign(Ei+120)*np.abs(Ei+120)**.62/24.,0)
deep=np.clip(-(E+120),0,7000)
Z=np.where(land,Z,-(deep**.6)/46.)
Z=np.where(ice,nd.gaussian_filter(Z,1.5),Z)
np.save('Z.npy',Z.astype(np.float32))
# 颜色
def C(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255
def G(lo,la,sx,sy): 
    d=(LO-lo+180)%360-180; return np.exp(-(d/sx)**2-((LA-la)/sy)**2)
dry=G(8,23,28,10)+G(28,23,16,9)+G(47,24,12,9)+G(62,38,16,8)+G(90,41,18,6)+G(105,42,10,5)+G(134,-25,14,8)+G(-110,33,9,8)+G(-70,-24,4,9)+G(-68,-44,5,8)+G(19,-24,8,8)+G(72,27,6,5)
dry=np.clip(dry+n1*.07,0,1)
wet=np.clip(np.exp(-(LA/13)**2)*1.0+G(110,24,14,8)*.7+G(-85,33,10,6)*.6-G(42,5,9,12)*.8+G(80,14,9,8)*.35+G(-62,-6,16,12)*.4+G(135,36,6,5)*.5+n1*.06,0,1)
cold=np.clip((np.abs(LA)-42)/22+n1*.07,0,1)
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
col=np.broadcast_to(C('a3935a'),(h,w,3)).copy()
col=mix(col,C('57733f'),wet*.9); col=mix(col,C('cda667'),dry); col=mix(col,C('9a9674'),cold)
hi=np.clip((E-1200)/3300,0,1); col=mix(col,C('8b6a48'),np.clip(hi*1.5,0,.75))
snow=np.clip((E-(5650-np.abs(LA)*62+700*G(88,33,16,6))+n1*150)/1300,0,1)*(np.abs(LA)<75); col=mix(col,C('d8d2c4'),snow)
exposed=land&~now&~ice; ex=nd.gaussian_filter(exposed.astype(np.float32),.8); col=mix(col,C('dfb55c'),ex*.8)
col=mix(col,C('c3d0d5'),nd.gaussian_filter(ice.astype(np.float32),1.)*.97)
d=np.clip(deep/6000,0,1)**.55
sea=mix(np.broadcast_to(C('4d8587'),(h,w,3)),C('12303d'),d)
seaice=np.clip((LA-73+n1*1.2)/6,0,1)*.8+np.clip((-LA-60+n1*1.0)/6,0,1)*.6; sea=mix(sea,C('b9ccd0'),np.clip(seaice,0,.8))
a=nd.gaussian_filter(land.astype(np.float32),.6); out=mix(sea,col,a)
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('color.png')
for k,v in dict(land=land,now=now&~ice,ice=ice).items(): Image.fromarray((v*255).astype(np.uint8)).save(k+'.png')
Image.open('color.png').resize((1130,(h)//2)).save('pv.png'); print(Z.min(),Z.max())
edge=now2=nd.gaussian_filter((E>0).astype(np.float32),1.0)
gx,gy=np.gradient(edge); g=np.clip(np.hypot(gx,gy)*3.2,0,1)*(nd.gaussian_filter((exposed|(ice&(LA>0))).astype(np.float32),2)>.25)
Image.fromarray(np.dstack([np.full((h,w),v,np.uint8) for v in (62,44,26)]+[(g*150).astype(np.uint8)]),'RGBA').save('coast.png')
np.savez_compressed('masks.npz',land=land,ice=ice,LO=LO.astype(np.float32),LA=LA.astype(np.float32),exposed=exposed)
