"""Pink section: the eight free profiles as slides on a light box, with a loupe standing next to them. Transparent PNG.
usage: python loupe.py out.png W H samples [mobile] [phone]      mobile: two by four, for phones
phone is the iPhone that lies on the same table, parallel to the light box, with the shadows of both but not the box itself, on a larger picture
(EXT). It also writes out-obj.png, the same without shadows, and out.json: where the picture and the screen of the phone are. loupe_pack.py puts both together.
The photos on the slides come from outside the repo, see textures.py."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); M='mobile' in sys.argv[5:]; PHONE='phone' in sys.argv[5:]
s=reset(); world((1,.92,.94,1),.55)
T=empty('T',(0,0,0),(0,0,math.radians(-5 if M else -9)))
shell=wear(mat('shell',lin('D93A6C'),rough=.36,coat=.35,rvar=.08,bump=.02,bscale=30),lin('F2C3CF'),.6,.4); blk=mat('blk',(.016,.014,.016,1),rough=.42,rvar=.1); steel=mat('steel',(.78,.76,.76,1),rough=.2,metal=1,rvar=.07); white=mat('w',lin('F3F1EB'),rough=.5)
opal=mat('opal',(.95,.96,1,1),rough=.35,emis=(1,.99,.97,1),estr=.7)
LX,LY=(2.8,10.8) if M else (10.85,-.6); LS=.74; LR=3.03*LS      # where the loupe stands, its size, the radius of its foot
BW,BD=(14.4,30.9) if M else (30.2,14.9)      # the case; the glass is 2.8 smaller each way
plate('box',[rrect(BW,BD,2.2,16)],3.0,.6,shell,T,6,(0,0,-1.6)); plate('foot',[rrect(BW-.6,BD-.6,2,16)],.6,.1,blk,T,2,(0,0,-3.3))
plate('rim',[rrect(BW-2.2,BD-2.2,1.2,12),rrect(BW-2.8,BD-2.8,1.0,12)],.2,.07,steel,T,3,(0,0,.0)); plate('opal',[rrect(BW-2.8,BD-2.8,1.0,12)],.2,.02,opal,T,2,(0,0,-.03))
# contact shadows: the glass gets darker right next to what lies or stands on it, or things would seem to float over the light
t=opal.node_tree; N_=t.nodes.new; link_=t.links.new
def node(kind,op=None,**v):
    n=N_('ShaderNode'+kind)
    if op: n.operation=op
    for k,x in v.items(): n.inputs[int(k[1:])].default_value=x
    return n
def fall(src,a,b,lo,hi=1):
    n=N_('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'
    for i,v in zip(('From Min','From Max','To Min','To Max'),(a,b,lo,hi)): n.inputs[i].default_value=v
    link_(src,n.inputs['Value']); return n.outputs[0]
ao=N_('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=1.5; ao.samples=16; at=node('VectorMath','DISTANCE',_1=(LX+.1,LY+.12,.1)); link_(N_('ShaderNodeTexCoord').outputs['Object'],at.inputs[0])
far=fall(at.outputs['Value'],LR-.1,LR+1.5,.3); out_=node('Math','LESS_THAN',_1=LR-.12); link_(at.outputs['Value'],out_.inputs[0]); foot=node('Math','MAXIMUM'); link_(far,foot.inputs[0]); link_(out_.outputs[0],foot.inputs[1])
dark=node('Math','MULTIPLY'); link_(fall(ao.outputs['AO'],.4,.97,.35),dark.inputs[0]); link_(foot.outputs[0],dark.inputs[1])
em=node('Math','MULTIPLY',_1=.7); link_(dark.outputs[0],em.inputs[0]); co=node('VectorMath','SCALE',_0=(.95,.96,1)); link_(dark.outputs[0],co.inputs['Scale'])
bs=t.nodes['Principled BSDF']; link_(em.outputs[0],bs.inputs['Emission Strength']); link_(co.outputs[0],bs.inputs['Base Color'])
lathe('sw',[(0,.5),(.5,.48),(.6,.38),(.6,0)],steel,T,(BW/2-2.8,-BD/2-.05,-1.5),(math.pi/2,0,0),n=48)
def lay(k,x,y,a,z=.2): return slide(k,T,(x,y,z),(0,0,math.radians(a)),glow=.8,trans=.1,body=.17)      # so the film windows come out as bright as the photos
N=('cinestill-50d','fuji-400h','kodak-ektar-100','kodak-gold','kodak-portra-800','senova-light','the-ev-pro-plus','vektro-100')
if M: P=[(-2.8,5.45),(2.75,5.2),(-2.7,.05),(2.85,-.2),(-2.85,-5.4),(2.7,-5.6),(-2.7,-10.85),(2.8,-11.0)]
else: P=[(-10.4,2.95),(-5.1,2.85),(.25,3.0),(5.6,2.9),(-10.55,-2.8),(-5.2,-2.75),(.2,-2.9),(5.5,-2.8)]
for k,(x,y),a in zip(N,P,(2.2,-1.6,1.1,-2.4,-1.4,1.9,-2.1,2.6)): lay(k,x,y,a)
# the loupe stands flat on free glass with nothing behind it, so it covers no slide
L=empty('loupe',(LX,LY,.075),(0,0,0)); L.parent=T; L.scale=(LS,LS,.6)
def ring(n,prof,m,**k): return lathe(n,prof,m,L,(0,0,0),(0,0,0),n=160,**k)
g=bpy.data.materials.new('skirt'); g.use_nodes=True; p=g.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=.04; p.inputs['IOR'].default_value=1.25; p.inputs['Base Color'].default_value=(.93,.95,.98,1)
ring('skirt',[(2.75,0),(2.95,0),(2.72,2.5),(2.52,2.5),(2.75,0)],g)
ring('base',[(2.7,0),(3.0,0),(3.03,.05),(3.03,.24),(2.96,.3),(2.7,.3),(2.7,0)],blk)
ring('barrel',[(2.4,2.4),(2.9,2.4),(3.0,2.5),(3.0,3.1),(2.9,3.2),(3.15,3.3),(3.15,5.0),(3.0,5.15),(2.55,5.15),(2.4,4.7),(2.35,2.4)],blk,knurl=(3.25,5.05,.09,2)); ring('band',[(2.98,2.62),(3.06,2.66),(3.06,2.94),(2.98,2.98)],shell)
gl=bpy.data.materials.new('gl'); gl.use_nodes=True; p=gl.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=0; p.inputs['IOR'].default_value=1.5; p.inputs['Thin Film Thickness'].default_value=430; p.inputs['Thin Film IOR'].default_value=1.35
R=9.0; r0=2.42; cap=[(r0*i/28,4.55-(R-math.sqrt(R*R-(r0*i/28)**2))) for i in range(29)]; R2=9.0
ring('lens',cap+[(r0*(28-i)/28,3.5+(R2-math.sqrt(R2*R2-(r0*(28-i)/28)**2))) for i in range(29)],gl)
sun('key',(.55,.7,-1),2.6,1.2,(1,.96,.93)); area('soft',(-26,-34,40),(0,0,0),30,6000,(1,1,1)); area('rim',(30,26,20),(0,0,0),12,5000,(1,.85,.9))
if M: camera((-3,-30,66),(-.6,-2.2,.2),146,roll=4)
else: camera((-7,-28,62),(-.45,0,.2),76,roll=8)
if PHONE:
    import json; from iphone import *; from bpy_extras.object_utils import world_to_camera_view
    EXT,mm,at,turn=((-.02,-.94,1.02,1.08),.2,(0,34),-7) if M else ((-.85,-.4,1.08,1.7),.195,(-26,-1),-9)      # the picture, in widths and heights of the box's; units to a millimeter; where and how the phone lies
    floor=-3.4; cam=s.camera; e=empty('phone',(*at,floor),(0,0,math.radians(turn))); ph=empty('mm'); ph.scale=(mm,mm,mm*.7); ph.parent=e; before=set(s.objects); iphone(ph); parts=set(s.objects)-before
    g=plate('table',[rrect(400,400,1)],.1,.01,mat('table',lin('FFA1BF'),rough=.9,spec=.1),None,1,(0,0,floor-.06)); g.is_shadow_catcher=True
    for o in s.objects:
        if o.type=='MESH' and o not in parts and o!=g: o.visible_camera=False
    x0,y0,x1,y1=EXT; W0,H0=W,H; W,H=round((x1-x0)*W0),round((y1-y0)*H0); d=cam.data; d.shift_x,d.shift_y=(((x0+x1)/2-.5+d.shift_x)*W0/W,(-((y0+y1)/2-.5)*H0+d.shift_y*W0)/W); d.lens*=W0/W; d.dof.use_dof=False
    s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update(); v=lambda p:(lambda c:[c.x,1-c.y])(world_to_camera_view(s,cam,Vector(p)))
    json.dump(dict(size=[W,H],ext=EXT,screen=[v(ph.matrix_world@Vector((i*SW/2,j*SH/2,THICK))) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))]),open(out.replace('.png','.json'),'w'))
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=8 if PHONE else 14)
if PHONE: g.hide_render=True; render(out[:-4]+'-obj.png',W,H,16,view='Khronos PBR Neutral',transparent=True,bounces=1)
