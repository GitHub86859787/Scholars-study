from rich import *; from PIL import Image
p=pipe(); T={j[0]:j for j in J}
def go(n,q,opts):
    im,b=art(n,T[n][1]); 
    if n=='w3':
        im=im.copy(); X=lambda v:int((v)*1); ox=(b[0]-B['warfare'][0])*4; oy=(b[1]-B['warfare'][1])*4; P=np.int32([(578,62),(610,50),(640,48),(636,84),(608,88),(582,102)])-[ox,oy]; m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[P],255); m=cv2.dilate(m,np.ones((5,5))); f=np.zeros_like(im); f[:]=(150,26,16); cx,cy=P.mean(0).astype(int); cv2.line(f,(cx-40,cy+10),(cx+40,cy-12),(215,195,150),7); cv2.line(f,(cx-3,cy-40),(cx+3,cy+40),(215,195,150),7); a=(m/255.)[...,None]; im=im*(1-a)+f*a
    h,w=im.shape[:2]; z=640/max(h,w); im=np.clip(cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8)
    for i,(st,cs,sd) in enumerate(opts): r=enrich(p,im,q,st=st,cs=cs,steps=10,seed=sd); np.save(f'pk_{n}{i}.npy',r); print(n,i,flush=True)
go('w3','two medieval knights in polished plate armor and chainmail riding horses with bridles and red saddle cloth, plain red banner with one white cross on a pole, stone castle with battlement towers, individual bricks, arrow slits, green grassy meadow with wildflowers and pebbles',((.5,.8,7),(.55,.7,3)))
go('w2','row of ancient greek hoplites, closed bronze corinthian helmets with tall red horsehair crest on top, large oval bronze shields with embossed rims, long wooden spears with iron tips held upright, bronze greaves, stony ground, plain dark brown background',((.45,.85,7),(.52,.75,21),(.52,.75,5)))
