"personnage v6 : formes plates mates, proportions relevees sur les references, vraies articulations"
import cairocffi as C, math, random, numpy as np
from math import sin,cos,pi,hypot,atan2
import k as _k
from k import cl,P,sm,hx,mix,sc,circ,ell,rr,smooth,T,W,H
def font(c,s,w=900): c.select_font_face('MontK800' if w>=900 else 'MontK700'); c.set_font_size(s*.9)
_k.font=font
def ease(x): x=cl(x)**.82; return x*x*x*(10-15*x+6*x*x)
COL=dict(peau='#fda184',peau2='#e8705f',cheveux='#3a1238',ch2='#260a2b',haut='#ffb321',haut2='#e27a12',col='#e8860f',bas='#2b2f86',bas2='#1b1d5e',nuit='#0f1159',blanc='#ffeccd',bouche='#7d1c40',langue='#f2616c',joue='#f0705f',ss='#d94f86',ch='#fff0d6')
# ------------------------------------------------------------ lumiere : chaque forme recoit 1 lumiere + 1 ombre, en degrade large
class Lum:
    def __init__(s,x=1200,y=300,r=1500,col='#7f6bff',a=.35,omb='#3a1470',oa=.34,dx=-.6,dy=.8): s.x,s.y,s.r,s.col,s.a,s.omb,s.oa,s.dx,s.dy=x,y,r,col,a,omb,oa,dx,dy; s.plus=[]
LU=Lum(); LU.mul=(1,1,1)
from k import sc as _sc
def sc(c,h,a=1):
    r=hx(h,a); m=LU.mul; c.set_source_rgba(r[0]*m[0],r[1]*m[1],r[2]*m[2],r[3])
def forme(c,path,col,omb=1.0,lum=1.0,b=None):
    "aplat + ombre portee en degrade du cote oppose + lumiere coloree du cote de la source"
    c.new_path(); path(); sc(c,col); c.fill_preserve(); x0,y0,x1,y1=c.fill_extents() if b is None else b; c.save(); c.clip(); c.new_path()
    if omb>0 and LU.oa>0:
        cx,cy=(x0+x1)/2,(y0+y1)/2; hw,hh=(x1-x0)/2,(y1-y0)/2; n=hypot(LU.dx,LU.dy) or 1; ux,uy=LU.dx/n,LU.dy/n; R=abs(ux)*hw+abs(uy)*hh
        g=C.LinearGradient(cx-ux*R*.35,cy-uy*R*.35,cx+ux*R*1.05,cy+uy*R*1.05); g.add_color_stop_rgba(0,*hx(LU.omb,0)); g.add_color_stop_rgba(.55,*hx(LU.omb,LU.oa*omb*.35)); g.add_color_stop_rgba(1,*hx(LU.omb,LU.oa*omb)); c.set_source(g); c.paint()
    m=c.get_matrix()
    for (X,Y,R,co,a) in [(LU.x,LU.y,LU.r,LU.col,LU.a)]+LU.plus:
        if a*lum<=0: continue
        c.save(); c.identity_matrix(); g=C.RadialGradient(X,Y,0,X,Y,R); g.add_color_stop_rgba(0,*hx(co,a*lum)); g.add_color_stop_rgba(.45,*hx(co,a*lum*.55)); g.add_color_stop_rgba(1,*hx(co,0)); c.set_source(g); c.paint(); c.restore()
    c.restore(); c.new_path()
def pl(c,P_): c.move_to(*P_[0]); [c.curve_to(*P_[i],*P_[i+1],*P_[i+2]) for i in range(1,len(P_),3)]
# ------------------------------------------------------------ membre continu (contour unique : pas de facettes)
def coude(A,B,D,r=.46,n=14):
    a=(B[0]+(A[0]-B[0])*r,B[1]+(A[1]-B[1])*r); d=(B[0]+(D[0]-B[0])*r,B[1]+(D[1]-B[1])*r); L=[(A[0]+(a[0]-A[0])*i/6,A[1]+(a[1]-A[1])*i/6) for i in range(6)]
    L+=[((1-u)**2*a[0]+2*u*(1-u)*B[0]+u*u*d[0],(1-u)**2*a[1]+2*u*(1-u)*B[1]+u*u*d[1]) for u in(j/n for j in range(n+1))]; return L+[(d[0]+(D[0]-d[0])*i/6,d[1]+(D[1]-d[1])*i/6) for i in range(1,7)]
