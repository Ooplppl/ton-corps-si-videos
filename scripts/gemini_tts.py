"""Voix Gemini (Google AI Studio, clé gratuite GEMINI_API_KEY) : une requête = tout le texte d'une vidéo.
usage : python3 scripts/gemini_tts.py test   -> voices/gem_<voix>.mp3 (3 phrases de tcs17, 3 voix)
        python3 scripts/gemini_tts.py make     -> pour chaque voice_jobs/*.json avec "engine": "gemini" : tout le texte en 1 requête
                                                  (intonation continue), puis découpe en voices/<vid>/NN.mp3 (une par phrase, comme gen7 l'attend).
Voix de la chaîne (choix de l'utilisateur, 9/12) : Puck, modèle gemini-3.8-flash-tts, SANS consigne de style (ce modèle lit la consigne à voix haute)."""
import sys as _s, runpy as _r
if len(_s.argv) > 1 and _s.argv[1] == 'audition': _r.run_path('scripts/audition.py', run_name='__main__'); _s.exit()
import os, sys, json, base64, wave, urllib.request
KEYS = [os.environ[k] for k in ['GEMINI_API_KEY'] + [f'GEMINI_API_KEY_{i}' for i in range(2, 9)] if os.environ.get(k)]   # 22/12 : plusieurs clés gratuites = plusieurs quotas
K = KEYS[0]; B = 'https://generativelanguage.googleapis.com/v1beta'
def get(u): return json.load(urllib.request.urlopen(u))
ms = [m['name'] for m in get(f'{B}/models?key={K}&pageSize=200').get('models', []) if 'tts' in m['name']]
print('modèles TTS :', ms, flush=True)
MODEL = next((m for m in ms if 'flash-tts' in m and 'lite' not in m and 'preview' not in m), None) or next((m for m in ms if 'flash' in m), 'models/gemini-2.5-flash-preview-tts')
FALLBACK = ['models/gemini-3.8-flash-tts', 'models/gemini-3.8-flash-lite-tts', 'models/gemini-3.1-flash-tts-preview', 'models/gemini-2.5-flash-preview-tts']; TRIED = set()
STYLE = "Say in an upbeat, lively and expressive tone, like a French science YouTube narrator, at a brisk natural pace:\n"
def tts(text, voice, out, style=True, model=None):
    global MODEL, K
    if model: MODEL = model
    body = {'contents': [{'parts': [{'text': (STYLE if style else '') + text}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    r = urllib.request.Request(f'{B}/{MODEL}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    d = None
    for att in range(4 + 3 * len(KEYS)):   # limite gratuite : 3 requêtes/min et 10/jour PAR MODÈLE -> on attend, puis on passe au modèle suivant
        try: d = json.load(urllib.request.urlopen(r, timeout=300)); break
        except urllib.error.HTTPError as e:
            msg = e.read()[:600]; print('err', voice, MODEL, e.code, msg[:200], flush=True)
            if e.code != 429: return
            if b'PerDay' in msg or b'per_day' in msg.lower() or att >= 2:
                nxt = [m for m in FALLBACK if m in ms and m != MODEL and m not in TRIED]
                if not nxt:
                    if KEYS.index(K) + 1 >= len(KEYS): return
                    K = KEYS[KEYS.index(K) + 1]; TRIED.clear(); MODEL = FALLBACK[0]; print('-> clé suivante', KEYS.index(K) + 1, '/', len(KEYS), flush=True)
                    r = urllib.request.Request(f'{B}/{MODEL}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}); continue
                TRIED.add(MODEL); MODEL = nxt[0]; print('-> modèle', MODEL, flush=True)
            else: import time; time.sleep(30)
            r = urllib.request.Request(f'{B}/{MODEL}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    if d is None: return
    try: p = d['candidates'][0]['content']['parts'][0]['inlineData']
    except (KeyError, IndexError):   # 22/12 : réponse vide (refus ou bug) -> on saute au lieu de tout arrêter
        print('réponse sans audio', voice, out, str(d.get('candidates', d))[:300], flush=True); return
    sr = int(p['mimeType'].split('rate=')[-1].split(';')[0]) if 'rate=' in p.get('mimeType', '') else 24000
    w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(base64.b64decode(p['data'])); w.close(); print('ok', out, MODEL, flush=True)
def norm(t): return ''.join(c for c in t.lower() if c.isalnum())
def split(vid, lines, wav):
    import subprocess, numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ar', '16000', '-ac', '1', '/tmp/s16.wav'], check=True)
    a16, _ = sf.read('/tmp/s16.wav', dtype='float32'); full, sr = sf.read(wav, dtype='float32')
    W = [w for sg in WhisperModel('small', compute_type='int8').transcribe(a16, language='fr', word_timestamps=True)[0] for w in sg.words]
    tot = sum(len(norm(l)) for l in lines); got = sum(len(norm(w.word)) for w in W); k = got / max(1, tot)   # whisper peut écrire un peu autrement : on répartit au prorata
    cuts, acc, cum, j = [0.0], 0, 0, 0
    for l in lines[:-1]:
        cum += len(norm(l)) * k
        while j < len(W) - 1 and acc + len(norm(W[j].word)) <= cum + 1: acc += len(norm(W[j].word)); j += 1
        cuts.append((W[j - 1].end + W[j].start) / 2 if j > 0 else W[0].start)
    cuts.append(len(full) / sr)
    for i, l in enumerate(lines):
        seg = full[int(cuts[i] * sr):int(cuts[i + 1] * sr)]
        sf.write(f'voices/{vid}/{i:02d}.wav', seg, sr)   # 9/12 : morceaux contigus, rien n'est coupé (les blancs retirés faisaient des coupures audibles)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'voices/{vid}/{i:02d}.wav', '-b:a', '128k', f'voices/{vid}/{i:02d}.mp3'], check=True)
        open(f'voices/{vid}/{i:02d}.txt', 'w').write(l + 'gemini-Puck')
    json.dump([float(c) for c in cuts], open(f'voices/{vid}/cuts.json', 'w'))
    print('découpé', vid, [round(c, 1) for c in cuts], flush=True)
if sys.argv[1] == 'make':
    import glob
    MODEL = next((m for m in ms if m.endswith('gemini-3.8-flash-tts')), MODEL)
    M0 = MODEL
    for f in sorted(glob.glob('voice_jobs/*.json')):
        vid = os.path.basename(f)[:-5]; J = json.load(open(f))
        if J.get('engine') != 'gemini': continue
        os.makedirs(f'voices/{vid}', exist_ok=True); wav = f'voices/{vid}/gemini_full.wav'
        if all(os.path.exists(f'voices/{vid}/{i:02d}.txt') and open(f'voices/{vid}/{i:02d}.txt').read() == l + 'gemini-Puck' for i, l in enumerate(J['lines'])): continue
        if not os.path.exists(wav):
            MODEL = M0
            tts(J.get('gstyle', '') + ' '.join(J['lines']), J.get('gvoice', 'Puck'), wav, style=False, model=J.get('gmodel'))
            if not os.path.exists(wav): print('pas de voix (quota ?) pour', vid); continue
        if not J.get('nosplit'): split(vid, J['lines'], wav)
if sys.argv[1] == 'img':   # essai gratuit de génération d'image (Nano Banana) : si Google refuse ou demande la facturation, on s'arrête
    im = [m['name'] for m in get(f'{B}/models?key={K}&pageSize=200').get('models', []) if 'image' in m['name']]
    print('modèles image :', im, flush=True)
    p0 = json.load(open('prompts/tcsbg.json'))['images']['bg1_classe']['prompt']
    for m in [x for x in im if 'flash' in x][:2]:
        body = {'contents': [{'parts': [{'text': 'Generate a 9:16 vertical image. ' + p0}]}], 'generationConfig': {'responseModalities': ['IMAGE', 'TEXT']}}
        r = urllib.request.Request(f'{B}/{m}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        try: d = json.load(urllib.request.urlopen(r, timeout=300))
        except urllib.error.HTTPError as e: print('refus', m, e.code, e.read()[:300], flush=True); continue
        for part in d['candidates'][0]['content']['parts']:
            if 'inlineData' in part:
                os.makedirs('images/tcsbg', exist_ok=True); open(f'images/tcsbg/gem_{m.split("/")[-1]}.png', 'wb').write(base64.b64decode(part['inlineData']['data'])); print('ok image', m, flush=True)
if sys.argv[1] == 'test2':   # le modèle 3.8 lit la consigne à voix haute : on essaie sans consigne, et l'ancien modèle 2.5 avec consigne
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    tts(txt, 'Puck', 'voices/gem_Puck_sans_consigne.wav', style=False)
    tts(txt, 'Puck', 'voices/gem_Puck_25.wav', model='models/gemini-2.5-flash-preview-tts')
if sys.argv[1] == 'test':
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    for v in (sys.argv[2].split(',') if len(sys.argv) > 2 else ('Charon', 'Puck', 'Orus')): tts(txt, v, f'voices/gem_{v}.wav')
if sys.argv[1] == 'cast':   # FC Pas Encore : un échantillon par perso (voix + consigne de jeu), modèle qui suit les consignes de style
    import time, subprocess
    m25 = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2].startswith('models/') else next((m for m in ms if '2.5-flash' in m and 'tts' in m), None)
    FALLBACK[:] = ['models/gemini-2.5-pro-preview-tts', 'models/gemini-2.5-flash-preview-tts']   # 21/12 : plus de 3.1, sa voix ne ressemble pas aux voix validées   # les modèles 3.8 lisent la consigne à voix haute
    os.makedirs('voices/foot', exist_ok=True)
    for c in json.load(open('foot/voices.json'))['voices']:
        out = f"voices/foot/{c['name']}.wav"
        if os.path.exists(out) or c.get('valide'): continue
        tts(c['style'] + '\n' + c['text'], c['voice'], out, style=False, model=m25)
        if os.path.exists(out): subprocess.run(f'git add {out} && git -c user.email=a@b -c user.name=voice-bot commit -qm voix && git -c user.email=a@b -c user.name=voice-bot pull -q --rebase --autostash && git push -q', shell=True)   # enregistré tout de suite
        time.sleep(22)   # limite gratuite : 3 requêtes/min
if sys.argv[1] == 'fimg':   # FC Pas Encore : test d'image par l'API (gratuit ?) avec Ilyes en référence de style
    im = [m['name'] for m in get(f'{B}/models?key={K}&pageSize=200').get('models', []) if 'image' in m['name']]
    print('modèles image :', im, flush=True)
    ref = base64.b64encode(open('foot/refs/ilyes_portrait.jpg', 'rb').read()).decode()
    P = ("Image 1 is the STYLE reference: reproduce exactly its rendering style — old 2008-2010 PS3 / Xbox 360 game character render, smooth slightly plastic skin with almost no pores, soft slightly blurry image, muted colours, same soft gray studio background, same framing. Do NOT copy that person.\n\n"
         "New original character, head and shoulders, facing the camera: 50-year-old Algerian mother, emerald green hijab with golden patterns, big golden glasses, round face, bossy but warm expression, beige cardigan.\n\nNo text, no watermark.")
    os.makedirs('foot/test', exist_ok=True)
    for m in sorted(im, key=lambda x: ('flash' not in x, x)):
        body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'image/jpeg', 'data': ref}}, {'text': P}]}], 'generationConfig': {'responseModalities': ['IMAGE', 'TEXT']}}
        r = urllib.request.Request(f'{B}/{m}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        try: d = json.load(urllib.request.urlopen(r, timeout=300))
        except urllib.error.HTTPError as e: print('refus', m, e.code, e.read()[:300], flush=True); continue
        for part in d['candidates'][0]['content']['parts']:
            if 'inlineData' in part:
                out = f"foot/test/yemma_{m.split('/')[-1]}.png"; open(out, 'wb').write(base64.b64decode(part['inlineData']['data'])); print('ok image', out, flush=True)
                subprocess_ok = os.system(f'git add {out} && git -c user.email=a@b -c user.name=img-bot commit -qm img && git pull -q --rebase && git push -q')
if sys.argv[1] == 'gusv38':   # 28/12 : Pauvre Gus, UN SEUL modele de voix (3.8-flash-tts, Puck), jamais de repli : si le quota est fini on s'arrete et on reprend plus tard
    import time
    M = 'models/gemini-3.8-flash-tts'; os.makedirs('voices/gusv38', exist_ok=True)
    for n in open('voice_jobs/gusv38.txt').read().split():
        out = f'voices/gusv38/{n}.wav'
        if os.path.exists(out): continue
        q = f'voice_jobs/gusv38/gus{n}.json'; J = json.load(open(q if os.path.exists(q) else f'voice_jobs/gus{n}.json')); d = None
        body = {'contents': [{'parts': [{'text': ' '.join(J['lines'])}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Puck'}}}}}
        for att in range(4):
            try: d = json.load(urllib.request.urlopen(urllib.request.Request(f'{B}/{M}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=300)); break
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf8', 'ignore'); print('err', n, e.code, msg.replace('\n', ' ')[:900], flush=True)
                if 'PerDay' in msg: print('QUOTA DU JOUR FINI', flush=True); sys.exit(0)
                time.sleep(35)
        try: p = d['candidates'][0]['content']['parts'][0]['inlineData']
        except (TypeError, KeyError, IndexError): print('rien pour', n, flush=True); continue
        w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(p['mimeType'].split('rate=')[-1].split(';')[0]) if 'rate=' in p.get('mimeType', '') else 24000); w.writeframes(base64.b64decode(p['data'])); w.close(); print('ok', out, M, flush=True); time.sleep(21)
