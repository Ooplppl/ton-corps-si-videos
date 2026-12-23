import sys,os,time,subprocess,cv2,numpy as np
import base5 as B5
from base5 import *
from base5 import B,ST,CH,at,pop,burst,line
import perso6 as P6
from perso6 import LU,OUV,REP,POI,NEU,INT,WOW,RIRE,PLI,TRI,ik,geo
import lac6 as L6
L6.ST[:]=ST[:3]; L6.B[:]=[B[0],B[1],B[2],B[3]]
ease=P6.ease
# ------------------------------------------------------------ decors peints
PL={}
def plate(n,flip=0,flou=0):
    k_=(n,flip,flou)
    if k_ not in PL:
        a=cv2.imread(f'/home/claude/nuit/bg/{n}.jpg'); a=cv2.resize(a,(1080,1925),interpolation=cv2.INTER_CUBIC); a=a[:,::-1] if flip else a; a=cv2.GaussianBlur(a,(0,0),flou) if flou else a; b=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA).copy(); PL[k_]=(b,C.ImageSurface.create_for_data(b,C.FORMAT_RGB24,1080,1925,1080*4))
    return PL[k_][1]
def pose_pl(c,n,k=1,dx=0,dy=0,flip=0,flou=0,a=1):
    c.save(); c.translate(dx,dy); c.scale(k,k); p=C.SurfacePattern(plate(n,flip,flou)); p.set_filter(C.FILTER_GOOD); p.set_extend(C.EXTEND_PAD); c.set_source(p); c.paint_with_alpha(a); c.restore()
B5.PLATE=lambda c,n,k,dx,dy: pose_pl(c,n,k,dx,dy)
def multi(c,col,a=1): c.save(); c.identity_matrix(); c.set_operator(C.OPERATOR_MULTIPLY); c.rectangle(0,0,W,H); sc(c,col,a); c.fill(); c.restore()
def lueur(c,x,y,r,col,a): c.save(); c.set_operator(C.OPERATOR_ADD); glow(c,x,y,r,col,a); c.restore()
# ------------------------------------------------------------ jeu : une pose = tout le corps, avec decalages
DEC={**{k:-.10 for k in('lx','ly','lid','lidb')},**{k:-.05 for k in('bL','bR','by','wide')},'lean':-.03,'x':-.03,'y':0,'sq':0,'uL':.03,'uR':.05,'fL':.08,'fR':.10,'gL':.12,'gR':.14,**{k+s:.09 for k in 'oct' for s in 'LR'}}
def G(*ks): return sorted([(t+DEC.get(k,0),{k:v}) for t,d in ks for k,v in d.items()],key=lambda z:z[0])
def acteur(i,ks,cl=(),**kw): return P6.Jeu(G(*ks),B[i]-.9,(B[i+1] if i<8 else END)+.5,cligne=cl,seed=i,**kw)
def eclaire(x,y,r,col,a,mul=(1,1,1),omb='#3a1470',oa=.34,dx=-.6,dy=.8,plus=()): LU.x,LU.y,LU.r,LU.col,LU.a,LU.mul,LU.omb,LU.oa,LU.dx,LU.dy=x,y,r,col,a,mul,omb,oa,dx,dy; LU.plus=list(plus)
def mel(a,b,p): return tuple(x+(y-x)*p for x,y in zip(a,b))
NUIT=(.95,.79,.88); SOMBRE=(.66,.52,.74)
def main_ecran(q,c_,x,y,k): S,E,M,h,s=geo(q)[c_]; d=P6.dr(h,s); return x+(M[0]+d[0]*50)*k,y+(M[1]+d[1]*50)*k
def poussieres(c,t,col,h,n=26,a=.6):
    for i in range(n): R=random.Random(i+3); x=(R.uniform(0,1100)+20*sin(t*.7+i)); y=(R.uniform(100,1500)+16*t*(1+R.random()))%1600; r=2.2+R.random()*3; g_=a*(.35+.65*sin(t*1.4+i)**2); glow(c,x,y,r*4,h,.35*g_); circ(c,x,y,r); sc(c,col,g_); c.fill()
def lumieres(c,src,t,t0,n,lo=1.6,mt=620,larg=130):
    for i in range(n):
        R=random.Random(i+5); a=t-t0-R.random()*1.4
        if a<0: continue
        T_=lo*(.7+.7*R.random()); f=(a/T_)%1; x0,y0=src[i%len(src)]; x=x0+R.uniform(-80,80)+R.uniform(-larg,larg)*f+20*sin(t*2+i); y=y0-20-mt*f*(.6+.6*R.random()); al=min(1,f*7)*(1-f); r=4+6*R.random(); glow(c,x,y,r*4.5,'#ffe05c',.7*al); circ(c,x,y,r); sc(c,'#fffbe0',al); c.fill()
# ------------------------------------------------------------ premiers plans flous + vie des decors
FG={}
def flou(c,n,dess,s=16,dx=0,dy=0):
    if n not in FG:
        S=C.ImageSurface(C.FORMAT_ARGB32,1400,1920); d=C.Context(S); d.translate(160,0); dess(d); S.flush(); a=np.frombuffer(S.get_data(),np.uint8).reshape(1920,1400,4); b=cv2.GaussianBlur(a,(0,0),s).copy(); FG[n]=(b,C.ImageSurface.create_for_data(b,C.FORMAT_ARGB32,1400,1920,5600))
    c.set_source_surface(FG[n][1],dx-160,dy); c.paint()
