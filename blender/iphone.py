"""An iPhone 17 Pro, modelled from its measurements: outline, rail, buttons, antenna lines, glass. No logo, and Apple's own frames
and models are not used. Its screen stays black: follow_pack.py lays the app's captures into it.
Millimeters: 71.9 x 150.3 x 8.75, a black border of 1.6 around the screen of 66.7 x 145, and 1 of metal seen from the front."""
from kit import *
WIDE,HIGH,THICK=71.9,150.3,8.75; SW,SH=66.7,145.; ROUND=14.6      # ROUND: where the corners begin to bend
BACK=4.3                                                             # the camera bump, on which the phone leans
def outline(d,n=40):
    """the edge, d further in. Corners bend early and evenly, not as part of a circle"""
    w,h,e=WIDE/2-d,HIGH/2-d,ROUND-d; p=[]; k=2.45
    for sx,sy,fl in ((1,1,0),(-1,1,1),(-1,-1,0),(1,-1,1)):
        for i in range(n+1):
            t=math.pi/2*((n-i) if fl else i)/n; p.append((sx*(w-e+e*math.cos(t)**(2/k)),sy*(h-e+e*math.sin(t)**(2/k))))
    return p
def skin(name,prof,m,parent,cap=False):
    v=[];f=[]
    for d,z in prof: v+=[(x,y,z) for x,y in outline(d)]
    k=len(v)//len(prof)
    for j in range(len(prof)-1):
        for i in range(k): f.append((j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i))
    if cap: f.append(tuple(range(len(v)-k,len(v))))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=obj(name,me,m,parent); smooth(o,50); return o
def iphone(parent,color='D9D9D8'):
    """in millimeters, back at z = 0, screen up, top at +y"""
    metal=mat('alu',lin(color),rough=.42,metal=.72,rvar=.03,bump=.012,bscale=9); n=metal.node_tree.nodes; l=metal.node_tree.links; p=n['Principled BSDF']
    # antenna lines: plastic set into the rail, 16 from the ends
    c=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Object'],s.inputs[0]); a=n.new('ShaderNodeMath'); a.operation='ABSOLUTE'; l.new(s.outputs[1],a.inputs[0])
    b=n.new('ShaderNodeMath'); b.operation='COMPARE'; b.inputs[1].default_value=HIGH/2-16.2; b.inputs[2].default_value=.5; l.new(a.outputs[0],b.inputs[0])
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=lin(color); x.inputs[7].default_value=lin('B4B3B0'); l.new(b.outputs[0],x.inputs[0]); l.new(x.outputs[2],p.inputs['Base Color'])
    m=n.new('ShaderNodeMath'); m.operation='SUBTRACT'; m.use_clamp=True; m.inputs[0].default_value=.72; l.new(b.outputs[0],m.inputs[1]); l.new(m.outputs[0],p.inputs['Metallic'])
    gap=mat('gap',(.006,.006,.007,1),rough=.6); black=mat('glassy',(.0015,.0015,.002,1),rough=.03,spec=.5)
    T=THICK; q=[(2.6-2.6*math.sin(math.radians(t)),2.6-2.6*math.cos(math.radians(t))) for t in range(0,91,9)]; r=[(1.25-1.25*math.cos(math.radians(t)),T-1.45+1.25*math.sin(math.radians(t))) for t in range(0,73,8)]
    skin('rail',[(6,0)]+q+r+[(1.0,T-.22),(1.04,T-.5)],metal,parent)
    skin('gap',[(.95,T-.5),(1.4,T-.5)],gap,parent)
    skin('glass',[(1.1,T-.6),(1.1,T-.2),(1.15,T-.09),(1.27,T-.02),(1.5,T)],black,parent,True)
    skin('back',[(6,0),(6.1,0)],metal,parent,True)
    plate('bump',[rrect(WIDE-7,38,12,12)],BACK-.4,1.2,metal,parent,5,(0,HIGH/2-22.5,-(BACK-.4)/2+.2))
    # buttons: how far from the top, how long. Left: action, volume. Right: side button, camera control (flush)
    for side,top,long in ((-1,29.8,6.9),(-1,41.8,11.2),(-1,56.,11.2),(1,45.6,17.8)):
        y=HIGH/2-top-long/2; box('slit',(.5,long+.5,3.5),.2,gap,parent,(side*(WIDE/2-.2),y,T*.5),seg=3)
        plate('key',[rrect(3.1,long,1.54,12)],.9,.22,metal,parent,4,(side*(WIDE/2-.02),y,T*.5),(0,math.pi/2,0))
    return T
