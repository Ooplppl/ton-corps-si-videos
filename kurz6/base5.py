from bon import *
import sys,subprocess,os,re,time
settle=lambda x,d=.5: ease(x/d)
spring=settle
def pop(t,a,d=.38): return max(0,back(P(t,a,a+d),1.25)) if t>a else 0
LN=json.load(open('lines.json')); FPS=60
gap=[.40,.50,.42,.45,.42,.50,.45,.50]; ST=[.30]
for i in range(8): ST.append(ST[-1]+LN[i]['dur']+gap[i])
END=ST[8]+LN[8]['dur']+2.6
B=[0]+[ST[i]-.14 for i in range(1,9)]+[END]
WD=[]
for i,l in enumerate(LN):
    ws=l['words']; tot=sum(len(w[2])+1 for w in ws); cc=0; X=[0]; Y=[ws[0][0]]
    for a,b,w in ws: X.append((cc+.01)/tot); Y.append(a); cc+=len(w)+1; X.append((cc-.01)/tot); Y.append(b)
    X.append(1); Y.append(l['dur']); sw=re.sub(r' ([!?:])','\u00a0\\1',l['text']).split(' '); N=sum(len(w)+1 for w in sw); p=0; o=[]
    def f(u):
        for j in range(1,len(X)):
            if u<=X[j]: return Y[j-1]+(Y[j]-Y[j-1])*(u-X[j-1])/max(1e-6,X[j]-X[j-1])
        return Y[-1]
    for w in sw: o.append((ST[i]+f(p/N),w)); p+=len(w)+1
    WD.append(o)
def at(i,s,n=0): return [t for t,w in WD[i] if w.lower().startswith(s)][n]
CH=[]
for i,o in enumerate(WD):
    cur=[]
    for j,(t,w) in enumerate(o):
        cur.append((t,w)); L=len(' '.join(x[1] for x in cur)); nx=len(o[j+1][1]) if j+1<len(o) else 99
        if w[-1] in ',.!?:' or (len(w)>3 and L>=11) or L+nx>19: CH.append([cur[0][0],0,' '.join(x[1] for x in cur)]); cur=[]
    if cur: CH.append([cur[0][0],0,' '.join(x[1] for x in cur)])
    CH[-1][1]=ST[i]+LN[i]['dur']+.12
for a,b in zip(CH,CH[1:]): a[1]=min(a[1] or 1e9,b[0])
class Cam:   # camera virtuelle 2D : meme transformation pour tous les plans, dosee par la profondeur
    def __init__(s,c,x=0,y=0,z=1,fx=540,fy=960): s.a=(c,x,y,z,fx,fy)
    def __call__(s,d=1): return _L(s.a,d)
class _L:
    def __init__(s,a,d): s.a,s.d=a,d
    def __enter__(s): c,x,y,z,fx,fy=s.a; k=1+(z-1)*s.d; c.save(); c.translate(fx,fy); c.scale(k,k); c.translate(-fx-x*s.d,-fy-y*s.d)
    def __exit__(s,*e): s.a[0].restore()
def fill(c,h): c.rectangle(-W,-H,4*W,3*H); sc(c,h); c.fill()
def waves(c,t,h,a): 
    c.set_line_width(30); sc(c,h,a)
    for i in range(-6,20):
        X=i*150-60; c.move_to(X,-300); [c.line_to(X+30*sin((-300+j*48)*.0125+t*1.6),-300+j*48) for j in range(56)]; c.stroke()
def bubble(c,x,y,r,col,ring,k):
    if k<=0: return False
    c.save(); c.translate(x,y); c.scale(k,k); circ(c,10,14,r+14); sc(c,'#1a0740',.55); c.fill(); circ(c,0,0,r+14); sc(c,ring); c.fill(); circ(c,0,0,r); sc(c,col); c.fill_preserve(); c.clip(); c.new_path(); return True
def etoile(c,x,y,r,rot=0,n=6,am=.24):
    p=[]
    for i in range(n*2): a=pi*i/n+rot; q=r*(1+(am if i%2==0 else -am)); p.append((x+cos(a)*q,y+sin(a)*q))
    smooth(c,p)
def sens(c,x,y,r,t,k=1,col=('#ff8a1f','#e85312'),mood='joie'):
    "la sensation : petite etoile molle vivante"
    if k<=0: return
    with T(c,x,y,k,.10*sin(t*5)):
        shade(c,lambda:etoile(c,0,0,r,.12*sin(t*3)),col[0],col[1],-r*.12,-r*.10)
        with T(c,0,0,1): face(c,r*.78,{'joie':'joy','calme':'ok','peur':'wow'}.get(mood,'ok'),t,2)
def text_(c,s,x,y,k,r,size=120,col='#feef82',st='#a600c3'):
    with T(c,x,y,k,r): text(c,s,0,0,size,col,st,30); text(c,s,0,0,size,col)
def titre(c,t,k,L,y=250,s=112,col='#fff6c9',st='#a600c3'):
    if k>.01:
        with T(c,540,y,k*(1+.015*sin(t*5)),-.03+.01*sin(t*4)): [text(c,x,0,j*s*1.0,s,col,st,38) for j,x in enumerate(L)]; [text(c,x,0,j*s*1.0,s,col) for j,x in enumerate(L)]

from roto import p1,p3
def dirg(q,p,t,t0,a,b,dec=0,cotes='LR',w=1):
    "rejoue un geste releve sur la reference (de a a b), a partir de t0"
    x=a+(t-t0); 
    if x<a: return q
    v=p(min(x,b)); v2=p(min(max(a,x-.075),b)); k=ease((t-t0)/.22)*w
    for c_,i in(('L',0),('R',2)):
        if c_ in cotes: q['u'+c_]+=(v[i]-q['u'+c_])*k; q['f'+c_]+=(v[i+1]-v[i]-q['f'+c_])*k; q['g'+c_]=max(-55,min(55,(v2[i+1]-v[i+1])*.9))
    return q
def perso(c,x,y,k,t,q,lueur=0,ombre=0,col='#c8ff8a',omb='#0a0638',**kw):
    "personnage + obscurite + lueur de peau, calcules sur sa propre silhouette"
    if lueur>0:
        M=upper(q,'A',x,y,k); hx,hy=M.transform_point(735,600); bx,by=M.transform_point(735,1250); p_=1+.05*sin(t*2.4)
        glow(c,hx,hy,760*k*p_,col,.62*lueur); glow(c,bx,by,900*k*p_,col,.42*lueur); glow(c,x,y-420*k,620*k,col,.25*lueur)
    if ombre<=0 and lueur<=0: person(c,'A',x,y,k,t,q,**kw); return
    if not kw.get('half') and kw.get('al',1): ell(c,x+20*k,y,400*k,56*k); sc(c,'#05031f',.5); c.fill()
    c.push_group(); person(c,'A',x,y,k,t,q,**{**kw,'al':0}); G=c.pop_group(); c.set_source(G); c.paint()
    if ombre>0: sc(c,omb,ombre); c.mask(G)
    if lueur>0:
        c.save(); M=upper(q,'A',x,y,k); hx,hy=M.transform_point(745,640); g=C.RadialGradient(hx,hy,0,hx,hy,900*k)
        for s_,a in((0,.80),(.35,.52),(1,.12)): g.add_color_stop_rgba(s_,*hx_(col,a*lueur))
        c.set_operator(C.OPERATOR_OVER); c.push_group(); c.set_source(g); c.paint(); L_=c.pop_group(); c.push_group(); c.set_source(L_); c.mask(G); Z=c.pop_group(); c.set_source(Z); c.paint_with_alpha(.62); c.restore()
