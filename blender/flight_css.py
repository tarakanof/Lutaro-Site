"""Lays the slides from flight_layers.py flat, and writes the styles that fly them: src/styles/hero-flight.css.
The browser gets the same camera, the same sun and the same poses as Blender, so shadows and overlaps come out right by themselves.
usage: python flight_css.py <renders dir>     (needs numpy and Pillow, not bpy)"""
import sys, os, json, math, base64, io, types
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
# flight.py only asks mathutils for a turn and a shift, so a small stand-in saves a Blender here
class Vector(tuple):
    def __new__(c,v): return super().__new__(c,v)
class Matrix(np.ndarray):
    @staticmethod
    def Translation(v): m=np.eye(4); m[:3,3]=v; return m.view(Matrix)
    @staticmethod
    def Rotation(a,n,axis): c,s=math.cos(a),math.sin(a); m=np.eye(4); m[:2,:2]=[[c,-s],[s,c]]; return m.view(Matrix)
    def __matmul__(self,o): return Vector((np.asarray(self)@np.array([*o,1.]))[:3]) if isinstance(o,Vector) else (np.asarray(self)@np.asarray(o)).view(Matrix)
sys.modules['mathutils']=types.SimpleNamespace(Vector=Vector,Matrix=Matrix)
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import flight
R=sys.argv[1]; ROOT=os.path.join(HERE,'..'); ART=os.path.join(ROOT,'src/assets/home/flight'); HALF=2.75; FACE=.11
TEXTURE=dict(desktop=480,mobile=288); MEDIA=dict(desktop='(min-width: 700.02px)',mobile='(max-width: 700px)')
f=lambda v,n=3: ('%.*f'%(n,v)).rstrip('0').rstrip('.').replace('-0.','-.').lstrip('0') or '0'
def num(v,n=3): r=f(v,n); return '0' if r in ('','-0','-','-.') else r
pc=lambda v: num(v*100,2)+'%'
def flat(im,quad,n):
    """undo the perspective: quad are the corners of the card in im, clockwise from top left"""
    N=n*2; A=[]; B=[]
    for (u,v),(x,y) in zip(((0,0),(N,0),(N,N),(0,N)),quad): A+=[[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]]; B+=[x,y]
    k=np.linalg.solve(np.array(A,float),np.array(B,float)); p=im.convert('RGBa').transform((N,N),Image.PERSPECTIVE,list(k),Image.BICUBIC).convert('RGBA').convert('RGB')
    # only the printed face: the edge of the card is a second sheet behind it, see Flight.astro
    a,b=(HALF-2.485)/(2*HALF)*N,.28/(2*HALF)*N; m=Image.new('L',(N,N),0); ImageDraw.Draw(m).rounded_rectangle((a,a,N-a,N-a),b,fill=255)
    p.putalpha(m); return p.resize((n,n),Image.LANCZOS)
def rdp(p,e):
    if len(p)<3: return p
    a,b=np.array(p[0],float),np.array(p[-1],float); q=np.array(p,float); d=b-a; L=np.hypot(*d); r=np.abs(d[0]*(q[:,1]-a[1])-d[1]*(q[:,0]-a[0]))/L if L else np.hypot(*(q-a).T)
    i=int(r.argmax()); return rdp(p[:i+1],e)[:-1]+rdp(p[i:],e) if r[i]>e else [p[0],p[-1]]
def outlines(mask):
    """closed outlines of the blobs in a boolean picture, along pixel edges"""
    m=np.pad(mask,1); w=mask.shape[1]; nxt={}
    edge=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1))
    for y,x in np.argwhere(edge):
        for dy,dx,a,b in ((-1,0,(x,y),(x+1,y)),(0,1,(x+1,y),(x+1,y+1)),(1,0,(x+1,y+1),(x,y+1)),(0,-1,(x,y+1),(x,y))):
            if not m[y+dy,x+dx]: nxt.setdefault(a,[]).append(b)
    out=[]
    while nxt:
        s=next(iter(nxt)); p=[s]
        while True:
            q=nxt[p[-1]].pop()
            if not nxt[p[-1]]: del nxt[p[-1]]
            if q==s: break
            p.append(q)
        a=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
        if a>w*w/900: h=len(p)//2; out.append([(x-1,y-1) for x,y in rdp(p[:h+1],1.1)[:-1]+rdp(p[h:]+[p[0]],1.1)[:-1]])
    return out
