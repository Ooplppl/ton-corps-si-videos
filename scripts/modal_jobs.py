"""Liste des clips en attente (même logique que kaggle_run.py) -> /tmp/jobs.json pour Modal. MODAL_ONLY=hfk3, MODAL_MAX=20, MODAL_NAMES=a,b (facultatif)."""
import os, json, time
repo = os.environ['GITHUB_REPOSITORY']; b = os.environ.get('MODAL_ONLY', 'hfk3'); names = [x for x in os.environ.get('MODAL_NAMES', '').split(',') if x]
J = json.load(open(f'prompts/{b}.json')); jobs = []
for name, v in J['videos'].items():
    if not v or (names and name not in names): continue
    c = f'claims/{b}_{name}'
    if os.path.exists(f'videos/{b}/{name}.mp4') or not os.path.exists(v['image']) or (os.path.exists(c) and time.time() - float(open(c).read() or 0) < 7 * 3600): continue
    jobs.append({'url': f'https://raw.githubusercontent.com/{repo}/main/' + v['image'], 'prompt': v['prompt'], 'out': f'{b}__{name}'})
jobs = jobs[:int(os.environ.get('MODAL_MAX', '20'))]; json.dump(jobs, open('/tmp/jobs.json', 'w')); print('clips', len(jobs), [j['out'] for j in jobs])
