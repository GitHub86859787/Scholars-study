import bpy,numpy as np,math,sys,time
samples=int(sys.argv[1]);pct=int(sys.argv[2]);out=sys.argv[3]
Z=np.load('Z.npy');h,w=Z.shape
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
yy,xx=np.mgrid[0:h,0:w]
co=np.stack([xx-w/2+.5,h/2-yy-.5,Z*2.6],-1).reshape(-1,3).astype(np.float32)
i=(np.arange((h-1)*w).reshape(h-1,w)[:,:-1]).ravel()
f=np.stack([i,i+w,i+w+1,i+1],1).astype(np.int32)
me=bpy.data.meshes.new('t');me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel())
me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32))
me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
ob=bpy.data.objects.new('t',me);S.collection.objects.link(ob)
mt=bpy.data.materials.new('m');mt.use_nodes=True;N=mt.node_tree.nodes;L=mt.node_tree.links
b=N.get('Principled BSDF') or next(n for n in N if n.type=='BSDF_PRINCIPLED')
b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.15
t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(__import__('os').path.abspath('color.png'));t.extension='EXTEND'
c=N.new('ShaderNodeTexCoord');L.new(c.outputs['Generated'],t.inputs['Vector']);L.new(t.outputs['Color'],b.inputs['Base Color']);me.materials.append(mt)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=w;cam.clip_end=5000
co=bpy.data.objects.new('c',cam);co.location=(0,0,1000);S.collection.objects.link(co);S.camera=co
def sun(e,ang,alt,az,col):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=math.radians(ang);l.color=col
    o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(90-alt),0,math.radians(az));S.collection.objects.link(o)
sun(4.2,9,33,45,(1,.93,.80))   # 西北暖光
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True
bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.78,1,1);bg.inputs[1].default_value=.55
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.cycles.max_bounces=3
S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=pct
S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.filepath=out
t0=time.time();bpy.ops.render.render(write_still=True);print('render s',time.time()-t0)
