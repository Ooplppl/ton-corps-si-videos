import json,os,shutil
E=json.load(open('/home/claude/mois/episodes_16_150.json'))
S,D='images/ep1115','images/mois'
def cp(src,name):
    shutil.copy(f'{S}/{src}.jpg',f'{D}/{name}.jpg'); shutil.copy(f'{S}/{src}.jpg.v2',f'{D}/{name}.jpg.v2')
decor={'terrain':'terrain_vide','vestiaire':'vestiaire_vide','rue':'rue','salon':'sheet_salon_yemma','bus':'bus_int','boucherie':'boucherie'}
foot={'terrain','vestiaire'}
def ref(w,d):
    if w in('yemma','said','rayan','vieux','arbitre'):return w if w!='coach' else 'coach_v2'
    if w=='coach':return 'coach_v2'
    return w+('_v2' if d in foot else '_rue')
have={}
for w in 'coach toni ibou nassim ilyes moussa kylian said'.split():have[w,'terrain']='e13_'+w
have['rayan','terrain']='e15_rayan'
for w in 'ilyes kylian toni ibou rayan nassim said'.split():have[w,'vestiaire']='e14_'+w
for w in 'yemma ilyes toni kylian ibou'.split():have[w,'salon']='e12_'+w
for w in 'coach kylian said ilyes ibou nassim moussa toni'.split():have[w,'bus']='e11_'+w
have.update({('ilyes','boucherie'):'e11_ilyes_ext',('said','boucherie'):'e11_said_ext',('coach','boucherie'):'e11_coach_ext',('arbitre','boucherie'):'e11_arbitre',('vieux','rue'):'e15_vieux'})
combos=sorted({(w,e['decor']) for e in E.values() for w,_ in e['lignes']})
imgs={};nc=0
for w,d in combos:
    name=f'p_{w}_{d}'
    if (w,d) in have: cp(have[w,d],name); nc+=1; continue
    c=ref(w,d); dc=decor[d]
    for r in (c,dc): cp(r,r)
    imgs[name]={'refs':['@'+dc,'@'+c],'prompt':"Scene in the place of the first referenced image. MEDIUM CLOSE-UP from the chest up, the face large in the upper half of the frame, mouth visible, facing the camera: the character of the second referenced image, exactly the same face, hair and clothes, alone, empty hands, expressive. The background is the place of the first image, never a plain grey background. One single picture, no text."}
for n,e in E.items():
    imgs[f'i{n}']={'refs':[],'prompt':f"{e['insert'].capitalize()}. Close insert shot, mid-2000s PS2 video game 3D style, low-poly, vertical 9:16, one single picture. No real people, no human faces. No readable text."}
json.dump({'engine':'agnes','size':[768,1344],'style':'','images':imgs},open('prompts/mois.json','w'),ensure_ascii=False,indent=0)
print('reused',nc,'new portraits',len(imgs)-len(E),'inserts',len(E))