def fg_labo(d):
    for w_,h_ in((120,'#05021c'),(60,'#140a3e')): d.set_line_cap(C.LINE_CAP_ROUND); d.set_line_width(w_); sc(d,h_); d.move_to(-40,-60); d.curve_to(70,200,-40,380,-260,560); d.stroke()
    rr(d,820,1620,500,500,60); sc(d,'#05021c'); d.fill(); rr(d,860,1660,300,30,15); sc(d,'#ff8a3c'); d.fill()
def fg_bulles(d):
    for x,y,r in((40,1500,190),(1010,420,150),(980,1760,240),(-20,300,110)): circ(d,x,y,r); sc(d,'#5cf0e0',.20); d.fill(); circ(d,x,y,r); d.set_line_width(14); sc(d,'#a8fff4',.35); d.stroke()
def fg_herbe(d):
    for i in range(16):
        R=random.Random(i); x=R.uniform(-140,1180) if i%2 else (R.uniform(-140,200) if i%4 else R.uniform(860,1200)); h_=R.uniform(160,360); d.move_to(x-26,1960); d.curve_to(x-10,1960-h_*.5,x+R.uniform(-40,40),1960-h_*.8,x+R.uniform(-90,90),1960-h_); d.curve_to(x+20,1960-h_*.6,x+30,1960-h_*.3,x+30,1960); d.close_path(); sc(d,'#0e0730'); d.fill()
def scint(c,pts,t,col='#ffffff'):
    for i,(x,y) in enumerate(pts):
        a=max(0,sin(t*2.1+i*1.9))**3; r_=5+15*a
        if a>.05: sc(c,col,.9*a); c.move_to(x,y-r_); [c.curve_to(x,y,x,y,*p) for p in((x+r_,y),(x,y+r_),(x-r_,y),(x,y-r_))]; c.fill()
ETO=[(60,520),(150,700),(70,880),(190,590),(215,800),(40,1000)]
# ------------------------------------------------------------ chambre
COUV=[(0,1925),(0,1690),(47,1620),(128,1485),(196,1431),(371,1400),(540,1421),(726,1400),(884,1431),(962,1502),(1033,1620),(1080,1690),(1080,1925)]
QX,QY,QK=505,1500,.95
def chambre(c,cam,t,n,dessine,app=0,devant=None):
    "n=0 lampe allumee, 1 nuit ; le lit repasse devant le personnage"
    with cam(1): 
        pose_pl(c,'chambre',flip=1)
        if n>0: c.save(); c.rectangle(-100,-100,1300,2200); sc(c,'#0b0748',.42*n); c.fill(); glow(c,1012,1110,330,'#0b0748',.85*n); glow(c,1000,1330,300,'#0b0748',.6*n); c.restore(); lueur(c,250,420,560,'#4a6cff',.16*n)
        if n<1: lueur(c,1010,1100,760,'#ff9a3c',.50*(1-n)); lueur(c,1010,1110,210,'#ffe2a0',.55*(1-n))
        scint(c,ETO,t,'#dfe8ff'); dessine()
        c.save(); c.move_to(*COUV[0]); [c.line_to(*p) for p in COUV[1:3]]; pts=COUV[2:11]
        for a,b in zip(pts[1:],pts[2:]): c.curve_to(a[0],a[1],a[0],a[1],(a[0]+b[0])/2,(a[1]+b[1])/2)
        [c.line_to(*p) for p in COUV[10:]]; c.close_path(); c.clip(); c.new_path(); c.translate(0,4*sin(t*2.2)); pose_pl(c,'chambre',flip=1)
        if n>0: c.rectangle(-100,900,1300,1400); sc(c,'#0b0748',.38*n); c.fill()
        if n<1: lueur(c,960,1300,700,'#ff9a3c',.30*(1-n))
        c.restore()
        if devant: devant()
def bouton(c,app): rr(c,962,1262+7*app,44,16,8); sc(c,'#ff3f78'); c.fill()
lu0,re0,ma0,vo0,ri0=at(0,'lumière'),at(0,'regarde'),at(0,'main'),at(0,'vois'),at(0,'rien'); cl0=lu0+.16
A0=acteur(0,[(-1,dict(NEU,mc=.5,mw=.6,lx=.3,uL=24,fL=-34,uR=17,fR=-60)),(.02,dict(lx=.95,ly=.35,yaw=.22,tilt=.13)),(.20,dict(lean=.13,x=10,oR=.2,cR=.1,mc=.2)),(cl0+.03,dict(wide=.7,by=.6,mo=.18,mw=.35,mc=0,lean=.02,x=0,yaw=0)),(cl0+.34,dict(NEU,lx=.3,ly=0,uR=17,fR=-60)),
    (re0-.02,dict(uR=50,fR=112,gR=-6,**OUV('R'),yaw=.26,tilt=.15,lx=.95,ly=.25,by=.3)),(ma0+.12,dict(PLI,lean=.06,tilt=.19,mw=.36,mc=-.2)),(vo0+.05,dict(INT,lean=0,yaw=.05,tilt=.02,lx=.2,ly=0)),(ri0-.12,dict(mc=-.8,mw=.46,bL=.7,bR=.8,by=.6,shr=30,uL=34,fL=100,gL=12,**OUV('L'),uR=38,fR=96,gR=12,tilt=.18,lid=.95))],(cl0+.10,re0+.18,ri0+.62))
