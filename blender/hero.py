"""Red section, the hero: a camera with four numbered slots, fed like a toaster from a long box of slides.
usage: python hero.py out.png W H samples [desktop|mobile|og] [progress|base|glow|lever]
progress is a number from 0 to 1: the whole picture at that point of the scroll (flight.py), 0 when left out.
The page animates layers instead: base has no flying or seated slides and no lever, glow is base with all four slots lit,
lever is the lever alone, cards renders nothing. flight_layers.py adds the slides."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *; import flight
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'desktop'
layer=sys.argv[6] if len(sys.argv)>6 else '0'; at=0. if layer in ('base','glow','lever','cards') else float(layer); FV='mobile' if view=='mobile' else 'desktop'
s=reset(); world((.9,.92,1,1),.22)
# ---- set
sweep(lin('C6260F'),(.30,.11,.08,1),(.16,.12,.115,1))
# ---- the camera that thinks it is a toaster
mob=view=='mobile'
T=empty('toaster',(4.6,-8,0) if mob else (9.5,0,0),(0,0,math.radians(-13)))
bpy.context.view_layer.update()
toaster(T,flight.lever(at),(0,1,2,3) if layer=='glow' or at>.86 else (2,3))
blk=mat('cordblk',(.014,.012,.012,1),rough=.42,rvar=.1)
tube('cord',[(20.5,4.2,2.2),(25,5.4,1.0),(29,3,.32),(30,-6,.32),(36,-12,.32),(48,-9,.32),(70,-16,.32)],.3,blk)
# ---- slides in the camera; flight.py says where they are, here and below
E={}; pose=flight.poses(FV,at); bare=layer in ('base','glow','lever')
def fly(k,**film):                                          # flat, or the page could not move them as flat pictures
    p,a=pose[k]; e=slide(k,None,p,tuple(math.radians(v) for v in a),flat=True,**film); E[k]=e
    for o in e.children: o.hide_render=bare
fly('deep-water',glow=.32,trans=.15); fly('meadow',glow=.32,trans=.15)
# ---- the box: its front is the icon
X=empty('box',(-7.8,23,0) if mob else (-19.5,2.5,0),(0,0,math.radians(20 if mob else 24)))
IC=14.2; card=wear(mat('card',PAPER,rough=.72,bump=.1,bscale=26),lin('A3967D'),.5,1.0,scale=1.3); inner=mat('inner',lin('D9D5CA'),rough=.8)
ic=empty('iconface',(0,0,IC/2+.05),(math.pi/2,0,0)); ic.parent=X
plate('face',[squircle(IC,5)],1.0,.16,mat('face',lin('F3F1EB'),rough=.42,coat=.25,rvar=.09,bump=.03,bscale=30),ic,5)
glyph('alpha',IC,.5,.07,graphite(),ic,(0,0,.62))
capsule_bar('bar',IC,spectrum_mat('spec',.58*IC,2.2,1.05),ic,(0,-.3354*IC,.6),depth=.4)
LEN=26 if mob else 44; box('plinth',(8,LEN-3,1.3),.1,blk,X,(0,LEN/2,.65)); w=11.0
for sx in (-1,1): box('side',(.4,LEN,9.7),.12,card,X,(sx*w/2,LEN/2+.3,5.95))
box('back',(w,.4,9.7),.08,card,X,(0,LEN+.2,5.95)); box('base',(w,LEN,.3),.05,inner,X,(0,LEN/2,1.3)); box('mid',(.2,LEN,9.6),.03,inner,X,(0,LEN/2+.3,5))
r=random.Random(4); tints=[(1,1,1,1),(.97,.95,.9,1),(.88,.9,.92,1),(1,1,1,1)]
tabs=['F5A623','39C26F','2C8DEF','F4D03F','9755E5','F3F1EB']
for col in (-1,1):
    y=1.5; i=0
    while y<LEN-1:
        lean=r.uniform(-9,-3); up=2.7 if (i in (6,17,29) and col<0) or (i in (11,24) and col>0) else r.choice([0,0,.1,.25,.5])
        if i%9==7:
            t=plate('tab',[rrect(5.1,6.3,.3)],.08,.02,mat('tab'+str(i)+str(col),lin(tabs[(i//9+(col>0)*2)%6]),rough=.7),X,2,(col*2.85,y,9.9),(math.radians(90+lean),0,0))
        elif i==11 and col>0: PROUD=(col*2.85,y,9.55+up,lean); r.uniform(-.08,.08); r.uniform(-.02,.02); r.randrange(4); fly(flight.RISER,glow=.3,trans=.1)
        else: slide(LOOKS[(i*5+(col>0)*3)%16],X,(col*2.85+r.uniform(-.08,.08),y,9.55+up),(math.radians(90+lean),r.uniform(-.02,.02),0),tint=tints[r.randrange(4)],glow=.3,trans=.1)
        y+=r.uniform(.42,.62); i+=1
print('PROUD',view,PROUD)
# ---- the hop from the box to the slots
for k,_,_ in flight.SCENE[FV]['hop']: fly(k,glow=.3,trans=.2)
fly('tulip-velvet',glow=.3,trans=.2)
# ---- one hard key, big soft fill
sun('key',flight.SUN,4.1,.7,(1,.94,.85))
area('soft',(-46,-50,46),(-4,0,8),40,9500,(1,.96,.93)); area('strip',(26,-52,30),(8,0,8),9,9000,(1,1,1),size_y=44)
area('lensbox',(-26,-46,30),(5,-4,5),12,5000,(1,1,1),size_y=12); area('kick',(34,36,34),(5,0,12),16,8000,(1,.86,.76))
if view=='desktop': camera((-3,-88,53),(-.6,0,11.0),46,focus=(4,-5,10),fstop=32,shift=(0,.158))
elif view=='og': camera((-3,-88,46),(-1.2,0,13.2),47.5,focus=(4,-5,10),fstop=32)
else: camera((-2,-84,62),(2.3,5,10.2),80,focus=(4,-9,10),fstop=40)
if bare or at>.86:
    for o in s.objects:
        if o.name in ('leverarm','leverknob'): o.hide_render=layer in ('base','glow')
    if layer!='base':                                      # pushed down, the elements burn brighter
        for n,v in (('element',14),('warm',5)): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
if layer=='lever':
    for o in s.objects:
        if o.type=='MESH' and o.name not in ('leverarm','leverknob'): o.is_holdout=o.name!='cyc'; o.visible_camera=o.name!='cyc'
R4=os.environ.get('BORDER')
def border(v): q=s.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=v
if R4: border([float(x) for x in R4.split(',')])
if layer!='cards': render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=layer=='lever')
