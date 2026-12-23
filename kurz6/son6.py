import numpy as np,wave,subprocess
from film6 import *
sr=48000; N=int(END*sr); v=np.zeros(N); f=np.zeros(N); R=np.random.default_rng(1); tt=lambda d:np.arange(int(d*sr))/sr
for i in range(9):
    x=np.frombuffer(subprocess.check_output(f'ffmpeg -v error -i L{i}.wav -ar 48000 -ac 1 -f s16le -',shell=True),np.int16)/32768; a=int(ST[i]*sr); v[a:a+len(x)]+=x[:N-a]/np.sqrt((x**2).mean())*.12
def add(t,x,g):
    a=int(max(0,t)*sr); x=x[:max(0,N-a)]; f[a:a+len(x)]+=x*g
def bruit(d,f0,f1,w=.5):
    n=int(d*sr); X=np.fft.rfft(R.normal(size=n)); fr=np.fft.rfftfreq(n,1/sr); o=np.zeros(n); s=np.linspace(0,1,n)
    for k in range(10): fc=f0*(f1/f0)**(k/9); o+=np.fft.irfft(X*np.exp(-((np.log2(fr+1)-np.log2(fc))/w)**2),n)*np.exp(-((s-.05-k/9*.8)/.13)**2)
    return o/np.abs(o).max()*np.minimum(1,np.minimum(s,1-s)*20)
pop_=lambda p=1:(lambda t:np.sin(2*pi*p*(420*t+1500*t*t))*np.exp(-t*34)*np.minimum(1,t*600))(tt(.12))
thud=lambda:(lambda t:np.sin(2*pi*(150*t-130*t*t))*np.exp(-t*13)+.25*R.normal(size=len(t))*np.exp(-t*60))(tt(.35))
boing=lambda:(lambda t:np.sin(2*pi*(180*t+18*np.sin(2*pi*9*t)*np.exp(-t*4)/9+90*t*t))*np.exp(-t*5)*np.minimum(1,t*300))(tt(.6))
tick=lambda p=1:(lambda t:np.sin(2*pi*1900*p*t)*np.exp(-t*90))(tt(.05))
spark=lambda:sum(np.pad((lambda t:np.sin(2*pi*q*t)*np.exp(-t*12))(tt(.35)),(int(i*.05*sr),int((4-i)*.05*sr))) for i,q in enumerate((1200,1600,2100,2700,3300)))/3
alarme=lambda d:(lambda t:np.sign(np.sin(2*pi*(620+160*(np.sin(2*pi*2.2*t)>0))*t))*.5*np.minimum(1,np.minimum(t*30,(d-t)*8)))(tt(d))
hum=lambda d,q=90:(lambda t:(np.sin(2*pi*q*t)+.5*np.sin(2*pi*q*2.01*t))*np.minimum(1,np.minimum(t*4,(d-t)*4))*.5)(tt(d))

clic=lambda:(lambda t:(np.sin(2*pi*1400*t)*np.exp(-t*140)+.6*R.normal(size=len(t))*np.exp(-t*220)))(tt(.08))
pas=lambda:(lambda t:np.sin(2*pi*(110*t-70*t*t))*np.exp(-t*28)+.12*R.normal(size=len(t))*np.exp(-t*70))(tt(.16))

