import sys, math, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/tcs')
import importlib, rig as RG; importlib.reload(RG)
from rig import Rig, Timeline, compose, preflight, control_sheet, blinks, NAMES
from PIL import Image
sp = Image.open('/tmp/mt/tt_rig.png')
J = {'head': (255, 70), 'neck': (255, 172), 'pelvis': (255, 455), 'l_sho': (178, 245), 'l_elb': (118, 335), 'l_wri': (62, 418),
     'r_sho': (332, 245), 'r_elb': (398, 335), 'r_wri': (462, 418), 'l_hip': (215, 474), 'l_kne': (210, 650), 'l_ank': (195, 830),
     'r_hip': (300, 474), 'r_kne': (310, 650), 'r_ank': (340, 830)}
CUTS = {'head': ((140, 168), (370, 168)), 'l_up': ((165, 168), (176, 430)), 'r_up': ((345, 168), (338, 430)),
        'l_lo': ((60, 296), (175, 374)), 'r_lo': ((456, 296), (341, 374)),
        'l_th': ((150, 472), (255, 472)), 'r_th': ((255, 472), (370, 472)), 'split': ((255, 472), (255, 905)),
        'l_sh': ((150, 650), (255, 650)), 'r_sh': ((255, 650), (370, 650))}
R = Rig(sp, J, cuts=CUTS, eyes={'pos': [(229, 97, 12, 10), (273, 93, 12, 10)], 'skin': (243, 160, 122)})
print('mesh', len(R.V), len(R.T))
REST = {'l_up': 22, 'r_up': -22, 'l_lo': 8, 'r_lo': -8}
tl = Timeline(REST)
# 1) wave (right arm): raise with overshoot, forearm waves on arcs, small pauses
tl.gesture(.4, .45, {'r_up': -128, 'r_lo': -35, 'head': 6}, 'back'); c = tl.end + .05
base = tl.sample_all(c)
for k in range(3): tl.at(c + .16, {**base, 'r_lo': -10}, 'inout').at(c + .32, {**base, 'r_lo': -50}, 'inout'); c += .32
tl.gesture(c + .1, .4, REST, 'cubic', hold=.35); c = tl.end + .15
# 2) point at something on the right (2-bone IK, fixed elbow bend)
G = R.fk(tl.sample_all(c)); up, lo = R.ik_arm('r', (720, 230), G['spine'][0], G['r_up'][1])
tl.gesture(c, .35, {'r_up': up, 'r_lo': lo, 'head': -8}, 'back', hold=.6); c = tl.end + .1
tl.gesture(c, .4, REST, 'cubic'); c = tl.end + .2
# 3) scratch the head (IK, left arm)
G = R.fk(tl.sample_all(c)); up, lo = R.ik_arm('l', (215, 45), G['spine'][0], G['l_up'][1])
tl.gesture(c, .4, {'l_up': up, 'l_lo': lo, 'head': 10}, 'back'); c = tl.end + .05; base = tl.sample_all(c)
for k in range(2): tl.at(c + .12, {**base, 'l_lo': lo - 12}, 'inout').at(c + .25, {**base, 'l_lo': lo}, 'inout'); c += .25
tl.gesture(c + .1, .4, REST, 'cubic', hold=.25); c = tl.end + .2
# 4) shrug
tl.gesture(c, .3, {'l_up': 12, 'r_up': -12, 'l_lo': 95, 'r_lo': -95, 'head': -9}, 'back', hold=.5); c = tl.end
tl.gesture(c, .4, REST, 'cubic'); c = tl.end + .4
T = round(c, 2)
t0 = time.time(); rep, picks = preflight(R, tl, T); print('preflight', rep, round(time.time() - t0, 1))
control_sheet(R, picks, '/tmp/mt/control.jpg')
if '--render' in sys.argv:
    W, H = 540, 960; yy = np.linspace(0, 1, H)[:, None, None]
    BG = Image.fromarray(np.repeat((np.array((59, 21, 128)) * (1 - yy) + np.array((30, 11, 75)) * yy), W, 1).astype('uint8'))
    bl = blinks(T, 3); vw = cv2.VideoWriter('/tmp/mt/rig2.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 30, (W, H))
    for i in range(int(T * 30)):
        t = i / 30; a, root = compose(tl, t); a, _ = Rig.clamp(a); P, G = R.deform(a, root)
        tex = 'closed' if any(0 <= t - b < .12 for b in bl) else 'open'
        im, pad = R.render(P, tex, G=G)
        u = (t / T); z = .6 + .35 * (.5 - .5 * math.cos(math.pi * u))   # real dolly-in, eased
        im = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR)
        f = BG.copy(); f.paste(im, (int(W / 2 - (pad + J['pelvis'][0]) * z), int(H * (.97 + .3 * (z - .6)) - (pad + 900) * z)), im)
        vw.write(cv2.cvtColor(np.array(f.convert('RGB')), cv2.COLOR_RGB2BGR))
    vw.release()
