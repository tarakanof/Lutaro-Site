"""Crops the CC0 photos to 3:2 film and draws the paper mounts with pen labels.
usage: python make_textures.py <kit/photos> <out dir>"""
import sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
S='/System/Library/Fonts/'
def font(names, size):
    for n,i in names:
        for p in (S+n, S+'Supplemental/'+n):
            if os.path.exists(p): return ImageFont.truetype(p,size,index=i)
    raise SystemExit('no font '+str(names))
PEN=[('Bradley Hand Bold.ttf',0)]
crop={'meadow':(.5,.35),'window-light':(.85,.5),'warm-dust':(.5,.9),'spring-air':(.7,.5)}
for i,c in enumerate(json.load(open(src+'/credits.json'))):
    k=c['file'][:-4]; im=Image.open(f'{src}/{c["file"]}').convert('RGB')
    w,h=im.size; W,H=(w,int(w/1.5)) if w/h<1.5 else (int(h*1.5),h)
    fx,fy=crop.get(k,(.5,.5)); x,y=int((w-W)*fx),int((h-H)*fy)
    im.crop((x,y,x+W,y+H)).resize((1200,800),Image.LANCZOS).save(f'{out}/film-{k}.jpg',quality=92)
    r=random.Random(i*7+3); N=1200
    base=np.array([238,235,227]) if i%3 else np.array([226,226,224])
    n=np.random.default_rng(i).normal(0,1,(N,N))
    soft=np.asarray(Image.fromarray((n*30+128).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2)),float)-128
    a=(base[None,None]+soft[...,None]*.55+n[...,None]*1.6).clip(0,255).astype('uint8')
    m=Image.fromarray(a); d=ImageDraw.Draw(m)
    ink=[(33,38,60),(28,28,30),(150,34,30)][i%3]
    t=Image.new('L',(N,N),0); td=ImageDraw.Draw(t); f=font(PEN,158)
    td.text((N/2,1068),c['look'],font=f,fill=235,anchor='mm')
    t=t.rotate(r.uniform(-2.6,2.6),center=(N/2,1068),resample=Image.BICUBIC)
    m.paste(Image.new('RGB',(N,N),ink),mask=t)
    # printed frame number and the lab's little arrow
    pf=font([('Helvetica.ttc',1)],52); d.text((78,150),str(r.randint(1,36)),font=pf,fill=(120,116,108),anchor='lm')
    d.polygon([(1085,122),(1125,150),(1085,178)],fill=(120,116,108))
    col=[(232,75,75),(245,166,35),(57,194,111),(44,141,239)][i%4]
    if i%2==0: d.ellipse((560,96,670,206),fill=col)
    m.save(f'{out}/mount-{k}.jpg',quality=90)
