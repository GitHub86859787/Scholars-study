import numpy as np, math
from scipy.interpolate import PchipInterpolator as PI
F=1.5; W,H=2172,1629
XL,XR,LL,LR=30.,1418.,-172.,197.          # 原图坐标系 (1448x1086)
_la=np.array([-80,-67,-55,-34.5,0,36,51,60,71,83.7]); _y=np.array([1058,1003,945,828,655,487,403,335,245,140.])
f=PI(_la,_y); inv=PI(_y[::-1],_la[::-1])
PX=(XR-XL)/(LR-LL)
def xy(lo,la): return (XL+(lo-LL)*PX)*F, float(f(la))*F