def s0(c,t,u):
    n=ease((t-cl0)/.10); z=ease((t-re0)/1.1); se=t>vo0-.16; cam=Cam(c,-6*u+18*z,-26*z,1.0+.012*u+.12*z,560,1050) if not se else Cam(c,-14,-40,1.33+.03*(t-vo0),545,1090); q=A0(t); app=ease((t-cl0+.09)/.09)*(1-ease((t-cl0-.10)/.2)); w=ease((t-.30)/.46)*(1-ease((t-cl0-.10)/.50))
    ik(q,'R',(898-QX)/QK,(1250+8*app-34*(1-ease((t-cl0+.2)/.18))-QY)/QK,w); q['gR']+=w*(78-(q['uR']+q['fR'])-q['gR'])
    eclaire(*((1010,1090,900,'#ff9a4a',.62) if n<.5 else (120,420,1000,'#6f7bff',.34)),mul=mel((1,.93,.88),NUIT if t>cl0+.4 else mel(SOMBRE,NUIT,cl((t-cl0)/.4)),n),dx=-.7 if n<.5 else .6,dy=.75)
    chambre(c,cam,t,n,lambda: P6.perso(c,QX,QY,QK,q,t,avant='L'),app,lambda:(bouton(c,app) if n<.99 else 0,bras_seul(c,q)))
    poussieres(c,t,'#ffe9b0' if n<.5 else '#dfe6ff','#ffc75c' if n<.5 else '#8f9cff',24,.5)
    titre(c,t,1-ease((t-1.75)/.3),['Ton corps brille','dans le noir !'],215,112,'#fdff8a','#a600c3')
def bras_seul(c,q,b='R'): c.save(); c.translate(QX,QY); c.scale(QK,QK); P6.bras(c,geo(q),b,q); c.restore()
# ------------------------------------------------------------ il s'allume
br1=at(1,'brille'); t1=br1-.42
A1=acteur(1,[(-9,dict(INT,uL=11,fL=-10,uR=11,fR=-12,lx=.5)),(B[1]+.12,dict(lx=-.8,yaw=-.22,tilt=.02)),(at(1,'ce')+.05,dict(lx=.9,yaw=.22,tilt=.16)),(t1-.10,dict(WOW,mo=.35,lx=.2,ly=.95,yaw=.05,nod=.8,tilt=.10,uL=40,fL=88,gL=8,uR=40,fR=88,gR=8,**OUV('L'),**OUV('R'))),(br1-.04,dict(sq=.55,y=26,lean=.03)),(br1+.14,dict(RIRE,sq=-.35,y=-34,ly=0,lx=.35,nod=-.3,tilt=.02,uL=78,fL=74,gL=0,uR=80,fR=70,gR=0,lean=-.02)),(br1+.34,dict(sq=0,y=0)),(br1+.75,dict(lid=.0,lidb=1,tilt=.14))],(B[1]+.35,))
def eclat(c,x,y,p,r0,r1,n=22):
    if not 0<p<1: return
    for i in range(n):
        R=random.Random(i+4); a=2*pi*i/n+R.random()*.16; q_=out(p); a1=r0+(r1-r0)*q_*(.75+.4*R.random()); a0=max(r0,a1-170*(1-p)-20); line(c,[(x+a0*cos(a),y+a0*sin(a)),(x+a1*cos(a),y+a1*sin(a))],15*(1-p)+1,('#fff3a0','#ffffff','#ffd24a')[i%3],1-p**3)
def s1(c,t,u):
    g=ease((t-t1)/.75); z=1.10+.02*u-.12*ease((t-br1+.05)/.7); cam=Cam(c,0,0,z,540,1000); q=A1(t); X,Y,k=520,1620,1.12; pu=1+.05*sin(t*5)
    with cam(.6): pose_pl(c,'chambre',1.25,-60,-260,flip=1,flou=9)
    multi(c,'#4a3a9e',.75*(1-.55*g)); 
    with cam(1):
        mL,mR=main_ecran(q,'L',X,Y,k),main_ecran(q,'R',X,Y,k); lueur(c,X,Y-500,1000*pu,'#ff9a50',.34*g); lueur(c,X,Y-150,760,'#ffd24a',.25*g)
        eclat(c,X-10,Y-470,P(t,br1-.02,br1+.6),470,900)
        r_=(260+430*g)*z; dv=lambda p:((p[0]-540)*z+540,(p[1]-1000)*z+1000); a,b=dv(mL),dv(mR); eclaire(180,420,1500,'#6f7bff',.34*(1-g),mul=mel(SOMBRE,(1,.93,.94),g),oa=.30,omb='#5a1a70',dx=0,dy=-1,plus=[(540,1660,900*z,'#ffd84a',.66*g),(a[0],a[1],r_,'#ffe25c',.78*g),(b[0],b[1],r_,'#ffe25c',.78*g)])
        P6.perso(c,X,Y,k,q,t,pieds=((-58,330),(52,330))); [ (lueur(c,*p,190*pu,'#ffe25c',.50*g),lueur(c,*p,90,'#fff8c0',.45*g)) for p in(mL,mR)]; lumieres(c,(mL,mR),t,t1+.1,54)
# ------------------------------------------------------------ la main geante
im2,vr2,so2=at(2,'image'),at(2,'vraie'),at(2,'sort')
def s2(c,t,u):
    tt=max(t,B[2]+.001); a=L6.plan_C(tt); b=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA).copy(); S=C.ImageSurface.create_for_data(b,C.FORMAT_RGB24,W,H,W*4); c.set_source_surface(S); c.paint()
    e=ease((tt-B[2]+.12)/2.3); z=1.95-.93*e+.045*ease((tt-so2)/2.0); fy=1440-508*e; X=(540-540-(1-e)*10)*z+540; Y=(1672-fy)*z+960; k=.345*z
    eclaire(X,Y-900*z,1500*z,'#f4ff7a',.42,mul=(.92,.82,.95),omb='#1a0f5a',oa=.40,dx=0,dy=1); P6.dos(c,X,Y,k,t,.03*sin(t*1.3),.10*sin(t*2.3))
