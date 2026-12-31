"""Turns the renders of viewer.py into what the sharing section needs: pictures in src/assets/home/, the numbers that place them in viewer.json, and
where every key is in viewer-keys.json.
usage: python viewer_pack.py <renders dir> <kit>/screens-next      (needs numpy and Pillow)
The viewer is shown lit, with the first card on its glass. Over it lie, in this order, a card for each of the other slides, the computer with the lamp off,
and the pushed keys: the space bar alone, the others in a few pictures that hold several keys each. Each slide is a picture of its own; the page lets it sink behind the lip of the slot."""
import sys, os, json; import numpy as np; from PIL import Image, ImageDraw, ImageFilter
R,SHOTS=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','src/assets/home'); J={}
LOOKS=('capegold','bluehour','morningfog')
VIEWS=dict(desktop=('','mac-quicklook-{}-wide-light.png',None),mobile=('-m','iphone-quicklook-{}-light.png',(12,360,1194,2060)))      # the iPhone's card goes on below the glass
ENDS=dict(capegold=2040,bluehour=1970,morningfog=1970)       # where the last whole row that fits the glass is over, in the iPhone's pixels
def card(shot,k,crop):
    """a look's card at the size of the first one: a shorter card gets more of its own white below, it is never stretched"""
    c=Image.open(f'{SHOTS}/{shot.format(k)}').convert('RGB'); x0,y0,x1,y1=crop or (0,0,*Image.open(f'{SHOTS}/{shot.format(LOOKS[0])}').size); o=Image.new('RGB',(x1-x0,y1-y0),c.getpixel((x0+20,y0+4)))
    o.paste(c.crop((x0,y0,x1,min(c.height,ENDS[k] if crop else y1))),(0,0)); return o
