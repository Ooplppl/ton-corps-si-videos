# Wan 2.2 14B sur Google Colab GRATUIT (1 seule carte T4 16 Go) — clips de « Ton Corps Si… »
# Les 2 « experts » du 14B ne tiennent pas ensemble sur un T4 : on fait la 1re moitié (mouvement) de TOUS les clips avec l'expert 1,
# puis on le décharge et on finit tous les clips avec l'expert 2. Même réglage que Kaggle : GGUF Q4 + LoRA Lightning, 4 étapes, 65 images.
import subprocess, sys, os, json, time, gc, copy, urllib.request, zipfile
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate', 'peft', 'gguf', 'sentencepiece', 'ftfy', 'imageio', 'imageio-ffmpeg'], check=False)
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
import torch, numpy as np
from PIL import Image, ImageFilter
from diffusers import WanImageToVideoPipeline, WanTransformer3DModel, GGUFQuantizationConfig
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
try:   # journal + clips dans ton Google Drive (dossier tcs_colab) : Claude peut lire l'avancement à distance
    from google.colab import drive; drive.mount('/content/drive'); OUT = '/content/drive/MyDrive/tcs_colab'
except Exception as e: raise SystemExit('⛔ Google Drive non connecté : relance et accepte l\'accès avec le compte mettaiayoub05@gmail.com')
os.makedirs(OUT, exist_ok=True)
import builtins, datetime; _p = builtins.print
def print(*a, **k):
    _p(*a, **k)
    try: open(f'{OUT}/journal.txt', 'a').write(datetime.datetime.now().strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
    except Exception: pass
print('--- nouvelle session ---')
REPO = 'https://raw.githubusercontent.com/ooplppl/ton-corps-si-videos/main/'
JOBS = json.load(urllib.request.urlopen(REPO + 'colab_jobs.json?t=%d' % time.time()))
if not JOBS:   # rien en attente : petit test sur 2 images
    P = json.load(urllib.request.urlopen(REPO + 'prompts/hfk3ag.json'))['videos']
    JOBS = [{'url': REPO + P[k]['image'], 'prompt': P[k]['prompt'], 'out': 'test__colab_' + k} for k in ('w14_eat', 'w14_walk')]
JOBS = [j for j in JOBS if not os.path.exists(f"{OUT}/{j['out']}.mp4")][:MAX_CLIPS]   # les clips déjà dans Drive sont sautés : chaque session prend les suivants
print('clips à faire :', len(JOBS), flush=True)
BASE = 'Wan-AI/Wan2.2-I2V-A14B-Diffusers'; GG = 'https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF/blob/main/{0}Noise/Wan2.2-I2V-A14B-{0}Noise-Q4_K_M.gguf'
DT = torch.float16; W_, H_, NF = 448, 784, 65
NEG = 'text, letters, watermark, color shift, blurry, deformed, morphing, extra limbs, flicker, 3D render, thick outlines, grainy, noisy texture, blotchy colours, painterly, watercolor, sparkles, talking, speaking, lip sync, mouth moving, cross-eyed, distorted eyes, mismatched eyes, wandering pupils'
t0 = time.time()
# 1) textes : déjà encodés sur GitHub (colab/emb.pt), Colab gratuit n'a pas assez de RAM pour le gros encodeur de texte
urllib.request.urlretrieve(REPO + 'colab/emb.pt?t=%d' % time.time(), '/tmp/emb.pt'); EMB = torch.load('/tmp/emb.pt')
JOBS = [j for j in JOBS if j['out'] in EMB]; print('textes prêts pour', len(JOBS), 'clips', flush=True)
if not JOBS: raise SystemExit('⛔ 0 clip à faire : préviens Claude (rien n\'a été calculé)')
pipe = WanImageToVideoPipeline.from_pretrained(BASE, transformer=None, transformer_2=None, text_encoder=None, torch_dtype=DT)
pipe.vae.to('cuda'); pipe.vae.enable_tiling(tile_sample_min_height=800, tile_sample_min_width=464, tile_sample_stride_height=768, tile_sample_stride_width=448)
print('textes encodés', round(time.time() - t0), 's', flush=True)
def expert(kind, sub, lora):
    m = WanTransformer3DModel.from_single_file(GG.format(kind), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=BASE, subfolder=sub, torch_dtype=DT, device='cuda')   # chargé directement sur la carte : la RAM de Colab (12 Go) ne suffit pas pour passer par elle
    gc.collect(); pipe.transformer = m; pipe.transformer_2 = None
    try: pipe.load_lora_weights('lightx2v/Wan2.2-Lightning', weight_name=f'Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/{lora}_noise_model.safetensors', adapter_name=lora)
    except Exception as e: print('LoRA', lora, 'non chargée :', str(e)[:200])
    return m
STEPS = 4; BOUND = pipe.config.boundary_ratio * pipe.scheduler.config.num_train_timesteps if pipe.config.boundary_ratio else 875
def step_loop(model, st, low):
    lat, cond, sch = st['lat'].cuda(), st['cond'].cuda(), st['sch']
    with torch.no_grad():
        for t in sch.timesteps[st['i']:]:
            if (t < BOUND) != low: break
            x = torch.cat([lat, cond], dim=1).to(DT)
            n = model(hidden_states=x, timestep=t.expand(lat.shape[0]).cuda(), encoder_hidden_states=EMB[st['out']].cuda(), return_dict=False)[0]
            lat = sch.step(n, t, lat, return_dict=False)[0]; st['i'] += 1
    st['lat'], st['cond'] = lat.cpu(), cond.cpu()
# 2) expert 1 (mouvement) pour tous les clips
m = expert('High', 'transformer', 'high'); print('expert 1 chargé', round(time.time() - t0), 's', flush=True); S = []
for j in JOBS:
    f1 = f"{OUT}/etape1_{j['out']}.pt"
    if os.path.exists(f1):   # partie 1 déjà faite lors d'une session qui a planté
        d1 = torch.load(f1); sch = copy.deepcopy(pipe.scheduler); sch.set_timesteps(STEPS, device='cuda')
        S.append({'out': j['out'], 'lat': d1['lat'], 'cond': d1['cond'], 'sch': sch, 'i': d1['i'], 'resume': True}); print('1/2 repris', j['out'], flush=True); continue
    t = time.time(); urllib.request.urlretrieve(j['url'], '/tmp/in.jpg'); img = Image.open('/tmp/in.jpg').convert('RGB').resize((W_, H_), Image.LANCZOS)
    sch = copy.deepcopy(pipe.scheduler); sch.set_timesteps(STEPS, device='cuda')
    with torch.no_grad():
        im = pipe.video_processor.preprocess(img, height=H_, width=W_).to('cuda', dtype=torch.float32)
        lat, cond = pipe.prepare_latents(im, 1, pipe.vae.config.z_dim, H_, W_, NF, torch.float32, 'cuda', torch.Generator('cuda').manual_seed(7))[:2]
    st = {'out': j['out'], 'lat': lat, 'cond': cond, 'sch': sch, 'i': 0}; step_loop(m, st, False); S.append(st)
    torch.save({k: st[k] for k in ('lat', 'cond', 'i')}, f"{OUT}/etape1_{j['out']}.pt")   # sauvegarde dans Drive : si ça plante, la partie 1 n'est pas à refaire
    print('1/2', j['out'], round(time.time() - t), 's', flush=True)
del m; pipe.transformer = None; gc.collect(); torch.cuda.empty_cache()
# 3) expert 2 (détails) pour tous les clips, puis décodage
m = expert('Low', 'transformer_2', 'low'); print('expert 2 chargé', round(time.time() - t0), 's', flush=True)
for st in S:
    t = time.time(); step_loop(m, st, True)
    with torch.no_grad():
        lat = st['lat'].to('cuda', pipe.vae.dtype); c = pipe.vae.config
        lat = lat / (1.0 / torch.tensor(c.latents_std).view(1, c.z_dim, 1, 1, 1).to(lat)) + torch.tensor(c.latents_mean).view(1, c.z_dim, 1, 1, 1).to(lat)
        fr = pipe.video_processor.postprocess_video(pipe.vae.decode(lat, return_dict=False)[0], output_type='np')[0]
    d = '/tmp/fr'; os.makedirs(d, exist_ok=True); [os.remove(f'{d}/{f}') for f in os.listdir(d)]
    for i, f in enumerate(fr):
        Image.fromarray((np.clip(f, 0, 1) * 255).astype('uint8')).resize((1108, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)).crop((14, 0, 1094, 1920)).save(f'{d}/{i:04d}.png')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '16', '-i', f'{d}/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f"{OUT}/{st['out']}.mp4"], check=True)
    print('2/2', st['out'], round(time.time() - t), 's', flush=True); torch.cuda.empty_cache()
    try: os.remove(f"{OUT}/etape1_{st['out']}.pt")
    except Exception: pass
print('✅ FINI :', len(S), 'clips en', round((time.time() - t0) / 60), 'min. Ils sont sur ton Drive (tcs_colab) : dis juste « fini » à Claude.', flush=True)
