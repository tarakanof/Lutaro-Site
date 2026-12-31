"""Last call: somebody put bread in slot 4. The camera is the hero's; the toast has the app's alpha on it.
usage: python toast.py out.png W H samples [all|base|toast]
base has no toast, toast is the slice alone (transparent PNG); the page pops one out of the other."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *; from bpy_extras.object_utils import world_to_camera_view
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); layer=sys.argv[5] if len(sys.argv)>5 else 'all'
s=reset(); world((.9,.92,1,1),.22); swp=sweep(lin('C6260F'),(.30,.11,.08,1),(.16,.12,.115,1))
T=empty('toaster',(0,0,0),(0,0,math.radians(-15))); toaster(T,hot=(3,))
inslot(T,0,'deep-water',4.3,1.5); inslot(T,1,'meadow',3.75,-1); inslot(T,2,'tulip-velvet',4.0,.8)
def loaf(w,h):
    p=[]   # two shoulders and a waist, like every slice ever
    for a in range(-20,181,8): p.append((w*.27+w*.27*math.cos(math.radians(a)) if a<=90 else w*.0+max(w*.27+w*.27*math.cos(math.radians(a)),0),h*.30+h*.2*math.sin(math.radians(a))))
    R=[(w*.46,-h*.5+.35),(w*.46,h*.1),(w*.5,h*.2),(w*.51,h*.32),(w*.46,h*.43),(w*.36,h*.49),(w*.2,h*.5),(0,h*.485)]
    q=[(w*.38,-h*.5)]+R; return q+[(-x,y) for x,y in reversed(q[:-1])]
def spline(pts,k=6):
    n=len(pts); o=[]
    for i in range(n):
        a,b,c,d=[Vector(pts[(i+j)%n]) for j in (-1,0,1,2)]
        for t in [u/k for u in range(k)]: o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3)))
    return o
crust=mat('crust',lin('8A4A17'),rough=.75,bump=.6,bscale=7); 
crumb=mat('crumb',lin('E9B566'),rough=.85); n=crumb.node_tree.nodes; l=crumb.node_tree.links; p=n['Principled BSDF']
co=n.new('ShaderNodeTexCoord'); ti=n.new('ShaderNodeTexImage'); ti.image=img('toast.png'); ti.extension='EXTEND'; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/5.4,1/5.4,1); mp.inputs['Location'].default_value=(.5,.5,0)
l.new(co.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],ti.inputs[0]); l.new(ti.outputs[0],p.inputs['Base Color'])
vo=n.new('ShaderNodeTexNoise'); vo.inputs['Scale'].default_value=5.5; vo.inputs['Detail'].default_value=9; vo.inputs['Roughness'].default_value=.7; bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.75; bu.inputs['Distance'].default_value=.12; l.new(co.outputs['Object'],vo.inputs[0]); l.new(vo.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],p.inputs['Normal'])
UP=4.7; Z=empty('toast',(SX[3],.52,TOP+UP-2.6),(math.pi/2,math.radians(-2),0)); Z.parent=T
o1=spline(loaf(5.15,5.3)); o2=[(x*.925,y*.925) for x,y in o1]
a=plate('crust',[o1],.86,.2,crust,Z,5); b=plate('crumb',[o2],.93,.06,crumb,Z,3)
sun('key',(.62,.8,-1.0),4.1,.7,(1,.94,.85)); area('soft',(-46,-50,46),(-4,0,8),40,9500,(1,.96,.93)); area('strip',(26,-52,30),(8,0,8),9,9000,(1,1,1),size_y=44); area('lensbox',(-26,-46,30),(0,-4,5),12,5000,(1,1,1),size_y=12); area('kick',(34,36,34),(5,0,12),16,8000,(1,.86,.76))
cam=camera((8,-72,44),(1.0,0,10.2),64,focus=(4,-5,12),fstop=32,shift=(-.165,0))
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update()
f=lambda v:'%.4f %.4f'%(lambda c:(c.x,1-c.y))(world_to_camera_view(s,cam,T.matrix_world@Vector(v)))
print('LIP',f((SX[3]-2.7,-.1,TOP+.12)),f((SX[3]+2.7,-.1,TOP+.12)),'AT',f((SX[3],.5,TOP+UP)),'DOWN5',f((SX[3],.5,TOP+UP-5)))
if layer=='base':
    for o in (a,b): o.hide_render=True
if layer=='toast':
    for o in s.objects:
        if o.type=='MESH' and o not in (a,b): o.visible_camera=False
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=layer=='toast')
