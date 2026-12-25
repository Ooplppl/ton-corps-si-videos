# Découpe par alignement du texte : chaque réplique attendue est cherchée dans la transcription (mots + temps) ; absente -> listée
import subprocess, numpy as np, sys, json, re, difflib, os
from faster_whisper import WhisperModel
R='/home/claude/ton-corps-si-videos/'; m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
V={x['name']:x for x in json.load(open(R+'foot/voices.json'))['voices']}
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
def nz(s): return re.sub(r'[^a-z0-9àâçéèêëîïôûùüÿœ ]','',s.lower().replace("'",' ').replace('’',' ')).split()
missing=[]
for spec in sys.argv[1:]:
    src, names, tempo = spec.split(':'); names=names.split(','); lines=V[src]['lignes']
    f=R+f'voices/foot/{src}.wav'; a=load(f); d=len(a)/16000
    S,_=m.transcribe(a,language='fr',beam_size=3,word_timestamps=True,vad_filter=False)
    W=[(w.start,w.end,' '.join(nz(w.word))) for s in S for w in s.words]; W=[w for w in W if w[2]]
    used=set()
    for nm,l in zip(names,lines):
        t=nz(l); n=len(t); best=(0,None)
        for i in range(len(W)):
            for L in range(max(1,n-2),n+3):
                j=i+L
                if j>len(W) or any(k in used for k in range(i,j)): continue
                r=difflib.SequenceMatcher(None,' '.join(t),' '.join(w[2] for w in W[i:j])).ratio()
                if r>best[0]: best=(r,(i,j))
        if best[0]<0.6: print('MANQUE',nm,'|',l,'|',round(best[0],2)); missing.append((src,nm,l)); continue
        i,j=best[1]; used|=set(range(i,j))
        st=max(0,W[i][0]-0.18); en=min(d,W[j-1][1]+0.28)
        if i>0: st=max(st,(W[i-1][1]+W[i][0])/2)
        if j<len(W): en=min(en,(W[j-1][1]+W[j][0])/2)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-af',f'atrim={st}:{en},asetpts=PTS-STARTPTS,atempo={tempo},adelay=120:all=1,apad=pad_dur=0.25','-ar','24000','-ac','1',R+f'foot/lignes/{nm}.wav'],check=True)
        print('ok',nm,round(best[0],2),'|',' '.join(w[2] for w in W[i:j]))
json.dump(missing,open('/tmp/missing.json','w'),ensure_ascii=False)
