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
export_to_video(fr, f'videos/cputest/{name}_wan.mp4', fps=24)
L('total', round(time.time() - t0))
# r2
