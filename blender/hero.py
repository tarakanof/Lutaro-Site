"""Red section, the hero: a camera with four numbered slots, fed like a toaster from a long box of slides.
usage: python hero.py out.png W H samples [desktop|mobile|og]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'desktop'
s=reset(); world((.9,.92,1,1),.22)
# ---- set
sweep(lin('C6260F'),(.30,.11,.08,1),(.16,.12,.115,1))
# ---- the camera that thinks it is a toaster
mob=view=='mobile'
T=empty('toaster',(4.6,-8,0) if mob else (9.5,0,0),(0,0,math.radians(-13)))
bpy.context.view_layer.update()
toaster(T); top=TOP
blk=mat('cordblk',(.014,.012,.012,1),rough=.42,rvar=.1)
tube('cord',[(20.5,4.2,2.2),(25,5.4,1.0),(29,3,.32),(30,-6,.32),(36,-12,.32),(48,-9,.32),(70,-16,.32)],.3,blk)
# ---- slides in the camera
inslot(T,0,'deep-water',4.3,1.5); inslot(T,1,'meadow',3.75,-1); 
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
        else: slide(LOOKS[(i*5+(col>0)*3)%16],X,(col*2.85+r.uniform(-.08,.08),y,9.55+up),(math.radians(90+lean),r.uniform(-.02,.02),0),tint=tints[r.randrange(4)],glow=.3,trans=.1)
        y+=r.uniform(.42,.62); i+=1
# ---- the hop from the box to slot 3
hop=[('october',(-14.6,4.5,17.2),(66,-22,14)),('spring-air',(-10.6,6.5,18.0),(118,18,-20)),('northern',(-7.2,-2,17.6),(86,-18,-6)),
 ('window-light',(-3.2,3.5,20.6),(52,26,22)),('cape-gold',(.6,-2.5,23.4),(84,-9,10)),('night-steel',(5.0,3,26.6),(118,-24,-14)),
 ('coastline',(9.6,-2.5,27.2),(76,11,-8)),('warm-dust',(14.8,2.6,26.6),(58,-20,-22))]
if mob: hop=[('october',(-.6,19,15.6),(66,-22,12)),('spring-air',(2.6,22,18.6),(118,18,-20)),('northern',(5.6,14,20.4),(76,-14,-6)),
 ('cape-gold',(9.6,17,23.6),(70,-9,10)),('night-steel',(12.6,11,22.4),(110,-24,-14)),('coastline',(14.4,6,18.6),(70,11,-8))]
for k,p,ro in hop: slide(k,None,p,tuple(math.radians(a) for a in ro),glow=.3,trans=.2)
p3=T.matrix_basis@Vector((SX[2],.4,top+(5.6 if mob else 5.0))); slide('tulip-velvet',None,p3,(math.radians(93),math.radians(9),math.radians(-13)),glow=.3,trans=.2)
# ---- one hard key, big soft fill
sun('key',(.62,.8,-1.0),4.1,.7,(1,.94,.85))
area('soft',(-46,-50,46),(-4,0,8),40,9500,(1,.96,.93)); area('strip',(26,-52,30),(8,0,8),9,9000,(1,1,1),size_y=44)
area('lensbox',(-26,-46,30),(5,-4,5),12,5000,(1,1,1),size_y=12); area('kick',(34,36,34),(5,0,12),16,8000,(1,.86,.76))
if view=='desktop': camera((-3,-88,53),(-.6,0,11.0),46,focus=(4,-5,10),fstop=32,shift=(0,.158))
elif view=='og': camera((-3,-88,46),(-1.2,0,13.2),47.5,focus=(4,-5,10),fstop=32)
else: camera((-2,-84,62),(2.3,5,10.2),80,focus=(4,-9,10),fstop=40)
R4=os.environ.get('BORDER')
if R4:
    v=[float(x) for x in R4.split(',')]; q=s.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=v
render(out,W,H,SPP,view='Khronos PBR Neutral',look='None',exposure=0)