def membre(c,L,R):
    "union de disques et trapezes orientes pareil -> silhouette lisse"
    for (x,y),r in zip(L,R): c.new_sub_path(); c.arc(x,y,r,0,2*pi); c.close_path()
    for i in range(len(L)-1):
        (x,y),(u,v)=L[i],L[i+1]; d=hypot(u-x,v-y)
        if d<1e-3: continue
        nx,ny=-(v-y)/d,(u-x)/d; a,b=R[i],R[i+1]; q=[(x-nx*a,y-ny*a),(u-nx*b,v-ny*b),(u+nx*b,v+ny*b),(x+nx*a,y+ny*a)]
        ar=sum(q[j][0]*q[(j+1)%4][1]-q[(j+1)%4][0]*q[j][1] for j in range(4)); q=q if ar>0 else q[::-1]; c.move_to(*q[0]); [c.line_to(*z) for z in q[1:]]; c.close_path()
from shapely.geometry import LineString,Polygon,MultiPolygon
from shapely.ops import unary_union
def tubes(L,R):
    "polygone d'un membre a epaisseur variable"
    P_=[]
    for i in range(len(L)):
        P_.append(LineString([L[i],(L[i][0]+.01,L[i][1])]).buffer(R[i],quad_segs=10))
    return unary_union([unary_union([P_[i],P_[i+1]]).convex_hull for i in range(len(L)-1)])
def lisse(g,r1=9,r2=7): return g.buffer(r1,quad_segs=8).buffer(-r1-r2,quad_segs=8).buffer(r2,quad_segs=8)
def trace(c,g):
    for p in (g.geoms if g.geom_type=='MultiPolygon' else [g]):
        for ring in [p.exterior]+list(p.interiors): q=list(ring.coords); c.move_to(*q[0]); [c.line_to(*z) for z in q[1:]]; c.close_path()
def it(v,*w): n=len(w)-1; x=cl(v)*n; i=min(int(x),n-1); return w[i]+(w[i+1]-w[i])*(x-i)
# ------------------------------------------------------------ squelette
LU_,LF_=152,146
BASE=dict(x=0,y=0,lean=0,shr=0,sq=0,rot=0, tilt=.10,yaw=0,nod=0, lx=.5,ly=.1,lid=1,lidb=0,wide=0,bL=0,bR=0,by=0, mo=0,mw=.5,mc=0,mx=0, sue=0,
  uL=11,fL=-9,gL=-3,uR=11,fR=-11,gR=-3, oL=.35,cL=.25,tL=.5,oR=.35,cR=.25,tR=.5)
# (frequence, amortissement) : les masses lourdes freinent sans rebond, les bouts suivent avec retard
DYN=dict(x=(1.9,.95),y=(2.4,.78),lean=(1.8,.9),shr=(2.4,.8),sq=(3.2,.5),rot=(2,.9),tilt=(1.9,.78),yaw=(2.1,.86),nod=(2.1,.8),lx=(6,1),ly=(6,1),lid=(9,1),lidb=(5,1),wide=(4.5,.7),bL=(3.6,.8),bR=(3.6,.8),by=(3.4,.65),mo=(4.2,.8),mw=(4.2,.8),mc=(4,.85),mx=(4,1),sue=(3,1),
  uL=(2.2,.80),fL=(2.5,.74),gL=(2.9,.55),uR=(2.1,.80),fR=(2.4,.74),gR=(2.8,.55),oL=(4,.75),cL=(4,.8),tL=(4,.8),oR=(4,.75),cR=(4,.8),tR=(4,.8))
