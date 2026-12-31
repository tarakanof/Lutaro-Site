"""Crops the CC0 photos to 3:2 film and prints the paper mounts: lab type, a stamped name, sorting dots, honest dirt.
usage: python textures.py <kit/photos> <out dir>"""
import sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
F='/System/Library/Fonts/Supplemental/'
STAMP=F+'DIN Condensed Bold.ttf'; LAB=F+'DIN Alternate Bold.ttf'
crop={'meadow':(.5,.35),'window-light':(.85,.5),'warm-dust':(.5,.9),'spring-air':(.7,.5)}
N=1200
# The free profiles that come with the app, each on a photo whose mood suits the name, and the stamp pad it gets. Sample photos, not taken with the profiles.
STARTERS=[('Cinestill 50D','window-light',2),('Fuji 400H','meadow',0),('Vektro 100','northern',1),('Kodak Gold','warm-dust',2),
          ('Kodak Portra 800','dusk-grid',0),('Senova Light','morning-fog',1),('The Ev Pro+','october',2),('Kodak Ektar 100','deep-water',0)]
INK=[(24,44,104),(178,30,26),(30,30,34)]                      # stamp pads: blue, red, black
PAPER=[(240,238,231),(229,229,227),(236,231,219)]
DOT=[(236,72,60),(250,178,30),(40,178,104),(30,120,226)]
def noise(seed,blur,amp):
    a=np.random.default_rng(seed).normal(0,1,(N,N))
    i=Image.fromarray((a*40+128).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(blur))
    b=np.asarray(i,float)-128; return b/(b.std()+1e-6)*amp
def spaced(d,xy,s,f,fill,track):
    w=sum(d.textlength(c,font=f)+track for c in s)-track; x=xy[0]-w/2
    for c in s: d.text((x,xy[1]),c,font=f,fill=fill,anchor='lm'); x+=d.textlength(c,font=f)+track
    return w
