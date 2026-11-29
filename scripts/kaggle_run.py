"""Animate pending clips on Kaggle's free GPU (30 h/week). Runs inside GitHub Actions."""
import os, json, glob, subprocess, time, shutil
repo = os.environ['GITHUB_REPOSITORY']
user = os.environ.get('KAGGLE_USERNAME', '').strip().lstrip('@')
log = open('logs/kaggle.txt', 'a')
def L(*a):
    print(*a, file=log, flush=True); print(*a, flush=True)
jobs = []
for pf in sorted(glob.glob('prompts/*.json')):
    b = os.path.splitext(os.path.basename(pf))[0]
    J = json.load(open(pf))
    for name, v in J.get('videos', {}).items():
        if os.path.exists(f'videos/{b}/{name}.mp4') or not os.path.exists(v['image']):
            continue
        jobs.append({'url': f'https://raw.githubusercontent.com/{repo}/main/' + v['image'], 'prompt': v['prompt'], 'out': f'{b}__{name}'})
jobs = jobs[:int(os.environ.get('KAGGLE_MAX', '40'))]
L('pending', len(jobs))
if not jobs or not user:
    raise SystemExit(0)
k = '/tmp/kern'; shutil.rmtree(k, ignore_errors=True); os.makedirs(k)
src = open('scripts/kaggle_kernel.py').read().replace('__JOBS__', json.dumps(jobs))
open(f'{k}/anim.py', 'w').write(src)
slug = 'tcs-anim'
json.dump({'id': f'{user}/{slug}', 'title': slug, 'code_file': 'anim.py', 'language': 'python', 'kernel_type': 'script',
           'is_private': True, 'enable_gpu': True, 'enable_internet': True, 'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []},
          open(f'{k}/kernel-metadata.json', 'w'))
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', k], capture_output=True, text=True)
L('push', r.stdout[-500:], r.stderr[-500:])
def sync():
    subprocess.run('git add logs && git commit -qm "kaggle log" && (git pull -q --rebase; git push -q)', shell=True)
sync()
if r.returncode != 0:
    raise SystemExit(0)
t0 = time.time()
while time.time() - t0 < 5.3 * 3600:
    time.sleep(60)
    s = subprocess.run(['kaggle', 'kernels', 'status', f'{user}/{slug}'], capture_output=True, text=True).stdout
    if 'complete' in s.lower() or 'error' in s.lower() or 'cancel' in s.lower():
        L('status', s.strip()); break
    if int(time.time() - t0) % 900 < 60:
        L('running', s.strip()[:200]); sync()
od = '/tmp/kout'; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
subprocess.run(['kaggle', 'kernels', 'output', f'{user}/{slug}', '-p', od], capture_output=True, text=True)
for f in glob.glob(f'{od}/*.mp4'):
    b, n = os.path.basename(f)[:-4].split('__', 1)
    os.makedirs(f'videos/{b}', exist_ok=True); shutil.copy(f, f'videos/{b}/{n}.mp4'); L('ok', b, n)
for f in glob.glob(f'{od}/*.log') + glob.glob(f'{od}/*.txt'):
    L('kernel log tail:', open(f, errors='ignore').read()[-1500:])
