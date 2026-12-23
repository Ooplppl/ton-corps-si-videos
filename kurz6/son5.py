import numpy as np,wave,subprocess
from film import *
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
c0=at(0,'lumière')+.12; add(c0,clic(),.6); add(c0+.02,hum(1.2,55),.06); add(at(0,'regarde'),bruit(.45,260,900),.10); add(at(0,'rien'),pop_(.7),.2)
b1=at(1,'brille'); add(b1-.25,bruit(1.0,400,3800,.35),.14); add(b1,spark(),.30); add(b1,hum(1.4,220),.05)
add(B[2]-.2,bruit(.55,400,3000),.18); add(at(2,'image')-.4,pop_(1),.28); add(at(2,'image'),bruit(.18,900,3200),.22); add(at(2,'vraie'),pop_(1.3),.3); [add(at(2,'sort')-.3+i*.13,pop_(1.3+.09*i),.13) for i in range(11)]
add(.35+B[3],pop_(1.4),.2); add(at(3,'mille')-.1,pop_(.9),.3); add(at(3,'mille'),(lambda t:np.sin(2*pi*(300*t+420*t*t))*np.exp(-t*1.5)*np.minimum(1,(.7-t)*9))(tt(.7)),.13); add(at(3,'mille')+.45,pop_(1.4),.28)
[add(B[4]+.12+i*.41,pas(),.32) for i in range(3)]; add(at(4,'noir')-.03,clic(),.6); add(at(4,'noir'),thud(),.4); add(at(4,'caméra')-.5,hum(.8,100),.15); add(at(4,'caméra')+.2,thud(),.25); add(at(4,'refroidie'),bruit(1.7,3000,900,.6),.10); add(at(4,'moins')+.35,tick(1.2),.3)
add(B[5]+.05,tick(.8),.3); add(B[5]+.1,hum(B[6]-B[5]-.2,140),.05); add(at(5,"c'est")-.1,bruit(.6,300,2200),.16); add(at(5,'visage')-.1,pop_(1.2),.3)
E_=at(6,"l'énergie"); add(B[6]-.2,bruit(.55,300,2800),.2); add(at(6,'cellules')-.2,pop_(1),.25); add(E_-.1,spark(),.22); add(E_,hum(1.5,180),.05); [add(at(6,'molécules')-.7+i*.07,pop_(.9+.08*i),.14) for i in range(9)]; [add(at(6,'très')+i*.13,tick(.5+.1*(i%4)),.10) for i in range(8)]
p_=at(6,'percutent'); add(p_-.6,bruit(.6,300,2400),.18); add(p_,thud(),.6); add(p_+.1,spark(),.3); add(at(6,'grain')-.1,pop_(1.4),.28); add(at(6,'parfois')-.2,bruit(.8,500,3600,.35),.12)
f7=at(7,'fort'); add(B[7]-.2,bruit(.55,300,2400),.2); [add(B[7]+.3+i*.16,tick(.7),.13) for i in range(int((f7-B[7]-.3)/.16))]; add(f7-.02,boing(),.35); add(f7+.42,pas(),.5); add(at(7,'fin')-.1,pop_(1.2),.28)
add(B[8]-.2,bruit(.55,300,2400),.2); c8=at(8,'lumière')+.10; add(c8,clic(),.6); add(c8+.35,bruit(1.4,400,3400,.35),.10); add(c8+1.0,spark(),.18); add(at(8,'noir')+.3,bruit(.4,260,900),.10)
m=v+f*.42; m[-int(.25*sr):]*=np.linspace(1,0,int(.25*sr))
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(m/np.abs(m).max()*.95,-1,1)*32767).astype(np.int16).tobytes()); w.close()
