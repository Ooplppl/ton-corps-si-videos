"""Voix Gemini (Google AI Studio, clé gratuite GEMINI_API_KEY) : une requête = tout le texte d'une vidéo.
usage : python3 scripts/gemini_tts.py test   -> voices/gem_<voix>.mp3 (3 phrases de tcs17, 3 voix)"""
import os, sys, json, base64, wave, urllib.request
K = os.environ['GEMINI_API_KEY']; B = 'https://generativelanguage.googleapis.com/v1beta'
def get(u): return json.load(urllib.request.urlopen(u))
ms = [m['name'] for m in get(f'{B}/models?key={K}&pageSize=200').get('models', []) if 'tts' in m['name']]
print('modèles TTS :', ms, flush=True)
MODEL = next((m for m in ms if 'flash-tts' in m and 'lite' not in m and 'preview' not in m), None) or next((m for m in ms if 'flash' in m), 'models/gemini-2.5-flash-preview-tts')
STYLE = "Say in an upbeat, lively and expressive tone, like a French science YouTube narrator, at a brisk natural pace:\n"
def tts(text, voice, out, style=True, model=None):
    global MODEL
    if model: MODEL = model
    body = {'contents': [{'parts': [{'text': (STYLE if style else '') + text}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    r = urllib.request.Request(f'{B}/{MODEL}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try: d = json.load(urllib.request.urlopen(r, timeout=300))
    except urllib.error.HTTPError as e: print('err', voice, e.code, e.read()[:400], flush=True); return
    p = d['candidates'][0]['content']['parts'][0]['inlineData']
    sr = int(p['mimeType'].split('rate=')[-1].split(';')[0]) if 'rate=' in p.get('mimeType', '') else 24000
    w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(base64.b64decode(p['data'])); w.close(); print('ok', out, MODEL, flush=True)
if sys.argv[1] == 'test2':   # le modèle 3.8 lit la consigne à voix haute : on essaie sans consigne, et l'ancien modèle 2.5 avec consigne
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    tts(txt, 'Puck', 'voices/gem_Puck_sans_consigne.wav', style=False)
    tts(txt, 'Puck', 'voices/gem_Puck_25.wav', model='models/gemini-2.5-flash-preview-tts')
if sys.argv[1] == 'test':
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    for v in (sys.argv[2].split(',') if len(sys.argv) > 2 else ('Charon', 'Puck', 'Orus')): tts(txt, v, f'voices/gem_{v}.wav')
