"""Shared modelling kit. 1 Blender unit = 10 mm, so a 35 mm slide mount is 5 x 5."""
import bpy, math, os, re, random, sys
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'tex')
LOOKS=['blue-hour','cape-gold','city-amber','coastline','deep-water','dusk-grid','meadow','morning-fog',
 'night-steel','northern','october','quiet-pines','spring-air','tulip-velvet','warm-dust','window-light']
SPECTRUM=['E94B4B','F5A623','F4D03F','39C26F','2C8DEF','9755E5']
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def world(col,strength):
    b=bpy.context.scene.world.node_tree.nodes.get('Background') or bpy.context.scene.world.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=col; b.inputs[1].default_value=strength
def link(o,col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o
def empty(name,loc=(0,0,0),rot=(0,0,0)):
    e=link(bpy.data.objects.new(name,None)); e.location=loc; e.rotation_euler=rot; return e
# ---------- materials
def mat(name,color=(.8,.8,.8,1),rough=.5,metal=0,bump=0,bscale=40,coat=0,emis=None,estr=0,rvar=0,spec=.5,sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=color; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.12; p.inputs['Specular IOR Level'].default_value=spec
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.3,.2,.15)
    if emis: p.inputs['Emission Color'].default_value=emis; p.inputs['Emission Strength'].default_value=estr
    if bump or rvar:
        c=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=6
        l.new(c.outputs['Object'],t.inputs['Vector'])
        if bump:
            b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02
            l.new(t.outputs['Fac'],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
        if rvar:
            t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=.35; t2.inputs['Detail'].default_value=8; l.new(c.outputs['Object'],t2.inputs['Vector'])
            r=n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=max(0,rough-rvar); r.inputs['To Max'].default_value=min(1,rough+rvar)
            l.new(t2.outputs['Fac'],r.inputs[0]); l.new(r.outputs[0],p.inputs['Roughness'])
    return m
def wear(m,under,radius=.12,amount=.5,rough=None,scale=2.2):
    """rubs paint off convex edges, unevenly, down to `under`"""
    n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; g=n.new('ShaderNodeNewGeometry'); b=n.new('ShaderNodeBevel'); b.samples=6; b.inputs[0].default_value=radius
    d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; l.new(b.outputs[0],d.inputs[0]); l.new(g.outputs['True Normal'],d.inputs[1])
    e=n.new('ShaderNodeMapRange'); e.inputs['From Min'].default_value=.995; e.inputs['From Max'].default_value=.86; l.new(d.outputs['Value'],e.inputs[0])
    c=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.72; l.new(c.outputs['Object'],t.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.62-.22*amount; r.inputs['From Max'].default_value=.68-.18*amount; l.new(t.outputs['Fac'],r.inputs[0])
    k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(e.outputs[0],k.inputs[0]); l.new(r.outputs[0],k.inputs[1])
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=under; i=p.inputs['Base Color']
    if i.is_linked: l.new(i.links[0].from_socket,x.inputs[6])
    else: x.inputs[6].default_value=i.default_value
    l.new(k.outputs[0],x.inputs[0]); l.new(x.outputs[2],i)
    return m
def calm_bounce(m,to,gloss=None):
    """the sweep keeps its colour for the lens but bounces a calmer one, so white things stay white and black things stay black"""
    n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; lp=n.new('ShaderNodeLightPath'); own=p.inputs['Base Color'].default_value[:]
    a=n.new('ShaderNodeMix'); a.data_type='RGBA'; a.inputs[6].default_value=to; a.inputs[7].default_value=gloss or to; l.new(lp.outputs['Is Glossy Ray'],a.inputs[0])
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=own; l.new(a.outputs[2],x.inputs[6]); l.new(lp.outputs['Is Camera Ray'],x.inputs[0]); l.new(x.outputs[2],p.inputs['Base Color']); return m
def sweep(color,to,gloss=None,x=260,back=40):
    """one painted sheet, floor into wall"""
    m=calm_bounce(mat('sweep',color,rough=.7,rvar=.08,bump=.05,bscale=14,spec=.2),to,gloss)
    prof=[(-160,0)]+[(back+190*math.sin(math.radians(a)),190-190*math.cos(math.radians(a))) for a in range(0,91,3)]+[(back+190,400)]
    me=bpy.data.meshes.new('cyc'); me.from_pydata([(a,y,z) for y,z in prof for a in (-x,x)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]); o=obj('cyc',me,m); smooth(o,60); return o
def graphite(): return mat('graphite',(.017,.0175,.019,1),rough=.33,rvar=.1,spec=.5,bump=.03,bscale=50)
def leather(name,color,scale=9,strength=.5):
    m=mat(name,color,rough=.55); n=m.node_tree.nodes; l=m.node_tree.links
    c=n.new('ShaderNodeTexCoord'); v=n.new('ShaderNodeTexVoronoi'); v.feature='SMOOTH_F1'; v.inputs['Scale'].default_value=scale
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=.04; b.invert=True
    l.new(c.outputs['Object'],v.inputs['Vector']); l.new(v.outputs['Distance'],b.inputs['Height']); l.new(b.outputs[0],n['Principled BSDF'].inputs['Normal']); return m
def img(path):
    p=os.path.join(TEX,path); return bpy.data.images.load(p,check_existing=True)
def spectrum_mat(name,width,strength,cam_strength=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); r=n.new('ShaderNodeValToRGB'); c=n.new('ShaderNodeTexCoord')
    s=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-width/2; mr.inputs['From Max'].default_value=width/2
    el=r.color_ramp.elements
    while len(el)<6: el.new(.5)
    for i,h in enumerate(SPECTRUM): el[i].position=i/5; el[i].color=lin(h)
    l.new(c.outputs['Object'],s.inputs[0]); l.new(s.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0])
    e.inputs[1].default_value=strength
    if cam_strength is not None:
        lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMapRange'); mx.inputs['To Min'].default_value=strength; mx.inputs['To Max'].default_value=cam_strength
        l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(mx.outputs[0],e.inputs[1])
    return m
# ---------- geometry
def obj(name,me,m=None,parent=None):
    o=link(bpy.data.objects.new(name,me))
    if m: o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def smooth(o,ang=35):
    for p in o.data.polygons: p.use_smooth=True
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(ang))
    except Exception: pass
    o.select_set(False)
def rrect(w,h,r,n=8,cx=0,cy=0):
    pts=[]
    for sx,sy,a in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n); pts.append((cx+sx*(w/2-r)+r*math.cos(t),cy+sy*(h/2-r)+r*math.sin(t)))
    return pts
