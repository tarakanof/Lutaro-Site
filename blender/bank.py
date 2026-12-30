"""Amber section: a bank of numbered slots, one slide on its way into slot 2. Transparent PNG.
usage: python bank.py out.png W H samples [base|done|slide]
base has slot 2 empty, done has it loaded and its lamp lit, slide is the slide alone. The page drops slide into base, then shows done.
Prints the numbers the page needs: where the slot's front lip is and which way is up."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from bpy_extras.object_utils import world_to_camera_view
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); layer=sys.argv[5] if len(sys.argv)>5 else 'done'
s=reset(); world((1,.88,.68,1),.4)
amber=wear(mat('amber',lin('EE9A10'),rough=.38,coat=.3,rvar=.09,bump=.03,bscale=26),lin('8A5A1C'),.8,.5,scale=1.1); face=mat('face',lin('F7C25A'),rough=.46,coat=.1,rvar=.09,bump=.05,bscale=60)
cream=mat('cream',lin('F6E3B4'),rough=.55,rvar=.08); ink=mat('ink',lin('4A2403'),rough=.45); blk=mat('blk',(.02,.013,.008,1),rough=.5)
steel=mat('steel',(.78,.74,.68,1),rough=.2,metal=1,rvar=.08); brass=mat('brass',(.72,.46,.17,1),rough=.26,metal=1,rvar=.12)
T=empty('T'); P=8.6; n=7; X0=-P*2; CX=X0+P*(n-1)/2; L=P*n+4
hide=[]
body=plate('bank',[rrect(L,16,2.6,16)],5.4,.75,amber,T,7,(CX,0,-2.7))
plate('belt',[rrect(L-.3,15.7,2.5,16)],.55,.12,brass,T,3,(CX,0,-5.65)); low=plate('low',[rrect(L-.05,15.95,2.6,16)],4.6,.5,leather('hide',lin('7A3D06'),6.5,.6),T,5,(CX,0,-8.2)); plate('foot',[rrect(L-.2,15.8,2.5,16)],.9,.2,brass,T,3,(CX,0,-10.9))
plate('inlay',[rrect(L-3.4,12.6,1.2,14)],.5,.07,face,T,3,(CX,0,-.19)); inl=bpy.context.scene.objects[-1]
plate('frame',[rrect(L-3.1,12.9,1.35,14),rrect(L-3.45,12.55,1.18,14)],.3,.07,brass,T,3,(CX,0,.0))
SY=2.0; lit=[0,1,2,4,5]                                  # slots with something in them
for i in range(n):
    x=X0+i*P; num=i+1
    c=box('cut',(5.5,1.0,12),.2,blk,T,(x,SY,-3)); c.hide_render=True
    for o in (body,inl,low):
        b=o.modifiers.new('s','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
    plate('rim',[rrect(6.5,1.95,.55,10),rrect(5.45,.92,.2,8)],.34,.12,steel,T,4,(x,SY,.14))
    box('in',(5.45,.05,7),.01,blk,T,(x,SY+.45,-3.8)); box('in2',(5.45,1,.05),.01,blk,T,(x,SY,-6))
    if num>0: text('num',str(num),5.0,ink,T,(x-1.15,-2.9,.07),depth=.012,font='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf')
    on=(i in lit) and not (i==1 and layer!='done')
    lathe('bezel',[(.62,0),(.62,.16),(.48,.26),(.42,.05)],steel,T,(x+2.35,-1.35,.05),n=48)
    lathe('led',[(0,.3),(.2,.26),(.42,.02)],mat('led'+str(i),lin('2FBF62') if on else lin('F3DDAE'),rough=.2,coat=1,emis=lin('39E27A') if on else None,estr=2.2 if on else 0),T,(x+2.35,-1.35,.05),n=40)
    lathe('knob',[(0,.62),(.7,.62),(.78,.54),(.78,.05)],brass,T,(x+2.35,-3.9,.05),n=60,knurl=(.05,.56,.05,2)); box('mk',(.1,.55,.04),.01,ink,T,(x+2.35,-3.6,.69))
for i in range(1,n): box('div',(.07,11.2,.03),.01,brass,T,(X0+(i-.5)*P,0,.07))
for x in (X0-P/2+.35,X0+P*(n-.5)-.35):
    for y in (-5.4,5.4): lathe('screw',[(0,.16),(.42,.16),(.55,.05),(.55,0)],steel,T,(x,y,.05),n=40); box('sl',(.74,.1,.05),.01,blk,T,(x,y,.2),(0,0,x+y))
def ins(i,k,up,ry=0,rx=90): return slide(k,T,(X0+i*P,SY-.02,up-2.5),(math.radians(rx),math.radians(ry),0),glow=.3,trans=.2)
UP=3.8
ins(0,'meadow',UP,1); ins(2,'coastline',UP,-1.2); ins(4,'october',UP,.8); ins(5,'northern',UP,-.6)
if layer!='base': hero=ins(1,'blue-hour',UP,.8)
sun('key',(.5,.8,-1),3.9,.8,(1,.95,.86)); area('soft',(20,-44,42),(CX,0,0),34,7500,(1,.95,.88)); area('rim',(-26,40,26),(CX,0,0),14,8000,(1,.9,.75)); area('strip',(10,-10,46),(CX,0,0),6,5000,(1,.97,.92),size_y=50)
cam=camera((13,-58,49),(2.2,-1.5,-3.2),50,focus=(X0+P,0,3),fstop=32,roll=10)
if layer=='slide':
    keep={hero,*hero.children}
    for o in s.objects:
        if o.type=='MESH' and o not in keep: o.visible_camera=False; o.visible_shadow=False
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update()
f=lambda x,y,z:'%.4f %.4f'%(lambda c:(c.x,1-c.y))(world_to_camera_view(s,cam,Vector((x,y,z))))
xx=X0+P; print('LIP',f(xx-2.75,SY-.46,.3),f(xx+2.75,SY-.46,.3),'SEATED',f(xx,SY,UP),'UP10',f(xx,SY,UP+10))
if layer!='slide': 
    pass
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True)
