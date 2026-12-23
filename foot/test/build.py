import json,os,sys,shutil
sys.path.insert(0,'foot/test'); from scripts_test import T
J=json.load(open('foot/voices.json')); V=J['voices']
V[:]=[c for c in V if not c['name'].startswith('s11t_')]
base={}
for c in V:
    p=c['name'].split('_')
    if p[0]=='s6' and p[1] not in base: base[p[1]]=c
new=[];vm={}
for n,(_,_,L) in T.items():
    by={};k={}
    for it in L:
        if it[0] in('IMG','ACT'):continue
        w=it[0];k[w]=k.get(w,0)+1;by.setdefault(w,[]).append((f'T{n}_{w}{k[w]}',it[1]))
    for w,l in by.items():
        for i in range(0,len(l),3):
            g=f's11t_{n}_{w}_{i//3+1}';part=l[i:i+3];b=base[w]
            new.append({'name':g,'voice':b['voice'],'style':b['style'].replace('; say the second line quietly and embarrassed',''),'text':'\n'.join(t for _,t in part),'lignes':[t for _,t in part]});vm[g]=[x for x,_ in part]
# en tête : générées avant les épisodes 11-15
i=next(i for i,c in enumerate(V) if c['name'].startswith('s11_') and not os.path.exists(f"voices/foot/{c['name']}.wav"))
V[i:i]=new
json.dump(J,open('foot/voices.json','w'),ensure_ascii=False,indent=1)
json.dump(vm,open('foot/test/voice_map.json','w'),indent=1)
P=json.load(open('prompts/mois.json'));I=P['images']
R={'rue':'rue','vestiaire':'vestiaire_vide','salon':'sheet_salon_yemma','terrain':'terrain_vide'}
def shot(name,decor,chars,txt):
    for c in [R[decor]]+chars:
        if not os.path.exists(f'images/mois/{c}.jpg'):
            for e in ('jpg','jpg.v2'):shutil.copy(f'images/ep1115/{c}.{e}',f'images/mois/{c}.{e}')
    I[name]={'refs':['@'+R[decor]]+['@'+c for c in chars],'prompt':'Scene in the place of the first referenced image. Characters exactly as in their referenced images. '+txt+' Funny and dynamic. One single picture, no text.'}
shot('t1a','rue',['kylian_rue'],'Kylian lying in bed under a blanket, the bed placed right in the middle of the street, eyes half closed, holding a phone to his ear.')
shot('t1b','rue',['ilyes_rue'],'Ilyes alone sitting on the curb at night, exhausted, holding a football, looking at his phone.')
shot('t2a','vestiaire',['toni_v2'],'Extreme close-up of Toni staring with huge eyes at a box of french fries held in front of him.')
shot('t2b','vestiaire',['toni_v2'],'Toni with puffed cheeks holding a completely empty fries box upside down.')
shot('t3a','salon',['ilyes_rue','yemma'],'Ilyes slumped on the sofa while Yemma appears right behind him holding a mop, menacing and close to the camera.')
shot('t3b','salon',['ilyes_rue'],'Ilyes wearing yellow rubber gloves and an apron, scrubbing, with a forced smile.')
shot('t4a','rue',['ilyes_rue','kylian_rue'],'Ilyes holding out his open palm close to the camera while Kylian hides a banknote behind his back.')
shot('t5a','terrain',['ibou_v2'],'Ibou wearing oversized goalkeeper gloves clinging to the goal post with both arms, terrified, a football flying toward him.')
shot('t5b','terrain',['ibou_v2'],'A football smashing into the face of Ibou in goal, comic impact, his head thrown back.')
shot('t6a','terrain',['kylian_v2'],'Kylian doing a ridiculous exaggerated full split stretch on the pitch, proud face.')
shot('t6b','terrain',['kylian_v2','coach_v2'],'Kylian stuck flat in a split on the grass, grimacing, while the coach looks down at him with arms crossed.')
miss=[]
for n,(_,d,L) in T.items():
    for it in L:
        if it[0] not in('IMG','ACT'):
            p=f'p_{it[0]}_{d}'
            if p not in I and not os.path.exists(f'images/mois/{p}.jpg'):miss.append(p)
json.dump(P,open('prompts/mois.json','w'),ensure_ascii=False,indent=0)
print(len(new),'voix,',sum(len(v) for v in vm.values()),'repliques, portraits manquants:',set(miss))
