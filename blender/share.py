"""Blue section, sharing: a slide hops out of a yellow box marked TAKE ONE and into a friend's red box marked THANKS. The same look
still stands in front in the yellow box. Transparent PNG with the shadows on the table.
usage: python share.py out.png W H samples [mobile]      W x H is the middle of the picture; it gets wider to the right by MORE, for the shadows there
The cards are the ones the viewer uses: tex/card-<name>.png, see mounts.py."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); M='mobile' in sys.argv[5:]; MORE=.04 if M else .16
s=reset(); world((.92,.96,1,1),.42); r_=math.radians; W1=round(W*(1+MORE))
def printed(name,path,rough=.6,emit=0):
    m=mat(name,rough=rough,bump=.04,bscale=60); n=m.node_tree.nodes; l=m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/5,1/5,1); mp.inputs['Location'].default_value=(.5,.5,0)
    l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0]); p=n['Principled BSDF']; l.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value=.3
    if emit: l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    return m
def card(k,parent,loc,rot):
    """a mounted slide, 5 x 5, with its film a little brighter than the paper"""
    e=empty('card-'+k,loc,rot); e.parent=parent; name='card-'+k; p=TEX+'/'+name+'.png'
    if name not in bpy.data.materials: printed(name,p); printed('film'+name,p,.16,.28)
    plate('mount',[rrect(5,5,.26,8),rrect(4.37,2.9,.17,6,0,.685)],.2,.04,bpy.data.materials[name],e,3); plate('film',[rrect(4.6,3.1,.1,4,0,.685)],.03,.004,bpy.data.materials['film'+name],e,1,(0,0,.035))
def crate(name,color,inner,label,loc,turn,cards,first,step,up=0):
    """an open box of painted card. The first slide stands clear of the front, so its name can be read"""
    B=empty(name,loc,(0,0,r_(turn))); k=mat('k'+name,lin(color),rough=.62,bump=.1,bscale=34,rvar=.06); d=mat('i'+name,lin(inner),rough=.75,bump=.1,bscale=30); bw,bd,bh,t_=6.0,8.6,3.7,.16; side=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
    for x in (-1,1): plate('side',[rrect(bd,bh,.12,4)],t_,.05,k,B,2,(x*bw/2,0,bh/2+.05),side)
    for y in (-1,1): plate('end',[rrect(bw+t_,bh,.12,4)],t_,.05,k,B,2,(0,y*bd/2,bh/2+.05),(math.pi/2,0,0))
    plate('floor',[rrect(bw,bd,.1,3)],t_,.03,d,B,1,(0,0,.12))
    t=text('label',label,.92,mat('lw'+name,lin('F4F1EC'),rough=.6),B,(0,-bd/2-.2,2.05),(math.pi/2,0,0),depth=.02,font='/System/Library/Fonts/Supplemental/Andale Mono.ttf'); plate('tape',[rrect(t.dimensions.x+.8,1.42,.1,4)],.08,.025,mat('lb'+name,lin('17131A'),rough=.28,coat=.5,rvar=.08),B,2,(0,-bd/2-.13,2.05),(math.pi/2,0,0))
    for i,c in enumerate(cards): card(c,B,(.1*math.sin(i*2.3),first+i*step,2.72+up*(i==0)+.1*math.sin(i*3.1)),(math.pi/2-r_(13+1.5*math.sin(i*1.7)),0,r_(1.2*math.sin(i*4.1))))
crate('take','F2B32B','C98A12','TAKE ONE',(2.4,-4.6,0) if M else (4.6,-1.4,0),-24,('capegold','windowlight','coastline','tulipvelvet','deepwater','october','duskgrid','bluehour','cityamber'),-1.35,.63,.8)
crate('thanks','E2452A','8E2414','THANKS',(-3.0,8.6,0) if M else (-7.2,5.4,0),17,('bluehour','morningfog'),.6,1.1)
card('capegold',None,*(((1.9,4.4,8.2),(r_(64),r_(-15),r_(18))) if M else ((-.9,3.0,8.6),(r_(66),r_(-17),r_(20)))))
sun('key',(.55,.75,-.95),3.1,1.0,(1,.955,.89)); area('soft',(-30,-30,44),(0,0,8),30,6500,(.96,.98,1)); area('rim',(30,22,34),(0,2,12),14,6500,(1,.97,.93)); area('window',(-34,-40,40),(0,0,10),20,5200,(1,1,1),size_y=30)
cam=camera((0,-62,52),(-.9,1.0,3.4) if M else (-2.1,1.5,3.4),(150 if M else 118)*W/W1,shift=((W1-W)/2/W1,0))
g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin('8CCBF2'),rough=.9,spec=.1),None,1,(0,0,-.06)); g.is_shadow_catcher=True
s.render.resolution_x=W1; s.render.resolution_y=H; bpy.context.view_layer.update()
render(out,W1,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=6)
