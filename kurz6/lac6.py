import cv2,numpy as np,json,sys,subprocess,os,re,random,math,time
import cairocffi as C
from math import sin,cos,pi
import bon; from bon import ease,T
from k import P,cl,back,out,sm,circ,ell,rr,sc,text,line,hx,mix,width
cv2.setNumThreads(1)
W,H,FPS=1080,1920,60; LN=json.load(open('lines.json')); ST=[.30]
for i,g in enumerate((.35,.45)): ST.append(ST[-1]+LN[i]['dur']+g)
B=[0,ST[1]-.14,ST[2]-.14,ST[2]+LN[2]['dur']+1.1]; END=B[3]
def at(i,s):
    return next(ST[i]+a for a,b,w in LN[i]['words'] if w.lower().startswith(s))
F32=np.float32
# ------------------------------------------------------------ calques
def lire(f,w=1080):
    a=cv2.imread(f); return cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA if a.shape[1]>w else cv2.INTER_CUBIC)
def prem(o): a=o[...,3:].astype(np.uint16); r=o.copy(); r[...,:3]=(o[...,:3]*a//255); return r
class Fille:
    "une illustration detouree -> visage reconstruit + pieces animables"
    def __init__(s,f,yeux,sourcils,bouche,col,mk=1):
        o=cv2.resize(cv2.imread(f,-1),(1080,1925),interpolation=cv2.INTER_AREA); m=np.zeros(o.shape[:2],np.uint8); s.br=[]
        for (x,y,a,b,_,_,_,_) in yeux: cv2.ellipse(m,(x,y),(a+9,b+10),0,0,360,255,-1)
        for (x0,y0,x1,y1) in sourcils:
            z=o[y0-14:y1+14,x0-14:x1+14].astype(np.int32); oe=np.zeros(o.shape[:2],np.uint8); [cv2.ellipse(oe,(e_[0],e_[1]),(e_[2]+3,e_[3]+4),0,0,360,255,-1) for e_ in yeux]; z[oe[y0-14:y1+14,x0-14:x1+14]>0]=255; sombre=z[...,:3].sum(-1); med=np.percentile(sombre,85); al=np.clip((med*.86-sombre)/(med*.22),0,1); al=cv2.GaussianBlur(al.astype(F32),(0,0),.8)
            n,lab,st,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8)); kmax=1+int(np.argmax(st[1:,4])); al*=cv2.dilate((lab==kmax).astype(np.uint8),np.ones((5,5)))
            c=np.median(z[lab==kmax][:,:3],0); q=np.zeros(z.shape,np.uint8); q[...,:3]=c; q[...,3]=(al*255); s.br.append((prem(q),x0-14,y0-14)); cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2+9,(y1-y0)//2+9),0,0,360,255,-1)
        x0,y0,x1,y1=bouche; cv2.rectangle(m,(x0-8,y0-8),(x1+8,y1+8),255,-1)
        # peau reconstruite : interpolation lisse a basse resolution, puis fondue
        # on ne melange que des pixels de peau (jamais les cheveux ni les yeux)
        B_,G_,R_c=[o[...,n].astype(F32) for n in range(3)]; w=((R_c>205)&(G_>95)&(B_>70)&(o[...,3]>250)&(cv2.dilate(m,np.ones((7,7)))==0)&(G_<R_c*.93)&(B_>G_*.55)).astype(F32); ip=np.zeros(o.shape[:2]+(3,),F32); reste=np.ones(o.shape[:2],F32)
        for sg in(6,14,30,60):
            W_=cv2.GaussianBlur(w,(0,0),sg); v_=cv2.GaussianBlur(o[...,:3].astype(F32)*w[...,None],(0,0),sg)/np.maximum(W_,1e-4)[...,None]; c_=np.clip(W_/.12,0,1)*reste; ip+=v_*c_[...,None]; reste-=c_
        ip=ip+v_*reste[...,None]
        a=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2.2)[...,None]/255.; o[...,:3]=o[...,:3]*(1-a)+ip*a
        s.t=prem(o); s.yeux=yeux; s.bouche=((x0+x1)/2,(y0+y1)/2); s.col=col; s.mk=mk
    def visage(s,q):
        "redessine yeux, paupieres, sourcils et bouche sur la peau"
        buf=s.t.copy(); h,w=buf.shape[:2]; S=C.ImageSurface.create_for_data(buf,C.FORMAT_ARGB32,w,h,w*4); c=C.Context(S); peau=C.ImageSurface.create_for_data(s.t.copy(),C.FORMAT_ARGB32,w,h,w*4); K=s.col
        for i,(x,y,a,b,px,py,pa,pb) in enumerate(s.yeux):
            g=1+.10*q['wide']; a2,b2=a*g,b*g; l=cl(q['lid']*(q.get('lidL',1) if i==0 else q.get('lidR',1))); c.save(); ell(c,x,y,a2,b2); c.clip(); c.new_path()
            G=C.LinearGradient(x-a2,y+b2*.3,x+a2,y-b2*.3); G.add_color_stop_rgba(0,*hx(K['blanc1'])); G.add_color_stop_rgba(1,*hx(K['blanc2'])); c.set_source(G); c.paint()
            X=x+q['lx']*(a2-pa*.98)*.92; Y=y+q['ly']*(b2-pb*.92)*.92; r=1-.10*q['wide']; ell(c,X,Y,pa*r,pb*r); sc(c,K['iris']); c.fill()
            circ(c,X+pa*.12,Y-pb*.40,pa*.26); sc(c,K['reflet']); c.fill()
            # cil epais du haut, comme eux
            c.new_path(); c.save(); c.translate(x,y); c.scale(a2,b2); c.arc(0,0,1.02,pi*.98,pi*2.02); c.curve_to(.80,-.62,-.62,-1.04,-1.02,.02); c.close_path(); c.restore(); sc(c,K['trait']); c.fill()
            if l<.995:   # paupiere = vraie peau du dessin, bord courbe
                yl=y-b2+2*b2*(1-l)*.86; cu=b2*(.42-.95*(1-l)); c.new_path(); c.move_to(x-a2*1.1,y-b2*1.3); c.line_to(x+a2*1.1,y-b2*1.3); c.line_to(x+a2*1.1,yl); c.curve_to(x+a2*.5,yl-cu,x-a2*.5,yl-cu,x-a2*1.1,yl); c.close_path(); c.set_source_surface(peau); c.fill()
                c.new_path(); c.move_to(x-a2*1.1,yl); c.curve_to(x-a2*.5,yl-cu,x+a2*.5,yl-cu,x+a2*1.1,yl); c.set_line_width(10); sc(c,K['trait']); c.stroke()
            jo=q['joue']
            if jo>0: c.new_path(); yb=y+b2-b2*.55*jo; c.move_to(x-a2*1.1,yb+14); c.curve_to(x-a2*.5,yb-16,x+a2*.5,yb-16,x+a2*1.1,yb+14); c.line_to(x+a2,y+b2*1.3); c.line_to(x-a2,y+b2*1.3); c.close_path(); c.set_source_surface(peau); c.fill()
            c.restore(); c.new_path()
        for i,(z,x0,y0) in enumerate(s.br):
            h_,w_=z.shape[:2]; si=C.ImageSurface.create_for_data(z,C.FORMAT_ARGB32,w_,h_,w_*4); c.save(); c.translate(x0+w_/2,y0+h_/2-q['bry']*20-(q['wide']*6)); c.rotate((1 if i==0 else -1)*-.35*q['bri']); c.set_source_surface(si,-w_/2,-h_/2); c.paint(); c.restore()
        X,Y=s.bouche; o=q['mo']; w_=34*q['mw']; cu=q['mc']*12; c.save(); c.translate(X,Y); c.scale(s.mk,s.mk); c.rotate(.12)
        def bo(): c.new_path(); c.move_to(-w_,-cu); c.curve_to(-w_*.45,cu*.7-6*o,w_*.45,cu*.7-6*o,w_,-cu); c.curve_to(w_*.8,cu+58*o,-w_*.8,cu+58*o,-w_,-cu); c.close_path()
        c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(7 if o>.12 else 6.5); bo(); sc(c,K['bouche']); c.fill_preserve(); c.stroke()
        if o>.2: c.save(); bo(); c.clip(); c.new_path(); ell(c,2,cu+36*o+8,w_*.62,19*o+3); sc(c,K['langue']); c.fill(); rr(c,-w_*.62,-cu-6,w_*1.24,11+9*o,5); sc(c,K['blanc2'],cl((o-.45)*4)); c.fill(); c.restore()
        c.restore(); return buf