def press(mask,seed,rough):
    """rubber on card: thin patches, heavier rim, a few skips"""
    m=np.asarray(mask,float)/255; rim=m-np.asarray(mask.filter(ImageFilter.GaussianBlur(5)),float)/255
    ink=.86+noise(seed,14,.09)+noise(seed+1,1.3,.07)*rough+rim.clip(0,1)*.5
    skip=(noise(seed+2,2.2,1)>2.35)*.7*rough
    return Image.fromarray(((m*(ink-skip)).clip(0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7))
looks=[(c['look'],c['file'][:-4],None) for c in json.load(open(src+'/credits.json'))]
for i,(look,photo,pad) in enumerate(looks+STARTERS):
    k=photo if pad is None else look.lower().replace('+',' plus').replace(' ','-'); im=Image.open(f'{src}/{photo}.jpg').convert('RGB')
    w,h=im.size; W,H=(w,int(w/1.5)) if w/h<1.5 else (int(h*1.5),h)
    fx,fy=crop.get(photo,(.5,.5)); x,y=int((w-W)*fx),int((h-H)*fy)
    im.crop((x,y,x+W,y+H)).resize((1200,800),Image.LANCZOS).save(f'{out}/film-{k}.jpg',quality=92)
    r=random.Random(i*7+3); base=np.array(PAPER[i%3],float)
    a=base[None,None]+(noise(i,2.2,1.5)+noise(i+50,60,1.1)+noise(i+90,.6,1.3))[...,None]
    yy,xx=np.mgrid[0:N,0:N]; edge=np.minimum(np.minimum(xx,N-xx),np.minimum(yy,N-yy))   # handled edges go a little brown
    g=np.exp(-edge/15.)*(.55+.45*np.clip(noise(i+7,30,1),-1,1)); a-=g[...,None]*np.array([7,9,13])
    m=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(m)
    grey=(112,110,106); lab=[(196,52,38),(38,92,170),(70,70,72)][(i+1)%3]
    # printed by the lab: a rule, the frame number, which way up
    f=ImageFont.truetype(LAB,46); num=str(r.randint(1,36)); d.text((92,150),num+('A' if r.random()<.35 else ''),font=f,fill=grey,anchor='lm')
    d.polygon([(1066,124),(1112,150),(1066,176)],fill=grey)
    if i%3==1:
        d.rectangle((92,206,1108,212),fill=lab)
    elif i%3==2: spaced(d,(600,152),'COLOR SLIDE',ImageFont.truetype(LAB,44),lab,9)
    # the name, stamped
    s=look.upper(); size=158 if pad is None else 172; f=ImageFont.truetype(STAMP,size); track=10; t=Image.new('L',(N,N),0); td=ImageDraw.Draw(t)
    while spaced(td,(600,-900),s,f,0,track)>(800 if pad is None else 1010): size-=6; f=ImageFont.truetype(STAMP,size)
    spaced(td,(600+r.uniform(-34,34)*(pad is None),1052+r.uniform(-8,12)),s,f,255,track)
    t=t.rotate(r.uniform(-1.9,1.9),center=(600,1060),resample=Image.BICUBIC); ink=INK[(i*2)%3 if pad is None else pad]
    m.paste(Image.new('RGB',(N,N),ink),mask=press(t,i*11,1))
    # sorting dot, stuck on by hand
    if i%3!=2 and i%2==0:
        x0,y0=600+r.uniform(-60,60),148+r.uniform(-10,10); sh=Image.new('L',(N,N),0); ImageDraw.Draw(sh).ellipse((x0-58,y0-54,x0+62,y0+66),fill=70)
        m.paste(Image.new('RGB',(N,N),(90,84,74)),mask=sh.filter(ImageFilter.GaussianBlur(5))); ImageDraw.Draw(m).ellipse((x0-60,y0-60,x0+60,y0+60),fill=DOT[(i//2)%4])
    if i in (3,9,13):   # one wipe of a marker across the corner: a keeper
        q=Image.new('L',(N,N),0); ImageDraw.Draw(q).line([(-20,300),(300,-20)],fill=215,width=66); m.paste(Image.new('RGB',(N,N),DOT[i%4]),mask=q.filter(ImageFilter.GaussianBlur(1.5)))
    m.save(f'{out}/mount-{k}.jpg',quality=90)
# toast, browned around the edges, with the alpha burnt in
import re
def alpha_mask(size,scale):
    d=re.search(r' d="([^"]+)"',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'alpha-glyph.svg')).read()).group(1); m=Image.new('1',(size,size),0)
    def T(x,y): x,y=1.389709*x-675.679061,1.389709*y-515.580018; x,y=147.94+.343699*x,149.38+.343699*y; return (size/2+(x-512)/1024*size*scale,size/2+(y-512)/1024*size*scale)
    for sub in d.split('Z'):
        if not sub.strip(): continue
        pts=[]; cur=None
        for c,a in re.findall(r'([MLC])([^MLCZ]*)',sub):
            v=[float(x) for x in re.findall(r'-?\d+\.?\d*',a)]; P=[(v[i],v[i+1]) for i in range(0,len(v),2)]
            if c in 'ML': pts+=P; cur=P[-1]
            else:
                for i in range(0,len(P),3):
                    for t in [j/16 for j in range(1,17)]: u=1-t; pts.append(tuple(u**3*cur[q]+3*u*u*t*P[i][q]+3*u*t*t*P[i+1][q]+t**3*P[i+2][q] for q in (0,1)))
                    cur=P[i+2]
        one=Image.new('1',(size,size),0); ImageDraw.Draw(one).polygon([T(*q) for q in pts],fill=1); m=ImageChops.logical_xor(m,one)
    return m.convert('L')
yy,xx=np.mgrid[0:N,0:N]/N*2-1; r=np.maximum(np.abs(xx)**3.2+np.abs(yy)**3.2,0)**(1/3.2)
al=np.asarray(alpha_mask(N,1.02).filter(ImageFilter.GaussianBlur(9)),float)/255
brown=np.clip((r-.52)/.42,0,1)**1.4*.62+noise(5,40,.09)+noise(6,7,.07)+noise(7,1.6,.04)+.12
brown=np.clip(brown,0,1); brown=np.clip(brown+al*(.74+noise(8,9,.10)),0,1)
stops=np.array([[246,212,142],[226,160,78],[156,84,30],[62,28,12]],float); q=brown*3; i0=np.clip(q.astype(int),0,2); fr=(q-i0)[...,None]
Image.fromarray((stops[i0]*(1-fr)+stops[i0+1]*fr).clip(0,255).astype('uint8')).save(f'{out}/toast.png')
