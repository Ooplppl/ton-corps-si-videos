"""Test: Wan 2.2 TI2V-5B (FastWan, 3 steps) image->video on a free GitHub CPU runner."""
import time, os, json, sys, gc, torch
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video, load_image
torch.set_num_threads(os.cpu_count())
log = open('logs/cpu_wan.txt', 'a')
def L(*a): print(*a, file=log, flush=True); print(*a, flush=True)
M = os.environ.get('WAN', 'FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers')
t0 = time.time()
repo = os.environ['GITHUB_REPOSITORY']
J = json.load(open('prompts/eureka.json'))
name = sys.argv[1]; v = J['videos'][name]
W, H, NF = int(os.environ.get('W', 480)), int(os.environ.get('H', 832)), int(os.environ.get('NF', 49))
pipe = WanImageToVideoPipeline.from_pretrained(M, torch_dtype=torch.bfloat16)
pipe.vae.enable_tiling()
L('loaded', round(time.time() - t0))
with torch.no_grad():
    pe, ne = pipe.encode_prompt(prompt=v['prompt'], negative_prompt='', do_classifier_free_guidance=False, device='cpu')
pipe.text_encoder = None; gc.collect()
L('encoded', round(time.time() - t0))
img = load_image(f"https://raw.githubusercontent.com/{repo}/main/{v['image']}").convert('RGB').resize((W, H))
t1 = time.time()
fr = pipe(image=img, prompt_embeds=pe, width=W, height=H, num_frames=NF, num_inference_steps=int(os.environ.get('STEPS', 3)),
          guidance_scale=1.0, generator=torch.Generator().manual_seed(7)).frames[0]
L('generated', name, round(time.time() - t1), 's')
os.makedirs('videos/cputest', exist_ok=True)
import numpy as np, subprocess
from PIL import Image
os.makedirs('/tmp/fr', exist_ok=True)
for i, f in enumerate(fr):
    a = np.asarray(f); a = (a * 255).round().astype('uint8') if a.dtype != np.uint8 else a
    Image.fromarray(a).save(f'/tmp/fr/{i:04d}.png')
del pipe; gc.collect()
# anime upscaler (Real-ESRGAN animevideo v3) then 1080x1920
import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
from spandrel import ModelLoader
m = ModelLoader().load_from_file('/tmp/realesr-animevideov3.pth').eval()
os.makedirs('/tmp/up', exist_ok=True)
t2 = time.time()
for i in range(len(fr)):
    im = np.asarray(Image.open(f'/tmp/fr/{i:04d}.png').convert('RGB')).astype(np.float32) / 255
    with torch.no_grad():
        o = m(torch.from_numpy(im).permute(2, 0, 1)[None])[0].clamp(0, 1).permute(1, 2, 0).numpy()
    Image.fromarray((o * 255).round().astype('uint8')).resize((1080, 1920), Image.LANCZOS).save(f'/tmp/up/{i:04d}.png')
L('upscaled', round(time.time() - t2), 's')
subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '24', '-i', '/tmp/fr/%04d.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'videos/cputest/{name}_wan576.mp4'])
subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '24', '-i', '/tmp/up/%04d.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'videos/cputest/{name}_wan576up.mp4'])
L('total', round(time.time() - t0))
# r2
# r3
