# Lance un notebook (lèvres InfiniteTalk) sur Google Colab avec la même file que Kaggle,
# et pousse chaque clip fini dans le dépôt dès qu'il sort (rien n'est perdu si Colab coupe).
# Usage : python scripts/colab_run.py talk3
import json, os, sys, subprocess, time, shutil, threading
Q = sys.argv[1]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
KW, KT = '/content/work', '/content/tmp'; os.makedirs(KW, exist_ok=True)
def git(*a): return subprocess.run(['git', *a], capture_output=True, text=True)
V = json.load(open(f'prompts/{Q}.json'))['videos']; os.makedirs(f'videos/{Q}', exist_ok=True)
jobs = []
for n, v in V.items():
    if os.path.exists(v['image']) and (v.get('mode') == 'i2v' or os.path.exists(v.get('prompt', ''))) and not os.path.exists(f'{KW}/{n}.mp4') and not any(os.path.exists(f'videos/{d}/{n}.mp4') for d in [Q] + v.get('also', [])):
        jobs.append({'url': 'https://raw.githubusercontent.com/Ooplppl/ton-corps-si-videos/main/' + v['image'], 'prompt': v.get('prompt', ''), 'out': n,
                     **{k: v[k] for k in ('desc', 'swap', 'steps', 'mode', 'last', 'frames') if k in v}})
print(len(jobs), 'clips à faire :', ', '.join(j['out'] for j in jobs), flush=True)
if not jobs: sys.exit()
src = open('scripts/kaggle_kernel_talk.py').read().replace('__JOBS__', 'json.loads(%r)' % json.dumps(jobs))
open('/content/kernel.py', 'w').write(src)
done = set()
def push():
    new = [f for f in os.listdir(KW) if f.endswith('.mp4') and f not in done]
    os.makedirs('logs', exist_ok=True); txt = ''
    for lf in ('log.txt', 'comfy.txt'):
        if os.path.exists(f'{KW}/{lf}'): txt += f'===== {lf}\n' + open(f'{KW}/{lf}', errors='ignore').read()[-6000:]
    open(f'logs/colab_{Q}.txt', 'w').write(txt); git('add', f'logs/colab_{Q}.txt')
    if not new:
        if git('commit', '-qm', 'colab : journal').returncode == 0: git('pull', '-q', '--rebase', '-X', 'theirs'); git('push', '-q')
        return
    for f in new: shutil.copy(f'{KW}/{f}', f'videos/{Q}/{f}'); done.add(f)
    git('add', f'videos/{Q}'); git('commit', '-qm', f'colab {Q} : ' + ', '.join(new))
    for _ in range(3):
        git('pull', '-q', '--rebase', '-X', 'theirs')
        if git('push', '-q').returncode == 0: print('poussé :', ', '.join(new), flush=True); return
        time.sleep(5)
    print('push raté, on réessaie plus tard', flush=True)
p = subprocess.Popen([sys.executable, '/content/kernel.py'], env={**os.environ, 'KW': KW, 'KT': KT, 'COLAB': '1'})
while p.poll() is None:
    time.sleep(60); push()
    os.system(f'free -g | head -2; nvidia-smi --query-gpu=memory.used --format=csv,noheader; tail -2 {KW}/log.txt 2>/dev/null')
push(); print('terminé, code', p.returncode, flush=True)
