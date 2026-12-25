import json,os,subprocess,sys
import numpy as np
R='/home/claude/ton-corps-si-videos/'; os.chdir(R)
exec(open('foot/n/scripts.py').read()); T=EPS
G=json.load(open('foot/n/groupes.json'))
pos={l:(g,s,d) for g,it in G.items() for l,s,d in it}
def clip(g):
    for q in ('n3_a','n3_b','n3_c'):
        if os.path.exists(f'videos/{q}/{g}.mp4'): return f'videos/{q}/{g}.mp4'
INS={1:("Mange d'abord.",'n1a'),2:('Voilà. Un maillot.','n2a'),3:("Une chaussette m'a dit bonjour.",'n3a')}
COL={'coach':'&H00FFFFFF','yemma':'&H007CE87C','ilyes':'&H0000E5FF','kylian':'&H00409CFF','said':'&H00FFD27F'}
def ts(x): return f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
FIT='scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p'
AMB={'vestiaire':'ambiance_vestiaire','terrain':'ambiance_terrain'}
for n in map(int,sys.argv[1:]):
    title,decor,seq=T[n]; seq=[y for x in seq for y in ([x,('IMG',INS[n][1],0.9)] if x[1]==INS[n][0] else [x])]; W=f'/home/claude/mn{n}'; os.makedirs(W,exist_ok=True)
    cnt={}; t=0; lst=[]; subs=[]; fx=[]
    for i,x in enumerate(seq):
        o=f'{W}/{i:02d}.mp4'
        if x[0] in ('IMG','ACT'):
            d=round(x[2]*30)/30; nf=round(d*30)
            v=['-i',f'images/n3/{x[1]}.jpg']; a=['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
            vf=f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nf}:s=1080x1920:fps=30,format=yuv420p"
            fx.append(('whoosh',t,0.3))
        else:
            who,txt=x; cnt[who]=cnt.get(who,0)+1; line=f'N{n}_{who}{cnt[who]}'
            g,s,_=pos[line]; c=clip(g); assert c, 'clip manquant '+g
            wav=f'foot/lignes/{line}.wav'
            SP=1.1
            raw=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',wav,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32)
            loud=[k for k in range(0,len(raw)-480,480) if np.sqrt((raw[k:k+480]**2).mean())>0.006]
            t0=max(0,loud[0]/24000-0.04); t1=min(len(raw)/24000,(loud[-1]+480)/24000+0.10)
            d=round((t1-t0)/SP*30)/30
            v=['-ss',f'{s+t0:.3f}','-i',c]; a=['-ss',f'{t0:.3f}','-i',wav]
            z0,dz=[(1.0,0.0022),(1.22,0.0006),(1.08,0.0030),(1.30,-0.0012)][len(subs)%4]
            vf=(f'setpts=PTS/{SP},tpad=stop_mode=clone:stop_duration=3,'+FIT+f",scale=1620:2880,zoompan=z='max(1,{z0}+{dz}*on+0.07*max(0,1-on/5))':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.3':d=1:s=1080x1920:fps=30,format=yuv420p")
            af_sp=f'atempo={SP},'
            subs.append((t,t+d-0.02,'{\\1c'+COL[who]+'&}'+txt))
        subprocess.run(['ffmpeg','-loglevel','error','-y',*v,*a,'-map','0:v','-map','1:a','-vf',vf,'-af',(af_sp if x[0] not in ('IMG','ACT') else '')+'aresample=48000,aformat=channel_layouts=stereo,apad','-t',f'{d:.4f}',
                        '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k',o],check=True)
        t+=d; lst.append(f"file '{o}'")
    open(f'{W}/l.txt','w').write('\n'.join(lst))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',f'{W}/l.txt','-c','copy',f'{W}/base.mp4'],check=True)
    open(f'{W}/s.ass','w').write("""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: T,DejaVu Sans,82,&H0000E5FF,&H00000000,&H80000000,1,1,8,2,8,60,60,170
Style: S,DejaVu Sans,66,&H00FFFFFF,&H00000000,&H80000000,1,1,6,1,2,80,80,520
[Events]
Format: Layer, Start, End, Style, Text
"""+f'Dialogue: 1,{ts(0)},{ts(t)},T,{title}\n'+'\n'.join(f'Dialogue: 0,{ts(a)},{ts(b)},S,{x}' for a,b,x in subs))
    ins=['-i',f'{W}/base.mp4']; fl=[]; mix=['[0:a]']; k=1
    if decor in AMB:
        ins+=['-stream_loop','-1','-i',f'foot/sfx/{AMB[decor]}.wav']; fl.append(f'[{k}:a]atrim=0:{t:.2f},volume=0.08,aformat=sample_rates=48000:channel_layouts=stereo[amb]'); mix.append('[amb]'); k+=1
    for nm,at,vol in fx:
        ins+=['-i',f'foot/sfx/{nm}.wav']; fl.append(f'[{k}:a]volume={vol},adelay={int(at*1000)}:all=1,aformat=sample_rates=48000:channel_layouts=stereo[f{k}]'); mix.append(f'[f{k}]'); k+=1
    ins+=['-stream_loop','-1','-i','foot/sfx/musique_street.wav']
    fl+=['[0:a]asplit=2[voix][sc]',f'[{k}:a]atrim=0:{t:.2f},volume=0.09,afade=t=in:d=1,afade=t=out:st={t-1.5:.2f}:d=1.5,aformat=sample_rates=48000:channel_layouts=stereo[mus]','[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[musd]']
    mix[0]='[voix]'; mix.append('[musd]')
    fl.append(''.join(mix)+f'amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-15:TP=-1.5[a]')
    out=f'/home/claude/FC_v2_{n}.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-vf',f'ass={W}/s.ass',
                    '-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-ar','48000','-b:a','160k','-movflags','+faststart',out],check=True)
    print(n,round(t,1),'s',os.path.getsize(out)//1000,'ko')