def hx_(h,a): return hx(h,a)
def face(*a,**k): pass
def photon(c,x,y,r,t,k=1,seed=0,mood='joie',al=1):
    "grain de lumiere : coeur blanc, halo, eclats qui tournent"
    if k<=0: return
    pu=1+.07*sin(t*9); glow(c,x,y,r*4.2*k*pu,'#ffd21a',.55*al); glow(c,x,y,r*2.2*k,'#fff3a0',.75*al); c.save(); c.translate(x,y); c.rotate(t*.7); c.scale(k,k)
    for i in range(8):
        a=i*pi/4; L=r*(2.0 if i%2 else 2.9)*(1+.12*sin(t*7+i*2)); c.save(); c.rotate(a); c.move_to(r*.3,-r*.17); c.line_to(L,0); c.line_to(r*.3,r*.17); c.close_path(); sc(c,'#fff6b8',.9*al); c.fill(); c.restore()
    circ(c,0,0,r*.72*pu); sc(c,'#fffdf0',al); c.fill(); c.restore()

# ------------------------------------------------ DECOR : le labo noir
def camera_(c,x,y,k,t,froid):
    with T(c,x,y,k):
        for s in(-1,1): line(c,[(0,150),(s*150,560)],30,'#4a3aa8'); 
        line(c,[(0,150),(0,560)],30,'#5a4ac0'); rr(c,-210,-160,420,320,46); sc(c,'#0a5a9a'); c.fill(); rr(c,-210,-160,400,300,46); sc(c,mix('#7a5af0','#5cc8ff',froid)); c.fill()
        rr(c,150,-86,150,172,26); sc(c,'#2a1a78'); c.fill(); rr(c,286,-112,54,224,22); sc(c,'#4a3aa8'); c.fill(); ell(c,322,0,24,86); sc(c,'#0c0636'); c.fill(); ell(c,326,-18,10,36); sc(c,'#7ff0ff',.8); c.fill()
        rr(c,-150,-230,170,80,24); sc(c,'#4a3aa8'); c.fill(); circ(c,-130,-90,15); sc(c,'#ff3d5a',.4+.6*(sin(t*5)>0)); c.fill()
        if froid>0:
            for i in range(9): X=-190+i*46; h=(34+20*((i*37)%5)/4)*froid; c.move_to(X-20,140); c.line_to(X+20,140); c.line_to(X,140+h); c.close_path(); sc(c,'#d1f4ff'); c.fill()
            rr(c,-210,-160,400,46*froid,30); sc(c,'#eaffff'); c.fill()
            for i in range(10): R=random.Random(i); f_=(t*.3+R.random())%1; circ(c,R.uniform(-240,240)+40*sin(t+i),190+260*f_,(26+20*R.random())*(1-f_)); sc(c,'#d1f4ff',.35*froid*(1-f_)); c.fill()
def labonoir(c,t,cam,n):
    with cam(.45):
        lin(c,0,0,0,1400,mix('#4a78e0','#07042a',n),mix('#7ab0ff','#120a4a',n)); c.rectangle(-W,-400,4*W,2600); c.fill()
        for i in range(-3,11): rr(c,i*170,180,150,1040,14); sc(c,mix('#8fc0ff','#160d58',n),.8); c.fill(); [ (circ(c,i*170+x_,y_,8),sc(c,mix('#5a90e8','#0c0636',n)),c.fill()) for x_ in(22,128) for y_ in(206,1190)]
    with cam(1): c.rectangle(-W,1420,4*W,1200); sc(c,mix('#3a5ac8','#0a0638',n)); c.fill(); c.rectangle(-W,1400,4*W,24); sc(c,mix('#2a46a8','#241a78',n)); c.fill(); ell(c,840,1590,300,60); sc(c,mix('#5a80ec','#1c1262',n)); c.fill()
def m3(a,b,d,p): return mix(a,b,p*2) if p<.5 else mix(b,d,p*2-1)
def s6o(c,t,u):
    en= at(6,"l'énergie"); mo=at(6,'molécules'); pe=at(6,'percutent'); gr=at(6,'grain'); pa=at(6,'parfois'); cam=Cam(c,30*sin(u*.35),20*sin(u*.3),1.35-.33*out(P(u,0,1.3))+.12*ease((t-pe+.5)/1.0),540,960)
    with cam(.35):
        PLATE(c,'cellule',1.12,-65,-60)
        for i in range(12): R=random.Random(i+9); blob(c,R.uniform(-200,1300),(R.uniform(0,2100)-t*16*R.random())%2200-100,60+R.random()*120,i,t*.6,.06); sc(c,'#4ff0e0',.07); c.fill()
    with cam(.7):
        z_=ease((t-mo+.75)/.6); eb=ease((t-en+.25)/.4)
        for x,y,k,r_ in((540-390*z_,960-440*z_,1.75-.95*z_,.10+.3*z_),(1500-570*z_,1500-150*z_,.9,-.3)):    # centrales d'energie
            with T(c,x+10*sin(t+x),y,k,r_+.04*sin(t*.9)):
                rr(c,-240,-118,480,250,125); sc(c,'#a8360f'); c.fill(); rr(c,-240,-130,480,248,124); sc(c,'#ff9a3a'); c.fill(); rr(c,-206,-98,412,184,92); sc(c,'#b83f12'); c.fill_preserve(); c.save(); c.clip(); c.new_path()
                c.set_line_join(C.LINE_JOIN_ROUND); 
                for w_,h_ in((50,'#ffc06a'),(24,'#ffe0a8')): c.set_line_width(w_); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,h_); [((c.move_to(-160+i_*64,-130 if i_%2 else 118),c.curve_to(-160+i_*64+14*sin(t*2+i_),-60 if i_%2 else 50,-165+i_*64,-20 if i_%2 else 10,-158+i_*64+8*sin(t*2+i_),30 if i_%2 else -40)),c.stroke()) for i_ in range(6)]
                for i_ in range(12): Rm=random.Random(i_+70); circ(c,Rm.uniform(-190,190)+8*sin(t*2+i_),Rm.uniform(-80,70)+8*cos(t*1.7+i_),9); sc(c,'#ffd13b'); c.fill()
                c.restore(); c.new_path(); line(c,[(-160,-108),(-40,-112)],12,'#ffd9a0'); f_=.5+.5*sin(t*4); glow(c,0,0,300,'#fff0a0',(.18+.30*f_)*eb)
                if x<800 and z_<1:
                    with T(c,-10,-6,1-z_): face(c,110,'joy' if eb>.4 else 'ok',t,2,(.4*sin(t*1.5),0))
    with cam(1):
        N=9; ag=ease((t-mo+.4)/.8)
        for i in range(N):
            R=random.Random(i+20); a,b_=R.uniform(.5,1.1),R.uniform(.5,1.1); sp=.7+2.3*ag; X=540+390*sin(a*t*sp*.55+i*2.1); Y=900+470*sin(b_*t*sp*.5+i*1.3+1); 
            if i in(0,1):   # le duo qui se percute
                f_=ease((t-pe+.75)/.75); s_=-1 if i==0 else 1; re_=P(t,pe+.03,pe+1.3); X2=540+s_*(560-500*f_*f_)+s_*out(re_)*330; Y2=900+s_*30*(1-f_)+out(re_)*s_*190; w_=ease((t-pe+1.5)/.7); X+= (X2-X)*w_; Y+=(Y2-Y)*w_
            tr=.022/ max(.3,1); 
            col,dk=(('#22e0d0','#0a8a94') if i%2 else ('#ff4f7b','#b8154a')); jt=5*ag*sin(t*9+i)
            for j in(3,2,1): circ(c,X-(390*a*sp*.55*cos(a*t*sp*.55+i*2.1))*.03*j*(1 if i>1 else 0),Y-(470*b_*sp*.5*cos(b_*t*sp*.5+i*1.3+1))*.03*j*(1 if i>1 else 0),46-j*8); sc(c,col,.16*ag); c.fill()
            k=back(P(t,mo-.7+i*.07,mo-.25+i*.07),1.3)
            if k>0:
                with T(c,X+jt,Y,k*(1.0 if i>1 else 1.35),.2*sin(t*3+i)): 
                    for s_ in(-1,1): circ(c,s_*46,26,25); sc(c,dk); c.fill()
                    shade(c,lambda:blob(c,0,0,54,i,t,.05),col,dk,-9,-7); face(c,54,'wow' if t>pe-.2 and i<2 else 'joy' if i%3 else 'ok',t,i,(.5*sin(t*2+i),0))
        for i in range(8):   # eclairs d'energie
            a=i*pi/4+.3+t*.25; e_=P((t-en+.2)*.8+i*.07,0,1) if t>en-.2 else 0; z2=1-ease((t-mo+.75)/.5)
            if 0<e_ and z2>0:
                d=250+230*out(e_)+18*sin(t*5+i)
                with T(c,540+d*cos(a)*.95,960+d*sin(a),back(e_,1.4)*z2,.15*sin(t*4+i)): c.move_to(14,-54); c.line_to(-26,8); c.line_to(-2,8); c.line_to(-14,54); c.line_to(28,-12); c.line_to(4,-12); c.close_path(); sc(c,'#ffe95c'); c.set_line_join(C.LINE_JOIN_ROUND); c.fill_preserve(); c.set_line_width(8); c.stroke()
        burst(c,540,900,P(t,pe,pe+.55),['#ffe95c','#ffffff','#ff4f7b'],20,420,6,20)
        g=P(t,pe+.10,pa+.4); 
        if t>pe+.10: photon(c,540+40*sin(g*7),900-60*ease(P(t,pe+.1,gr))-1050*inn(P(t,pa-.25,pa+.75)),92,t,back(P(t,pe+.10,pe+.6),1.5),5,'wow' if t<gr else 'joie')
    pill(c,'Énergie',540,300,pop(t,en-.1)*(1-ease((t-mo+.5)/.25)),84,'#ffd21a','#8e5a00','#3a1a00'); pill(c,'Un grain de lumière',540,360,pop(t,gr-.1),80,'#ffd21a','#8e5a00','#3a1a00',rot=-.02)
