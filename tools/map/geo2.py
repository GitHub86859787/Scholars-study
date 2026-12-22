import numpy as np, math
from scipy.interpolate import PchipInterpolator as PI
F=1.5; W,H=2172,1629
XL,XR,LL,LR=30.,1418.,-172.,197.          # 原图坐标系 (1448x1086)
_la=np.array([-80,-67,-55,-34.5,0,36,51,60,71,83.7]); _y=np.array([1058,1003,945,828,655,487,403,335,245,140.])
f=PI(_la,_y); inv=PI(_y[::-1],_la[::-1])
PX=(XR-XL)/(LR-LL)
def xy(lo,la): return (XL+(lo-LL)*PX)*F, float(f(la))*F
# 高程网格太粗、但当时仍有水的窄海峡（朝鲜海峡、津轻海峡），需手工打通；宽度略有夸大
STRAITS=[[(128.6,31.3),(128.4,32.6),(128.6,33.8),(129.3,34.9),(130.6,35.9)],[(139.0,41.0),(140.4,41.35),(141.2,41.6),(142.4,41.5)]]
def carve(E,q=1):
    import cv2
    m=np.zeros(E.shape,np.uint8)
    for s in STRAITS: cv2.polylines(m,[np.array([[v*q for v in xy(*p)] for p in s]).astype(np.int32)],False,1,int(round(4*q)))
    E[m>0]=np.minimum(E[m>0],-300); return E