class Jeu:
    "poses cles -> ressorts ; precalcule a 240 Hz, donc identique quel que soit l'ordre des images"
    def __init__(s,keys,t0,t1,vie=1,seed=0,cligne=(),extra=None,dyn=None):
        s.t0,s.h=t0,1/240; n=int((t1-t0)/s.h)+2; tt=t0+np.arange(n)*s.h; s.v={}; D={**DYN,**(dyn or {})}
        for k_,b in BASE.items():
            tg=np.full(n,float(b))
            for a,d in keys:
                if k_ in d: tg[tt>=a]=d[k_]
            if extra and k_ in extra: tg=tg+extra[k_](tt)
            f,z=D[k_]; w=2*pi*f; x=np.empty(n); v=0; p=tg[0]
            for i in range(n): v+=s.h*(w*w*(tg[i]-p)-2*z*w*v); p+=s.h*v; x[i]=p
            s.v[k_]=x
        se=seed*1.7; V=s.v; V['lean']=V['lean']+vie*.010*np.sin(tt*1.3+se); V['tilt']=V['tilt']+vie*.018*np.sin(tt*1.1+se-.7); V['shr']=V['shr']+vie*3.5*np.sin(tt*2.3+se); V['uL']=V['uL']+vie*1.5*np.sin(tt*1.3+se-.5); V['uR']=V['uR']+vie*1.5*np.sin(tt*1.3+se); V['fL']=V['fL']+vie*2*np.sin(tt*1.3+se-1); V['fR']=V['fR']+vie*2*np.sin(tt*1.3+se-.6)
        for b in cligne: V['lid']=V['lid']*(1-np.clip(1-np.abs(tt-b)/.075,0,1)**.7)
        # meches : pendules amortis entraines par la tete (translation + rotation)
        gx=V['x']+V['lean']*300+V['tilt']*260+V['yaw']*60; gy=V['y']+V['nod']*14+V['shr']*-1
        def pend(sig,f,z,k): 
            a=np.gradient(np.gradient(sig,s.h),s.h); w=2*pi*f; p=v=0.; o=np.empty(n)
            for i in range(n): v+=s.h*(-k*a[i]-w*w*p-2*z*w*v); p+=s.h*v; o[i]=p
            return o
        V['m1']=pend(gx,2.6,.22,.0042); V['m2']=pend(gx,1.9,.30,.0034); V['mv']=pend(gy,3.0,.28,.0050); s.n=n
    def __call__(s,t): i=min(max((t-s.t0)/s.h,0),s.n-1.001); a=int(i); u=i-a; return {k_:float(v[a]+(v[a+1]-v[a])*u) for k_,v in s.v.items()}
def rot(x,y,a): return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def dr(a,s): a=math.radians(a); return s*sin(a),cos(a)
# repere : origine = bas du buste ; epaules ~ y=-300 ; tete au-dessus. unites : yeux ecartes de 174
EPL,EPR=(-112,-240),(98,-242)
def geo(q):
    a=q['lean']; G={}; sq=q['sq']
    def B(x,y): v=cl(-y/320,0,1.3); X,Y=rot(x*(1+.10*sq),y*(1-.10*sq),a*v); return X+q['x'],Y+q['y']
    G['B']=B; z_=[B(*v) for v in((-154,40),(140,40),(-62,-330),(56,-330),(-134,-150),(118,-150))]; G['bt']=(min(v[0] for v in z_),min(v[1] for v in z_),max(v[0] for v in z_),max(v[1] for v in z_))
    for c_,s,E0 in(('L',-1,EPL),('R',1,EPR)):
        u=q['u'+c_]; m_=cl((u-55)/100); S=B(E0[0]-s*12*m_,E0[1]-q['shr']-30*m_); d=dr(u,s); E=(S[0]+d[0]*LU_,S[1]+d[1]*LU_); d2=dr(u+q['f'+c_],s); M=(E[0]+d2[0]*LF_,E[1]+d2[1]*LF_); G[c_]=(S,E,M,u+q['f'+c_]+q['g'+c_],s)
    N=B(-6,-330-q['shr']*.5); G['N']=N; G['ha']=a*.5+q['tilt']; hx_,hy_=rot(10,-184,G['ha']); G['Q']=(N[0]+hx_,N[1]+hy_); return G
def ik(q,c_,x,y,w=1,bend=1):
    if w<=0: return q
    S,_,_,_,s=geo(q)[c_]; dx,dy=(x-S[0])*s,y-S[1]; d=min(max(hypot(dx,dy),50),(LU_+LF_)*.995); al=math.degrees(atan2(dx,dy)); A=math.degrees(math.acos(cl((LU_**2+d*d-LF_**2)/(2*LU_*d),-1,1))); Bf=math.degrees(math.acos(cl((LU_**2+LF_**2-d*d)/(2*LU_*LF_),-1,1)))
    q['u'+c_]+=(al-bend*A-q['u'+c_])*w if bend>0 else (al+A-q['u'+c_])*w; q['f'+c_]+=((180-Bf)*(1 if bend>0 else -1)-q['f'+c_])*w; return q