# ------------------------------------------------------------ gros plan : il suit le grain des yeux
mi3,fa3,ye3=at(3,'mille'),at(3,'faible'),at(3,'yeux'); D3=B[4]-B[3]
gr3=lambda tt:(540-440*np.cos(np.pi*.94*np.clip((tt-B[3]-.05)/max(.1,D3-.35),0,1)),760+66*np.sin((tt-B[3])*3.0))
A3=acteur(3,[(-9,dict(NEU,uL=18,uR=18,by=.3)),(B[3]+.12,dict(mo=.32,mw=.4,by=.8,wide=.4)),(mi3-.12,dict(PLI,lean=.02,mw=.36,mc=-.2)),(ye3-.10,dict(TRI,lid=1,lidb=0,tilt=.20,mc=-.8))],(),extra=dict(lx=lambda tt:(gr3(tt)[0]-540)/440*.95,ly=lambda tt:-.35+0*tt,yaw=lambda tt:(gr3(tt)[0]-540)/440*.34,tilt=lambda tt:(gr3(tt)[0]-540)/440*.05),dyn=dict(lx=(7,1),yaw=(2.4,.9)))
def angles(c,a,b_,d):
    fill(c,a); c.move_to(-100,-100); c.line_to(420,-100); c.line_to(-100,1500); c.close_path(); sc(c,b_); c.fill(); c.move_to(700,-100); c.line_to(1300,-100); c.line_to(1300,1500); c.line_to(1000,2100); c.close_path(); sc(c,d); c.fill()
def s3(c,t,u):
    cam=Cam(c,0,0,1.02+.02*u,540,1050); x,y=gr3(t); x,y=float(x),float(y)
    with cam(.35): angles(c,'#3a0f7a','#4a1696','#2a0a62'); lueur(c,540,1100,900,'#a02ac0',.30)
    with cam(1):
        eclaire(x,y,950,'#f2ff8a',.42,mul=(.99,.88,.93),omb='#5a1470',oa=.36,dx=-(x-540)/440,dy=.9); q=A3(t); P6.perso(c,490,2040,1.72,q,t)
        k_=pop(t,B[3]+.02); al=.6+.4*sin(t*7)**2; lueur(c,x,y,150*max(.01,k_),'#e2ff6a',.75*al); circ(c,x,y,15*k_); sc(c,'#fdffe0'); c.fill()
        for j in range(1,7): X2,Y2=gr3(t-j*.05); circ(c,float(X2),float(Y2),(13-1.8*j)*k_); sc(c,'#f2ff8a',.30*(1-j/7)); c.fill()
        k=pop(t,mi3-.15)
        if k>0:
            with T(c,540,360,k):
                rr(c,-408,-136,840,310,44); sc(c,'#12042e',.6); c.fill(); rr(c,-420,-150,840,310,44); sc(c,'#1d0a4c'); c.fill(); text(c,"Lumière qu'il te faudrait",0,-98,42,'#ffd21a'); z=ease((t-mi3)/.6); rr(c,-370,-58,740,58,29); sc(c,'#3c2288'); c.fill(); rr(c,-370,-58,max(58,740*z),58,29); sc(c,'#ffd21a'); c.fill(); text(c,'Ta lueur',0,46,42,'#dcff8a'); rr(c,-370,84,740,44,22); sc(c,'#3c2288',.6); c.fill(); circ(c,-348,106,6+2*sin(t*6)); sc(c,'#dcff8a'); c.fill(); glow(c,-348,106,44,'#dcff8a',.9)
    pill(c,'x 1000',800,556,pop(t,mi3+.30),88,'#ff2f95','#6a0b4a',rot=.05)
# ------------------------------------------------------------ labo
no4,ca4,rf4,de4=at(4,'noir'),at(4,'caméra'),at(4,'refroidie'),at(4,'moins'); X4,Y4,K4=385,1142,.84; TW=1.55
A4=acteur(4,[(-9,dict(NEU,uL=9,fL=-6,uR=9,fR=-8,lx=.8,mc=.2)),(B[4]+TW-.1,dict(lx=.1,ly=-.9,tilt=-.02,nod=-.6)),(no4-.05,dict(WOW,lx=0,ly=0,nod=0,tilt=.10,y=30,sq=.4,uL=52,fL=60,uR=52,fR=60,**OUV('L'),**OUV('R'))),(no4+.22,dict(y=0,sq=0)),(no4+.55,dict(INT,uL=9,fL=-6,uR=9,fR=-8,**REP('L'),**REP('R'),lx=-.7,yaw=-.2)),(ca4-.12,dict(lx=.95,yaw=.25,tilt=.14,by=.6,lean=-.05)),(rf4+.20,dict(PLI,lid=.85,mc=-.6,mw=.6,uL=30,fL=-126,uR=26,fR=-118,**POI('L'),**POI('R'),shr=26,y=14,lean=.03,tilt=.13)),(de4+.25,dict(lid=.7,lidb=.2))],(B[4]+.8,ca4+.35))
def dist4(t): u=cl((t-B[4]+.15)/TW); return (1-(1-u)**1.7)*620
def temp(c,t,x,y,k):
    fr=ease((t-rf4)/1.1); T__=int(round(20-140*ease((t-rf4)/(de4+.25-rf4))))
    if k>0:
        with T(c,x,y,k): rr(c,-318,-76,660,180,46); sc(c,'#05031f',.6); c.fill(); rr(c,-330,-90,660,180,46); sc(c,'#eaffff'); c.fill(); text(c,f'{T__} °C'.replace('-','- '),0,0,140,mix('#ff5a3c','#1668e0',fr))
