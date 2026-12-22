import json,numpy as np,cv2
from geo2 import *
import geo2
def rings(g):
    for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): yield p
def px(cs,off,q):
    a=np.array([[c[0],c[1]] for c in cs],float); return np.stack([(XL+(a[:,0]+off-LL)*PX)*F*q*8,f(np.clip(a[:,1],-80,83.7))*F*q*8],1).astype(np.int32)
def fill(m,g,q,v=255):
    """带孔多边形，跨 180° 时两侧都画；保留孔（如里海）"""
    for p in rings(g):
        for off in (-360,0,360):
            P=[px(r,off,q) for r in p]
            if P[0][:,0].max()<0 or P[0][:,0].min()>m.shape[1]*8: continue
            t=np.zeros(m.shape,np.uint8); cv2.fillPoly(t,P,255,cv2.LINE_AA,3); np.maximum(m,t,out=m) if v==255 else m.__setitem__(t>127,v)
CO=json.load(open('ne/ne_50m_admin_0_countries.json'))['features']
def landmask(q):
    m=np.zeros((geo2.H*q,geo2.W*q),np.uint8)
    for c in CO: fill(m,c['geometry'],q)
    return m>110
def icemask(q):
    m=np.zeros((geo2.H*q,geo2.W*q),np.uint8)
    for c in CO:
        if c['properties']['NAME']=='Antarctica': fill(m,c['geometry'],q)
    for c in json.load(open('ne/ne_50m_glaciated_areas.json'))['features']: fill(m,c['geometry'],q)
    return m>110
