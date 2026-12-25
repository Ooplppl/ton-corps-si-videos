"""Lance un lot de dessins en 3D sur Kaggle, attend, puis range les resultats dans sortie3d/. Tourne dans GitHub Actions."""
import glob, json, os, shutil, subprocess, sys, time, zipfile
repo = os.environ['GITHUB_REPOSITORY']; user = os.environ['KAGGLE_OWNER']; ref = f'{user}/tcs-objets3d'; sha = os.environ['GITHUB_SHA']; lot = os.environ['LOT']
def k(*a):
    r = subprocess.run(['kaggle', 'kernels', *a], capture_output=True, text=True); return (r.stdout + r.stderr).strip()
noms = sorted(os.path.basename(f)[:-5] for f in zipfile.ZipFile(f'images/objets3d/{lot}.zip').namelist())
veut = [x for x in os.environ.get('NOMS', '').split(',') if x]
if veut: noms = [n for n in noms if n[:2] in veut]
os.makedirs('sortie3d', exist_ok=True)
if not noms: sys.exit('aucun dessin')
st = k('status', ref).upper()
if 'RUNNING' in st or 'QUEUED' in st: print('deja en cours, on attend la fin')
else:
    d = '/tmp/kern3d'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    s = open('scripts/kaggle_kernel_champions3d.py').read().replace('__NOMS__', json.dumps(noms)).replace('__URL__', f'https://raw.githubusercontent.com/{repo}/{sha}/images/objets3d/{lot}.zip')
    open(d + '/m.py', 'w').write(s)
    json.dump({'id': ref, 'title': 'tcs-objets3d', 'code_file': 'm.py', 'language': 'python', 'kernel_type': 'script', 'is_private': True, 'enable_gpu': True, 'machine_shape': 'NvidiaTeslaT4', 'enable_internet': True, 'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []}, open(d + '/kernel-metadata.json', 'w'))
    r = k('push', '-p', d); print(r)
    if 'error' in r.lower(): sys.exit(1)
fin = time.time() + 5.2 * 3600
while time.time() < fin:
    time.sleep(60); st = k('status', ref).upper()
    if any(x in st for x in ('COMPLETE', 'ERROR', 'CANCEL')): break
print(st[:300]); print(k('output', ref, '-p', 'sortie3d')[-600:])
print(open('sortie3d/journal.txt').read() if os.path.exists('sortie3d/journal.txt') else 'pas de journal')
if not glob.glob('sortie3d/*.npz'):
    for f in glob.glob('sortie3d/*.log'): print(open(f, errors='ignore').read()[-4000:])
    sys.exit('aucun modele')
