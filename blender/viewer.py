"""The sharing section: a small home computer that shows slides. Push its space bar and the lamp comes on behind the glass.
usage: python viewer.py out.png W H samples [desktop|mobile] [all|text|on|off|down|keys|slide] [slide, or number of the keys picture]
all is a look at the whole scene; tex/quick-<name>.png is what it shows on the glass. The page puts the parts together itself: on and off are the
computer without a slide, its glass black, for viewer_pack.py to lay the app's card into; down is on with the space bar pushed; the keys pictures
show the other keys pushed, several in each but never two neighbours; slide is one slide in its place, lit as it stands there. Next to on it writes
on.json: where the glass, the slot and the keys are. The lamp behind the glass leaves the keys alone, so a pushed key fits both on and off.
Mobile has an upright glass, for the card as the iPhone shows it.
text is the computer of the Profile format page: a profile typed out on the glass, and the slide it makes."""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from keyboard import *; from bpy_extras.object_utils import world_to_camera_view
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); A=sys.argv[5:]; mob='mobile' in A[:1]; layer=A[1] if len(A)>1 else 'all'; which=A[2] if len(A)>2 else 'capegold'
s=reset(); world((.92,.96,1,1),.42); lit=layer!='off'; GW,GH=(11.4,16.4) if mob else (15.0,10.665)      # the glass
ivory=mat('ivory',lin('E9DCC0'),rough=.33,coat=.5,rvar=.06,bump=.02,bscale=30); clean=ivory.copy(); wear(ivory,lin('A98F66'),.8,.34,scale=1.5)
steel=mat('steel',(.72,.71,.69,1),rough=.2,metal=1,rvar=.07); satin=mat('satin',(.6,.59,.57,1),rough=.38,metal=1,rvar=.08); blk=mat('blk',(.014,.012,.012,1),rough=.42,rvar=.1); rub=mat('rub',(.02,.016,.02,1),rough=.75); red=mat('red',lin('D93A1E'),rough=.26,coat=.6,rvar=.05,bump=.015,bscale=26)
T=empty('T',(0,0,0),(0,0,math.radians(5 if mob else 9)))
# ---- slides: the app's own mounts
def card(k,parent,loc,rot):
    """a mount in local xy facing +z, with the app's print on it and film behind the window"""
    e=empty('card-'+k,loc,rot); e.parent=parent; name='card-'+k
    if name not in bpy.data.materials:
        for n_,rough,z in ((name,.6,0),('film'+name,.16,0)):
            m=mat(n_,rough=rough,bump=.05 if rough>.5 else 0,bscale=60,coat=0 if rough>.5 else .3); n=m.node_tree.nodes; l=m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=img(name+'.png'); c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.2,.2,.2); mp.inputs['Location'].default_value=(.5,.5,0)
            l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0]); p=n['Principled BSDF']; l.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value=.3
            if rough<.5: l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.28
    plate('mount',[rrect(5,5,.26,8),rrect(4.37,2.9,.17,6,0,.685)],.2,.04,bpy.data.materials[name],e,3); plate('film',[rrect(4.6,3.1,.1,4,0,.685)],.03,.004,bpy.data.materials['film'+name],e,1,(0,0,.035)); return e
# ---- the body: a profile (front to back, height) pulled along x
def rounded(P,n=14):
    out_=[]
    for i,(x,y,r) in enumerate(P):
        a,b=[Vector((P[(i+d)%len(P)][0]-x,P[(i+d)%len(P)][1]-y)).normalized() for d in (-1,1)]; h=math.acos(max(-1,min(1,a.dot(b))))/2; d=r/math.tan(h); c=Vector((x,y))+(a+b).normalized()*(r/math.sin(h)); u=(Vector((x,y))+a*d-c); w=(Vector((x,y))+b*d-c); t=u.angle_signed(w) if u.length>1e-6 else 0
        for k in range(n+1): ang=-t*k/n; out_.append(tuple(c+Vector((u.x*math.cos(ang)-u.y*math.sin(ang),u.x*math.sin(ang)+u.y*math.cos(ang)))))
    return out_
