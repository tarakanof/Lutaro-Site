"""Plum section, white balance follow: the camera from behind. Turn its dial to another Picture Profile, the rear screen shows that
profile's picture, and the red bead under the glass runs to that profile's white balance.
usage: python follow.py out.png W H samples [desktop|mobile] [all|base|bead|only|glass|before|dial|phone] [progress]
all is the whole scene at progress 0 (PP1, 5700 K) or 1 (PP3, 7800 K). The page moves the parts itself, so they come one by one:
base has no bead, no glass and a bare dial; bead is base with the bead, only is the bead alone; glass is base with the glass tube;
before is base with the first picture on the screen; dial is the top of the dial seen straight on, in even light.
phone is the iPhone on the table beside the camera, with the shadows of both but not the camera itself, on a larger picture (EXT). It also writes
out-obj.png, the same without shadows, and out.json: where the picture and the screen of the phone are.
Next to base it writes base.json: the camera, the dial's place and the bead's places, for follow_pack.py."""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *; from bpy_extras.object_utils import world_to_camera_view
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); mob='mobile' in sys.argv[5:6]; layer=sys.argv[6] if len(sys.argv)>6 else 'all'; at=float(sys.argv[7]) if len(sys.argv)>7 else 1.
s=reset(); world((1,.88,.92,1),.34)
T=empty('T')      # what is only on the back hangs on this one
def cut(o,c):
    c.hide_render=True; b=o.modifiers.new('c','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
# ---- the body is toaster(), turned round and made larger. Its back lies in xy and faces +z, the deck faces +y, the middle is at 0.
# U: how much larger. TALL: the leather of the phones' camera is higher, so it can stand upright. SEAM_, FOOT_: where the leather ends
U,TALL=(38/BW,9.8) if mob else (54/BW,0); mid=(B0+DECK+TALL)/2; toy=empty('toaster',(0,-mid*U,-BD/2*U),Matrix(((-1,0,0),(0,0,1),(0,1,0))).to_euler()); toy.scale=(U,U,U); toaster(toy,0,(),PLUM,U,TALL)
SEAM_,FOOT_=(SEAM+TALL-mid)*U,(FOOT-mid)*U; LEATHER=-.125*U
ivory,steel,satin,blk,ink=[bpy.data.materials[n] for n in ('clean','steel','satin','blk','ink')]; ink=mat('print',lin('3A1230'),rough=.45); rub=mat('rub',(.02,.016,.02,1),rough=.75); red=mat('red',lin('E5341A'),rough=.25,coat=.6)
# screen x y w h; dial x y radius; eyepiece; scale x y length; buttons. The scale lies in the enamel. On phones that strip is too short, so there the leather carries a plate of enamel
if mob: SCR=(-7.0,4.55,13.2,8.8); DI=(9.7,4.1,4.6); EYE=(-10.4,13.65,7.6,4.0); SC=(0,-7.6,24.); PL=(0,-8.0,30.1,10.4); BT=[(2.6,13.65),(6.6,13.65),(10.6,13.65)]
else: SCR=(-12.1,-4.05,15.1,10.1); DI=(15.3,-4.3,5.1); EYE=(-16.2,8.95,9.2,5.2); SC=(5.3,7.6,28.); PL=None; BT=[(3.0,-.2),(3.0,-4.3),(3.0,-8.4)]
GX,GY,GL=SC; GW=1.5 if mob else 1.3; Z=.3 if mob else 0.; ZT=Z if mob else LEATHER; NUM=1.7 if mob else 1.5
if mob: inl=plate('inlay',[rrect(PL[2],PL[3],1.3,16)],.6,.06,ivory,T,3,(PL[0],PL[1],Z-.3)); plate('frame',[rrect(PL[2]+.55,PL[3]+.55,1.5,16),rrect(PL[2]-.02,PL[3]-.02,1.3,16)],.62,.12,steel,T,4,(PL[0],PL[1],Z-.22))
gc=plate('gcut',[rrect(GL+2*GW,2*GW,GW-.001,16)],6,.01,blk,T,1,(GX,GY,0))
for o in (inl,bpy.data.objects['lower']) if mob else (bpy.data.objects['upper'],): cut(o,gc)
if not mob:                                                # the paint is worn at the edge of the deck, not around the scale
    e=bpy.data.materials['enamel'].node_tree; x=[n for n in e.nodes if n.type=='MIX'][0]; k=x.inputs[0].links[0].from_socket; o=e.nodes.new('ShaderNodeSeparateXYZ'); e.links.new(e.nodes.new('ShaderNodeTexCoord').outputs['Object'],o.inputs[0])
    g=e.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.75; e.links.new(o.outputs[2],g.inputs[0]); t=e.nodes.new('ShaderNodeMath'); t.operation='MULTIPLY'; e.links.new(k,t.inputs[0]); e.links.new(g.outputs[0],t.inputs[1]); e.links.new(t.outputs[0],x.inputs[0])
plate('grim',[rrect(GL+2*GW+.62,2*GW+.62,GW+.31,16),rrect(GL+2*GW-.02,2*GW-.02,GW-.012,16)],.26,.1,steel,T,4,(GX,GY,Z+.06))
def capsule(name,r,m,sgn,loc,n=24,k=28):      # half a round-ended tube: sgn -1 is the groove, 1 the glass over it
    v=[];f=[]; X=[(-GL/2-r*math.cos(math.pi/2*i/k),r*math.sin(math.pi/2*i/k)) for i in range(k+1)]; X+=[(-x,q) for x,q in reversed(X)]
    for x,q in X:
        for j in range(n+1): a=math.pi*j/n; v.append((x,-q*math.cos(a),sgn*q*math.sin(a)))
    for i in range(len(X)-1):
        for j in range(n): f.append((i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=obj(name,me,m,T); o.location=loc; smooth(o,70); return o
pm=mat('pipe',rough=.34,coat=.3,rvar=.04); nd=pm.node_tree.nodes; lk=pm.node_tree.links; tc=nd.new('ShaderNodeTexCoord'); sx=nd.new('ShaderNodeSeparateXYZ'); mr=nd.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-GL/2; mr.inputs['From Max'].default_value=GL/2; rp=nd.new('ShaderNodeValToRGB'); el=rp.color_ramp.elements
while len(el)<5: el.new(.5)
for e,(p,h) in zip(el,((0,'EE7C10'),(.2,'F59E33'),(.43,'EFD3A0'),(.62,'BFD0F2'),(1,'2F6BE8'))): e.position=p; e.color=lin(h)
lk.new(tc.outputs['Object'],sx.inputs[0]); lk.new(sx.outputs[0],mr.inputs[0]); lk.new(mr.outputs[0],rp.inputs[0]); q=nd['Principled BSDF']; lk.new(rp.outputs[0],q.inputs['Base Color']); lk.new(rp.outputs[0],q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value=.22
capsule('pipe',GW+.02,pm,-1,(GX,GY,Z))
gl=bpy.data.materials.new('glass'); gl.use_nodes=True; n=gl.node_tree.nodes; l=gl.node_tree.links; n.clear(); o_=n.new('ShaderNodeOutputMaterial'); tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.97,.98,1,1); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.05; fz=n.new('ShaderNodeFresnel'); fz.inputs[0].default_value=1.62; mx=n.new('ShaderNodeMixShader'); lim=n.new('ShaderNodeMath'); lim.operation='MINIMUM'; lim.inputs[1].default_value=.1; l.new(fz.outputs[0],lim.inputs[0]); l.new(lim.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(g.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o_.inputs[0])
tube_=capsule('tube',GW-.03,gl,1,(GX,GY,Z+.05)); tube_.scale=(1,1,.85); tube_.visible_shadow=False
K=lambda k: GX-GL/2+GL*(k-2500)/7400; rest=lambda k: (K(k),GY,Z-.28)
bead=lathe('beadp',[(1.02*math.sin(math.radians(a)),-1.02*math.cos(math.radians(a))) for a in range(0,181,4)],red,T,rest(5700+2100*at),n=96); smooth(bead,80)
for k in (2500,4000,5500,7000,8500,9900): big=k in (2500,9900); box('tick',(.17,.85 if big else .55,.05),.01,ink,T,(K(k),GY+GW+.86+(.15 if big else 0),Z+.02))
for k in (2500,9900): text('num',f'{k} K',NUM,ink,T,(K(k),GY+GW+1.62+NUM*.35,Z+.02),depth=.01,font=DIN)      # each stands on its mark
# ---- the two labels: one row, one baseline, parallel to the scale, each hanging from its mark
TAPE=.98
def tape(body_,x,y,side):
    t=text('tl',body_,1.42*TAPE,mat('tw',lin('F4F1EC'),rough=.6),T,(0,0,ZT+.17),depth=.02,font='/System/Library/Fonts/Supplemental/Andale Mono.ttf'); w=t.dimensions.x+1.1; cx=x+side*(w/2-.55); t.location=(cx,y-.05*TAPE,ZT+.17)
    plate('tape',[rrect(w,2.05*TAPE,.12,4)],.1,.03,mat('tb',lin('17131A'),rough=.28,coat=.5,rvar=.08),T,2,(cx,y,ZT+.08)); return cx,w
TY=GY-3.95 if mob else SEAM_-1.6; tape('COASTLINE 5700 K',K(5700),TY,-1); tape('CAPE GOLD 7800 K',K(7800),TY,.2 if mob else .35)
for k in (5700,7800): h=(GY-GW-.4)-(TY+1.02*TAPE); box('lead',(.2,h,.3),.01,red,T,(K(k),GY-GW-.4-h/2,Z-.1))
# ---- rear screen
x,y,w,h=SCR; plate('scrframe',[rrect(w+2.0,h+2.0,1.1,12)],1.1,.28,blk,T,4,(x,y,.1)); plate('scrrim',[rrect(w+2.5,h+2.5,1.3,12),rrect(w+1.9,h+1.9,1.1,12)],.7,.14,steel,T,4,(x,y,-.05))
PP=1 if layer=='before' or at<.5 else 3; sm=bpy.data.materials.new('scr'); sm.use_nodes=True; t=sm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img('film-cape-gold.jpg' if PP==3 else 'film-coastline.jpg'); q=sm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.01,.01,.01,1); q.inputs['Roughness'].default_value=.12; q.inputs['Specular IOR Level'].default_value=.25; sm.node_tree.links.new(t.outputs[0],q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value=1.
me=bpy.data.meshes.new('scr'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
obj('scr',me,sm,T).location=(x,y,.67); text('scrt','PP%d'%PP,3.3,mat('scrt',(0,0,0,1),rough=1,emis=(1,1,1,1),estr=1.),T,(x-w/2+3.5,y-h/2+1.95,.7),depth=.002,font=DIN)
# ---- mode dial
NAMES=('PP1','PP2','PP3','PP4','PP5','PP6','PP10','PP11')
DR=DI[2]; DH=1.9                                        # the top of the dial is flat, ring of grooves and all, so the page can turn a flat picture of it
def dial(parent,bare):
    lathe('well',[(DR+.75,.0),(DR+.75,.16),(DR+.62,.24),(DR+.42,.22),(DR+.42,-.4)],steel,parent,n=160)
    lathe('skirt',[(DR-.1,0),(DR-.1,DH-.4),(DR-.18,DH-.12),(DR-.3,DH-.03),(0,DH-.03)],rub,parent,n=160)
    turn=empty('turn',(0,0,DH),(0,0,math.radians(90*at))); turn.parent=parent
    if bare:                                                # only its light and shade are used: grey card where the names go, plain metal where the grooves go
        lathe('card',[(0,0),(DR*.85,0)],mat('card',(.5,.5,.5,1),rough=.6),turn,n=160); lathe('ring',[(DR*.85,0),(DR-.02,0),(DR,-.04)],mat('plain',(.62,.6,.6,1),rough=.42,metal=1),turn,n=160); return
    lathe('card',[(0,0),(DR*.85,0)],mat('dface',lin('241019'),rough=.5,rvar=.06),turn,n=160)
    n,k=72,10; v=[]; f=[]                                   # 72 grooves: a quarter turn looks like none
    for q in (.84,.87,.93,1.0):
        for i in range(n*k): c=.5-.5*math.cos(2*math.pi*i/k); g_=min(1,(q-.84)/.05); a=2*math.pi*i/(n*k); rr=DR*q-(.13*c if q==1 else 0); v.append((rr*math.cos(a),rr*math.sin(a),.02-.26*c*g_))
    m_=n*k
    for j in range(3):
        for i in range(m_): f.append((j*m_+i,(j+1)*m_+i,(j+1)*m_+(i+1)%m_,j*m_+(i+1)%m_))
    me=bpy.data.meshes.new('grooves'); me.from_pydata(v,[],f); smooth(obj('grooves',me,satin,turn),60)
    lathe('thin',[(DR*.815,.0),(DR*.815,.03),(DR*.84,.03),(DR*.84,0)],steel,turn,n=160); lathe('cap',[(0,.05),(DR*.24,.05),(DR*.28,.0)],satin,turn,n=96); lathe('capr',[(DR*.28,.0),(DR*.285,.03),(DR*.30,.03),(DR*.305,0)],blk,turn,n=96)
    for i,nm in enumerate(NAMES):
        a=-math.pi/4*i; rr=DR*.655; text('dl',nm,DR*(.345 if len(nm)==3 else .30),mat('dt',lin('F6EFE2'),rough=.5),turn,(-rr*math.sin(a),rr*math.cos(a),.01),(0,0,a),depth=.004,font=DIN)
        b=a-math.pi/8; box('dot',(.12,DR*.12,.012),.002,mat('dt',lin('F6EFE2'),rough=.5),turn,(-(DR*.73)*math.sin(b),(DR*.73)*math.cos(b),.01),(0,0,b))
tri=lambda S:[(-S*.62,S*.5),(0,-S*.5),(S*.62,S*.5)]
DZ=.05; e=empty('dial',(DI[0],DI[1],DZ)); e.parent=T; dial(e,layer not in ('all','dial')); plate('mark',[tri(1.3)],.3,.06,red,T,2,(DI[0],DI[1]+DR+.98,.1))
# ---- eyepiece and buttons
x,y,w,h=EYE; plate('cup',[rrect(w,h,1.6,12),rrect(w-2.6,h-2.4,.8,12)],2.2,.55,rub,T,5,(x,y,.9)); plate('cupb',[rrect(w+.5,h+.5,1.8,12)],.5,.12,steel,T,3,(x,y,.0)); plate('eye',[rrect(w-2.2,h-2.0,.8,12)],.1,.02,mat('eye',lin('1B1030'),rough=.05,coat=1),T,2,(x,y,.5))
for bx,by in BT: lathe('btw',[(1.5,0),(1.5,.2),(1.36,.3),(1.2,.26)],steel,T,(bx,by,-.02),n=64); lathe('bt',[(0,.62),(.8,.6),(1.05,.5),(1.12,.3),(1.12,0)],satin,T,(bx,by,.0),n=64)
# ---- light and camera
sun('key',(.55,-.75,-.85),3.4,.8,(1,.94,.86)); area('soft',(-22,38,52),(0,0,0),30,5200,(1,.95,.93)); area('rim',(34,40,12),(8,4,-4),14,7000,(1,.85,.9)); area('strip',(6,50,40),(6,6,0),52,9500,(1,.99,.97),size_y=3.4); area('low',(0,-46,40),(0,-4,0),26,2200,(1,.9,.95))
only(area('streak',(6,52,36),(GX,GY,0),58,22000,(1,1,1),size_y=7),[tube_])
cam=camera((3,22,76),(-.3,-.1,-1.5),64,roll=180+11) if mob else camera((5,25,76),(-.2,1.0,-2),48.5,roll=180+14)
if layer!='all':
    if layer!='glass': tube_.hide_render=True
    if layer not in ('bead','only'): bead.hide_render=True
if layer=='phone':                                         # the camera lies on its front: the table is as far down as its body is deep
    from iphone import *
    EXT,mm,at_,turn_=((-.02,-.06,1.3,2.8),.6,(10,-74),17) if mob else ((-.06,-.25,1.74,2.12),.36,(54.5,-17),23)      # the picture, in widths and heights of the others; units to a millimeter; where and how the phone lies
    floor=-BD*U; e=empty('phone',(at_[0],at_[1],floor),(0,0,math.radians(turn_))); lean=empty('lean',(0,-HIGH/2*mm,0),(0,0,0)); lean.parent=e; ph=empty('mm',(0,HIGH/2*mm,0)); ph.scale=(mm,mm,mm*.65); ph.parent=lean
    before_=set(s.objects); iphone(ph); parts_=set(s.objects)-before_; c_=Vector((at_[0],at_[1],floor+4))
    only(area('rail',c_+Vector((-46,16,60)),c_,40,3750,(1,.97,.96)),[o for o in parts_ if o.type=='MESH' and o.name[:5]!='glass']).data.use_shadow=False
    w_=(Vector((72,-22,62)),Vector((30,30,0))) if mob else (Vector((71,25,74)),Vector((35,53,0))); only(area('window',c_+w_[0],c_+w_[1],60,3150,(1,.97,.96),size_y=70),[o for o in parts_ if o.name[:5]=='glass'])      # what the glass mirrors, and nothing else
    for n_ in ('soft','rim','strip','low'): only(bpy.data.objects[n_],[o for o in s.objects if o.type=='MESH' and o.name[:5]!='glass'])
    g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin('451031'),rough=.9,spec=.1),None,1,(0,0,floor-.06)); g.is_shadow_catcher=True
    for o in s.objects:
        if o.type=='MESH' and o not in parts_ and o!=g: o.visible_camera=False
    x0,y0,x1,y1=EXT; W0,H0=W,H; W,H=round((x1-x0)*W0),round((y1-y0)*H0); cam.data.lens*=W0/W; cam.data.shift_x=((x0+x1)/2-.5)*W0/W; cam.data.shift_y=-((y0+y1)/2-.5)*H0/W
if layer=='only':
    for o in s.objects:
        if o.type=='MESH' and o!=bead: o.visible_camera=False
if layer=='dial':                                           # straight on, even light, no neighbours
    for o in list(s.objects):
        if o.type=='LIGHT' or o.type=='MESH' and not (o.parent and o.parent.name.startswith('turn')): o.hide_render=True
    world((1,1,1,1),1); cam=camera((DI[0],DI[1],40),(DI[0],DI[1],0),50); cam.rotation_euler=(0,0,0); cam.data.type='ORTHO'; cam.data.ortho_scale=2*DR
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update()
v=lambda p:(lambda c:[c.x,1-c.y])(world_to_camera_view(s,cam,Vector(p)))
def window(*p):                                             # render only this part of the picture
    q=[v(i) for i in p]; b=s.render; b.use_border=True; b.use_crop_to_border=False; m=.012; b.border_min_x=min(i[0] for i in q)-m; b.border_max_x=max(i[0] for i in q)+m; b.border_min_y=1-max(i[1] for i in q)-m; b.border_max_y=1-min(i[1] for i in q)+m
x,y,w,h=SCR
if layer=='before': window(*[(x+i*w/2,y+j*h/2,.7) for i in (-1,1) for j in (-1,1)])
if layer in ('bead','only','glass'): window(*[(GX+i*(GL/2+GW),GY+j*GW,Z+k) for i in (-1,1) for j in (-1,1) for k in (0,1.4)])
if layer=='base':
    m=cam.matrix_world; json.dump(dict(size=[W,H],lens=cam.data.lens/36,pos=list(m.translation),rot=[list(r) for r in m.to_3x3()],dial=[DI[0],DI[1],DZ+DH],radius=DR,bead_radius=1.02,screen=[v((x+i*w/2,y+j*h/2,.67)) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))],
        tube=[v((GX+i*(GL/2+GW),GY+j*GW,Z)) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))],bead=[[v(rest(5700+2100*i/8)),(m.inverted()@Vector(rest(5700+2100*i/8))).z] for i in range(9)],marks=[v((K(k),GY-GW-.45,Z+.03)) for k in (5700,7800)]),open(out.replace('.png','.json'),'w'))
if layer=='phone':
    q=[v(ph.matrix_world@Vector((i*SW/2,j*SH/2,THICK))) for i,j in ((-1,1),(1,1),(1,-1),(-1,-1))]; json.dump(dict(size=[W,H],ext=EXT,screen=q),open(out.replace('.png','.json'),'w'))
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=8)
if layer=='phone': g.hide_render=True; render(out[:-4]+'-obj.png',W,H,16,view='Khronos PBR Neutral',transparent=True,bounces=1)