def s7(c,t,u):
    he=at(7,"l'heure"); fo=at(7,'fort'); fi=at(7,'fin'); h=7+9.3*ease((t-B[7]-.2)/(fo+.15-B[7]-.2)); s_=(h-6)/14; lu=math.exp(-((h-16.3)/4.3)**2); cam=Cam(c,-10+8*u,0,1.02+.01*u,540,960); so=cl((h-13)/3.3)
    with cam(.2):
        lin(c,0,0,0,1300,m3('#5ab8ff','#ffc46a','#ff7a5c',so),m3('#9fe0ff','#ffdf9a','#ffb36a',so),m3('#e2fbff','#fff6d0','#ffe9a0',so)); c.rectangle(-W,-400,4*W,2700); c.fill(); a=pi*(1-s_); sx,sy=540+470*cos(a),1080-640*sin(a); glow(c,sx,sy,360,'#fff0a0',.6); circ(c,sx,sy,104); sc(c,mix('#ffe95c','#ffb31a',so)); c.fill(); circ(c,sx-10,sy-10,84); sc(c,mix('#fff7b8','#ffd45c',so)); c.fill()
    with cam(.4):
        for i in range(3): X=(i*520+t*18)%1800-300; Y=470+i*130; [ (rr(c,X+a_,Y+b_,w_,56,28),sc(c,mix('#ffffff','#ffd9c0',so),.85),c.fill()) for a_,b_,w_ in((0,0,230),(50,-38,140))]
        c.move_to(-W,1230); c.curve_to(100,960,420,1010,700,1140); c.curve_to(900,1000,1300,980,2200,1200); c.line_to(2200,2500); c.line_to(-W,2500); c.close_path(); sc(c,m3('#4fd0c0','#e8b06a','#c0589a',so)); c.fill()
    with cam(.7): c.move_to(-W,1300); c.curve_to(200,1190,700,1290,1000,1230); c.curve_to(1300,1190,1600,1250,2200,1240); c.line_to(2200,2500); c.line_to(-W,2500); c.close_path(); sc(c,m3('#1fb98a','#d0884a','#8a3a90',so)); c.fill()
    with cam(1):
        c.rectangle(-W,1440,4*W,1400); sc(c,m3('#5fe08a','#a86a3a','#5a2a80',so)); c.fill(); R_=random.Random(4)
        for i in range(24): x,y=R_.uniform(-200,1300),R_.uniform(1470,1900); [curve(c,(x,y),(x+d_*.6,y-20),(x+d_*(1+.1*sin(t*2+i)),y-44),9,m3('#2fbf6e','#c08a4a','#7a3aa0',so)) for d_ in(-22,0,22)]
        S7P(c,t,u,lu,he,fo,fi)
    with T(c,235-0+305*(1-ease((t-fi+.35)/.4)),300,pop(t,B[7]+.15)*(1-.14*ease((t-fi+.35)/.4))):
        circ(c,10,14,150); sc(c,'#1a0740',.45); c.fill(); circ(c,0,0,150); sc(c,'#2a0d5a'); c.fill(); circ(c,0,0,128); sc(c,'#ffffff'); c.fill()
        for i in range(12): a=i*pi/6; circ(c,104*sin(a),-104*cos(a),7 if i%3 else 11); sc(c,'#2a0d5a'); c.fill()
        m=h*2*pi; g=h/12*2*pi; line(c,[(0,0),(86*sin(m),-86*cos(m))],11,'#7a5af0'); line(c,[(0,0),(58*sin(g),-58*cos(g))],17,'#ff2f95'); circ(c,0,0,13); sc(c,'#2a0d5a'); c.fill()
    pill(c,"Fin d'après-midi",712,300,pop(t,fi-.1),80,'#ff2f95','#6a0b4a')

