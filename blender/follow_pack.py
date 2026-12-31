"""Turns the renders of follow.py into what the page needs: pictures in src/assets/home/ and the numbers that place them in follow.json.
usage: python follow_pack.py <renders dir> <kit dir>      (needs numpy and Pillow; the kit has the app's captures)
The page turns and tilts a flat, evenly lit picture of the dial. The light on it stands still: follow-shade is the scene's light and
shade on the bare dial, as black with alpha, and lies over it. follow-bead is the bead with its shadow, follow-glass the shine of the glass.
The iPhone is part of the base, with the app as it is after the switch. follow-slots and follow-balance are two pieces of its screen
before it, taken from the same picture made with the other capture, so nothing but the text differs."""
import sys, os, json; import numpy as np; from PIL import Image, ImageDraw, ImageFilter; from iphone_pack import *
R,KIT=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','src/assets/home'); J={}; LUM=np.array([.3,.59,.11],'float32')
def save(im,n,q): im.save(f'{D}/{n}.webp',quality=q,method=6,alpha_quality=95); print(n,im.size,os.path.getsize(f'{D}/{n}.webp')//1024,'KB')
frac=lambda b,W,H: [round(v,5) for v in (b[0]/W,b[1]/H,(b[2]-b[0])/W,(b[3]-b[1])/H)]
def pad(b,p,W,H): return (max(0,b[0]-p),max(0,b[1]-p),min(W,b[2]+p),min(H,b[3]+p))
PIECES=dict(slots=(0,1000,CW,1745),balance=(0,668,CW,982))      # of the screen: what changes with the slot, and what changes with the white balance
GLOW=[v/255 for v in (0x74,0x26,0x55)]
gains=[]
for view,m in (('desktop',''),('mobile','-m')):
    I=json.load(open(f'{R}/follow{m}-base.json')); W,H=I['size']; load=lambda n: np.asarray(Image.open(f'{R}/follow{m}-{n}.png').convert('RGBA')).astype('float32')/255
    base=load('base'); B=base[...,:3]; rot=np.array(I['rot']); pos=np.array(I['pos']); dial=np.array(I['dial']); c=rot.T@(dial-pos); F=I['lens']*100; u=F/-c[2]         # 100 = the width of the render
    axis=lambda v: (lambda q:[q[0],-q[1],q[2]])(rot.T@np.array(v,float)); M=axis((1,0,0))+[0]+axis((0,-1,0))+[0]+axis((0,0,1))+[0,0,0,0,1]
    art=lambda p: (lambda q:(W*(.5+q[0]/-q[2]*I['lens']),H*.5-q[1]/-q[2]*I['lens']*W))(rot.T@(np.asarray(p,float)-pos))
    # for every pixel around the dial: where it is on the dial's top, 1 = the edge
    ring=[art(dial+I['radius']*np.array([np.cos(t),np.sin(t),0])) for t in np.arange(0,2*np.pi,.05)]; x0,y0=[int(min(p[i] for p in ring))-6 for i in (0,1)]; x1,y1=[int(max(p[i] for p in ring))+7 for i in (0,1)]
    yy,xx=np.mgrid[y0:y1,x0:x1]+.5; ray=np.stack([(xx/W-.5)/I['lens'],(.5-yy/H)*H/W/I['lens'],-np.ones_like(xx)],-1)@rot.T; k=(dial[2]-pos[2])/ray[...,2]; X=(pos[0]+k*ray[...,0]-dial[0])/I['radius']; Y=(pos[1]+k*ray[...,1]-dial[1])/I['radius']; rho=np.hypot(X,Y); px=1/(I['radius']*u*W/100)
    S=(B[y0:y1,x0:x1]@LUM); card=rho<.835; metal=(rho>.865)&(rho<.985); shade=np.zeros_like(S); tc,tm=np.percentile(S[card],92),np.percentile(S[metal],95)
    shade=np.where(rho<.85,1-S/tc,1-S/tm).clip(0,.85); near=Image.fromarray((shade*255).astype('uint8')).filter(ImageFilter.GaussianBlur(W/2200)); shade=np.asarray(near).astype('float32')/255*(1-smooth(1-2*px,1+px,rho))
    box=(x0,y0,x1,y1)
    # how bright the scene makes the names, the grooves and the cap, measured on the render with everything in place
    full=load('all')[y0:y1,x0:x1,:3]; flat=Image.open(f'{R}/follow-dial.png').convert('RGBA').rotate(90,resample=Image.BICUBIC); fa=np.asarray(flat).astype('float32')/255; n=fa.shape[0]
    at=fa[((1-Y)/2*n).clip(0,n-1).astype(int),((X+1)/2*n).clip(0,n-1).astype(int)]; lit=at[...,:3]*(1-shade)[...,None]
    line=lambda q:np.array([np.polyfit(lit[q][:,c],full[q][:,c],1) for c in range(3)]).T; flat_=lambda q:np.array([full[q].mean(0)/lit[q].mean(0),[0,0,0]])
    gains.append([flat_(rho<.24),line((rho>.32)&(rho<.8)),np.array([(np.percentile(full[metal],88,0)-np.percentile(full[metal],12,0))/(np.percentile(lit[metal],88,0)-np.percentile(lit[metal],12,0)),[0,0,0]])])
    k=gains[-1][2]; k[1]=np.median(full[metal],0)-k[0]*np.median(lit[metal],0); gains[-1].append(flat_((rho>.818)&(rho<.837)))      # for the names two numbers per color, because the dark face catches light that the letters do not show
    # and the glints on the grooves: they stand still too, so they go into the same picture as the shade, in white
    g=gains[0][2]; soft=lambda v:np.asarray(Image.fromarray(((v*metal).clip(0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(W/170))).astype('float32')/255; have=((at[...,:3]*g[0]+g[1])*(1-shade)[...,None])@LUM; shine=soft(full@LUM-have)/np.maximum(soft(np.ones_like(S)),.02); shine=((shine-np.percentile(shine[metal],25))*1.5).clip(0,.6)*smooth(.85,.88,rho)*(1-smooth(1-2*px,1,rho))
    both=1-(1-shade)*(1-shine); save(pic(np.repeat((shine/np.maximum(both,1e-3))[...,None],3,-1),both),f'follow{m}-shade',86)
    dark=smooth(.95-px,.95+px,rho)*(1-smooth(1,1+2*px,rho)); under=base.copy(); under[y0:y1,x0:x1,:3]*=(1-.8*dark)[...,None]      # shows between the teeth of the edge
    # the iPhone and both shadows, on a larger picture, and the camera over them
    p=Phone(f'{R}/follow{m}-phone'); PW,PH=p.W,p.H; ex,ey,ex1,ey1=p.ext; w_,h_=round(PW/(ex1-ex)),round(PH/(ey1-ey)); ox,oy=round(-ex*w_),round(-ey*h_); P=p.P; mob=view=='mobile'; unit=w_/(500 if mob else 1100); edge=p.rim(0,.07) if mob else p.rim(.05,.07)
    sh,soft=p.shadow(unit,edge); glow=(soft(80,10,14)*1.5).clip(0,1)*.55*edge; two=[]      # the table is a little lighter around the dark phone, or its shadow would not show on plum
    cam=np.zeros((PH,PW,4),'float32'); w=np.s_[max(0,oy):min(PH,oy+h_),max(0,ox):min(PW,ox+w_)]; x,y=max(0,-ox),max(0,-oy); cam[w]=np.asarray(pic(under[...,:3],under[...,3]).resize((w_,h_),Image.LANCZOS)).astype('float32')[y:y+w[0].stop-w[0].start,x:x+w[1].stop-w[1].start]/255
    for n in ('followed','companion'):
        O,A=over(np.array(GLOW,'float32'),glow,np.zeros((PH,PW,3),'float32'),np.zeros((PH,PW),'float32')); O,A=over(np.array([.055,0,.04],'float32'),sh,O,A); O,A=over(p.show(screen(KIT,f'iphone-camera-{n}-dark')),p.a,O,A)
        O,A=over(cam[...,:3],cam[...,3],O,A); two.append(pic(O/np.maximum(A,1e-3)[...,None],A))
    after,before=two; bb=pad(after.getchannel('A').point(lambda v:255*(v>4)).getbbox(),4,PW,PH); spot=lambda b:frac((b[0]-ox,b[1]-oy,b[2]-ox,b[3]-oy),w_,h_)
    save(after.crop(bb),f'follow{m}',92); place={}
    k=back(P); on=lambda x,y,k=k:(lambda d:((k[0]*x+k[1]*y+k[2])/d,(k[3]*x+k[4]*y+k[5])/d))(k[6]*x+k[7]*y+1)
    for n,(ax,ay,bx,by) in PIECES.items():
        q=[on(*p) for p in ((ax,ay),(bx,ay),(bx,by),(ax,by))]; b=pad((int(min(p[0] for p in q)),int(min(p[1] for p in q)),int(max(p[0] for p in q))+1,int(max(p[1] for p in q))+1),4,PW,PH)
        mask=Image.new('L',(PW,PH)); ImageDraw.Draw(mask).polygon(q,fill=255); i=before.convert('RGB').convert('RGBA'); i.putalpha(mask.filter(ImageFilter.GaussianBlur(1.2))); save(i.crop(b),f'follow{m}-{n}',90); place[n]=spot(b)
    # the first picture on the screen
    q=[(p[0]*W,p[1]*H) for p in I['screen']]; sb=pad((int(min(p[0] for p in q)),int(min(p[1] for p in q)),int(max(p[0] for p in q))+1,int(max(p[1] for p in q))+1),4,W,H); mask=Image.new('L',(W,H)); ImageDraw.Draw(mask).polygon(q,fill=255); mask=mask.crop(sb).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    first=pic(load('before')[...,:3],np.ones((H,W),'float32')).crop(sb); first.putalpha(mask); save(first,f'follow{m}-first',88)
    # the bead where it ends, with the shadow it throws into the groove
    (bx,by),bz=I['bead'][-1]; br=I['bead_radius']*I['lens']*W/-bz; r=int(br*3); cx,cy=int(bx*W),int(by*H); w=np.s_[cy-r:cy+r,cx-r:cx+r]; only,withb=load('only')[w],load('bead')[w]; yy,xx=np.mgrid[cy-r:cy+r,cx-r:cx+r]+.5; far=np.hypot(xx-bx*W,yy-by*H)/br
    sh=(1-(withb[...,:3]@LUM)/np.maximum(B[w]@LUM,.02)-.015).clip(0,1)*(1-smooth(2.1,2.8,far)); sh*=np.asarray(Image.fromarray((withb[...,3]>.99).astype('uint8')*255).filter(ImageFilter.MinFilter(9))).astype('float32')/255      # outside the rendered window there is no shadow to measure
    A=only[...,3]; a=A+sh*(1-A); o=pic(only[...,:3]*A[...,None]/np.maximum(a,1e-3)[...,None],a); k=o.getchannel('A').point(lambda v:255*(v>5)).getbbox(); k=pad(k,4,2*r,2*r); save(o.crop(k),f'follow{m}-bead',92); o=(cx-r+k[0],cy-r+k[1],cx-r+k[2],cy-r+k[3])
    # what the glass adds
    q=[(p[0]*W,p[1]*H) for p in I['tube']]; gb=pad((int(min(p[0] for p in q)),int(min(p[1] for p in q)),int(max(p[0] for p in q))+1,int(max(p[1] for p in q))+1),int(W*.004),W,H); w=np.s_[gb[1]:gb[3],gb[0]:gb[2]]; g=((load('glass')[w][...,:3]-B[w])/np.maximum(1-B[w],.05)); g=(np.median(g,-1)-.012).clip(0,1)
    mask=Image.new('L',(W,H)); ImageDraw.Draw(mask).polygon(q,fill=255); g*=np.asarray(mask.crop(gb).filter(ImageFilter.GaussianBlur(2))).astype('float32')/255; save(pic(np.ones((*g.shape,3),'float32'),g),f'follow{m}-glass',88)
    P=I['bead']; (ax,ay),z1=P[-1]; (sx,sy),z0=P[0]; ow,oh=o[2]-o[0],o[3]-o[1]
    J[view]=dict(ratio=round(W/H,5),base=spot(bb),**place,first=frac(sb,W,H),shade=frac(box,W,H),bead=frac(o,W,H),glass=frac(gb,W,H),lens=round(F,4),size=round(2*I['radius']*u,4),at=[round(c[0]*u,4),round(-c[1]*u,4)],tilt=[round(float(v),6) for v in M],
        roll=dict(x=round((sx-ax)*W/ow*100,3),y=round((sy-ay)*H/oh*100,3),scale=round(z1/z0,5),origin=[round((ax*W-o[0])/ow*100,2),round((ay*H-o[1])/oh*100,2)]))
# one dial for both layouts, in the light of the first
f=np.asarray(Image.open(f'{R}/follow-dial.png').convert('RGBA')).astype('float32')/255; n=f.shape[0]; y,x=np.mgrid[0:n,0:n]+.5; rho=np.hypot(x-n/2,y-n/2)/(n/2); g=gains[0]; print('gains',[[v.round(2).tolist() for v in k] for k in gains])
G,L=[g[0][i]*(1-smooth(.29,.3,rho))[...,None]+g[1][i]*(smooth(.29,.3,rho)*(1-smooth(.81,.82,rho)))[...,None]+g[3][i]*(smooth(.81,.82,rho)*(1-smooth(.838,.845,rho)))[...,None]+g[2][i]*smooth(.838,.845,rho)[...,None] for i in (0,1)]
save(pic(f[...,:3]*G+L,f[...,3]).resize((1000,1000),Image.LANCZOS),'follow-dial',90)
json.dump(J,open(f'{D}/follow.json','w'),indent=1); print(json.dumps(J['desktop']))
