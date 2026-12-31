"""Puts the iPhone of `loupe.py phone` and the light box on one table: src/assets/home/light-table.webp, light-table-m.webp and light-table.json.
usage: python loupe_pack.py <renders dir> <kit dir>      (needs numpy and Pillow; the kit has the app's captures)
light-table.json has the place of the wide picture in fractions of the light box, so the page can lay the box out and let the rest follow."""
import sys, os, json; from iphone_pack import *
R,KIT=sys.argv[1:3]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src/assets/home')
for view,m in (('desktop',''),('mobile','-m')):
    p=Phone(f'{R}/loupe{m}-phone'); x0,y0,x1,y1=p.ext; W,H=round(p.W/(x1-x0)),round(p.H/(y1-y0)); mob=view=='mobile'; u=W/(420 if mob else 910)
    i=Image.open(f'{R}/loupe{m}.png').convert('RGBA'); a,b,c,d=[q/k for q,k in zip(i.getchannel('A').getbbox(),(i.width,i.height)*2)]      # the box in its own render
    box=Image.new('RGBA',(p.W,p.H)); box.paste(i.resize((W,H),Image.LANCZOS),(round(-x0*W),round(-y0*H))); box=np.asarray(box).astype('float32')/255
    sh,_=p.shadow(u,p.rim(0,.05) if mob else p.rim(.05,.05),(0,0)); none=np.zeros((p.H,p.W),'float32')
    O,A=over(np.array([.47,.03,.21],'float32'),sh,none[...,None].repeat(3,-1),none); O,A=over(p.show(screen(KIT,'iphone-camera-starters-light')),p.a,O,A); O,A=over(box[...,:3],box[...,3],O,A); o=pic(O/np.maximum(A,1e-3)[...,None],A)
    k=o.getchannel('A').point(lambda v:255*(v>3)).getbbox()
    if mob: k=(round((.0335-x0)*W),k[1],round((.9617-x0)*W),k[3])      # phones show it from edge to edge
    o=o.crop(k); n=f'light-table{m}'; o.save(f'{D}/{n}.webp',quality=92,method=6,alpha_quality=95); print(n,o.size,os.path.getsize(f'{D}/{n}.webp')//1024,'KB')
    if mob: continue
    q=[(x0+x/W-a)/(c-a) for x in (k[0],k[2])]; r=[(y0+y/H-b)/(d-b) for y in (k[1],k[3])]; J=dict(ratio=round((c-a)*W/(d-b)/H,5),at=[round(v,5) for v in (q[0],r[0],q[1]-q[0],r[1]-r[0])])
json.dump(J,open(f'{D}/light-table.json','w'),indent=1); print(J)