def gel(c,t):
    fr=ease((t-rf4-.05)/.95); v=t-rf4; cam=Cam(c,0,0,1.0+.05*v,540,960)
    with cam(.5): pose_pl(c,'labo',1.9,-620,-900,flou=7)
    multi(c,'#2a1c70',.66)
    with cam(1):
        lueur(c,420,900,760,'#5cd8ff',.34*fr); c.save(); c.translate(650+4*sin(t*31)*(1-fr),930); c.scale(-1,1); camera_(c,0,0,1.42,t,fr); c.restore()
        # givre qui pousse sur l'objectif, puis vapeur froide
        for i in range(11):
            a=-pi*.92+i*pi*1.84/10; L_=(34+26*((i*7)%5)/4)*fr*1.5; x,y=193+38*cos(a),930+128*sin(a); line(c,[(x,y),(x+L_*cos(a),y+L_*sin(a))],9,'#d9f8ff',.95); [line(c,[(x+L_*.55*cos(a),y+L_*.55*sin(a)),(x+L_*.55*cos(a)+L_*.4*cos(a+s_*.8),y+L_*.55*sin(a)+L_*.4*sin(a+s_*.8))],6,'#d9f8ff',.9) for s_ in(-1,1)]
        for i in range(16): R=random.Random(i+2); f_=(t*.45+R.random())%1; x=R.uniform(60,1040)+50*sin(t+i); ell(c,x,1210+330*f_,(50+60*R.random())*(1-f_*.6),(26+22*R.random())*(1-f_*.6)); sc(c,'#c9f2ff',.20*fr*(1-f_)*min(1,f_*5)); c.fill()
        for i in range(30): R=random.Random(i+60); y=(R.uniform(0,1900)+t*(60+90*R.random()))%1950; x=R.uniform(0,1080)+30*sin(t*1.3+i); circ(c,x,y,2.5+4*R.random()); sc(c,'#eaffff',.75*fr); c.fill()
    temp(c,t,540,360,pop(t,rf4-.02))
def s4(c,t,u):
    if rf4-.02<=t<de4+.42: gel(c,t); return
    n=ease((t-no4+.05)/.12); fr=ease((t-rf4)/1.1); z=ease((t-ca4+.4)/1.2); cam=Cam(c,-50*(1-z)+20*z,0,1.10-.06*z+.006*u,540,1050); q=A4(t); d=dist4(t); mv=cl((dist4(t+.02)-dist4(t-.02))/.04/300); X=X4-620+d; pas=345*K4; ph=d/pas; pieds=[]
    for o,bx in((0,-58),(.5,52)):
        p=(ph+o)%1; 
        if p<.55: fx,fy=95-190*p/.55,0
        else: s_=(p-.55)/.45; fx,fy=-95+190*sm(s_),-64*sin(pi*s_)
        pieds.append((bx*(1-.6*mv)+fx*mv,318-q['y']+fy*mv))
    sw=sin(2*pi*ph); q['y']+=(-10*abs(cos(2*pi*ph))+4)*mv; q['uL']+=(15*sw+7)*mv; q['uR']+=(15*sw+7)*mv; q['fL']-=6*mv; q['fR']+=10*mv; q['lean']+=.05*mv
    if t>rf4+.6: q['x']+=4*sin(t*38); q['tilt']+=.012*sin(t*38+1)
    with cam(.7): pose_pl(c,'labo',1.06,-32,-40)
    if n<1: lueur(c,540,1300,900,'#c07aff',.25*(1-n))
    if n>0: multi(c,'#2a1c70',.72*n)
    with cam(1):
        g=.55*ease((t-no4-.35)/.9); ell(c,X,1412,190,26); sc(c,'#08031f',.5); c.fill()
        lueur(c,X,Y4-300,620,'#f2e05a',.30*g); eclaire(540,200,1500,'#d9a0ff',.30*(1-n)+.10*n,mul=mel((1,.95,1),mel(SOMBRE,(.93,.80,.87),g/.55),n),dx=0,dy=1,plus=[(X,Y4+40,640,'#ffdc50',.62*g)]); P6.perso(c,X,Y4,K4,q,t,pieds=pieds,rot_=0)
        cx=1560-560*ease((t-ca4+.55)/.8); c.save(); c.translate(cx,830); c.scale(-1,1); camera_(c,0,0,.98,t,fr); c.restore()
        if fr>0:
            for i in range(3): f_=(t*.5+i/3)%1; ell(c,X+170+130*f_,Y4-360-34*f_,(14+46*f_),(10+30*f_)); sc(c,'#d1f4ff',.40*(1-f_)*fr); c.fill()
    if t>de4: temp(c,t,540,300,1)
    flou(c,'labo',fg_labo,18,-30+40*z,0)
    lueur(c,540,1000 if 0 else 900,10,'#ffffff',0)
