"""Contact sheet of small objects for the "there's more" list, 4 x 2 on transparency; build_images.py cuts it up.
usage: python objects.py out.png W H samples     (W:H = 2:1)"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from mathutils import noise as mn
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
s=reset(); world((.95,.97,1,1),.45)
G=12.0; cells=[((i-1.5)*G,0,(.5-j)*G) for j in range(2) for i in range(4)]
steel=mat('steel',(.78,.78,.79,1),rough=.18,metal=1,rvar=.07); blk=mat('blk',(.016,.016,.018,1),rough=.4,rvar=.1); gold=mat('gold',(.86,.6,.2,1),rough=.24,metal=1,rvar=.06); white=mat('white',lin('F3F1EB'),rough=.45,rvar=.08); wood=mat('wood',lin('8A5326'),rough=.45,rvar=.1,bump=.1,bscale=9)
def cell(i,rz,rx=0): e=empty('c%d'%i,cells[i],(math.radians(rx),0,math.radians(rz))); return e
def en(name,h,**k): return mat(name,lin(h),rough=k.pop('rough',.32),coat=.45,rvar=.07,**k)
# 0 cloud
c=cell(0,-12); mb=bpy.data.metaballs.new('cl'); mb.resolution=.12; mb.render_resolution=.12; o=link(bpy.data.objects.new('cl',mb))
for x,y,z,r in ((-2.9,0,-.9,2.5),(-.9,.1,1.0,3.3),(1.7,0,.3,2.9),(3.3,0,-.9,2.4),(-1.2,-.2,-1.1,2.7),(1.2,-.2,-1.1,2.7),(0,-.5,-.6,2.6)): e=mb.elements.new(); e.co=(x,y,z); e.radius=r
bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
for v in me.vertices: v.co.z=max(v.co.z,-2.3+.12*max(0,-2.3-v.co.z)) if v.co.z<-2.3 else v.co.z
q=obj('cloud',me,en('sky','5CC0FF',rough=.38),c); smooth(q,60)
# 1 a chest of three drawers, the middle one open, with slides in it
c=cell(1,-30,4); gr=en('chest','2FA36B',rough=.4); gd=en('chestd','23865A',rough=.45); box('chest',(6.6,6.0,7.4),.4,gr,c,(0,.4,-.1),seg=8)
for x in (-2.5,2.5):
    for y in (-1.8,2.6): lathe('foot',[(0,0),(.4,0),(.45,.5),(0,.5)],blk,c,(x,y,-4.25),n=32)
def front(z,y): plate('dr',[rrect(5.9,2.0,.25)],.35,.1,gd if y<-3.2 else gr,c,3,(0,y,z),(math.pi/2,0,0)); plate('card',[rrect(2.1,.85,.1)],.06,.02,white,c,2,(-.0,y-.2,z+.35),(math.pi/2,0,0)); plate('hold',[rrect(2.4,1.1,.12),rrect(2.0,.75,.08)],.1,.03,gold,c,2,(0,y-.22,z+.35),(math.pi/2,0,0)); box('pull',(1.7,.45,.28),.12,gold,c,(0,y-.38,z-.5))
front(2.25,-2.65); front(-2.45,-2.65); front(-.1,-6.0)
for x in (-1,1): box('side',(.2,3.6,1.3),.05,gd,c,(x*2.7,-4.2,-.25))
box('bottom',(5.4,3.6,.15),.03,gd,c,(0,-4.2,-.85))
for i,k in enumerate(('coastline','cape-gold','blue-hour','october')): slide(k,c,(.1*(-1)**i,-5.2+i*.6,1.05),(math.pi/2-.16,0,0),glow=.35).scale=(.74,)*3
# 2 armchair
c=cell(2,-28); vel=mat('velvet',lin('E23F7A'),rough=.8,bump=.08,bscale=22,spec=.2); m=vel.node_tree.nodes['Principled BSDF']; m.inputs['Sheen Weight'].default_value=.6
for x in (-3.0,3.0): box('arm',(1.7,5.4,3.6),.75,vel,c,(x,0,-1.2),seg=10)
box('seat',(4.6,5.2,1.7),.55,vel,c,(0,-.25,-1.5),seg=10); box('cush',(4.4,4.6,1.25),.5,vel,c,(0,-.45,-.35),seg=10); box('backr',(6.3,1.9,6.4),.85,vel,c,(0,2.2,.6),(math.radians(-8),0,0),seg=10)
for x in (-2.9,2.9):
    for y in (-1.9,2.1): lathe('leg',[(0,0),(.22,0),(.38,1.3),(0,1.3)],wood,c,(x,y,-4.1),n=32)
pil=box('pillow',(2.7,.9,2.7),.42,en('pil','F7C62F',rough=.7),c,(-.5,.55,1.35),(math.radians(-16),math.radians(12),0),seg=10)
# 3 padlock
c=cell(3,20,-4); br=mat('brass',(.83,.56,.2,1),rough=.22,metal=1,rvar=.09); plate('body',[rrect(5.8,5.0,1.0,14)],2.3,.4,br,c,6,(0,0,-1.6),(math.pi/2,0,0)); wear(br,(.45,.28,.09,1),.4,.4)
tube('sh',[(-1.85,0,.4),(-1.85,0,1.9),(-1.3,0,3.35),(0,0,3.95),(1.3,0,3.35),(1.85,0,1.9),(1.85,0,.4)],.48,steel,c); lathe('esc',[(0,.16),(1.05,.16),(1.15,.05),(1.15,0)],steel,c,(0,-1.15,-1.5),(math.pi/2,0,0),n=64)
lathe('kh',[(0,.03),(.34,.03),(.34,0)],blk,c,(0,-1.32,-1.25),(math.pi/2,0,0),n=40); box('kh2',(.3,.05,1.0),.05,blk,c,(0,-1.33,-1.75))
# 4 memory card
c=cell(4,-20,-6); cb=en('card','2B2F3A',rough=.45); plate('sd',[[(-2.7,-3.7),(2.7,-3.7),(2.7,3.7),(-1.3,3.7),(-2.7,2.3)]],.62,.12,cb,c,4,(0,0,0),(math.pi/2,0,0)); plate('lab',[rrect(4.6,4.5,.25)],.05,.02,en('lab','F7C62F',rough=.5),c,2,(0,-.32,-.75),(math.pi/2,0,0))
D='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'; text('t','5',5.4,blk,c,(0,-.36,-1.45),(math.pi/2,0,0),depth=.01,font=D)
for i in range(4): plate('rib',[rrect(.42,1.0,.1)],.06,.02,blk,c,2,(-.5+i*.8,-.32,2.75),(math.pi/2,0,0))
box('lock',(.28,.5,.9),.08,white,c,(-2.7,0,1.0))
# 5 magnifier
c=cell(5,14,0); c.rotation_euler=(math.radians(-4),math.radians(38),math.radians(14)); gn=en('green','1FA85A')
o=lathe('rim',[(2.75,-.35),(3.15,-.4),(3.3,-.2),(3.3,.2),(3.15,.4),(2.75,.35),(2.75,-.35)],steel,c,(0,0,1.3),(math.pi/2,0,0),n=128)
gl=bpy.data.materials.new('gl'); gl.use_nodes=True; p=gl.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=.75; p.inputs['Roughness'].default_value=.02; p.inputs['IOR'].default_value=1.45; p.inputs['Base Color'].default_value=(.75,.93,1,1); lathe('gl',[(0,.3)]+[(2.76*i/12,.3-.24*(i/12)**2) for i in range(1,13)]+[(2.76,-.06),(0,-.2)],gl,c,(0,0,1.3),(math.pi/2,0,0),n=96)
lathe('neck',[(.42,0),(.5,.1),(.5,.8),(.42,.9)],steel,c,(0,0,-2.85),n=48); lathe('hand',[(0,0),(.5,.02),(.78,.35),(.82,1.2),(.62,3.3),(.58,3.5),(0,3.5)],gn,c,(0,0,-6.2),n=64)
# 6 paint tins, one for each colour depth
c=cell(6,18)
for i,(h,x,y,z) in enumerate((('E5342B',-2.7,.6,-3.2),('F6C824',0,-1.5,-3.2),('1FA85A',2.8,.3,-3.2),('20B7D8',-1.3,.0,-.3),('D8388F',1.5,.0,-.3),('2B5FE0',.1,-.1,2.6))):
    lathe('tin',[(1.35,0),(1.42,.06),(1.42,2.6),(1.3,2.72),(1.28,2.5)],steel,c,(x,y,z),n=80); lathe('band',[(1.435,.45),(1.45,.47),(1.45,2.1),(1.435,2.12)],en('b'+h,h,rough=.5),c,(x,y,z),n=80); lathe('paint',[(0,2.5),(.6,2.52),(1.3,2.5)],en('p'+h,h,rough=.08),c,(x,y,z),n=80)
# 7 letterbox, flag up
c=cell(7,-32); tl=en('teal','1E63E0'); arch=[(-1.9,-1.9),(1.9,-1.9)]+[(1.9*math.cos(math.radians(a)),.4+1.9*math.sin(math.radians(a))) for a in range(0,181,8)]
plate('mb',[arch],7.0,.18,tl,c,4,(0,0,1.0),(math.pi/2,0,0)); plate('door',[[(x*.88,y*.88) for x,y in arch]],.25,.1,en('door','F3F1EB'),c,3,(0,-3.55,1.0),(math.pi/2,0,0)); lathe('kn',[(0,.45),(.22,.42),(.28,.3),(.1,.15),(.1,0)],gold,c,(0,-3.65,2.2),(math.pi/2,0,0),n=32)
fl=en('flag','E5342B'); box('fa',(.18,.4,2.9),.06,fl,c,(2.02,-1.2,2.5)); box('fb',(.18,1.6,1.1),.08,fl,c,(2.02,-.6,3.5)); box('post',(.9,.9,4.2),.12,wood,c,(0,0,-2.9))
sun('key',(.6,.75,-1.0),3.6,1.6,(1,.96,.9)); area('soft',(-40,-60,40),(0,0,0),44,14000,(1,1,1)); area('strip',(44,-40,20),(0,0,0),14,9000,(.9,.95,1),size_y=50); area('back',(0,50,40),(0,0,0),50,12000,(1,1,1))
camera((0,-170,52),(0,0,0),127,shift=(0,0))
cd=s.camera.data; cd.type='ORTHO'; cd.ortho_scale=G*4*1.02
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True)
