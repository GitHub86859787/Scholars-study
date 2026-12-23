import torch;torch.set_num_threads(2);import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,sys,time
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__(); [setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1)) for i in range(5)]
    def forward(s,x):
        a=[x]
        for i in range(4): a.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(a,1)),.2))
        return s.conv5(torch.cat(a,1))*.2+x
class RR(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s,nb):
        super().__init__(); c=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=c(3,64); s.body=nn.Sequential(*[RR() for _ in range(nb)]); s.conv_body,s.conv_up1,s.conv_up2,s.conv_hr,s.conv_last=c(64,64),c(64,64),c(64,64),c(64,64),c(64,3)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2); f=s.conv_first(x); f=f+s.conv_body(s.body(f)); f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2))); return s.conv_last(l(s.conv_hr(f)))
def load(k):
    d=torch.load(f'../dl/RealESRGAN_x4plus{"_anime_6B" if k=="anime" else ""}.pth',map_location='cpu',weights_only=True); n=Net(6 if k=='anime' else 23); n.load_state_dict(d.get('params_ema',d)); return n.eval()
G=.55
def up(net,a,t=192,p=12,G=G):
    "暗画先提亮再放大，放大完还原"
    a=(np.asarray(a,np.float32)/255)**G; h,w=a.shape[:2]; o=np.zeros((h*4,w*4,3),np.float32); b=np.pad(a,((p,p),(p,p),(0,0)),'reflect')
    with torch.inference_mode():
        for y in range(0,h,t):
            for x in range(0,w,t): hh,ww=min(t,h-y),min(t,w-x); q=torch.from_numpy(b[y:y+hh+2*p,x:x+ww+2*p].copy()).permute(2,0,1)[None]; r=net(q)[0].permute(1,2,0).numpy(); o[y*4:(y+hh)*4,x*4:(x+ww)*4]=r[p*4:(p+hh)*4,p*4:(p+ww)*4]
    return (np.clip(o,0,1)**(1/G)*255)
