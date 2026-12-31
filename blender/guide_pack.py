"""The small pictures of docs/design-guide.md: every object on the color it stands on, the line drawings and the colors.
usage: python guide_pack.py      (needs Pillow, and a built site for the drawings: npm run build)
The four pictures of whole pages (home, help, follow, duo) are taken in a browser and not made here."""
import os, re; from PIL import Image
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); A=ROOT+'/src/assets/'; D=ROOT+'/docs/design-guide/'
RED,BLUE,AMBER,PINK,SKY,NIGHT,TURQUOISE,LIME,COBALT='D92509','1746D6','F6B02C','F47FA6','8CCBF2','15161D','10B3A9','CFE53A','1746D6'
PAGE='FFFFFF'                                              # the topics stand on the page itself, light or dark
def on(color,im,w=420):
    im=im.convert('RGBA'); im.thumbnail((w,w),Image.LANCZOS); p=16 if im.getextrema()[3][0]<255 else 0
    g=Image.new('RGB',(im.width+2*p,im.height+2*p),tuple(int(color[i:i+2],16) for i in (0,2,4))); g.paste(im,(p,p),im); return g
OBJECTS={'camera':('home/hero',RED,(.44,.52,.86,.96)),'box':('home/hero',RED,(.06,.44,.42,.96)),'slide':('home/dropin-slide',AMBER,None),'tray':('home/tray',BLUE,None),'dropin':('home/dropin',AMBER,None),
 'light-table':('home/light-table',PINK,None),'viewer':('home/viewer',SKY,None),'boxes':('home/share',SKY,None),'connect':('home/connect','09BFB4',(.04,.12,1,.9)),'toast':('home/toast-slice','E0290A',None),
 'patient':('help/patient',TURQUOISE,None),'cameras':('help/cameras',LIME,None),'letter':('help/letter',AMBER,None),'typing':('help/typing',COBALT,None),
 **{'thing-'+n:('home/thing-'+n,NIGHT,None) for n in ('cloud','drawers','armchair','padlock','card','magnifier','paint','letterbox')},
 **{'topic-'+n:('help/topic-'+n,PAGE,None) for n in ('start','connect','fix','camera','library','pro','more')}}
for n,(src,color,cut) in OBJECTS.items():
    im=Image.open(f'{A}{src}.webp').convert('RGBA'); W,H=im.size
    if cut: im=im.crop((round(cut[0]*W),round(cut[1]*H),round(cut[2]*W),round(cut[3]*H)))
    on(color,im,240 if n.startswith('thing') else 420).save(f'{D}{n}.webp',quality=82,method=6)
# the drawings, in the ink of their section and not in their quiet color, so that they can be seen here
HOME=dict(film=('1746D6','D5E1FF'),dial=('F6B02C','461E00'),gamma=('07513A','C4F2D9'),iris=('FFA1BF','6B0C33'),mounts=('8CCBF2','14384F'),reel=('451031','F7D9E6'),lens=('FF7F32','471800'),scope=('E6EAEF','434D5C'),
 fold=('18244F','D3DCFB'),scale=('CFE53A','37420A'),bellows=('15161D','C9CCD8'),finder=('D8CDFB','2F1F5E'))
page=open(ROOT+'/dist/index.html').read(); found=re.findall(r'<svg class="ghost"[^>]*viewBox="([^"]+)"[^>]*>(.*?)</svg>',page,re.S)
assert len(found)==len(HOME),'the home page has %d drawings, this list has %d'%(len(found),len(HOME))
for (kind,(bg,ink)),(view,body) in zip(HOME.items(),found):
    x,y,w,h=map(float,view.split()); p=.05*max(w,h); body=re.sub(r' data-astro-cid-\w+(="[^"]*")?','',body)
    style='path,rect,circle,line,polyline{fill:none;stroke:#%s;stroke-width:7;stroke-linecap:round;stroke-linejoin:round}.fine,.fine path{stroke-width:3}text{font:800 120px -apple-system,Helvetica,Arial,sans-serif;letter-spacing:-.04em;fill:#%s}'%(ink,ink)
    open(f'{D}line-{kind}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-p:g} {y-p:g} {w+2*p:g} {h+2*p:g}"><style>{style}</style><rect x="{x-p:g}" y="{y-p:g}" width="{w+2*p:g}" height="{h+2*p:g}" style="fill:#{bg};stroke:none"/>{body}</svg>\n')
# the colors, read from the styles, so that this picture cannot disagree with the page
def css(rule,text): return dict(re.findall(r'--([\w-]+): (#[0-9a-f]+)',re.search(r'^\s*'+re.escape(rule)+r' \{([^}]*)',text,re.M).group(1)))
def cell(i,name,bg,head,ink,line,w=300,h=132,cols=3):
    x,y=i%cols*w,i//cols*h; t=lambda size,dy,fill,body,weight=400: f'<text x="{x+18}" y="{y+dy}" font-size="{size}" font-weight="{weight}" fill="{fill}">{body}</text>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'+(f'<g fill="none" stroke="{line}" stroke-width="3"><circle cx="{x+w-66}" cy="{y+66}" r="52"/><circle cx="{x+w-66}" cy="{y+66}" r="26"/></g>' if line else '')+t(25,44,head,name,800)+t(15,74,ink,'bg '+bg)+t(15,94,ink,f'head {head}, ink {ink}')+t(15,114,ink,'line '+(line or 'none'))
def sheet(name,cells,w=900,h=132,cols=3): n=-(-len(cells)//cols)*h; open(D+name,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {n}" font-family="-apple-system,Helvetica,Arial,sans-serif">'+''.join(cells)+'</svg>\n')
home,base,read=[open(ROOT+'/src/'+f).read() for f in ('pages/index.astro','layouts/Base.astro','layouts/Reading.astro')]
SECTIONS=re.findall(r'<section class="(\w+)',home); C=[css('.'+n,home) for n in SECTIONS]
sheet('colors-home.svg',[cell(i,n,c['bg'],c.get('head',c['ink']),c['ink'],c.get('ghost')) for i,(n,c) in enumerate(zip(SECTIONS,C))])
PAGES=dict(turquoise='help, setup',cobalt='profile format',lime='cameras, 404',lilac='privacy',amber='support'); T=[(n,css('.tone-'+n,base),css('.page.tone-'+n,read)) for n in PAGES]
sheet('colors-pages.svg',[cell(i,PAGES[n],a['band'],a['on-band'],a['on-band'],b['band-ghost']) for i,(n,a,b) in enumerate(T)])
print(len(OBJECTS),'objects,',len(found),'drawings,',sum(os.path.getsize(D+f) for f in os.listdir(D))//1024,'KB')