def main_g(M,ang,s,o,cu,th,k=1):
    "grosse main molle : paume + 4 doigts courts + pouce ; rend le polygone et les plis"
    d=dr(ang,s); a=atan2(d[1],d[0])+pi/2; Z=lambda x,y:(M[0]+rot(s*x*k,y*k,a)[0],M[1]+rot(s*x*k,y*k,a)[1]); G_=[]; PL=[]
    for i in range(4):
        an=(i-1.45)*(.05+.27*o); L=(74+10*o,90+12*o,86+12*o,66+10*o)[i]*(1-.66*cu); x0=(i-1.5)*22; y0=-46
        G_.append(tubes([Z(x0,y0),Z(x0+sin(an)*L*.55,y0-cos(an)*L*.55),Z(x0+sin(an)*L,y0-cos(an)*L+8*cu)],[18.5*k,18*k,17*k]))
    ta=.60+.70*th; G_.append(tubes([Z(-14,-6),Z(-18-sin(ta)*28,-16-cos(ta)*24),Z(-18-sin(ta)*52+8*(1-th),-20-cos(ta)*48)],[27*k,23*k,18*k])); G_.append(tubes([Z(0,8),Z(0,-34)],[43*k,45*k]))
    if o<.75:
        for i in range(3):
            x0=(i-1)*22; an=(i-.95)*(.05+.27*o); L0=-6; L1=(34)*(1-.45*cu)*(1-.6*o); PL.append((Z(x0+sin(an)*L0,-50-L0),Z(x0+sin(an)*L1*.5+1.5,-50-L1*.5),Z(x0+sin(an)*L1,-50-L1)))
    return G_,PL
RB=(43,45,43,37,30); KM=.80      # bras qui s'affine jusqu'au poignet, main plus petite
from shapely.geometry import box
from shapely import affinity
def manche_g(G,c_,q):
    "manche = prolongement du t-shirt : part de la base du cou, suit l'epaule en pente, ourlet droit a mi-bras"
    S,E,M,h,s=G[c_]; B=G['B']; ux,uy=(E[0]-S[0])/LU_,(E[1]-S[1])/LU_; H_=.60*LU_; K=B(s*50-7,-286-q['shr']*.6); P1=B(s*70-7,-215)
    t=unary_union([tubes([K,S],[34,57]),tubes([P1,S],[52,57]),tubes([S,(S[0]+ux*(H_+40),S[1]+uy*(H_+40))],[57,61+2*q['mv']])]); a=atan2(uy,ux)
    coupe=affinity.translate(affinity.rotate(box(H_,-200,H_+260,200),a,origin=(0,0),use_radians=True),S[0],S[1]); t=lisse(t.difference(coupe),14,7)
    n=(-uy,ux); o=(S[0]+ux*(H_-8),S[1]+uy*(H_-8)); return t,(o,n)
def plisser(c,PL):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(4.8); sc(c,COL['peau2'],.8)
    for a_,b_,e_ in PL: c.move_to(*a_); c.curve_to(*b_,*b_,*e_); c.stroke()
def bras(c,G,c_,q,manche=1,col=None):
    S,E,M,h,s=G[c_]; L=coude(S,E,M,n=9); n=len(L)-1; col=col or COL['peau']; d=(M[0]-E[0],M[1]-E[1]); w=(M[0]+d[0]*.05,M[1]+d[1]*.05); R_=[it(i/n,*RB) for i in range(n+1)]
    g,PL=main_g(w,h,s,q['o'+c_],q['c'+c_],q['t'+c_],KM); pg=lisse(unary_union([tubes(L[-7:],R_[-7:]),g[-1]]),44,4); tout=lisse(unary_union([tubes(L,R_),pg]+g),3,4)
    forme(c,lambda:trace(c,tout),col); plisser(c,PL)
    if not manche: return
    m,((ox,oy),(nx,ny))=manche_g(G,c_,q); forme(c,lambda:trace(c,m),COL['haut'],omb=.55,b=G['bt'])
    # ourlet + pli d'aisselle : la manche se lit sans faire une boule
    c.save(); trace(c,m); c.clip(); c.new_path(); c.set_line_width(15); sc(c,COL['col'],.75); c.move_to(ox-nx*90,oy-ny*90); c.line_to(ox+nx*90,oy+ny*90); c.stroke(); c.restore()
    B=G['B']; ai=B(s*96-7,-150); u_=q['u'+c_]; y1=-226-14*cl((u_-20)/80); hy=B(s*(78-6*cl(u_/90))-7,y1); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(6); sc(c,COL['haut2'],.85*(1-.55*cl((u_-95)/40))); c.move_to(*ai); c.curve_to(*B(s*84-7,-176),*B(s*78-7,-200),*hy); c.stroke()
    if q['f'+c_]<-95:
        m_=len(L)//2; dv=lisse(unary_union([tubes(L[m_:],R_[m_:]),pg]+g),3,4); forme(c,lambda:trace(c,dv),col); plisser(c,PL)
