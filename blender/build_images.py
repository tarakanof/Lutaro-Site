"""Final renders and real app captures to the masters in src/assets/home. Astro makes the AVIF and WebP sizes from these.
usage: python build_images.py <renders dir> <kit dir> [names...]      with names, only these pictures are written: ui-grid ipad
The kit holds what does not belong in a public repo: Apple's device frames, the app captures and the icon."""
import sys, os; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
R,K,*ONLY=sys.argv[1:]; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); D=os.path.join(ROOT,'src/assets/home'); P=os.path.join(ROOT,'public'); S=K+'/screens-next/'
os.makedirs(D,exist_ok=True); pool=ThreadPoolExecutor(6); jobs=[]
def _save(im,p,kw): im.save(p,**kw); print(os.path.basename(p),im.size,os.path.getsize(p)//1024,'KB')
def save(im,p,**kw):
    if not ONLY or os.path.splitext(os.path.basename(p))[0] in ONLY: jobs.append(pool.submit(_save,im,p,kw))
def art(im,n,q=93): save(im,f'{D}/{n}.webp',quality=q,method=5,alpha_quality=95)
def ui(im,n): save(im,f'{D}/{n}.webp',lossless=True,method=4)
def render(n,rgba=False): return Image.open(f'{R}/{n}.png').convert('RGBA' if rgba else 'RGB')
def trim(im,box,pad=0): return im.crop((max(0,box[0]-pad),max(0,box[1]-pad),min(im.width,box[2]+pad),min(im.height,box[3]+pad)))
def shot(n): return Image.open(S+n+'.png').convert('RGB')
# ---- renders
for n,m in (('hero','hero'),('hero-m','hero-m'),('connect','connect'),('connect-m','connect-m')): art(render(n),m)      # flight_pack.py makes what the hero needs to move
i=render('tray',True); art(trim(i,i.getchannel('A').getbbox(),4),'tray')      # loupe_pack.py makes the picture with the light box
# the slot camera: its shadow falls on the section's own color, so it is painted brown here, and fades out before the picture ends (except on the right, where the screen ends)
import numpy as np, json
def shaded(n):
    a,o=[np.asarray(render(k,True)).astype('float32')/255 for k in (n,n+'-obj')]; A=a[...,3]; B=np.minimum(o[...,3],A); h,w=A.shape
    def edge(d,k): t=np.clip(d/k,0,1); return t*t*(3-2*t)
    y,x=np.arange(h)+.5,np.arange(w)+.5; fade=(edge(y,h*.12)*edge(h-y,h*.1))[:,None]*edge(x,w*.1)[None]
    sh=np.clip((A-B-.035)/.965,0,1)**.78*.86*fade; C=B+sh*(1-B); rgb=(a[...,:3]*np.minimum(1,A)[...,None]*(A>0)[...,None]+np.array([112,52,0],'float32')/255*(sh*(1-B))[...,None])/np.maximum(C,1e-4)[...,None]
    return np.dstack([rgb.clip(0,1),C.clip(0,1)])
def picture(a): return Image.fromarray((a*255+.5).astype('uint8'))
def frac(b,W,H): return [round(v,5) for v in (b[0]/W,b[1]/H,(b[2]-b[0])/W,(b[3]-b[1])/H)]
from PIL import ImageDraw, ImageFilter
place={}
if not ONLY or any(n.startswith('dropin') for n in ONLY):
    for n,view in (('dropin','wide'),('dropin-m','phone')):
        base,done=shaded(n),shaded(n+'-done'); H,W=base.shape[:2]; art(picture(base),n)
        # what the loaded slot changes, laid over the base so that both together look like the loaded render: the slide, its shadow, the glow
        dif=np.abs(np.dstack([done[...,:3]*done[...,3:]-base[...,:3]*base[...,3:],done[...,3:]-base[...,3:]])).max(2)
        m=picture((dif>.02).astype('float32')).filter(ImageFilter.MedianFilter(5)); m=m.filter(ImageFilter.MaxFilter(2*(W//600)+1)).filter(ImageFilter.GaussianBlur(W/1500)); m=np.asarray(m).astype('float32')/255
        a,b=base[...,3],done[...,3]; over=np.where(a>.995,1,np.clip((b-a)/np.maximum(1-a,1e-3),0,1)); over=np.where((b>.995)&(a<.995),1,over)*m
        rgb=(done[...,:3]*b[...,None]-base[...,:3]*(a*(1-over))[...,None])/np.maximum(over,1e-3)[...,None]; o=picture(np.dstack([np.where((over>.003)[...,None],rgb,0).clip(0,1),over]))
        box=o.getchannel('A').point(lambda v:255 if v>5 else 0).getbbox(); art(o.crop(box),n+'-done')
        i=render(n+'-slide',True); k=i.getchannel('A').getbbox(); j=json.load(open(f'{R}/{n}-slide.json'))
        # rendered alone it misses the light the camera throws back: give it the color it has in the slot, so that nothing changes when it lands
        q=np.asarray(i).astype('float32')/255; Y,X=np.mgrid[:H,:W]; (x0,y0),(x1,y1)=[(p[0]*W,p[1]*H) for p in j['lip']]; see=(q[...,3]>.99)&(Y<y0+(X-x0)*(y1-y0)/(x1-x0)-H/80)&(done[...,3]>.99)&(q[...,:3].min(2)>.3)
        q[...,:3]*=(np.median((done[...,:3]/np.maximum(q[...,:3],1e-3))[see],0)); print(n,'slide light',np.median((done[...,:3]/np.maximum(np.asarray(i)[...,:3]/255,1e-3))[see],0).round(3)); i=picture(q.clip(0,1)); art(i.crop(k),n+'-slide')
        x,y,w,h=frac(k,W,H); in_=lambda p:[round((p[0]-x)/w,4),round((p[1]-y)/h,4)]; s,l=j['seat'],j['lift']
        place[view]=dict(done=frac(box,W,H),slide=[x,y,w,h],lip=[in_(p) for p in j['lip']],middle=in_(s),lift=[round((l[0]-s[0])/w,4),round((l[1]-s[1])/h,4),round(l[2]/s[2],4)])
    json.dump(place,open(D+'/dropin.json','w'),indent=1); print('dropin.json',place)
i=render('toast'); art(i,'toast'); W,H=i.size; i=i.crop((round(W*.45),0,W,H)); art(i.resize((1800,round(1800*i.height/i.width)),Image.LANCZOS),'toast-m')      # a phone shows only the right side
t=render('toast-slice',True); W,H=t.size; b=t.getchannel('A').getbbox(); p=round(W*6/2560); b=(b[0]-p,b[1]-p,b[2]+p,b[3]+p); art(t.crop(b),'toast-slice'); print('toast overlay',[round(v,4) for v in (b[0]/W,b[1]/H,(b[2]-b[0])/W,(b[3]-b[1])/H)])
o=render('objects',True); c=o.width//4
for i,n in enumerate(('cloud','drawers','armchair','padlock','card','magnifier','paint','letterbox')):
    j=o.crop((i%4*c,i//4*c,i%4*c+c,i//4*c+c)); j=trim(j,j.getchannel('A').getbbox()); q=Image.new('RGBA',(max(j.size),)*2); q.paste(j,((q.width-j.width)//2,(q.height-j.height)//2)); art(q.resize((400,400),Image.LANCZOS),'thing-'+n)
save(render('og'),f'{P}/og.jpg',quality=88,optimize=True)
if not ONLY or 'patient' in ONLY:      # the help section's camera: its shadow fades out before the picture ends
    a=np.asarray(render('patient',True)).astype('float32')/255; h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]+.5; ease=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); A=((a[...,3]-.04)/.96).clip(0,1); A=A*ease(A/.2)*ease(np.minimum(np.minimum(x,w-x)/(w*.07),np.minimum(y,h-y)/(h*.05)))
    i=picture(np.dstack([a[...,:3],A])); save(trim(i,i.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox(),4),f'{D}/../help/patient.webp',quality=93,method=5,alpha_quality=95)
for n in ('share','share-m'):      # and so do those of the two boxes, with the thin haze far from them
    if ONLY and n not in ONLY: continue
    a=np.asarray(render(n,True)).astype('float32')/255; h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]+.5; ease=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); A=((a[...,3]-.035)/.965).clip(0,1); A=A*ease(A/.2)*ease(np.minimum(np.minimum(x,w-x)/(w*.05),np.minimum(y,h-y)/(h*.05)))
    art(picture(np.dstack([a[...,:3],A])),n)
# ---- captures: cut, never retouched
g=Image.new('RGB',(1206,2352),(255,255,255)); g.paste(shot('iphone-library-grid-light').crop((0,330,1206,2622)),(0,60)); ui(g,'ui-grid'); ui(g.crop((0,0,1206,1880)),'ui-grid-m')      # the page's rounded corners need some white above the first row
c=shot('crop-search-light'); ui(c.crop((50,18,991,146)),'ui-search'); ui(c.crop((0,504,1206,1326)),'ui-found')      # what was typed, cut just inside the field's outline, and what it found
ui(shot('iphone-editor-wb-dark').crop((49,955,1157,2300)),'ui-white-balance')
c=shot('iphone-editor-color-light')
for n,y in (('blue',727),('cyan',1086),('magenta',1445),('yellow',1804)): ui(c.crop((58,y+4,1148,y+356)),'ui-depth-'+n)
def window(n): return Image.open(S+n+'.png').convert('RGBA')      # a Mac window keeps its transparent corners
c=shot('mac-camera-slots-light')
def table(parts,y0,y1,n):      # parts of the same rows side by side, with some white under the last one
    j=[c.crop((a,y0,b,y1)) for a,b in parts]; g=Image.new('RGB',(sum(p.width for p in j),y1-y0+28),(255,255,255)); x=0
    for p in j: g.paste(p,(x,0)); x+=p.width
    ui(g,n)
table([(482,2198)],106,1249,'ui-mac-slots')
table([(528,884),(1494,1846),(2122,2148)],306,843,'ui-mac-slots-m')      # phones: the empty middle of two columns is left out, so the text stays readable
card=shot('crop-companion-live-activity').crop((19,27,1107,385)); cw,ch=card.size; m=Image.new('L',(cw*2,ch*2)); ImageDraw.Draw(m).rounded_rectangle((10,10,cw*2-10,ch*2-10),150,fill=255)
ui(Image.composite(card,Image.new('RGB',(cw,ch)),m.resize((cw,ch),Image.LANCZOS)),'ui-live-activity')      # black around the card, so that nothing of the wallpaper is left in the corners
DESK='#ffcb98'      # the Mac's desktop
# ---- Apple's frames, whole and upright, with a capture behind the glass
def framed(bezel,s,n,phone=None,trim=False):
    f=Image.open(f'{K}/{bezel}.png').convert('RGBA'); x,y=(f.width-s.width)//2,(f.height-s.height)//2; a=f.getchannel('A')
    from PIL import ImageDraw
    out=a.point(lambda v:255 if v>0 else 0); fill=out.copy(); ImageDraw.floodfill(fill,(f.width//2,f.height//2),128)     # 128 = the hole
    hole=fill.point(lambda v:255 if v==128 else 0); from PIL import ImageFilter; hole=hole.filter(ImageFilter.MaxFilter(5)); base=Image.new('RGBA',f.size); full=Image.new('RGBA',f.size); full.paste(s,(x,y)); base.paste(full,(0,0),hole); o=Image.alpha_composite(base,f); o=o.crop(a.point(lambda v:255 if v>8 else 0).getbbox()) if trim else o; ui(o,n)
    if phone: ui(o.crop((round(o.width*phone[0]),0,round(o.width*phone[1]),o.height)),n+'-m')      # what a phone can show of it, and some more on both sides: the screen's edge does the cutting
framed('bezels/iPad Pro 2024 13 Landscape',shot('ipad-library-light'),'ipad',(0,.47)); framed('bezels/iPhone 17 Pro Portrait Silver',shot('iphone-editor-capegold-light'),'iphone')
# the Mac window at its own size on a plain desktop, a little lower than the middle because of the notch
c=window('mac-editor-light'); g=Image.new('RGBA',(3024,1964),DESK); g.alpha_composite(c,((g.width-c.width)//2,100)); framed('bezels/MacBook Pro M5 14-inch Silver',g.convert('RGB'),'macbook',(.64,.95),True)
DUO='bezels-duo/iPhone Duo - Star White - '; framed(DUO+'Outer Closed Portrait',shot('duo-closed-editor-light'),'duo-closed',None,True); framed(DUO+'Inner Open Landscape',shot('duo-open-library-light'),'duo-open',None,True)
# ---- icon
i=Image.open(K+'/icon/icon-light-1024.png').convert('RGB'); ui(i.resize((256,256),Image.LANCZOS),'icon')
save(i.resize((180,180),Image.LANCZOS),f'{P}/apple-touch-icon.png',optimize=True)
def rounded(n):
    m=Image.new('L',(1024,1024),0); ImageDraw.Draw(m).rounded_rectangle((0,0,1023,1023),230,fill=255); q=i.copy(); q.putalpha(m); return q.resize((n,n),Image.LANCZOS)
save(rounded(96),f'{P}/favicon-96.png',optimize=True); save(rounded(48),f'{P}/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
for j in jobs: j.result()
