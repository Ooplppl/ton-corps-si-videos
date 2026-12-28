import json,sys
exec(open('foot/n2/scripts.py').read())
d=json.load(open('foot/voices.json'))
style={w:[v for v in d['voices'] if v['name'].startswith('s11') and w in v['name']] or [v for v in d['voices'] if w in v['name']] for w in ['coach','yemma','ilyes','kylian','said','arbitre','toni','ibou']}
g={}
for n,w,name,txt in lines(): g.setdefault((n,w),[]).append((name,txt))
M={}
for (n,w),l in g.items():
    for k in range(0,len(l),3):
        part=l[k:k+3]; nm=f'n{n}_{w}_{k//3+1}'; M[nm]=[x for x,_ in part]
        if not any(v['name']==nm for v in d['voices']):
            d['voices'].append({'name':nm,'voice':style[w][-1]['voice'],'style':style[w][-1]['style'],'text':'\n'.join(t for _,t in part)})
json.dump(d,open('foot/voices.json','w'),ensure_ascii=False,indent=1)
json.dump(M,open('foot/n2/voice_map.json','w'),ensure_ascii=False,indent=1)
print(len(M),'requetes')