# ------------------------------------------------------------ image thermique
vi5,br5=at(5,'visage'),at(5,'brille')
A5=acteur(5,[(-9,dict(NEU,uL=14,uR=14,lx=.7)),(B[5]+.2,dict(lx=-.8,yaw=-.25)),(vi5-.15,dict(WOW,lx=.2,yaw=.05)),(br5-.06,dict(RIRE,uR=46,fR=112,**OUV('R'),tilt=.02,yaw=.12)),(br5+.5,dict(lid=0,lidb=1))],(vi5-.3,),extra=dict(gR=lambda tt:np.where(tt>br5+.2,16*np.sin((tt-br5)*11),0)))
def s5(c,t,u):
    z=ease((t-vi5+.35)/.6); cam=Cam(c,0,-30*z,1.0+.012*u+.12*z,540,980); q=A5(t); X,Y,k=505,1620,1.10; ap=ease(u/.35)
    with cam(1):
        fill(c,'#0b0438'); [(c.rectangle(-600,i*46,2300,4),sc(c,'#150b52'),c.fill()) for i in range(-10,60)]
        eclaire(0,0,1,'#ffffff',0,oa=0); c.push_group(); P6.perso(c,X,Y,k,q,t,pieds=((-58,330),(52,330))); g=c.pop_group(); G_=geo(q); hx1,hy1=P6.rot(-20+q['yaw']*40,66,G_['ha']); hx1,hy1=X+(G_['Q'][0]+hx1)*k,Y+(G_['Q'][1]+hy1)*k
        c.push_group(); lin(c,0,560,0,1800,'#2b3cff','#5a2ad0','#2a1a9c'); c.paint()
        for x_,y_,r_,st_ in((X,1330,470,(('#b52ad0',.9),('#b52ad0',0))),(hx1,hy1-30,430,(('#ff3d6a',1),('#ff3d6a',.75),('#ff3d6a',0))),(hx1,hy1,280+10*sin(t*4),(('#ffb31a',1),('#ff8a1f',.8),('#ff8a1f',0))),(hx1,hy1+6,150+8*sin(t*4),(('#fffbd0',.95),('#ffe95c',.9),('#ffe95c',0)))): rad(c,x_,y_,r_,*st_); c.paint()
        Z=c.pop_group(); glow(c,hx1,hy1,600,'#ff8a1f',.40*ap); c.push_group(); c.set_source(Z); c.mask(g); Z2=c.pop_group(); c.set_source(Z2); c.paint_with_alpha(ap); c.save(); c.set_operator(C.OPERATOR_SOFT_LIGHT); c.set_source(g); c.paint_with_alpha(.9*ap); c.restore()
    y=(u*620)%2000; c.rectangle(0,y,W,10); sc(c,'#7ff0ff',.30); c.fill()
    for sx,sy in((1,1),(-1,1),(1,-1),(-1,-1)): x_,y_=540-sx*470,960-sy*690; line(c,[(x_,y_+sy*110),(x_,y_),(x_+sx*110,y_)],12,'#ffffff')
    circ(c,120,1590,15); sc(c,'#ff3d5a',.4+.6*(sin(t*6)>0)); c.fill()
    for i,h in enumerate(('#fffbd0','#ffb31a','#ff3d6a','#b52ad0','#2b3cff')): c.rectangle(945,640+i*62,36,63); sc(c,h); c.fill()
    pill(c,'Le visage',480,420,pop(t,vi5-.1),92,'#ff8a1f','#8e3a00')
# ------------------------------------------------------------ dans les cellules
ce6,en6=at(6,'cellules'),at(6,"l'énergie"); t6=en6-.34
A6=acteur(6,[(-9,dict(NEU,uL=14,uR=14)),(B[6]+.05,dict(INT,lx=.8,ly=-.8,nod=-.5,tilt=.17,yaw=.15,uR=34,fR=-184,gR=8,**POI('R'))),(ce6-.42,dict(WOW,lx=0,ly=1,nod=.8,yaw=0,tilt=.08,uL=42,fL=-52,uR=42,fR=-52,**OUV('L'),**OUV('R'))),(ce6-.36,dict(sq=.3)),(ce6-.12,dict(sq=0))],(B[6]+.5,))
def s6(c,t,u):
    if t<t6+.22:
        z=inn(P(t,t6-.26,t6+.22)); cam=Cam(c,0,180*z,1+.02*u+2.5*z,540,1180); q=A6(t)
        with cam(.3): fill(c,'#ffd166'); waves(c,t,'#ffdc85',.9); lueur(c,200,200,900,'#ffffff',.18)
        with cam(1):
            eclaire(150,150,1500,'#fff0b0',.34,mul=(1,1,1),omb='#c2401a',oa=.30,dx=.6,dy=.8); P6.perso(c,520,1590,1.06,q,t,pieds=((-58,340),(52,340))); lentille(c,520,1400,230,back(P(t,ce6-.34,ce6+.08),1.15),lambda: cellules(c,t))
        pill(c,'Dans tes cellules',540,330,pop(t,ce6-.12)*(1-ease((t-t6)/.15)),78,'#fa572d','#8c2a60')
    if t>t6: a=ease((t-t6)/.22); c.push_group(); s6o(c,t,t-t6); bulles_av(c,t-t6); g=c.pop_group(); c.set_source(g); c.paint_with_alpha(a)
# ------------------------------------------------------------ l'heure
he7,fo7,fi7=at(7,"l'heure"),at(7,'fort'),at(7,'fin'); TJ=.50
A7=acteur(7,[(-9,dict(NEU,lid=.55,mo=.5,mw=.4,tilt=.18,uL=12,uR=12)),(B[7]+.30,dict(NEU,lx=.5,ly=-1,nod=-.7,tilt=.02,yaw=.1)),(he7-.1,dict(lx=.95,yaw=.28,tilt=.12,mc=.4)),(fo7-.36,dict(y=88,sq=.55,lean=.05,uL=34,fL=-10,uR=30,fR=-20,ly=0,lx=.2,nod=.4,lid=.8,yaw=.05)),(fo7-.05,dict(RIRE,y=-10,sq=-.6,lean=0,nod=-.4,uL=112,fL=44,gL=0,uR=112,fR=44,**OUV('L'),**OUV('R'))),(fo7+.12,dict(sq=-.2,shr=-14)),(fo7+TJ-.04,dict(y=64,sq=.6)),(fo7+TJ+.16,dict(y=0,sq=0)),(fo7+TJ+.3,dict(lid=0,lidb=1,uL=88,fL=66,uR=88,fR=66,tilt=.14))],(B[7]+.25,he7-.2),dyn=dict(y=(4.2,.7),uL=(3,.75),uR=(2.9,.75)))
def bulles_av(c,u):
    "grosses bulles floues au premier plan, chacune a sa vitesse ; elles restent sur les bords, loin des textes"
    for i,(x,y,r,v) in enumerate(((20,1560,170,34),(1050,1240,130,46),(1000,1960,210,40),(-10,2150,140,52))):
        X=x+22*sin(u*.8+i*2); Y=y-v*u*1.6; g=C.RadialGradient(X,Y,r*.2,X,Y,r); g.add_color_stop_rgba(0,*hx('#5cf0e0',.10)); g.add_color_stop_rgba(.72,*hx('#8ffaf0',.22)); g.add_color_stop_rgba(.88,*hx('#b8fff6',.26)); g.add_color_stop_rgba(1,*hx('#b8fff6',0)); c.set_source(g); circ(c,X,Y,r); c.fill()
