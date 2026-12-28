import json,os,subprocess
exec(open('foot/n2/scripts.py').read())
P=json.load(open('prompts/ep1115_a.json'))['videos']
import re
DESC=eval(re.search(r"DESC = (\{.*?\})\nG,",open('/home/claude/ep1115/queue1115.py').read(),re.S).group(1))
dur=lambda f:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
G={};cur={}
for n,who,line,txt in lines():
    d=dur(f'foot/lignes/{line}.wav'); g=cur.get((n,who))
    if g is None or G[g]['t']+d>6:
        g=f"MG{n}_{who}_{sum(k.startswith(f'MG{n}_{who}_') for k in G)+1}"; cur[(n,who)]=g; G[g]={'n':n,'who':who,'items':[],'t':0.0}
    G[g]['items'].append((line,round(G[g]['t'],3),round(d,3))); G[g]['t']+=d+0.4
V={}
for g,v in G.items():
    k=len(v['items']); ins=sum([['-i',f'foot/lignes/{l}.wav'] for l,_,_ in v['items']],[])
    f=''.join(f'[{i}:a]aresample=24000,aformat=channel_layouts=mono,apad=pad_dur={0.4 if i<k-1 else 0}[a{i}];' for i in range(k))
    subprocess.run(['ffmpeg','-loglevel','error','-y',*ins,'-filter_complex',f+''.join(f'[a{i}]' for i in range(k))+f'concat=n={k}:v=0:a=1[o]','-map','[o]',f'foot/groupes/{g}.wav'],check=True)
    img=f"images/mois/p_{v['who']}_{EPS[v['n']][1]}.jpg"; assert os.path.exists(img),img
    V[g]={'image':img,'prompt':f'foot/groupes/{g}.wav','steps':4,'desc':DESC[v['who']]+' talks with lively exaggerated facial expressions and natural head movements; the camera stays still, fixed framing.'}
tot={'a':0,'b':0};Q={'a':{},'b':{}}
# episode 1 d'abord sur A
for g in V:
    s=min(tot,key=tot.get); Q[s][g]=V[g]; tot[s]+=G[g]['t']
for s in Q: json.dump({'videos':Q[s]},open(f'prompts/n4_{s}.json','w'),indent=1,ensure_ascii=False); print(s,len(Q[s]),'clips',round(tot[s]),'s audio', 'max',round(max(G[g]['t'] for g in Q[s]),1))
json.dump({g:v['items'] for g,v in G.items()},open('foot/n2/groupes.json','w'),indent=1)
import math; print({s:sum(math.ceil(G[g]['t']/3.2) for g in Q[s]) for s in Q},'fenetres')
