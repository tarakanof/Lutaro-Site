"""The camera that thinks it is a toaster. Invented and unbranded on purpose: four numbered slots, a lever, a browning dial."""
from kit import *; from flight import SX, TOP
RED=lin('E8391F'); PAPER=lin('ECEAE3')
LEVER=4.4                                                  # how far it goes down
# One camera, three paint jobs. A paint job is enamel, the undercoat that shows where it is worn, and leather. Everything else is the same.
RED_LOOK=dict(enamel='C42410',under='B98A5A',skin='5E0F0A')
AMBER=dict(enamel='CE8400',under='8A5A1C',skin='6B3206')
PLUM=dict(enamel='DCC9A4',under='9A7F58',skin='6E1A46')
STEEL=(.72,.71,.69,1); SATIN=(.6,.59,.57,1); DIN='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
BW,BD,B0=26,9.4,.7; SEAM,DECK,FOOT=B0+9.1,B0+12.8,B0+1.3     # the body: how wide and deep, where it starts; the heights of the seam, the deck and the bottom plate
def toaster(T,lever=0.,hot=(2,3),look=RED_LOOK,size=1.,tall=0.):
    """lever: 0 up, 1 pushed down. hot: slots that glow. size: the scale of T, so the paint wears alike on a large one.
    tall: how much higher the leather part is, for the upright one that phones get in the white balance section."""
    SW,SC=1.35,.55                                         # how wide a slot is, front to back, and where its middle is
    enamel=mat('enamel',lin(look['enamel']),rough=.34,coat=.5,rvar=.06,bump=.02,bscale=30); wear(enamel,lin(look['under']),.95*size,.42,scale=1.5); clean=mat('clean',lin(look['enamel']),rough=.3,coat=.5)
    skin=leather('skin',lin(look['skin']),7.5,.55)
    steel=mat('steel',STEEL,rough=.2,metal=1,rvar=.07); satin=mat('satin',SATIN,rough=.38,metal=1,rvar=.08)
    blk=mat('blk',(.014,.012,.012,1),rough=.42,rvar=.1); white=mat('white',PAPER,rough=.5)
    def rbox(name,w,d,h,r,m,z0,parent=T,x=0,y=0,bev=.35):
        o=plate(name,[rrect(w,d,r,16)],h,bev,m,parent,5,(x,y,z0+h/2)); return o
    lower=rbox('lower',BW-.25,BD-.25,8.4+tall,2.6,skin,B0+.9,bev=.1)
    foot=rbox('foot',BW-.1,BD-.1,1.3,2.6,satin,B0,bev=.3)
    upper=rbox('upper',BW,BD,3.7,2.7,enamel,SEAM+tall,bev=.75)
    rbox('seam',BW-.35,BD-.35,.4,2.6,blk,SEAM-.1+tall,bev=.05)
    for x in (-9.6,9.6):
        for y in (-2.6,2.6): lathe('leg',[(0,0),(1.0,0),(1.1,.15),(1.05,.9),(0,.9)],blk,T,(x,y,0),n=48)
    top=DECK+tall; LV=B0+7.9+tall-LEVER*lever; ink=mat('ink',PAPER,rough=.5)
    glowm=mat('element',(.05,.02,.01,1),rough=.6,emis=(1,.5,.1,1),estr=7)
    warm=mat('warm',(.3,.1,.02,1),rough=.7,emis=(1,.44,.05,1),estr=2.2)
    for i,x in enumerate(SX):
        c=box('cut',(5.45,SW,9),.18,blk,T,(x,SC,top-3.2)); c.hide_render=True; c.display_type='WIRE'
        for o in (upper,lower):
            b=o.modifiers.new('slot','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
        plate('rim',[rrect(6.05,1.95,.42,8),rrect(5.4,1.3,.2,8)],.16,.05,steel,T,3,(x,SC,top+.04)); box('floor',(5.4,1.3,.1),.01,blk,T,(x,SC,top-6))
        for w,y in ((-1,SC-.59),(1,SC+.59)):               # an element on both sides of the slide
            box('inner',(5.4,.04,5.2),.01,warm if i in hot else blk,T,(x,y,top-2.75))
            for k in range(3): z=top-.55-k*.8; tube('wire',[(x-2.4,y-.04*w,z),(x,y-.04*w,z),(x+2.4,y-.04*w,z)],.09,glowm if i in hot else blk,T)
        text('num',str(i+1),2.5,ink,T,(x,-BD/2,SEAM+2.0+tall),(math.pi/2,0,0),depth=.03,font=DIN)
    # lens
    LX,LZ=-3.4,B0+4.9; F=-BD/2
    def ring(name,prof,m,**k): return lathe(name,prof,m,T,(LX,F,LZ),(math.pi/2,0,0),n=192,**k)
    ring('mount',[(5.0,-.6),(5.0,.25),(4.85,.42),(4.3,.42)],steel)
    ring('barrel1',[(4.35,0),(4.35,1.1),(4.25,1.2),(4.1,1.2)],blk)
    ring('focus',[(4.1,1.2),(4.42,1.3),(4.42,3.0),(4.1,3.1)],blk,knurl=(1.3,3.0,.1,2))
    ring('band',[(4.12,3.1),(4.22,3.15),(4.22,3.45),(4.12,3.5)],clean)
    ring('barrel2',[(4.12,3.5),(4.3,3.62),(4.3,4.9),(4.22,5.02),(3.85,5.02),(3.7,4.85),(3.55,4.0),(3.2,3.7),(2.9,3.6)],blk)
    ring('cone',[(3.75,4.7),(2.6,3.4),(2.0,2.2),(1.5,1.6)],blk)
    for i in range(40):
        a=2*math.pi*i/40; rr=4.3; ln=.34 if i%5 else .62
        box('sc',(.05,ln,.05),.01,white,T,(LX+rr*math.cos(a),F-4.8+ln/2,LZ+rr*math.sin(a)))
    for x in (-9.9,9.9):                                   # two screws hold the bottom plate in front, two at the back
        for sg in (-1,1): lathe('screw',[(0,.1),(.26,.1),(.32,.04),(.32,0)],steel,T,(x,sg*(BD/2-.05),B0+.65),(-sg*math.pi/2,0,0),n=32); box('sl',(.4,.03,.06),.005,blk,T,(x,sg*(BD/2+.06),B0+.65),(0,.5+x,0))
    def glass(name,tint,film):
        m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=tint; p.inputs['Roughness'].default_value=.0
        p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.5; p.inputs['Thin Film Thickness'].default_value=film; p.inputs['Thin Film IOR'].default_value=1.35; return m
    def dome(name,r,z,sag,m):
        R=(r*r+sag*sag)/(2*sag); pr=[(r*i/24,z+sag-(R-math.sqrt(R*R-(r*i/24)**2))) for i in range(25)]
        o=ring(name,pr+[(r,z-.1),(0,z-.1)],m); import bmesh; b=bmesh.new(); b.from_mesh(o.data)      # seen at a slant the glass needs its normals facing out
        bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
    lens=[dome('front',3.62,4.0,.75,glass('g1',(.9,.95,1,1),420)),dome('mid',2.5,2.7,.5,glass('g2',(1,.85,.95,1),560))]
    w=only(area('window',(-24,-46,8),(LX,F-4,LZ),15,5200,(1,.98,.95),size_y=10),lens); w.parent=T      # what the glass reflects, the same in every scene
    ring('iris',[(2.2,2.1),(.9,2.0),(.85,1.7),(0,1.7)],mat('iris',(.02,.02,.025,1),rough=.25,metal=1))
    # browning dial, marked with the spectrum
    DX=7.6; DZ=LZ-.2
    def dial(name,prof,m,**k): return lathe(name,prof,m,T,(DX,F,DZ),(math.pi/2,0,0),n=128,**k)
    dial('plate',[(0,.12),(2.75,.12),(2.85,.05),(2.85,-.3)],satin); dial('knob',[(0,1.35),(1.5,1.35),(1.62,1.22),(1.62,.12)],clean,knurl=(.1,1.2,.06,2)); dial('cap',[(0,1.4),(1.2,1.4),(1.25,1.34)],satin)
    for i in range(13):
        a=math.radians(210-20*i); c=SPECTRUM[min(5,int(i/13*6))]
        box('tick',(.2,.06,.52 if i%3==0 else .34),.02,mat('t'+str(i),lin(c),rough=.4),T,(DX+2.25*math.cos(a),F-.14,DZ+2.25*math.sin(a)),(0,math.pi/2-a,0))
    box('mark',(.16,.08,.85),.03,white,T,(DX+.62*math.cos(math.radians(70)),F-1.42,DZ+.62*math.sin(math.radians(70))),(0,math.radians(20),0))
    # finder window, lever
    box('leverslot',(.12,.7,6.2),.05,blk,T,(BW/2+.02,-.6,B0+6+tall)); box('leverarm',(1.7,.35,.35),.1,steel,T,(BW/2+.7,-.6,LV)); box('leverknob',(1.1,2.9,.95),.42,blk,T,(BW/2+1.7,-.6,LV),seg=8)
    lathe('shutter',[(0,1.0),(.75,.98),(.88,.86),(.88,.2),(1.2,.15),(1.25,0)],steel,T,(-11.2,-2.4,top),n=96)
    return T
def inslot(T,i,k,up,tilt=0,dy=0): return slide(k,T,(SX[i],.52+dy,TOP+up-2.5),(math.pi/2,math.radians(tilt),0),glow=.32,trans=.15)