def fig(c,x,y,k,q,t,lueur=0,ombre=0,omb=None,col='#c8ff8a',nuit='#120a5c',devant=None,**kw):
    "personnage + obscurite + lueur de peau, sur sa propre silhouette"
    if ombre<=0 and lueur<=0: bon(c,x,y,k,q,t,omb,**kw); return
    G=geo(q); hx_c,hy_c=x+G['C'][0]*k,y+(G['C'][1]-q['lift'])*k; bx,by=G['pt'](.4); bx,by=x+bx*k,y+(by-q['lift'])*k; p_=1+.05*sin(t*2.4)
    if lueur>0: glow(c,hx_c,hy_c,620*k*p_,col,.62*lueur); glow(c,bx,by,760*k*p_,col,.48*lueur); glow(c,x,y-160*k,470*k,col,.25*lueur) if kw.get('legs',1) else 0
    if omb: bon(c,x,y,k,q,t,omb,arms='x',**{**kw,'legs':0}) if 0 else (ell(c,x,y+4,230*k*(1-.4*cl(q['lift']/500)),32*k),sc(c,*omb),c.fill())
    c.push_group(); bon(c,x,y,k,q,t,None,**kw); g=c.pop_group(); c.set_source(g); c.paint()
    if ombre>0: sc(c,nuit,ombre); c.mask(g)
    if lueur>0:
        c.push_group(); r_=C.RadialGradient(hx_c,hy_c,0,hx_c,hy_c,1150*k)
        for s_,a in((0,.62),(.35,.44),(1,.16)): r_.add_color_stop_rgba(s_,*hx(col,a*lueur))
        c.set_source(r_); c.mask(g); z=c.pop_group(); c.set_source(z); c.paint_with_alpha(.72)
def grains(c,x,y,t,g,n=30,rx=330,ry=470):
    for i in range(n): R=random.Random(i); f_=(t*.2+R.random())%1; a=R.uniform(0,2*pi); r_=.35+.9*f_; circ(c,x+cos(a)*r_*rx,y+sin(a)*r_*ry,(5+R.random()*8)*(1-f_)); sc(c,'#e6ff9a',.9*g*(1-f_)); c.fill()
def lentille(c,x,y,r,k,dessin,ring='#1668e0'):
    "loupe ronde a anneau bleu, comme leurs zooms dans le corps"
    if k<=.01: return
    c.save(); c.translate(x,y); c.scale(k,k); circ(c,12,18,r+22); sc(c,'#0a0430',.45); c.fill(); circ(c,0,0,r+20); sc(c,ring); c.fill(); circ(c,0,0,r); c.clip(); c.new_path(); dessin(); c.restore(); c.new_path()
def cadre(c,x,y,w,h,a='#4a1fb8',b='#3c169e',m=0):
    rr(c,x,y,w,h,8); sc(c,a); c.fill()
    if m==1: c.save(); rr(c,x,y,w,h,8); c.clip(); c.new_path(); c.move_to(x-20,y+h); c.line_to(x+w*.35,y+h*.35); c.line_to(x+w*.6,y+h*.7); c.line_to(x+w*.75,y+h*.55); c.line_to(x+w+30,y+h); c.close_path(); sc(c,b); c.fill(); circ(c,x+w*.75,y+h*.25,h*.09); sc(c,b); c.fill(); c.restore()
    if m==2: ell(c,x+w/2,y+h*.45,w*.28,h*.24); sc(c,b); c.fill()
def piece(c,cam,t,lum=1):
    "chambre : aplats violets, grand rond de lumiere"
    with cam(.45):
        fill(c,'#653ddf'); 
        cadre(c,-40,560,190,250,m=1); cadre(c,400,330,230,300,m=2); 
        rr(c,770,430,330,430,26); sc(c,'#4a1fb8'); c.fill(); c.save(); rr(c,794,454,282,382,14); c.clip(); c.new_path(); lin(c,0,454,0,836,'#1b1163','#3a2a9c'); c.paint(); stars(c,t,34,'#ffffff',5,-3); circ(c,980,560,46); sc(c,'#ffeaa0'); c.fill(); circ(c,960,548,42); sc(c,'#1d1268'); c.fill(); c.restore(); c.new_path(); c.rectangle(928,454,14,382); sc(c,'#4a1fb8'); c.fill(); c.rectangle(794,640,282,14); c.fill()
        c.new_path(); c.rectangle(-W,-H,4*W,4*H); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); ell(c,620,1180,1000,1010); sc(c,'#1c0a4a',.82); 
        c.fill(); c.set_fill_rule(C.FILL_RULE_WINDING)
def lampe(c,on,app=0):
    x=905; 
    if on>0: glow(c,x,1120,620,'#ffe58a',.5*on)
    rr(c,x-150,1400,420,900,24); sc(c,'#2c5fd8'); c.fill(); rr(c,x-150,1400,420,40,18); sc(c,'#5a8cf5'); c.fill(); rr(c,x-110,1480,400,170,16); sc(c,'#2149b4'); c.fill(); circ(c,x+20,1565,16); sc(c,'#ffd13b'); c.fill()
    rr(c,x-14,1190,28,190,8); sc(c,'#3a1a9e'); c.fill(); rr(c,x-92,1350,184,52,24); sc(c,'#3a1a9e'); c.fill(); rr(c,x-70,1338+9*app,58,20,9); sc(c,'#ff3f78'); c.fill()
    c.move_to(x-86,990); c.line_to(x+86,990); c.line_to(x+142,1210); c.line_to(x-142,1210); c.close_path(); c.set_line_join(C.LINE_JOIN_ROUND); sc(c,mix('#7a5ad8','#fff0a8',on)); c.fill_preserve(); c.set_line_width(18); c.stroke(); c.move_to(x+20,982); c.line_to(x+90,982); c.line_to(x+150,1218); c.line_to(x+50,1218); c.close_path(); sc(c,mix('#5a3cc0','#ffd24a',on)); c.fill()
def tete_lit(c):
    rr(c,-60,1010,900,700,120); sc(c,'#00a896'); c.fill(); rr(c,-20,1060,820,700,90); sc(c,'#0bc2ae'); c.fill()
    for x in(110,390,670): circ(c,x,1150,13); sc(c,'#00a896'); c.fill()
    c.save(); c.translate(140,1310); c.rotate(-.10); rr(c,-190,-100,420,230,90); sc(c,'#d9e2ff'); c.fill(); rr(c,-190,-112,420,215,88); sc(c,'#ffffff'); c.fill(); c.restore()
def couette(c,t):
    b=5*sin(t*2.2); c.new_path(); c.move_to(-300,1560); c.curve_to(0,1500+b,180,1452+b,440,1456+b); c.curve_to(700,1460+b,800,1520,830,1640); c.line_to(850,2500); c.line_to(-300,2500); c.close_path(); sc(c,'#1fd6c1'); c.fill_preserve(); c.save(); c.clip(); c.new_path()
    c.move_to(-300,1640); c.curve_to(0,1580+b,180,1532+b,440,1536+b); c.curve_to(700,1540+b,790,1600,830,1720); c.line_to(900,1400); c.line_to(-300,1300); c.close_path(); sc(c,'#eafffb'); c.fill()
    c.move_to(560,1500); c.curve_to(640,1700,600,1900,680,2300); c.line_to(1000,2300); c.line_to(1000,1400); c.close_path(); sc(c,'#0a8f86',.35); c.fill()
    for i in range(5): curve(c,(60+i*150,1700+(i%2)*90),(130+i*150,1730+(i%2)*90),(150+i*150,1820+(i%2)*90),12,'#0fb3a4')
    c.restore(); c.new_path()
