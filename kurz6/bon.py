"personnage original 100 % dessine par le code (aucune image) : tete qui tourne vraiment, squelette continu, mains articulees"
from k import *
SKN,SKN2,SKN3='#d98a5b','#b9683f','#a35432'      # peau, ombre, traits
HA,HA2,HA3='#ff3f78','#d11c5c','#a80f4a'          # cheveux
TS,TS2,SL,SL2='#ffd13b','#f7ae1c','#ff9a2a','#e87a12'  # t-shirt, manches
PT,PT2='#2f55d4','#2340a8'; SO,SO2='#ffffff','#cfd8fb'; SH,SH2='#18c5b4','#0f9391'
EY='#1c1050'; R0=150
import k as _k
def font(c,s,w=900): c.select_font_face('MontK800' if w>=900 else 'MontK700'); c.set_font_size(s*.9)
_k.font=font
def ease(x): x=cl(x)**.82; return x*x*x*(10-15*x+6*x*x)
BASE=dict(hx=0,hy=0,lean=0,shr=0,tilt=0,yaw=0,nod=0,uL=16,fL=-10,gL=0,uR=16,fR=-10,gR=0,
  spL=.25,cuL=.45,thL=.5,spR=.25,cuR=.45,thR=.5, lx=0,ly=0,lid=1,wide=0,brL=0,brR=0,bry=0, mw=1,mc=0,mo=0,mx=0,
  ax=-62,ay=0,bx=62,by=0,ka=1,kb=1,sx=1,rot=0,lift=0)
# le corps part d'abord, puis tete, bras, avant-bras, main
DEL=dict(yaw=.02,tilt=.05,nod=.05,lx=-.10,ly=-.10,wide=-.06,brL=-.03,brR=-.03,bry=-.05,uL=.03,uR=.05,fL=.09,fR=.11,gL=.15,gR=.17,spL=.10,spR=.12,cuL=.10,cuR=.12,thL=.10,thR=.12)
def pose(t,keys,seed=0,vie=1):
    "keys=[(instant,{params},duree)] : va d'une pose tenue a la suivante, freine longtemps, jamais de rebond"
    q=dict(BASE); tr={k:[(-9,v,.5)] for k,v in BASE.items()}
    for t0,d,D in keys:
        for k,v in d.items(): tr[k].append((t0,v,D))
    for k,L in tr.items():
        v=L[0][1]
        for t0,x,D in L[1:]:
            D2=D*(.45 if k in('lx','ly','lid','wide') else .7 if k[0] in 'mb' else 1); v+=(x-v)*ease((t-t0-DEL.get(k,0))/D2)
        q[k]=v
    s=seed*1.7                                     # vie lente des poses tenues (comme les references)
    q['lean']+=vie*.013*sin(t*1.15+s); q['tilt']+=vie*.022*sin(t*1.15+s-.7); q['yaw']+=vie*.035*sin(t*.8+s); q['shr']+=vie*4*sin(t*2.2+s)
    for a,b in(('L',0),('R',.5)): q['u'+a]+=vie*1.6*sin(t*1.15+s-.4+b); q['f'+a]+=vie*2.2*sin(t*1.15+s-.9+b)
    z=(t+seed*.9); 
    for b in(.9,3.2,3.55,6.1,8.7): q['lid']*=1-max(0,1-abs((z%9.6)-b)/.085)
    return q
def dr(a,s): a=math.radians(a); return s*sin(a),cos(a)
def rot(x,y,a): return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
TL,LU,LF=318,176,168
def geo(q):
    H=(q['hx'],-430+q['hy']); le=q['lean']
    def pt(v,u=0):
        a=le*v; cx=H[0]+TL*v*sin(le*v*.62); cy=H[1]-TL*v*cos(le*v*.62); x,y=rot(u,0,a); return cx+x,cy+y
    G=dict(H=H,pt=pt); b=(cos(q['yaw']*.5))
    for i,c_ in((0,'L'),(1,'R')):
        s=-1 if i==0 else 1; S=pt(.84,s*104*b); S=(S[0],S[1]-q['shr'])
        a=q['u'+c_]; d=dr(a-s*0+s*math.degrees(le)*-.5*0,s); E=(S[0]+d[0]*LU,S[1]+d[1]*LU); d2=dr(a+q['f'+c_],s); M=(E[0]+d2[0]*LF,E[1]+d2[1]*LF); G[c_]=(S,E,M,a+q['f'+c_]+q['g'+c_],s)
    n=pt(1.0); a=le*.45+q['tilt']; x,y=rot(0,-34,le*.8); G['N']=(n[0]+x,n[1]+y-q['shr']*.6); hx_,hy_=rot(0,-140,a); G['C']=(G['N'][0]+hx_,G['N'][1]+hy_); G['ha']=a
    return G