def track(sample,tol,n=100):
    """sample(p) at as few points as keep every number within its tolerance"""
    P=[i/n for i in range(n+1)]; S=np.array([sample(p) for p in P]); keep={0,n}
    def cut(a,b):
        if b-a<2: return
        t=np.arange(a,b+1); w=((t-a)/(b-a))[:,None]; e=(np.abs(S[a:b+1]-(S[a]*(1-w)+S[b]*w))/tol).max(1); i=int(e.argmax())
        if e[i]>1: keep.add(a+i); cut(a,a+i); cut(a+i,b)
    cut(0,n); return [(P[i],S[i]) for i in sorted(keep)]
TOL=np.array([.05]*3+[.7]*3)
def turn(a):
    x,y,z=[math.radians(v) for v in a]; c,s=np.cos,np.sin
    return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
def face(view,k,p):
    """the printed side of the card. y is mirrored, because y points down in CSS; the .world matrix mirrors it back"""
    l,a=flight.poses(view,p)[k]; q=np.array(l)+turn(a)@np.array([0,0,FACE]); return [q[0],-q[1],q[2],-a[0],a[1],-a[2]]
U=lambda v: f'calc({num(v)}*var(--u))' if num(v)!='0' else '0px'
def move(v): return f'transform:translate3d({U(v[0])},{U(v[1])},{U(v[2])}) rotateZ({num(v[5],1)}deg) rotateY({num(v[4],1)}deg) rotateX({num(v[3],1)}deg)'
def frames(name,keys,css): return f'@keyframes {name}{{'+''.join(f'{pc(p)}{{{css(v)}}}' for p,v in keys)+'}\n'
def poly(pts): return ','.join(f'{pc(x)} {pc(y)}' for x,y in pts)
m3=lambda m:'matrix3d('+','.join(num(v,5) for v in np.asarray(m).T.flatten())+')'
def four(a): m=np.eye(4); m[:3,:3]=a; return m
css='/* Written by blender/flight_css.py. Change blender/flight.py instead. */\n'
for view in ('desktop','mobile'):
    D=f'{R}/flight-{view}'; I=json.load(open(D+'/info.json')); W,H=I['size']; V=view[0]; O=flight.order(view); os.makedirs(f'{ART}/{view}',exist_ok=True)
    for k,c in I['cards'].items(): flat(Image.open(f"{D}/{c['file']}"),c['quad'],TEXTURE[view]).save(f'{ART}/{view}/{k}.webp',quality=92,method=6,alpha_quality=95)
    # ---- the camera
    C=I['camera']; rot=np.array(C['rot']); pos=np.array(C['pos']); mirror=np.diag([1,-1,1])
    near=min(-(rot@(np.array(flight.poses(view,p)[k][0])-pos))[2] for k in O for p in np.linspace(0,1,21))-3.9
    u=100*C['lens']/near; r=[f'--u:{num(u,4)}cqw',f'--eye:{U(near)}'];
    r.append(f'--world:translateZ(var(--eye)) {m3(four(mirror@rot@mirror))} translate3d({U(-pos[0])},{U(pos[1])},{U(-pos[2])})')
    s=flight.SUN; S=np.eye(4); S[0,2]=-s[0]/s[2]; S[1,2]=s[1]/s[2]; S[2,2]=.001
    r+= [f'--sun:{m3(S)}',f'--deck:translateZ({U(flight.TOP)}) {m3(S)} translateZ({U(-flight.TOP)})',f'--horizon:{pc(.5+C["shift"]*W/H)}']
    # ---- what covers what
    solid=np.asarray(Image.open(D+'/solid.png').convert('RGBA'))[...,3]>127; h,w=solid.shape; ring='0 0,100% 0,100% 100%,0 100%,0 0'
    r.append('--open-floor:polygon(evenodd,'+ring+''.join(','+poly([(x/w,y/h) for x,y in o+[o[0]]])+',0 0' for o in outlines(solid))+')')
    a,b=np.array(I['lip'][0]),np.array(I['lip'][1]); d=b-a; at=lambda x: a+d*((x-a[0])/d[0]); r.append(f'--above-lip:polygon(0 -20%,100% -20%,{poly([at(1),at(0)])})'); r.append(f'--on-deck:polygon({poly(I["deck"])})')
    front=np.asarray(Image.open(D+'/front.png').convert('RGBA'))[...,3]<128; h,w=front.shape; cols=[(x,int(front[:,x].argmax())) for x in range(int(I['riser'][0]*w),int(I['riser'][1]*w))]
    line=rdp([(x+.5,float(y)) for x,y in cols],1.1); r.append('--over-box:polygon('+poly([(line[0][0]/w,-.2)]+[(x/w,y/h) for x,y in line]+[(line[-1][0]/w,-.2)])+')')
    # ---- small overlays: the lit slots and the lever
    q=np.array(I['slots']); x0,y0,x1,y1=q[:,0].min(),q[:,1].min(),q[:,0].max(),q[:,1].max(); g=Image.open(f'{R}/hero{"-m" if V=="m" else ""}-glow.png').convert('RGB'); gw,gh=g.size
    bx=[round(x0*gw),round(y0*gh),round(x1*gw),round(y1*gh)]; g=g.crop(bx).convert('RGBA'); e=round(gw*.004); m=Image.new('L',g.size,0); m.paste(255,(e,e,g.width-e,g.height-e)); g.putalpha(m.filter(ImageFilter.GaussianBlur(e*.45))); g.save(f'{ART}/{view}/glow.webp',quality=90,method=6)
    l=Image.open(f'{R}/hero{"-m" if V=="m" else ""}-lever.png').convert('RGBA'); lx=[v+(-2 if i<2 else 2) for i,v in enumerate(l.getchannel('A').point(lambda v:255*(v>8)).getbbox())]; l.crop(lx).save(f'{ART}/{view}/lever.webp',quality=92,method=6)
    place=lambda b,w,h: f'left:{pc(b[0]/w)};top:{pc(b[1]/h)};width:{pc((b[2]-b[0])/w)};height:{pc((b[3]-b[1])/h)}'
    up,dn=np.array(I['lever']); go=(dn-up)*[W,H]/[(lx[2]-lx[0])/gw*W,(lx[3]-lx[1])/gh*H]
    # ---- rules
    css+=f'@media {MEDIA[view]}{{\n.flight{{'+';'.join(r)+f'}}\n.flight .glow{{{place(bx,gw,gh)}}}.flight .lever{{{place(lx,gw,gh)}}}\n'
    for k in O: css+=f'.{k}{{{move(face(view,k,0))};--fly:{V}-{k}}}\n'
    css+='}\n'
    for k in O: css+=frames(f'{V}-{k}',track(lambda p:face(view,k,p),TOL),move)
    css+=frames(f'{V}-lever',track(lambda p:[flight.lever(p)],np.array([.03])),lambda v:f'transform:translate({pc(v[0]*go[0])},{pc(v[0]*go[1])})')
    print(view,'slides',len(O),'nearest',round(near,1))
os.makedirs(f'{ROOT}/src/styles',exist_ok=True); open(f'{ROOT}/src/styles/hero-flight.css','w').write(css); print('css',len(css)//1024,'KB')
