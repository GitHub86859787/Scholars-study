import json,cv2
from geo2 import *
m=np.load('masks2.npz');land,LO,LA=m['land'],m['LO'],m['LA']
def P(p):
    im=np.zeros((H,W),np.uint8);cv2.fillPoly(im,[np.array([xy(*a) for a in p]).astype(np.int32)],1);return im>0
af=P([(-25.9,36.1),(-5.5,35.95),(11,37.9),(20,34),(32.3,31.6),(32.6,29.9),(35,27.5),(39,20),(43,12.6),(52,12.6),(60,0),(60,-40),(-25.9,-40)])
sa=P([(111,-20),(125,-11.5),(129.5,-7),(129.5,1),(156,1),(160,-12),(156,-48),(111,-48)])
su=P([(94,7),(100,11),(110,9.5),(120,8),(119.3,-1),(117,-9.5),(104,-8.5),(95,3)])
be=(LO>160)&(LA>54)
R={'antarctica':land&(LA<-62),'americas':land&(LO<-11.5)&(LA>-60)&~af,'eurasia':land&(LO>-11.5)&(LA>-12)&~af&~sa&~be&~su,'africa':land&af,'sahul':land&sa,'sundaland':land&su,'beringia':land&be}
O={}
for k,v in R.items():
    v=cv2.morphologyEx(v.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    c=max(cv2.findContours(v,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)
    c=cv2.approxPolyDP(c,3.5,True)[:,0];O[k]=[(round(x/W*100,1),round(y/H*100,1)) for x,y in c.tolist()]
json.dump(O,open('hs2.json','w'))
