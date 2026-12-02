"""Hoquet v6: AI-animated keyframe clips (videos/hfk1/k1..k6, Wan i2v) + code overlays (title, labels, bubbles,
shock lines, sparkles, subtitles) + gentle camera drift + white flash between shots + voice/pad/SFX from hoquet14."""
import sys, math, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/tcs')
import hoquet14 as Hq, hoquet_f as Hf
from hoquet14 import W, H, FPS, clamp01, w, hook_title
from PIL import Image
R = '/home/claude/ton-corps-si-videos/'
T = Hq
# shot boundaries on the voice
B = [0, T.T_HOOK, T.LUNG_T + 1.6, T.EYES_T + .9, T.T_CLOSE, T.T_CONTR + .5, T.T_END]
CLIP = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6']
def load(n):
    p = f'{R}videos/hfk1/{n}.mp4'
    try:
        cap = cv2.VideoCapture(p); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        if fr: return fr
    except Exception: pass
    return [np.array(Image.open(f'{R}images/tcsh/{n}.jpg').convert('RGB').resize((W, H)))]   # fallback: still keyframe
CL = {n: load(n) for n in CLIP}
def shot_frame(i, t):
    t0, t1 = B[i], B[i + 1]; fr = CL[CLIP[i]]; u = (t - t0) / (t1 - t0)
    k = u * (len(fr) - 1); a = fr[int(k)]; b = fr[min(len(fr) - 1, int(k) + 1)]; m = k - int(k)
    img = (a * (1 - m) + b * m).astype(np.uint8)
    if img.shape[:2] != (H, W): img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    z = 1.0 + .06 * u; sh = (0, 0)
    if i == 5 and 0 <= t - T.T_COUP < 4 / FPS: sh = (10 * math.sin(t * 120), 10 * math.cos(t * 97))
    M = cv2.getRotationMatrix2D((W / 2, H * .55), 0, z); M[0, 2] += sh[0]; M[1, 2] += sh[1]
    return Image.fromarray(cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)).convert('RGBA')
def frame(t):
    i = max(k for k in range(6) if B[k] <= t)
    f = shot_frame(i, t)
    if i == 0:
        for tj, k in Hf.JOLTS: Hf.shock_lines(f, W * .42, 1350, t, tj, 200)
        hook_title(f, ['POURQUOI TU AS', 'LE HOQUET ?'], t, 1 - clamp01((t - 1.85) / .35))
        Hf.bubble(f, 'hic !', W * .7, 1050, w('hoquet') + .03, t, B[1])
    if i == 1: Hf.pill(f, 'Poumons', W / 2, 330, T.LUNG_T + .2, t, 56, (166, 239, 240))
    if i == 2: Hf.pill(f, 'Diaphragme', W / 2, 1700, T.EYES_T + .05, t); Hf.sparkle_burst(f, W / 2, 1150, t, T.EYES_T, 200)
    if i == 3: Hf.bubble(f, 'Inspire !', W * .72, 520, B[3] + .3, t, B[4], 54)
    if i == 4: Hf.shock_lines(f, W / 2, 1350, t, T.T_CONTR, 360, (166, 239, 240))
    if i == 5:
        Hf.shock_lines(f, W / 2, 1300, t, T.T_COUP, 380, Hf.YEL, 12); Hf.sparkle_burst(f, W / 2, 1300, t, T.T_COUP, 300)
        Hf.bubble(f, 'HIC !', W * .7, 760, T.T_COUP + .02, t, 99, 80)
    for tc in B[1:-1]:
        if 0 <= t - tc < 3 / FPS: f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(120 * (1 - (t - tc) * FPS / 3)))))
    Hf.subtitle(f, t)
    return f.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tl = [frame(t).resize((216, 384)) for t in ts]
        s = Image.new('RGB', (216 * len(tl), 384))
        for k, x in enumerate(tl): s.paste(x, (216 * k, 0))
        s.save('/tmp/pp/v6.jpg', quality=85); print('ok', {n: len(v) for n, v in CL.items()})
    else:
        vw = cv2.VideoWriter('/tmp/pp/v6_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
        for k in range(int(T.T_END * FPS)): vw.write(cv2.cvtColor(np.array(frame(k / FPS)), cv2.COLOR_RGB2BGR))
        vw.release(); Hq.audio('/tmp/pp/v6.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/pp/v6_v.mp4', '-i', '/tmp/pp/v6.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                               '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '/home/claude/Hoquet_test_v6.mp4'])
        print('video ok')
