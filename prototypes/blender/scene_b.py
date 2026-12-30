"""Direction B, the toaster: a camera with four numbered slots, fed from a long box of slides.
usage: python scene_b.py out.png W H samples [desktop|mobile]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'desktop'
s=reset(); world((.9,.92,1,1),.22)
RED=lin('E8391F'); DEEP=lin('A81F12'); INK=lin('2A0B08'); PAPER=lin('ECEAE3')
def quad(name,pts,m):
    me=bpy.data.meshes.new(name); me.from_pydata(pts,[],[tuple(range(len(pts)))]); return obj(name,me,m)
# ---- set: a painted sweep, one colour everywhere
paint=mat('sweep',lin('C6260F'),rough=.7,rvar=.08,bump=.05,bscale=14,spec=.2)
def calm_bounce(m,to,f=.55):
    # the sweep keeps its colour for the lens, but bounces a calmer one so white things stay white
    n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']; lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'
    mx.inputs[6].default_value=to; mx.inputs[7].default_value=p.inputs['Base Color'].default_value; l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(mx.outputs[2],p.inputs['Base Color'])
calm_bounce(paint,(.30,.11,.08,1))
prof=[(-160,0)]+[(40+190*math.sin(math.radians(a)),190-190*math.cos(math.radians(a))) for a in range(0,91,3)]+[(230,400)]
me=bpy.data.meshes.new('cyc'); v=[(x,y,z) for y,z in prof for x in (-260,260)]
me.from_pydata(v,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]); smooth(obj('cyc',me,paint),60)
# ---- the camera that thinks it is a toaster
mob=view=='mobile'
T=empty('toaster',(4.6,-8,0) if mob else (9.5,0,0),(0,0,math.radians(-13)))
bpy.context.view_layer.update()
BW,BD,BH,B0=26,9.4,13.2,.7
enamel=mat('enamel',lin('C42410'),rough=.34,coat=.5,rvar=.06,bump=.02,bscale=30)
skin=leather('skin',lin('5E0F0A'),7.5,.55)
steel=mat('steel',(.72,.71,.69,1),rough=.2,metal=1,rvar=.07); satin=mat('satin',(.6,.59,.57,1),rough=.38,metal=1,rvar=.08)
blk=mat('blk',(.014,.012,.012,1),rough=.42,rvar=.1); white=mat('white',PAPER,rough=.5)
def rbox(name,w,d,h,r,m,z0,parent=T,x=0,y=0,bev=.35):
    o=plate(name,[rrect(w,d,r,16)],h,bev,m,parent,5,(x,y,z0+h/2)); return o
lower=rbox('lower',BW-.25,BD-.25,8.4,2.6,skin,B0+.9,bev=.1)
foot=rbox('foot',BW-.1,BD-.1,1.3,2.6,satin,B0,bev=.3)
upper=rbox('upper',BW,BD,3.7,2.7,enamel,B0+9.1,bev=.75)
rbox('seam',BW-.35,BD-.35,.4,2.6,blk,B0+9.0,bev=.05)
for x in (-9.6,9.6):
    for y in (-2.6,2.6): lathe('leg',[(0,0),(1.0,0),(1.1,.15),(1.05,.9),(0,.9)],blk,T,(x,y,0),n=48)
top=B0+12.8; SX=[-8.85,-2.95,2.95,8.85]
glowm=mat('element',(.05,.02,.01,1),rough=.6,emis=(1,.5,.1,1),estr=7)
warm=mat('warm',(.3,.1,.02,1),rough=.7,emis=(1,.36,.03,1),estr=2.6)
for i,x in enumerate(SX):
    c=box('cut',(5.45,1.35,9),.18,blk,T,(x,.55,top-3.2)); c.hide_render=True; c.display_type='WIRE'
    for o in (upper,lower):
        b=o.modifiers.new('slot','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
    plate('rim',[rrect(6.05,1.95,.42,8),rrect(5.4,1.3,.2,8)],.16,.05,steel,T,3,(x,.55,top+.04))
    box('inner',(5.4,.04,5.2),.01,warm if i>1 else blk,T,(x,1.14,top-2.75)); box('floor',(5.4,1.3,.1),.01,blk,T,(x,.55,top-6))
    for k in range(3): tube('wire',[(x-2.4,1.1,top-.55-k*.8),(x,1.1,top-.55-k*.8),(x+2.4,1.1,top-.55-k*.8)],.09,glowm,T)
    text('num',str(i+1),2.3,mat('ink',PAPER,rough=.5),T,(x,-BD/2-.0,B0+11.1),(math.pi/2,0,0),depth=.03,font='/System/Library/Fonts/Helvetica.ttc')
# lens
LX,LZ=-3.4,B0+4.9; F=-BD/2
def ring(name,prof,m,**k): return lathe(name,prof,m,T,(LX,F,LZ),(math.pi/2,0,0),n=192,**k)
ring('mount',[(5.0,-.6),(5.0,.25),(4.85,.42),(4.3,.42)],steel)
ring('barrel1',[(4.35,0),(4.35,1.1),(4.25,1.2),(4.1,1.2)],blk)
ring('focus',[(4.1,1.2),(4.42,1.3),(4.42,3.0),(4.1,3.1)],blk,knurl=(1.3,3.0,.1,2))
ring('band',[(4.12,3.1),(4.22,3.15),(4.22,3.45),(4.12,3.5)],enamel)
ring('barrel2',[(4.12,3.5),(4.3,3.62),(4.3,4.9),(4.22,5.02),(3.85,5.02),(3.7,4.85),(3.55,4.0),(3.2,3.7),(2.9,3.6)],blk)
ring('cone',[(3.75,4.7),(2.6,3.4),(2.0,2.2),(1.5,1.6)],blk)
for i in range(40):
    a=2*math.pi*i/40; rr=4.3; ln=.34 if i%5 else .62
    box('sc',(.05,ln,.05),.01,white,T,(LX+rr*math.cos(a),F-4.8+ln/2,LZ+rr*math.sin(a)))
for x in (-11.6,0,11.6): lathe('screw',[(0,.1),(.26,.1),(.32,.04),(.32,0)],steel,T,(x,-BD/2-.02,B0+.65),(math.pi/2,0,0),n=32); box('sl',(.4,.03,.06),.005,blk,T,(x,-BD/2-.13,B0+.65),(0,.5+x,0))
def glass(name,tint,film):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=tint; p.inputs['Roughness'].default_value=.0
    p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.5; p.inputs['Thin Film Thickness'].default_value=film; p.inputs['Thin Film IOR'].default_value=1.35; return m
def dome(name,r,z,sag,m):
    R=(r*r+sag*sag)/(2*sag); pr=[(r*i/24,z+sag-(R-math.sqrt(R*R-(r*i/24)**2))) for i in range(25)]
    return ring(name,pr+[(r,z-.1),(0,z-.1)],m)
dome('front',3.62,4.0,.75,glass('g1',(.9,.95,1,1),420)); dome('mid',2.5,2.7,.5,glass('g2',(1,.85,.95,1),560))
ring('iris',[(2.2,2.1),(.9,2.0),(.85,1.7),(0,1.7)],mat('iris',(.02,.02,.025,1),rough=.25,metal=1))
# browning dial, marked with the spectrum
DX=7.6
def dial(name,prof,m,**k): return lathe(name,prof,m,T,(DX,F,LZ-.2),(math.pi/2,0,0),n=128,**k)
dial('plate',[(0,.12),(2.75,.12),(2.85,.05),(2.85,-.3)],satin); dial('knob',[(0,1.35),(1.5,1.35),(1.62,1.22),(1.62,.12)],enamel,knurl=(.1,1.2,.06,2)); dial('cap',[(0,1.4),(1.2,1.4),(1.25,1.34)],satin)
for i in range(13):
    a=math.radians(210-20*i); c=SPECTRUM[min(5,int(i/13*6))]
    box('tick',(.2,.06,.52 if i%3==0 else .34),.02,mat('t'+str(i),lin(c),rough=.4),T,(DX+2.25*math.cos(a),F-.14,LZ-.2+2.25*math.sin(a)),(0,math.pi/2-a,0))
box('mark',(.16,.08,.85),.03,white,T,(DX+.62*math.cos(math.radians(70)),F-1.42,LZ-.2+.62*math.sin(math.radians(70))),(0,math.radians(20),0))
# finder window, lever
box('leverslot',(.12,.7,6.2),.05,blk,T,(BW/2+.02,-.6,B0+6)); box('leverarm',(1.7,.35,.35),.1,steel,T,(BW/2+.7,-.6,B0+7.9)); box('leverknob',(1.1,2.9,.95),.42,blk,T,(BW/2+1.7,-.6,B0+7.9),seg=8)
lathe('shutter',[(0,1.0),(.75,.98),(.88,.86),(.88,.2),(1.2,.15),(1.25,0)],steel,T,(-11.2,-2.4,top),n=96)
# cord
tube('cord',[(20.5,4.2,2.2),(25,5.4,1.0),(29,3,.32),(30,-6,.32),(36,-12,.32),(48,-9,.32),(70,-16,.32)],.3,blk)
# ---- slides in the camera
def inslot(i,k,up,tilt=0): return slide(k,T,(SX[i],.52,top+up-2.5),(math.pi/2,math.radians(tilt),0),glow=.32,trans=.15)
inslot(0,'deep-water',4.3,1.5); inslot(1,'meadow',3.75,-1); 
# ---- the box: its front is the icon
X=empty('box',(-7.8,23,0) if mob else (-19.5,2.5,0),(0,0,math.radians(20 if mob else 24)))
IC=14.2; card=mat('card',PAPER,rough=.72,bump=.1,bscale=26); inner=mat('inner',lin('D9D5CA'),rough=.8)
ic=empty('iconface',(0,0,IC/2+.05),(math.pi/2,0,0)); ic.parent=X
plate('face',[squircle(IC,5)],1.0,.16,mat('face',lin('F3F1EB'),rough=.42,coat=.25,rvar=.05),ic,5)
glyph('alpha',IC,.5,.07,mat('graphite',(.004,.004,.0045,1),rough=.32,coat=.5,spec=.4),ic,(0,0,.62))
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
if view=='desktop': camera((-3,-88,53),(-.6,0,11.0),46,focus=(4,-5,10),fstop=9,shift=(0,.158))
else: camera((-2,-84,62),(1.9,5,10.2),84,focus=(4,-9,10),fstop=11)
R4=os.environ.get('BORDER')
if R4:
    v=[float(x) for x in R4.split(',')]; q=s.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=v
render(out,W,H,SPP,view='Khronos PBR Neutral',look='None',exposure=0)
