"""Free image->video through public Hugging Face Spaces (ZeroGPU). videos: {name: {image, prompt}} in prompts/*.json"""
import os, json, glob, shutil, time
from gradio_client import Client, handle_file
repo = os.environ.get('GITHUB_REPOSITORY', '')
tok = os.environ.get('HF_TOKEN') or None
log = open('logs/hfvid.txt', 'a')
SPACES = [('zerogpu-aoti/wan2-2-fp8da-aoti-faster', 'wan22'), ('multimodalart/wan2-1-fast', 'wan21'), ('Lightricks/ltx-video-distilled', 'ltx')]
def run(sp, kind, img, pr, dur):
    c = Client(sp, token=tok, verbose=False) if tok else Client(sp, verbose=False)
    if kind == 'wan22':
        r = c.predict(input_image=handle_file(img), prompt=pr, steps=6, duration_seconds=dur, api_name='/generate_video')
    elif kind == 'wan21':
        r = c.predict(input_image=handle_file(img), prompt=pr, height=896, width=512, duration_seconds=dur, api_name='/generate_video')
    else:
        r = c.predict(prompt=pr, negative_prompt='worst quality, inconsistent motion, blurry, jittery, distorted', input_image_filepath=handle_file(img),
                      input_video_filepath=None, height_ui=896, width_ui=512, mode='image-to-video', duration_ui=dur, ui_frames_to_use=9,
                      seed_ui=42, randomize_seed=False, ui_guidance_scale=1, improve_texture_flag=True, api_name='/image_to_video')
    v = r[0] if isinstance(r, (list, tuple)) else r
    if isinstance(v, dict): v = v.get('video') or v.get('path')
    return v
for pf in sorted(glob.glob('prompts/' + os.environ.get('BATCH', '*') + '.json')):
    b = os.path.splitext(os.path.basename(pf))[0]
    J = json.load(open(pf))
    for name, v in J.get('videos', {}).items():
        out = f'videos/{b}/{name}.mp4'
        if os.path.exists(out): continue
        os.makedirs(f'videos/{b}', exist_ok=True)
        img = f'https://raw.githubusercontent.com/{repo}/main/' + v['image']
        for sp, kind in SPACES:
            try:
                t = time.time()
                p = run(sp, kind, img, v['prompt'], v.get('dur', 3.5))
                shutil.copy(p, out); print('ok', out, sp, round(time.time() - t), 's', file=log, flush=True); break
            except Exception as e:
                print('err', sp, repr(e)[:300], file=log, flush=True)
# r2
