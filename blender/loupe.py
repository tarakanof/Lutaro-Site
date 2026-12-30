"""Pink section: a loupe on a small light box, reading slides. Transparent PNG.
usage: python loupe.py out.png W H samples"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
s=reset(); world((1,.92,.94,1),.55)
T=empty('T',(0,0,0),(0,0,math.radians(-16)))
shell=wear(mat('shell',lin('D93A6C'),rough=.36,coat=.35,rvar=.08,bump=.02,bscale=30),lin('F2C3CF'),.6,.4); blk=mat('blk',(.016,.014,.016,1),rough=.42,rvar=.1); steel=mat('steel',(.78,.76,.76,1),rough=.2,metal=1,rvar=.07); white=mat('w',lin('F3F1EB'),rough=.5)
opal=mat('opal',(.95,.96,1,1),rough=.35,emis=(1,.99,.97,1),estr=.7)
plate('box',[rrect(22,16,2.2,16)],3.0,.6,shell,T,6,(0,0,-1.6)); plate('foot',[rrect(21.4,15.4,2,16)],.6,.1,blk,T,2,(0,0,-3.3))
plate('rim',[rrect(19.4,13.4,1.2,12),rrect(18.8,12.8,1.0,12)],.2,.07,steel,T,3,(0,0,.0)); plate('opal',[rrect(18.8,12.8,1.0,12)],.2,.02,opal,T,2,(0,0,-.03))
for x in (8.2,): lathe('sw',[(0,.5),(.5,.48),(.6,.38),(.6,0)],steel,T,(x,-8.05,-1.5),(math.pi/2,0,0),n=48)
def lay(k,x,y,a,z=.2): return slide(k,T,(x,y,z),(0,0,math.radians(a)),glow=.95,trans=.1)
lay('morning-fog',-5.8,3.0,5); lay('city-amber',-.1,3.3,-3); lay('tulip-velvet',5.9,3.0,4); lay('cape-gold',-5.6,-3.0,-4); lay('northern',.4,-2.7,2); lay('blue-hour',6.3,-3.3,-7)
# the loupe, standing on Northern
LX,LY=.4,-2.7
def ring(n,prof,m,**k): return lathe(n,prof,m,T,(LX,LY,.32),(0,0,0),n=160,**k)
g=bpy.data.materials.new('skirt'); g.use_nodes=True; p=g.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=.04; p.inputs['IOR'].default_value=1.12; p.inputs['Base Color'].default_value=(.97,.98,1,1)
ring('skirt',[(2.75,0),(2.95,0),(2.72,2.5),(2.52,2.5),(2.75,0)],g)
ring('barrel',[(2.4,2.4),(2.9,2.4),(3.0,2.5),(3.0,3.1),(2.9,3.2),(3.15,3.3),(3.15,5.0),(3.0,5.15),(2.55,5.15),(2.4,4.7),(2.35,2.4)],blk,knurl=(3.25,5.05,.09,2)); ring('band',[(2.98,2.62),(3.06,2.66),(3.06,2.94),(2.98,2.98)],shell)
gl=bpy.data.materials.new('gl'); gl.use_nodes=True; p=gl.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=0; p.inputs['IOR'].default_value=1.5; p.inputs['Thin Film Thickness'].default_value=430; p.inputs['Thin Film IOR'].default_value=1.35
R=9.0; r0=2.42; cap=[(r0*i/28,4.55-(R-math.sqrt(R*R-(r0*i/28)**2))) for i in range(29)]; R2=9.0
ring('lens',cap+[(r0*(28-i)/28,3.5+(R2-math.sqrt(R2*R2-(r0*(28-i)/28)**2))) for i in range(29)],gl)
sun('key',(.55,.7,-1),2.6,1.2,(1,.96,.93)); area('soft',(-26,-34,40),(0,0,0),30,6000,(1,1,1)); area('rim',(30,26,20),(0,0,0),12,5000,(1,.85,.9))
camera((-7,-29,52),(-.2,-.6,.2),70,focus=(0,-3,3),fstop=32,roll=6)
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=14)
