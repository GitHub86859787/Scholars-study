"用 SAM 按框和点把人物、动物整个勾出来 → figs/<幕>_<i>.png。坐标按整幅比例；点 (x,y,1是主体/0不是)"
import torch,numpy as np,cv2,os,sys
from transformers import SamModel,SamProcessor
from PIL import Image
D='/home/user/Scholars-study/tools/desk/rich/'; N='facebook/sam-vit-large'; p=SamProcessor.from_pretrained(N); M=SamModel.from_pretrained(N).eval(); os.makedirs('figs',exist_ok=True)
Q={'w1':[((.08,.06,.42,.86),[(.25,.35,1),(.22,.55,1),(.16,.78,1),(.33,.78,1),(.13,.45,1),(.05,.3,0),(.42,.15,0)]),((.37,.0,.84,.86),[(.57,.3,1),(.57,.5,1),(.45,.75,1),(.62,.72,1),(.74,.22,1),(.8,.06,1),(.62,.1,1),(.72,.6,0)])],
'w2':[((.02,.13,.93,.88),[(.18,.4,1),(.3,.6,1),(.8,.55,1),(.2,.83,1),(.5,.8,1),(.8,.75,1),(.12,.6,1),(.5,.1,0),(.95,.8,0)])],
'w3':[((.04,.22,.87,.95),[(.3,.33,1),(.53,.33,1),(.3,.55,1),(.65,.55,1),(.18,.8,1),(.49,.85,1),(.74,.8,1),(.82,.65,1),(.6,.15,0),(.62,.75,0)])],
'w4':[((.1,.07,.72,.39),[(.3,.24,1),(.42,.17,1),(.2,.12,1),(.55,.3,1),(.3,.05,0)]),((.17,.51,.47,.93),[(.33,.57,1),(.33,.7,1),(.27,.82,1),(.4,.86,1),(.45,.6,0)]),((.53,.52,.82,.93),[(.68,.57,1),(.68,.7,1),(.62,.84,1),(.75,.84,1),(.5,.6,0)])],
'diorama_cambrian':[((.19,.29,.76,.55),[(.35,.41,1),(.55,.38,1),(.25,.36,1),(.45,.5,1),(.2,.6,0)])],
'diorama_dinosaur':[((.10,.70,.42,.89),[(.15,.75,1),(.25,.8,1),(.33,.83,1),(.3,.72,0)]),((.54,.67,.92,.89),[(.6,.72,1),(.7,.78,1),(.85,.74,1),(.6,.86,0)]),((.34,.12,.98,.84),[(.47,.2,1),(.45,.4,1),(.6,.55,1),(.55,.75,1),(.68,.72,1),(.9,.68,1),(.7,.25,0)])],
'diorama_agriculture':[((.11,.64,.33,.86),[(.18,.69,1),(.18,.77,1),(.25,.77,1)]),((.44,.60,.58,.80),[(.53,.65,1),(.53,.73,1)]),((.36,.66,.50,.80),[(.42,.73,1)]),((.62,.70,.82,.85),[(.70,.77,1),(.77,.77,1)])]}
pv=[]
for n,L in Q.items():
    im=Image.open(D+n+'.webp').convert('RGB').point(lambda v:int(255*(v/255)**.65)); w,h=im.size; e=None; A=np.zeros((h,w),bool)
    for i,(b,pt) in enumerate(L):
        x=p(im,input_boxes=[[[b[0]*w,b[1]*h,b[2]*w,b[3]*h]]],input_points=[[[[a*w,c*h] for a,c,_ in pt]]],input_labels=[[[l for *_,l in pt]]],return_tensors='pt')
        with torch.no_grad():
            if e is None: e=M.get_image_embeddings(x['pixel_values'])
            o=M(image_embeddings=e,input_boxes=x['input_boxes'],input_points=x['input_points'],input_labels=x['input_labels'],multimask_output=True); j=int(o.iou_scores[0,0].argmax()); o=M(image_embeddings=e,input_boxes=x['input_boxes'],input_points=x['input_points'],input_labels=x['input_labels'],input_masks=o.pred_masks[:,0,j:j+1],multimask_output=False)
        m=p.image_processor.post_process_masks(o.pred_masks,x['original_sizes'],x['reshaped_input_sizes'])[0][0,0].numpy(); cv2.imwrite(f'figs/{n}_{i}.png',m.astype(np.uint8)*255); A|=m; print(n,i,round(float(o.iou_scores.max()),2),flush=True)
    v=np.array(im); v[~A]=v[~A]*.15+np.array([110,30,110]); v=cv2.resize(v,(int(w*520/h),520),interpolation=cv2.INTER_AREA); pv.append(v)
Image.fromarray(np.hstack(pv)).save('../../sr.png')
