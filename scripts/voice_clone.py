"""Voix clonée de l'utilisateur (VoxCPM2, Apache-2.0) sur CPU GitHub Actions.
usage : python3 scripts/voice_clone.py test            -> voices/clone_test.mp3 (3 phrases de tcs17)
        python3 scripts/voice_clone.py tcsNN           -> voices/tcsNN_clone_XX.wav (une par phrase de voice_jobs/tcsNN.json)"""
import sys, json, time, subprocess, soundfile as sf, numpy as np
from voxcpm import VoxCPM
REF = 'voices/ref/ma_voix.wav'
REF_TXT = ("Bienvenue sur Ton Corps Si. Ici, on découvre ce qui se passe vraiment à l'intérieur de toi : pourquoi tu bâilles, pourquoi tu as faim, "
           "pourquoi ton cœur s'emballe. Ton corps est une machine incroyable, et chaque jour il fait des milliers de choses sans que tu y penses. "
           "Alors installe-toi, ouvre grand les yeux, et suis-moi dans ce voyage.")
t0 = time.time(); m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False, device='cpu'); print('load', round(time.time() - t0), 's', flush=True)
SR = m.tts_model.sample_rate
def say(t):
    t1 = time.time(); a = m.generate(text=t, prompt_wav_path=REF, prompt_text=REF_TXT, reference_wav_path=REF, cfg_value=2.0, inference_timesteps=10)
    print(round(time.time() - t1), 's pour', round(len(a) / SR, 1), 's d\'audio :', t[:50], flush=True); return a
CTRL = "Narrateur de vidéo de vulgarisation scientifique, voix expressive et enjouée, intonation vivante et variée, rythme dynamique"
arg = sys.argv[1]
if arg == 'styles':   # 3 réglages sur le même passage, dit d'une traite (intonation plus naturelle que phrase par phrase)
    txt = ' '.join(json.load(open('voice_jobs/tcs17.json'))['lines'][:3])
    V = {'A_style': dict(text=f'({CTRL}){txt}', reference_wav_path=REF, cfg_value=2.0),
         'B_suite': dict(text=txt, prompt_wav_path=REF, prompt_text=REF_TXT, reference_wav_path=REF, cfg_value=2.0),
         'C_style_doux': dict(text=f'({CTRL}){txt}', reference_wav_path=REF, cfg_value=1.5)}
    for k, kw in V.items():
        t1 = time.time(); a = m.generate(inference_timesteps=15, **kw); print(k, round(time.time() - t1), 's', flush=True)
        sf.write('/tmp/c.wav', a, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/c.wav', '-b:a', '128k', f'voices/clone_{k}.mp3'], check=True)
elif arg == 'test':
    lines = json.load(open('voice_jobs/tcs17.json'))['lines'][:3]
    out = np.concatenate([np.concatenate([say(l), np.zeros(int(SR * .3), dtype=np.float32)]) for l in lines])
    sf.write('/tmp/c.wav', out, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/c.wav', '-af', 'silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-50dB:stop_silence=0.3,atempo=1.08', '-b:a', '128k', 'voices/clone_test.mp3'], check=True)
else:
    for i, l in enumerate(json.load(open(f'voice_jobs/{arg}.json'))['lines']):
        sf.write(f'voices/{arg}_clone_{i:02d}.wav', say(l), SR)
print('total', round(time.time() - t0), 's')
