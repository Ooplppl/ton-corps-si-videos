import json,re,numpy as np,subprocess,wave
from faster_whisper import WhisperModel
L=json.load(open('/home/claude/ton-corps-si-videos/pb/voix/brille.json'))['lines']
x=np.frombuffer(subprocess.check_output('ffmpeg -v error -i puck.wav -ar 48000 -ac 1 -f s16le -',shell=True),np.int16); y=np.frombuffer(subprocess.check_output('ffmpeg -v error -i puck.wav -ar 16000 -ac 1 -f s16le -',shell=True),np.int16).astype(np.float32)/32768
s,_=WhisperModel('small',compute_type='int8').transcribe(y,language='fr',word_timestamps=True,initial_prompt=' '.join(L)); W=[(w.start,w.end,w.word.strip()) for g in s for w in g.words]
M=[]
for a,b,w in W:
    if M and w[0] in "'’-": M[-1]=(M[-1][0],b,M[-1][2]+w)
    else: M.append((a,b,w))
W=M
n=lambda t:''.join(c for c in t.lower() if c.isalnum()); print(' '.join(w[2] for w in W))
tot=sum(len(n(l)) for l in L); k=sum(len(n(w[2])) for w in W)/tot; j=acc=0; cum=0; cuts=[0]; idx=[0]
for l in L[:-1]:
    cum+=len(n(l))*k
    while j<len(W)-1 and acc+len(n(W[j][2]))<=cum+1: acc+=len(n(W[j][2])); j+=1
    a,b=W[j-1][1],W[j][0]; e=np.array([np.abs(x[int(48000*t):int(48000*(t+.02))].astype(float)).mean() for t in np.arange(a-.05,b+.05,.02)]) ; cuts.append(float(a-.05+.02*int(np.argmin(np.convolve(e,np.ones(3),'same')))) if len(e) else (a+b)/2); idx.append(j)
cuts.append(len(x)/48000); idx.append(len(W)); O=[]
for i,l in enumerate(L):
    a,b=cuts[i],cuts[i+1]; z=x[int(a*48000):int(b*48000)].astype(float); m=np.abs(z)>350; q=np.flatnonzero(m); p0=max(0,q[0]-2400); p1=min(len(z),q[-1]+4800); z=z[p0:p1]; f=240; z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f); off=a+p0/48000
    w=wave.open(f'L{i}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(z.astype(np.int16).tobytes()); w.close()
    O.append(dict(text=l,dur=len(z)/48000,words=[[max(0,round(p-off,3)),round(q_-off,3),t] for p,q_,t in W[idx[i]:idx[i+1]]])); print(i,round(len(z)/48000,2),' '.join(t for _,_,t in W[idx[i]:idx[i+1]]))
json.dump(O,open('lines.json','w'),ensure_ascii=False)