def buste(c,G,q):
    B=G['B']; P_=[B(*z) for z in((-154,40),(-146,-50),(-134,-150),(-126,-222),(-104,-272),(-62,-316),(-30,-330),(28,-330),(56,-316),(92,-274),(112,-224),(118,-150),(130,-50),(140,40))]
    X=[z[0] for z in P_]; Y=[z[1] for z in P_]; G['bt']=(min(X),min(Y),max(X),max(Y))
    def p(): smooth(c,P_)
    forme(c,p,COL['haut'],b=G['bt']); N=B(-6,-318); a=q['lean'];
    def e():
        c.save(); c.translate(*N); c.rotate(a); c.move_to(-54,-30); c.curve_to(-48,24,42,28,52,-30); c.curve_to(36,-54,-40,-54,-54,-30); c.close_path(); c.restore()
    forme(c,e,COL['peau2'],lum=.5); c.save(); c.translate(*N); c.rotate(a); c.move_to(-56,-26); c.curve_to(-48,32,42,36,54,-26); c.set_line_width(14); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,COL['col']); c.stroke(); c.restore()
def tete(c,G,q,t,dev=None):
    y_=q['yaw']; n_=q['nod']*16; fx=lambda x,d=1: x+y_*46*d; K=COL
    c.save(); c.translate(*G['Q']); c.rotate(G['ha']); c.scale(1+.02*q['sq'],1-.03*q['sq']); c.translate(0,0)
    m1,m2,mv=[max(-.5,min(.5,q[k_])) for k_ in('m1','m2','mv')]
    # masse de cheveux derriere (nuque)
    def nuque(): c.move_to(-120,-300); c.curve_to(-270,-310,-352,-190,-338,-60); c.curve_to(-332+m2*20,20,-300+m2*30,92,-214+m2*34,104); c.curve_to(-120,110,60,20,120,-120); c.curve_to(120,-240,0,-300,-120,-300); c.close_path()
    forme(c,nuque,K['ch2'],omb=.6,lum=.34)
    # visage : bol large ; menton bas et rond
    jo=q['mo']*10
    def visage(): pl(c,[(-262,-120),(-268,-20),(-262,52),(-214,104),(-160,156+jo),(-60,172+jo),(6,170+jo),(82,168+jo),(134,116),(146,40),(154,-20),(160,-80),(166,-150),(150,-260),(-250,-260),(-262,-120)]); c.close_path()
    forme(c,visage,K['peau'],omb=.75)
    # joues
    for x,y,r in((-128,62,30),(104,62,20)): ell(c,fx(x,.6),y+n_*.5,r,r*.60); sc(c,K['joue'],.26); c.fill()
    # yeux
    M0=LU.mul; clair=tuple(v+(1-v)*.62 for v in M0)
    for i,(x,y,a,b,pa,pb) in enumerate(((-86,0,56,61,31,42),(88,0,42,54,23,38))):
        x=fx(x,1 if i==0 else .75); a*=1-(.10*y_ if i else -.05*y_); y+=n_; w_=q['wide']; a*=1+.10*w_; b*=1+.12*w_; l=cl(q['lid']); lb=q['lidb']
        if l<.12:   # ferme : arc (rieur vers le haut, dormeur vers le bas)
            sg=1 if lb>.35 else -1; c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(12); sc(c,K['nuit']); yy=y+(6 if sg>0 else 14); c.move_to(x-a*.86,yy+sg*15); c.curve_to(x-a*.42,yy-sg*21,x+a*.42,yy-sg*21,x+a*.86,yy+sg*15); c.stroke(); continue
        if lb>.02 or q['lid']<.75: ell(c,x,y+8,a+7,b+5); sc(c,K['joue'],.45*max(lb,cl((.8-q['lid'])*3))); c.fill()
        c.save(); ell(c,x,y,a,b); c.clip(); c.new_path(); LU.mul=clair; sc(c,K['blanc']); c.paint(); LU.mul=M0
        X=x+q['lx']*(a-pa*.86); Y=y+q['ly']*(b-pb*.80)+4; ell(c,X,Y,pa*(1-.12*w_),pb*(1-.12*w_)); sc(c,K['nuit']); c.fill(); circ(c,X+4,max(Y-pb*.44,y-b+2*b*(1-l)*.80+15 if l<.97 else -999),10 if i==0 else 8.5); sc(c,K['blanc']); c.fill()
        if lb>0: 
            yb=y+b-b*.62*lb; c.move_to(x-a-5,yb+20); c.curve_to(x-a*.4,yb-16,x+a*.4,yb-16,x+a+5,yb+20); c.line_to(x+a+5,y+b+9); c.line_to(x-a-5,y+b+9); c.close_path(); p_=c.copy_path(); forme(c,lambda:c.append_path(p_),K['peau'],omb=.75,b=(-268,-260,166,182))
        if l<.99:
            yl=y-b+2*b*(1-l)*.80; cu=b*(.30-1.0*(1-l)); c.move_to(x-a-5,y-b-9); c.line_to(x+a+5,y-b-9); c.line_to(x+a+5,yl); c.curve_to(x+a*.4,yl-cu,x-a*.4,yl-cu,x-a-5,yl); c.close_path(); p_=c.copy_path(); forme(c,lambda:c.append_path(p_),K['peau'],omb=.75,b=(-268,-260,166,182))
        c.restore(); c.new_path(); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,K['nuit'])
        if l>=.99:   # cil fin : croissant, plus epais dehors
            c.save(); c.translate(x,y); c.scale(a,b); c.arc(0,0,1.0,pi*1.02,pi*1.93); c.arc_negative(.03,.085,1.0,pi*1.90,pi*1.05); c.close_path(); c.restore(); c.fill()
        else: yl=y-b+2*b*(1-l)*.80; cu=b*(.30-1.0*(1-l)); c.move_to(x-a-4,yl); c.curve_to(x-a*.4,yl-cu,x+a*.4,yl-cu,x+a+4,yl); c.set_line_width(8); c.stroke()
    # nez : petit trait en crochet
    x,y=fx(24,1.35),36+n_*1.2; c.set_line_width(8); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,K['peau2'],.85); c.move_to(x-20,y-10); c.curve_to(x-8,y-20,x+2,y+2,x+12,y-4); c.curve_to(x+26,y-2,x+22,y+20,x+8,y+20); c.stroke()
    # bouche
    X,Y=fx(-16,1.1)+q['mx']*12,98+n_*1.1; o=max(0,q['mo']); w=46*q['mw']; cu=q['mc']*13; c.save(); c.translate(X,Y); c.rotate(-.04)
    def bo(): c.new_path(); c.move_to(-w,-cu); c.curve_to(-w*.4,cu*.8-5*o,w*.4,cu*.8-5*o,w,-cu); c.curve_to(w*.95,cu+30*o,w*.45,cu+62*o,0,cu+62*o); c.curve_to(-w*.45,cu+62*o,-w*.95,cu+30*o,-w,-cu); c.close_path()
    c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(9 if o<.15 else 8); bo(); sc(c,K['bouche'] if o>.08 else '#b03048'); c.fill_preserve(); c.stroke()
    if o>.2: c.save(); bo(); c.clip(); c.new_path(); ell(c,-4,cu+48*o+10,w*.62,22*o+6); sc(c,K['langue']); c.fill(); c.restore()
    c.restore()
    # frange : une seule forme, grandes pointes
    fr=y_*30
    def fr_():
        c.move_to(-300,-70); c.curve_to(-340,-230,-250,-356,-110,-364); c.curve_to(20,-386,190,-330,228,-180); c.curve_to(240,-130,236,-96,218+m1*26,-62+mv*20)
        c.curve_to(190+m1*18,-66,160+fr*.3,-84,134+fr*.4,-104); c.curve_to(124+fr*.6,-150,108+fr,-186,80+fr,-206); c.curve_to(86+fr+m1*14,-160,60+fr+m1*22,-118+mv*14,10+fr+m1*24,-114+mv*16); c.curve_to(-40+fr+m1*20,-116+mv*12,-90+fr,-126,-124+fr,-142)
        c.curve_to(-112+fr,-168,-106+fr,-184,-102+fr,-206); c.curve_to(-130+fr,-160,-196,-108,-226,-76); c.curve_to(-250,-60,-290,-40,-300,-70); c.close_path()
    forme(c,fr_,K['cheveux'],omb=.55,lum=.40)
    # epi : pendule
    def epi(s=1):
        c.save(); c.translate(-92,-350); c.rotate(m1*1.7-.25); c.scale(1,1+mv*.7); c.move_to(-26,18); c.curve_to(-40,-34,-14,-84,30,-92); c.curve_to(46,-92,44,-74,30,-64); c.curve_to(8,-44,8,-14,20,16); c.close_path(); c.restore()
        c.save(); c.translate(-128,-342); c.rotate(m2*1.6-.55); c.move_to(-22,16); c.curve_to(-46,-16,-44,-54,-16,-64); c.curve_to(0,-66,2,-52,-6,-42); c.curve_to(-16,-22,-4,-2,16,14); c.close_path(); c.restore()
    forme(c,epi,K['cheveux'],omb=0,lum=.40)
    # sourcils : barres epaisses, arrondies
    for i,(x,y,L,s) in enumerate(((-90,-84,34,-1),(96,-92,26,1))):
        x=fx(x,1 if i==0 else .75); y+=n_-q['by']*16-6*q['wide']; b=q['bL' if i==0 else 'bR']; c.save(); c.translate(x,y); c.rotate(s*b*.42+(-.06 if i==0 else .16)); c.set_line_width(20); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,K['nuit']); c.move_to(-L,4); c.curve_to(-L*.4,-7,L*.4,-7,L,4); c.stroke(); c.restore()
    # oreille : grand disque uni
    forme(c,lambda:(c.new_sub_path(),c.arc(-282-y_*22,-26+n_*-.3,74,0,2*pi)),K['peau'],omb=.9)
    if q['sue']>.02:
        for x,y,k_ in((-205,-40,1),(-190,60,.8)): 
            y+=26*sin(pi*((t*.5+k_)%1)); c.move_to(x,y-34*k_); c.curve_to(x+24*k_,y,x+16*k_,y+22*k_,x,y+22*k_); c.curve_to(x-20*k_,y+22*k_,x-22*k_,y,x,y-34*k_); c.close_path(); sc(c,'#ffe3cf',.8*q['sue']); c.fill()
    c.restore()