def ik(q,c_,x,y,w=1,bend=1):
    "amene le poignet au point (x,y) du personnage ; bend=1 coude vers l'exterieur"
    if w<=0: return q
    S,_,_,_,s=geo(q)[c_]; dx,dy=(x-S[0])*s,y-S[1]; d=min(max(math.hypot(dx,dy),60),(LU+LF)*.995); al=math.degrees(math.atan2(dx,dy)); 
    A=math.degrees(math.acos(cl((LU*LU+d*d-LF*LF)/(2*LU*d),-1,1))); Bf=math.degrees(math.acos(cl((LU*LU+LF*LF-d*d)/(2*LU*LF),-1,1)))
    u=al+bend*A; f=-bend*(180-Bf); q['u'+c_]+=(u-q['u'+c_])*w; q['f'+c_]+=(f-q['f'+c_])*w; return q
def tube(c,P_,W_,col):
    "membre continu : epaisseur variable, un seul aplat"
    c.set_line_cap(C.LINE_CAP_ROUND); sc(c,col)
    for i in range(len(P_)-1): c.set_line_width(W_[i]+W_[i+1]); c.move_to(*P_[i]); c.line_to(*P_[i+1]); c.stroke()
def coude(A,B,D,r=.42,n=16):
    "A->B->D avec coude arrondi, points reguliers"
    a=(B[0]+(A[0]-B[0])*r,B[1]+(A[1]-B[1])*r); d=(B[0]+(D[0]-B[0])*r,B[1]+(D[1]-B[1])*r); p=[(A[0]+(a[0]-A[0])*i/4,A[1]+(a[1]-A[1])*i/4) for i in range(4)]
    p+=[((1-u)**2*a[0]+2*u*(1-u)*B[0]+u*u*d[0],(1-u)**2*a[1]+2*u*(1-u)*B[1]+u*u*d[1]) for u in(j/n for j in range(n+1))]; p+=[(d[0]+(D[0]-d[0])*i/8,d[1]+(D[1]-d[1])*i/8) for i in range(1,9)]; return p
def interp(v,*w):
    n=len(w)-1; x=cl(v)*n; i=min(int(x),n-1); return w[i]+(w[i+1]-w[i])*(x-i)
def main_(c,x,y,ang,s,sp,cu,th,col=SKN,dk=SKN2,k=1,paume=0):
    "main : sp=ecart des doigts, cu=repli, th=pouce. repere : doigts vers -y"
    c.save(); c.translate(x,y); d=dr(ang,s); c.rotate(math.atan2(d[1],d[0])+pi/2); c.scale(k*s,k)
    def doigt(i): 
        a=(i-1.5)*(.04+.21*sp); L=(62,70,67,54)[i]*(1-.62*cu); x0=(i-1.5)*17.5; y0=-34; return (x0,y0),(x0+sin(a)*L*.55,y0-cos(a)*L*.55),(x0+sin(a*1.25)*L,y0-cos(a*1.25)*L)
    tx=-1; a=.45+.75*th; tube(c,[(-14,-6),(-14-sin(a)*30,-10-cos(a)*28),(-14-sin(a)*50+6*(1-th),-14-cos(a)*58)],[17,15.5,13.5],col)
    F=[doigt(i) for i in range(4)]
    for i in range(4): tube(c,F[i],[14,13.5,12.5],col)
    rr(c,-39,-50,78,72,30); sc(c,col); c.fill()
    if cu>.55 or sp<.35:
        for i in range(3): m=((F[i][0][0]+F[i+1][0][0])/2,-36); e=((F[i][2][0]+F[i+1][2][0])/2,(F[i][2][1]+F[i+1][2][1])/2+6); line(c,[m,e],3.6,dk,cl((.45-sp)*4)*.8)
    c.restore()
