"""Hoquet test v5 - flat-vector AI assets (tcsf) + virtual camera with parallax, zoom-through transitions,
micro-events every ~0.5 s (blinks, sparkles, pops, icons in circles), small subtitles. Voice/audio from hoquet14."""
import sys, math, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/tcs')
import hoquet14 as Hq
from hoquet14 import W, H, FPS, clamp01, back_out, pop, sine_io, w, hook_title, F, WORDS
from PIL import Image, ImageDraw, ImageFilter
D = '/home/claude/ton-corps-si-videos/images/tcsf/'
T_HOOK, T_CLOSE, T_CONTR, T_COUP, T_END = Hq.T_HOOK, Hq.T_CLOSE, Hq.T_CONTR, Hq.T_COUP, Hq.T_END
LUNG_T, DOME_T, EYES_T = Hq.LUNG_T, Hq.DOME_T, Hq.EYES_T
YEL, NIGHT, WHITE = (247, 228, 119), (30, 11, 70), (255, 255, 255)

def plate(name, extra=1.25):
    im = Image.open(D + name + '.jpg').convert('RGB'); s = max(W / im.width, H / im.height) * extra
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
def cut(name, h):
    im = np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(int)
    g = (im[..., 1] - np.maximum(im[..., 0], im[..., 2]) > 38).astype(np.uint8)
    ff = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
    for p in [(0, 0), (g.shape[1] - 1, 0), (0, g.shape[0] - 1), (g.shape[1] - 1, g.shape[0] - 1), (g.shape[1] // 2, 0), (g.shape[1] // 2, g.shape[0] - 1)]:
        if g[p[1], p[0]] == 1: cv2.floodFill(g, ff, p, 2)
    a = np.where(g == 2, 0, 255).astype(np.uint8); a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgb = im.copy(); gr = rgb[..., 1] > np.maximum(rgb[..., 0], rgb[..., 2]); rgb[..., 1] = np.where(gr, np.maximum(rgb[..., 0], rgb[..., 2]), rgb[..., 1])
    o = Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a])); o = o.crop(o.getbbox())
    return o.resize((max(1, int(o.width * h / o.height)), h), Image.LANCZOS)