def squircle(s,n=5.0,k=96):
    out=[]
    for i in range(k):
        t=2*math.pi*i/k; c,sn=math.cos(t),math.sin(t)
        out.append((s/2*math.copysign(abs(c)**(2/n),c),s/2*math.copysign(abs(sn)**(2/n),sn)))
    return out
def plate(name,loops,depth,bevel,m,parent=None,seg=3,loc=(0,0,0),rot=(0,0,0)):
    """filled outline (first loop) with holes (others), extruded along local z, centred."""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    cu.extrude=max(0,depth/2-bevel); cu.bevel_depth=bevel; cu.bevel_resolution=seg; cu.offset=-bevel
    for lp in loops:
        s=cu.splines.new('POLY'); s.points.add(len(lp)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,lp): p.co=(*q,0,1)
    return curve_to_mesh(name,cu,m,parent,loc,rot)
def curve_to_mesh(name,cu,m,parent=None,loc=(0,0,0),rot=(0,0,0),ang=35):
    t=link(bpy.data.objects.new('tmp',cu)); dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t); me.materials.clear()
    o=obj(name,me,m,parent); o.location=loc; o.rotation_euler=rot; smooth(o,ang); return o
def box(name,size,bevel,m,parent=None,loc=(0,0,0),rot=(0,0,0),seg=5):
    x,y,z=[s/2 for s in size]
    v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=obj(name,me,m,parent); o.location=loc; o.rotation_euler=rot
    b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; smooth(o,40); return o
