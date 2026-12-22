import math
W,H=2400,1600; X0,X1=70,2330; Y0=70; L0,L1=-26.,346.
K=(X1-X0)/math.radians(L1-L0)
mil=lambda la:1.25*math.log(math.tan(math.pi/4+.4*math.radians(la)))
LT,LB=84.,-78.; Y1=round(Y0+K*(mil(LT)-mil(LB)))
def xy(lo,la):
    while lo<L0: lo+=360
    return X0+K*math.radians(lo-L0), Y0+K*(mil(LT)-mil(la))
