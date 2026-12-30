"""The slides of the hero as separate cut-outs, each lit the way it is at the start and at the end of the scroll,
with the numbers flight_css.py needs to lay them flat again.
usage: python flight_layers.py <out dir> W samples desktop|mobile     W is the width the whole picture would have"""
import sys, os, json
DEST,W,SPP,view=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
H=round(W*(2100/1755 if view=='mobile' else 3680/5120)); os.makedirs(DEST,exist_ok=True)
sys.argv=[__file__,'none',str(W),str(H),str(SPP),view,'cards']; sys.path.insert(0,__file__.rsplit('/',1)[0])
from hero import *
from bpy_extras.object_utils import world_to_camera_view
cam=s.camera; s.render.resolution_x,s.render.resolution_y=W,H; HALF=2.75; FACE=.11
KN='Khronos PBR Neutral'; mesh=[o for o in s.objects if o.type=='MESH']
def px(p): bpy.context.view_layer.update(); c=world_to_camera_view(s,cam,Vector(p)); return c.x*W,(1-c.y)*H,c.z
def place(p):
    for k,(l,a) in flight.poses(view,p).items(): E[k].location=l; E[k].rotation_euler=tuple(math.radians(v) for v in a)
    lv=flight.lever(p); bpy.context.view_layer.update(); return lv
def window(pts,pad):
    x=[p[0] for p in pts]; y=[p[1] for p in pts]; x0,x1,y0,y1=max(0,int(min(x)-pad)),min(W,int(max(x)+pad)),max(0,int(min(y)-pad)),min(H,int(max(y)+pad))
    border((x0/W,x1/W,1-y1/H,1-y0/H)); return x0,y0
def alone(vis):
    for o in mesh: o.visible_camera=o in vis
own={c for e in E.values() for c in e.children}; root=lambda o: root(o.parent) if o.parent else o
body=[o for o in mesh if root(o)==T and o not in own]
info=dict(view=view,size=[W,H],half=HALF,cards={})
for end in (0,1):
    place(end)
    for k,e in E.items():
        # A seated slide is dark below the deck. The page fades to this light while it still drops, so light it as if the camera were not there.
        seated=k in ('deep-water','meadow') or (end and k in ('tulip-velvet',flight.SCENE[view]['last']))
        for o in body: o.visible_shadow=o.visible_diffuse=o.visible_glossy=not seated
        alone(set(e.children)); q=[px(e.matrix_world@Vector((x*HALF,y*HALF,FACE))) for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        o=window(q,6); f=f'{k}-{end}.png'; render(f'{DEST}/{f}',W,H,SPP,view=KN,transparent=True); info['cards'][f'{k}-{end}']=dict(file=f,quad=[[a[0]-o[0],a[1]-o[1]] for a in q])
# ---- outlines, small and black: what hides a shadow on the floor, and what hides the slide that is still in the box
place(0); s.render.use_border=False; w=1800; h=round(w*H/W)
alone({o for o in mesh if root(o).name in ('toaster','box') and o not in own and not o.name.startswith('lever')}); render(f'{DEST}/solid.png',w,h,8,view=KN,transparent=True)
me=E[flight.RISER]; sheet=box('sheet',(400,400,.01),0,mat('sheet',(1,1,1,1)),me,(0,0,.3)); alone(set(mesh)-own|{sheet})      # a sheet in the plane of that slide: where something hides it, it hides the slide too
for o in mesh:
    if o not in own: o.is_holdout=True
render(f'{DEST}/front.png',w,h,8,view=KN,transparent=True)
# ---- numbers
s.render.resolution_x,s.render.resolution_y=W,H; M=T.matrix_world; frac=lambda p:(lambda c:[c[0]/W,c[1]/H])(px(p))
info['lip']=[frac(M@Vector((x,-.1,TOP+.12))) for x in (-11.7,11.7)]
info['deck']=[frac(M@Vector((*p,TOP))) for p in [(-12.3,.6),(12.3,.6)]+[(x,y) for x,y in rrect(24.6,8.0,2.0,6) if y>.6][::1]]
info['slots']=[frac(M@Vector((x,y,TOP))) for x in (-12.6,12.6) for y in (-1.2,2.4)]
info['lever']=[frac(M@Vector((13.7,-.6,.7+7.9-LEVER*d))) for d in (0,1)]
info['riser']=[c[0]/W for c in (px(me.matrix_world@Vector((x,0,0))) for x in (-3.2,4.2))]
info['camera']=dict(lens=cam.data.lens/36,shift=cam.data.shift_y,pos=list(cam.location),rot=[list(r) for r in cam.matrix_world.to_3x3().transposed()])
json.dump(info,open(f'{DEST}/info.json','w'))
