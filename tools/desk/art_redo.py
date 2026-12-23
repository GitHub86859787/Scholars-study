"小而糊的画：先整幅大胆画一遍，再放大补细"
from rich import *
R={ 'w1':(.62,.6,'two rugged stone age hunters with beards and tousled hair, animal fur clothes, bare feet, holding wooden spears with flint tips, cave rock wall behind, stony ground, plain dark brown background'),
'w2':(.6,.65,'row of ancient greek hoplite warriors, bronze corinthian helmets with red crests, large round bronze shields with embossed rims, long spears held upright, greaves, stony ground, plain dark brown background'),
'w3':(.55,.7,'two medieval knights in polished plate armor and chainmail riding horses with bridles and red saddle cloth, plain solid red heraldic banner with a white cross, stone castle with battlement towers, individual bricks, arrow slits, green meadow with grass and stones'),
'w4':(.6,.65,'world war trench scene, two soldiers in khaki wool uniform with steel helmets sitting with rifles, trench walls of sandbags and wooden planks, barbed wire, big army tank with turret, long cannon, tracks and road wheels above'),
'cave_painting':(.34,1.1,'prehistoric altamira cave painting on rough limestone, flat simple bison painted with red ochre pigment and charcoal outline, blown pigment hand stencils, cracks and mineral stains, primitive art, carved dark wooden frame'),
'paper_money':(.55,.75,'antique engraved paper banknote, oval portrait of an 18th century statesman with white powdered wig, guilloche border ornaments, fine engraved lines, worn folded paper, small wooden stand'),
'knife_coin':(.32,1.15,'ancient chinese bronze knife shaped money, plain worn metal blade with a few raised ancient characters, green patina and corrosion pits, ring handle, no flowers, wooden stand'),
'w5':(.5,.75,'nuclear explosion mushroom cloud with billowing smoke, glowing fire column, burning horizon, ruined broken buildings and rubble in the foreground'),
'diorama_cambrian':(.42,.9,'cambrian sea floor diorama, anomalocaris with stalked compound eyes, segmented swimming lobes and two spiny grasping front arms, trilobites with ribbed segments, tube sponges with pores, pebbles, deep blue water')}
want=sys.argv[1:] or list(R); p=pipe(); T={j[0]:j for j in J}
for n in want:
    st,cs,q=R[n]; t=time.time(); im,b=art(n,T[n][1]); h,w=im.shape[:2]; z=640/max(h,w) if n[0]=='w' else dict(knife_coin=1.8,cave_painting=1.1,paper_money=1.7).get(n,1.3); im=np.clip(cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8); a=enrich(p,im,q,st=st,cs=cs,steps=10,seed=11); a=np.clip(cv2.resize(a.astype(np.float32),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC),0,255).astype(np.uint8); r=enrich(p,a,q,st=.38,cs=.9) if n[0]=='w' else enrich(p,a,q,st=.3,cs=1.)
    cv2.imwrite(OUT+n+'.webp',r[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,97]); json.dump(dict(box=[int(v) for v in b]),open(OUT+n+'.json','w')); print(n,r.shape,round(time.time()-t,1),flush=True)
print('重画完成')
