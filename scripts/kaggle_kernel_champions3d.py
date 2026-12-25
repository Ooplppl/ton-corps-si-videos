# Tourne sur Kaggle (GPU T4 gratuit) : dessins detoures -> modeles 3D colores avec TRELLIS (Microsoft, licence MIT).
# Sortie : un .npz par monstre (sommets, faces, couleurs), plus journal.txt. Un monstre rate n'arrete pas les autres.
import os, subprocess, sys, textwrap
NOMS = __NOMS__
URL = '__URL__'
os.makedirs('/tmp/t', exist_ok=True); W = '/kaggle/working'
def sh(c):
    print('$', c, flush=True); subprocess.run(c, shell=True, check=True)
sh(f'{sys.executable} -m pip install -q uv')
sh('uv venv -q -p 3.10 /tmp/v'); P = 'uv pip install -q --python /tmp/v/bin/python '
sh(P + 'torch==2.4.0 torchvision==0.19.0 --index-url https://download.pytorch.org/whl/cu121')
sh(P + 'xformers==0.0.27.post2 --no-deps --index-url https://download.pytorch.org/whl/cu121')
sh(P + '"numpy<2" pillow imageio tqdm easydict "opencv-python-headless<4.11" scipy rembg onnxruntime trimesh plyfile "transformers<4.50" "huggingface_hub<1" safetensors spconv-cu120 "setuptools<70" git+https://github.com/EasternJournalist/utils3d.git@9a4eb15e4021b67b12c460c7057d642626897ec8')
sh('git clone -q --depth 1 --recurse-submodules --shallow-submodules https://github.com/microsoft/TRELLIS.git /tmp/T')
# TRELLIS n'utilise de kaolin que cette petite verification
sh("mkdir -p /tmp/T/kaolin/utils && touch /tmp/T/kaolin/__init__.py /tmp/T/kaolin/utils/__init__.py && printf 'def check_tensor(*a, **k):\\n    return True\\n' > /tmp/T/kaolin/utils/testing.py")
# la partie « texte vers 3D » demande open3d et ne sert pas ici
sh("sed -i '/trellis_text_to_3d/d' /tmp/T/trellis/pipelines/__init__.py")
open('/tmp/t/run.py', 'w').write(textwrap.dedent('''
    import os, sys, time, io, json, traceback, urllib.request, zipfile
    os.environ['ATTN_BACKEND'] = 'xformers'; os.environ['SPCONV_ALGO'] = 'native'; sys.path.insert(0, '/tmp/T')
    import numpy as np, torch
    from PIL import Image
    from trellis.pipelines import TrellisImageTo3DPipeline
    noms, url, W = json.load(open('/tmp/t/noms.json'))
    log = open(W + '/journal.txt', 'a')
    def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
    p = TrellisImageTo3DPipeline.from_pretrained('microsoft/TRELLIS-image-large'); p.cuda()
    L('modele charge', torch.cuda.get_device_name())
    Z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url).read()))
    for n, g in [(n, g) for n in noms for g in (1, 2)]:
        t = time.time()
        try:
            im = Image.open(io.BytesIO(Z.read(n + '.webp'))).convert('RGBA')
            m = p.run(im, seed=g, formats=['mesh'], preprocess_image=True)['mesh'][0]
            v = m.vertices.detach().float().cpu().numpy(); f = m.faces.detach().cpu().numpy().astype(np.uint32)
            c = m.vertex_attrs[:, :3].detach().float().cpu().numpy()
            np.savez_compressed(f'{W}/{n}-{g}.npz', v=np.round((v + .5).clip(0, 1) * 65535).astype(np.uint16), f=f, c=np.round(c.clip(0, 1) * 255).astype(np.uint8))
            L('ok', n, g, len(v), 'sommets', len(f), 'triangles', round(time.time() - t), 's')
        except Exception: L('ECHEC', n, traceback.format_exc()[-900:])
        torch.cuda.empty_cache()
'''))
import json; json.dump([NOMS, URL, W], open('/tmp/t/noms.json', 'w'))
sh('/tmp/v/bin/python -u /tmp/t/run.py')
