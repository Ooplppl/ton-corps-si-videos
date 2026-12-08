"""Narration line by line with a free neural voice (needs normal internet: runs on GitHub). voice_jobs/<vid>.json -> voices/<vid>/NN.mp3"""
import asyncio, json, glob, os, edge_tts
async def main():
    for f in glob.glob('voice_jobs/*.json'):
        vid = os.path.basename(f)[:-5]; J = json.load(open(f)); os.makedirs(f'voices/{vid}', exist_ok=True)
        if J.get('engine') == 'gemini': continue   # fait par scripts/gemini_tts.py make
        for i, t in enumerate(J['lines']):
            out = f'voices/{vid}/{i:02d}.mp3'
            if os.path.exists(out) and os.path.exists(f'voices/{vid}/{i:02d}.txt') and open(f'voices/{vid}/{i:02d}.txt').read() == t + J['voice']: continue
            await edge_tts.Communicate(t, J['voice'], rate=J.get('rate', '+0%'), pitch=J.get('pitch', '+0Hz')).save(out)
            open(f'voices/{vid}/{i:02d}.txt', 'w').write(t + J['voice']); print('ok', vid, i)
asyncio.run(main())