LX,LY,LK=440,1985,1.12
def au_lit(c,t,cam,q,n,app,g=0,fx=None):
    piece(c,cam,t)
    with cam(1): tete_lit(c)
    if n>0: c.rectangle(-9,-9,W+20,H+20); sc(c,'#120a5c',.66*n); c.fill()
    with cam(1):
        if g>0: grains(c,LX,1130,t,g,26,420,440)
        fig(c,LX,LY,LK,q,t,g,(.70-.45*g)*n,legs=0,arms='L',**{})  if 0 else fig(c,LX,LY,LK,q,t,g,(.50-.34*g)*n,legs=0,arms='L')
        c.push_group(); couette(c,t); lampe(c,1-n,app); z=c.pop_group(); c.set_source(z); c.paint()
        if n>0: sc(c,'#120a5c',.62*n); c.mask(z)
        if g>0: glow(c,LX,1500,430,'#c8ff8a',.30*g)
        # le bras qui touche la lampe passe devant elle
        if 1:
            G=geo(q); c.push_group(); c.save(); c.translate(LX,LY); c.scale(LK,LK); bras(c,G,'R',q); c.restore(); z=c.pop_group(); c.set_source(z); c.paint(); 
            if n>0: sc(c,'#120a5c',(.50-.34*g)*n); c.mask(z)
            if g>0: sc(c,'#c8ff8a',.36*g); c.mask(z)
def lp(x,y): return (x-LX)/LK,(y-LY)/LK
def vers_lampe(q,t,w,app,cl_,rep):
    "main droite : posee sur la couette (rep), ou sur le bouton (w) ; trajet en arc"
    x0,y0,x1,y1=640,1500,806,1252+9*app-30*(1-ease((t-cl_+.22)/.2)); x=x0+(x1-x0)*w; y=y0+(y1-y0)*w-90*sin(pi*w)*(1-w); X,Y=lp(x,y); m=max(rep,w); ik(q,'R',X,Y,m,1-2*ease(w*1.6) if 0 else 1)
    S,E,M,h,s=geo(q)['R']; av=q['uR']+q['fR']; but=-12+62*w; q['gR']+=m*(but-av-q['gR']); q['spR']+=(.1-q['spR'])*m; q['cuR']+=(.12-q['cuR'])*m
def s0(c,t,u):
    lu=at(0,'lumière'); re=at(0,'regarde'); vo=at(0,'vois'); cl_=lu+.12; n=ease((t-cl_)/.10); z=ease((t-re)/.9)
    cam=Cam(c,-100*z,-90*z-6*u,1.0+.014*u+.30*z,470,1050); app=ease((t-cl_+.10)/.10)*(1-ease((t-cl_-.12)/.2))
    q=pose(t,[(-1,dict(SOU,yaw=.05,uL=26,fL=-40,uR=26,fR=-40),.3),(.12,dict(yaw=.62,nod=.35,lx=.8,ly=.6,tilt=.06,lean=.10,mc=.2),.5),(cl_+.10,dict(NEU,lean=0,tilt=0,yaw=0,nod=0,lx=0,ly=0,uR=24,fR=-46,**REP('R')),.5),
        (re-.05,dict(yaw=-.50,nod=.10,lx=-1,ly=.2,tilt=-.07,uL=38,fL=128,gL=0,mo=0,mc=.1,**OUV('L')),.62),(re+.75,dict(lid=.62,brL=-.6,brR=-.6,lean=-.05,gL=-14),.5),(vo-.10,dict(DOU,lid=1,yaw=.18,nod=0,lx=0,ly=0,tilt=.11,lean=0,shr=26,uL=30,fL=96,gL=26,uR=30,fR=96,gR=26,**OUV('R')),.5)])
    w=ease((t-.20)/.42)*(1-ease((t-cl_-.12)/.42)); 
    vers_lampe(q,t,w,app,cl_,1-ease((t-vo+.02)/.5))
    au_lit(c,t,cam,q,n,app,0,fx=t<cl_+.5)
    titre(c,t,1-ease((t-1.9)/.3),['Ton corps brille','dans le noir !'],250,112,'#fdff8a','#a600c3')
def debout(c,t,cam,n):
    piece(c,cam,t)
    with cam(.8): c.rectangle(-W,1420,4*W,1500); sc(c,'#4f25c2'); c.fill(); c.rectangle(-W,1400,4*W,24); sc(c,'#3c169e'); c.fill(); ell(c,540,1640,560,110); sc(c,'#00a896'); c.fill(); ell(c,540,1636,450,84); sc(c,'#0bc2ae'); c.fill(); rr(c,-330,1130,420,360,60); sc(c,'#0bc2ae'); c.fill(); rr(c,-360,1240,480,260,50); sc(c,'#1fd6c1'); c.fill()
    c.rectangle(-9,-9,W+20,H+20); sc(c,'#120a5c',.66*n); c.fill()
def s1(c,t,u):
    mo=at(1,'moment'); br=at(1,'brille'); g=ease((t-br+.30)/.7); z=1-ease((t-br+.35)/1.0); cam=Cam(c,0,0,1.0+.012*u+.62*z,540,960-150*z); X,Y,k=540,1640,.84
    debout(c,t,cam,1)
    q=pose(t,[(B[1]-1,dict(DOU,uL=30,fL=60,uR=30,fR=60,yaw=.3,tilt=.08),.3),(B[1]+.10,dict(NEU,yaw=-.35,lx=-.6,tilt=-.05,uL=18,fL=-12,uR=18,fR=-12),.6),(mo-.1,dict(yaw=.35,lx=.6,tilt=.05),.6),(br-.50,dict(WOW,yaw=-.30,nod=.75,lx=-.4,ly=1,uL=34,fL=-88,uR=34,fR=-88,**OUV('L'),**OUV('R')),.5),(br+.02,dict(hy=58,ax=-84,bx=84),.26),(br+.26,dict(JOIE,hy=0,ax=-66,bx=66,yaw=.12,nod=-.35,ly=-.5,lx=0,tilt=-.05),.34)]); dirg(q,p3,t,br+.22,67.34,68.30)
    x_=t-br-.26; q['lift']=max(0,150*4*(x_/.40)*(1-x_/.40)) if 0<x_<.40 else 0
    with cam(1): grains(c,X,1080,t,g) if g>0 else 0; burst(c,X,1080,P(t,br+.2,br+.8),['#e6ff9a','#ffffff','#8dffd9'],22,600,4,15); fig(c,X,Y,k,q,t,g,.50-.34*g,('#070328',.5))
def peau(c,t,g):
    "coupe de peau, avec les grains de lumiere qui traversent"
    fill(c,'#2a0a5e'); c.rectangle(-500,-60,1000,900); sc(c,'#ff7a6b'); c.fill()
    for j,(y,h,a,b) in enumerate(((150,92,'#ff9d7d','#e8604f'),(62,86,'#ffb38c','#f07a5a'),(-20,78,'#ffc9a0','#ff9a70'),(-86,60,'#ffdcb8','#ffb98a'))):
        for i in range(-6,7): x=i*108+(54 if j%2 else 0); rr(c,x-50,y-h/2,100,h,30); sc(c,a); c.fill(); ell(c,x+4,y+2,17,14); sc(c,b); c.fill()
    for i in range(3): curve(c,(-460+i*300,330),(-300+i*300,220+i*20),(-120+i*300,340),26,'#d11c5c')
    for i in range(18):
        R=random.Random(i+2); f_=(t*.42+R.random())%1; x=R.uniform(-340,340)+16*sin(t*2+i); y=300-660*f_; a=min(1,f_*6)*(1-P(f_,.85,1))*g; glow(c,x,y,56,'#ffe95c',.7*a); circ(c,x,y,11+R.random()*6); sc(c,'#fff6b0',a); c.fill()
