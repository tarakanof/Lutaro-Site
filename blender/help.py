"""The help section and the pages around it: one object for every topic, and one for the band of each page.
usage: python help.py out.png W H samples <scene>      (transparent, with its own shadow)
topics, named as in src/lib/help.mjs: start connect fix camera library pro more      bands: cameras letter
The computer on the Profile format page is viewer.py's. The help home's own object is patient.py"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *
out,W,H,SPP,what=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(); world((.95,.98,1,1),.44); r_=math.radians; V=Vector
MONO='/System/Library/Fonts/Supplemental/Andale Mono.ttf'
CORAL,COBALT,TEAL,YELLOW='F4573A','1E48C8','12A79C','F2B32B'
def paint(name,h,**k): return mat(name,lin(h),rough=k.pop('rough',.34),coat=k.pop('coat',.45),rvar=.06,**k)
def film(k,parent,loc,rot,size=1.):
    """a mounted slide, a little brighter than the room"""
    e=slide(k,parent,loc,rot,glow=.32,trans=.1); e.scale=(size,)*3; return e
def tape(body,size,parent,loc,rot):
    """a word on embossing tape"""
    e=empty('tape',loc,rot); e.parent=parent
    t=text('label',body,size,mat('lw',lin('F4F1EC'),rough=.6),e,(0,0,.07),depth=.02,font=MONO); plate('strip',[rrect(t.dimensions.x+size*.85,size*1.55,.1,4)],.08,.025,mat('lb',lin('17131A'),rough=.28,coat=.5,rvar=.08),e,2)
def crate(color,inner,size,parent=None):
    """an open box of painted card, open at the top"""
    k=mat('k'+color,lin(color),rough=.62,bump=.1,bscale=34,rvar=.06); d=mat('i'+color,lin(inner),rough=.75,bump=.1,bscale=30); bw,bd,bh=size; t_=.16; side=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
    for x in (-1,1): plate('side',[rrect(bd,bh,.12,4)],t_,.05,k,parent,2,(x*bw/2,0,bh/2+.05),side)
    for y in (-1,1): plate('end',[rrect(bw+t_,bh,.12,4)],t_,.05,k,parent,2,(0,y*bd/2,bh/2+.05),(math.pi/2,0,0))
    plate('floor',[rrect(bw,bd,.1,3)],t_,.03,d,parent,1,(0,0,.12)); return k
def envelope(parent,loc,rot,w=9.,h=6.,seal=True,size=1.):
    """seen from the front (+z): the flap, or the side with the stamp"""
    e=empty('env',loc,rot); e.parent=parent; e.scale=(size,)*3; pa=mat('paper',lin('F6EFE0'),rough=.75,bump=.1,bscale=40,rvar=.04); pb=mat('paper2',lin('EFE4CE'),rough=.75,bump=.1,bscale=40)
    plate('env',[rrect(w,h,.22,6)],.3,.1,pa,e,3)
    if seal:
        plate('flap',[[(-w/2+.12,h/2-.1),(-.5,-.35),(0,-.6),(.5,-.35),(w/2-.12,h/2-.1)]],.07,.03,pb,e,2,(0,0,.18)); wax=paint('wax',CORAL,rough=.3); n=48
        plate('seal',[[((1.12+.07*math.sin(5*a)+.05*math.sin(3*a+1))*math.cos(a),(1.12+.07*math.sin(5*a)+.05*math.sin(3*a+1))*math.sin(a)) for a in [2*math.pi*i/n for i in range(n)]]],.3,.12,wax,e,4,(0,-.55,.32)); glyph('a',2.7,.1,.03,paint('wax2','C93A20'),e,(0,-.55,.5))
    else:
        st=mat('stamp',lin('F9F6EE'),rough=.7); plate('st',[rrect(1.7,2.0,.06,3)],.04,.01,st,e,1,(w/2-1.35,h/2-1.45,.17)); f=plate('sti',[rrect(1.35,1.65,.04,3)],.03,.005,paint('stc',CORAL,rough=.6),e,1,(w/2-1.35,h/2-1.45,.19)); glyph('sa',2.1,.03,.008,st,e,(w/2-1.35,h/2-1.45,.215))
        ink=mat('inkb',lin('26305E'),rough=.6)
        for i,(x,l) in enumerate(((-.35,4.6),(-.75,3.8),(.1,2.3))): box('ln',(l,.16,.03),.01,ink,e,(-1.9+l/2,.1-i*.75,.17))
    return e
def screen(P,name):
    """what the phone shows: a capture of the app"""
    from iphone import SW,SH,ROUND,THICK
    m=bpy.data.materials.new('scr'); m.use_nodes=True; n=m.node_tree.nodes; p=n['Principled BSDF']; p.inputs['Base Color'].default_value=(.01,.01,.01,1); p.inputs['Roughness'].default_value=.15; t=n.new('ShaderNodeTexImage'); t.image=img(name); m.node_tree.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1
    me=bpy.data.meshes.new('scr'); q=[(x,y,THICK+.05) for x,y in rrect(SW,SH,ROUND-2.6,12)]; me.from_pydata(q,[],[tuple(range(len(q)))]); u=me.uv_layers.new()
    for lp in me.loops: x,y,_=q[lp.vertex_index]; u.data[lp.index].uv=(.5+x/SW,.5+y/SH)
    return obj('scr',me,m,P)
def light(k=1.):
    sun('key',(.62,.8,-1.0),3.5*k,1.4,(1,.955,.89)); area('soft',(-46,-50,46),(-4,0,8),40,9500*k,(1,.98,.96)); area('strip',(26,-52,30),(8,0,8),9,7000*k,(1,1,1),size_y=44); area('kick',(34,36,34),(5,0,12),16,8000*k,(.95,1,1)); area('back',(-34,40,30),(-5,0,8),16,6000*k,(1,1,1))
def ground(h): g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin(h),rough=.9,spec=.1),None,1,(0,0,-.06)); g.is_shadow_catcher=True
def view(loc,at,lens): return camera(loc,at,lens)
GROUND='D9DDE2'
if what=='start':                                          # the first slide jumps out, still warm
    T=empty('T',(0,0,0),(0,0,r_(14))); toaster(T,hot=(1,)); film('cape-gold',T,(SX[1]+.5,.4,TOP+5.7),(r_(80),r_(-13),r_(-4)),1.3)
    view((-5,-92,40),(2.4,0,10.6),84)
if what=='connect':                                        # the camera's own signal, and the phone that hears it
    from iphone import *
    T=empty('T',(-5,3,0),(0,0,r_(16))); toaster(T,hot=()); S=empty('signal',(SX[1],.55,TOP)); S.parent=T; wire=mat('wire',lin('F7B51E'),rough=.3,coat=.4)
    tube('stem',[(0,0,-2),(0,0,2),(0,0,5.2)],.3,wire,S); lathe('ball',[(1.1*math.sin(math.pi*i/24),-1.1*math.cos(math.pi*i/24)) for i in range(25)],wire,S,(0,0,5.6),n=64)
    for r in (3.4,5.9): tube('arc',[(r*math.sin(r_(a)),0,5.6+r*math.cos(r_(a))) for a in range(-48,49,8)],.55,wire,S)
    P=empty('phone',(12.6,-7,.1),(r_(80),0,r_(-20))); P.scale=(.115,)*3; U=empty('up',(0,HIGH/2,0)); U.parent=P; iphone(U); screen(U,'phone-camera.png')
    view((-2,-92,40),(2.2,0,10.6),78)
if what=='fix':                                            # upside down and shaken, like every toaster
    T=empty('T',(4,0,25.5),(r_(-4),r_(196),r_(10))); toaster(T,hot=()); film('october',None,(-4.4,-2.5,5.6),(r_(66),r_(24),r_(15)),1.15); film('coastline',None,(4.6,-4,.5),(r_(4),r_(2),r_(-28)),1.15)
    cr=mat('crumb',lin('C98A3C'),rough=.8,bump=.6,bscale=6); rn=random.Random(4)
    for i in range(26): b=box('cr',tuple(rn.uniform(.25,.7) for _ in range(3)),.1,cr,None,(rn.gauss(-.5,4.6),rn.gauss(-3,2.6),.2+(rn.random()<.4)*rn.uniform(1,8)),(rn.random()*3,rn.random()*3,rn.random()*3),seg=2)
    view((-4,-92,34),(2.4,0,12.6),78)
if what=='camera':                                         # slot 3, going in
    T=empty('T',(0,0,0),(0,0,r_(-24))); toaster(T,lever=.45,hot=(2,),look=AMBER); film('blue-hour',T,(SX[2],.52,TOP+2.2),(math.pi/2,r_(-2),0),1.06)
    view((4,-86,60),(1.6,0,8.2),88)
if what=='library':
    B=empty('box',(0,0,0),(0,0,r_(-26))); crate(YELLOW,'C98A12',(6.0,8.6,3.7),B); tape('MINE',1.15,B,(0,-4.43,2.0),(math.pi/2,0,0))
    ks=('tulip-velvet','window-light','coastline','meadow','deep-water','october','northern','cape-gold')
    for i,k in enumerate(ks): film(k,B,(.1*math.sin(i*2.3),-2.7+i*.86,2.9+(1.0 if i==0 else .0)+(.9 if i==4 else 0)+.1*math.sin(i*3.1)),(math.pi/2-r_(13+1.5*math.sin(i*1.7)),0,r_(1.4*math.sin(i*4.1))))
    st=mat('string',lin('F1EADB'),rough=.8)
    for i,(c,x,y,z,a,sx) in enumerate(((CORAL,3.12,-1.5,1.5,8,0),(TEAL,3.12,1.0,1.1,-6,4),(COBALT,3.12,3.2,1.6,5,7))):
        L=empty('tag',(x+.18,y-2.2,z+1.0),(math.pi/2,r_(a),math.pi/2)); L.parent=B; k=paint('tag'+c,c,rough=.7,coat=0)
        n=24; plate('tag',[[(-1.0,-1.9),(1.0,-1.9),(1.0,1.2),(.45,1.8),(-.45,1.8),(-1.0,1.2)],[(.2*math.cos(-2*math.pi*j/n),1.25+.2*math.sin(-2*math.pi*j/n)) for j in range(n)]],.1,.03,k,L,2)
        tube('str',[(0,1.25,.1),(.12,2.0,.12),(.0,2.6,-.1),(-.1,2.9,-.6)],.055,st,L)
    view((0,-62,44),(1.0,0,3.3),158)
if what=='pro':                                            # the phone works from the pocket
    den=mat('denim',lin('2C4A78'),rough=.85,bump=.35,bscale=30,spec=.2); n=den.node_tree.nodes; l=den.node_tree.links; c=n.new('ShaderNodeTexCoord'); wv=n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=3.4; wv.inputs['Distortion'].default_value=1.2; mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,r_(52)); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.5; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin('223C68'); mx.inputs[7].default_value=lin('5E82B4'); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY'
    l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],wv.inputs[0]); l.new(c.outputs['Object'],no.inputs[0]); l.new(wv.outputs[1],ad.inputs[0]); l.new(no.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],mx.inputs[0]); l.new(mx.outputs[2],n['Principled BSDF'].inputs['Base Color'])
    thread=mat('thread',lin('E89B3C'),rough=.6); cop=mat('copper',(.8,.42,.22,1),rough=.3,metal=1)
    from iphone import *
    B=empty('pocket',(-4.5,0,.2),(r_(-6),0,r_(13))); w,h=12.4,12.6; stand=(math.pi/2,0,0)
    def shape(e): a,b=w/2-e,h/2-e; return [(-a,b),(-a,-b+2.7),(-a+.5,-b+2.2),(-.5,-b),(.5,-b),(a-.5,-b+2.2),(a,-b+2.7),(a,b)][::-1]
    def cloth(name,e,d,y,puff,hh=0):
        """a pocket, blown up a little by what is in it"""
        o=plate(name,[shape(e)],d,.12,den,B,3,(0,y,h/2+hh),stand); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.16; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
        for v_ in me.vertices: x,yy,_=v_.co; v_.co.z+=puff*max(0,1-(x/(w/2))**2)**.7*max(0,1-((yy-h*.22)/(h*.82))**2)**.7+.07*mn.noise(V((x*.7,yy*.7,1)))
        smooth(o,60); return o
    from mathutils import noise as mn
    cloth('back',.0,.35,.75,0); cloth('front',.0,.35,-.6,.75)
    puff=lambda x,y: .75*max(0,1-(x/(w/2))**2)**.7*max(0,1-((y-h*.22)/(h*.82))**2)**.7
    def seam(e,close=False):
        P_=[V(p) for p in shape(e)]; run=[]
        for a,b in zip(P_,P_[1:]):
            k=max(1,round((b-a).length/.62))
            for i in range(k): run.append((a+(b-a)*((i+.14)/k),a+(b-a)*((i+.86)/k)))
        for a,b in run: q=[(p.x,-.6-.19-puff(p.x,p.y),h/2+p.y) for p in (a,(a+b)/2,b)]; tube('st',[(q[0][0],q[0][1]+.03,q[0][2]),q[1],(q[2][0],q[2][1]+.03,q[2][2])],.075,thread,B,res=3)
    seam(.42); seam(.85)
    for i in range(18): x0=-w/2+.6+i*(w-1.2)/18; q=[(x,-.6-.2-puff(x,h/2-1.15),h-1.15) for x in (x0+.1,x0+.32,x0+.54)]; tube('st',q,.075,thread,B,res=3)
    for x in (-1,1): lathe('rivet',[(0,.2),(.2,.19),(.42,.12),(.46,0)],cop,B,(x*(w/2-.62),-.75-puff(x*(w/2-.62),h/2-.62),h-.62),stand,n=40)
    P=empty('phone',(.4,.4,10.4),(math.pi/2,r_(-5),0)); P.parent=B; P.scale=(.118,)*3; iphone(P,'E8E6E1')
    screen(P,'phone-lock.png')
    T=empty('T',(10.2,-1.5,0),(0,0,r_(-16))); T.scale=(.66,)*3; toaster(T,hot=(),look=PLUM,size=.66); film('morning-fog',T,(SX[2],.52,TOP+1.9),(math.pi/2,r_(1.5),0),1.1)
    view((-3,-92,32),(3.2,0,9.2),82)
if what=='more':
    B=empty('box',(-1.2,1,0),(0,0,r_(-22))); bw,bd,bh=9.4,7.6,6.2; k=crate(COBALT,'183A9C',(bw,bd,bh),B)
    plate('lid',[rrect(bw+.75,bd+.75,.35,6)],1.7,.22,k,B,4,(0,0,bh+.55)); steel=mat('steel',(.78,.78,.79,1),rough=.2,metal=1,rvar=.07); brass=mat('brass',(.86,.58,.2,1),rough=.24,metal=1,rvar=.08)
    plate('hasp',[rrect(1.9,3.6,.4,8)],.18,.05,steel,B,3,(0,-bd/2-.52,bh-.35),(math.pi/2,0,0))
    L=empty('lock',(0,-bd/2-1.15,bh-2.6),(0,r_(5),0)); L.parent=B; plate('body',[rrect(4.0,3.5,.7,14)],1.5,.3,brass,L,6,(0,0,-1.1),(math.pi/2,0,0)); tube('sh',[(-1.25,0,.3),(-1.25,0,1.3),(-.9,0,2.3),(0,0,2.75),(.9,0,2.3),(1.25,0,1.3),(1.25,0,.3)],.34,steel,L)
    blk=mat('blk',(.016,.016,.018,1),rough=.4); lathe('kh',[(0,.05),(.36,.05),(.36,0)],blk,L,(0,-.75,-.85),(math.pi/2,0,0),n=40); box('kh2',(.3,.06,1.0),.05,blk,L,(0,-.77,-1.4))
    envelope(None,(7.6,-3.4,2.75),(r_(72),0,r_(-14)),size=.92)
    view((-2,-72,44),(2.6,0,3.8),112)
if what=='cameras':                                        # the family
    for i,(x,y,z,k,look,hot) in enumerate(((-12.5,6,20,1,RED_LOOK,()),(12.4,4,-14,.86,AMBER,()),(1.2,-10,6,.6,PLUM,()))):
        T=empty('T%d'%i,(x,y,0),(0,0,r_(z))); T.scale=(k,)*3; toaster(T,hot=hot,look=look,size=k)
        for j,c in (((1,'coastline'),(2,'tulip-velvet')),((3,'blue-hour'),),((0,'cape-gold'),))[i]: film(c,T,(SX[j],.52,TOP+1.8),(math.pi/2,r_(1.8*(-1)**j),0),1.06)
    view((-3,-110,50),(0,0,7.2),62)
if what=='letter':                                         # the camera posts a letter
    T=empty('T',(-11,2,0),(0,0,r_(18))); toaster(T,hot=(2,))
    envelope(None,(2.6,-3.0,23.6),(r_(76),r_(-20),r_(6)),seal=False,size=1.15)
    c=empty('mb',(14.5,-3,0),(0,0,r_(-30))); c.scale=(1.35,)*3; bl=paint('mbx',COBALT); a_=2.5; hz=11.2; steel=mat('steel',(.78,.78,.79,1),rough=.2,metal=1,rvar=.07); wood=mat('wood',lin('8A5326'),rough=.5,rvar=.1,bump=.12,bscale=9); d_=paint('in','122C7A'); ang=range(0,181,6)
    arch=lambda r,b: [(-r,-b),(r,-b)]+[(r*math.cos(r_(a)),r*math.sin(r_(a))) for a in ang]
    plate('mb',[arch(a_,2.5),arch(a_-.25,2.25)[::-1]],8.6,.12,bl,c,4,(0,0,hz),(math.pi/2,0,0)); plate('end',[arch(a_-.1,2.4)],.2,.05,d_,c,2,(0,4.1,hz),(math.pi/2,0,0))
    D=empty('door',(0,-4.35,hz-2.45),(r_(-66),0,0)); D.parent=c; plate('door',[[(x*.98,y+2.5) for x,y in arch(a_,2.5)]],.24,.09,bl,D,3,(0,0,0),(math.pi/2,0,0)); glyph('g',6.2,.12,.04,mat('ivory',lin('F3EBDA'),rough=.4),D,(0,.18,2.6),(-math.pi/2,0,math.pi))
    fl=paint('flag',CORAL); box('fa',(.2,.45,4.2),.07,fl,c,(a_+.12,-1.4,hz+1.9)); box('fb',(.2,2.2,1.5),.1,fl,c,(a_+.12,-.55,hz+3.4)); box('post',(1.3,1.3,hz-2.4),.14,wood,c,(0,.4,(hz-2.4)/2)); box('foot',(4.4,4.4,.7),.2,wood,c,(0,.4,.35))
    view((-2,-112,46),(1.6,0,12.4),62)
light(); ground({'cameras':'CFE53A','letter':'F6B02C'}.get(what,GROUND))
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update(); render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=8)
