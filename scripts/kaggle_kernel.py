import subprocess, sys, json, os, time, traceback
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', 'diffusers', 'transformers', 'accelerate', 'sentencepiece', 'imageio', 'imageio-ffmpeg'], check=False)
import torch
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image
JOBS = __JOBS__
NEG = 'worst quality, inconsistent motion, blurry, jittery, distorted, deformed face, extra limbs, text, watermark'
log = open('/kaggle/working/run.txt', 'w')
print('gpu', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none', file=log, flush=True)
if not torch.cuda.is_available():
    print('NO GPU - stop', file=log, flush=True); sys.exit(0)
pipe = LTXImageToVideoPipeline.from_pretrained('Lightricks/LTX-Video', torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()
for j in JOBS:
    t = time.time()
    try:
        img = load_image(j['url']).convert('RGB').resize((480, 832))
        fr = pipe(image=img, prompt=j['prompt'], negative_prompt=NEG, width=480, height=832, num_frames=97,
                  num_inference_steps=40, guidance_scale=3.0, generator=torch.Generator().manual_seed(7)).frames[0]
        export_to_video(fr, f"/kaggle/working/{j['out']}.mp4", fps=24)
        print('ok', j['out'], round(time.time() - t), file=log, flush=True)
    except Exception:
        print('err', j['out'], traceback.format_exc()[-800:], file=log, flush=True)