def s2(c,t,u):
    im=at(2,'image'); vr=at(2,'vraie'); so=at(2,'sort'); cam=Cam(c,0,0,1.0+.02*u+.12*ease((t-so+.1)/.6),540,1000)
    with cam(.4): fill(c,'#20affe'); waves(c,t,'#56c4ff',.8)
    with cam(1):
        a=.05*sin(t*1.1); en=1-out(P(u,0,.55)); x0,y0=540+30*sin(t*.9),1230+900*en; glow(c,540,950,760,'#eaff9a',.85)
        c.save(); c.translate(x0,y0); c.rotate(a); tube(c,[(6,60),(10,300),(14,600),(20,1300)],[142,150,172,215],SKN); c.save(); c.rectangle(70,60,400,1400); c.clip(); c.new_path(); tube(c,[(6,60),(12,400),(20,1300)],[150,176,215],SKN2) if 0 else 0; c.restore(); c.new_path()
        main_(c,0,0,180,1,.92+.10*sin(t*1.7),.03+.03*sin(t*1.3),.9+.1*sin(t*1.5),SKN,SKN2,5.0); 
        for cx,cy,r_ in((-20,-60,150),(40,60,120)): glow(c,cx,cy,r_*2.2,'#f4ff9a',.55)
        c.restore()
        for i in range(34):
            R=random.Random(i+3); f_=(t*.33+R.random())%1; an=-pi/2+R.uniform(-1.5,1.5); d=140+720*f_; al=min(1,f_*5)*(1-f_)*P(u,.4,.9); x,y=540+cos(an)*d*.8+20*sin(t*2+i),1080+sin(an)*d; glow(c,x,y,64,'#fff27a',.8*al); circ(c,x,y,9+R.random()*9); sc(c,'#ffffff',al); c.fill()
        lentille(c,540,1010,350,back(P(t,so-.12,so+.30),1.1),lambda: peau(c,t,1))
        x_=pop(t,im-.45)*(1-ease((t-vr+.35)/.25))
        if x_>0:
            with T(c,540,330,x_,-.03): rr(c,-238,-118,500,260,30); sc(c,'#0a4ab0',.6); c.fill(); rr(c,-250,-130,500,260,30); sc(c,'#ffffff'); c.fill(); text(c,'« image »',0,0,84,'#3a1a9e'); z=P(t,im-.05,im+.2); line(c,[(-230,-100),(-230+460*z,-100+200*z)],26,'#ff3d5a') if z>0 else 0
    pill(c,'Vraie lumière',540,300,pop(t,vr-.08),92,'#fa572d','#8c2a60',rot=-.02)
def s3(c,t,u):
    mi=at(3,'mille'); fa=at(3,'faible'); ye=at(3,'yeux'); cam=Cam(c,0,0,1+.02*u+.10*ease((t-fa+.2)/.8),540,1080)
    with cam(.3): fill(c,'#440066'); glow(c,540,1080,900,'#a5118f',.9)
    f=lambda tt: (540-430*cos(.95*(tt-B[3])), 860+70*sin((tt-B[3])*2.3)); x,y=f(t); xs,_=f(t-.12); r_=(xs-540)/430
    with cam(1):
        q=pose(t,[(B[3]-1,dict(NEU,uL=20,uR=20),.3),(B[3]+.25,dict(brL=.2,brR=.2,bry=.4,mo=.35,mw=.55),.4),(mi-.1,dict(lid=.52,brL=-.7,brR=-.7,bry=-.3,mo=0,mw=.7,mc=-.3,nod=.1),.5),(ye-.05,dict(DOU,lid=1,tilt=.07),.4)]); w=ease(u/.5); q['yaw']+=.52*r_*w; q['lx']+=r_*w; q['ly']-=.25*w; q['tilt']+=.05*r_*w
        fig(c,540,2960,2.02,q,t,legs=0,arms='LR')
        k_=back(P(u,.05,.4),1.2); al=.55+.45*sin(t*7)**2; glow(c,x,y,120*k_,'#d9ff7a',.7*al); circ(c,x,y,15*k_); sc(c,'#f7ffd0'); c.fill()
        k=pop(t,mi-.12)
        if k>0:
            with T(c,540,400,k):
                rr(c,-420+12,-150+14,840,310,44); sc(c,'#1c0030',.7); c.fill(); rr(c,-420,-150,840,310,44); sc(c,'#2a0d5a'); c.fill(); text(c,"Lumière qu'il te faudrait",0,-98,42,'#ffd21a'); z=ease((t-mi)/.7); rr(c,-370,-58,740,58,29); sc(c,'#4a2a8c'); c.fill(); rr(c,-370,-58,max(58,740*z),58,29); sc(c,'#ffd21a'); c.fill(); text(c,'Ta lueur',0,46,42,'#c8ff8a'); rr(c,-370,84,740,44,22); sc(c,'#4a2a8c',.55); c.fill(); circ(c,-348,106,6+2*sin(t*6)); sc(c,'#c8ff8a'); c.fill(); glow(c,-348,106,40,'#c8ff8a',.8)
    pill(c,'x 1000',800,590,pop(t,mi+.45),88,'#ff2f95','#6a0b4a',rot=.05)
def marche(q,ph,w,A=120):
    "cycle de marche vers la gauche : pied pose = recule a vitesse constante"
    for n_,o,s in(('a',0,-1),('b',.5,1)):
        p=(ph+o)%1; 
        if p<.55: x=-A+2*A*p/.55; y=0
        else: z=(p-.55)/.45; x=A-2*A*sm(z); y=-78*sin(pi*z)
        q[n_+'x']+=(s*22+x-q[n_+'x'])*w; q[n_+'y']+=y*w; q['k'+n_]+=((-s)-q['k'+n_])*w
    v=sin(2*pi*ph); q['hy']+=(14*abs(cos(2*pi*ph))+6)*w
    for n_,s in(('L',-1),('R',1)): q['u'+n_]+=(s*v*30-4-q['u'+n_])*w if n_=='R' else (-s*0+v*30*1+4-q['u'+n_])*w; q['f'+n_]+=((26 if n_=='L' else -26)-q['f'+n_])*w