LEAN=math.radians(9); BW=GW+(3.3 if mob else 5.2); RW=(1.5 if mob else 2.3); Z0=.75; ZD=5.0; YF=-4.6; FH=GH+(2.3 if mob else 3.0); ZT=ZD+FH*math.cos(LEAN); YT=YF+FH*math.sin(LEAN); YB=YT+6.6      # deck, face, top
KEYS=SMALL if mob else WIDE; U=(BW-1.1)/sum(k[1] for k in KEYS[0]); DA=math.radians(20); STRIP=1.75; DL=STRIP+5*U+.95; FRONT=YF-DL*math.cos(DA); ZF=ZD-DL*math.sin(DA)      # one key, and the sloping deck the keyboard lies in
prof=rounded([(FRONT+.2,Z0,.6),(FRONT,ZF,.62),(YF,ZD,.45),(YT,ZT,1.5),(YB,ZT-.35,2.2),(YB+.9,Z0,.9)])
def pull(name,P,w,bev,m,x=0): return plate(name,[P],w,bev,m,T,6,(x,0,0),Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler())
body=pull('body',prof,BW,.56,ivory)
plate('foot',[rrect(BW-.7,YB+.9-FRONT-.9,1.0,12)],.8,.18,satin,T,4,(0,(YB+.9+FRONT)/2,Z0+.0))      # a metal plinth, a little further in
for x in (-BW/2+2,BW/2-2):
    for y in (FRONT+1.5,YB-1): lathe('leg',[(0,0),(.95,0),(1.05,.12),(1.0,.9),(0,.9)],blk,T,(x,y,0),n=48)
# ---- the glass, in the plane of the face
F=empty('face',(0,(YF+YT)/2,(ZD+ZT)/2+.05),(math.pi/2-LEAN,0,0)); F.parent=T; r_=.6 if mob else .55
plate('rim',[rrect(GW+RW,GH+RW,1.25 if not mob else 1.05,14),rrect(GW+RW-.8,GH+RW-.8,.95 if not mob else .8,14)],.5,.16,steel,F,5,(0,0,.08)); plate('hood',[rrect(GW+RW-.6,GH+RW-.6,1.0 if not mob else .85,14),rrect(GW,GH,r_,14)],.95,.3,blk,F,6,(0,0,.3))
black=mat('glassy',(.002,.002,.0025,1),rough=.05,spec=.5); gm=black
if layer=='all':
    gm=bpy.data.materials.new('lit'); gm.use_nodes=True; n=gm.node_tree.nodes; l=gm.node_tree.links; p=n['Principled BSDF']; p.inputs['Base Color'].default_value=(0,0,0,1); p.inputs['Roughness'].default_value=.06; t=n.new('ShaderNodeTexImage'); t.image=img('quick-'+which+('-m' if mob else '')+'.png'); l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1