def save(im,n,q): im.save(f'{D}/{n}.webp',quality=q,method=6,alpha_quality=95); print(n,im.size,os.path.getsize(f'{D}/{n}.webp')//1024,'KB')
def load(n): return np.asarray(Image.open(f'{R}/{n}.png').convert('RGBA')).astype('float32')/255
def pic(rgb,a): return Image.fromarray((np.dstack([rgb,a]).clip(0,1)*255+.5).astype('uint8'),'RGBA')
def smooth(a,b,x): t=((x-a)/(b-a)).clip(0,1); return t*t*(3-2*t)
def homography(src,dst):
    A=[];b=[]
    for (x,y),(u,v) in zip(src,dst): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.append(np.linalg.solve(np.array(A,float),np.array(b,float)),1)
def bounds(a,p,W,H): b=a.getbbox(); return (max(0,b[0]-p),max(0,b[1]-p),min(W,b[2]+p),min(H,b[3]+p))
def edges(a):                                                # the table's shadow fades out before the picture ends
    h,w=a.shape; y,x=np.mgrid[0:h,0:w]+.5; a=((a-.035)/.965).clip(0,1); a=a*smooth(.0,.2,a); return a*smooth(0,1,np.minimum(np.minimum(x,w-x)/(w*.08),np.minimum(y,h-y)/(h*.06)))      # and so does its thin far haze
for view,(m,shot,crop) in VIEWS.items():
    if not os.path.exists(f'{R}/viewer{m}-on.json'): continue
    N=json.load(open(f'{R}/viewer{m}-on.json')); W,H=N['size']; on,off,down=[load(f'viewer{m}-{n}') for n in ('on','off','down')]; frac=lambda b:[round(v,5) for v in (b[0]/W,b[1]/H,(b[2]-b[0])/W,(b[3]-b[1])/H)]
    q=[(p[0]*W,p[1]*H) for p in N['glass']]; w=np.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1]); mask=None
    def lit(k):
        """the card on the glass: brighter in the middle, where the lamp is, with the room's light on top"""
        global mask
        c=card(shot,k,crop); cw,ch=c.size; h=homography([(x*2,y*2) for x,y in q],[(0,0),(cw,0),(cw,ch),(0,ch)])[:8]      # drawn at twice the size, so fine lines stay whole
        if cw>2.6*w: f=2*w/cw; c=c.resize((round(cw*f),round(ch*f)),Image.LANCZOS); h=homography([(x*2,y*2) for x,y in q],[(0,0),(c.width,0),(c.width,c.height),(0,c.height)])[:8]
        cw,ch=c.size; r=N['round']*cw; z=Image.new('L',(cw,ch)); ImageDraw.Draw(z).rounded_rectangle((0,0,cw-1,ch-1),r,fill=255); y,x=np.mgrid[0:ch,0:cw]; far=((x/cw-.5)**2+(y/ch-.46)**2); a=np.asarray(c).astype('float32')/255*(1.0-.17*far)[...,None]; c=Image.fromarray((np.dstack([a,np.asarray(z)/255.])*255+.5).clip(0,255).astype('uint8'),'RGBA')
        t=np.asarray(c.transform((W*2,H*2),Image.PERSPECTIVE,tuple(h),Image.BICUBIC).resize((W,H),Image.LANCZOS)).astype('float32')/255; mask=t[...,3]; o=on.copy(); o[...,:3]=1-(1-on[...,:3])*(1-t[...,:3]*t[...,3:]); return o
    full=lit(LOOKS[0]); a=edges(full[...,3]); base=pic(full[...,:3],a); b=bounds(base.getchannel('A').point(lambda v:255*(v>1)),4,W,H); save(base.crop(b),f'viewer{m}',92); P=dict(ratio=round(W/H,5),base=frac(b))
    g=Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)); gb=bounds(g,3,W,H)
    for k in LOOKS[1:]: i=pic(lit(k)[...,:3],np.asarray(g).astype('float32')/255); save(i.crop(gb),f'viewer{m}-{k}',90)
    P['card']=frac(gb)
    # the lamp off: the glass gray, not a hole, the hood around it, and the little lamp on the deck. The rest hardly changes
    gray=np.array([.075,.082,.09],'float32'); y,x=np.mgrid[0:H,0:W]; cx,cy=[sum(p[i] for p in q)/4 for i in (0,1)]; v=1.15-.9*(((x-cx)/w)**2+((y-cy)/w)**2); dark=off.copy(); dark[...,:3]=1-(1-off[...,:3])*(1-gray*(v*mask)[...,None])
    d=np.abs(dark[...,:3]-full[...,:3]).max(-1)*full[...,3]; s=Image.fromarray((smooth(.012,.05,d)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(W/400)); s=np.asarray(s).astype('float32')/255; near=lambda x0,y0,x1,y1: smooth(0,1,np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y))/(W*.008)); lo=[N['pilot'][0]*W,N['pilot'][1]*H]; e=W*.035
    s=np.minimum(np.maximum(s*np.maximum(near(gb[0]-e,gb[1]-e,gb[2]+e,gb[3]+e),near(lo[0]-e,lo[1]-e*.7,lo[0]+e,lo[1]+e*.7)),mask),1); i=pic(dark[...,:3],s*full[...,3]); ob=bounds(i.getchannel('A').point(lambda v:255*(v>4)),2,W,H); save(i.crop(ob),f'viewer{m}-off',84); P['off']=frac(ob)
    KEYS=N['keys']; spot=lambda n:[(x*W,y*H) for x,y in KEYS[n]['at']]
    def pushed(r,names):
        """only what the push changed, and only around these keys"""
        d=np.abs(r[...,:3]-on[...,:3]).max(-1)*(r[...,3]>.99); a=Image.fromarray((smooth(.02,.06,d)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)); s=a.resize((W//4,H//4),Image.BOX).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(13)).resize((W,H),Image.BILINEAR); a=Image.fromarray(np.maximum(np.asarray(a),np.asarray(s))).filter(ImageFilter.GaussianBlur(W/900));      # no holes in the middle of a key
        a=np.asarray(a).astype('float32')/255; own=Image.new('L',(W,H))
        for n in names: ImageDraw.Draw(own).polygon(spot(n),fill=255)
        own=smooth(.5,1,np.asarray(own.filter(ImageFilter.GaussianBlur(W/1100))).astype('float32')/255)
        lost=float((d*(1-own)>.12).sum()); print('changed outside the keys',int(lost),'pixels'); return pic(r[...,:3],((a*own-.04)/.96)*(r[...,3]>.99))
    i=pushed(down,['Space']); kb=bounds(i.getchannel('A').point(lambda v:255*(v>4)),2,W,H); save(i.crop(kb),f'viewer{m}-down',84); P['down']=frac(kb)
    if not m:
        Z=[n for n in KEYS if n!='Space']; q=[p for n in Z for p in spot(n)]; b=[round(f(p[i] for p in q)) for f,i in ((min,0),(min,1),(max,0),(max,1))]
        for k in range(1+max(KEYS[n]['pic'] for n in Z)): save(pushed(load(f'viewer-keys-{k}'),[n for n in Z if KEYS[n]['pic']==k]).crop(b),f'viewer-keys-{k}',84)
        P['keys']=frac(b); inside=lambda p:(round((p[0]-b[0])/(b[2]-b[0])*100,1),round((p[1]-b[1])/(b[3]-b[1])*100,1))
        json.dump({n:[KEYS[n]['pic'],[c for x,y in KEYS[n]['top'] for c in (round(x*100,2),round(y*100,2))]]+([] if n=='Space' else [[c for p in spot(n) for c in inside(p)]]) for n in KEYS},open(f'{D}/viewer-keys.json','w'),separators=(',',':'))      # which picture, where to hit it, and where it is in that picture
    S=[load(f'viewer{m}-slide-{k}') for k in LOOKS]; sb=bounds(Image.fromarray((np.maximum.reduce([z[...,3] for z in S])*255).astype('uint8')).point(lambda v:255*(v>4)),2,W,H)
    for k,z in zip(LOOKS,S): save(pic(z[...,:3],z[...,3]).crop(sb),f'viewer{m}-slide-{k}',88)
    P['slide']=frac(sb); (x0,y0),(x1,y1)=N['slot']; at=lambda f:y0+(y1-y0)*((f-x0)/(x1-x0)); P['lip']=[round((at(sb[0]/W)*H-sb[1])/(sb[3]-sb[1])*100,2),round((at(sb[2]/W)*H-sb[1])/(sb[3]-sb[1])*100,2)]; T=[p for k in KEYS.values() for p in k['top']]; P['board']=[round(f(p[i] for p in T)*100,2) for f,i in ((min,0),(min,1),(max,0),(max,1))]; J[view]=P      # board: the whole keyboard, what a finger can hit
json.dump(J,open(f'{D}/viewer.json','w'),indent=1); print(json.dumps(J))
