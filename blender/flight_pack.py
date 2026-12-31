"""Turns the output of flight_bake.py into what the page loads for the flight: pictures in src/assets/home/flight/<view>/ and numbers in <view>.json.
usage: python flight_pack.py <renders dir> [desktop mobile]     (needs numpy and Pillow, not bpy)"""
import sys, os, json, math
import numpy as np
from PIL import Image
R=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); ART=os.path.join(HERE,'..','src/assets/home/flight'); CELL=dict(desktop=400,mobile=320); COLS=4
def turn(a):
    x,y,z=[math.radians(v) for v in a]; c,s=math.cos,math.sin
    return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
for view in sys.argv[2:] or ('desktop','mobile'):
    D=f'{R}/flight-{view}'; m='-m' if view=='mobile' else ''; I=json.load(open(D+'/info.json')); W,H=I['size']; C=I['camera']; rot=np.array(C['rot']); pos=np.array(C['pos']); names=list(I['poses']); out=f'{ART}/{view}'; os.makedirs(out,exist_ok=True)
    save=lambda im,n,**k: (im.save(f'{out}/{n}.webp',method=6,**k),print(view,n,im.size,os.path.getsize(f'{out}/{n}.webp')//1024,'KB'))
    # ---- the part of the picture where anything moves: slides, their shadows, the lever
    def art(p): q=rot.T@(np.asarray(p)-pos); return .5+q[0]/-q[2]*C['lens'],.5-(q[1]/-q[2]*C['lens']-C['shift'])*W/H
    sun=np.array(I['sun']); pts=[I['lever']['up'],I['lever']['down']]
    for k in names:
        for v in I['poses'][k]:
            for x in (-2.6,2.6):
                for y in (-2.6,2.6):
                    p=np.array(v[:3])+turn(v[3:])@np.array([x,y,0]); f=p+sun*p[2]; pts+=[art(p)]+([art(f)] if f[1]<60 else [])
    a=np.array(pts); d=I['deck']; pad=.02; box=[max(0,min(a[:,0].min(),d[0])-pad),max(0,min(a[:,1].min(),d[1])-pad),min(1,max(a[:,0].max(),d[2])+pad),min(1,max(a[:,1].max(),d[3])+pad)]
    b=Image.open(f'{R}/hero{m}-base.png').convert('RGB'); w,h=b.size; px=[round(box[0]*w),round(box[1]*h),round(box[2]*w),round(box[3]*h)]; box=[px[0]/w,px[1]/h,px[2]/w,px[3]/h]; save(b.crop(px),'base',quality=93)
    cut=lambda n,mode='RGB',s=1: (lambda im: im.crop([round(v*k) for v,k in zip(box,(im.width,im.height)*2)]))(Image.open(f'{D}/{n}.png').convert(mode))
    k=Image.open(D+'/mask.png').convert('RGB'); f=Image.open(D+'/front.png').convert('RGB').getchannel('B'); q=list(k.split()); q[2].paste(f,(round(I['front'][0]*W),round(I['front'][1]*H))); k=Image.merge('RGB',q)
    k=k.crop([round(v*s) for v,s in zip(box,(W,H)*2)]); save(k.point(lambda v:round(v/17)*17),'mask',lossless=True)
    save(cut('floor'),'floor',quality=92)
    g=[Image.open(f'{D}/{n}.png').convert('RGB') for n in ('deck','matte','glow')]; o=Image.new('RGB',(g[0].width,g[0].height*3)); [o.paste(x,(0,i*g[0].height)) for i,x in enumerate(g)]; save(o,'deck',quality=90)
    save(Image.open(D+'/crate.png').convert('RGB'),'crate',quality=90)
    n=CELL[view]; rows=-(-len(names)//COLS); o=Image.new('RGB',(COLS*n,rows*n),(230,229,224))
    for i,x in enumerate(names): o.paste(Image.open(f'{D}/flat-{x}.png').convert('RGB').resize((n,n),Image.LANCZOS),(i%COLS*n,i//COLS*n))
    save(o,'slides',quality=92)
    l=Image.open(f'{R}/hero{m}-lever.png').convert('RGBA'); lw,lh=l.size; e=[v+(-2 if i<2 else 2) for i,v in enumerate(l.getchannel('A').point(lambda v:255*(v>8)).getbbox())]; save(l.crop(e),'lever',quality=92)
    r=lambda v,n: [r(x,n) for x in v] if isinstance(v,(list,tuple,np.ndarray)) else round(float(v),n)
    J=dict(box=r(box,5),ratio=round(H/W,5),lens=round(C['lens'],5),shift=round(C['shift'],5),eye=r(pos,3),rot=r(rot.flatten(),5),sun=I['sun'],top=I['top'],turn=I['turn'],toaster=I['toaster'],
        deck=r(d,5),lever=r([e[0]/lw,e[1]/lh,(e[2]-e[0])/lw,(e[3]-e[1])/lh],5),pull=r(np.array(I['lever']['down'])-np.array(I['lever']['up']),5),pusher=r(I['pusher'],2),crate=r(I['crate'],5),plate=r(I['front of the box'],4),press=r(I['press'],3),still=r([v for q in I['still'] for v in q],3),
        slides=[dict(name=x,poses=r([v[:3]+[a for a in v[3:]] for v in I['poses'][x]],2),light=r(I['light'][x],3)) for x in names])
    json.dump(J,open(f'{ART}/{view}.json','w'),separators=(',',':')); print(view,'box',J['box'],'numbers',os.path.getsize(f'{ART}/{view}.json')//1024,'KB')
