"""Analyse le montage de vidéos YouTube publiques avec Gemini (lien direct, sans téléchargement). Résultats : glowup/analyses/<id>.md"""
import os,json,time,pathlib,urllib.request,urllib.error
K=os.environ['GEMINI_API_KEY'];B='https://generativelanguage.googleapis.com/v1beta'
ms=[m['name'] for m in json.load(urllib.request.urlopen(f'{B}/models?key={K}&pageSize=200'))['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
bad=('tts','image','live','audio','embed','preview','lite','omni')
M=sorted([m for m in ms if 'gemini' in m and 'flash' in m and not any(b in m for b in bad)],reverse=True)[:3][::-1];print('modèles',M,flush=True)
P="""Tu es monteur vidéo. Regarde cette vidéo et décris uniquement ce que tu vois et entends, en français, sans rien inventer. Écris "incertain" si tu n'es pas sûr. Ne recopie pas le texte parlé en entier.
1. ACCROCHE (0 à 3 s) : image, texte à l'écran, première idée dite.
2. PLANS : nombre approximatif de coupes, durée moyenne d'un plan, moments où le rythme change.
3. IMAGES : personne filmée, dessins, photos, extraits, écran d'appli ? Visage visible ou non ?
4. MOUVEMENT : zooms, secousses, transitions, éléments qui apparaissent.
5. TEXTE : position, taille, couleur, contour, animation, nombre de mots à la fois.
6. SON : voix (ton, vitesse), musique, bruitages et sur quoi ils tombent.
7. STRUCTURE : découpage avec les secondes.
8. FIN : appel à l'action, boucle, produit montré et à quelle seconde.
9. À REPRENDRE : 3 techniques de montage réutilisables avec un contenu original. À ÉVITER : 2 points."""
out=pathlib.Path('glowup/analyses');out.mkdir(exist_ok=True)
for v in json.load(open('glowup/videos.json')):
    f=out/(v['id']+'.md')
    if f.exists(): continue
    url='https://www.youtube.com/watch?v='+v['id'];vm={'fps':2} if v['court'] else {'fps':1,'endOffset':'60s'}
    body=json.dumps({'contents':[{'parts':[{'fileData':{'fileUri':url},'videoMetadata':vm},{'text':P}]}]}).encode()
    for a in range(3):
        m=M[min(a,len(M)-1)]
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(f'{B}/{m}:generateContent?key={K}',data=body,headers={'Content-Type':'application/json'}),timeout=280))
            t=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts'])
            f.write_text(f"# {url}\n\nVues : {v['vues']} · modèle {m}{'' if v['court'] else ' · 60 premières secondes'}\n\n{t}\n");print('ok',v['id'],m,flush=True);break
        except urllib.error.HTTPError as e: print('err',v['id'],m,e.code,e.read()[:250],flush=True);time.sleep(100)
        except Exception as e: print('err',v['id'],m,type(e).__name__,flush=True);time.sleep(10)
