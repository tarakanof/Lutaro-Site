"""Direction A, the lantern: the icon is a lamp, and every slide around it throws its own picture on the floor.
usage: python scene_a.py out.png W H samples [desktop|mobile]"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'desktop'
s=reset(); world((.01,.012,.02,1),.5)
# floor: dark, slightly satin so the pictures land on it and the lamp gets a soft reflection
floor=mat('floor',(.5,.5,.5,1),rough=.55,rvar=.12,bump=.05,bscale=3,spec=.35)
FLOOR=obj('floor',(lambda me:(me.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)]),me)[1])(bpy.data.meshes.new('f')),floor)
metal=mat('gunmetal',(.045,.047,.052,1),rough=.34,metal=1,rvar=.1); brass=mat('brass',(.62,.42,.2,1),rough=.28,metal=1,rvar=.1)
black=mat('black',(.012,.012,.013,1),rough=.4,rvar=.1)
# the ring
order=['warm-dust','night-steel','meadow','blue-hour','tulip-velvet','northern','cape-gold','deep-water','october','coastline','spring-air','city-amber','morning-fog','window-light','quiet-pines','dusk-grid']
N=16; R=5.04/2/math.tan(math.pi/N); GAP=3    # one slide is out on loan
Z=.98; H0=Z+2.5
lathe('deck',[(R-.4,.64),(0,.64)],black,n=128)
lathe('base',[(0,.55),(R-1.2,.55),(R-1.1,.62),(R+.55,.62),(R+.62,.55),(R+.62,.08),(R+.5,0),(0,0)],metal,n=256)
lathe('lip',[(R-.3,.62),(R-.3,.84),(R-.24,.9),(R-.18,.84),(R-.18,.62)],metal,n=256)
lathe('lip2',[(R+.18,.62),(R+.18,.84),(R+.24,.9),(R+.3,.84),(R+.3,.62)],metal,n=256)
lathe('trim',[(R+.62,.42),(R+.68,.40),(R+.68,.30),(R+.62,.28)],brass,n=256)
for i in range(N):
    b=-math.pi/2+2*math.pi*(i-GAP+.5)/N+math.radians(20); box('stile',(.3,.42,5.3),.05,black,loc=((R+.33)*math.cos(b),(R+.33)*math.sin(b),H0),rot=(0,0,b))
    if i in (GAP-1,GAP):
        q=b+(-.045 if i==GAP-1 else .045); box('sill',(.12,1.1,.95),.02,black,loc=((R-.26)*math.cos(q),(R-.26)*math.sin(q),1.0),rot=(0,0,q))
    else: box('sill',(.3,1.6,.9),.04,black,loc=((R+.05)*math.cos(b),(R+.05)*math.sin(b),.95),rot=(0,0,b))
    a=-math.pi/2+2*math.pi*(i-GAP+.0)/N+math.radians(20)
    k=order[i]
    if i==GAP: continue
    e=slide(k,loc=(R*math.cos(a),R*math.sin(a),H0),glow=.32 if math.sin(a)>.1 else .05,trans=.85,project=True,gain=1.25)
    e.rotation_euler=(Matrix.Rotation(a+math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')).to_euler()
# the lamp: post, spectrum bar, alpha
L=14.5; FL=9500; zb=8.4
lathe('post',[(0,.55),(2.2,.55),(2.2,.8),(2.0,.95),(.5,1.05),(.3,1.4),(.3,zb-3.6),(.5,zb-3.4),(.5,zb-3.0),(.42,zb-2.9),(0,zb-2.9)],brass)
yk=empty('yoke',rot=(0,0,math.radians(8)))
for sx in (-1,1): tube('arm',[(0,0,zb-3.2),(sx*1.7,0,zb-2.9),(sx*2.9,0,zb-1.6),(sx*3.0,0,zb-.15)],.13,brass,yk)
bulb=lathe('bulb',[(0,-.46),(.2,-.42),(.38,-.22),(.44,0),(.38,.22),(.2,.42),(0,.46)],mat('bulb',emis=(1,.86,.68,1),estr=30),loc=(0,0,zb-2.35),n=48); bulb.visible_shadow=False
yaw=math.radians(6); tilt=math.radians(62)
e=empty('icon',(0,0,zb),(tilt,0,yaw)); g=empty('g',(0,.335*L,0)); g.parent=e
al=glyph('alpha',L,1.5,.13,mat('graphite',(.02,.019,.018,1),rough=.22,coat=1,rvar=.05),g)
br=capsule_bar('bar',L,spectrum_mat('spec',.58*L,30,4.2),g,(0,-.3354*L,0),depth=.6)
lamp=point('projector',(0,0,zb-2.0),FL,.07,(1,.96,.9)); falloff(lamp,'Linear',1); only(lamp,[FLOOR])
lamp2=point('lamp',(0,0,zb-2.0),9000,.3,(1,.86,.68)); only(lamp2,[o for o in bpy.data.objects if o.type=='MESH' and o is not FLOOR])
for l in (area('rimL',(-30,24,30),(0,0,11),12,95000,(.55,.75,1),size_y=30), area('rimR',(30,8,20),(0,0,11),8,60000,(1,.66,.36),size_y=30), area('top',(0,20,46),(0,0,11),26,30000,(1,.97,.92))):
    only(l,[al])
a0=-math.pi/2+math.radians(20)
loan=slide('blue-hour',loc=(20.6*math.cos(a0),20.6*math.sin(a0),.13),rot=(0,0,math.radians(-14)),glow=.22,trans=0)
outs=[o for o in bpy.data.objects if o.name.startswith(('mount','stile','base','lip','trim','film'))]
only(area('outfill',(-14,-60,30),(0,-R,3),20,7600,(1,.93,.84),size_y=14),outs)
LO=[o for o in bpy.data.objects if o.parent is loan]
only(area('loanlight',(16,-44,34),(20.6*math.cos(a0),20.6*math.sin(a0),0),8,8200,(1,.93,.82)),LO)
if view=='desktop': camera((0,-60,57),(-.6,-3.0,1.5),41,focus=(0,-R,5),fstop=16,roll=-5)
else: camera((0,-62,62),(1.2,-4.6,1.5),64,focus=(0,-R,5),fstop=14,roll=-5)
render(out,W,H,SPP,view='AgX',look='AgX - Punchy',exposure=.25)