def rayons(c,x,y,t,a):
    if a<.02: return
    c.save(); c.rectangle(-100,-100,1300,1250); c.clip(); c.new_path(); c.set_operator(C.OPERATOR_ADD)
    for i in range(9):
        an=-pi*(i+.5)/9+.05*sin(t*.4+i); g=C.RadialGradient(x,y,150,x,y,1300); g.add_color_stop_rgba(0,*hx('#ffb84a',.20*a)); g.add_color_stop_rgba(1,*hx('#ffb84a',0)); c.set_source(g); c.move_to(x,y); c.line_to(x+1400*cos(an-.055),y+1400*sin(an-.055)); c.line_to(x+1400*cos(an+.055),y+1400*sin(an+.055)); c.close_path(); c.fill()
    c.restore()
def nuages(c,t,so):
    for i,(x,y,k) in enumerate(((200,430,1.0),(820,560,.8),(520,300,.6))):
        X=(x+t*(26+10*i))%1500-200; c.save(); c.translate(X,y); c.scale(k,k); [rr(c,a,b,w_,46,23) or c.fill() if 0 else (rr(c,a,b,w_,46,23),sc(c,mix('#ffffff','#ffb98a',so),.80-.35*so),c.fill()) for a,b,w_ in((-150,0,300),(-90,-34,170))]; c.restore()
def s7(c,t,u):
    h=7+9.3*ease((t-B[7]-.1)/(fo7+.1-B[7]-.1)); so=ease((t-B[7]-.35)/(fo7-B[7]-.35)); cam=Cam(c,-10+8*u,0,1.02+.01*u,540,960); lu=math.exp(-((h-16.3)/4.3)**2); q=A7(t); z=t-fo7; sa=265*4*(z/TJ)*(1-z/TJ) if 0<z<TJ else 0; X,Y,k=540,1440,.86; v=sin(pi*cl(z/TJ)) if 0<z<TJ else 0
    with cam(.6): pose_pl(c,'jour',1.05,-27,-40); pose_pl(c,'soir',1.05,-27,-40,a=so) if so>0 else 0; rayons(c,540,1150,t,so); nuages(c,t,so)
    with cam(1):
        ell(c,X,Y+276,215*(1-sa/800),30*(1-sa/800)); sc(c,'#140a3a',.42); c.fill(); col=mix('#fff6c0','#ff8a3c',so); eclaire(300 if so<.5 else 540,520 if so<.5 else 1150,1250,col,.34,mul=mel((1,1,1),(1,.90,.96),so),omb=mix('#2a6a8a','#5a1a6e',so),oa=.32,dx=.6*(1-so),dy=.8-1.2*so)
        lueur(c,X,Y-sa-250,700,'#ffe25c',.34*lu**3*so); f=318-q['y']; P6.perso(c,X,Y-sa,k,q,t,pieds=((-58-30*v,f-46*v),(52+30*v,f-46*v)))
        if t>fo7+TJ: 
            p=P(t,fo7+TJ,fo7+TJ+.5)
            for s_ in(-1,1): [ (circ(c,X+s_*(120+190*out(p)+30*j),Y+262-46*j*sin(pi*p),(22-5*j)*(1-p)),sc(c,'#d9c6ff',.5*(1-p)),c.fill()) for j in range(3)]
        if t>fo7: lumieres(c,[(X-150,Y-420),(X+150,Y-420)],t,fo7,26,mt=480)
    flou(c,'herbe',fg_herbe,13,14*sin(t*1.1)-10,20*ease((t-fo7)/.3)*0+0)
    d=ease((t-fi7+.35)/.4)
    with T(c,540-305*d,230,pop(t,B[7]+.12)*(1-.16*d)):
        circ(c,10,14,150); sc(c,'#1a0740',.45); c.fill(); circ(c,0,0,150); sc(c,'#2a0d5a'); c.fill(); circ(c,0,0,128); sc(c,'#fff7e6'); c.fill()
        for i in range(12): a=i*pi/6; circ(c,104*sin(a),-104*cos(a),7 if i%3 else 11); sc(c,'#2a0d5a'); c.fill()
        m=h*2*pi; g=h/12*2*pi; line(c,[(0,0),(86*sin(m),-86*cos(m))],11,'#7a5af0'); line(c,[(0,0),(58*sin(g),-58*cos(g))],17,'#ff2f95'); circ(c,0,0,13); sc(c,'#2a0d5a'); c.fill()
    pill(c,"Fin d'après-midi",708,230,pop(t,fi7-.1),78,'#ff2f95','#6a0b4a')
