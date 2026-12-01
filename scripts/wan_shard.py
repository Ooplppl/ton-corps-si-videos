"""Animate a list of shots with Wan 2.2 TI2V-5B (FastWan, 3 steps) on a free CPU runner, then anime-upscale to 1080x1920."""
import os, sys, json, time, gc, glob, subprocess, torch, numpy as np
from PIL import Image
from diffusers import WanImageToVideoPipeline
import imageio_ffmpeg
START = time.time() - float(open('/proc/uptime').read().split()[0])  # runner VM boot = job start
if time.time() - START > 3.3 * 3600:  # job too old to finish another clip before the 350-min timeout
    print('job too old, stop', flush=True); sys.exit(0)
FF = imageio_ffmpeg.get_ffmpeg_exe()
torch.set_num_threads(os.cpu_count())
batch, names = sys.argv[1], sys.argv[2].split(',')
sh = lambda c: subprocess.run(c, shell=True)
# Priority mode: if prompts/priority.txt exists, ignore the assigned shots and claim the next missing shots
# of the most urgent video (claims/<batch>_<shot> files pushed to git, so two runners never take the same shot).
if os.path.exists('prompts/priority.txt') and not os.environ.get('NOPRI'):
    sh('git config user.email "actions@github.com"; git config user.name "anim-bot"')
    for attempt in range(12):
        sh('git fetch -q origin main && git reset -q --hard origin/main')
        pri = [b.strip() for b in open('prompts/priority.txt') if b.strip()]
        now = time.time(); pick = []
        for b in pri:
            Jb = json.load(open(f'prompts/{b}.json'))
            for n in sorted(Jb.get('videos', {})):
                c = f'claims/{b}_{n}'
                fresh = os.path.exists(c) and now - float(open(c).read().strip() or 0) < 3 * 3600
                if not os.path.exists(f'videos/{b}/{n}.mp4') and os.path.exists(f'images/{b}/{n}.jpg') and not fresh:
                    pick.append((b, n))
            if pick: pick = pick[:1]; break
        if not pick: print('nothing left to animate'); sys.exit(0)
        os.makedirs('claims', exist_ok=True)
        for b, n in pick: open(f'claims/{b}_{n}', 'w').write(str(now))
        sh('git add claims && git commit -qm "claim ' + ' '.join(f'{b}/{n}' for b, n in pick) + '"')
        if sh('git push -q').returncode == 0: break
        time.sleep(3 + attempt * 2)
    batch, names = pick[0][0], [n for _, n in pick]
    print('claimed', batch, names, flush=True)
J = json.load(open(f'prompts/{batch}.json'))
os.makedirs('logs', exist_ok=True); os.makedirs(f'videos/{batch}', exist_ok=True)
log = open(f'logs/wan_{batch}_{names[0]}.txt', 'w')
def L(*a): print(*a, file=log, flush=True); print(*a, flush=True)
W, H, NF = 480, 832, int(os.environ.get('NF', 49))
MODEL = J.get('model', 'FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers'); STEPS = int(J.get('steps', 3)); CFG = float(J.get('cfg', 1.0))
pipe = WanImageToVideoPipeline.from_pretrained(MODEL, torch_dtype=torch.bfloat16)
pipe.vae.enable_tiling()
te = pipe.text_encoder
embeds = {}
with torch.no_grad():
    for n in names:
        embeds[n] = pipe.encode_prompt(prompt=J['videos'][n]['prompt'], negative_prompt=J.get('neg', 'color bleeding, color shift, oversaturated, blurry, deformed, morphing, flicker, 3D render, thick outlines'), do_classifier_free_guidance=CFG > 1, device='cpu')
pipe.text_encoder = None; del te; gc.collect()
from spandrel import ModelLoader
up = ModelLoader().load_from_file('/tmp/av3.pth').eval()
for n in names:
    t = time.time()
    try:
        import hashlib; h0 = hashlib.md5(open(J['videos'][n]['image'], 'rb').read()).hexdigest()
        img = Image.open(J['videos'][n]['image']).convert('RGB').resize((W, H), Image.LANCZOS)
        pe, ne = embeds[n]
        fr = pipe(image=img, prompt_embeds=pe, negative_prompt_embeds=ne if CFG > 1 else None, width=W, height=H, num_frames=NF, num_inference_steps=STEPS, guidance_scale=CFG,
                  generator=torch.Generator().manual_seed(7)).frames[0]
        d = f'/tmp/up_{n}'; os.makedirs(d, exist_ok=True)
        for i, f in enumerate(fr):
            a = np.asarray(f); a = (a * 255).round().astype('uint8') if a.dtype != np.uint8 else a
            if J.get('upscale', 'esrgan') == 'esrgan':
                x = torch.from_numpy(a.astype(np.float32) / 255).permute(2, 0, 1)[None]
                with torch.no_grad(): o = up(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
                im = Image.fromarray((o * 255).round().astype('uint8'))
            else:
                from PIL import ImageFilter
                im = Image.fromarray(a).resize((1108, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
            im.resize((1108, 1920), Image.LANCZOS).crop((14, 0, 1094, 1920)).save(f'{d}/{i:04d}.png')
        subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{d}/%04d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f'videos/{batch}/{n}.mp4'], check=True)
        L('ok', n, round(time.time() - t), 's')
        # save each clip right away, so a job timeout never loses finished clips
        sh('git config user.email "actions@github.com"; git config user.name "anim-bot"')
        sh('git stash -q -u; git pull --rebase -q; git stash pop -q')
        ip = J['videos'][n]['image']
        if not os.path.exists(ip) or hashlib.md5(open(ip, 'rb').read()).hexdigest() != h0:
            L('image changed since start, clip dropped', n); os.remove(f'videos/{batch}/{n}.mp4'); continue
        sh(f'git add videos/{batch}/{n}.mp4 && git commit -qm "anim {batch} {n}"')
        for _ in range(8):
            if sh('git pull --rebase -q && git push -q').returncode == 0: break
            time.sleep(7)
    except Exception as e:
        L('err', n, repr(e)[:300])
# go
# priority mode: one shot per claim, then claim the next one while the job still has time
if os.path.exists('prompts/priority.txt') and not os.environ.get('NOPRI') and time.time() - START < 4 * 3600:
    os.execv(sys.executable, [sys.executable] + sys.argv)
# run 2026-12-01T17:37:59
