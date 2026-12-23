"""Animate pending clips on Kaggle's free GPU (30 h/week). Runs inside GitHub Actions."""
import os, json, glob, subprocess, time, shutil
repo = os.environ['GITHUB_REPOSITORY']
SLUG = os.environ.get('KAGGLE_SLUG', 'tcs-wan5b'); KFILE = os.environ.get('KAGGLE_KERNEL', 'scripts/kaggle_kernel.py')
user = os.environ.get('KAGGLE_OWNER') or os.environ.get('KAGGLE_USERNAME', '').strip().lstrip('@')
log = open('logs/kaggle.txt' if SLUG == 'tcs-wan5b' else f'logs/{SLUG}.txt', 'a')
def L(*a):
    print(*a, file=log, flush=True); print(*a, flush=True)
def status():
    r = subprocess.run(['kaggle', 'kernels', 'status', f'{user}/{SLUG}'], capture_output=True, text=True)
    return (r.stdout + r.stderr).upper()
REDO = set(json.load(open('redo.json'))) if os.path.exists('redo.json') else set()   # clips relancés : ne pas reprendre l'ancienne sortie Kaggle
def collect():
    od = '/tmp/kout'; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    subprocess.run(['kaggle', 'kernels', 'output', f'{user}/{SLUG}', '-p', od], capture_output=True, text=True)
    for f in glob.glob(f'{od}/*.mp4'):
        b, n = os.path.basename(f)[:-4].split('__', 1)
        if n in REDO: L('skip old output', n); continue
        os.makedirs(f'videos/{b}', exist_ok=True); shutil.copy(f, f'videos/{b}/{n}.mp4'); L('ok', b, n)
    for f in glob.glob(f'{od}/*.txt'):
        L('kernel log tail:', open(f, errors='ignore').read()[-1500:])
# first: wait for / collect a previous run
if user:
    for i in range(300):
        st = status()
        if 'QUEUED' in st and not os.environ.get('FORCE_NEW'):   # 21/12 : ne plus remplacer un noyau en file (il repartait en fin de file)
            L('toujours en file, on garde sa place', st.strip()[:150]); raise SystemExit(0)
        if 'RUNNING' in st or 'QUEUED' in st:
            if i % 15 == 0: L('previous run still going', st.strip()[:150])
            if os.environ.get('NO_WAIT'): raise SystemExit(0)   # mode auto : on repassera au prochain tour
            time.sleep(60); continue
        if 'COMPLETE' in st or 'ERROR' in st:
            L('previous run', st.strip()[:150]); collect()
        L('status raw:', st.strip()[:400]); break
jobs = []
ONLY = [f'prompts/{b}.json' for b in os.environ.get('KAGGLE_ONLY', '').split(',') if b]
for pf in [f for f in ONLY if os.path.exists(f)] if ONLY else sorted(glob.glob('prompts/*.json')):
    b = os.path.splitext(os.path.basename(pf))[0]
    J = json.load(open(pf))
    for name, v in J.get('videos', {}).items():
        c = f'claims/{b}_{name}'
        claimed = os.path.exists(c) and time.time() - float(open(c).read().strip() or 0) < 7 * 3600
        if os.path.exists(f'videos/{b}/{name}.mp4') or not os.path.exists(v['image']) or claimed or (v.get('prompt', '').endswith('.wav') and not os.path.exists(v['prompt'])):
            continue
        jobs.append({'url': f'https://raw.githubusercontent.com/{repo}/main/' + v['image'], 'prompt': v['prompt'], 'out': f'{b}__{name}', **{k: v[k] for k in ('w', 'h', 'steps', 'cfg', 'frames', 'desc', 'swap', 'last', 'frames14', 'steps14', 'mode') if k in v}})
P = os.environ.get('KAGGLE_PART', '')   # « 0/2 », « 1/2 » : 2 sessions Kaggle en parallèle se partagent la file
if P: i, n = map(int, P.split('/')); jobs = jobs[i::n]
jobs = jobs[:int(os.environ.get('KAGGLE_MAX', '40'))]
L('pending', len(jobs))
if not jobs or not user:
    subprocess.run('git add videos logs && git commit -qm "kaggle clips" && (git pull -q --rebase; git push -q)', shell=True)   # garder ce que collect() a repris
    raise SystemExit(0)
k = '/tmp/kern'; shutil.rmtree(k, ignore_errors=True); os.makedirs(k)
src = open(KFILE).read().replace('__JOBS__', json.dumps(jobs))
open(f'{k}/anim.py', 'w').write(src)
slug = SLUG
json.dump({'id': f'{user}/{slug}', 'title': slug, 'code_file': 'anim.py', 'language': 'python', 'kernel_type': 'script',
           'is_private': True, 'enable_gpu': True, **({'machine_shape': os.environ['KAGGLE_GPU']} if os.environ.get('KAGGLE_GPU') else {}), 'enable_internet': True, 'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []},
          open(f'{k}/kernel-metadata.json', 'w'))
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', k], capture_output=True, text=True)
if 'error' in (r.stdout + r.stderr).lower(): r.returncode = r.returncode or 1   # « Kernel push error » sort avec le code 0
L('push', r.stdout[-500:], r.stderr[-500:])
if r.returncode == 0 and REDO:
    REDO -= {j['out'].split('__', 1)[1] for j in jobs}; json.dump(sorted(REDO), open('redo.json', 'w'))   # la nouvelle sortie de ces clips doit être reprise
def sync():
    subprocess.run('git add logs redo.json videos; git commit -qm "kaggle log"; git pull -q --rebase -X theirs; git push -q', shell=True)
sync()
if r.returncode != 0:
    raise SystemExit(0)
t0 = time.time()
while time.time() - t0 < 5.3 * 3600:
    time.sleep(60)
    st = status()
    if 'COMPLETE' in st or 'ERROR' in st or 'CANCEL' in st:
        L('status', st.strip()[:200]); collect(); break
    if int(time.time() - t0) % 900 < 60: L('status', st.strip()[:120]); sync()
    if int(time.time() - t0) % 900 < 60:
        L('running', st.strip()[:200]); sync()
collect()
subprocess.run('git add videos logs && git commit -qm "kaggle clips" && (git pull -q --rebase; git push -q)', shell=True)
