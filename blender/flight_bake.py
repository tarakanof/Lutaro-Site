"""Everything the page needs to light the flying slides of the hero itself (src/scripts/flight.ts), taken from the scene in hero.py.
usage: python flight_bake.py <out dir> W samples desktop|mobile     W is the width of the whole picture
floor, deck, crate, matte, glow   the receivers without the sun (crate is the box: its front and what stands in it), the deck without reflections, the deck with all four slots lit
mask                       red: floor, green: deck, both: the box, blue: what stands in front of the slide that is still in the box
flat-<slide>               the print on every slide in even light
info.json                  camera, poses, and the light on every slide at some points of the scroll, without the sun and the other slides' shadows"""
import sys, os, json
DEST,W,SPP,view=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
H=round(W*(2100/1755 if view=='mobile' else 3680/5120)); os.makedirs(DEST,exist_ok=True)
sys.argv=[__file__,'none',str(W),str(H),str(SPP),view,'cards']; sys.path.insert(0,__file__.rsplit('/',1)[0])
from hero import *
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
cam=s.camera; KN='Khronos PBR Neutral'; FACE=.11; NAMES=flight.order(view); own={c for e in E.values() for c in e.children}
mesh=[o for o in s.objects if o.type=='MESH']; root=lambda o: root(o.parent) if o.parent else o
lamp=[o for o in s.objects if o.type=='LIGHT']; key=bpy.data.objects['key']; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=W,H
def px(p,w=W,h=H): c=world_to_camera_view(s,cam,Vector(p)); return c.x*w,(1-c.y)*h
def place(p):
    for k,(l,a) in flight.poses(view,p).items(): E[k].location=l; E[k].rotation_euler=tuple(math.radians(v) for v in a)
    bpy.context.view_layer.update()
def shiny(on): 
    for o in mesh+lamp: o.visible_glossy=on
    s.world.cycles_visibility.glossy=on
def window(pts,pad,w,h):
    x=[p[0] for p in pts]; y=[p[1] for p in pts]; b=[max(0,int(min(x)-pad)),max(0,int(min(y)-pad)),min(w,int(max(x)+pad)),min(h,int(max(y)+pad))]
    border((b[0]/w,b[2]/w,1-b[3]/h,1-b[1]/h)); return b
def flatmat(n,c):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
# ---- the receivers. No slides, no lever.
for o in own: o.hide_render=True
for n in ('leverarm','leverknob'): bpy.data.objects[n].hide_render=True
place(0); M=T.matrix_world; info=dict(view=view,size=[W,H],top=flight.TOP,turn=flight.TURN,toaster=list(T.location),sun=list(flight.SUN),lever=dict(zip(('up','down'),([c/n for c,n in zip(px(M@Vector((13.7,-.6,.7+7.9-LEVER*d))),(W,H))] for d in (0,1)))))
m=X.matrix_world; info['front of the box']=[*(m@Vector((0,-.55,IC/2+.05))),*(m.to_3x3()@Vector((1,0,0))),IC/2]; info['pusher']=[list(M@Vector((x,-.6,.7+7.9-LEVER*d))) for x in (14.7,13.6) for d in (0,1)]
info['camera']=dict(lens=cam.data.lens/36,shift=cam.data.shift_y,pos=list(cam.location),rot=[list(r) for r in cam.matrix_world.to_3x3()])
deck=window([px(M@Vector((x,y,z))) for x in (-13.2,13.2) for y in (-4.9,4.9) for z in (flight.TOP-.8,flight.TOP+.3)],W*.004,W,H); info['deck']=[deck[0]/W,deck[1]/H,deck[2]/W,deck[3]/H]
def shade(objs):
    """the sun shines on everything but these, so what they get from it is only what the others throw back"""
    only(key,[o for o in s.objects if o.type=='MESH' and o not in objs])
