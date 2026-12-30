"""Turquoise section: three ways to reach the camera. A cable, a router, and the camera putting up its own signal.
usage: python connect.py out.png W H samples [desktop|mobile]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); mob=len(sys.argv)>5 and sys.argv[5]=='mobile'
s=reset(); world((.92,.98,1,1),.25)
sweep(lin('0E9C97'),(.20,.34,.33,1),(.14,.17,.17,1),x=420,back=60)
ink=mat('rubber',(.016,.016,.018,1),rough=.45,rvar=.1); steel=mat('steel2',(.76,.77,.78,1),rough=.2,metal=1,rvar=.07); white=mat('shell',lin('F1EFE8'),rough=.4,coat=.25,rvar=.08); gold=mat('gold',(.85,.6,.2,1),rough=.25,metal=1)
yel=mat('braid',lin('F7B51E'),rough=.6,bump=.5,bscale=16)
A,B,C=((-8,-21,0),(-1,31,0),(3.6,2,0)) if mob else ((-35,-3,0),(-1.5,8,0),(33,2,0))
# ---- 1. the cable: a fat braided coil, plug standing up like it wants to be picked
K=empty('cable',A,(0,0,math.radians(18)))
pts=[]
for i in range(0,150):
    t=i/150; a=2*math.pi*4.2*t; r=7.6-.55*math.sin(a*.37)-1.6*t; pts.append((r*math.cos(a),r*math.sin(a)*.92,.75+2.9*t+.25*math.sin(a*1.7)))
pts+=[(4.2,-2.6,5.6),(2.2,-3.6,8.2),(.9,-3.35,10.0),(-.35,-3.05,11.0)]
tube('cord',pts,.72,yel,K,res=4)
P=empty('plug',(-1.4,-3.05,12.0),(math.radians(4),math.radians(-46),0)); P.parent=K
def usb(P):
    plate('relief',[rrect(1.75,1.35,.6,12)],1.8,.12,ink,P,4,(0,0,-.9)); plate('grip',[rrect(3.3,1.9,.9,16)],4.6,.32,white,P,6,(0,0,2.1)); plate('col',[rrect(3.0,1.62,.78,16)],.3,.06,steel,P,3,(0,0,4.45))
    plate('shell',[rrect(2.55,1.0,.5,16),rrect(2.3,.76,.38,16)],2.3,.07,steel,P,4,(0,0,5.65)); plate('tongue',[rrect(1.9,.22,.1,6)],1.9,.03,ink,P,2,(0,0,5.5))
    for i in range(8): box('pin',(.13,.05,1.5),.01,gold,P,(-.8+i*.23,-.13,5.6))
usb(P)
# ---- 2. the router
R=empty('router',B,(0,0,math.radians(-8 if not mob else 10)))
plate('r',[rrect(21,13,3.2,16)],3.6,1.0,white,R,7,(0,0,3.0)); plate('rb',[rrect(19.6,11.6,2.8,16)],1.0,.2,ink,R,3,(0,0,.9))
for i in range(11): box('vent',(.42,5.2,.2),.09,ink,R,(-5.2+i*1.04,1.2,4.76))
for i in range(5):
    g=lin('39E27A') if i<4 else lin('F5A623'); lathe('led',[(0,.1),(.2,.07),(.28,0)],mat('led%d'%i,g,rough=.3,emis=g,estr=2.4),R,(-7.2+i*1.15,-6.52,3.1),(math.pi/2,0,0),n=32)
for x,a in ((-8.6,-10),(8.6,12)):
    Q=empty('ant',(x,5.0,4.2),(math.radians(-5),math.radians(a),0)); Q.parent=R
    lathe('hinge',[(0,1.5),(.85,1.45),(1.0,1.2),(1.0,0)],ink,Q,n=48); plate('blade',[rrect(1.9,15.5,.95,16)],1.05,.3,white,Q,5,(0,0,9.2),(math.pi/2,0,0))
# ---- 3. the camera with its own hotspot: a signal bent out of wire, stuck in slot 2
T=empty('toaster',C,(0,0,math.radians(-15 if not mob else -12))); toaster(T,hot=())
S=empty('signal',(SX[1],.55,TOP),(0,0,0)); S.parent=T
wire=mat('wire',lin('F7B51E'),rough=.3,coat=.4)
tube('stem',[(0,0,-2),(0,0,2),(0,0,5.2)],.24,wire,S); lathe('ball',[(1.0*math.sin(math.pi*i/24),-1.0*math.cos(math.pi*i/24)) for i in range(25)],wire,S,(0,0,5.6),n=64)
for r in (3.3,5.6,7.9): tube('arc',[(r*math.sin(math.radians(a)),0,5.6+r*math.cos(math.radians(a))) for a in range(-48,49,8)],.42,wire,S)
for r in (3.3,5.6,7.9): tube('strut',[(0,0,5.6),(0,0,5.6+r)],.13,wire,S)
inslot(T,0,'deep-water',4.1,1.2); inslot(T,3,'cape-gold',3.9,-1)
sun('key',(.6,.8,-1.0),4.0,.8,(1,.95,.88)); area('soft',(-46,-50,46),(-4,0,8),40,10500,(1,.98,.95)); area('strip',(36,-56,34),(20,0,8),9,9000,(1,1,1),size_y=44); area('lensbox',(-6,-50,30),(30,-4,5),12,5000,(1,1,1),size_y=12); area('kick',(34,40,34),(5,0,12),18,9000,(.85,1,.98))
if mob: camera((-4,-104,84),(2.2,5.5,8.2),84,focus=(5,-4,8),fstop=40)
else: camera((0,-112,52),(0,0,10.6),42,focus=(10,-4,8),fstop=40,shift=(0,.03))
render(out,W,H,SPP,view='Khronos PBR Neutral')