def lathe(name,prof,m,parent=None,loc=(0,0,0),rot=(0,0,0),n=128,knurl=None):
    """prof: list of (r,z). Axis is local z."""
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; rr=r
            if knurl and knurl[0]<=z<=knurl[1]: rr=r+(knurl[2] if (i//knurl[3])%2 else 0)
            v.append((rr*math.cos(a),rr*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):
            k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=obj(name,me,m,parent); o.location=loc; o.rotation_euler=rot; smooth(o,30); return o
def tube(name,pts,r,m,parent=None,res=12):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=res; cu.use_fill_caps=True
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    return curve_to_mesh(name,cu,m,parent,ang=60)
def text(name,body,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),depth=.03,font='/System/Library/Fonts/Helvetica.ttc'):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=depth
    cu.font=bpy.data.fonts.load(font,check_existing=True)      # stops here when a font is missing, instead of printing another one
    return curve_to_mesh(name,cu,m,parent,loc,rot)
def glyph(name,size,depth,bevel,m,parent=None,loc=(0,0,0),rot=(0,0,0)):
    """The Lutaro alpha from the SVG. `size` is the width the full 1024 icon canvas maps to; origin is the icon centre."""
    d=re.search(r' d="([^"]+)"',open(os.path.join(HERE,'alpha-glyph.svg')).read()).group(1)
    def T(x,y):
        x,y=1.389709*x-675.679061,1.389709*y-515.580018
        x,y=147.94+.343699*x,149.38+.343699*y
        return ((x-512)/1024*size,-(y-512)/1024*size)
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.resolution_u=24
    cu.extrude=max(0,depth/2-bevel); cu.bevel_depth=bevel; cu.bevel_resolution=4; cu.offset=-bevel*.6
    for sub in d.split('Z'):
        if not sub.strip(): continue
        cur=None; seg=[]
        for c,a in re.findall(r'([MLC])([^MLCZ]*)',sub):
            v=[float(x) for x in re.findall(r'-?\d+\.?\d*',a)]; P=[(v[i],v[i+1]) for i in range(0,len(v),2)]
            if c=='M': cur=P[0]; start=cur
            elif c=='L':
                for q in P: seg.append((cur,cur,q,q)); cur=q
            else:
                for i in range(0,len(P),3): seg.append((cur,P[i],P[i+1],P[i+2])); cur=P[i+2]
        if math.dist(cur,start)>.01: seg.append((cur,cur,start,start))
        n=len(seg); s=cu.splines.new('BEZIER'); s.bezier_points.add(n-1); s.use_cyclic_u=True
        for i in range(n):
            b=s.bezier_points[i]; b.handle_left_type=b.handle_right_type='FREE'
            b.co=(*T(*seg[i][0]),0); b.handle_right=(*T(*seg[i][1]),0); b.handle_left=(*T(*seg[i-1][2]),0)
    return curve_to_mesh(name,cu,m,parent,loc,rot,ang=40)
def capsule_bar(name,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),depth=None):
    w=.58*size; h=.04*size
    return plate(name,[rrect(w,h,h/2-1e-4,16)],depth or h,h*.3,m,parent,4,loc,rot)
_cache={}
def film_mat(k,glow=0.,trans=0.,project=False,gain=1.0,gloss=.18,body=1.):
    """body: how much room light the film gives back, for scenes where it would wash the picture out"""
    key=(k,glow,trans,project,gain,body)
    if key in _cache: return _cache[key]
    m=bpy.data.materials.new('film-'+k); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeTexImage'); t.image=img(f'film-{k}.jpg')
    uv=n.new('ShaderNodeTexCoord'); l.new(uv.outputs['UV'],t.inputs[0])
    d=n.new('ShaderNodeBsdfDiffuse'); tr=n.new('ShaderNodeBsdfTranslucent'); em=n.new('ShaderNodeEmission'); em.inputs[1].default_value=glow
    g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=gloss; g.inputs['Color'].default_value=(1,1,1,1); fr=n.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45
    for x in (d,tr,em): l.new(t.outputs[0],x.inputs[0])
    if body<1:
        dim=n.new('ShaderNodeVectorMath'); dim.operation='SCALE'; dim.inputs[3].default_value=body; l.new(t.outputs[0],dim.inputs[0])
        for x in (d,tr): l.new(dim.outputs[0],x.inputs[0])
    a=n.new('ShaderNodeMixShader'); a.inputs[0].default_value=trans; l.new(d.outputs[0],a.inputs[1]); l.new(tr.outputs[0],a.inputs[2])
    ad=n.new('ShaderNodeAddShader'); l.new(a.outputs[0],ad.inputs[0]); l.new(em.outputs[0],ad.inputs[1])
    mg=n.new('ShaderNodeMixShader'); l.new(fr.outputs[0],mg.inputs[0]); l.new(ad.outputs[0],mg.inputs[1]); l.new(g.outputs[0],mg.inputs[2]); last=mg
    if project:   # shadow rays see tinted transparency, so the lamp really projects the picture
        lp=n.new('ShaderNodeLightPath'); tp=n.new('ShaderNodeBsdfTransparent'); mul=n.new('ShaderNodeVectorMath'); mul.operation='SCALE'; mul.inputs[3].default_value=gain
        hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.25; gm=n.new('ShaderNodeGamma'); gm.inputs[1].default_value=.78; l.new(t.outputs[0],gm.inputs[0]); l.new(gm.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],mul.inputs[0]); l.new(mul.outputs[0],tp.inputs[0]); mx=n.new('ShaderNodeMixShader')
        l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); l.new(mg.outputs[0],mx.inputs[1]); l.new(tp.outputs[0],mx.inputs[2]); last=mx
    l.new(last.outputs[0],out.inputs[0]); _cache[key]=m; return m
