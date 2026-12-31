"""The app's own slide mounts, as Finder and Files show them, and a card for a look at the whole scene, for viewer.py,
and the captures on the phones of help.py.
usage: python mounts.py <kit>/screens-next <out dir>      (needs Pillow; <out dir> is where textures.py writes too)"""
import sys, os; from PIL import Image, ImageDraw, ImageOps
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
for f in sorted(os.listdir(src)):
    if f.startswith('mount-') and f.endswith('.png'): Image.open(f'{src}/{f}').convert('RGB').save(f'{out}/card-{f[6:]}')
for k in ('capegold','bluehour','morningfog'):
    c=Image.open(f'{src}/mac-quicklook-{k}-wide-light.png').convert('RGB'); o=Image.new('RGB',(3000,2133),c.getpixel((20,4))); o.paste(c,(0,0)); o.resize((1500,1066),Image.LANCZOS).save(f'{out}/quick-{k}.png')
    c=Image.open(f'{src}/iphone-quicklook-{k}-light.png').convert('RGB').crop((12,360,1194,2060)); c.save(f'{out}/quick-{k}-m.png')
Image.open(f'{src}/iphone-camera-slots-light.png').convert('RGB').save(f'{out}/phone-camera.png')      # what the phones on the help pages show
# The lock screen has one of the sample photos behind it, not the system's own wallpaper: the clock is lifted off the capture, island and card are cut out of it.
lock=Image.open(f'{src}/iphone-companion-lockscreen.png').convert('RGB'); W,H=lock.size; wall=ImageOps.fit(Image.open(f'{src}/../photos/tulip-velvet.jpg').convert('RGB'),(W,H),Image.LANCZOS,centering=(.62,.5))
clock=Image.new('L',(W,H)); box=(190,280,1010,645)
clock.paste(lock.crop(box).convert('L').point(lambda v: min(255,max(0,round((v-152)*255/14)))),box[:2])      # the clock is brighter than anything behind it
wall.paste(Image.new('RGB',(W,H),(226,206,190)),mask=clock)
for x0,y0,x1,y1,r in ((415,42,792,152,55),(60,1838,1147,2206,78)):
    m=Image.new('L',(W*2,H*2)); ImageDraw.Draw(m).rounded_rectangle((x0*2,y0*2,x1*2,y1*2),r*2,fill=255); m=m.resize((W,H),Image.LANCZOS); wall.paste(lock,mask=m)
wall.save(f'{out}/phone-lock.png')
