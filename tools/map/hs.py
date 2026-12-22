import numpy as np,cv2,json,math
from geo import *
m=np.load('masks.npz');land,LO,LA=m['land'],m['LO'],m['LA'];h,w=land.shape
def P(p):
    im=np.zeros((h,w),np.uint8);cv2.fillPoly(im,[np.array([[xy(*a)[0]-X0,xy(*a)[1]-Y0] for a in p]).astype(np.int32)],1);return im>0
af=P([(-25.9,36.1),(-5.5,35.95),(11,37.9),(20,34),(32.3,31.6),(32.6,29.9),(35,27.5),(39,20),(43,12.6),(52,12.6),(60,0),(60,-40),(-25.9,-40)])
sa=P([(111,-20),(125,-11.5),(129.5,-7),(129.5,1),(156,1),(160,-12),(156,-48),(111,-48)])
be=P([(168,75),(168,60),(180,59),(196,54),(200,60),(200,73)])
su=P([(94,7),(100,11),(110,9.5),(120,8),(119.3,-1),(117,-9.5),(104,-8.5),(95,3)])
R={'americas':land&(LO>200)&(LO<344.5)&(LA>-60)&~be&(LA<83.5),'eurasia':land&(LO>-12)&(LO<200)&(LA>-12)&~af&~sa&~be&~su&~((LO<-12)),'africa':land&af,'australia':land&sa,'beringia':land&be,'sundaland':land&su,'antarctica':land&(LA<-62)}
O={}
for k,v in R.items():
    v=cv2.morphologyEx(v.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    c=max(cv2.findContours(v,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)
    c=cv2.approxPolyDP(c,4,True)[:,0];O[k]=[(round((x+X0)/W*100,1),round((y+Y0)/H*100,1)) for x,y in c.tolist()];print(k,len(O[k]))
json.dump(O,open('hs.json','w'))
