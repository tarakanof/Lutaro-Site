"""The objects of the help pages, from the renders of help.py and viewer.py, ready for src/assets/help.
usage: python help_pack.py <renders>      (needs Pillow and numpy)
Shadows end softly before the picture does, and every topic keeps the same frame, so the objects stand on one line."""
import sys, os; import numpy as np; from PIL import Image
R=sys.argv[1]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/assets/help')
smooth=lambda t: np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def soft(n,thin=.03):
    a=np.asarray(Image.open(f'{R}/{n}.png').convert('RGBA')).astype('float32')/255; h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]+.5; A=((a[...,3]-thin)/(1-thin)).clip(0,1); body=A>.985
    A=A*smooth(A/.2)*np.where(body,1,smooth(np.minimum(np.minimum(x,w-x)/(w*.09),np.minimum(y,h-y)/(h*.07)))); return Image.fromarray((np.dstack([a[...,:3],A])*255+.5).astype('uint8'),'RGBA')
def small(im,w):
    """smaller, with the color of what is not there kept out of the edges"""
    a=np.asarray(im).astype('float32')/255; p=np.dstack([a[...,:3]*a[...,3:],a[...,3]]); h=round(im.height*w/im.width); c=[np.asarray(Image.fromarray(p[...,i]).resize((w,h),Image.LANCZOS)) for i in range(4)]; A=c[3].clip(0,1); o=np.dstack([np.where(A>1e-3,x/np.maximum(A,1e-3),0) for x in c[:3]]+[A]).clip(0,1); return Image.fromarray((o*255+.5).astype('uint8'),'RGBA')
def save(im,n): p=f'{D}/{n}.webp'; im.save(p,quality=92,method=6,alpha_quality=92); print(n,im.size,os.path.getsize(p)//1024,'KB')
for k in ('start','connect','fix','camera','library','pro','more'):
    if os.path.exists(f'{R}/help-{k}.png'): save(small(soft('help-'+k),720),'topic-'+k)
for n,o,w in (('help-cameras','cameras',1300),('help-letter','letter',1300),('viewer-text','typing',1100)):
    if not os.path.exists(f'{R}/{n}.png'): continue
    i=soft(n); b=i.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox(); i=i.crop((max(0,b[0]-4),max(0,b[1]-4),min(i.width,b[2]+4),min(i.height,b[3]+4))); save(small(i,w),o)
