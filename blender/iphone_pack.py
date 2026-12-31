"""What follow_pack.py and loupe_pack.py share: an iPhone from a render of iphone.py, with a capture of the app behind its glass and its
shadow on the table. The captures come from the kit and are only turned into the picture's perspective, never retouched."""
import json; import numpy as np; from PIL import Image, ImageFilter
def pic(rgb,a): return Image.fromarray((np.dstack([rgb,a]).clip(0,1)*255+.5).astype('uint8'),'RGBA')
def smooth(a,b,x): t=((x-a)/(b-a)).clip(0,1); return t*t*(3-2*t)
def homography(src,dst):
    A=[];b=[]
    for (x,y),(u,v) in zip(src,dst): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.append(np.linalg.solve(np.array(A,float),np.array(b,float)),1)
CW,CH=1206,2622
def screen(kit,name):
    """a capture as the glass shows it: round corners, and the island with the camera in it"""
    c=np.asarray(Image.open(f'{kit}/screens-next/{name}.png').convert('RGB')).astype('float32')/255; y,x=np.mgrid[0:CH,0:CW]+.5
    e=236.; qx,qy=np.abs(x-CW/2)-CW/2+e,np.abs(y-CH/2)-CH/2+e; d=np.where((qx>0)&(qy>0),(np.maximum(qx/e,0)**2.45+np.maximum(qy/e,0)**2.45)**(1/2.45)*e-e,np.maximum(qx,qy)-e); inside=(.5-d).clip(0,1)
    px,py=np.abs(x-603)-133,np.abs(y-97); isl=(.5-(np.hypot(np.maximum(px,0),py)-54)).clip(0,1); c=c*(1-isl)[...,None]
    r=np.hypot(x-736,y-97); lens=(.5-(r-29)).clip(0,1)*.045+(.5-(r-16)).clip(0,1)*.05; glint=np.exp(-((x-731)**2+(y-91)**2)/40)*.18; c+=(lens[...,None]*np.array([.45,.55,1.])+glint[...,None]*np.array([.5,.45,1.]))*isl[...,None]
    return Image.fromarray((np.dstack([c*inside[...,None],inside]).clip(0,1)*255+.5).astype('uint8'),'RGBA')
def back(P): return homography([(0,0),(CW,0),(CW,CH),(0,CH)],P)
class Phone:
    """a render with the iPhone and the shadows on the table, and the same one without shadows (-obj)"""
    def __init__(s,path):
        N=json.load(open(path+'.json')); s.W,s.H=N['size']; s.ext=N['ext']; s.full,o=[np.asarray(Image.open(path+e+'.png').convert('RGBA')).astype('float32')/255 for e in ('','-obj')]
        s.a=np.minimum(s.full[...,3],o[...,3]); s.P=[(x*s.W,y*s.H) for x,y in N['screen']]
    def rim(s,x,y):
        """1 inside the picture and 0 at its edges, so nothing that is soft ends in a line. x, y: how wide the way there is"""
        yy,xx=np.mgrid[0:s.H,0:s.W]+.5; t=np.minimum(yy,s.H-yy)/(s.H*y); return smooth(0,1,np.minimum(np.minimum(xx,s.W-xx)/(s.W*x),t) if x else t)
    def shadow(s,u,edge,fall=(17,24),dark=.66):
        """the rendered shadows, and those the phone is too thin and too close to the picture's edge to show: one that falls the way everything
        else's does, as dark and as soft at its edge, and the dark line where the phone touches the table. u: how many pixels one unit has"""
        m=Image.fromarray((s.a*255).astype('uint8')); at=lambda im,dx,dy: Image.fromarray(np.roll(np.asarray(im),(round(dy*u),round(dx*u)),(0,1)))
        soft=lambda r,dx,dy: np.asarray(at(m.resize((s.W//4,s.H//4)).filter(ImageFilter.GaussianBlur(r*u/4)).resize((s.W,s.H),Image.BICUBIC),dx,dy)).astype('float32')/255
        x,y=fall; k=12; long=np.max([np.asarray(at(m,x*i/k,y*i/k)) for i in range(k+1)],0); long=np.asarray(Image.fromarray(long).filter(ImageFilter.GaussianBlur(1.6*u))).astype('float32')/255
        sh=((s.full[...,3]-s.a-.03)/.97).clip(0,1)*edge; sh=np.maximum(sh,dark*long)      # two shadows of one sun do not add up
        return 1-(1-sh)*(1-.6*np.clip(soft(4,x*.1,y*.1)*1.5,0,1))*(1-.32*soft(18,x*.45,y*.45)), soft
    def show(s,shown):
        """the picture of the phone with a screen in its glass"""
        k=2; h=homography(s.P,[(0,0),(CW,0),(CW,CH),(0,CH)])[:8]; h[[0,1,3,4,6,7]]/=k      # drawn at twice the size and made smaller, so fine lines stay whole
        i=np.asarray(shown.transform((s.W*k,s.H*k),Image.PERSPECTIVE,tuple(h),Image.BICUBIC).resize((s.W,s.H),Image.LANCZOS)).astype('float32')/255
        return 1-(1-s.full[...,:3])*(1-i[...,:3]*i[...,3:]*.97)
def over(top,ta,O,A):
    """top (straight) over O (premultiplied)"""
    ta=ta[...,None]; return top*ta+O*(1-ta), ta[...,0]+A*(1-ta[...,0])
