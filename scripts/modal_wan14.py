"""Wan 2.2 14B (même script que Kaggle : scripts/kaggle_kernel_w14.py) sur Modal, 1 GPU L40S 48 Go : les 2 experts tiennent ensemble sur la carte.
Crédit gratuit Modal (30 $/mois, sans carte bancaire : s'arrête quand c'est épuisé). Poids mis en cache dans un Volume (téléchargés une seule fois).
usage (GitHub Actions) : modal run scripts/modal_wan14.py --jobs /tmp/jobs.json"""
import modal, json, os
app = modal.App('tcs-wan14')
image = (modal.Image.debian_slim(python_version='3.11').apt_install('ffmpeg')
         .pip_install('torch==2.5.1', 'diffusers', 'transformers', 'accelerate', 'peft', 'gguf', 'sentencepiece', 'ftfy', 'imageio', 'imageio-ffmpeg', 'numpy', 'pillow'))
vol = modal.Volume.from_name('tcs-hf-cache', create_if_missing=True)
@app.function(gpu='L40S', image=image, volumes={'/cache': vol}, timeout=4 * 3600)
def run(src: str, jobs: list):
    import glob, sys
    os.environ['HF_HOME'] = '/cache/hf'; os.makedirs('/kaggle/working', exist_ok=True)
    src = src.replace('__JOBS__', json.dumps(jobs))
    src = src.replace("pipe.enable_model_cpu_offload(); NT = 1", "pipe.to('cuda'); NT = 1")   # 48 Go : tout sur la carte, pas de va-et-vient
    src = src.replace("subprocess.run([sys.executable, '-m', 'pip', 'install'", "(lambda *a, **k: None)([sys.executable, '-m', 'pip', 'install'")   # déjà installé dans l'image
    try: exec(compile(src, 'kernel', 'exec'), {'__name__': '__main__'})
    finally: vol.commit()
    out = {os.path.basename(f): open(f, 'rb').read() for f in glob.glob('/kaggle/working/*.mp4')}
    out['log.txt'] = open('/kaggle/working/log.txt', 'rb').read() if os.path.exists('/kaggle/working/log.txt') else b''
    return out
@app.local_entrypoint()
def main(jobs: str):
    J = json.load(open(jobs)); res = run.remote(open('scripts/kaggle_kernel_w14.py').read(), J)
    os.makedirs('logs', exist_ok=True); open('logs/modal_wan14.txt', 'ab').write(res.pop('log.txt'))
    for f, b in res.items():
        d, n = f[:-4].split('__', 1); os.makedirs(f'videos/{d}', exist_ok=True); open(f'videos/{d}/{n}.mp4', 'wb').write(b); print('ok', d, n)
