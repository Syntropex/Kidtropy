"""Clay in Blender: the shapes, the material with its thumbprints, the light and the camera.
Used by shapes.py. Needs `pip install bpy fonttools`, and skin.png made once by skin.py."""
import bpy, math, sys, random, os
from mathutils import Vector
B=os.path.dirname(os.path.abspath(__file__)); WORK=os.environ.get('CLAY_WORK','/tmp/kidtropy-clay'); OUT=WORK+'/out/'; os.makedirs(OUT,exist_ok=True)
U=100.0
def lin(h):
    h=h.lstrip('#'); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
class S: spp=24
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=S.spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.05
    sc.cycles.max_bounces=5; sc.render.film_transparent=True; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.render.threads_mode='FIXED'; sc.render.threads=2
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=lin('#dfeaf2'); bg.inputs[1].default_value=.62
    def area(loc,size,power,col):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=lin(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
    # sun-like key keeps every piece lit the same wherever it sits
    def sun(d,ang,power,col):
        l=bpy.data.lights.new('s','SUN'); l.angle=ang; l.energy=power; l.color=lin(col)[:3]; o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    sun((.62,.72,-.95),.34,3.1,'#fff1de'); sun((-.9,.55,-.12),.7,.55,'#bcd8ff'); sun((.1,-.9,-.9),.5,.8,'#ffffff')
MATS={}
def mat(hexc,rough=.5,bump=1.0,sss=.12,tile=760):
    k=(hexc,rough,bump,sss,tile)
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputMaterial'); p=n.new('ShaderNodeBsdfPrincipled'); L.new(p.outputs[0],out.inputs[0])
    p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.42; p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.12,.07,.05); p.inputs['Subsurface Scale'].default_value=.5
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); s=U/tile; mp.inputs['Scale'].default_value=(s,s,s); mp.inputs['Location'].default_value=(random.random(),random.random(),random.random()); mp.inputs['Rotation'].default_value=(0,0,0); L.new(tc.outputs['Object'],mp.inputs[0])
    im=n.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(WORK+'/skin.png',check_existing=True); im.image.colorspace_settings.name='Non-Color'; im.projection='BOX'; im.projection_blend=.25; L.new(mp.outputs[0],im.inputs[0])
    b=n.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.16; b.inputs['Strength'].default_value=min(1,.62*bump); L.new(im.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],no.inputs[0])
    r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.86; r.inputs[4].default_value=1.1; L.new(no.outputs[0],r.inputs[0])
    h=n.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=lin(hexc); L.new(r.outputs[0],h.inputs['Value']); L.new(h.outputs[0],p.inputs['Base Color'])
    return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
def tomesh(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=bpy.data.objects.new('p',me); n.matrix_world=o.matrix_world.copy(); link(n); bpy.data.objects.remove(o); return n
# ---- shapes: x right, z up, in page pixels; y toward the back
def ball(x,z,r,y=0,sx=1,sy=1,sz=1,rot=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=(x/U,y/U,z/U),rotation=(0,-rot,0)); o=bpy.context.object; o.scale=(r*sx/U,r*sy/U,r*sz/U); return o
def cap(pts,r,y=0,r2=None,smooth=True,flat=1):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=1/U; c.bevel_resolution=8; c.use_fill_caps=True
    sp=c.splines.new('BEZIER' if smooth else 'POLY'); P=sp.bezier_points if smooth else sp.points; P.add(len(pts)-1); n=len(pts)
    rs=[r+((r2 if r2 is not None else r)-r)*i/max(1,n-1) for i in range(n)] if not isinstance(r,(list,tuple)) else r
    for q,a,rr in zip(P,pts,rs):
        yy=(a[2] if len(a)>2 else y)/U; q.co=(a[0]/U,yy,a[1]/U) if smooth else (a[0]/U,yy,a[1]/U,1); q.radius=rr
        if smooth: q.handle_left_type=q.handle_right_type='AUTO'
    o=link(bpy.data.objects.new('c',c)); bpy.context.view_layer.update(); o=tomesh(o); e=[ball(pts[0][0],pts[0][1],rs[0],(pts[0][2] if len(pts[0])>2 else y)),ball(pts[-1][0],pts[-1][1],rs[-1],(pts[-1][2] if len(pts[-1])>2 else y))]
    return [o]+e
def slab(pts,depth,round_=10,y=0,smooth=True,hole=None):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(.001,(depth/2-round_)/U); c.bevel_depth=round_/U; c.bevel_resolution=6; c.offset=-round_/U*.92
    for k,ps in enumerate([pts]+([hole] if hole else [])):
        sp=c.splines.new('BEZIER' if smooth else 'POLY'); P=sp.bezier_points if smooth else sp.points; P.add(len(ps)-1); sp.use_cyclic_u=True
        for q,a in zip(P,ps):
            q.co=(a[0]/U,a[1]/U,0) if smooth else (a[0]/U,a[1]/U,0,1)
            if smooth: q.handle_left_type=q.handle_right_type='AUTO'
    o=link(bpy.data.objects.new('c',c)); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y/U,0); bpy.context.view_layer.update(); return tomesh(o)
def box(x,z,w,h,depth,r=12,y=0,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x/U,y/U,z/U),rotation=(0,-rot,0)); o=bpy.context.object; o.scale=(w/U,depth/U,h/U); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m=o.modifiers.new('b','BEVEL'); m.width=min(r,w/2-.5,h/2-.5,depth/2-.5)/U; m.segments=7; bpy.context.view_layer.update(); return tomesh(o)
def text(t,size,depth=30,round_=6,y=0,x=0,z=0,fat=0):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=bpy.data.fonts.load(B+'/chango.ttf',check_existing=True); c.size=size/U; c.extrude=(depth/2-round_)/U; c.bevel_depth=round_/U; c.bevel_resolution=5; c.offset=(-round_*.75+fat)/U; c.align_x='CENTER'
    o=link(bpy.data.objects.new('t',c)); o.rotation_euler=(math.pi/2,0,0); o.location=(x/U,y/U,z/U); bpy.context.view_layer.update(); return tomesh(o)
def flat(l):
    r=[]
    for a in l: r+=flat(a) if isinstance(a,(list,tuple)) else [a]
    return r
def clay(objs,color,voxel=2.2,smooth=6,lump=2.6,lscale=70,bump=1,rough=.5,sss=.12,remesh=True,tile=760):
    objs=flat([objs]); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if remesh: m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel/U; m.use_smooth_shade=True
    if smooth: s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    if lump:
        t=bpy.data.textures.new('n','CLOUDS'); t.noise_scale=lscale/U; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=lump*2/U; d.mid_level=.5; d.texture_coords='GLOBAL'
    for f in o.data.polygons: f.use_smooth=True
    o.data.materials.clear(); o.data.materials.append(mat(color,rough,bump,sss,tile)); return o
def shoot(name,x0,z0,w,h,q=2,spp=None,ext='png'):
    sc=bpy.context.scene; cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(w,h)/U; o=link(bpy.data.objects.new('c',cam)); o.location=((x0+w/2)/U,-30,(z0+h/2)/U); o.rotation_euler=(math.pi/2,0,0); cam.clip_end=100; sc.camera=o
    sc.render.resolution_x=round(w*q); sc.render.resolution_y=round(h*q); sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=OUT+name+'.png'
    if spp: sc.cycles.samples=spp
    bpy.ops.render.render(write_still=True); print('shot',name,flush=True)