shiny(False); render(f'{DEST}/matte.png',W,H,SPP,view=KN); shiny(True)
shade([o for o in mesh if root(o)==T]); render(f'{DEST}/deck.png',W,H,SPP,view=KN); inside=[o for o in mesh if root(o)==X and (o.name.startswith(('tab','face','alpha','bar')) or o.parent.name.startswith('slide-'))]
crate=window([px(X.matrix_world@Vector((x,y,z))) for x,y,z in [(x,y,z) for x in (-5.6,5.6) for y in (6,19) for z in (11,13)]+[(x,-.6,z) for x in (-7.4,7.4) for z in (5,14.6)]],0,W,H); info['crate']=[crate[0]/W,crate[1]/H,crate[2]/W,crate[3]/H]; shade(inside); render(f'{DEST}/crate.png',W,H,SPP,view=KN); s.render.use_border=False
for o in mesh: o.visible_camera=o.name=='cyc'
w=1000; h=round(w*H/W); shade([bpy.data.objects['cyc']]); render(f'{DEST}/floor.png',w,h,SPP,view=KN); key.light_linking.receiver_collection=None
for o in mesh: o.visible_camera=True
window([(deck[0],deck[1]),(deck[2],deck[3])],0,W,H); mats=[bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in ('element','warm')]; old=[m.default_value for m in mats]
for o in s.objects:                                                        # the two cold slots glow like the hot ones
    for n,m in (('inner','warm'),('wire','element')):
        if o.name.startswith(n) and o.parent==T: o.data.materials[0]=bpy.data.materials[m]
for m,v in zip(mats,(14,5)): m.default_value=v
render(f'{DEST}/glow.png',W,H,SPP,view=KN); s.render.use_border=False
for m,v in zip(mats,old): m.default_value=v
# ---- light on the slides
for o in own: o.hide_render=False
def painted(k,c):
    """the slide's own two materials with the print replaced by one colour, and no light of its own"""
    out=[]
    for o in E[k].children:
        m=o.data.materials[0].copy(); n=m.node_tree.nodes; l=m.node_tree.links
        for a in list(l):
            if a.from_node.type=='TEX_IMAGE' and a.to_node.type!='MIX': i=a.to_socket; l.remove(a); i.default_value=(c,c,c,1)
        for q in n:
            if q.type=='EMISSION': q.inputs[1].default_value=0
            if q.type=='BSDF_PRINCIPLED':
                i=q.inputs['Base Color']; [l.remove(a) for a in list(i.links)]; i.default_value=(1,1,1,1)
        out.append((o,m))
    return out
PAPERS=[(x*2.12,y*2.0) for y in (1,-1) for x in (-1,1)]; FILM=[(x*1.3,y*.85) for y in (1,-1) for x in (-1,1)]
SEATED=('deep-water','meadow','tulip-velvet',flight.SCENE[view]['last']); KEYS=[i/12 for i in range(13)]; w=1500; h=round(w*H/W); shade(own); light={k:[] for k in NAMES}; real={o:o.data.materials[0] for o in own}
white={k:painted(k,1.) for k in NAMES}; black={k:painted(k,0.) for k in NAMES}
def exr(pts):
    b=window(pts,4,w,h); render(f'{DEST}/tmp.exr',w,h,96,view=KN); im=bpy.data.images.load(f'{DEST}/tmp.exr',check_existing=False); a=np.array(im.pixels[:]).reshape(im.size[1],im.size[0],-1)[::-1,:,:3]; bpy.data.images.remove(im)
    return [a[max(0,int(y-b[1])-1):int(y-b[1])+2,max(0,int(x-b[0])-1):int(x-b[0])+2].reshape(-1,3).mean(0) for x,y in pts]
_render=render
def render(path,w,h,spp,**k):
    if path.endswith('.exr'):
        global first
        if first: _render(path,w,h,spp,**k); first=False
        s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.filepath=path; s.render.resolution_x,s.render.resolution_y=w,h; bpy.ops.render.render(write_still=True)
    else: _render(path,w,h,spp,**k)
first=True
for o in mesh: o.visible_camera=False
for p in KEYS:
    place(p)
    for k in NAMES:
        e=E[k]; low=flight.TOP+.7-e.location.z if k in SEATED else -9      # in a slot, measure above the deck and carry that on downwards
        spots=[(x,max(y,min(low,2.))) for x,y in PAPERS]+[(x,max(y,min(low,.85))) for x,y in FILM]; at=[px(e.matrix_world@Vector((x,y,FACE if i<4 else .03)),w,h) for i,(x,y) in enumerate(spots)]
        for o in e.children: o.visible_camera=True
        row=[]
        for m in (white,black):
            for o,x in m[k]: o.data.materials[0]=x
            v=exr(at)
            for g in (0,4):
                hi,lo,want=spots[g][1],spots[g+2][1],(PAPERS+FILM)[g+2][1]; f=(hi-want)/(hi-lo) if hi-lo>.8 else 0
                for j in (0,1): v[g+2+j]=np.maximum(v[g+j]+(v[g+2+j]-v[g+j])*min(f,1.6),v[g+j]*.3) if f else v[g+j]
            row+=v if m is white else v[4:]
        for o in e.children: o.data.materials[0]=real[o]; o.visible_camera=False
        light[k].append([[round(float(c),4) for c in v] for v in row])
    print('LIGHT',p,flush=True)