def mount_mat(k,tint=(1,1,1,1),blank=False):
    key=('m',k,tint)
    if key in _cache: return _cache[key]
    m=mat('mount-'+k,rough=.78,bump=.12,bscale=60); n=m.node_tree.nodes; l=m.node_tree.links
    t=n.new('ShaderNodeTexImage'); t.image=img(f'mount-{k}.jpg'); c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value=(.2,.2,.2); mp.inputs['Location'].default_value=(.5,.5,0); l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=tint
    l.new(t.outputs[0],mx.inputs[6]); l.new(mx.outputs[2],n['Principled BSDF'].inputs['Base Color']); _cache[key]=m; return m
_mesh={}; _rnd=random.Random(11)
def warp(o,bow,tw):
    for v in o.data.vertices: x,y,_=v.co; v.co.z+=bow*(x*x-3)+tw*x*y
def slide(k,parent=None,loc=(0,0,0),rot=(0,0,0),tint=(1,1,1,1),thick=.22,flat=False,**film):
    """Mounted slide in local xy, facing +z."""
    e=empty('slide-'+k,loc,rot)
    if parent: e.parent=parent
    r=_rnd; bow,tw=r.uniform(-.013,.013),r.uniform(-.006,.006)   # card never stays flat
    if flat: bow=tw=0
    if thick not in _mesh:
        o=plate('mount',[rrect(5,5,.28),rrect(3.52,2.36,.1,4)],thick,.045,None); _mesh[thick]=o.data; mod=[(x.type) for x in o.modifiers]; bpy.data.objects.remove(o)
        me=bpy.data.meshes.new('film'); G=9; me.from_pydata([(-1.79+3.58*i/(G-1),-1.2+2.4*j/(G-1),0) for j in range(G) for i in range(G)],[],[(j*G+i,j*G+i+1,j*G+G+i+1,j*G+G+i) for j in range(G-1) for i in range(G-1)])
        u=me.uv_layers.new()
        for q in me.loops: a=me.vertices[q.vertex_index].co; u.data[q.index].uv=((a.x+1.79)/3.58,(a.y+1.2)/2.4)
        for q in me.polygons: q.use_smooth=True
        _mesh['film']=me
    o=link(bpy.data.objects.new('mount',_mesh[thick].copy())); o.data.materials.clear(); o.data.materials.append(mount_mat(k,tint)); o.parent=e; warp(o,bow,tw); smooth(o)
    f=link(bpy.data.objects.new('film',_mesh['film'].copy())); f.data.materials.clear(); f.data.materials.append(film_mat(k,**film)); f.parent=e; sag=r.uniform(-.006,.012); warp(f,0 if flat else bow+sag,tw); f.location=(0,0,thick*.12)
    return e