def blinked(spr):
    """closed-eyes copy: white eye blobs (+ pupils) filled with the surrounding colour, then a dark lid line"""
    a = np.array(spr).astype(np.int32); rgb = a[..., :3]; al = a[..., 3] > 200
    white = ((rgb.min(-1) > 215) & al).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white)
    o = spr.copy(); d = ImageDraw.Draw(o)
    for i in range(1, n):
        x, y, ww, hh, ar = st[i]
        if ar < 0.0015 * spr.width * spr.height or ww > spr.width * .4: continue
        ring = cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8), iterations=3) & ~cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8), iterations=2) & al
        rc = rgb[ring.astype(bool)]; rc = rc[rc.min(-1) < 200]
        col = tuple(int(v) for v in np.median(rc, 0)) if len(rc) else (255, 140, 40)
        d.ellipse((x - 6, y - 6, x + ww + 6, y + hh + 6), fill=col + (255,))
        cy = y + hh * .55; d.arc((x, cy - hh * .35, x + ww, cy + hh * .35), 10, 170, fill=(40, 20, 40, 255), width=max(4, hh // 9))
    return o

# ---------------------------------------------------------------- assets
ROOM, BODY = plate('fp_room'), plate('fp_body')
def _dark():
    y = np.linspace(0, 1, int(H * 1.25))[:, None]; top = np.array([18, 6, 40]); bot = np.array([70, 14, 110])
    g = (top + (bot - top) * y ** 1.3)[:, None, :] * np.ones((1, int(W * 1.25), 1)); return Image.fromarray(g.astype(np.uint8))
DARK = _dark()
BOY = cut('ref_BOY', 1150); BOYH = cut('f_boy_hic', 1150); BOYB = cut('f_boy_blink', 1150)
LUNGS = cut('f_lungs', 760); DOME = cut('ref_DOME', 330); DOMEF = cut('f_dome_face', 330); DOMES = cut('f_dome_squash', 300)
DOMEFB = blinked(DOMEF)
HEADI = BOYH.crop((0, 0, BOYH.width, int(BOYH.height * .62)))

# ---------------------------------------------------------------- virtual camera
class Cam:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
def put(f, cam, spr, wx, wy, depth=1.0, sx=1.0, sy=1.0, rot=0.0, anchor='center', alpha=1.0):
    """world point (wx, wy) seen by cam; depth<1 = farther (moves/zooms less) -> parallax"""
    z = 1 + (cam.z - 1) * depth
    X = W / 2 + (wx - cam.x * depth - W / 2 * (1 - depth)) * z; Y = H / 2 + (wy - cam.y * depth - H / 2 * (1 - depth)) * z
    sx, sy = sx * z, sy * z
    if sx <= .01 or sy <= .01 or alpha <= 0: return
    im = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    ox = X - im.width / 2; oy = Y - im.height / 2 if anchor == 'center' else Y - im.height
    if ox > W or oy > H or ox + im.width < 0 or oy + im.height < 0: return
    f.alpha_composite(im, (int(ox), int(oy))) if ox >= 0 and oy >= 0 else f.paste(im, (int(ox), int(oy)), im)
def back(f, cam, pl, depth=.45):
    z = 1 + (cam.z - 1) * depth; im = pl.resize((int(pl.width * z), int(pl.height * z)), Image.BILINEAR)
    x = (im.width - W) / 2 + (cam.x - W / 2) * depth * z; y = (im.height - H) / 2 + (cam.y - H / 2) * depth * z
    x = min(max(x, 0), im.width - W); y = min(max(y, 0), im.height - H)
    f.paste(im.crop((int(x), int(y), int(x) + W, int(y) + H)), (0, 0))

# ---------------------------------------------------------------- code effects (flat, like the refs)
def sparkle_burst(f, x, y, t, t0, r0=150, n=14, col=YEL):
    u = (t - t0) / .7
    if not 0 <= u < 1: return
    d = ImageDraw.Draw(f); e = 1 - (1 - u) ** 3
    for i in range(n):
        a = 2 * math.pi * i / n + .3 * (i % 2); r = r0 + 170 * e * (1 + .25 * (i % 3)); s = 9 * (1 - u) + 3
        for k in range(3):
            rr = r - k * 26; d.ellipse((x + rr * math.cos(a) - s, y + rr * math.sin(a) - s, x + rr * math.cos(a) + s, y + rr * math.sin(a) + s), fill=col)
def dots_ambient(f, t, seed, col=YEL, n=26):
    rng = np.random.RandomState(seed); d = ImageDraw.Draw(f)
    for i in range(n):
        x, y, r, ph = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(0, 6.3)
        k = .5 + .5 * math.sin(t * 2.2 + ph); d.ellipse((x - r * k, (y - 10 * t) % H - r * k, x + r * k, (y - 10 * t) % H + r * k), fill=col)
def shock_lines(f, x, y, t, t0, r0, col=WHITE, n=10):
    u = (t - t0) / .45
    if not 0 <= u < 1: return
    d = ImageDraw.Draw(f); e = 1 - (1 - u) ** 2
    for i in range(n):
        a = 2 * math.pi * i / n + .15; r1 = r0 + 120 * e; L = 80 * (1 - u)
        d.line((x + r1 * math.cos(a), y + r1 * math.sin(a), x + (r1 + L) * math.cos(a), y + (r1 + L) * math.sin(a)), fill=col, width=12)
def pill(f, text, x, y, t0, t, size=62, bg=YEL, fg=(40, 14, 60)):
    k = pop(t, t0, 9)
    if k <= 0: return
    d = ImageDraw.Draw(f); ft = F(size * k); tw = d.textlength(text, font=ft); pw, ph = tw + 64 * k, size * 1.55 * k
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=ph / 2, fill=bg); d.text((x - tw / 2, y - ph / 2 + size * .16 * k), text, font=ft, fill=fg)
def bubble(f, text, x, y, t0, t, t1=99, size=64):
    if t < t0 or t > t1: return
    k = pop(t, t0, 8) * (1 - clamp01((t - t1 + .15) / .15))
    if k <= 0: return
    d = ImageDraw.Draw(f); ft = F(size * k); tw = d.textlength(text, font=ft); pw, ph = tw + 50 * k, size * 1.6 * k
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=ph * .4, fill=WHITE)
    d.polygon([(x - 30 * k, y + ph / 2 - 3), (x - 6 * k, y + ph / 2 - 3), (x - 44 * k, y + ph / 2 + 34 * k)], fill=WHITE)
    d.text((x - tw / 2, y - ph / 2 + size * .18 * k), text, font=ft, fill=(40, 14, 60))
