# Colab : recale le timbre de chaque réplique sur la voix validée du personnage (Seed-VC), sans changer le texte ni le rythme
import os, glob, re, subprocess, sys, time
R = '/content/r'; os.chdir(R)
if not os.path.exists('/content/vc_ok'):
    subprocess.run('rm -rf /content/seed-vc; git clone -q https://github.com/Plachtaa/seed-vc /content/seed-vc', shell=True, check=True)
    print('installation des paquets (2-4 min)…', flush=True)
    # 21/12 : pas le requirements.txt (index PyTorch nightly + versions figées = pip bloqué sur Colab)
    subprocess.run('pip install -q librosa descript-audio-codec munch einops hydra-core pydub soundfile accelerate "transformers==4.46.3" huggingface_hub pyyaml python-dotenv', shell=True)
    open('/content/vc_ok', 'w').write('1')
print('paquets prêts', flush=True)
os.makedirs('foot/lignes_vc', exist_ok=True); out = '/content/vc_out'; os.makedirs(out, exist_ok=True)
todo = [f for f in sorted(glob.glob('foot/lignes/E[2-5]_*.wav')) if not os.path.exists('foot/lignes_vc/' + os.path.basename(f))]
print(len(todo), 'répliques à convertir', flush=True)
def push(msg):
    subprocess.run(f'git add foot/lignes_vc && git commit -qm "{msg}" ; git pull -q --rebase -X theirs ; git push -q', shell=True)
t0 = time.time()
for i, f in enumerate(todo):
    n = os.path.basename(f)[:-4]; who = re.sub(r'\d', '', n.split('_')[1]); ref = f'foot/refs_vc/{who}.wav'
    if not os.path.exists(ref): print('pas de référence pour', n); continue
    for x in glob.glob(out + '/*'): os.remove(x)
    r = subprocess.run(['python', 'inference.py', '--source', f'{R}/{f}', '--target', f'{R}/{ref}', '--output', out, '--diffusion-steps', '30',
                        '--length-adjust', '1.0', '--inference-cfg-rate', '0.7', '--f0-condition', 'False', '--fp16', 'True'], cwd='/content/seed-vc', capture_output=True, text=True)
    res = glob.glob(out + '/*.wav')
    if res:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', res[0], '-ar', '24000', '-ac', '1', f'foot/lignes_vc/{n}.wav'])
        print('ok', n, flush=True)
    else: print('echec', n, r.stderr[-600:], flush=True)
    if i % 10 == 9: push('voix recalées (Seed-VC)')
push('voix recalées (Seed-VC)'); print('fini en', int(time.time() - t0), 's')