def s4(c,t,u):
    no=at(4,'noir'); ca=at(4,'caméra'); re=at(4,'refroidie'); de=at(4,'moins'); n=ease((t-no+.05)/.14); fr=ease((t-re)/1.3); z=ease((t-ca+.4)/1.2); cam=Cam(c,60*(1-z),0,1.0+.10*(1-z)+.008*u,600,1150); labonoir(c,t,cam,n); Y,k=1600,.80; T_=1.25; a=min(1,u/T_); w=1-ease((u/T_-.86)/.14); ph=u*1.12; X=790+(1-a)*1.12*T_*(240/.55)*k*1.0
    q=pose(t,[(B[4]-1,dict(NEU,yaw=-.60),.3),(no-.35,dict(ly=-1,nod=-.3,yaw=-.2),.4),(no+.03,dict(WOW,hy=36,ax=-82,bx=82,lean=.05,tilt=.05,nod=0,ly=0,uL=46,fL=42,uR=46,fR=42,**OUV('L'),**OUV('R')),.28),(no+.60,dict(NEU,hy=0,ax=-62,bx=62,lean=0,tilt=0,yaw=.35,lx=.6,uL=16,fL=-10,uR=16,fR=-10,**REP('L'),**REP('R')),.6),(ca-.10,dict(yaw=-.58,lx=-.8,tilt=-.05,wide=0),.6),(re+.25,dict(TRI,uL=32,fL=-124,uR=32,fR=-118,shr=26,hy=14,lean=-.05,tilt=-.09,nod=.2,**POI('L'),**POI('R')),.6)])
    if w>0: marche(q,ph,w)
    if t>re+.8: q['hx']+=3.5*sin(t*36); q['tilt']+=.010*sin(t*36+1)
    with cam(1):
        fig(c,X,Y,k,q,t,.50*ease((t-no-.4)/1.0),.68*n*(1-.35*ease((t-no-.4)/1.0)),('#05031f',.45)); camera_(c,-420+640*ease((t-ca+.55)/.8),1010,.92,t,fr)
        if fr>0:
            for i in range(3): f_=(t*.5+i/3)%1; ell(c,X-110-120*f_,890-30*f_,(14+46*f_),(10+30*f_)); sc(c,'#d1f4ff',.35*(1-f_)*fr); c.fill()
    k=pop(t,re-.05)
    if k>0:
        T__=int(round(20-140*ease((t-re)/(de+.35-re))))
        with T(c,540,400,k): rr(c,-318,-76,660,180,46); sc(c,'#05031f',.6); c.fill(); rr(c,-330,-90,660,180,46); sc(c,'#eaffff'); c.fill(); text(c,f'{T__} °C'.replace('-','- '),0,0,140,mix('#ff5a3c','#1668e0',fr))
def s5(c,t,u):
    vi=at(5,'visage'); br=at(5,'brille'); z=ease((t-vi+.35)/.6); cam=Cam(c,0,-40*z,1+.012*u+.22*z,540,900)
    with cam(1):
        fill(c,'#0b0438'); [ (c.rectangle(-600,i*46,2300,4),sc(c,'#150b52'),c.fill()) for i in range(-10,60)]
        q=pose(t,[(B[5]-1,dict(NEU,yaw=-.3,uL=18,uR=18),.3),(B[5]+.25,dict(yaw=.35,tilt=.05,lx=.5),.7),(vi-.15,dict(WOW,yaw=0,tilt=0,lx=0,wide=.6),.4),(br-.05,dict(JOIE,tilt=-.08,yaw=-.15,uL=40,fL=122,uR=20,**OUV('L')),.5)]); X,Y,k=540,2110,1.32
        c.push_group(); bon(c,X,Y,k,q,t); G=c.pop_group(); g_=geo(q); hx1,hy1=rot(sin(q['yaw'])*60,62,g_['ha']); hx1,hy1=X+(g_['C'][0]+hx1)*k,Y+(g_['C'][1]+hy1)*k; ap=ease(u/.5)
        c.push_group(); lin(c,0,560,0,1800,'#2b3cff','#5a2ad0','#2a1a9c'); c.paint()
        for x_,y_,r_,st_ in((X,1330,470,(('#b52ad0',.9),('#b52ad0',0))),(hx1,hy1-30,430,(('#ff3d6a',1),('#ff3d6a',.75),('#ff3d6a',0))),(hx1,hy1,270+10*sin(t*4),(('#ffb31a',1),('#ff8a1f',.8),('#ff8a1f',0))),(hx1,hy1+10,150+8*sin(t*4),(('#fffbd0',1),('#ffe95c',.95),('#ffe95c',0)))): rad(c,x_,y_,r_,*st_); c.paint()
        Z=c.pop_group(); glow(c,hx1,hy1,560,'#ff8a1f',.40*ap); c.push_group(); c.set_source(Z); c.mask(G); Z2=c.pop_group(); c.set_source(Z2); c.paint_with_alpha(ap)
        c.push_group(); c.set_source(G); c.paint(); Z3=c.pop_group(); c.save(); c.set_operator(C.OPERATOR_SOFT_LIGHT); c.set_source(Z3); c.paint_with_alpha(.85*ap); c.restore()
    y=(u*520)%2000; c.rectangle(0,y,W,10); sc(c,'#7ff0ff',.30); c.fill()
    for sx,sy in((1,1),(-1,1),(1,-1),(-1,-1)): x_,y_=540-sx*470,960-sy*690; line(c,[(x_,y_+sy*110),(x_,y_),(x_+sx*110,y_)],12,'#ffffff')
    circ(c,120,1590,15); sc(c,'#ff3d5a',.4+.6*(sin(t*6)>0)); c.fill()
    for i,h in enumerate(('#fffbd0','#ffb31a','#ff3d6a','#b52ad0','#2b3cff')): c.rectangle(945,700+i*84,40,85); sc(c,h); c.fill()
    text(c,'+',965,668,52); text(c,'-',965,1150,52)
    pill(c,'Le visage',540,400,pop(t,vi-.1),92,'#ff8a1f','#8e3a00')
