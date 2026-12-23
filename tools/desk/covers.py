"书架上三本书的封面和书脊：按原画的样子重画清楚（皮面、烫金框、四角、菱花、书名）"
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from ink import font,fbm
G=(214,164,82)
def orn(d,x,y,s,w):
    for a in range(4):
        c,n=np.cos(a*np.pi/2),np.sin(a*np.pi/2); l=s*(1.25 if a%2==0 else .8); q=lambda u,v:(x+u*c-v*n,y+u*n+v*c)
        t=np.linspace(0,1,24); r=[q(l*k,s*.24*np.sin(np.pi*k)**.8*(1-k*.45)) for k in t]+[q(l*k,-s*.24*np.sin(np.pi*k)**.8*(1-k*.45)) for k in t[::-1]]; d.polygon(r,fill=255)
        e=q(l*1.14,0); d.ellipse([e[0]-w,e[1]-w,e[0]+w,e[1]+w],fill=255); f=[q(s*.24+s*.34*np.sin(k*2.6),s*.12+s*.36*k) for k in t]; d.line(f,fill=255,width=w); f=[q(s*.24+s*.34*np.sin(k*2.6),-s*.12-s*.36*k) for k in t]; d.line(f,fill=255,width=w)
    d.ellipse([x-s*.13,y-s*.13,x+s*.13,y+s*.13],fill=0); d.ellipse([x-s*.07,y-s*.07,x+s*.07,y+s*.07],fill=255)
def leather(w,h,c,seed,gold,cord=()):
    n=fbm(h,w,90,seed,5); n=(n-n.mean())/n.std(); g=np.random.default_rng(seed).normal(0,1,(h,w)); g=cv2.GaussianBlur(g,(0,0),1.6); g/=g.std(); k=1+.10*n+.07*g
    y,x=np.mgrid[:h,:w]; e=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y)); k=k*(.72+.28*np.clip(e/46,0,1)); im=np.array(c,float)*k[...,None]
    for yy in cord: q=np.exp(-((y-yy)/15.)**2); im=im*(1+.5*np.exp(-((y-yy+7)/8.)**2)-.55*np.exp(-((y-yy-15)/8.)**2))[...,None]
    m=np.asarray(gold,float)/255*(np.clip(.86+.16*n-.10*g,.35,1)); s=np.asarray(gold.filter(ImageFilter.GaussianBlur(2)),float)/255; sh=np.roll(s,(3,2),(0,1)); im=im*(1-.45*sh*(1-m))[...,None]; t=np.array(G,float)*(1+.12*g)[...,None]; im=im*(1-m[...,None])+t*m[...,None]; return Image.fromarray(im.clip(0,255).astype(np.uint8))
def cover(name,zh,en,c,seed,w=640,h=1300):
    m=Image.new('L',(w,h)); d=ImageDraw.Draw(m); a=40
    d.rectangle([a,a,w-a,h-a],outline=255,width=9); d.rectangle([a+20,a+20,w-a-20,h-a-20],outline=210,width=3)
    for sx in(0,1):
        for sy in(0,1):
            q=lambda u,v:((w-a-u) if sx else a+u,(h-a-v) if sy else a+v); d.polygon([q(0,0),q(108,0),q(82,30),q(46,46),q(30,82),q(0,108)],fill=255)
            b=q(24,24); d.ellipse([b[0]-11,b[1]-11,b[0]+11,b[1]+11],fill=0); b=q(74,74); d.ellipse([b[0]-6,b[1]-6,b[0]+6,b[1]+6],fill=255); d.line([q(118,34),q(96,66),q(66,96),q(34,118)],fill=255,width=4)
    orn(d,w/2,h*.17,64,5); orn(d,w/2,h*.83,64,5); f=font('kai',168 if len(zh)==3 else 196); L=f.getlength(zh); d.text((w/2,h*.40),zh,font=f,fill=255,anchor='mm',stroke_width=4); s=112
    while font('fell',s).getlength(en)>w-2*a-60: s-=2
    d.text((w/2,h*.565),en,font=font('fell',s),fill=255,anchor='mm',stroke_width=1); d.line([(w*.3,h*.488),(w*.7,h*.488)],fill=220,width=3); leather(w,h,c,seed,m).save(f'study/w_{name}.png')
    w2=300; m=Image.new('L',(w2,h)); d=ImageDraw.Draw(m); C=[h*t for t in(.17,.36,.60,.80)]
    for y in C: d.line([(0,y-26),(w2,y-26)],fill=255,width=5); d.line([(0,y+28),(w2,y+28)],fill=255,width=5)
    for y in(24,h-24): d.line([(0,y),(w2,y)],fill=255,width=12)
    for a_,b_ in((C[0],C[1]),(C[2],C[3])): orn(d,w2/2,(a_+b_)/2,58,4)
    y0=(C[1]+C[2])/2; n=len(zh); f=font('kai',84)
    for i,t in enumerate(zh): d.text((w2/2,y0+(i-(n-1)/2)*88),t,font=f,fill=255,anchor='mm',stroke_width=2)
    leather(w2,h,c,seed+1,m,C).save(f'study/w_{name}_spine.png')
cover('psychology_book','心理学','Psychology',(132,26,20),3); cover('philosophy_book','哲学','Philosophy',(120,72,30),5); cover('sociology_book','社会学','Sociology',(34,82,50),7)
