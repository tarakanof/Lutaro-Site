"""Direction A, feature section: one slide going into slot 2 of an amber bank. Transparent PNG.
usage: python section_a.py out.png W H samples"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
s=reset(); world((1,.86,.62,1),.45)
amber=mat('amber',lin('EFA21A'),rough=.5,coat=.12,rvar=.1,bump=.16,bscale=34); deep=mat('deep',lin('B96A06'),rough=.6)
ink=mat('ink',lin('3A1E02'),rough=.5); steel=mat('steel',(.78,.74,.68,1),rough=.22,metal=1,rvar=.07); blk=mat('blk',(.02,.013,.008,1),rough=.5)
pale=mat('pale',lin('FFE9BE'),rough=.5)
T=empty('T'); P=8.2; n=5
body=plate('bank',[rrect(P*n+3,13,2.2,16)],7,.7,amber,T,6,(P*(n-1)/2,0,-3.5))
rail=plate('rail',[rrect(P*n+3.0,13.0,2.2,16)],1.2,.2,deep,T,4,(P*(n-1)/2,0,-7.4))
for i in range(n):
    x=i*P; c=box('cut',(5.5,1.0,12),.2,blk,T,(x,1.6,-3)); c.hide_render=True
    b=body.modifiers.new('s','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
    plate('rim',[rrect(6.3,1.75,.5,8),rrect(5.45,.92,.2,8)],.2,.06,steel,T,3,(x,1.6,.05))
    box('in',(5.45,.05,7),.01,blk,T,(x,2.0,-3.8)); box('in2',(5.45,1,.05),.01,blk,T,(x,1.6,-6))
    text('num',str(i+1),4.6,ink,T,(x,-3.0,.02),depth=.02,font='/System/Library/Fonts/HelveticaNeue.ttc')
def ins(i,k,up,ry=0,rx=90,dy=0): return slide(k,T,(i*P,1.55+dy,up-2.5),(math.radians(rx),math.radians(ry),0),glow=.3,trans=.2)
ins(0,'meadow',3.55); ins(2,'coastline',3.55); ins(4,'october',3.55)
ins(1,'blue-hour',7.4,6,88)
brass=mat('brass',(.66,.42,.16,1),rough=.3,metal=1,rvar=.1)
plate('trim',[rrect(P*n+3.12,13.12,2.25,16)],.42,.1,brass,T,3,(P*(n-1)/2,0,-6.55))
plate('groove',[rrect(P*n+1.4,11.4,1.5,16),rrect(P*n+1.22,11.22,1.42,16)],.05,.01,deep,T,1,(P*(n-1)/2,0,.012))
for cx in (-4.5,P*(n-1)+4.5):
    for cy in (-4.5,4.5):
        lathe('screw',[(0,.12),(.36,.12),(.46,.04),(.46,0)],brass,T,(cx,cy,0),n=40); box('sl',(.62,.09,.04),.01,blk,T,(cx,cy,.125),(0,0,cx+cy))
for i in range(n):   # a lamp per slot, lit where a look is loaded
    lathe('bezel',[(.42,0),(.42,.1),(.3,.14),(.28,.02)],steel,T,(i*P+2.55,-1.6,0),n=40)
    lathe('led',[(0,.13),(.16,.1),(.28,0)],mat('led'+str(i),lin('39C26F') if i in(0,2,4) else lin('FFF0C8'),rough=.25,coat=1,emis=lin('39C26F') if i in(0,2,4) else None,estr=1.6 if i in (0,2,4) else 0),T,(i*P+2.55,-1.6,0),n=32)
sun('key',(-.55,.75,-1),3.7,.9,(1,.95,.86)); area('soft',(-30,-40,40),(8,0,0),34,7000,(1,.95,.88)); area('rim',(30,40,26),(8,0,0),14,7000,(1,.9,.75))
camera((-9,-39,33),(12.2,0,-.6),50,focus=(P,0,3),fstop=9,roll=-9)
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True)