def cellules(c,t):
    fill(c,'#8a1190')
    for i in range(16): R=random.Random(i+40); x=((i%4)-1.5)*190+(95 if (i//4)%2 else 0); y=((i//4)-1.5)*175; cell(c,x+6*sin(t+i),y+6*cos(t*1.1+i),104,'#ff4f9a','#c21c78','#ffd13b',t*.5,i,None,R.random()*6,.05)
def s6(c,t,u):
    ce=at(6,'cellules'); en=at(6,"l'énergie"); t1=en-.38
    if t<t1+.22:
        z=inn(P(t,t1-.30,t1+.22)); cam=Cam(c,0,150*z,1+.02*u+2.3*z,540,1150)
        with cam(.3): fill(c,'#fdd66b'); waves(c,t,'#ffe08c',.9)
        q=pose(t,[(B[6]-1,dict(NEU,uL=20,uR=20),.3),(B[6]+.10,dict(DOU,yaw=.38,lx=.7,ly=-.6,nod=-.25,tilt=.09,uR=22,fR=-158,gR=10,cuR=.7,spR=.1,thR=.2),.55),(ce-.55,dict(WOW,yaw=-.08,nod=.75,lx=0,ly=1,tilt=0,uL=48,fL=-60,uR=48,fR=-60,**OUV('L'),**OUV('R')),.45)])
        with cam(1): fig(c,540,2000,1.22,q,t); lentille(c,540,1370,236,back(P(t,ce-.42,ce+.02),1.15),lambda: cellules(c,t))
        pill(c,'Dans tes cellules',540,330,pop(t,ce-.2)*(1-ease((t-t1)/.15)),78,'#fa572d','#8c2a60')
    if t>t1:
        a=ease((t-t1)/.22); c.push_group(); s6o(c,t,t-t1); z=c.pop_group(); c.set_source(z); c.paint_with_alpha(a)
def S7P(c,t,u,lu,he,fo,fi):
    q=pose(t,[(B[7]-1,dict(NEU,tilt=.08,hy=20,lid=.6,mo=.5,mw=.5),.3),(B[7]+.45,dict(NEU,lid=1,hy=0,tilt=0,yaw=-.40,nod=-.4,lx=-.6,ly=-1),.6),(he-.1,dict(SOU,yaw=.42,lx=.6,tilt=.05),.9),(fo-.44,dict(hy=120,ax=-92,bx=92,lean=.05,yaw=0,nod=.3,ly=0,lx=0,uL=34,fL=10,uR=34,fR=10,lid=.7),.34),(fo-.06,dict(JOIE,hy=0,ax=-62,bx=62,lean=0,nod=-.35,lid=1,tilt=-.04,**OUV('L'),**OUV('R')),.30)]); dirg(q,p3,t,fo-.10,67.34,68.30)
    z=t-fo-.02; T_=.46; q['lift']=max(0,215*4*(z/T_)*(1-z/T_)) if 0<z<T_ else 0
    if 0<z<T_: v=sin(pi*z/T_); q['ay']-=70*v; q['by']-=70*v; q['ax']-=20*v; q['bx']+=20*v
    if z>T_: v=sin(pi*P(z,T_,T_+.38)); q['hy']+=60*v
    fig(c,540,1640,.86,q,t,.45*lu**2,0,('#2a1050',.35))
def s8(c,t,u):
    et=at(8,'éteindras'); lu=at(8,'lumière'); so=at(8,'souviens'); ja=at(8,'jamais'); no=at(8,'noir'); cl_=lu+.10; n=ease((t-cl_)/.10); g=ease((t-cl_-.35)/1.4); z=ease((t-so)/1.8); cam=Cam(c,-95*z,-20*z,1.0+.006*u+.03*z,470,1050); app=ease((t-cl_+.10)/.10)*(1-ease((t-cl_-.12)/.2)); ba=B[8]+.25
    q=pose(t,[(B[8]-1,dict(NEU,uL=26,fL=-40,uR=26,fR=-40),.3),(ba,dict(mo=1,mw=.75,mc=0,nod=-.45,tilt=-.10,lid=.05,bry=.8,brL=.4,brR=.4,shr=18),.45),(ba+.80,dict(SOU,nod=0,tilt=0,lid=.75,shr=0),.45),(et-.12,dict(yaw=.60,nod=.3,lx=.8,ly=.6,lean=.10,tilt=.05),.5),(cl_+.10,dict(NEU,lid=1,lean=0,tilt=0,yaw=0,nod=0,lx=0,ly=0,uR=24,fR=-46),.6),(so-.05,dict(WOW,wide=.7,yaw=-.40,nod=.6,lx=-.6,ly=1,uL=36,fL=-70,**OUV('L')),.55),(ja-.10,dict(SOU,yaw=.05,nod=0,lx=0,ly=0,tilt=.05),.55),(no+.12,dict(JOIE,mo=.7,tilt=-.08),.4)])
    w=ease((t-ba)/.42)*(1-ease((t-ba-.85)/.4)); ik(q,'L',-34,-742,w); q['spL']*=1-w; q['gL']+=(-6-q['gL'])*w; q['cuL']+=(.35-q['cuL'])*w
    w=ease((t-et-.02)/.45)*(1-ease((t-cl_-.12)/.42))
    vers_lampe(q,t,w,app,cl_,1)
    K0=no+.10; dirg(q,p1,t,K0,39.10,39.70,cotes='L'); x_=t-K0-.6
    if t>K0: b=P(x_,0,.12); q['fL']+=15*sin(x_*8.5)*b; q['gL']+=16*sin(x_*8.5-.9)*b; e_=ease((t-K0)/.3); q['spL']+=(1-q['spL'])*e_; q['cuL']*=1-e_
    au_lit(c,t,cam,q,n,app,g,fx=et-.1<t<cl_+.5)

SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8]
#  coupe / volet / iris / zoom / filé
TR=[None,'cut','iris','cut','zoom','cut','cut','volet2','volet']
DT={'file':(.16,.20),'iris':(.18,.26),'zoom':(.10,.22),'cut':(0,0),'volet':(.22,.26),'volet2':(.22,.26)}
def frame(c,t):
    i=max(j for j in range(9) if t>=B[j]); done=0
    for n in(i,i+1):
        if 1<=n<=8:
            ty=TR[n]; a,b=DT[ty]
            if a+b and B[n]-a<t<B[n]+b:
                q=(t-B[n]+a)/(a+b); done=1; o=lambda:SC[n-1](c,min(t,B[n]+.0+.3),t-B[n-1]); w=lambda:SC[n](c,t,t-B[n])
                if ty=='file':
                    e=sm(q); c.save(); c.translate(-W*1.05*e,0); o(); c.restore(); c.save(); c.translate(W*1.05*(1-e),0); c.rectangle(0,0,W,H); c.clip(); w(); c.restore()
                elif ty=='iris':
                    o(); fx,fy=(540,1100) if n==2 else (540,1000); r_=1700*inn(q); circ(c,fx,fy,r_+70); sc(c,'#fdd800'); c.fill(); circ(c,fx,fy,r_+30); sc(c,'#ff2f95' if n!=2 else '#ffffff'); c.fill(); c.save(); circ(c,fx,fy,r_); c.clip(); c.new_path(); w(); c.restore()
                elif ty=='zoom':
                    (o if q<.32 else w)(); z=1-abs(q-.32)/.68 if q>.32 else q/.32; c.rectangle(0,0,W,H); sc(c,'#440066',cl(z)); c.fill()
                else:
                    e=sm(q); s_=1 if ty=='volet' else -1; o(); y0=-500+e*(H+900) if s_<0 else 0; X=(W+400)-e*(W+900) 
                    def band(off):
                        if s_>0: c.new_path(); c.move_to(X+off+260,-10); c.line_to(W+1400,-10); c.line_to(W+1400,H+10); c.line_to(X+off,H+10); c.close_path()
                        else: c.new_path(); c.move_to(-10,y0-off); [c.line_to(x,y0-off+60*sin(x*.007+t*7)) for x in range(0,W+61,30)]; c.line_to(W+60,-10); c.line_to(-10,-10); c.close_path()
                    for off,h in((-190,'#ff8a1f'),(-95,'#fdd800')): band(off); sc(c,h); c.fill()
                    c.save(); band(0); c.clip(); c.new_path(); w(); c.restore()
                break
    if not done: SC[i](c,t,t-B[i])
    for a,b,s in CH:
        if a<=t<b:
            k=.88+.12*back(P(t,a,a+.13)); 
            with T(c,540,1416 if not B[2]<=t<B[3] else 1150,k): text(c,s,0,0,62,'#ffffff','#000000',10,700)
def surf(t): s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); c.set_antialias(C.ANTIALIAS_GOOD); frame(c,t); return s
if 0:
    if sys.argv[1]=='info': print([round(x,2) for x in B]); print([(round(a,2),s) for a,b,s in CH])
    elif sys.argv[1]=='sheet':
        from PIL import Image; ts=[float(x) for x in sys.argv[4:]]; n=int(sys.argv[3]); k=.3; w,h=int(W*k),int(H*k); o=Image.new('RGB',(w*n,h*((len(ts)+n-1)//n))); z=time.time()
        for i,t in enumerate(ts): s=surf(t); o.paste(Image.frombuffer('RGB',(W,H),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1).resize((w,h),1),(i%n*w,i//n*h))
        o.save(sys.argv[2]); print((time.time()-z)/len(ts))
    else:
        a,b,f=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 17 -preset veryfast -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv tmp_{f}'.split(),stdin=subprocess.PIPE)
        for n in range(a,b): s=surf(min(n/FPS,END-.001)); p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+f,f)