me=bpy.data.meshes.new('glass'); me.from_pydata([(-GW/2,-GH/2,0),(GW/2,-GH/2,0),(GW/2,GH/2,0),(-GW/2,GH/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
glass=obj('glass',me,gm,F); glass.location=(0,0,.12)
if layer=='text':
    ph=mat('phosphor',(0,0,0,1),rough=1,emis=lin('FFC46B'),estr=2.2); LN=('name=Cape Gold','gamma=Cine1','color_mode=S-Cinetone','saturation=8','black_level=4')
    for i,body_ in enumerate(LN+('',)):
        y=GH/2-1.8-i*1.4; cu=bpy.data.curves.new('ln','FONT'); cu.body=body_; cu.size=1.2; cu.extrude=.004; cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Andale Mono.ttf',check_existing=True); o=curve_to_mesh('ln',cu,ph,F,(-GW/2+1.0,y,.14)) if body_ else plate('cursor',[rrect(.72,1.1,.02,2)],.01,.002,ph,F,1,(-GW/2+1.4,y+.42,.14)); o.visible_shadow=False
# ---- the deck: the keyboard in its bay, which steps in around the space bar, and a lamp that says it is on
D=empty('deck',(0,YF-(STRIP+2.5*U)*math.cos(DA),ZD-(STRIP+2.5*U)*math.sin(DA)),(DA,0,0)); D.parent=T
places_,KW=places(KEYS); PASS=keys_apart(places_); pushed=() if layer in ('all','text','on','off','slide') else ('Space',) if layer=='down' else [n for n,i in PASS.items() if i==int(which)]
def bay(e):
    """the outline of the bay, e wider all around"""
    x,_,w,_,_=places_['Space']; l,r_=(x-w/2)*U-e,(x+w/2)*U+e; W2,t,m,b=KW*U/2+e,2.5*U+e,-1.5*U-e,-2.5*U-e; q=[(-W2,m),(l,m),(l,b),(r_,b),(r_,m),(W2,m),(W2,t),(-W2,t)]; return rounded([(*p,.12+max(0,e)*.6) for p in q],6)
caps=mat('caps',lin('41322A'),rough=.36,coat=.15,rvar=.05,bump=.05,bscale=34); more=mat('more',lin('7A6250'),rough=.36,coat=.15,rvar=.05,bump=.05,bscale=34); ink=mat('ink',lin('F6EBD2'),rough=.5)
hole=plate('hole',[bay(.06)],2.2,.0,blk,D,1); hole.hide_render=True
b=body.modifiers.new('bay','BOOLEAN'); b.object=hole; b.operation='DIFFERENCE'; b.solver='EXACT'; plate('floor',[bay(.3)],.1,.01,blk,D,1,(0,0,-.95)); plate('edge',[bay(.2),bay(.05)[::-1]],.2,.07,clean,D,4,(0,0,.03))
keyboard(KEYS,U,D,caps,more,red,ink,pushed,-.28,mob)
wl=mat('pilot',lin('FFB43C') if lit else lin('5A2A0A'),rough=.2,coat=1,emis=(1,.55,.12,1),estr=3 if lit else 0); X,Y=(KW/2+places_['Space'][0]+places_['Space'][2]/2)*U/2+.1,-2*U-.1
lathe('pr',[(.24,.0),(.24,.1),(.31,.14),(.38,.08),(.38,0)],steel,D,(X,Y,0),n=64); lathe('pilot',[(0,.22),(.12,.2),(.21,.12),(.24,.02)],wl,D,(X,Y,0),n=48)
# ---- the top: the slot and louvres that let the heat out
SY=YT+2.0; top_at=lambda y: ZT-.35*(y-YT)/(YB-YT)
cutter=box('cut',(5.5,.9,6),.05,blk,T,(0,SY,ZT-2)); cutter.hide_render=True; b=body.modifiers.new('slot','BOOLEAN'); b.object=cutter; b.operation='DIFFERENCE'; b.solver='EXACT'
plate('lip',[rrect(6.7,1.9,.5,10),rrect(5.35,.62,.12,6)],.5,.15,blk,T,5,(0,SY,top_at(SY)+.16)); box('dark',(5.4,.7,.1),.01,blk,T,(0,SY,ZT-4.5))
for sx in (-1,1):
    for i in range(6): box('louvre',(.34,2.7,.16),.07,blk,T,(sx*(BW/2-(1.4 if mob else 1.9)-i*(.5 if mob else .62)),SY+.6,top_at(SY+.6)+.0),(-.05,0,0))
UP=1.72; slide_at=(0,SY,top_at(SY)+.4+UP)          # the middle of the slide: the name stands just above the lip
def standing(k): return card(k,T,slide_at,(math.pi/2-math.radians(3),0,0))
if layer in ('all','slide'): sl=standing(which)
if layer=='text': sl=slide('cape-gold',T,(0,SY,top_at(SY)+.4+1.3),(math.pi/2-math.radians(3),0,0),glow=.32,trans=.1)
# ---- light and camera
sun('key',(.55,.75,-.95),3.1,1.0,(1,.955,.89)); area('soft',(-30,-30,44),(0,0,8),30,6500,(.96,.98,1)); area('rim',(30,22,34),(0,2,12),14,6500,(1,.97,.93)); w_=area('window',(-34,-40,40),(0,0,10),20,5200,(1,1,1),size_y=30)
f_=set(o for o in s.objects if o.type=='MESH'); only(w_,[glass]); 
if lit:                                                    # the lit glass on the deck and the hood
    g_=area('lamp',(0,0,0),(0,0,-1),GW*.9,360,(1,.985,.95),size_y=GH*.9); only(g_,[o for o in f_ if not o.name.startswith(('cap-','print-','floor'))]); g_.parent=F; g_.location=(0,0,.3); g_.rotation_euler=(math.pi,0,0); glass.visible_shadow=True
LIFT=ZD-4.3; OLD=2 if mob else .8; DOWN=(H/W-OLD)/2      # the taller picture has all its new room below
cam=camera((0,-88,33+LIFT),(.1,0,9.2+LIFT),98,shift=(.045,.03-DOWN)) if not mob else camera((0,-88,36+LIFT),(.75,0,10.6+LIFT),183,shift=(0,-DOWN))
g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin('1746D6' if layer=='text' else '8CCBF2'),rough=.9,spec=.1),None,1,(0,0,-.06)); g.is_shadow_catcher=True
if layer=='slide':
    for o in s.objects:
        if o.type=='MESH' and o.parent!=sl: o.visible_camera=False
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update()
v=lambda o,p:(lambda c:[c.x,1-c.y])(world_to_camera_view(s,cam,o.matrix_world@Vector(p))); quad=lambda o,w,h,z:[v(o,(i*w/2,j*h/2,z)) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))]
def window(o,*p):                                           # render only this part of the picture
    q=[v(o,i) for i in p]; b=s.render; b.use_border=True; b.use_crop_to_border=False; m=.02; b.border_min_x=max(0,min(i[0] for i in q)-m); b.border_max_x=min(1,max(i[0] for i in q)+m); b.border_min_y=max(0,1-max(i[1] for i in q)-m); b.border_max_y=min(1,1-min(i[1] for i in q)+m)
