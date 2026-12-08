"""Voix Gemini (Google AI Studio, clé gratuite GEMINI_API_KEY) : une requête = tout le texte d'une vidéo.
usage : python3 scripts/gemini_tts.py test   -> voices/gem_<voix>.mp3 (3 phrases de tcs17, 3 voix)"""
import os, sys, json, base64, subprocess, urllib.request
K = os.environ['GEMINI_API_KEY']; B = 'https://generativelanguage.googleapis.com/v1beta'
def get(u): return json.load(urllib.request.urlopen(u))
ms = [m['name'] for m in get(f'{B}/models?key={K}&pageSize=200').get('models', []) if 'tts' in m['name']]
print('modèles TTS :', ms, flush=True)
MODEL = next((m for m in ms if 'flash' in m), ms[0] if ms else 'models/gemini-2.5-flash-preview-tts')
STYLE = ("Lis ce texte en français comme un narrateur de vidéo de vulgarisation scientifique pour YouTube Shorts : "
         "voix expressive et enjouée, intonation vivante et variée, rythme dynamique, petites pauses naturelles, ton complice avec le spectateur :\n\n")
def tts(text, voice, out):
    body = {'contents': [{'parts': [{'text': STYLE + text}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    r = urllib.request.Request(f'{B}/{MODEL}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try: d = json.load(urllib.request.urlopen(r, timeout=300))
    except urllib.error.HTTPError as e: print('err', voice, e.code, e.read()[:400], flush=True); return
    p = d['candidates'][0]['content']['parts'][0]['inlineData']
    open('/tmp/g.pcm', 'wb').write(base64.b64decode(p['data']))
    sr = int(p.get('mimeType', 'rate=24000').split('rate=')[-1].split(';')[0]) if 'rate=' in p.get('mimeType', '') else 24000
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '/tmp/g.pcm', '-b:a', '128k', out], check=True); print('ok', out, MODEL, flush=True)
if sys.argv[1] == 'test':
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    for v in ('Charon', 'Puck', 'Orus'): tts(txt, v, f'voices/gem_{v}.mp3')
