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
pipe = WanImageToVideoPipeline.from_pretrained('Wan-AI/Wan2.2-TI2V-5B-Diffusers', torch_dtype=torch.float16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
NEG = 'color bleeding, color shift, oversaturated, blurry, deformed, morphing, flicker, 3D render, thick outlines'
for j in JOBS:
    t = time.time()
    try:
        urllib.request.urlretrieve(j['url'], '/tmp/in.jpg')
        img = Image.open('/tmp/in.jpg').convert('RGB').resize((480, 832), Image.LANCZOS)
        fr = pipe(image=img, prompt=j['prompt'], negative_prompt=NEG, width=480, height=832, num_frames=49, num_inference_steps=12, guidance_scale=3.0,
                  generator=torch.Generator().manual_seed(7)).frames[0]
        d = '/tmp/fr'; os.makedirs(d, exist_ok=True)
        for i, f in enumerate(fr):
            a = np.asarray(f); a = (a * 255).round().astype('uint8') if a.dtype != np.uint8 else a
            Image.fromarray(a).resize((1108, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)).crop((14, 0, 1094, 1920)).save(f'{d}/{i:04d}.png')
        subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{d}/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f"/kaggle/working/{j['out']}.mp4"], check=True)
        L('ok', j['out'], round(time.time() - t), 's')
    except Exception as e:
        L('err', j['out'], repr(e)[:300])
# r2
# r3
# go
