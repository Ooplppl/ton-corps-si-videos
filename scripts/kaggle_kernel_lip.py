# Synchronisation labiale (lip sync) sur Kaggle avec LatentSync 1.5 (ByteDance) — gratuit.
# Chaque job : un clip déjà animé (url) + une réplique audio (prompt = chemin du .wav dans le dépôt).
# Sortie : /kaggle/working/<out>.mp4 (même format que les autres notebooks, repris par kaggle_run.py).
import subprocess, sys, os, json, urllib.request, time, traceback
JOBS = __JOBS__
W = '/kaggle/working'
log = open(f'{W}/log.txt', 'a')
def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
def sh(c, **k):
    L('$', c[:200]); r = subprocess.run(c, shell=True, capture_output=True, text=True, **k)
    if r.stdout.strip(): L(r.stdout[-300:])
    if r.returncode: L('ERR', r.stdout[-1500:], r.stderr[-2500:])
    return r.returncode
RAW = 'https://raw.githubusercontent.com/Ooplppl/ton-corps-si-videos/main/'
t0 = time.time()
os.makedirs('/kaggle/tmp', exist_ok=True); os.chdir('/kaggle/tmp')
sh('git clone -q --depth 1 https://github.com/bytedance/LatentSync.git')
os.chdir('LatentSync')
# dépendances : Kaggle est en Python 3.13, trop récent pour les versions figées de LatentSync.
# On crée un Python 3.10 à part (uv) et on installe exactement requirements.txt, comme prévu par le dépôt.
sh(f'{sys.executable} -m pip install -q uv')
sh(f'{sys.executable} -m uv venv -q --python 3.10 /kaggle/tmp/py310')
PY = '/kaggle/tmp/py310/bin/python'
# mediapipe==0.10.11 n'existe plus sur PyPI (testé : 0.10.18 se résout) ; torch vient de PyPI (CUDA 12, marche sur T4)
open('/tmp/req310.txt', 'w').write(''.join(l.replace('mediapipe==0.10.11', 'mediapipe==0.10.18') for l in open('requirements.txt') if 'extra-index' not in l))
sh(f'{sys.executable} -m uv pip install -q --python {PY} -r /tmp/req310.txt')
sh(f'{sys.executable} -m uv pip install -q --python {PY} "huggingface_hub<1.0"')
sh(f'{PY} -c "import torch,decord,mediapipe,diffusers;print(torch.__version__,torch.cuda.is_available())"')
sh('apt-get -qq install -y ffmpeg libgl1 >/dev/null 2>&1 || true')
sh(f'{PY} -c "from huggingface_hub import snapshot_download; snapshot_download(\'ByteDance/LatentSync-1.5\', local_dir=\'checkpoints\')"')
L('install ok', int(time.time() - t0), 's'); sh('ls -R checkpoints | head -30')
cfg = 'configs/unet/stage2.yaml' if os.path.exists('configs/unet/stage2.yaml') else sorted(__import__('glob').glob('configs/unet/stage2*.yaml'))[0]
for j in JOBS:
    t = time.time()
    try:
        urllib.request.urlretrieve(j['url'], '/tmp/in_raw.mp4')
        urllib.request.urlretrieve(RAW + j['prompt'], '/tmp/a.wav')
        sh('ffmpeg -y -loglevel error -i /tmp/in_raw.mp4 -r 25 -an -c:v libx264 -crf 16 -pix_fmt yuv420p /tmp/in.mp4')
        out = f"{W}/{j['out']}.mp4"
        rc = sh(f'{PY} -m scripts.inference --unet_config_path {cfg} --inference_ckpt_path checkpoints/latentsync_unet.pt '
                f'--inference_steps 20 --guidance_scale 1.5 --video_path /tmp/in.mp4 --audio_path /tmp/a.wav --video_out_path {out}')
        L('ok' if rc == 0 and os.path.exists(out) else 'echec', j['out'], int(time.time() - t), 's')
    except Exception:
        L('echec', j['out'], traceback.format_exc()[-1500:])
L('fini', int(time.time() - t0), 's')
