"""Final renders and real app captures to the masters in src/assets/home. Astro makes the AVIF and WebP sizes from these.
usage: python build_images.py <renders dir> <kit dir>
The kit holds what does not belong in a public repo: Apple's device frames, the app captures and the icon."""
import sys, os; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
R,K=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..'); D=os.path.join(ROOT,'src/assets/home'); P=os.path.join(ROOT,'public'); S=K+'/screens/'
os.makedirs(D,exist_ok=True); pool=ThreadPoolExecutor(6); jobs=[]
def _save(im,p,kw): im.save(p,**kw); print(os.path.basename(p),im.size,os.path.getsize(p)//1024,'KB')
def save(im,p,**kw): jobs.append(pool.submit(_save,im,p,kw))
def art(im,n,q=93): save(im,f'{D}/{n}.webp',quality=q,method=5,alpha_quality=95)
def ui(im,n): save(im,f'{D}/{n}.webp',lossless=True,method=4)
def render(n,rgba=False): return Image.open(f'{R}/{n}.png').convert('RGBA' if rgba else 'RGB')
def trim(im,box,pad=0): return im.crop((max(0,box[0]-pad),max(0,box[1]-pad),min(im.width,box[2]+pad),min(im.height,box[3]+pad)))
def shot(n): return Image.open(S+n+'.png').convert('RGB')
# ---- renders
for n,m in (('hero-base','hero'),('hero-m-base','hero-m'),('connect','connect'),('connect-m','connect-m')): art(render(n),m)      # flight_css.py adds the slides of the hero
for n in ('tray','loupe'):
    i=render(n,True); art(trim(i,i.getchannel('A').getbbox(),4),n)
art(render('bank',True),'bank')
# the page lays these over the plain bank, so keep them small and remember where they go (fractions of the bank picture)
done=render('bank-done',True); W,H=done.size; box=(round(W*.27),round(H*.16),round(W*.44),round(H*.46)); art(done.crop(box),'bank-done'); art(render('bank-slide',True).crop(box),'bank-slide')
print('bank overlay',[round(v,4) for v in (box[0]/W,box[1]/H,(box[2]-box[0])/W,(box[3]-box[1])/H)])
art(render('toast'),'toast'); t=render('toast-slice',True); W,H=t.size; b=t.getchannel('A').getbbox(); p=round(W*6/2560); b=(b[0]-p,b[1]-p,b[2]+p,b[3]+p); art(t.crop(b),'toast-slice'); print('toast overlay',[round(v,4) for v in (b[0]/W,b[1]/H,(b[2]-b[0])/W,(b[3]-b[1])/H)])
o=render('objects',True); c=o.width//4
for i,n in enumerate(('cloud','envelope','armchair','padlock','card','magnifier','paint','letterbox')):
    j=o.crop((i%4*c,i//4*c,i%4*c+c,i//4*c+c)); j=trim(j,j.getchannel('A').getbbox()); q=Image.new('RGBA',(max(j.size),)*2); q.paste(j,((q.width-j.width)//2,(q.height-j.height)//2)); art(q.resize((400,400),Image.LANCZOS),'thing-'+n)
save(render('og'),f'{P}/og.jpg',quality=88,optimize=True)
# ---- captures: cut, never retouched
g=Image.new('RGB',(1206,2352),(255,255,255)); g.paste(shot('iphone-library-grid-light').crop((0,330,1206,2622)),(0,60)); ui(g,'ui-grid')      # the page's rounded corners need some white above the first row
ui(shot('iphone-library-list-light').crop((20,878,1206,1650)),'ui-list')
ui(shot('iphone-editor-wb-dark').crop((49,769,1157,2327)),'ui-white-balance')
c=shot('iphone-editor-color-light')
for n,y in (('blue',588),('cyan',887),('magenta',1186),('yellow',1485)): ui(c.crop((58,y+6,1148,y+292)),'ui-depth-'+n)
ui(shot('crop-camera-slots-light').crop((0,16,1320,1870)),'ui-slots')
# ---- Apple's frames, whole and upright, with a capture behind the glass
def framed(bezel,screen,n):
    f=Image.open(f'{K}/bezels/{bezel}.png').convert('RGBA'); s=shot(screen); x,y=(f.width-s.width)//2,(f.height-s.height)//2; a=f.getchannel('A')
    from PIL import ImageDraw
    out=a.point(lambda v:255 if v>0 else 0); fill=out.copy(); ImageDraw.floodfill(fill,(f.width//2,f.height//2),128)     # 128 = the hole
    hole=fill.point(lambda v:255 if v==128 else 0); from PIL import ImageFilter; hole=hole.filter(ImageFilter.MaxFilter(5)); base=Image.new('RGBA',f.size); full=Image.new('RGBA',f.size); full.paste(s,(x,y)); base.paste(full,(0,0),hole); ui(Image.alpha_composite(base,f),n)
framed('iPad Pro 2024 13 Landscape','ipad-editor-light','ipad'); framed('iPhone 17 Pro Portrait Silver','iphone-editor-capegold-light','iphone')
# ---- icon
i=Image.open(K+'/icon/icon-light-1024.png').convert('RGB'); ui(i.resize((256,256),Image.LANCZOS),'icon')
save(i.resize((180,180),Image.LANCZOS),f'{P}/apple-touch-icon.png',optimize=True)
from PIL import ImageDraw
def rounded(n):
    m=Image.new('L',(1024,1024),0); ImageDraw.Draw(m).rounded_rectangle((0,0,1023,1023),230,fill=255); q=i.copy(); q.putalpha(m); return q.resize((n,n),Image.LANCZOS)
save(rounded(96),f'{P}/favicon-96.png',optimize=True); save(rounded(48),f'{P}/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
for j in jobs: j.result()
