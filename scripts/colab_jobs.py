"""Met N clips en attente dans colab_jobs.json (lu par le notebook Colab) et les « réserve » 7 h pour que Kaggle ne les fasse pas aussi.
usage : python3 scripts/colab_jobs.py 12      puis commit + push.   Retour : python3 scripts/colab_jobs.py import clips_tcs.zip"""
import sys, os, json, time, zipfile, glob
if sys.argv[1] == 'import':
    with zipfile.ZipFile(sys.argv[2]) as Z:
        for n in Z.namelist():
            if not n.endswith('.mp4') or '__' not in n: continue
            b, name = n[:-4].split('__', 1); os.makedirs(f'videos/{b}', exist_ok=True); open(f'videos/{b}/{name}.mp4', 'wb').write(Z.read(n))
            c = f'claims/{b}_{name}'; os.path.exists(c) and os.remove(c); print('ok', b, name)
    raise SystemExit
N = int(sys.argv[1]); repo = 'ooplppl/ton-corps-si-videos'; J = json.load(open('prompts/hfk3.json'))['videos']; jobs = []
for name, v in J.items():
    c = f'claims/hfk3_{name}'
    if not v or os.path.exists(f'videos/hfk3/{name}.mp4') or not os.path.exists(v['image']) or (os.path.exists(c) and time.time() - float(open(c).read() or 0) < 7 * 3600): continue
    jobs.append({'url': f'https://raw.githubusercontent.com/{repo}/main/' + v['image'], 'prompt': v['prompt'], 'out': f'hfk3__{name}'})
jobs = jobs[:N]; json.dump(jobs, open('colab_jobs.json', 'w'), indent=1, ensure_ascii=False)
for j in jobs: open(f"claims/hfk3_{j['out'].split('__', 1)[1]}", 'w').write(str(time.time()))
print(len(jobs), 'clips pour Colab')