def bras(c,G,c_,q,nu=0):
    S,E,M,h,s=G[c_]; near=c_=='L'; col,dk=(SKN,SKN2) if near else (mix(SKN,SKN2,.45),SKN3); p=coude(S,E,M); n=len(p)-1
    if not nu: d=(M[0]-E[0],M[1]-E[1]); main_(c,M[0]+d[0]*.10,M[1]+d[1]*.10,h,s,q['sp'+c_],q['cu'+c_],q['th'+c_],col,dk,1.06)
    tube(c,p,[interp(i/n,42,44,41,36,29) for i in range(n+1)],col)
    # manche bouffante : ronde a l'epaule, ourlet net
    ux,uy=(E[0]-S[0])/LU,(E[1]-S[1])/LU; a=math.atan2(uy,ux); c.save(); c.translate(*S); c.rotate(a)
    def mch(): c.new_path(); c.move_to(116,-60); c.curve_to(80,-82,20,-86,-24,-62); c.curve_to(-62,-38,-62,38,-24,62); c.curve_to(20,86,80,82,116,60); c.curve_to(126,30,126,-30,116,-60); c.close_path()
    mch(); sc(c,SL if near else SL2); c.fill(); c.restore()
def jambe(c,H,F,s,near,kb):
    A=(H[0]+s*66,H[1]+18); B_=(F[0],F[1]-70); d=math.hypot(B_[0]-A[0],B_[1]-A[1]); L=max(d*1.0,343); h=math.sqrt(max(0,(L/2)**2-(d/2)**2)); mx,my=(A[0]+B_[0])/2,(A[1]+B_[1])/2; nx,ny=-(B_[1]-A[1])/d,(B_[0]-A[0])/d; K=(mx-nx*h*s*kb*-1,my-ny*h*s*kb*-1) if 0 else (mx+abs(nx)*h*s*kb,my-abs(ny)*h*.2)
    col=PT if near else PT2; X,Y=F
    tube(c,[(X,Y-92),(X,Y-34)],[27,27],SO if near else SO2)
    def shoe(): c.new_path(); c.move_to(X-48,Y); c.curve_to(X-56,Y-66,X+48+0*s,Y-66,X+56,Y); c.curve_to(X+56,Y+6,X-48,Y+6,X-48,Y); c.close_path()
    shoe(); sc(c,SH if near else SH2); c.fill()
    p=coude(A,K,(B_[0],B_[1]-4),.45); n=len(p)-1; tube(c,p[:-1],[interp(i/n,84,72,62,54,40) for i in range(n)],col); rr(c,X-49,Y-108,98,34,10); sc(c,mix(col,'#0a1040',.18)); c.fill()
def torse(c,G,q):
    pt=G['pt']; W_=[(-.12,150),(.0,152),(.25,142),(.5,128),(.72,116),(.88,104),(.98,70)]
    def path():
        L=[pt(v,-w) for v,w in W_]; R=[pt(v,w) for v,w in reversed(W_)]; smooth(c,[pt(-.15,-110),pt(-.13,-150)]+L[1:]+[pt(1.01,-30),pt(1.01,30)]+R[:-1]+[pt(-.13,150),pt(-.15,110)])
    path(); sc(c,TS); c.fill_preserve(); c.save(); c.clip(); c.new_path(); y=q['yaw']*40
    e=[pt(v,w*.62-y) for v,w in W_]; c.move_to(*pt(-.3,95-y)); [c.line_to(*z) for z in e]; c.line_to(*pt(1.2,60-y)); c.line_to(*pt(1.2,400)); c.line_to(*pt(-.3,400)); c.close_path(); sc(c,TS2); c.fill()
    c.restore(); c.new_path()