def around(n):
    """four corners around what a push of this key can change: from the far edge of its top down to where the next row hides it"""
    x,y,w,r,p=places_[n]; near=-.45 if r>2 else -.1; return [v(D,((x+i*(w/2+.16))*U,(y+j)*U,k*U)) for i,j,k in ((-1,.52,.69),(1,.52,.69),(1,-.55,near),(-1,-.55,near))]
if layer=='slide': window(sl,*[(i*2.5,j*2.5,k*.1) for i in (-1,1) for j in (-1,1) for k in (-1,1)])
if layer in ('down','keys'): window(D,*[(i*(KW/2+.3)*U,j*2.8*U,k*U) for i in (-1,1) for j in (-1,1) for k in (-.3,1)])
if layer=='on':
    lz=top_at(SY)+.4; json.dump(dict(size=[W,H],pilot=v(D,(X,Y,.1)),glass=quad(F,GW,GH,.12),round=r_/GW,keys={n:dict(at=around(n),top=[v(D,((x+i*w/2)*U,(y+j/2)*U,.2*U)) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))],pic=PASS[n]) for n,(x,y,w,r,p) in places_.items()},slot=[v(T,(x,SY-.24,lz)) for x in (-3.2,3.2)]),open(out.replace('.png','.json'),'w'))
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=8)
