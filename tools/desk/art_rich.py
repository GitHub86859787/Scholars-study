"逐件补细节。名字: (原图层, 裁切(原图坐标)或None, 放大倍数, 力度, 约束, 说明)"
from paintin import *; import json
H='/home/user/Scholars-study/tools/desk/hires/'; B=json.load(open(H+'box.json')); OUT='../rich/'
WD='dark carved antique oak furniture, visible wood grain, scratches, wormholes, beaded molding, brass fittings'
J=[('diorama_dinosaur',None,1.5,.5,.75,'prehistoric jurassic diorama, long-necked sauropod with scaly wrinkled skin, conifer trees with every needle, ferns, erupting volcano with lava streams, pterosaur in the sky, two small dinosaurs'),
('diorama_cambrian',None,1.5,.5,.8,'cambrian sea floor diorama, giant anomalocaris arthropod swimming, trilobites with ribbed segments, tube sponges with pores, corals, pebbles, light rays in deep blue water, bubbles'),
('diorama_oxygen',None,1.5,.45,.85,'split landscape, left: archean orange hazy sky, layered stromatolite mounds on red shore, right: blue sky with clouds, turquoise ocean waves, cooling lava rocks with glowing cracks'),
('diorama_agriculture',None,1.5,.5,.85,'neolithic farming village diorama, mud brick houses with flat roofs and wooden beams, ladder, farmers in simple linen tunics hoeing, sheep with curly wool, rows of green barley, dry hills'),
('w1',(1205,515,1282,596),2.6,.45,.85,'two prehistoric stone age hunters wearing animal hide holding wooden spears, rock wall with carved painting, dirt ground'),
('w2',(1268,475,1350,596),2.2,.45,.9,'row of ancient greek hoplite soldiers with round bronze shields, crested helmets and long spears, marching'),
('w3',(1340,475,1446,598),2.,.48,.85,'medieval knights in plate armor and chainmail riding armored horses, banner flag, stone castle with towers and bricks, green meadow'),
('w4',(1430,490,1530,598),2.,.45,.9,'first world war trench, soldiers in khaki wool uniforms and steel helmets crouching, sandbags, wooden planks, barbed wire, old tank with rivets and tracks above'),
('w5',(1520,475,1612,598),2.,.42,.9,'nuclear explosion mushroom cloud with billowing smoke, glowing fire column, ruined city rubble, burning horizon'),
('flying_machine',None,1.,.45,.95,'leonardo da vinci flying machine, bat wings of stitched canvas over wooden ribs, wooden frame, rope lashings, pulleys, brass gears, dark background'),
('flag',None,1.,.42,1.,'old linen templar banner with red cross, woven cloth threads, stitches, frayed torn hem, ornate brass pole'),
('microscope',None,1.6,.45,.95,'antique brass microscope with knurled knobs, screws, engraved barrel, glass petri dishes'),
('thinker',None,2.8,.45,.95,'antique brass telescope with engraved rings, knurled focus wheel, screws, turned stand, dark wood background'),
('telescope',None,2.2,.42,1.,'bronze statue of the thinker, muscular seated man resting chin on hand, glass dome, wooden base'),
('crown',None,3.2,.42,1.,'royal crown with red velvet, gold arches, pearls, rubies and sapphires, cross on top, red cushion, glass dome'),
('shell',None,2.4,.45,.95,'group of glossy white cowrie shells with toothed openings, tiny speckles, wooden stand'),
('knife_coin',None,2.4,.42,1.,'ancient chinese bronze knife money with green patina, ring handle, corrosion pits, wooden stand'),
('copper_coin',None,2.6,.35,1.1,'ancient chinese round bronze coin with square hole, raised rims, green patina, wooden stand'),
('gold_coin',None,2.6,.42,1.,'ancient roman gold coin, profile portrait of emperor with laurel wreath, beaded border, worn relief, wooden stand'),
('paper_money',None,2.,.35,1.1,'old engraved banknote, guilloche patterns, oval portrait, folded worn paper, wooden stand'),
('mona_lisa',None,1.3,.33,1.1,'mona lisa oil painting in carved gilded wooden frame with acanthus leaves, craquelure'),
('cave_painting',None,1.2,.45,.95,'lascaux cave painting of a bison in red ochre and charcoal, hand stencils, cracked limestone wall, carved wooden frame'),
('bottle_top',None,2.4,.42,1.,'antique apothecary glass bottles with cork stoppers and paper labels'),('bottle_middle',None,2.4,.42,1.,'glass test tubes in wooden rack, antique glass bottles with stoppers and paper labels'),('bottle_bottom',None,2.4,.42,1.,'antique apothecary glass bottles with cork stoppers and paper labels'),
('left_lamp',None,3.,.42,1.,'antique brass wall lamp glowing'),('top_lights',None,1.,.42,1.,'row of small brass lamps on a carved wooden rail'),
('test_tube_shelf',None,1.2,.45,.95,WD+', empty wall shelf'),('work_table',None,1.2,.45,.95,WD+', desk with drawers and inlaid top'),('long_display',None,1.,.45,.95,WD+', long counter with carved drawers and brass knobs'),('double_cabinet',None,1.,.45,.95,WD+', empty display cabinet with small lamps'),('corner_cabinet',None,1.2,.45,.95,WD+', corner cabinet with carved panels'),('arch',None,1.,.45,.95,'gothic pointed arch of carved dark oak, tracery, moldings, capitals with leaves')]
def art(n,cr):
    s=n if cr is None else 'warfare'; a=cv2.imread(H+s+'.webp',-1); b=B[s]; im=a[...,2::-1].astype(np.float32); al=a[...,3].astype(np.float32)/255 if a.shape[2]==4 else np.ones(a.shape[:2],np.float32)
    if n=='w5': f=np.concatenate([cv2.imread(H+f'full{k}.webp')[...,::-1] for k in(2,3)],1); q=f[b[1]*4:b[3]*4,(b[0]-888)*4:(b[2]-888)*4].astype(np.float32); im=q; al[:]=1
    if cr: x0,y0,x1,y1=[max(cr[0],b[0]),max(cr[1],b[1]),min(cr[2],b[2]),min(cr[3],b[3])]; Y=slice((y0-b[1])*4,(y1-b[1])*4); X=slice((x0-b[0])*4,(x1-b[0])*4); im,al,b=im[Y,X],al[Y,X],[x0,y0,x1,y1]
    m=al>.5; w=cv2.GaussianBlur(m.astype(np.float32),(0,0),40)[...,None]; lo=cv2.GaussianBlur(im*m[...,None],(0,0),40)/np.maximum(w,.02); bg=lo*.0+np.median(im[m],0)*.45; e=cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(0,0),.8)[...,None]; return im*e+bg*(1-e),b
if __name__=='__main__':
    want=sys.argv[1:]; p=None; os.makedirs(OUT,exist_ok=True)
    for n,cr,z,st,cs,q in J:
        if want and n not in want or os.path.exists(OUT+n+'.webp'): continue
        p=p or pipe(); t=time.time(); im,b=art(n,cr); im=np.clip(cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8); r=enrich(p,im,q,st=st,cs=cs); cv2.imwrite(OUT+n+'.webp',r[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,97]); json.dump(dict(box=[int(v) for v in b]),open(OUT+n+'.json','w')); print(n,r.shape,round(time.time()-t,1),flush=True)
    print('全部完成',flush=True)
