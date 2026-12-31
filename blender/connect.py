"""Turquoise section: three ways to reach the camera. A cable, a router, and the camera putting up its own signal.
usage: python connect.py out.png W H samples [desktop|mobile]"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); mob=len(sys.argv)>5 and sys.argv[5]=='mobile'
s=reset(); world((.92,.98,1,1),.25)
sweep(lin('0E9C97'),(.20,.34,.33,1),(.14,.17,.17,1),x=420,back=60)
ink=mat('rubber',(.016,.016,.018,1),rough=.45,rvar=.1); steel=mat('steel2',(.76,.77,.78,1),rough=.2,metal=1,rvar=.07); white=mat('shell',lin('F1EFE8'),rough=.4,coat=.25,rvar=.08); gold=mat('gold',(.85,.6,.2,1),rough=.25,metal=1)
yel=mat('braid',lin('F7B51E'),rough=.6,bump=.5,bscale=16)
A,B,C=((-8,-21,0),(-1,31,0),(3.6,2,0)) if mob else ((-33,-3,0),(-1.5,8,0),(33,2,0))
# ---- 1. the cable: a fat coil with the same plug on both ends. One stands up like it wants to be picked, the other lies on the ground beside the coil
K=empty('cable',A,(0,0,math.radians(18))); CR=.72
def usb(P):
    plate('relief',[rrect(1.75,1.75,.8,12)],1.8,.12,ink,P,4,(0,0,-.9)); plate('grip',[rrect(3.3,1.9,.9,16)],4.6,.32,white,P,6,(0,0,2.1)); plate('col',[rrect(3.0,1.62,.78,16)],.3,.06,steel,P,3,(0,0,4.45))
    plate('shell',[rrect(2.55,1.0,.5,16),rrect(2.3,.76,.38,16)],2.3,.07,steel,P,4,(0,0,5.65)); plate('tongue',[rrect(1.9,.22,.1,6)],1.9,.03,ink,P,2,(0,0,5.5))
    for i in range(8): box('pin',(.13,.05,1.5),.01,gold,P,(-.8+i*.23,-.13,5.6))
def plug(loc,d,roll):
    """a plug at loc that points along d. Returns the points where the cord comes out of its sleeve, dead straight"""
    P=empty('plug',loc,Vector(d).to_track_quat('Z','Y').to_euler()); P.parent=K; P.rotation_euler.rotate_axis('Z',math.radians(roll)); usb(P); d=Vector(d).normalized()
    return [Vector(loc)-d*t for t in (.9,1.9,2.6,3.3)]
def bend(a,ta,b,tb,n=16):
    """from a, on its way along ta, to b, arriving along tb"""
    return [(2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*ta+(3*t*t-2*t**3)*b+(t**3-t*t)*tb for t in [i/n for i in range(1,n)]]
# three layers of the coil: in along the ground, out on top of that, and in again. A turn is always more than one cord away from the next.
# It starts in front, where the loose end comes in from the right, and ends in front too, from where the other end rises to the left
path=[]; N=40; a=math.radians(-100)
for q,(r0,r1,turns) in enumerate(((8.2,5.0,2.1),(5.0,7.9,1.9),(7.9,5.2,1.9))):
    m=round(turns*N); c=.5 if q else 0                     # c: half a turn to climb onto the layer below, before it starts to move over it
    for i in range(m): n=i/N; e=min(1,n/.35); z=CR+2.02*CR*(q-1+e*e*(3-2*e) if q else 0); r=r0+(r1-r0)*max(0,(n-c)/(turns-c)); path.append(Vector((r*math.cos(a),r*math.sin(a),z))); a-=2*math.pi/N
go=lambda i,j,k: (path[i]-path[j]).normalized()*k
UPP=((-6.6,-5.4,11.6),(-.56,.02,.83),80); LOW=((9.8,-5.6,.97),(.95,.30,0),0) if mob else ((9.6,-8.4,.97),(.99,.10,0),0)
up_=plug(*UPP); low_=plug(*LOW); d1,d2=[Vector(q[1]).normalized() for q in (UPP,LOW)]
cord=low_+bend(low_[-1],d2*-7,path[0],go(1,0,7))+path+bend(path[-1],go(-1,-2,9),up_[-1],d1*8)+up_[::-1]
tube('cord',cord,CR,yel,K,res=4)
near=min(((cord[i]-cord[j]).length,i,j) for i in range(len(cord)) for j in range(i+14,len(cord))); print('CORD',[round(v,2) for v in near],'of',len(cord),'thick',2*CR)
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
only(bpy.data.objects['strip'],[o for o in s.objects if o.type=='MESH' and not o.name.startswith(('front','mid'))])      # one window in the lens is enough
if mob: camera((-4,-104,84),(2.2,5.5,8.2),84,focus=(5,-4,8),fstop=40,shift=(0,-.02))
else: camera((0,-112,52),(0,0,10.6),42,focus=(10,-4,8),fstop=40,shift=(0,.03))
render(out,W,H,SPP,view='Khronos PBR Neutral')