def tete(c,G,q,t,crane=0):
    a=q['yaw']*.95; ny=q['nod']*24; R=R0; S_=lambda lon,r=R: r*sin(cl(lon+a,-pi/2,pi/2)); 
    c.save(); c.translate(*G['C']); c.rotate(G['ha'])
    # chignons derriere
    for s in(-1,1): 
        X,Y=s*112*cos(a)-34*sin(a),-168+8*ny/24+6*s*sin(a); circ(c,X,Y,74); sc(c,HA2 if s*1>0 else HA); c.fill(); c.set_line_width(9); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,HA2 if s<0 else HA3); c.new_sub_path(); c.arc(X+4,Y+2,42,2.6,5.6); c.stroke(); c.new_sub_path(); c.arc(X+8,Y+6,18,2.4,5.2); c.stroke()
    def oreille(s,av):
        X=s*R*cos(a)*1.0; vis=sin(-s*a) # >0 : passe devant
        if (vis>.02)!=av: return
        X+= (-s*10*vis if av else 0); ell(c,X,34+ny*-.4,29,37); sc(c,SKN if s<0 or av else SKN2); c.fill(); ell(c,X+s*2,36+ny*-.4,13,19); sc(c,SKN2 if s<0 or av else SKN3); c.fill()
    oreille(-1,False); oreille(1,False)
    def crn(): c.new_path(); c.move_to(-R,-14); c.curve_to(-R,86,-78,158,0,158); c.curve_to(78,158,R,86,R,-14); c.curve_to(R,-118,84,-166,0,-166); c.curve_to(-84,-166,-R,-118,-R,-14); c.close_path()
    crn(); sc(c,SKN); c.fill_preserve(); c.save(); c.clip(); c.new_path()
    X=S_(1.02); c.move_to(X,-200); c.curve_to(X+10,-60,X+8,60,X-46,200); c.line_to(300,200); c.line_to(300,-200); c.close_path(); sc(c,SKN2); c.fill(); c.restore(); c.new_path()
    # cheveux de devant : la raie et les tempes glissent avec la rotation
    xl,xr,xp=S_(-1.18,R*1.02),S_(1.18,R*1.02),S_(.16,R*.98); hy=ny*.8
    def chv():
        c.new_path(); c.move_to(-R-9,20); c.curve_to(-R-26,-130,-96,-196,0,-196); c.curve_to(96,-196,R+26,-130,R+9,20); c.line_to(xr+4,26)
        c.curve_to(xr-4,-22,xr-14,-58+hy*.5,xr-26,-70+hy*.6); c.curve_to(xp+58,-78+hy,xp+16,-100+hy,xp,-124+hy); c.curve_to(xp-24,-84+hy,xl+70,-66+hy,xl+22,-58+hy*.6); c.curve_to(xl+10,-30,xl+2,-10,xl-4,26); c.close_path()
    chv(); sc(c,HA); c.fill_preserve(); c.save(); c.clip(); c.new_path(); c.move_to(xp,-126+hy); c.curve_to(xp+20,-160,xp+30,-190,xp+24,-220); c.line_to(320,-220); c.line_to(320,60); c.line_to(xr-60,60); c.line_to(xr-20,-60); c.curve_to(xp+58,-70+hy,xp+16,-92+hy,xp,-126+hy); c.close_path(); sc(c,HA2); c.fill(); c.restore(); c.new_path()
    oreille(-1,True); oreille(1,True)
    # visage projete sur la sphere
    ey=26+ny; c.save(); crn(); c.clip(); c.new_path()
    for i,s in enumerate((-1,1)):
        lon=s*.43; X=S_(lon,R*.98); w=max(.35,cos(lon+a)/cos(lon)); w=min(w,1.08); wd=q['wide']; l=max(.0,q['lid'])
        if wd>.02: ell(c,X,ey,33*w*wd,34*wd*max(.12,l)); sc(c,'#ffffff'); c.fill()
        px,py=q['lx']*(8+4*wd),q['ly']*(8+3*wd)
        if l>.22: ell(c,X+px,ey+py,18.5*w*(1-.12*wd),(23-5*wd)*min(1.05,l)); sc(c,EY); c.fill()
        else: line(c,[(X-19*w,ey+4),(X,ey+8),(X+19*w,ey+4)],9,EY)
        br=q['brL' if s<0 else 'brR']; Y=ey-52-14*q['bry']-8*wd; c.save(); c.translate(X+px*.3,Y); c.rotate(s*br*.42); c.move_to(-25*w,5); c.curve_to(-14*w,-9,14*w,-9,25*w,5); c.set_line_width(15); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,HA3); c.stroke(); c.restore()
    X=S_(0,R*1.08); rr(c,X-7,52+ny*1.15,14,32,7); sc(c,SKN2); c.fill()
    for s in(-1,1): X=S_(s*.74,R*.92); ell(c,X,82+ny,20*max(.3,cos(s*.74+a)),12); sc(c,'#ff6a5c',.38); c.fill()
    c.restore(); c.new_path(); X=S_(0,R*1.0)+q['mx']*10; Y=108+ny*1.05; w=30*q['mw']*cos(a*.8); cu=q['mc']*13; o=q['mo']
    def bouche(): c.new_path(); c.move_to(X-w,Y-cu*.8); c.curve_to(X-w*.45,Y+cu*.6-9*o,X+w*.45,Y+cu*.6-9*o,X+w,Y-cu*.8); c.curve_to(X+w*.75,Y+cu+44*o,X-w*.75,Y+cu+44*o,X-w,Y-cu*.8); c.close_path()
    c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(9 if o<.1 else 7); bouche(); sc(c,'#8c2335'); c.fill_preserve(); c.stroke()
    if o>.25: c.save(); bouche(); c.clip(); c.new_path(); ell(c,X,Y+cu+30*o+10,w*.6,16*o+4); sc(c,'#ff6a7c'); c.fill(); rr(c,X-w*.7,Y-cu-8,w*1.4,12+cu*.5+2*o,4); sc(c,'#ffffff',cl(q['mc']*2)); c.fill(); c.restore(); c.new_path()
    c.restore()