def jambes(c,q,L=(-58,318),R=(52,318),gen=(1,1)):
    "deux jambes a vrais genoux ; L,R = pieds dans le repere du buste (bas du buste = 0)"
    for i,((X,Y),s,col) in enumerate(((R,1,COL['bas2']),(L,-1,COL['bas']))):
        A=(q['x']+s*62-6,q['y']+8); F=(X,Y-62); d=hypot(F[0]-A[0],F[1]-A[1]); LL=max(d,247); h=math.sqrt(max(0,(LL/2)**2-(d/2)**2)); nx,ny=-(F[1]-A[1])/max(d,1),(F[0]-A[0])/max(d,1); g=gen[1-i]; K_=((A[0]+F[0])/2+abs(nx)*h*s*g,(A[1]+F[1])/2-abs(ny)*h*.2); L_=coude(A,K_,F); n=len(L_)-1
        forme(c,lambda:membre(c,[(X,Y-66),(X,Y-24)],[27,27]),COL['peau']); forme(c,lambda:(c.move_to(X-46,Y),c.curve_to(X-54,Y-62,X+44,Y-64,X+66,Y-18),c.curve_to(X+72,Y+4,X+60,Y+4,X+50,Y+4),c.line_to(X-40,Y+4),c.curve_to(X-46,Y+4,X-46,Y+2,X-46,Y),c.close_path()),COL['ch'] if i else '#d9c3b8'); forme(c,lambda:membre(c,L_,[it(j/n,76,70,62,56,48) for j in range(n+1)]),col,lum=.4)
    forme(c,lambda:rr(c,q['x']-146,q['y']-50,276,112,56),COL['bas'],omb=.3,lum=.4)