def icon_circle(f, spr, x, y, r, t0, t, ring=(150, 90, 255), line_from=None):
    k = pop(t, t0, 9)
    if k <= 0: return
    d = ImageDraw.Draw(f)
    if line_from:
        n = int(10 * clamp01((t - t0) * 3))
        for i in range(n):
            u = (i + .5) / 10; d.ellipse((line_from[0] + (x - line_from[0]) * u - 6, line_from[1] + (y - line_from[1]) * u - 6, line_from[0] + (x - line_from[0]) * u + 6, line_from[1] + (y - line_from[1]) * u + 6), fill=YEL)
    R = r * k; d.ellipse((x - R, y - R, x + R, y + R), fill=(40, 16, 90), outline=ring, width=int(14 * k))
    s = spr.resize((int(R * 1.5), int(R * 1.5 * spr.height / spr.width)), Image.BILINEAR)
    m = Image.new('L', s.size, 0); ImageDraw.Draw(m).ellipse((s.width / 2 - R + 14, 0 + 10, s.width / 2 + R - 14, 2 * R - 18), fill=255)
    a = Image.fromarray(np.minimum(np.array(s.getchannel('A')), np.array(m))); s.putalpha(a)
    f.alpha_composite(s, (int(x - s.width / 2), int(y - R + 10)))
def subtitle(f, t):
    cur = [x for x in WORDS if x[2] <= t]
    if not cur or t > cur[-1][2] + .6: return
    li = cur[-1][0]; line = [x for x in WORDS if x[0] == li]; k = line.index(cur[-1]); g = k // 2 * 2
    txt = ' '.join(x[1] for x in line[g:g + 2]); d = ImageDraw.Draw(f); ft = F(54); tw = d.textlength(txt, font=ft)
    d.text(((W - tw) / 2, H * .735), txt, font=ft, fill=WHITE, stroke_width=5, stroke_fill=(20, 8, 40))

BLINK_B = [1.15, 3.9]; BLINK_D = [6.9, 9.3, 11.0]
def is_blink(t, L): return any(0 <= t - b < .12 for b in L)
JOLTS = [(.62, .6), (w('hoquet'), 1.0)]
def jolt(t, js):
    v = 0.0
    for tj, k in js:
        u = t - tj
        if 0 <= u < .55: v += k * (math.sin(math.pi * clamp01(u / .1)) if u < .1 else math.exp(-(u - .1) * 9) * math.cos((u - .1) * 26) * .4)
    return v
def breath(t): return .5 - .5 * math.cos(2 * math.pi * t / 2.5)

# ---------------------------------------------------------------- shots
ZT = .42   # zoom-through length (s)
def shot_hook(t, f):
    zin = clamp01((t - (T_HOOK - ZT)) / ZT) ** 2.2
    cam = Cam(W / 2, H / 2 + 400 * zin, 1.18 - .16 * sine_io(t / 1.6) + 5.5 * zin)   # slow zoom-out, then dive into the chest
    back(f, cam, ROOM)
    j = jolt(t, JOLTS); hic = any(0 <= t - tj < .45 for tj, k in JOLTS) or t >= w('hoquet')
    spr = BOYH if hic else (BOYB if is_blink(t, BLINK_B) else BOY); br = math.sin(t * 2 * math.pi / 3)
    put(f, cam, spr, W / 2 + 6 * math.sin(t * 1.3), H + 40 - 34 * j + 5 * br, 1.0, 1 + .04 * j, 1 - .06 * j + .006 * br, rot=1.5 * math.sin(t * 1.1), anchor='bottom')
    for tj, k in JOLTS: shock_lines(f, W / 2, 1300, t, tj, 280)
    sparkle_burst(f, W / 2, 1300, t, w('hoquet'), 260)
    if zin < .3:
        hook_title(f, ['POURQUOI TU AS', 'LE HOQUET ?'], t, 1 - clamp01((t - 1.85) / .35))
        bubble(f, 'hic !', W * .74, 880, w('hoquet') + .03, t, T_HOOK - ZT)
