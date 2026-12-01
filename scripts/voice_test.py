"""Make short narrator samples with several free French voices (runs on a GitHub runner, which has normal internet)."""
import asyncio, subprocess, os, json, urllib.request
TXT = "Un mouton, un canard et un coq… sont en train de voler au-dessus de Versailles. Ce sont les tout premiers passagers de l'histoire."
os.makedirs('voices', exist_ok=True)
async def edge():
    import edge_tts
    for v, rate in (('fr-FR-HenriNeural', '-4%'), ('fr-FR-RemyMultilingualNeural', '-4%'), ('fr-FR-AlainNeural', '-2%'), ('fr-FR-ClaudeNeural', '-2%'), ('fr-CA-AntoineNeural', '-4%')):
        try:
            await edge_tts.Communicate(TXT, v, rate=rate).save(f'voices/{v}.mp3'); print('ok', v)
        except Exception as e: print('fail', v, e)
asyncio.run(edge())
# Piper (open source, runs locally): French male voices
base = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR'
for name, q in (('tom', 'medium'), ('gilles', 'low'), ('upmc', 'medium')):
    try:
        for ext in ('onnx', 'onnx.json'):
            urllib.request.urlretrieve(f'{base}/{name}/{q}/fr_FR-{name}-{q}.{ext}', f'/tmp/{name}.{ext}')
        subprocess.run(f'echo "{TXT}" | piper -m /tmp/{name}.onnx -f voices/piper_{name}.wav', shell=True, check=True); print('ok piper', name)
    except Exception as e: print('fail piper', name, e)

# run 2