def dos(c,x,y,k,t,tilt=0,m=0):
    "vu de dos, petit, debout"
    c.save(); c.translate(x,y); c.scale(k,k); q=dict(BASE,mv=0,m1=0,m2=0); jambes(c,q)
    G=geo(q); G['bt']=(-150,-330,138,40)
    for b in 'LR':
        S,E,M,h_,s_=G[b]; L=coude(S,E,M,n=9); n=len(L)-1; g,_=main_g(M,h_,-s_,0,.8,.2,KM); forme(c,lambda:trace(c,lisse(unary_union([tubes(L,[it(i/n,*RB) for i in range(n+1)])]+g),6,4)),COL['peau'])
    buste_=[(-154,40),(-146,-50),(-134,-150),(-126,-222),(-104,-272),(-62,-316),(-7,-330),(48,-316),(92,-272),(112,-222),(120,-150),(132,-50),(140,40)]; forme(c,lambda:smooth(c,buste_),COL['haut'])
    for b in 'LR': m_,_=manche_g(G,b,q); forme(c,lambda:trace(c,m_),COL['haut'],omb=.55,b=G['bt'])
    c.translate(-6,-500); c.rotate(tilt); 
    for s in(-1,1): forme(c,lambda:(c.new_sub_path(),c.arc(s*232,30,62,0,2*pi)),COL['peau'])
    forme(c,lambda:(c.move_to(-228,20),c.curve_to(-262,-190,-130,-268,0,-268),c.curve_to(130,-268,262,-190,228,20),c.curve_to(210,120,120,176,0,178),c.curve_to(-120,176,-210,120,-228,20),c.close_path()),COL['cheveux'],omb=.5,lum=.4)
    c.translate(-20,-256); c.rotate(m-.1); forme(c,lambda:(c.move_to(-26,18),c.curve_to(-40,-34,-14,-84,30,-92),c.curve_to(46,-92,44,-74,30,-64),c.curve_to(8,-44,8,-14,20,16),c.close_path()),COL['cheveux'],omb=0,lum=.4); c.restore()
