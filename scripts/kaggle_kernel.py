# Runs on Kaggle's free T4: same Wan 2.2 TI2V-5B settings as the GitHub runners (12 steps, CFG 3, 49 frames 480x832), then 1080x1920.
import subprocess, sys, json, os, urllib.request, time
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate', 'sentencepiece', 'ftfy', 'imageio', 'imageio-ffmpeg'], check=False)
import torch, numpy as np
from PIL import Image, ImageFilter
from diffusers import WanImageToVideoPipeline
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
JOBS = __JOBS__
log = open('/kaggle/working/log.txt', 'a')
def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
L('gpu', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')
import gc
NEG = 'color bleeding, smeared colors, color shift, oversaturated, blurry, deformed face, extra fingers, sliding feet, morphing, flicker, 3D render, thick outlines, text, watermark'
pipe = WanImageToVideoPipeline.from_pretrained('Wan-AI/Wan2.2-TI2V-5B-Diffusers', torch_dtype=torch.float16, low_cpu_mem_usage=True)
# memory: encode every prompt once on GPU, then drop the big text encoder (it caused the out-of-memory crash)
pipe.text_encoder.to('cuda:1' if torch.cuda.device_count() > 1 else 'cuda'); EMB = {}
with torch.no_grad():
    for j in JOBS:
        pe, ne = pipe.encode_prompt(prompt=j['prompt'], negative_prompt=NEG, do_classifier_free_guidance=True, device=pipe.text_encoder.device)
        EMB[j['out']] = (pe.to('cpu'), ne.to('cpu'))
pipe.text_encoder = None; gc.collect(); torch.cuda.empty_cache()
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
L('loaded, prompts encoded', len(EMB))
for j in JOBS:
    t = time.time()
    try:
        urllib.request.urlretrieve(j['url'], '/tmp/in.jpg')
        w_, h_ = j.get('w', 480), j.get('h', 832)   # 704x1280 = résolution native de Wan 2.2 TI2V-5B (moins de couleurs qui bavent)
        img = Image.open('/tmp/in.jpg').convert('RGB').resize((w_, h_), Image.LANCZOS)
        pe, ne = EMB[j['out']]
        fr = pipe(image=img, prompt_embeds=pe.to('cuda'), negative_prompt_embeds=ne.to('cuda'), width=w_, height=h_, num_frames=j.get('frames', 49), num_inference_steps=j.get('steps', 12), guidance_scale=j.get('cfg', 3.0),
                  generator=torch.Generator().manual_seed(7)).frames[0]
        d = '/tmp/fr'; os.makedirs(d, exist_ok=True)
        for i, f in enumerate(fr):
            a = np.asarray(f); a = (a * 255).round().astype('uint8') if a.dtype != np.uint8 else a
            im_ = Image.fromarray(a).resize((1108, 1920), Image.LANCZOS)
            im_ = im_.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)) if w_ < 600 else im_   # pas d'accentuation en 720p (elle crée des halos)
            im_.crop((14, 0, 1094, 1920)).save(f'{d}/{i:04d}.png')
        subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{d}/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f"/kaggle/working/{j['out']}.mp4"], check=True)
        L('ok', j['out'], round(time.time() - t), 's'); del fr; gc.collect(); torch.cuda.empty_cache()
    except Exception as e:
        L('err', j['out'], repr(e)[:300])
# r2
# r3
# go
