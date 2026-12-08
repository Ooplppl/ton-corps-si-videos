# Wan 2.2 I2V A14B (le « 14B » du tuto) sur Kaggle : GGUF Q4 + LoRA lightx2v 4 étapes sur les 2 experts (8 étapes en tout), 81 images à 16 i/s (5 s).
# Same output format as kaggle_kernel.py (1080x1920 mp4 per job in /kaggle/working).
import subprocess, sys, json, os, urllib.request, time, gc, traceback
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'   # moins de mémoire perdue (le 1er essai a manqué de 0,8 Go)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate', 'peft', 'gguf', 'sentencepiece', 'ftfy', 'imageio', 'imageio-ffmpeg'], check=False)
import torch, numpy as np
from PIL import Image, ImageFilter
from diffusers import WanImageToVideoPipeline, WanTransformer3DModel, GGUFQuantizationConfig
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
JOBS = __JOBS__
log = open('/kaggle/working/log.txt', 'a')
def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
L('gpu', torch.cuda.is_available(), torch.cuda.device_count(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')
BASE = 'Wan-AI/Wan2.2-I2V-A14B-Diffusers'; GG = 'https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF/blob/main/{0}Noise/Wan2.2-I2V-A14B-{0}Noise-Q4_K_M.gguf'
DT = torch.float16
NEG = 'text, letters, watermark, color shift, oversaturated, blurry, deformed, morphing, extra limbs, flicker, 3D render, thick outlines'
t0 = time.time()
def tr(kind, sub):
    return WanTransformer3DModel.from_single_file(GG.format(kind), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=BASE, subfolder=sub, torch_dtype=DT)
try:   # 1) text encoder only (RAM: never hold it together with the two 14B experts)
    pipe = WanImageToVideoPipeline.from_pretrained(BASE, transformer=None, transformer_2=None, torch_dtype=DT)
    L('base loaded', round(time.time() - t0), 's')
except Exception:
    L('err base', traceback.format_exc()[-1500:]); raise SystemExit(0)
pipe.text_encoder.to('cuda'); EMB = {}
with torch.no_grad():
    for j in JOBS:
        pe, ne = pipe.encode_prompt(prompt=j['prompt'], negative_prompt=NEG, do_classifier_free_guidance=True, device='cuda')
        EMB[j['out']] = (pe.to('cpu'), ne.to('cpu'))
pipe.text_encoder = None; gc.collect(); torch.cuda.empty_cache()
L('prompts encoded', len(EMB))
try:   # 2) the two AnimeGen experts, GGUF Q4
    pipe.transformer, pipe.transformer_2 = tr('High', 'transformer'), tr('Low', 'transformer_2')
    L('experts loaded', round(time.time() - t0), 's')
except Exception:
    L('err experts', traceback.format_exc()[-1500:]); raise SystemExit(0)
STEPS, CFG, CFG2 = 12, 3.5, 3.5
try:   # Lightning: 4 steps, no CFG
    pipe.load_lora_weights('lightx2v/Wan2.2-Lightning', weight_name='Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/high_noise_model.safetensors', adapter_name='high')
    pipe.load_lora_weights('lightx2v/Wan2.2-Lightning', weight_name='Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/low_noise_model.safetensors', adapter_name='low', load_into_transformer_2=True)
    pipe.set_adapters(['high', 'low'], adapter_weights=[1.0, 1.0]); STEPS, CFG, CFG2 = 8, 1.0, 1.0; L('lightning lora ok (2 experts)', STEPS)
except Exception:
    L('lightning lora failed, 12 steps', traceback.format_exc()[-600:])
if torch.cuda.device_count() > 1:   # T4 x2 : un expert par GPU, plus de va-et-vient avec la RAM (le 1er essai a planté au 2e clip)
    from accelerate.hooks import add_hook_to_module, AlignDevicesHook
    pipe.transformer.to('cuda:0'); pipe.transformer_2.to('cuda:1'); pipe.vae.to('cuda:1'); gc.collect(); torch.cuda.empty_cache()
    add_hook_to_module(pipe.transformer_2, AlignDevicesHook(execution_device='cuda:1', io_same_device=True))
    _enc, _dec = pipe.vae.encode, pipe.vae.decode   # le VAE vit sur cuda:1 : on y déplace ses entrées puis on ramène le résultat
    def _mv(o, dev):
        if torch.is_tensor(o): return o.to(dev)
        if hasattr(o, 'latent_dist'): o.latent_dist.parameters = o.latent_dist.parameters.to(dev); o.latent_dist.mean = o.latent_dist.mean.to(dev); o.latent_dist.std = o.latent_dist.std.to(dev); o.latent_dist.var = o.latent_dist.var.to(dev); o.latent_dist.logvar = o.latent_dist.logvar.to(dev); return o
        if hasattr(o, 'sample') and torch.is_tensor(o.sample): o.sample = o.sample.to(dev); return o
        if isinstance(o, tuple): return tuple(_mv(x, dev) for x in o)
        return o
    pipe.vae.encode = lambda x, *a, **k: _mv(_enc(x.to('cuda:1'), *a, **k), x.device)
    pipe.vae.decode = lambda z, *a, **k: _mv(_dec(z.to('cuda:1'), *a, **k), z.device)
    L('2 GPU mode')
else:
    pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()
L('steps', STEPS)
for j in JOBS:
    t = time.time()
    try:
        urllib.request.urlretrieve(j['url'], '/tmp/in.jpg')
        img = Image.open('/tmp/in.jpg').convert('RGB').resize((448, 784), Image.LANCZOS)
        pe, ne = EMB[j['out']]
        kw = dict(negative_prompt_embeds=ne.to('cuda')) if CFG > 1 else {}
        fr = pipe(image=img, prompt_embeds=pe.to('cuda'), width=448, height=784, num_frames=81, num_inference_steps=STEPS, guidance_scale=CFG, guidance_scale_2=CFG2,
                  generator=torch.Generator().manual_seed(7), **kw).frames[0]
        d = '/tmp/fr'; os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(f'{d}/{f}')
        for i, f in enumerate(fr):
            a = np.asarray(f); a = (np.nan_to_num(a) * 255).round().clip(0, 255).astype('uint8') if a.dtype != np.uint8 else a
            Image.fromarray(a).resize((1108, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)).crop((14, 0, 1094, 1920)).save(f'{d}/{i:04d}.png')
        subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '16', '-i', f'{d}/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f"/kaggle/working/{j['out']}.mp4"], check=True)
        L('ok', j['out'], round(time.time() - t), 's', 'mean', round(float(np.asarray(fr[0]).mean()), 3)); del fr; gc.collect(); torch.cuda.empty_cache()
    except Exception:
        L('err', j['out'], traceback.format_exc()[-800:])
