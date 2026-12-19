# Boucle lo-fi 100 % voix humaine : nappes et basse fredonnées + beatbox, faits à partir des répliques enregistrées.
import librosa, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; R = '/home/claude/ton-corps-si-videos/foot/lignes/'; rng = np.random.default_rng(3)
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(4, f, 'high', fs=SR, output='sos'), x)
def norm(x): return x / (np.max(np.abs(x)) + 1e-9)
# matière première : voyelle tenue de Moussa (~121 Hz)
y, _ = librosa.load(R + 'V03_moussa.wav', sr=SR); src = y[int(1.18 * SR):int(2.05 * SR)]
src = norm(src)
def grain_pad(sig, n):   # étire une voyelle en son tenu par grains qui se chevauchent
    g = int(0.14 * SR); out = np.zeros(n + g); w = np.hanning(g); pos = 0
    while pos < n:
        s = rng.integers(0, len(sig) - g); out[pos:pos + g] += sig[s:s + g] * w; pos += g // 6
    return out[:n]
BASE = 121.0
def note(freq, n, det=0.0):   # transposition par rééchantillonnage (plus propre que le vocodeur) + léger désaccord pour l'effet chœur
    r = (freq / BASE) * 2 ** (det / 1200); s = librosa.resample(src, orig_sr=SR * r, target_sr=SR)
    return grain_pad(s, n)
BPM = 92; beat = 60 / BPM; bar = int(4 * beat * SR)
A2, C3, D3, E3, F2, G2, G3, A3, B2, F3 = 110, 130.8, 146.8, 164.8, 87.3, 98, 196, 220, 123.5, 174.6
prog = [(A2, [A2 * 2, C3 * 2, E3 * 2]), (F2, [F3, A3, C3 * 2]), (C3 / 2 * 2 / 2 * 2, [G3, C3 * 2, E3 * 2]), (G2, [G3, B2 * 2, D3 * 2])]
cache = {}
def N(f, n, det=0.0):
    k = (round(f, 1), n, det)
    if k not in cache: cache[k] = note(f, n, det)
    return cache[k]
bars = 8; L = bars * bar; pad = np.zeros(L); padR = np.zeros(L); bass = np.zeros(L)
q = int(0.25 * SR); env = np.concatenate([np.linspace(0, 1, q), np.ones(bar - 2 * q), np.linspace(1, 0, q)])
for b in range(bars):
    root, ch = prog[b % 4]
    for f in ch:
        pad[b * bar:(b + 1) * bar] += N(f, bar, -6) * env * 0.33
        padR[b * bar:(b + 1) * bar] += N(f, bar, 6) * env * 0.33
    bass[b * bar:(b + 1) * bar] += N(root / 2 if root > 100 else root, bar) * env
pad = lp(pad, 1800); padR = lp(padR, 1800)        # bouche fermée : « mmm », mais moins étouffé
bass = lp(bass, 220) * 1.4
# beatbox : plosive (« P » de « Pas encore ») et fricatives (« ch » de « Hchouma », « s » de « Moussa »)
p, _ = librosa.load(R + 'V24_coach.wav', sr=SR); on = librosa.onset.onset_detect(y=p, sr=SR, units='samples')
k = p[on[0]:on[0] + int(0.12 * SR)] if len(on) else p[:int(0.12 * SR)]
kick = lp(librosa.resample(k, orig_sr=SR * 0.55, target_sr=SR), 220); kick = norm(kick) * np.exp(-np.arange(len(kick)) / (0.05 * SR))
def fric(file, a, b):
    z, _ = librosa.load(R + file + '.wav', sr=SR); fl = librosa.feature.spectral_flatness(y=z)[0]
    i = int(np.argmax(fl)) * 512; return z[i:i + int((b - a) * SR)]
snare = norm(hp(fric('V08_yemma', 0, 0.16), 1500)) * np.exp(-np.arange(int(0.16 * SR)) / (0.05 * SR))
hat = norm(hp(fric('V03_moussa', 0, 0.05), 5000)) * np.exp(-np.arange(int(0.05 * SR)) / (0.012 * SR))
dr = np.zeros(L + SR)
def put(s, t, v):
    i = int(t * SR); dr[i:i + len(s)] += s[:len(dr) - i] * v
for b in range(bars):
    t0 = b * bar / SR
    for st in range(8):   # croches, léger swing
        t = t0 + st * beat / 2 + (0.03 if st % 2 else 0)
        put(hat, t, 0.25 if st % 2 else 0.35)
    for t in (0, 2.5): put(kick, t0 + t * beat, 1.0)
    for t in (1, 3): put(snare, t0 + t * beat, 0.6)
dr = dr[:L]
ch = []
for P in (pad, padR):
    m = 0.55 * norm(P) + 0.5 * norm(bass) + 0.6 * norm(dr)
    ir = rng.normal(size=int(1.4 * SR)) * np.exp(-np.arange(int(1.4 * SR)) / (0.3 * SR)); wet = fftconvolve(m, ir)[:L]
    ch.append(lp(m + 0.22 * norm(wet) * np.max(np.abs(m)), 12000))
mix = np.stack(ch, 1); mix = np.tile(mix / np.max(np.abs(mix)) * 0.85, (2, 1))
fade = int(1.5 * SR); mix[:fade] *= np.linspace(0, 1, fade)[:, None]; mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
sf.write('/home/claude/ton-corps-si-videos/foot/sfx/musique_halal_v2.wav', mix, SR)
print(round(len(mix) / SR, 1), 's')
