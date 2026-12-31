"""The keyboard of the small computer in viewer.py. Rows as on the home computers of about 1981: numbers, QWERTY, home row, shift row and a long
space bar. All sizes are in keys: 1 is the distance from one key to the next. x goes right, y goes up the slope, z out of it."""
from kit import *
DIN='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
def letters(s): return [('Key'+c,1,c) for c in s]
def digits(shifted): return [('Digit'+c,1,(c,shifted[i]) if shifted else c) for i,c in enumerate('1234567890')]
# every key: its name in a browser's KeyboardEvent.code, its width, what is printed on it (the second of two stands above the first)
WIDE=[
 [('Escape',1,'ESC')]+digits('!@#$%^&*()')+[('Minus',1,('-','_')),('Equal',1,('=','+')),('Backspace',2,'DELETE')],
 [('Tab',1.5,'TAB')]+letters('QWERTYUIOP')+[('BracketLeft',1,('[','{')),('BracketRight',1,(']','}')),('Backslash',1.5,('\\','|'))],
 [('CapsLock',1.75,'CAPS')]+letters('ASDFGHJKL')+[('Semicolon',1,(';',':')),('Quote',1,('\'','"')),('Enter',2.25,'RETURN')],
 [('ShiftLeft',2.25,'SHIFT')]+letters('ZXCVBNM')+[('Comma',1,(',','<')),('Period',1,('.','>')),('Slash',1,('/','?')),('ShiftRight',2.75,'SHIFT')],
 [(None,3.25,None),('Space',8,None),(None,3.75,None)]]
# a phone: ten letters in a row stay, the keys at the sides go
SMALL=[
 [('Escape',1,'ESC')]+digits('')+[('Backspace',1.5,'DEL')],
 [('Tab',1.5,'TAB')]+letters('QWERTYUIOP')+[('BracketLeft',1,'@')],
 [('CapsLock',1.75,'CAPS')]+letters('ASDFGHJKL')+[('Enter',1.75,'RETURN')],
 [('ShiftLeft',2.25,'SHIFT')]+letters('ZXCVBNM')+[('Comma',1,','),('Period',1,'.'),('ShiftRight',1.25,'SHIFT')],
 [(None,3.25,None),('Space',7,None),(None,2.25,None)]]
TILT=(13,8,3,-2,0); RISE=(.70,.63,.60,.62,.60); TRAVEL=.27      # the rows are sculpted: the far ones stand higher and lean towards you
def places(rows):
    """name -> x, y, width, row, print, with 0,0 in the middle of the whole keyboard"""
    w=sum(k[1] for k in rows[0]); out={}
    for r,row in enumerate(rows):
        assert abs(sum(k[1] for k in row)-w)<1e-6,('row',r,'is not as wide as the first'); x=-w/2
        for n,kw,p in row:
            if n: assert n not in out,n; out[n]=(x+kw/2,2-r,kw,r,p)
            x+=kw
    return out,w
def outline(w,d,r,n=8,m=16):
    """a rounded rectangle with points along its sides too, always the same number of them"""
    out=[]
    for sx,sy,a in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        c=[(sx*(w/2-r)+r*math.cos(math.radians(a+90*i/n)),sy*(d/2-r)+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]; out+=c
        ex,ey=(-1,0) if a==0 else (0,-1) if a==90 else (1,0) if a==180 else (0,1); L=(w if ex else d)-2*r; out+=[(c[-1][0]+ex*L*i/m,c[-1][1]+ey*L*i/m) for i in range(1,m)]
    return out
def cap(name,w,row,m,parent,U,at,space=False):
    """one key: a tapered block with a dished top, or a rounded one for the space bar. Returns it and the height of its top at x, y"""
    tw,td,back=w-.36,.66,.075; h=RISE[row]; a=math.tan(math.radians(TILT[row])); half=.32
    if space: tw,td,back=w-.26,.70,.05
    def top(x,y):
        if space: return h-.10*(2*y/td)**2
        e=max(0,abs(x)-(tw/2-half))/half; return h+a*y+.07*min(1,e*e)-.02*(1-(2*y/td)**2)      # hollow from side to side, a little from front to back
    rings=[[(x,y,0) for x,y in outline(w-.05,.95,.09)],[(x,y,.12) for x,y in outline(w-.062,.938,.09)]]; f=.045; R=.13
    for t in (.0,.25,.5,.75,1):
        q=f*(1-math.cos(t*math.pi/2)); p=outline(tw-2*q,td-2*q,R-q); rings.append([(x,y+back,top(x,y)-f*(1-math.sin(t*math.pi/2))) for x,y in p])
    p=outline(tw-2*f,td-2*f,R-f)
    for s in (.93,.85,.75,.62,.48,.33,.18,.05): rings.append([(x*s,y*s+back,top(x*s,y*s)) for x,y in p])
    n=len(p); v=[tuple(c*U for c in q) for r in rings for q in r]; v.append((0,back*U,top(0,0)*U)); F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]; last=(len(rings)-1)*n; F+=[(last+i,last+(i+1)%n,len(v)-1) for i in range(n)]
    me=bpy.data.meshes.new('cap-'+name); me.from_pydata(v,[],F); o=obj('cap-'+name,me,m,parent); o.location=at; smooth(o,50); return o,(lambda x,y:top(x,y)),back,tw
