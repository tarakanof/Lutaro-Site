"""Cobalt section: an archive tray of looks, most cells full, some waiting. Transparent PNG.
usage: python tray.py out.png W H samples"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
s=reset(); world((.75,.86,1,1),.5)
blue=mat('blue',lin('2A5BE8'),rough=.45,coat=.25,rvar=.07,bump=.03,bscale=22); wear(blue,lin('9DB9F5'),.5,.45,scale=1.2); well=mat('well',lin('1238A8'),rough=.6)
pale=mat('pale',lin('BFD3FF'),rough=.5); steel=mat('steel',(.75,.8,.9,1),rough=.22,metal=1,rvar=.07)
T=empty('T'); PX,PY=6.0,6.3; nx,ny=4,5
hx,hy=(nx-1)*PX/2,(ny-1)*PY/2
cells=[rrect(5.3,5.3,.4,6,i*PX-hx,hy-j*PY) for j in range(ny) for i in range(nx)]
plate('tray',[rrect(nx*PX+1.6,ny*PY+1.6,1.6,14)]+cells,1.1,.16,blue,T,4,(0,0,0)); plate('floor',[rrect(nx*PX+1.2,ny*PY+1.2,1.5,14)],.3,.05,well,T,2,(0,0,-.5))
order=[4,1,12,None, 9,0,None,13, 14,3,15,5, 6,None,8,2, 11,7,10,None]
r=random.Random(2)
for j in range(ny):
    for i in range(nx):
        q=order[j*nx+i]; x,y=i*PX-hx,hy-j*PY
        if q is None: text('n',str(j*nx+i+1),2.0,blue,T,(x,y,-.33),depth=.02); continue
        lift=(j,i)==(1,1)
        slide(LOOKS[q],T,(x+(-.7 if lift else 0),y+(.5 if lift else 0),4.2 if lift else .02),(math.radians(9) if lift else r.uniform(-.012,.012),math.radians(-13) if lift else r.uniform(-.012,.012),math.radians(-8) if lift else r.uniform(-.018,.018)),glow=.28,trans=.1)
sun('key',(.6,-.55,-1),4.2,.9,(1,.97,.92)); area('soft',(-34,30,50),(0,0,0),34,9000,(1,1,1)); area('rim',(40,20,22),(0,0,0),14,5000,(.8,.88,1))
T.rotation_euler=(0,0,math.radians(14))
camera((-5,-46,62),(.6,-1.2,0),67,focus=(-2,6,1),fstop=32)
render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True)