# ---------- light, camera, render
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,size,power,color=(1,1,1),size_y=None,cam=False,spread=180):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.color=color; d.size=size; d.spread=math.radians(spread)
    if size_y: d.shape='RECTANGLE'; d.size_y=size_y
    o=link(bpy.data.objects.new(name,d)); o.location=loc; aim(o,target); o.visible_camera=cam; return o
def only(light,objs):
    """Light linking: this lamp touches only these objects."""
    c=bpy.data.collections.new(light.name+'-link')
    for o in objs: c.objects.link(o)
    light.light_linking.receiver_collection=c; return light
def falloff(light,kind='Linear',strength=1,smooth=0):
    d=light.data; d.use_nodes=True; n=d.node_tree.nodes; e=n.get('Emission'); f=n.new('ShaderNodeLightFalloff'); f.inputs[0].default_value=strength; f.inputs[1].default_value=smooth
    d.node_tree.links.new(f.outputs[kind],e.inputs[1])
def point(name,loc,power,radius,color=(1,1,1)):
    d=bpy.data.lights.new(name,'POINT'); d.energy=power; d.shadow_soft_size=radius; d.color=color; o=link(bpy.data.objects.new(name,d)); o.location=loc; o.visible_camera=False; return o
def sun(name,direction,power,angle,color=(1,1,1)):
    d=bpy.data.lights.new(name,'SUN'); d.energy=power; d.angle=math.radians(angle); d.color=color; o=link(bpy.data.objects.new(name,d)); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens,focus=None,fstop=4,shift=(0,0),roll=0):
    d=bpy.data.cameras.new('cam'); d.lens=lens; d.sensor_width=36; d.sensor_fit='HORIZONTAL'; d.shift_x,d.shift_y=shift; d.clip_end=5000
    o=link(bpy.data.objects.new('cam',d)); o.location=loc; aim(o,target); o.rotation_euler.rotate_axis('Z',math.radians(roll))
    if focus is not None: d.dof.use_dof=True; d.dof.focus_distance=(Vector(focus)-o.location).dot(o.rotation_euler.to_matrix()@Vector((0,0,-1))); d.dof.aperture_fstop=fstop/100   # 1 BU is 10 mm, Blender assumes 1 m
    bpy.context.scene.camera=o; return o
def render(path,w,h,samples=64,view='AgX',look='None',exposure=0,transparent=False,clamp=8,bounces=8):
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.015
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=bounces; c.transparent_max_bounces=24; c.sample_clamp_indirect=clamp; c.caustics_reflective=False; c.blur_glossy=.5
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent; s.render.filepath=path
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; s.render.image_settings.color_depth='16'
    s.view_settings.view_transform=view; s.view_settings.look=look; s.view_settings.exposure=exposure
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED',path,round(time.time()-t,1),'s')