# ------------------------------------------------------------ fin
et8,lu8,so8,ja8,no8=at(8,'éteindras'),at(8,'lumière'),at(8,'souviens'),at(8,'jamais'),at(8,'noir'); cl8=lu8+.14; ba8=B[8]+.12; K8=no8+.15
A8=acteur(8,[(-9,dict(NEU,uL=24,fL=-34,uR=17,fR=-60)),(ba8,dict(mo=1,mw=.6,mc=0,nod=-.8,tilt=.02,lid=0,lidb=0,by=1,bL=.5,bR=.5,shr=26,lean=-.05)),(ba8+.05,dict(uL=20,fL=-152,gL=-8,oL=0,cL=.1)),(ba8+.72,dict(NEU,mc=.4,lid=.8,nod=0,shr=0,lean=0,uL=24,fL=-34,gL=-4,cL=.25)),(et8-.10,dict(lx=.95,ly=.35,yaw=.22,tilt=.14,lean=.13,x=10,oR=.2,cR=.1)),(cl8+.05,dict(NEU,lean=0,x=0,yaw=0,lx=.2,uR=17,fR=-60)),(so8-.05,dict(WOW,wide=.7,mo=.3,uR=48,fR=100,**OUV('R'),lx=.7,ly=.5,yaw=.18,nod=.3,tilt=.15)),(ja8-.12,dict(NEU,mc=.8,mw=.75,lidb=.35,lx=.25,ly=0,yaw=.02,nod=0,tilt=.06,uR=17,fR=-60,**REP('R'))),(K8-.10,dict(uL=30,fL=60)),(K8,dict(RIRE,mo=.75,uL=76,fL=88,gL=4,**OUV('L'),tilt=.17,lean=-.03)),(K8+.55,dict(lid=0,lidb=1))],(cl8+.12,),extra=dict(fL=lambda tt:np.where(tt>K8+.30,15*np.sin((tt-K8-.30)*9.5),0),gL=lambda tt:np.where(tt>K8+.30,20*np.sin((tt-K8-.30)*9.5-.8),0)),dyn=dict(fL=(3.4,.8),gL=(3.6,.6)))
def s8(c,t,u):
    n=ease((t-cl8)/.10); g=ease((t-cl8-.30)/1.2); z=ease((t-so8)/1.8); cam=Cam(c,-34*z,-14*z,1.0+.010*u+.05*z,540,1050); q=A8(t); app=ease((t-cl8+.09)/.09)*(1-ease((t-cl8-.10)/.2)); w=ease((t-et8-.02)/.44)*(1-ease((t-cl8-.10)/.50)); pu=1+.04*sin(t*3)
    ik(q,'R',(898-QX)/QK,(1250+8*app-34*(1-ease((t-cl8+.2)/.18))-QY)/QK,w); q['gR']+=w*(78-(q['uR']+q['fR'])-q['gR'])
    w=ease((t-ba8-.02)/.34)*(1-ease((t-ba8-.66)/.40)); ik(q,'L',-52,-318+8*sin((t-ba8)*9)*w,w,-1); q['gL']+=w*(-158-(q['uL']+q['fL'])-q['gL'])
    def el():
        if g>0:
            lueur(c,QX,QY-480,860*pu,'#ffd24a',.34*g); lueur(c,QX,QY-120,620,'#ffe25c',.24*g)
            lumieres(c,[(QX-300,QY-300),(QX+300,QY-320),(QX-170,QY-740),(QX+190,QY-740)],t,cl8+.4,54,2.4,460,160)
        P6.perso(c,QX,QY,QK,q,t,avant='L')
    eclaire(*((1010,1090,900,'#ff9a4a',.62) if n<.5 else (180,420,1500,'#6f7bff',.36*(1-g))),mul=mel(mel((1,.93,.88),SOMBRE,n),(1,.90,.92),g),dx=-.7 if n<.5 else 0,dy=.75 if n<.5 else -1,plus=[(QX,QY+30,820,'#ffdc50',.74*g)] if n>.5 else ())
    chambre(c,cam,t,n,el,app,lambda:(bouton(c,app) if n<.99 else 0,bras_seul(c,q),lueur(c,QX,QY-60,560,'#ffe25c',.22*g) if g>0 else 0))
    poussieres(c,t,'#ffe9b0' if n<.5 else '#dfe6ff','#ffc75c' if n<.5 else '#8f9cff',24,.5)
B5.SC[:]=[s0,s1,s2,s3,s4,s5,s6,s7,s8]; B5.TR[:]=[None,'cut','iris','cut','volet','cut','zoom','volet2','iris']
R0=np.random.default_rng(2); BR=[(R0.normal(0,2.4,(H//2,W//2)).repeat(2,0).repeat(2,1)).clip(-6,6) for _ in range(5)]; BRp=[cv2.merge([np.maximum(b,0).astype(np.uint8)]*3) for b in BR]; BRm=[cv2.merge([np.maximum(-b,0).astype(np.uint8)]*3) for b in BR]
def image(t):
    s=B5.surf(t); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[...,:3]; i=int(t*12)%5; return cv2.subtract(cv2.add(a,BRp[i]),BRm[i])
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        ts=[float(x) for x in sys.argv[4:]]; n=int(sys.argv[3]); z=time.time(); I=[cv2.resize(image(t),(270,480),interpolation=cv2.INTER_AREA) for t in ts]; print((time.time()-z)/len(ts),[round(x,2) for x in B]); I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
    else:
        a,b,f=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 60 -i - -c:v libx264 -crf 20 -preset veryfast -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv tmp_{f}'.split(),stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(np.ascontiguousarray(image(min(n/60,END-.001))).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+f,f)