def corps(c,q,t,legs=1,arms='LR',derriere=''):
    G=geo(q); H=G['H']
    for b in derriere: bras(c,G,b,q)
    if legs: 
        jambe(c,H,(q['bx'],q['by']),1,0,q['kb']); jambe(c,H,(q['ax'],q['ay']),-1,1,q['ka']); rr(c,H[0]-142,H[1]-60,284,130,64); sc(c,PT); c.fill()
    torse(c,G,q); n=G['pt'](.93); tube(c,[n,(G['N'][0],G['N'][1]-20),(G['N'][0]*.6+G['C'][0]*.4,G['N'][1]*.6+G['C'][1]*.4)],[43,40,40],SKN2); x,y=G['pt'](.965)
    c.save(); c.translate(x,y); c.rotate(q['lean']); c.set_line_width(20); c.set_line_cap(C.LINE_CAP_ROUND); sc(c,SL2); c.move_to(-54,-10); c.curve_to(-38,30,38,30,54,-10); c.stroke(); c.restore()
    if 'x' in arms: return
    tete(c,G,q,t)
    for b in 'RL':
        if b in arms and b not in derriere: bras(c,G,b,q)
def bon(c,x,y,k,q,t,omb=None,**kw):
    if omb: h=1-cl(q['lift']/500); ell(c,x+q['hx']*k*.4,y+4,230*k*(.6+.4*h),32*k*(.6+.4*h)); sc(c,*omb); c.fill()
    c.save(); c.translate(x,y-q['lift']*k); c.rotate(q['rot']); c.scale(k,k); corps(c,q,t,**kw); c.restore()
# mains : ouvert, repos, poing, prise, index
OUV=lambda s:{'sp'+s:1,'cu'+s:0,'th'+s:1}; REP=lambda s:{'sp'+s:.25,'cu'+s:.45,'th'+s:.5}; POI=lambda s:{'sp'+s:0,'cu'+s:.95,'th'+s:.1}
NEU=dict(mc=0,mo=0,mw=.8,brL=0,brR=0,bry=0,wide=0); JOIE=dict(mc=1,mo=.9,mw=1.15,brL=0,brR=0,bry=.5,wide=0); SOU=dict(mc=.7,mo=0,mw=1,brL=0,brR=0,bry=.2,wide=0); WOW=dict(mc=-.1,mo=.75,mw=.55,wide=1,bry=.7,brL=.2,brR=.2); TRI=dict(mc=-.7,mo=0,mw=.7,brL=.7,brR=.7,bry=0,wide=0); DOU=dict(mc=-.15,mo=0,mw=.65,mx=.5,brL=-.45,brR=.3,bry=.1,wide=0)
if __name__=='__main__':
    from PIL import Image
    PO=[dict(NEU,yaw=-.75),dict(NEU,yaw=0),dict(SOU,yaw=.75,nod=-.4,lx=1),dict(JOIE,uL=150,fL=14,uR=150,fR=14,**OUV('L'),**OUV('R'),yaw=.2,lift=120),
        dict(DOU,uL=42,fL=-150,**OUV('L'),uR=40,fR=-104,**POI('R'),yaw=-.5,nod=.5,ly=1,lx=-.6,tilt=-.08,lean=-.06),dict(WOW,hy=60,ax=-90,bx=90,uL=70,fL=70,uR=70,fR=70,**OUV('L'),**OUV('R')),dict(TRI,lean=.12,tilt=.12,yaw=.3,uL=30,fL=-128,uR=30,fR=-120,**POI('L'),**POI('R')),dict(JOIE,uL=60,fL=100,**OUV('L'),lean=.08,tilt=-.12,yaw=-.3)]
    s=C.ImageSurface(C.FORMAT_RGB24,2000,1500); c=C.Context(s); sc(c,'#653ddf'); c.paint()
    for i,p in enumerate(PO): bon(c,250+500*(i%4),700+740*(i//4),.5,dict(BASE,**p),.3,('#2a1280',.5))
    Image.frombuffer('RGB',(2000,1500),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1).save('t.png')