def stamp(o,body,size,x,y,top,back,m,U,wide=None):
    """print on a key, lying on the hollow of its top. size is the height of a capital letter. Signs lower or higher than letters are put in the middle too"""
    cu=bpy.data.curves.new('print','FONT'); cu.body='H'; cu.size=1; cu.font=bpy.data.fonts.load(DIN,check_existing=True); cu.resolution_u=8; t=curve_to_mesh('H',cu,m); cap_h=max(v.co.y for v in t.data.vertices); bpy.data.objects.remove(t)
    cu=bpy.data.curves.new('print','FONT'); cu.body=body; cu.size=size/cap_h; cu.font=bpy.data.fonts.load(DIN,check_existing=True); cu.resolution_u=8; cu.space_character=1.12 if len(body)>1 else 1; p=curve_to_mesh('print-'+body,cu,m,o); xs=[v.co.x for v in p.data.vertices]; mid=(min(xs)+max(xs))/2; k=min(1,wide/(max(xs)-min(xs))) if wide else 1
    if k<1: print('PRINT narrowed',body,round(k,2))
    ys=[v.co.y for v in p.data.vertices]; base=(min(ys)+max(ys))/2 if body in ',.;:\'"-_=+<>^*' else size/2
    for v in p.data.vertices: X,Y=(v.co.x-mid)*k+x,v.co.y+y-base; v.co=(X*U,(Y+back)*U,(top(X,Y)+.004)*U)
    return p
def keyboard(rows,U,parent,caps,more,red,ink,pushed=(),z=0,small=False):
    """builds it and returns the places; pushed names the keys that are down"""
    P,w=places(rows)
    for n,(x,y,kw,r,p) in P.items():
        one=not p or len(p)<=2; o,top,back,tw=cap(n,kw,r,red if n=='Space' else caps if one else more,parent,U,(x*U,y*U,z-(TRAVEL*U if n in pushed else 0)),n=='Space')
        if not p: continue
        if isinstance(p,tuple): [stamp(o,c,.40 if c in ',.\'"' else .33 if c in ';:' else .23,0,(-1,1)[i]*(.19 if c in ';:' else .155),top,back,ink,U) for i,c in enumerate(p)]
        elif len(p)==1: stamp(o,p,.7 if p in ',.' else .40 if small else .34,0,-.05 if p in ',.' else 0,top,back,ink,U)
        else: stamp(o,p,.225 if small else .185,0,0,top,back,ink,U,tw-.16)
    return P,w
def keys_apart(P,pictures=5):
    """name -> number of the picture that shows it pushed. Keys in one picture are never next to each other; the space bar has its own, -1"""
    out={}
    for n,(x,y,w,_,_) in P.items():
        if n=='Space': continue
        near={out[m] for m in out if abs(P[m][0]-x)<(P[m][2]+w)/2+.4 and abs(P[m][1]-y)<1.5}; out[n]=min((i for i in range(pictures) if i not in near),key=lambda i:list(out.values()).count(i))
    return {'Space':-1,**out}