def cloche(q=880,d=1.1): t=tt(d); return (np.sin(2*pi*q*t)+.5*np.sin(2*pi*q*2.76*t)*np.exp(-t*5)+.25*np.sin(2*pi*q*5.4*t)*np.exp(-t*9))*np.exp(-t*4.2)*np.minimum(1,t*400)
def nappe(d,qs,g=1): t=tt(d); e=np.minimum(1,np.minimum(t/1.2,(d-t)/1.0)).clip(0); return sum(np.sin(2*pi*q*t+.6*np.sin(2*pi*.21*t+k)) for k,q in enumerate(qs))/len(qs)*e*g
def air(d,f0,f1,g=1): return bruit(d,f0,f1,.8)*g
# ambiances douces (vent, piece, labo), jamais de musique
add(0,air(B[2],260,320,.05),1); add(B[2],air(B[3]-B[2],420,300,.10),1); add(B[4],hum(B[5]-B[4],58),.07); add(B[5],hum(B[6]-B[5],140),.04); add(B[7],air(B[8]-B[7],900,1400,.05),1); add(B[8],air(END-B[8],260,320,.05),1)
add(.18,bruit(.5,260,1000),.10); add(cl0-.04,clic(),.65); add(cl0,thud(),.22); add(re0-.02,bruit(.6,260,1000),.12); add(ma0+.2,pop_(.8),.14); add(vo0-.16,bruit(.16,900,2600),.14); add(ri0-.12,bruit(.35,260,900),.10)
add(t1-.1,bruit(1.0,350,3800,.35),.17); add(br1-.02,thud(),.35); add(br1,spark(),.34); add(br1+.02,cloche(988),.10); add(t1,hum(1.6,220),.05)
add(B[2]-.2,bruit(.5,400,3000),.2); add(B[2]+.05,bruit(2.2,1500,300,.5),.10); add(vr2-.05,pop_(1.2),.3); add(so2-.1,bruit(1.5,500,3600,.35),.12); add(so2,spark(),.22); add(so2+.1,cloche(784),.08)
add(B[3]+.02,pop_(1.5),.16); add(B[3]+.1,cloche(1318,.8),.05); add(mi3-.15,pop_(.9),.28); add(mi3,(lambda t:np.sin(2*pi*(300*t+480*t*t))*np.exp(-t*1.5)*np.minimum(1,(.6-t)*9).clip(0))(tt(.6)),.12); add(mi3+.30,pop_(1.4),.28)
add(B[4]-.2,bruit(.5,300,2600),.18); k0=None
for i in range(int((TW)*240)):
    q=B[4]-.15+i/240; p=int((dist4(q)/(345*K4))*2+.9)
    if k0 is not None and p!=k0 and q>B[4]+.05: add(q,pas(),.30)
    k0=p
add(no4-.05,clic(),.65); add(no4-.02,thud(),.42); add(ca4-.55,bruit(.8,140,420),.22); add(ca4+.2,thud(),.26); add(rf4-.02,pop_(1.1),.24); add(rf4,bruit(1.5,3400,900,.6),.16); [add(rf4+.15+i*.085,tick(.9+.05*(i%5)),.09) for i in range(12)]; add(de4+.42,bruit(.18,900,2600),.12)
add(B[5]+.02,tick(.8),.3); add(vi5-.35,bruit(.6,300,2200),.15); add(vi5-.1,pop_(1.2),.3); add(br5,spark(),.14)
add(B[6]+.05,pop_(.8),.14); add(ce6-.34,pop_(1.1),.3); add(ce6-.12,pop_(1.3),.18); add(t6-.26,bruit(.55,300,3000),.22)
E_=en6; mo=at(6,'molécules'); p_=at(6,'percutent'); add(E_-.1,spark(),.2); add(E_,hum(1.3,180),.05); [add(mo-.7+i*.07,pop_(.9+.08*i),.13) for i in range(9)]; [add(at(6,'très')+i*.12,tick(.5+.1*(i%4)),.10) for i in range(7)]
add(p_-.5,bruit(.5,300,2400),.18); add(p_,thud(),.55); add(p_+.1,spark(),.3); add(at(6,'grain')-.1,pop_(1.4),.26); add(at(6,'grain'),cloche(1175),.09); add(at(6,'parfois')-.2,bruit(.8,500,3600,.35),.12)
add(B[7]-.2,bruit(.5,300,2400),.2); [add(B[7]+.25+i*.13,tick(.7),.12) for i in range(max(1,int((fo7-B[7]-.35)/.13)))]; add(fo7-.05,bruit(.35,400,2200),.16); add(fo7-.02,boing(),.28); add(fo7+TJ,pas(),.55); add(fi7-.1,pop_(1.2),.26)
add(B[8]-.18,bruit(.5,300,2400),.18); add(et8-.05,bruit(.45,260,1000),.10); add(cl8-.04,clic(),.65); add(cl8,thud(),.22); add(cl8+.3,bruit(1.3,400,3400,.35),.10); add(cl8+.7,spark(),.16); add(ja8,cloche(988),.07); add(K8,bruit(.4,260,900),.10); add(K8+.1,cloche(1318),.07)
m=v+f*.42; m[-int(.25*sr):]*=np.linspace(1,0,int(.25*sr))
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(m/np.abs(m).max()*.95,-1,1)*32767).astype(np.int16).tobytes()); w.close()