def perso(c,x,y,k,q,t,avant='LR',dos='',flip=1,rot_=0,pieds=None):
    c.save(); c.translate(x,y); c.rotate(rot_); c.scale(k*flip,k); G=geo(q)
    for b in dos: bras(c,G,b,q)
    if pieds: jambes(c,q,*pieds)
    buste(c,G,q); tete(c,G,q,t)
    for b in 'RL':
        if b in avant and b not in dos: bras(c,G,b,q)
    c.restore(); return G
OUV=lambda s:{'o'+s:1,'c'+s:0,'t'+s:1}; REP=lambda s:{'o'+s:.3,'c'+s:.25,'t'+s:.4}; POI=lambda s:{'o'+s:0,'c'+s:.95,'t'+s:.05}
NEU=dict(mo=0,mw=.45,mc=0,bL=0,bR=0,by=0,wide=0,lid=1,lidb=0); INT=dict(mo=0,mw=.34,mc=-.2,bL=-.5,bR=.35,by=.2,wide=.1,lid=1,lidb=0); WOW=dict(mo=.75,mw=.5,mc=0,bL=.3,bR=.3,by=1,wide=1,lid=1,lidb=0); RIRE=dict(mo=1,mw=1.05,mc=.8,bL=.1,bR=.1,by=.8,wide=0,lid=1,lidb=.45); PLI=dict(mo=0,mw=.4,mc=-.7,bL=-.9,bR=-.9,by=-.7,wide=0,lid=.62,lidb=.25); TRI=dict(mo=0,mw=.45,mc=-.9,bL=1,bR=1,by=.2,wide=0,lid=.9,lidb=.1)
if __name__=='__main__':
    from PIL import Image
    PO=[dict(NEU),dict(INT,uL=32,fL=138,**OUV('L'),lx=-.9,ly=.2,tilt=.04),dict(WOW,uL=45,fL=95,uR=45,fR=95,**OUV('L'),**OUV('R'),yaw=.3),dict(RIRE,uL=20,fL=-110,uR=18,fR=-118,lx=.2,tilt=-.06),dict(PLI,uL=30,fL=-128,uR=28,fR=-120,**POI('L'),**POI('R'),sue=1),dict(RIRE,uL=70,fL=80,**OUV('L'),uR=24,fR=-30,yaw=-.5,lid=.0,tilt=.16)]
    s=C.ImageSurface(C.FORMAT_RGB24,2550,1700); c=C.Context(s); sc(c,'#3a1c96'); c.paint()
    LU.x,LU.y,LU.r,LU.a,LU.col=2100,200,1700,.26,'#a56bff'
    for i,p in enumerate(PO): q=dict(BASE,m1=0,m2=0,mv=0); q.update(p); perso(c,340+620*(i%3),770+820*(i//3),.80,q,.3)
    q=dict(BASE,m1=0,m2=0,mv=0); q.update(RIRE,uL=150,fL=20,uR=150,fR=20,**OUV('L'),**OUV('R')); perso(c,2220,560,.6,q,.3,pieds=((-70,300),(66,300))); dos(c,2220,1380,.6,.3)
    Image.frombuffer('RGB',(2550,1700),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1).save('t.png')
