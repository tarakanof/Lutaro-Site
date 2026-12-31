"""Amber section: the slot camera seen from above, one slide on its way into slot 2. Transparent PNG, with its shadow on the section's color.
usage: python dropin.py out.png W H samples wide|phone [base|done|slide]
base has slot 2 empty and cold, done has it loaded and glowing, slide is the slide alone. The page drops slide into base, then shows done.
base and done also write out-obj.png, the same picture without the shadow: build_images.py needs it to color the shadow.
slide writes out.json for the page, in fractions of the picture: the slot's front lip, and where the slide is when it sits and when it is lifted."""
import sys,json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *; from toaster import *; from bpy_extras.object_utils import world_to_camera_view
out,W,H,SPP,view=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; layer=sys.argv[6] if len(sys.argv)>6 else 'done'
s=reset(); world((1,.88,.68,1),.4)
T=empty('toaster'); toaster(T,0,(0,2) if layer=='base' else (0,1,2),AMBER)
UP=4.4; inslot(T,0,'meadow',UP,.8); inslot(T,2,'coastline',UP,-.7)
if layer!='base': hero=inslot(T,1,'blue-hour',UP,.5)
g=plate('ground',[rrect(400,400,1)],.1,.01,calm_bounce(mat('g',lin('F6B02C'),rough=.9),lin('D9A04A'),(.30,.27,.22,1)),None,1,(0,0,-.05)); g.is_shadow_catcher=True
sun('key',(.5,.8,-1),3.1,.8,(1,.95,.86)); area('soft',(-20,-54,42),(0,0,8),34,4200,(1,.95,.88)); area('rim',(-26,40,30),(0,0,8),14,6000,(1,.9,.75)); area('strip',(10,-20,52),(0,0,8),5,3000,(1,.97,.92),size_y=44); area('lensbox',(-22,-46,34),(-3,-8,5),12,3000,(1,1,1),size_y=12)
if view=='phone': cam=camera((6,-57,58),(.6,-3,8.6),93,roll=22,shift=(.012,.01))
else: cam=camera((8,-56,60),(.6,-3,8.6),87.5,roll=17,shift=(-.008,.176))
if layer=='slide':
    g.hide_render=True
    for o in s.objects:
        if o.type=='MESH' and o not in {hero,*hero.children}: o.visible_camera=False; o.visible_shadow=False
s.render.resolution_x=W; s.render.resolution_y=H; bpy.context.view_layer.update()
def at(x,y,z): c=world_to_camera_view(s,cam,Vector((x,y,z))); return [round(c.x,5),round(1-c.y,5)]
def lifted(u): z=TOP+UP-2.5+u; return at(SX[1],.41,z)+[round(math.dist(at(SX[1]-2.5,.41,z),at(SX[1]+2.5,.41,z)),5)]      # where its middle is, and how wide it looks
if layer=='slide': json.dump(dict(lip=[at(SX[1]+x,-.1,TOP+.12) for x in (-2.75,2.75)],seat=lifted(0),lift=lifted(5 if view=='phone' else 2.8)),open(out[:-4]+'.json','w'))
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True,bounces=6)
if layer!='slide': g.hide_render=True; render(out[:-4]+'-obj.png',W,H,16,view='Khronos PBR Neutral',transparent=True,bounces=1)
