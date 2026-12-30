"""Where every slide of the hero is while the page scrolls. progress runs from 0 (top of the page) to 1.
hero.py places the slides with it, flight_css.py turns the same numbers into CSS keyframes, so page and render agree.
A pose is (x, y, z) in scene units and Euler angles in degrees, in the order Blender and `rotateZ() rotateY() rotateX()` share."""
import math
from mathutils import Matrix, Vector
TOP=.7+12.8; SX=[-8.85,-2.95,2.95,8.85]                         # height of the deck and the slot centres, also for toaster.py
TURN=-13; SUN=(.62,.8,-1.0)
PRESS=(.80,.92); DIP=1.5                                       # the lever goes down and takes the four slides with it
SEAT=[('deep-water',4.3,1.5),('meadow',3.75,-1),('tulip-velvet',4.15,.9),(None,4.4,-1.3)]
SCENE=dict(
 desktop=dict(toaster=(9.5,0,0),box=((-19.5,2.5,0),24),hover=5.0,last='warm-dust',drift=[(0,1,1.25,-34),(-.2,2.1,1.36,-34),(0,1.3,1.35,34),(.1,1.2,1.46,27),(0,1.4,1.53,34),(.1,1.4,1.59,28),(-.1,1.4,1.65,-14)],
  hop=[('october',(-14.6,4.5,17.2),(66,-22,14)),('spring-air',(-10.6,6.5,18.0),(118,18,-20)),('northern',(-7.2,-2,17.6),(86,-18,-6)),
   ('window-light',(-3.2,3.5,20.6),(52,26,22)),('cape-gold',(.6,-2.5,23.4),(84,-9,10)),('night-steel',(5.0,3,26.6),(118,-24,-14)),
   ('coastline',(9.6,-2.5,27.2),(76,11,-8)),('warm-dust',(14.8,2.6,26.6),(58,-20,-22))]),
 mobile=dict(toaster=(4.6,-8,0),box=((-7.8,23,0),20),hover=5.6,last='coastline',drift=[(.1,1.3,1.26,-30),(.1,1.3,1.35,-34),(.1,1.2,1.36,34),(0,1.3,1.56,-34),(0,1.3,1.64,31)],
  hop=[('october',(-.6,19,15.6),(66,-22,12)),('spring-air',(2.6,22,18.6),(118,18,-20)),('northern',(5.6,14,20.4),(76,-14,-6)),
   ('cape-gold',(9.6,17,23.6),(70,-9,10)),('night-steel',(12.6,11,22.4),(110,-24,-14)),('coastline',(14.4,6,18.6),(70,11,-8))]))
# drift, per flying slide: a step aside and a hop on the way, how much it rushes off, how far it swings round. Found by search, so that no two slides touch.
RISER='blue-hour'
def clamp(x): return max(0.,min(1.,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def spline(pts,t):
    """Catmull-Rom through pts, t counts points."""
    n=len(pts)-1; i=min(int(max(t,0)),n-1); f=t-i; g=lambda j: pts[j] if 0<=j<=n else tuple(2*a-b for a,b in zip(pts[0 if j<0 else n],pts[1 if j<0 else n-1]))
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
    return tuple(.5*(2*q+(r-p)*f+(2*p-5*q+4*r-s)*f*f+(3*q-p-3*r+s)*f**3) for p,q,r,s in zip(a,b,c,d))
def lever(p): return ease((p-PRESS[0])/(PRESS[1]-PRESS[0]))
def riser(view):
    """the slide that stands proud in the box at the start: position in the box, lean"""
    return dict(desktop=(2.85,7.43,12.25,-4.5),mobile=(2.85,7.22,12.25,-8.9))[view]
def poses(view,p):
    V=SCENE[view]; hop=V['hop']; T=Matrix.Translation(V['toaster'])@Matrix.Rotation(math.radians(TURN),4,'Z'); out={}
    seat=lambda i,up: tuple(T@Vector((SX[i],.52,TOP+up-2.5)))
    down=DIP*lever(p)
    for i in (0,1): k,up,tilt=SEAT[i]; out[k]=(seat(i,up-down),(90,tilt,TURN))
    # one lands in slot 3, the head of the queue in slot 4
    k,up,tilt=SEAT[2]; t=p/.44; hov=tuple(T@Vector((SX[2],.4,TOP+V['hover']))); h=hov[2]-seat(2,up)[2]
    z=seat(2,up)[2]+h*(1-ease(t**1.25 if t<1 else 1))+.9*math.sin(math.pi*clamp(t*1.6))*(1 if t<.625 else 0)
    al=ease(t/.62); s=seat(2,up); swing=math.sin(math.pi*clamp(t/.62))
    out[k]=(lerp(hov,s,al)[:2]+(z-down,),(93-3*al-13*swing,9+(tilt-9)*al-5*swing,TURN+9*swing))
    k,pos,rot=hop[-1]; _,up,tilt=SEAT[3]; s=seat(3,up); t=clamp(p/.74); above=(s[0],s[1],s[2]+4.6)
    a=clamp(t/.66); way=spline([pos,lerp(pos,above,.55)[:2]+(max(pos[2],above[2])+1.0,),above],2*(1-(1-a)**1.25)); q=ease(a**.8)
    z=way[2] if t<=.66 else above[2]
    drop=clamp((t-.52)/.48); z-=4.6*ease(drop)
    out[k]=((way[0],way[1],z-down),lerp(rot,(90,tilt,TURN),q))
    # the rest move up one place, the front of the queue a little sooner; the last one leaves the box
    (bx,by,bz),turn=V['box']; rx,ry,rz,lean=riser(view); c,sn=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    base=(bx+rx*c-ry*sn,by+rx*sn+ry*c,rz); L=math.radians(-lean); rise=lambda d:(base[0]-math.sin(L)*d*sn,base[1]+math.sin(L)*d*c,base[2]+math.cos(L)*d)
    P=[x[1] for x in hop]; A=[x[2] for x in hop]; n=len(hop)
    for i in range(n-1):
        dy,dz,rush,yaw=V['drift'][i]; t=1-(1-p)**rush
        x,y,z=spline(P,i+t); ax,ay,az=spline(A,i+t); w=math.sin(math.pi*t)
        out[hop[i][0]]=((x,y+dy*w,z+dz*w),(ax,ay+.27*yaw*w,az+yaw*w))   # a hop, a step aside for the neighbours, and a turn
    t=1-(1-p)**1.2; r0=(90+lean,0,turn)
    if t<.45: out[RISER]=(rise(5.2*t/.45),lerp(r0,(84,2,turn),(t/.45)**2))
    else: q=(t-.45)/.55; e=ease(q)*.5+q*.5; a=rise(5.2); out[RISER]=(tuple(lerp(a,P[0],e)[:2])+(a[2]+(P[0][2]-a[2])*e+1.1*math.sin(math.pi*q),),lerp((84,2,turn),A[0],e))
    return out
def order(view): return [SEAT[0][0],SEAT[1][0],RISER]+[h[0] for h in SCENE[view]['hop']]+[SEAT[2][0]]
