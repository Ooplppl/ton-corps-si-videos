"""Animation « par poses » (comme un dessin animé 2D) : décor + personnage découpé en plusieurs poses générées,
enchaînées en code (cycle de marche, geste aller-retour), avec rebond, étirement et léger mouvement de caméra.
Aucune IA vidéo : pas de couleurs qui bavent, pas de visage déformé.
usage : python3 scripts/pose_anim.py walk  images/tcspz/bg_street.jpg images/tcspz/walkA.jpg,walkC.jpg,walkB.jpg,walkC.jpg out.mp4 [secondes]
        python3 scripts/pose_anim.py gesture bg.jpg poseRepos.jpg,poseGeste.jpg out.mp4 [secondes]"""
import sys, os, math, subprocess, numpy as np
from PIL import Image
W, H, FPS = 1080, 1920, 30
CACHE = os.path.expanduser('~/.cache/pose_cut'); os.makedirs(CACHE, exist_ok=True)
_S = None
def cut(p):
    """character on a plain background -> RGBA cutout, trimmed (cached)"""
    global _S
    c = os.path.join(CACHE, os.path.basename(p) + '.png')
    if os.path.exists(c): return Image.open(c)
    from rembg import remove, new_session
    _S = _S or new_session('isnet-anime')
    o = remove(Image.open(p).convert('RGB'), session=_S); o = o.crop(o.getbbox()); o.save(c); return o
def bg_frame(bg, t, dx=0.0, zoom=1.12):
    w, h = int(W * zoom), int(H * zoom); b = bg.resize((w, h), Image.LANCZOS)
    x = int((w - W) / 2 + dx); y = int((h - H) / 2)
    return b.crop((x, y, x + W, y + H))
def paste(f, im, cx, base_y, height, sx=1.0, sy=1.0, rot=0.0):
    s = height / im.height; w, h = max(1, int(im.width * s * sx)), max(1, int(im.height * s * sy))
    p = im.resize((w, h), Image.LANCZOS)
    if rot: p = p.rotate(rot, resample=Image.BICUBIC, expand=True)
    f.alpha_composite(p, (int(cx - p.width / 2), int(base_y - p.height)))
def render(mode, bgp, poses, out, dur=3.0):
    bg = Image.open(bgp).convert('RGBA'); P = [cut(p) for p in poses]; n = int(dur * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        if mode == 'walk':   # cycle de 4 poses à 8 poses/s, le perso traverse l'écran, le décor défile un peu (parallaxe)
            k = int(t * 8) % len(P); ph = (t * 8) % 1
            x = -250 + (W + 500) * t / dur
            bob = -22 * abs(math.sin(math.pi * (t * 4)))             # monte au passage, descend au contact
            f = bg_frame(bg, t, dx=-55 + 110 * t / dur)
            paste(f, P[k], x, H * .86 + bob, H * .55, sx=1 + .02 * math.sin(t * 25), sy=1 - .02 * math.sin(t * 25))
        else:                # geste : repos -> geste -> repos, avec anticipation et rebond
            cyc = 1.4; u = (t % cyc) / cyc; k = 1 if .25 < u < .75 else 0
            sq = 1 + .05 * math.sin(2 * math.pi * u * 2)
            f = bg_frame(bg, t, zoom=1.12 + .03 * t / dur)
            paste(f, P[k] if len(P) > 1 else P[0], W / 2, H * .9, H * .62, sx=2 - sq, sy=sq, rot=1.5 * math.sin(2 * math.pi * u))
        ff.stdin.write(np.asarray(f.convert('RGB')).tobytes())
    ff.stdin.close(); ff.wait(); print('ok', out)
if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 3.0)
