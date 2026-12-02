import sys, math, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/tcs')
from rig import Rig, timeline
from PIL import Image
sp = Image.open('/tmp/mt/tt_rig.png')
J = {'head': (255, 60), 'neck': (255, 160), 'pelvis': (255, 455), 'l_sho': (205, 205), 'l_elb': (110, 320), 'l_wri': (50, 425),
     'r_sho': (315, 205), 'r_elb': (405, 320), 'r_wri': (470, 425), 'l_hip': (215, 470), 'l_kne': (210, 650), 'l_ank': (195, 830),
     'r_hip': (300, 470), 'r_kne': (310, 650), 'r_ank': (340, 830)}
t0 = time.time(); R = Rig(sp, J); print('mesh', len(R.V), len(R.T), round(time.time() - t0, 2))
N = (0, 0, 0, 1, 1)
K = [(0, {'l_up': 25, 'r_up': -25, 'l_lo': 10, 'r_lo': -10}, N),
     (.6, {'l_up': 28, 'r_up': -112, 'r_lo': -40, 'head': 6}, N),           # raises hand
     (.9, {'l_up': 28, 'r_up': -115, 'r_lo': -5, 'head': 6}, N),            # waves
     (1.2, {'l_up': 28, 'r_up': -112, 'r_lo': -45, 'head': 4}, N),
     (1.5, {'l_up': 28, 'r_up': -115, 'r_lo': -5, 'head': 6}, N),
     (1.8, {'l_up': 28, 'r_up': -112, 'r_lo': -45, 'head': 4}, N),
     (2.3, {'l_up': 20, 'r_up': -20, 'l_lo': 15, 'r_lo': -15}, (0, 18, 0, 1.03, .96)),   # anticipation (squat)
     (2.8, {'l_up': 122, 'r_up': -122, 'l_lo': 10, 'r_lo': -10, 'head': -8, 'spine': -3}, (0, -40, 0, .97, 1.04)),  # big stretch
     (3.6, {'l_up': 128, 'r_up': -128, 'l_lo': 15, 'r_lo': -15, 'head': 8, 'spine': 3}, (0, -40, 0, .97, 1.04)),
     (4.2, {'l_up': -18, 'r_up': -20, 'l_lo': -150, 'head': -10}, N),          # hand to chin: thinking
     (5.2, {'l_up': -16, 'r_up': -22, 'l_lo': -155, 'head': -14}, N),
     (5.7, {'l_up': 35, 'r_up': -35, 'l_lo': -60, 'r_lo': 60, 'head': 0, 'spine': 0}, (0, -6, 0, 1, 1)),  # shrug
     (6.3, {'l_up': 30, 'r_up': -30, 'l_lo': -65, 'r_lo': 65}, (0, -6, 0, 1, 1)),
     (7.0, {'l_up': 25, 'r_up': -25, 'l_lo': 10, 'r_lo': -10}, N)]
W, H = 540, 960
yy = np.linspace(0, 1, H)[:, None, None]; BG = Image.fromarray(np.repeat((np.array((59, 21, 128)) * (1 - yy) + np.array((30, 11, 75)) * yy), W, 1).astype('uint8'))
vw = cv2.VideoWriter('/tmp/mt/rig.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 30, (W, H)); t0 = time.time()
for i in range(int(7.4 * 30)):
    t = i / 30; ang, root = timeline(K, t)
    br = math.sin(t * 2.4); ang = dict(ang); ang['spine'] = ang.get('spine', 0) + 1.2 * br; ang['head'] = ang.get('head', 0) + 1.5 * math.sin(t * 1.7)
    img, (ox, oy) = R.pose(ang, root)
    z = .62 + .38 * (min(t, 7.4) / 7.4) ** 1.5; img = img.resize((int(img.width * z), int(img.height * z)), Image.BILINEAR)
    f = BG.copy(); f.paste(img, (int(W / 2 - (ox + J['pelvis'][0]) * z), int(H * (.97 + .25 * (min(t, 7.4) / 7.4) ** 1.5) - (oy + 900) * z)), img)
    vw.write(cv2.cvtColor(np.array(f.convert('RGB')), cv2.COLOR_RGB2BGR))
vw.release(); print('render', round(time.time() - t0, 1))
