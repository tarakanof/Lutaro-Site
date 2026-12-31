"""The help section: the camera is not feeling well. A thermometer in slot 2, a plaster on the corner.
usage: python patient.py out.png W H samples      (transparent, with its shadow on the page's turquoise)"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
s=reset(); world((.92,.98,1,1),.42); T=empty('toaster',(0,0,0),(0,0,math.radians(20))); toaster(T,hot=())
# ---- the plaster: a strip that follows the body around its front left corner, a little askew
def outline(u):
    """a point and the way out on the body's outline, u from the middle of the corner: to the right along the front, to the left along the side"""
    r=2.72; X,Y=-BW/2+r,-BD/2+r; q=r*math.pi/4
    if u>q: return Vector((X+u-q,Y-r)),Vector((0,-1))
    if u<-q: return Vector((X-r,Y-u-q)),Vector((-1,0))
    a=math.radians(225)+u/r; return Vector((X+r*math.cos(a),Y+r*math.sin(a))),Vector((math.cos(a),math.sin(a)))
def strip(name,l,h,off,m,z,tilt,at=.1,puff=0.,holes=False):
    N,M=96,24; vs=[]; fs=[]; r=min(h/2,1.35)
    for i in range(N+1):
        a=-l/2+l*i/N; e=max(0,abs(a)-(l/2-r)); hh=h/2-r+math.sqrt(max(0,r*r-e*e))      # round ends
        for j in range(M+1):
            b=-hh+2*hh*j/M; u,v=a*math.cos(tilt)-b*math.sin(tilt),a*math.sin(tilt)+b*math.cos(tilt); p,n=outline(at+u); edge=min(1,(hh-abs(b))/.12,max(0,(l/2-abs(a)))/.12); d=off*max(.15,edge)+puff*max(0,1-(2*b/h)**4)*max(0,1-(2*a/l)**4)
            vs.append((*(p+n*d),z+v))
    for i in range(N):
        for j in range(M): k=i*(M+1)+j; fs.append((k,k+M+1,k+M+2,k+1))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); return obj(name,me,m,T)
tape=mat('tape',lin('EDB88D'),rough=.55,bump=.25,bscale=70,rvar=.05,sss=.1); pad=mat('pad',lin('F7D7B5'),rough=.75,bump=.35,bscale=90); hole=mat('hole',lin('B97F56'),rough=.8)
Z0,TILT=B0+8.6,math.radians(-24)
for o in (strip('plaster',10.4,3.3,.2,tape,Z0,TILT),strip('pad',3.4,2.3,.26,pad,Z0,TILT,puff=.16)): smooth(o,60)
for sg in (-1,1):
    for i in range(3):
        for j in range(-1,2):
            a,b=sg*(2.45+i*.72),j*.78; u,v=a*math.cos(TILT)-b*math.sin(TILT),a*math.sin(TILT)+b*math.cos(TILT); p,n=outline(.1+u); q=p+n*.2
            lathe('hole',[(0,.03),(.12,.02),(.13,-.02)],hole,T,(q.x,q.y,Z0+v),Vector((n.x,n.y,0)).to_track_quat('Z','Y').to_euler(),n=20)
# ---- the thermometer, in slot 2 like in a mouth
M=empty('therm',(SX[1]+.3,.55,TOP-1.2),(math.radians(4),math.radians(15),math.radians(8))); M.parent=T
g=bpy.data.materials.new('tube'); g.use_nodes=True; p=g.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.02; p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.18; p.inputs['Base Color'].default_value=(.97,1,1,1)
L=9.4; lathe('glass',[(0,L+.62),(.35,L+.52),(.58,L+.25),(.66,L-.1),(.66,.3),(.5,0),(0,-.1)],g,M,n=64)
card=mat('scale',lin('FBF8EE'),rough=.5); red=mat('mercury',lin('E02A14'),rough=.25,coat=.5,emis=(.9,.06,.02,1),estr=.15); dk=mat('ticks',lin('1B1B20'),rough=.6)
plate('scale',[rrect(.92,L-.5,.3,8)],.06,.02,card,M,2,(0,.1,L/2+.25),(math.pi/2,0,0)); tube('thread',[(-.12,-.06,0),(-.12,-.06,L*.8)],.12,red,M)
for i in range(14): box('t',(.34 if i%3==0 else .2,.03,.055),.005,dk,M,(.28-(.0 if i%3==0 else -.05),.045,3.0+i*.45))
lathe('cap',[(0,L+.95),(.45,L+.9),(.62,L+.7),(.7,L+.3),(.7,L-.35),(.6,L-.45)],mat('cap',lin('F4F1EC'),rough=.35,coat=.4),M,n=64)
# ---- light, table, camera
sun('key',(.62,.8,-1.0),3.6,1.0,(1,.955,.89)); area('soft',(-46,-50,46),(-4,0,8),40,9500,(1,.98,.96)); area('strip',(26,-52,30),(8,0,8),9,7000,(1,1,1),size_y=44); area('kick',(34,36,34),(5,0,12),16,6000,(.9,1,1))
g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin('10B3A9'),rough=.9,spec=.1),None,1,(0,0,-.06)); g.is_shadow_catcher=True
cam=camera((-6,-86,42),(1.2,0,10.4),88)
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update(); render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=8)
