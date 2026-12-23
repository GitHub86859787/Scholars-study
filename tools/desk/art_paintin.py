"按原画的构图重画一遍，边画边补细节。每块 640 像素，重叠处渐变接起来"
import torch,numpy as np,cv2,sys,time,os
from diffusers import StableDiffusionControlNetImg2ImgPipeline as P,ControlNetModel as CN,LCMScheduler
D=os.path.dirname(os.path.abspath(__file__))+'/../dl/hf/'; dt=torch.bfloat16; G=.55
NEG='american flag, stars and stripes, union jack, letters, photo, realistic, 3d render, blurry, lowres, smooth plastic, text, watermark, signature, deformed, extra limbs, extra heads'
STY='highly detailed antique pen and ink illustration with watercolor wash, fine crosshatching, engraved linework, intricate tiny details, warm candlelight, '
def pipe():
    cn=CN.from_pretrained(D+'tile',torch_dtype=dt,use_safetensors=False); p=P.from_pretrained(D+'ds',controlnet=cn,torch_dtype=dt,variant='fp16',safety_checker=None,feature_extractor=None,requires_safety_checker=False); p.load_lora_weights(D+'lcm'); p.fuse_lora(); p.scheduler=LCMScheduler.from_config(p.scheduler.config); p.unet.to(memory_format=torch.channels_last); p.controlnet.to(memory_format=torch.channels_last); p.set_progress_bar_config(disable=True); return p
def tile(p,a,prompt,st=.5,cs=.8,steps=8,seed=7,g=1.6):
    "a: 亮度已经提过的 uint8 图，边长是 8 的倍数"
    from PIL import Image; i=Image.fromarray(a); r=p(prompt=STY+prompt,negative_prompt=NEG,image=i,control_image=i,strength=st,controlnet_conditioning_scale=cs,num_inference_steps=steps,guidance_scale=g,generator=torch.Generator().manual_seed(seed),width=i.width,height=i.height,output_type='np').images[0]; return r*255
def lock(r,a,s=14):
    "大块颜色锁定原画，只留下新画的细节"
    r,a=r.astype(np.float32),a.astype(np.float32); return np.clip(r+cv2.GaussianBlur(a,(0,0),s)-cv2.GaussianBlur(r,(0,0),s),0,255)
def enrich(p,im,prompt,T=640,ov=96,**k):
    "im: 已重描的 uint8 RGB（原明暗）。返回同尺寸"
    a=np.round(255*(im/255.)**G).astype(np.uint8); H,W=a.shape[:2]; h,w=max(T,-(-H//8)*8),max(T,-(-W//8)*8); a=np.pad(a,((0,h-H),(0,w-W),(0,0)),'reflect' if h-H<H and w-W<W else 'edge'); pos=lambda n:[0] if n<=T else sorted({int(round(v/8)*8) for v in np.linspace(0,n-T,int(np.ceil((n-T)/(T-ov)))+1)}); O=np.zeros((h,w,3),np.float32); Z=np.zeros((h,w,1),np.float32); r=np.minimum(np.arange(T)+1,np.arange(T)[::-1]+1).clip(1,ov).astype(np.float32)/ov; m=(r[:,None]*r[None])[...,None]
    for y in pos(h):
        for x in pos(w): c=a[y:y+T,x:x+T].copy(); O[y:y+T,x:x+T]+=lock(tile(p,c,prompt,**k),c)*m; Z[y:y+T,x:x+T]+=m
    return np.round(255*((O/Z)[:H,:W]/255)**(1/G)).clip(0,255).astype(np.uint8)
