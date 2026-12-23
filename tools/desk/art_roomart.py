"墙、地板、天花板补细节：整幅画分块重画，全被家具挡住的块跳过"
from rich import *; import glob
F=np.concatenate([cv2.imread(H+f'full{k}.webp')[...,::-1] for k in range(4)],1); cov=np.zeros(F.shape[:2],np.uint8)
for n,b in B.items():
    if n.startswith('full'): continue
    a=cv2.imread(H+n+'.webp',-1); 
    if a.shape[2]==4: cov[b[1]*4:b[3]*4,b[0]*4:b[2]*4]|=(a[...,3]>200).astype(np.uint8)
Wd=[(0,460,'coffered ceiling of carved dark oak beams with rosettes and moldings'),(460,2560,'plain old dark plaster wall, fine cracks, stains, brush strokes, empty surface, wooden trim'),(2560,3548,'worn herringbone oak parquet floor, individual planks with wood grain, scratches and nails')]
import paintin; paintin.NEG+=', face, eyes, person, animal, flowers, figures, wallpaper pattern'
p=pipe(); a=np.round(255*(F/255.)**G).astype(np.uint8); h,w=a.shape[:2]; T=640; O=np.zeros((h,w,3),np.float32); Z=np.full((h,w,1),1e-3,np.float32); O+=a*1e-3; r=np.minimum(np.arange(T)+1,np.arange(T)[::-1]+1).clip(1,96).astype(np.float32)/96; m=(r[:,None]*r[None])[...,None]; n=0
for y in [int(round(v/8)*8) for v in np.linspace(0,h-T-4,7)]:
    for x in [int(round(v/8)*8) for v in np.linspace(0,w-T-8,13)]:
        if cov[y:y+T,x:x+T].mean()>.93: continue
        q=next(s for l,u,s in Wd if y+T*.5<u); c=a[y:y+T,x:x+T].copy(); O[y:y+T,x:x+T]+=lock(tile(p,c,q,st=.33 if y+320<2560 and y+320>460 else .45,cs=1.),c)*m; Z[y:y+T,x:x+T]+=m; n+=1; print(n,y,x,flush=True)
o=np.round(255*((O/Z)/255).clip(0,1)**(1/G)).astype(np.uint8)
for k in range(4): b=B[f'full{k}']; cv2.imwrite(OUT+f'full{k}.webp',o[:,b[0]*4:b[2]*4,::-1],[cv2.IMWRITE_WEBP_QUALITY,95])
print('房间完成')