[os.remove(f'{DEST}/tmp.{x}') for x in ('exr','png') if os.path.exists(f'{DEST}/tmp.{x}')]; info['light']=light
N=60; info['poses']={k:[] for k in NAMES}
for i in range(N+1):
    for k,(l,a) in flight.poses(view,i/N).items(): info['poses'][k].append([*l,*a])
info['press']=[flight.lever(i/N) for i in range(N+1)]
# ---- slides and tabs that can throw a shadow on the one leaving the box: centre, x axis, y axis, half sizes
place(0); me=E[flight.RISER]; inv=X.matrix_world.inverted(); y0=(inv@me.matrix_world.translation).y; still=[]
for o in s.objects:
    if o.parent!=X or not o.name.startswith(('slide-','tab')): continue
    l=inv@o.matrix_world.translation
    if y0-2.4<l.y<y0-.2: m=o.matrix_world; still.append([*m.translation,*(m.to_3x3()@Vector((1,0,0))),*(m.to_3x3()@Vector((0,1,0))),*((2.55,3.15) if o.name[0]=='t' else (2.5,2.5))])
info['still']=still
# ---- masks
key.light_linking.receiver_collection=None; keep=[(o,[m for m in o.data.materials]) for o in mesh]; K0=flatmat('k',(0,0,0)); R0=flatmat('r',(1,0,0)); G0=flatmat('g',(0,1,0)); Y0=flatmat('y',(1,1,0)); B0_=flatmat('b',(0,0,1))
n=G0.node_tree.nodes; l=G0.node_tree.links; g=n.new('ShaderNodeNewGeometry'); x=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Normal'],x.inputs[0]); r_=n.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value=.9; r_.inputs['From Max'].default_value=.99; l.new(x.outputs[2],r_.inputs[0])
e=[q for q in n if q.type=='EMISSION'][0]; l.new(r_.outputs[0],e.inputs[1])
def paint(f):
    for o in mesh:
        o.data.materials.clear(); o.data.materials.append(f(o)); o.visible_camera=o not in own
        for q in o.data.polygons: q.material_index=0
sheet=box('sheet',(400,400,.01),0,None,me,(0,0,.3)); mesh.append(sheet); sheet.hide_render=True
paint(lambda o: Y0 if o in inside else R0 if o.name=='cyc' else G0 if o.name.startswith(('upper','rim')) else K0); s.render.use_border=False; render(f'{DEST}/mask.png',W,H,16,view='Raw')
sheet.hide_render=False; window([px(me.matrix_world@Vector((x,y,0))) for x in (-3.4,3.4) for y in (-3.4,3.4)],0,W,H)
info['front']=[q/n for q,n in zip(window([px(me.matrix_world@Vector((x,y,0))) for x in (-3.4,3.4) for y in (-3.4,3.4)],0,W,H),(W,H,W,H))]
paint(lambda o: K0 if o.name=='sheet' else B0_); render(f'{DEST}/front.png',W,H,16,view='Raw'); s.render.use_border=False
# ---- the prints, straight on, in an even white light
for o in s.objects: o.hide_render=True
for o,m in keep: 
    if o in own: o.data.materials.clear(); o.data.materials.append(m[0]); o.visible_camera=True
world((1,1,1,1),1); d=bpy.data.cameras.new('flat'); d.type='ORTHO'; d.ortho_scale=5.2; c=link(bpy.data.objects.new('flat',d)); s.camera=c
for k in NAMES:
    e=E[k]; e.location=(0,0,0); e.rotation_euler=(0,0,0); c.location=(0,0,20)
    card=[o for o in e.children if o in own]
    for o in card: o.hide_render=False
    for o in card:
        for q in o.data.materials[0].node_tree.nodes:
            if q.type=='EMISSION': q.inputs[1].default_value=0
    bpy.context.view_layer.update(); render(f'{DEST}/flat-{k}.png',520,520,64,view='Standard')
    for o in card: o.hide_render=True
json.dump(info,open(f'{DEST}/info.json','w'))
print('BAKED')