def shot_body(t, f):
    u = t - T_HOOK; zout = clamp01((T_CLOSE - t) / ZT); zin = 1 - zout
    dome_w = (W / 2, 1290)
    cam = Cam(W / 2 + (dome_w[0] - W / 2) * zin ** 2, H / 2 + (dome_w[1] - H / 2) * zin ** 2, 1.35 - .3 * sine_io(u / .9) + .05 * sine_io((u - .9) / 6) + 5 * zin ** 2.2)
    back(f, cam, BODY); b = breath(t)
    kl = pop(t, LUNG_T, 10)
    if kl > 0: put(f, cam, LUNGS, W / 2, 800 + 5 * math.sin(t * 1.4), 1.0, kl * (1 + .05 * b), kl * (1 + .07 * b), rot=.8 * math.sin(t * 1.7))
    kd = pop(t, DOME_T, 9)
    if kd > 0:
        face = t >= EYES_T; pulse = 1 + .1 * math.sin(math.pi * clamp01((t - EYES_T) * FPS / 8)) if face else 1
        spr = (DOMEFB if is_blink(t, BLINK_D) else DOMEF) if face else DOME
        put(f, cam, spr, dome_w[0], dome_w[1] + 26 * b, 1.0, kd * pulse * (1 + .03 * b), kd * pulse * (1 - .06 * b), rot=1.2 * math.sin(t * 1.3))
    sparkle_burst(f, W / 2, 1290, t, EYES_T, 170)
    sparkle_burst(f, W / 2, 800, t, LUNG_T + .05, 330, 16, (166, 239, 240))
    # air arrows on each inhale
    if t > LUNG_T + .5 and zin < .2:
        d = ImageDraw.Draw(f); ph = (t % 2.5) / 2.5
        if ph < .5:
            for k in range(3):
                q = (ph * 2 + k / 3) % 1; y = 250 + 230 * q
                d.line([(W / 2 - 34, y - 30), (W / 2, y), (W / 2 + 34, y - 30)], fill=(166, 239, 240), width=14, joint='curve')
    if zin < .2:
        pill(f, 'Poumons', W / 2, 300, LUNG_T + .25, t, 54, (166, 239, 240))
        if t >= EYES_T: pill(f, 'Diaphragme', W / 2, 1600, EYES_T + .08, t)
        if t >= w('respirer') - .1: bubble(f, 'Inspire !', W * .74, 1080, w('respirer'), t, T_CLOSE - ZT, 52)
def shot_close(t, f):
    u = t - T_CLOSE; zarr = 1 - clamp01(u / .35)
    sh = (9 * math.sin(t * 120), 9 * math.cos(t * 97)) if 0 <= t - T_COUP < 4 / FPS else (0, 0)
    cam = Cam(W / 2 + sh[0], H / 2 + sh[1], 1.0 + .07 * sine_io(u / 3) + 2.5 * zarr ** 2)
    back(f, cam, DARK, .3); dots_ambient(f, t, 3)
    b = breath(t); cx, cy = W / 2, 1060
    trem = 6 * math.sin(t * 85) if T_CONTR - .45 < t < T_CONTR else 0
    put(f, cam, LUNGS, W / 2, 430, .8, .85 * (1 + .05 * b), .85 * (1 + .07 * b))
    if t < T_CONTR:
        spr = DOMEFB if is_blink(t, BLINK_D) else DOMEF
        put(f, cam, spr, cx + trem, cy + 16 * b, 1.0, 2.0, 2.0)
    else:
        v = (t - T_CONTR) * FPS; sq = .78 if v < 3 else .78 + .22 * back_out((v - 3) / 12, 2.4)
        put(f, cam, DOMES, cx, cy + 50 * (1 - sq) * 3, 1.0, 1.3 * (2 - sq) ** .4, 1.8 * sq)
    shock_lines(f, cx, cy, t, T_CONTR, 330, (166, 239, 240))
    shock_lines(f, cx, cy - 60, t, T_COUP, 380, YEL, 12); sparkle_burst(f, cx, cy - 60, t, T_COUP, 300)
    if t >= T_COUP: bubble(f, 'HIC !', W * .72, 640, T_COUP + .02, t, 99, 80)
    icon_circle(f, HEADI, W * .2, 1560, 130, T_COUP + .18, t, line_from=(cx - 150, cy + 120))
    pill(f, 'Diaphragme', W / 2, 1530, T_CLOSE + .2, t) if t < T_CONTR else None

def frame(t):
    f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    (shot_hook if t < T_HOOK else shot_body if t < T_CLOSE else shot_close)(t, f)
    for tc in (T_HOOK, T_CLOSE):   # white flash-blend at the end of each dive (2 frames)
        if 0 <= t - tc < 3 / FPS:
            a = int(110 * (1 - (t - tc) * FPS / 3)); f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, a)))
    subtitle(f, t)
    return f.convert('RGB')

if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = [frame(t).resize((216, 384)) for t in ts]
        sh = Image.new('RGB', (216 * len(tiles), 384))
        for k, tl in enumerate(tiles): sh.paste(tl, (216 * k, 0))
        sh.save('/tmp/pp/hf.jpg', quality=85); print('ok')
    else:
        vw = cv2.VideoWriter('/tmp/pp/hf_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
        for i in range(int(T_END * FPS)): vw.write(cv2.cvtColor(np.array(frame(i / FPS)), cv2.COLOR_RGB2BGR))
        vw.release(); Hq.audio('/tmp/pp/hf.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/pp/hf_v.mp4', '-i', '/tmp/pp/hf.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '/home/claude/Hoquet_test_v5.mp4'])
        print('video ok')
