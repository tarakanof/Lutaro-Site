"""Final renders and real app captures to AVIF. usage: python build_images.py <renders dir> <kit dir>"""
import sys; from PIL import Image; import pillow_avif, os
R,K=sys.argv[1:3]; S=K+'/screens/'
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(4)
def _save(im,out,q): im.save(out,quality=q,speed=6); print(out,im.size,os.path.getsize(out)//1024,'KB')
def save(*a): pool.submit(_save,*a)
def fit(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def render(n,out,w,q):
    p=f'{R}/{n}.png'
    if os.path.exists(p): save(fit(Image.open(p).convert('RGBA' if n[2]=='s' else 'RGB'),w),out,q)
render('F-a','a/hero.avif',2400,74); render('F-am','a/hero-m.avif',1170,68); render('F-sa','a/bank.avif',1700,72)
render('F-b','b/hero.avif',2400,74); render('F-bm','b/hero-m.avif',1170,68); render('F-sb','b/tray.avif',1500,70)
e=Image.open(S+'iphone-editor-color-light.png').convert('RGB'); save(fit(e.crop((60,594,1160,1480)),1040),'a/ui-depth.avif',62)
g=Image.open(S+'iphone-library-grid-light.png').convert('RGB'); save(fit(g,900),'b/ui-grid.avif',66)
l=Image.open(S+'iphone-library-list-light.png').convert('RGB'); save(fit(l.crop((20,878,1206,1650)),1040),'b/ui-list.avif',62)
i=Image.open(K+'/icon/icon-light-1024.png').convert('RGB'); save(fit(i,256),'shared/icon.avif',70)
pool.shutdown()