BASE=dict(lx=0,ly=0,lid=1,wide=0,bry=0,bri=0,mo=0,mw=.6,mc=0,joue=0,tete=0,tx=0,corps=0,bras=0,souf=0)
DEL=dict(lx=-.08,ly=-.08,wide=-.03,bry=-.03,bri=-.03,tete=.05,tx=.02,bras=.03)
def pose(t,keys,cl_=()):
    q=dict(BASE); tr={k:[] for k in q}
    for t0,d,D in keys:
        for k_,v in d.items(): tr[k_].append((t0,v,D))
    for k_,L in tr.items():
        for t0,x,D in L: q[k_]+=(x-q[k_])*ease((t-t0-DEL.get(k_,0))/(D*(.4 if k_ in('lx','ly','wide') else .65 if k_[0]=='m' or k_[:2]=='br' and k_!='bras' else 1)))
    for b in cl_: q['lid']*=1-max(0,1-abs(t-b)/.085)
    return q
GX,GY=np.meshgrid(np.arange(0,W,4,F32),np.arange(0,H,4,F32))
def tourne(X,Y,px,py,a,w): c,s=cos(a),sin(a); dx,dy=X-px,Y-py; return X+w*(c*dx+s*dy+px-X),Y+w*(-s*dx+c*dy+py-Y)
S_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def pose_calque(tex,X,Y): return cv2.remap(tex,cv2.resize(X.astype(F32),(W,H)),cv2.resize(Y.astype(F32),(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def over(dst,src,gain=None):
    s=src[...,:3]
    if gain is not None: s=cv2.multiply(s,gain,dtype=cv2.CV_8U) if isinstance(gain,np.ndarray) else cv2.multiply(s,tuple(gain)+(0,),dtype=cv2.CV_8U)
    ia=cv2.merge([255-src[...,3]]*3); return cv2.add(cv2.multiply(dst,ia,scale=1/255.),s)
def over4(d,s): ia=cv2.merge([255-s[...,3]]*4); return cv2.add(cv2.multiply(d,ia,scale=1/255.),s)
def halo(shape,L):
    "lumieres additives, calculees petit puis agrandies"
    z=np.zeros((H//8,W//8,3),F32); yy,xx=np.mgrid[0:H//8,0:W//8].astype(F32)*8
    for x,y,rx,ry,col,a in L:
        if a>0: d=((xx-x)/rx)**2+((yy-y)/ry)**2; e=np.exp(-d*2.2)*a; z+=e[...,None]*np.array(col[::-1],F32)
    return cv2.resize(np.clip(z,0,255),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8)
def cam(z,fx,fy,dx=0,dy=0,prof=1):
    "ecran -> plan ; prof<1 = plus loin"
    k=1+(z-1)*prof; return (GX-W/2)/k+fx*1.+dx*prof, (GY-H/2)/k+fy+dy*prof
class Dessin:
    def __init__(s,im): s.b=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA); s.S=C.ImageSurface.create_for_data(s.b,C.FORMAT_ARGB32,W,H,W*4); s.c=C.Context(s.S)
    def fin(s): s.S.flush(); return s.b[...,:3]
def grain(c,x,y,r,a,col='#fff7b0',h='#ffe95c'):
    if a<=0: return
    g=C.RadialGradient(x,y,0,x,y,r*4.2); g.add_color_stop_rgba(0,*hx(h,.75*a)); g.add_color_stop_rgba(.35,*hx(h,.22*a)); g.add_color_stop_rgba(1,*hx(h,0)); c.set_source(g); circ(c,x,y,r*4.2); c.fill(); circ(c,x,y,r); sc(c,col,a); c.fill()
def etoile(c,x,y,r,a,col='#ffffff'):
    sc(c,col,a); c.move_to(x,y-r); [c.curve_to(x,y,x,y,*p) for p in((x+r,y),(x,y+r),(x-r,y),(x,y-r))]; c.fill()
# ------------------------------------------------------------ plan A : elle eteint, regarde sa main
DEC=lire('decor2.jpg'); hs=cv2.cvtColor(DEC,cv2.COLOR_BGR2HSV); q_=((hs[...,0]>70)&(hs[...,0]<98)&(hs[...,1]>90)).astype(np.uint8); q_[:1150]=0
q_=cv2.morphologyEx(q_,cv2.MORPH_CLOSE,np.ones((31,31))); n_,lab,st_,_=cv2.connectedComponentsWithStats(q_); q_=(lab==1+int(np.argmax(st_[1:,4]))).astype(np.uint8)
for x in range(0,1080): 
    y=np.flatnonzero(q_[:,x]); 
    if len(y): q_[y[0]:,x]=1
COU=np.dstack([DEC,cv2.GaussianBlur(q_*255,(0,0),1.3)]); COU=prem(COU); DECf=cv2.GaussianBlur(DEC,(0,0),1.6)
PEAU=dict(blanc1='#ffeccb',blanc2='#fff2d6',iris='#0c0d50',iris2='#0c0d50',reflet='#fff6e4',ombre='#c86a5a',trait='#10104e',bouche='#8f1f45',langue='#f0566a')
FA=Fille('y1a.png',[(608,1168,69,74,635,1182,36,53),(832,1206,55,69,848,1207,30,58)],[(558,1043,675,1097),(820,1073,900,1137)],(664,1310,698,1327),dict(PEAU),.62)
FB=Fille('y1b.png',[(495,841,62,64,512,862,33,42),(698,861,48,60,699,880,28,39)],[(452,731,558,775),(686,741,758,787)],(500,938,634,1038),dict(PEAU,bouche='#6b1a2f'),1.42)
def coupe(F,mach):
    "tete = tout ce qui est au-dessus de la machoire ; derriere elle, cou et t-shirt sont prolonges"
    hw=F.t.shape[:2]; m=np.zeros(hw,np.uint8); cv2.fillPoly(m,[np.array(mach)],255); m=cv2.GaussianBlur(m,(0,0),1.1); F.tete=m.astype(F32)/255; b=F.t.copy(); bas_=np.array([np.flatnonzero(m[:,x]>8).max() if (m[:,x]>8).any() else -1 for x in range(hw[1])])
    ok=np.zeros(hw[1],bool); 
    for x in range(hw[1]):
        y=bas_[x]
        if y<0 or y+9>=hw[0]: continue
        b[:y+7,x]=0 if x>F.lim else b[:y+7,x]
        if F.t[y+9,x,3]>245: ok[x]=1; b[max(0,y-95):y+9,x]=F.t[y+9,x]
    m2=cv2.GaussianBlur(b,(0,0),2.0); z=(m>60)[...,None]; F.corps=np.where(z&(b[...,3:]>0),m2,np.where((m>250)[...,None]&(b[...,3:]==0),0,b)).astype(np.uint8); return F
J=lambda P:[(x,y+345) for x,y in P]
FA.lim=0; FB.lim=0
coupe(FA,[(266,600),(1070,600),(1070,1150)]+J([(935,800),(908,850),(897,935),(872,1000),(822,1052),(762,1079),(702,1090),(640,1091),(580,1083),(520,1067),(474,1048),(422,1019),(376,966),(349,904),(346,838),(300,825),(266,790)]))
coupe(FB,[(60,330),(860,330),(870,980)]+J([(757,600),(750,642),(727,688),(682,727),(622,751),(560,759),(500,757),(440,743),(388,718),(344,690),(318,688),(240,640),(60,560)]))
# bras leve du plan A : disque du coude garde sur le corps
PV=(207,1488); pa=np.zeros(FA.t.shape[:2],np.uint8); cv2.fillPoly(pa,[np.array(J([(20,740),(262,740),(268,880),(300,885),(300,950),(262,975),(262,1040),(292,1078),(306,1130),(300,1200),(270,1262),(215,1268),(20,1200)]))],255)
jaune=(FA.t[...,0].astype(int)<FA.t[...,1].astype(int)*.42)&(FA.t[...,3]>200); pa[cv2.morphologyEx(jaune.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0]=0; pa=cv2.GaussianBlur(pa,(0,0),1.1).astype(F32)/255
BRAS=(FA.t*pa[...,None]).astype(np.uint8); di=np.zeros(pa.shape,np.uint8); cv2.circle(di,PV,112,255,-1); cv2.rectangle(di,(PV[0],PV[1]-70),(330,PV[1]+125),255,-1); di=cv2.GaussianBlur(di,(0,0),1.5).astype(F32)/255; FA.corps=(FA.corps*(1-pa*(1-di))[...,None]).astype(np.uint8)
def tete(F,q,X,Y,piv,to,pv):
    buf=(F.visage(q)*F.tete[...,None]).astype(np.uint8); Xh,Yh=tourne(X,Y,*piv,q['tete'],1.); Xh=Xh-q['tx']; bx,by,r=to; d=np.hypot(Xh-bx,Yh-by)/r; Xh,Yh=tourne(Xh,Yh,bx,by+r*.7,pv,1-S_((d-.55)/.6)); return pose_calque(buf,Xh,Yh)
def plan_A(t):
    lu=at(0,'lumière'); re=at(0,'regarde'); ma=at(0,'main'); vo=at(0,'vois'); ri=at(0,'rien'); cl_=lu+.12; on=1-ease((t-cl_)/.07); nu=.55+.45*ease((t-cl_-.15)/1.3); 
    z=1.0+.022*t+.05*ease((t-re)/1.1); X,Y=cam(z,540,960,22*ease((t-re)/1.2),-12*t)
    # decor
    im=cv2.remap(DECf,cv2.resize(((cam(z,540,960,22*ease((t-re)/1.2),-12*t,.55)[0]+118)/1.16).astype(F32),(W,H)),cv2.resize(((cam(z,540,960,0,-12*t,.55)[1]-70)/1.16).astype(F32),(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    chaud=(1.15,1.9,2.6); froid=(1.25*nu,1.12*nu,1.12*nu); g=[a*on+b*(1-on) for a,b in zip(chaud,froid)]; im=cv2.multiply(im,tuple(g)+(0,),dtype=cv2.CV_8U)
    if on>0: im=cv2.add(im,halo(0,[(975,1230,560,560,(255,165,60),.70*on),(975,1190,190,200,(255,220,140),.75*on)]))
    # elle
    q=pose(t,[(-1,dict(lx=.75,ly=.25,mc=.5,mw=.7,tete=.03,bras=-2.45),.1),(.30,dict(tete=.075,ly=.35),.45),(cl_+.02,dict(wide=.6,bry=.5,mc=0,mw=.45,mo=.12,tete=.02),.3),(cl_+.30,dict(lx=-.3,wide=.15,bry=.1,mo=0),.5),
        (re-.12,dict(bras=.06,tete=-.055,corps=-.012),.78),(re+.05,dict(lx=-.95,ly=.25,wide=.35,bry=.25),.45),(ma+.10,dict(lid=.60,bri=.75,bry=-.25,wide=0,joue=.18,mw=.5,mc=-.3,tete=-.095,tx=-12),.5),(vo-.02,dict(bras=-.10),.5),(ri-.22,dict(lid=1,joue=0,bri=-.65,bry=.55,lx=.30,ly=.05,mc=-.8,mw=.62,tete=.055,tx=6,bras=-.20,corps=.012),.5)],(cl_+.06,2.05,3.62))
    v=sin(t*1.9); q['tete']+=.010*sin(t*1.3+.6); q['bras']+=.018*sin(t*1.7)
    k=.93; Xg=(X+4)/k; Yg=(Y+98)/k; Yg=Yg+5*v*S_((1850-Yg)/400); Xb,Yb=tourne(Xg,Yg,560,1950,q['corps'],1.)
    pv=.05*sin(t*2.3)+2.2*(pose(t-.10,[(re-.12,dict(tete=-.055),.78),(ri-.22,dict(tete=.055),.5)])['tete']-pose(t,[(re-.12,dict(tete=-.055),.78),(ri-.22,dict(tete=.055),.5)])['tete'])
    gn=(1.12*nu,.88*nu,.93*nu); g=[a*on+b*(1-on) for a,b in zip((.82,.98,1.02),gn)]
    im=over(im,pose_calque(FA.corps,Xb,Yb),g); im=over(im,tete(FA,q,Xb,Yb,(580,1450),(675,700,85),pv),g); im=over(im,pose_calque(BRAS,*tourne(Xb,Yb,*PV,q['bras'],1.)),g)
    cx=cv2.resize(((X+118)/1.16).astype(F32),(W,H)); cy=cv2.resize(((Y-70)/1.16+3*v).astype(F32),(W,H)); g2=[a*on+b*(1-on) for a,b in zip((.75,.98,1.15),(1.05*nu,.86*nu,.86*nu))]; im=over(im,cv2.remap(COU,cx,cy,cv2.INTER_LINEAR),g2)
    # rayon de lune + poussiere
    if on<1: im=cv2.add(im,halo(0,[(700,620,520,300,(70,90,210),.14*nu*(1-on)),(300,900,420,420,(40,60,150),.22*nu*(1-on))]))
    D=Dessin(im); c=D.c
    for i in range(26): R=random.Random(i); x=(R.uniform(0,1100)+18*sin(t*.7+i)); y=(R.uniform(200,1400)+14*t*(1+R.random()))%1500; grain(c,x,y,2+R.random()*2.4,(.25+.35*sin(t*1.5+i)**2)*(1 if on<.5 else .7),'#dfe6ff' if on<.5 else '#ffe9b0','#9fb4ff' if on<.5 else '#ffc75c')
    kt=1-ease((t-2.0)/.3)
    if kt>.01:
        with T(c,540,190,kt*(1+.012*sin(t*5)),-.03): [(text(c,x,0,j*106,106,'#fdff8a','#a600c3',34)) for j,x in enumerate(('Ton corps brille','dans le noir !'))]; [text(c,x,0,j*106,106,'#fdff8a') for j,x in enumerate(('Ton corps brille','dans le noir !'))]
    return D.fin()
# ------------------------------------------------------------ plan B : elle s'allume
YB,XB=np.mgrid[0:H//4,0:W//4].astype(F32)*4
FONDB=cv2.GaussianBlur(cv2.resize(DEC,(1080,1925)),(0,0),9)
def plan_B(t):
    pq=at(1,'ce'); br=at(1,'brille'); t0=br-.42; u=t-B[1]; g=ease((t-t0)/1.1); pop=ease((t-br)/.28)
    z=1.12+.02*u+.05*ease((t-t0+.6)/.6)-.19*ease((t-br+.05)/.7); X,Y=cam(z,540,960,0,0)
    Xf,Yf=cam(1.35+.05*u,560,700,0,0); im=cv2.remap(FONDB,cv2.resize(Xf,(W,H)),cv2.resize(Yf,(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); im=cv2.multiply(im,(1.05,.85,.9,0),dtype=cv2.CV_8U)
    pu=1+.05*sin(t*5); im=cv2.add(im,halo(0,[(540,1250,900*pu,1000*pu,(190,150,40),.62*g),(540,800,620,700,(150,60,150),.35*g)]))
    q=pose(t,[(-9,dict(lx=.5,mw=.5,mc=-.3,bri=-.5,bry=.2,tete=.05),.1),(B[1]+.25,dict(lx=-.7,ly=.1,tete=-.05),.55),(pq+.25,dict(lx=.75,ly=.15,tete=.045),.55),(t0-.02,dict(lx=-.35,ly=.95,wide=.8,bri=0,bry=.8,mo=.35,mw=.5,mc=0,tete=-.045,tx=-6),.35),(br-.05,dict(ly=.75,lx=.7,tete=.03),.35),(br+.22,dict(lx=.1,ly=-.05,wide=.35,bry=.9,mo=1,mw=1.05,mc=.9,joue=.28,tete=-.055,tx=0,corps=-.01),.4)],(B[1]+.32,pq+.30,br+.75))
    q['tete']+=.012*sin(t*1.5); v=sin(t*2.0+1); m_=ease((t-br)/.35)
    Xg,Yg=X+18,Y-110; Yg=Yg+5*v*S_((1850-Yg)/500); sa=26*sin(pi*P(t,br-.02,br+.42)); Yg=Yg+sa*S_((1900-Yg)/700); Xg,Yg=tourne(Xg,Yg,480,1950,q['corps'],1.); Xm,Ym=Xg,Yg
    for (cx,cy,wx,wy,s,ry) in((512,1390,440,1545,1,170),(915,1290,860,1440,-1,190)):
        d=np.hypot((Xm-cx)/185,(Ym-cy)/ry); w=(1-S_((d-.62)/.55)); a=s*(.05*sin(t*2.4+(s>0))+.16*m_*sin((t-br)*9)*np.exp(-max(0,t-br)*1.4)-.05*m_); Xm,Ym=tourne(Xm,Ym,wx,wy,a,w)
    pv=.05*sin(t*2.3)+.30*sin((t-br)*11)*np.exp(-max(0,t-br)*3.5)*(t>br)
    dessous=pose_calque(FB.corps,Xm,Ym); A=over4(dessous,tete(FB,q,Xg,Yg,(500,1130),(335,440,95),pv))
    # la lumiere part des mains et gagne tout le corps
    m1,m2=((492-540)*z+540,(1510-960)*z+960),((900-540)*z+540,(1405-960)*z+960)
    d=np.minimum(np.hypot(XB-m1[0],YB-m1[1]),np.hypot(XB-m2[0],YB-m2[1])); fr=-120+1700*P(t,t0,t0+.85)**1.6; L=S_((fr-d)/420+.0)*(1+.05*sin(t*5)); L=np.maximum(L,0)
    gm=np.dstack([.92*(1-L)+L,.52*(1-L)+L,.60*(1-L)+L]).astype(F32); im=over(im,A,cv2.resize(gm,(W,H)))
    im=cv2.add(im,halo(0,[(m1[0],m1[1],260*pu,280*pu,(255,235,90),.55*g),(m2[0],m2[1],260*pu,280*pu,(255,235,90),.55*g),(540,800,520,520,(255,190,80),.16*g)]))
    if br-.1<t<br+.5: im=cv2.add(im,halo(0,[(540,1300,1300,1400,(255,240,150),0.38*(1-P(t,br+.02,br+.45))**2*ease((t-br+.1)/.14))]))
    D=Dessin(im); c=D.c
    for i in range(60):
        R=random.Random(i+5); t1=t0+.1+R.random()*2.2; a=t-t1
        if a<0: continue
        hx_,hy_=(m1,m2)[i%2]; T_=1.5+R.random(); f_=(a/T_)%1; x=hx_+R.uniform(-100,100)+R.uniform(-160,160)*f_+22*sin(t*2+i); y=hy_-60-760*f_*(.6+.6*R.random()); grain(c,x,y,3.5+5*R.random(),min(1,f_*7)*(1-f_)*1.1)
    if t>br:
        for i in range(18):
            a=2*pi*i/18+.1; p=P(t,br,br+.55); r1=330+620*out(p); r0=r1-150*(1-p); 
            if p<1: line(c,[(540+cos(a)*r0,1200+sin(a)*r0*1.15),(540+cos(a)*r1,1200+sin(a)*r1*1.15)],11*(1-p)+.5,'#fff7b0',.9)
    return D.fin()
# ------------------------------------------------------------ plan C : la main geante
SCN=cv2.imread('lac7.jpg'); KC=SCN.shape[1]/1080.; MC=cv2.resize(SCN,(270,481)); lum=MC.max(-1).astype(F32); hm=(MC[...,1].astype(F32)-MC[...,0]*.9-40)/70; hm[322:]=0; HM=cv2.resize(cv2.GaussianBlur(np.clip(hm,0,1),(0,0),2),(1080,1925))
gl=np.ones((481,270),F32); cv2.rectangle(gl,(110,412),(160,450),0,-1); cv2.rectangle(gl,(70,412),(200,481),0,-1); gl[:326]=0; EAU=cv2.GaussianBlur(gl,(0,0),3)
def plan_C(t):
    u=t-B[2]; vr=at(2,'vraie'); so=at(2,'sort'); pe=at(2,'peau'); e=ease((u+.12)/2.3); z=1.95-.93*e+.045*ease((t-so)/2.0); fy=1440-508*e; X,Y=cam(z,540+(1-e)*10,fy)
    X=X.copy(); Y=Y.copy(); h_=np.clip((1280-Y)/1080,0,1.05); sw=15*sin(t*1.25)*h_**1.5; X-=sw; f=S_((720-Y)/300)*(np.abs(X-500)<470); X-=f*8*np.sin(t*1.7+X*.011); Y-=f*6*np.sin(t*1.45+X*.013+1)
    Y-=S_((1270-Y)/250)*S_((Y-300)/300)*4*sin(t*1.25+.8)
    ea=cv2.remap(EAU,X/4,Y/4,cv2.INTER_LINEAR); de=np.clip((Y-1300)/550,0,1); X+=ea*(3+9*de)*np.sin(Y*(.16-.08*de)+t*5.0); Y+=ea*(2+4*de)*np.sin(X*.02+t*3.1)
    im=cv2.remap(SCN,cv2.resize((X*KC).astype(F32),(W,H)),cv2.resize((Y*KC).astype(F32),(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    pu=.5+.5*sin(t*2.6); fl=1.5*np.exp(-max(0,t-so-.2)*2.2)*ease((t-so+.05)/.3); m=cv2.remap(HM,cv2.resize(X,(270,480)),cv2.resize(Y,(270,480)),cv2.INTER_LINEAR); m=cv2.GaussianBlur(m,(0,0),7); a=.02+.05*pu+.16*fl; add=np.dstack([m*60*a,m*150*a,m*150*a]).clip(0,255).astype(np.uint8); im=cv2.add(im,cv2.resize(add,(W,H),interpolation=cv2.INTER_CUBIC))
    s=lambda x,y:((x-540-(1-e)*10)*z+540,(y-fy)*z+960)
    # rayons tournants depuis la base de la main
    r_=np.zeros((H//8,W//8),F32); ox,oy=s(550,1150); yy,xx=np.mgrid[0:H//8,0:W//8].astype(F32)*8; an=np.arctan2(yy-oy,xx-ox); di=np.hypot(xx-ox,yy-oy); r_=np.clip(np.sin(an*13+t*.35)*.6+np.sin(an*7-t*.25)*.6-.15,0,1)*np.exp(-di/(780*z**.5))*(yy<oy)*(.22+.10*pu+.25*fl)*(1-.85*cv2.resize(m,(W//8,H//8))); im=cv2.add(im,cv2.resize((np.dstack([r_*60,r_*200,r_*230])).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC))
    D=Dessin(im); c=D.c
    for i in range(46): 
        R=random.Random(i+9); x,y=s(R.uniform(-60,1140),R.uniform(-60,760)); 
        if y<s(0,200)[1] or not(130<(x-540)/z+540<1010): etoile(c,x,y,(5+9*R.random())*(.5+.5*sin(t*2+i)**2),.75*(.35+.65*sin(t*1.3+i*2)**2),'#cfd6ff')
    n=26+int(70*ease((t-so+.15)/.5))
    for i in range(n):
        R=random.Random(i+31); T_=2.0+1.4*R.random(); f_=((t+R.random()*9)/T_)%1; yy0=R.uniform(330,1230); xx0=540+R.uniform(-1,1)*(330 if yy0<900 else 190)+15*sin(t*1.25)*((1280-yy0)/1080)**1.5; dx=(xx0-540)*.9*f_; x,y=s(xx0+dx+16*sin(t*1.8+i),yy0-430*f_**1.2); grain(c,x,y,(3+4.6*R.random())*z**.6,min(1,f_*6)*(1-f_)**.8,'#fffde0','#ffd21a')
    k=back(P(t,vr-.06,vr+.28),1.4)*(1-ease((t-pe-.9)/.2)) if t>vr-.06 else 0
    if k>.01:
        with T(c,540,135,k): w=width(c,'vraie lumière',78)+76; rr(c,-w/2,-70,w,140,10); sc(c,'#d4128a'); c.fill(); text(c,'vraie lumière',0,-2,78)
    return D.fin()
PL=[plan_A,plan_B,plan_C]
SUB=[]
import importlib.util
def soustitres():
    for i in range(3):
        ws=LN[i]['words']; tx=re.sub(r' ([!?:])','\u00a0\\1',LN[i]['text']).split(' '); tot=sum(len(w)+1 for w in tx); wt=sum(len(w[2])+1 for w in ws); X=[0];Y=[ws[0][0]];cc=0
        for a,b,w in ws: X.append((cc+.01)/wt);Y.append(a);cc+=len(w)+1;X.append((cc-.01)/wt);Y.append(b)
        p=0;cur=[]
        for j,w in enumerate(tx):
            cur.append((ST[i]+float(np.interp(p/tot,X,Y)),w)); p+=len(w)+1; L=len(' '.join(x[1] for x in cur)); nx=len(tx[j+1]) if j+1<len(tx) else 99
            if w[-1] in ',.!?' or (len(w)>3 and L>=11) or L+nx>19: SUB.append([cur[0][0],0,' '.join(x[1] for x in cur)]); cur=[]
        SUB[-1][1]=ST[i]+LN[i]['dur']+.12
    for a,b in zip(SUB,SUB[1:]): a[1]=min(a[1] or 1e9,b[0])
soustitres()
def frame(t):
    i=max(j for j in range(3) if t>=B[j]); im=PL[i](t); D=Dessin(im); c=D.c
    # iris colore, comme dans les references
    a,b=B[2]-.20,B[2]+.30
    if a<t<b:
        q=(t-a)/(b-a); r=1500*max(0,(q-.30)/.70)**2.2; R_=1500*cl(q/.62)**2.0
        if t<B[2]: base=im; new=PL[2](B[2]+.001) if r>1 else None
        else: base=PL[1](B[2]-.001); new=im
        D=Dessin(base); c=D.c; circ(c,540,1130,R_); sc(c,'#7a2cf0'); c.fill(); circ(c,540,1130,R_*.86); sc(c,'#ffd21a'); c.fill()
        if new is not None and r>1:
            n=cv2.cvtColor(new,cv2.COLOR_BGR2BGRA); S=C.ImageSurface.create_for_data(n,C.FORMAT_RGB24,W,H,W*4); c.save(); circ(c,540,1130,r); c.clip(); c.set_source_surface(S); c.paint(); c.restore(); c.new_path()
    for x,y,s in SUB:
        if x<=t<y:
            with T(c,540,(1590 if t<B[1] else 1660) if t<B[2] else 1010,.9+.1*back(P(t,x,x+.13))): text(c,s,0,0,62,'#ffffff','#000000',10,700)
    f=P(t,END-.30,END)
    if f>0: c.rectangle(0,0,W,H); sc(c,'#05031c',f); c.fill()
    return D.fin()
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        ts=[float(x) for x in sys.argv[4:]]; n=int(sys.argv[3]); z=time.time(); I=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in ts]; print((time.time()-z)/len(ts),[round(x,2) for x in B]); I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
    else:
        a,b,f=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 17 -preset veryfast -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv tmp_{f}'.split(),stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(np.ascontiguousarray(frame(min(n/FPS,END-.001))).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+f,f)
