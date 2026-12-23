import cairocffi as C, math, random, json
from math import sin,cos,pi,exp
W,H=1080,1920
def cl(x,a=0,b=1): return a if x<a else b if x>b else x
def P(t,a,b): return cl((t-a)/(b-a))
def sm(x): return x*x*(3-2*x)
def out(x): return 1-(1-x)**3
def inn(x): return x**3
def back(x,s=2.2): x=cl(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def pop(t,a,d=.45): return max(0,back(P(t,a,a+d))) if t>a else 0
def hx(h,a=1):
    h=h.lstrip('#'); return (int(h[:2],16)/255,int(h[2:4],16)/255,int(h[4:6],16)/255,a)
def mix(a,b,p):
    a,b=hx(a),hx(b); return '#'+''.join('%02x'%round(255*(a[i]+(b[i]-a[i])*p)) for i in range(3))
def sc(c,h,a=1): c.set_source_rgba(*hx(h,a))
def lin(c,x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for i,s in enumerate(st): g.add_color_stop_rgba(i/(len(st)-1),*(hx(*s) if isinstance(s,tuple) else hx(s)))
    c.set_source(g)
def rad(c,x,y,r,*st):
    g=C.RadialGradient(x,y,0,x,y,r)
    for i,s in enumerate(st): g.add_color_stop_rgba(i/(len(st)-1),*(hx(*s) if isinstance(s,tuple) else hx(s)))
    c.set_source(g)
def bg(c,*st): lin(c,0,0,0,H,*st); c.rectangle(-W,-H,3*W,3*H); c.fill()
def glow(c,x,y,r,h,a=.6): rad(c,x,y,r,(h,a),(h,a*.35),(h,0)); c.arc(x,y,r,0,2*pi); c.fill()
def circ(c,x,y,r): c.new_sub_path(); c.arc(x,y,max(r,.01),0,2*pi)
def ell(c,x,y,a,b):
    c.save(); c.translate(x,y); c.scale(max(a,.01),max(b,.01)); c.new_sub_path(); c.arc(0,0,1,0,2*pi); c.restore()
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path()
    c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def blob(c,x,y,r,seed=0,t=0,amp=.1,n=9,sx=1,sy=1):
    pts=[]
    for i in range(n):
        a=2*pi*i/n; q=r*(1+amp*sin(seed*7.1+i*2.4+t*2.2)); pts.append((x+cos(a)*q*sx,y+sin(a)*q*sy))
    smooth(c,pts)
def smooth(c,p):
    n=len(p); m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    c.move_to(*m(p[-1],p[0]))
    for i in range(n):
        a=m(p[i-1],p[i]); q=p[i]; b=m(p[i],p[(i+1)%n])
        c.curve_to(a[0]+(q[0]-a[0])*2/3,a[1]+(q[1]-a[1])*2/3,b[0]+(q[0]-b[0])*2/3,b[1]+(q[1]-b[1])*2/3,*b)
    c.close_path()
def shade(c,path,base,dark,dx=-14,dy=-8):
    "aplat + croissant d'ombre"
    c.save(); path(); sc(c,dark); c.fill_preserve(); c.clip(); c.translate(dx,dy); path(); sc(c,base); c.fill(); c.restore()
def line(c,pts,w,h,a=1):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(w); sc(c,h,a)
    c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.stroke()
def curve(c,a,b,d,w,h,al=1):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(w); sc(c,h,al); c.move_to(*a)
    c.curve_to(a[0]+(b[0]-a[0])*2/3,a[1]+(b[1]-a[1])*2/3,d[0]+(b[0]-d[0])*2/3,d[1]+(b[1]-d[1])*2/3,*d); c.stroke()
def font(c,s,w=900): c.select_font_face(f'NunitoK{w}'); c.set_font_size(s)
def text(c,s,x,y,size,col='#ffffff',stroke=None,sw=0,w=900,sh=None):
    font(c,size,w); e=c.text_extents(s); X=x-e[4]/2; Y=y+size*.35
    c.set_line_join(C.LINE_JOIN_ROUND)
    if sh: c.move_to(X+sh[0],Y+sh[1]); c.text_path(s); sc(c,sh[2]); c.set_line_width(sw or 1); c.fill_preserve(); c.stroke()
    if stroke: c.move_to(X,Y); c.text_path(s); sc(c,stroke); c.set_line_width(sw); c.stroke()
    c.move_to(X,Y); c.text_path(s); sc(c,col); c.fill()
def width(c,s,size,w=900): font(c,size,w); return c.text_extents(s)[4]
class T:
    def __init__(s,c,x=0,y=0,k=1,r=0,ky=None): s.a=(c,x,y,k,r,ky)
    def __enter__(s): c,x,y,k,r,ky=s.a; c.save(); c.translate(x,y); c.rotate(r); c.scale(max(k,.001),max(k if ky is None else ky,.001))
    def __exit__(s,*a): s.a[0].restore()
def pill(c,s,x,y,k,size=64,col='#3b2bff',dark='#140a5e',tc='#ffffff',r=None,rot=0,num=None):
    if k<=0.01: return
    with T(c,x,y,k,rot):
        w=width(c,s,size)+size*1.1; h=size*1.65; rad_=h/2 if r is None else r
        rr(c,-w/2+10,-h/2+12,w,h,rad_); sc(c,dark); c.fill()
        rr(c,-w/2,-h/2,w,h,rad_); sc(c,col); c.fill()
        text(c,s,0,0,size,tc)
def face(c,r,mood='ok',t=0,seed=0,look=(0,0),col='#0b1f5c'):
    bl=.1 if (t*1.0+seed*.37)%2.7<.1 else 1
    for s in(-1,1):
        ell(c,s*r*.34+look[0]*r*.12,-r*.08+look[1]*r*.12,r*.13,r*.17*bl); sc(c,col); c.fill()
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(r*.09); sc(c,col); c.new_sub_path()
    if mood=='ok': c.arc(0,r*.12,r*.2,.15*pi,.85*pi); c.stroke()
    elif mood=='sad': c.arc(0,r*.42,r*.18,1.15*pi,1.85*pi); c.stroke()
    elif mood=='wow': ell(c,0,r*.3,r*.12,r*.17); c.fill()
    elif mood=='joy':
        c.arc(0,r*.12,r*.26,0,pi); c.close_path(); c.fill()
        c.save(); c.arc(0,r*.12,r*.26,0,pi); c.close_path(); c.clip(); ell(c,0,r*.38,r*.16,r*.12); sc(c,'#ff4d7a'); c.fill(); c.restore()
def cell(c,x,y,r,base,dark,nuc,t=0,seed=0,mood=None,rot=0,amp=.07):
    with T(c,x,y,1,rot):
        shade(c,lambda:blob(c,0,0,r,seed,t,amp),base,dark,-r*.16,-r*.12)
        if mood: face(c,r,mood,t,seed)
        else: circ(c,r*.08,r*.05,r*.34); sc(c,nuc); c.fill(); circ(c,0,-r*.03,r*.13); sc(c,'#ffffff',.5); c.fill()
PAL=[('#ff2f95','#b8006e','#ffb3d4'),('#fdd800','#ff9a1f','#fff0a8'),('#05c1af','#08828f','#b8fff2'),('#653ddf','#3d1a9e','#cdbaff'),('#fa572d','#b8261a','#ffd0b8'),('#20affe','#0a62e0','#c4e6ff')]
def stars(c,t,n=60,col='#8d7bff',seed=3,vy=-12):
    R=random.Random(seed)
    for i in range(n):
        x=R.random()*W*1.2-W*.1; y=(R.random()*2200+vy*t*(.5+R.random()))%2200-140; s=(4+R.random()*9)*(.6+.4*sin(t*3+i))
        sc(c,col,.25+.5*R.random()); c.move_to(x,y-s*2); c.curve_to(x,y,x,y,x+s*2,y); c.curve_to(x,y,x,y,x,y+s*2); c.curve_to(x,y,x,y,x-s*2,y); c.curve_to(x,y,x,y,x,y-s*2); c.fill()
def rays(c,x,y,t,col,a=.12,n=9):
    "vagues verticales ton sur ton, comme les fonds des references"
    c.set_line_width(30); c.set_line_cap(C.LINE_CAP_BUTT); sc(c,col,a*.9)
    for i in range(n):
        X=i*150-60; c.move_to(X,-300)
        for j in range(56): Y=-300+j*48; c.line_to(X+30*sin(Y*.0125+t*1.6),Y)
        c.stroke()
def burst(c,x,y,p,col,n=14,R=260,seed=1,w=12):
    if not 0<p<1: return
    r=random.Random(seed); q=out(p)
    for i in range(n):
        a=2*pi*i/n+r.random()*.3; k=.6+.5*r.random(); r1=R*k*q; r0=R*k*max(0,q*1.5-.5)*.98
        line(c,[(x+cos(a)*r0,y+sin(a)*r0),(x+cos(a)*r1,y+sin(a)*r1)],w*(1-p)+.5,col[i%len(col)])
# ---------------- personnage original
SK,SKD='#ffc7a1','#f29b78'; HR,HRD='#7a3b1e','#52230f'
def body_path(c,b=0):
    c.new_path(); c.move_to(-118,-300); c.curve_to(-140,-430,-130,-560+b,-70,-585+b); c.line_to(70,-585+b); c.curve_to(130,-560+b,140,-430,118,-300); c.curve_to(60,-282,-60,-282,-118,-300); c.close_path()
def hero(c,x,y,k,t,L=(-190,-330),R=(190,-330),mood='ok',look=(0,0),hood=('#ffc21a','#f08a00'),pants=('#3b35c9','#261f8f'),hair=(HR,HRD),brow=0,tilt=0,walk=0,kid=False,brain=0,flip=1):
    b=5*sin(t*3.4); c.save(); c.translate(x,y); c.scale(k*flip,k)
    ell(c,0,4,210,34); sc(c,'#0a2a6e',.28); c.fill()
    for s in(-1,1):
        lx=s*58; kn=walk*s*40
        line(c,[(lx*.95,-310),(lx+s*6+kn*.5,-165),(lx+s*4+kn,-40)],78,pants[0] if s<0 else pants[1])
        c.save(); c.translate(lx+s*10+kn,-6); c.new_path(); c.move_to(-46,0); c.curve_to(-50,-58,10,-62,24,-40); c.curve_to(48,-34,66,-22,62,0); c.close_path(); 
        c.restore(); 
        def shoe(): 
            c.new_path(); X=lx+s*10+kn; c.move_to(X-46,0); c.curve_to(X-50,-60,X+44,-60,X+50*(1 if s>0 else 1),0); c.close_path()
        shade(c,shoe,'#ffffff','#c9d4f5',-10,-8)
    # bras arriere/avant
    for (hx_,hy),s in((L,-1),(R,1)):
        sh=(s*100,-535+b); el=((sh[0]+hx_)/2+s*38,(sh[1]+hy)/2+34)
        col=hood[0] if s<0 else hood[1]
        curve(c,sh,el,(hx_,hy),66,col); 
        dx,dy=hx_-el[0],hy-el[1]; d=math.hypot(dx,dy) or 1
        circ(c,hx_+dx/d*30,hy+dy/d*30,36); sc(c,SK if s<0 else SKD); c.fill()
    shade(c,lambda:body_path(c,b),hood[0],hood[1],-46,0)
    rr(c,-62,-420,124,74,26); sc(c,hood[1]); c.fill()
    rr(c,-34,-640+b,68,80,20); sc(c,SKD); c.fill()
    ell(c,0,-582+b,74,24); sc(c,hood[1]); c.fill()
    c.translate(0,-610+b); c.rotate(tilt)
    for s in(-1,1): ell(c,s*136,-118,30,36); sc(c,SK if s<0 else SKD); c.fill()
    def head():
        c.new_path(); c.move_to(-136,-170); c.curve_to(-140,-40,-86,18,0,18); c.curve_to(86,18,140,-40,136,-170); c.curve_to(136,-310,-136,-310,-136,-170); c.close_path()
    shade(c,head,SK,SKD,-26,-10)
    if brain:
        c.save(); ell(c,0,-236,128,92); sc(c,'#2a0a4e'); c.fill_preserve(); c.clip(); brain_(c,0,-226,.50*brain,t); c.restore()
        ell(c,0,-236,128,92); c.set_line_width(12); sc(c,hair[0]); c.stroke()
    else:
        def hr():
            c.new_path(); c.move_to(-150,-130); c.curve_to(-182,-262,-120,-338,-40,-322); c.curve_to(-14,-372,70,-368,72,-326); c.curve_to(150,-320,176,-226,148,-128)
            c.curve_to(134,-150,128,-184,122,-208); c.curve_to(70,-196,20,-206,-14,-232); c.curve_to(-46,-204,-90,-196,-122,-202); c.curve_to(-128,-176,-136,-150,-150,-130); c.close_path()
        shade(c,hr,hair[0],hair[1],-26,-10)
    ox,oy=look[0]*12,look[1]*10; bl=.08 if t%3.1<.11 else 1
    for s in(-1,1):
        ell(c,s*54+ox,-96+oy,17,23*bl); sc(c,'#23104a'); c.fill()
        if bl==1: circ(c,s*54+ox+6,-104+oy,6); sc(c,'#ffffff'); c.fill()
        line(c,[(s*78+ox,-140+oy-brow*3),(s*34+ox,-140+oy+brow*13)],11,hair[1])
        ell(c,s*86,-52,20,12); sc(c,'#ff7f7f',.45); c.fill()
    ell(c,ox*1.2,-64+oy,11,9); sc(c,SKD); c.fill()
    with T(c,ox,-30+oy,1): 
        c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(9); sc(c,'#7a1f3d'); c.new_path()
        if mood=='ok': c.arc(0,-22,28,.2*pi,.8*pi); c.stroke()
        elif mood=='joy': c.arc(0,-16,34,0,pi); c.close_path(); c.fill(); rr(c,-24,-16,48,10,4); sc(c,'#ffffff'); c.fill()
        elif mood=='wow': ell(c,0,0,15,21); c.fill()
        elif mood=='hmm': c.move_to(-20,4); c.curve_to(-6,-10,8,12,24,-2); c.stroke()
    c.restore()
def brain_(c,x,y,k,t):
    with T(c,x,y,k*(1+.02*sin(t*5))):
        for s,(a,b) in((-1,('#ff7ab8','#e0468f')),(1,('#e0468f','#b82a74'))):
            for i,(px,py,r) in enumerate([(70,-110,80),(140,-50,84),(150,40,78),(90,96,76),(60,0,90),(40,-60,60)]):
                circ(c,s*px,py,r); sc(c,a); c.fill()
            c.set_line_width(15); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,b)
            for q in([(40,-130),(90,-80),(40,-60),(110,-30)],[(150,-90),(120,-40),(190,-20),(160,30)],[(40,10),(90,30),(60,80),(120,70)],[(190,50),(140,60),(150,110),(100,130)]):
                p=[(s*u,v) for u,v in q]; c.move_to(*p[0]); c.curve_to(*p[1],*p[2],*p[3]); c.stroke()
        line(c,[(0,-170),(0,160)],10,'#8c1c5c')
