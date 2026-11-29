"""Test: image->video with LTX-Video on a plain GitHub CPU runner (no GPU, free)."""
import time, os, json, sys, torch, gc
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image
torch.set_num_threads(os.cpu_count())
t0 = time.time()
log = open('logs/cpu_ltx.txt', 'w')
def L(*a): print(*a, file=log, flush=True); print(*a, flush=True)
L('cpus', os.cpu_count())
pipe = LTXImageToVideoPipeline.from_pretrained('Lightricks/LTX-Video', torch_dtype=torch.bfloat16)
L('loaded', round(time.time() - t0))
repo = os.environ['GITHUB_REPOSITORY']
J = json.load(open('prompts/eureka.json'))
name = sys.argv[1]
v = J['videos'][name]
img = load_image(f"https://raw.githubusercontent.com/{repo}/main/{v['image']}").convert('RGB').resize((384, 672))
t1 = time.time()
fr = pipe(image=img, prompt=v['prompt'], negative_prompt='worst quality, inconsistent motion, blurry, jittery, distorted',
          width=384, height=672, num_frames=49, num_inference_steps=int(os.environ.get('STEPS', 20)), guidance_scale=3.0,
          generator=torch.Generator().manual_seed(7)).frames[0]
L('generated', round(time.time() - t1), 's')
os.makedirs('videos/cputest', exist_ok=True)
export_to_video(fr, f'videos/cputest/{name}.mp4', fps=24)
L('total', round(time.time() - t0))

# v2
# v3
