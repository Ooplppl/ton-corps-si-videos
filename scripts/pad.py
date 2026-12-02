"""Halal background: wordless vocal 'aah/ooh' choir pad (formant synthesis), no instruments. + small sfx."""
import numpy as np, soundfile as sf, sys
SR = 44100
rng = np.random.default_rng(3)
def voice(f0, dur, vowel='a', vib=4.8):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.004 * np.sin(2 * np.pi * vib * t + rng.uniform(0, 6)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 30))   # glottal-ish source
    F = {'a': [(730, 90), (1090, 110), (2440, 160)], 'o': [(500, 80), (850, 100), (2400, 160)], 'u': [(320, 70), (870, 100), (2250, 160)]}[vowel]
    X = np.fft.rfft(src); fr = np.fft.rfftfreq(len(src), 1 / SR)
    H = sum(np.exp(-0.5 * ((fr - fc) / bw) ** 2) * g for (fc, bw), g in zip(F, (1, .6, .25)))
    return np.fft.irfft(X * H, len(src))
def pad(total, key=146.83):  # D3, slow minor-ish progression, soft
    chords = [[0, 3, 7, 12], [-2, 3, 7, 10], [-4, 0, 3, 8], [-5, 2, 5, 10]]
    seg = 4.0; out = np.zeros(int(total * SR) + SR)
    for i in range(int(np.ceil(total / seg)) + 1):
        c = chords[i % 4]; st = int(i * seg * SR)
        if st >= len(out): break
        for j, s in enumerate(c):
            v = voice(key * 2 ** (s / 12), seg + 1.5, 'aou'[(i + j) % 3])
            env = np.minimum(1, np.arange(len(v)) / (1.2 * SR)) * np.minimum(1, (len(v) - np.arange(len(v))) / (1.4 * SR))
            seg_ = v * env; e = min(len(out), st + len(seg_)); out[st:e] += seg_[:e - st]
    out = out[:int(total * SR)]
    # gentle room: a few delayed copies
    for d, g in ((0.031, .3), (0.057, .22), (0.089, .15), (0.13, .1)):
        k = int(d * SR); out[k:] += g * out[:-k]
    return out / (np.abs(out).max() + 1e-9) * 0.9
if __name__ == '__main__':
    T = float(sys.argv[1]); sf.write(sys.argv[2], pad(T).astype(np.float32), SR)

# ---- variants (all voice-only: no instrument) ----
MOODS = {
    'mystere': dict(key=110.0, chords=[[0, 3, 7, 10], [-2, 2, 5, 9], [-4, 0, 3, 7]], seg=5.0, vowels='uo'),
    'curieux': dict(key=146.83, chords=[[0, 4, 7, 11], [2, 5, 9, 12], [-3, 0, 4, 7], [-1, 2, 5, 9]], seg=3.0, vowels='ao'),
    'joyeux': dict(key=174.61, chords=[[0, 4, 7, 12], [5, 9, 12, 16], [7, 11, 14, 19], [5, 9, 12, 16]], seg=2.0, vowels='aa'),
    'tension': dict(key=123.47, chords=[[0, 3, 6, 10], [1, 4, 7, 10], [0, 3, 6, 9]], seg=2.5, vowels='uu'),
    'chaud': dict(key=138.59, chords=[[0, 3, 7, 12], [-2, 2, 5, 10]], seg=3.5, vowels='oa'),
}
def pad_mood(total, mood):
    m = MOODS[mood]; out = np.zeros(int(total * SR) + SR); i = 0
    while True:
        st = int(i * m['seg'] * SR)
        if st >= len(out): break
        for j, s in enumerate(m['chords'][i % len(m['chords'])]):
            v = voice(m['key'] * 2 ** (s / 12), m['seg'] + 1.2, m['vowels'][(i + j) % len(m['vowels'])])
            env = np.minimum(1, np.arange(len(v)) / (.8 * SR)) * np.minimum(1, (len(v) - np.arange(len(v))) / (1.0 * SR))
            e = min(len(out), st + len(v)); out[st:e] += (v * env)[:e - st]
        i += 1
    out = out[:int(total * SR)]
    for d, g in ((0.031, .3), (0.057, .22), (0.089, .15)):
        k = int(d * SR); out[k:] += g * out[:-k]
    return out / (np.abs(out).max() + 1e-9)
def hum_pulse(total, f0=220.0, bpm=110):
    """a cappella 'doo' pulse (mouth sound, no instrument) for upbeat parts."""
    out = np.zeros(int(total * SR)); step = 60 / bpm; t = 0; k = 0
    while t < total - .3:
        f = f0 * 2 ** ([0, 7, 5, 7][k % 4] / 12); n = voice(f, .22, 'u'); n *= np.exp(-np.arange(len(n)) / SR * 9)
        i = int(t * SR); e = min(len(out), i + len(n)); out[i:e] += n[:e - i]; t += step; k += 1
    return out / (np.abs(out).max() + 1e-9)
def ambience(total, kind, rng=np.random.default_rng(9)):
    n = int(total * SR)
    if kind == 'eau':  # bubbles / drips
        out = np.zeros(n)
        for _ in range(int(total * 3)):
            i = rng.integers(0, n - SR // 5); f = rng.uniform(500, 1400); x = np.arange(int(.08 * SR)) / SR
            out[i:i + len(x)] += np.sin(2 * np.pi * (f + 3000 * x) * x) * np.exp(-x * 60) * rng.uniform(.3, 1)
        return out / (np.abs(out).max() + 1e-9)
    if kind == 'vent':
        w = np.convolve(rng.normal(0, 1, n), np.ones(400) / 400, 'same'); w *= 1 + .5 * np.sin(2 * np.pi * .2 * np.arange(n) / SR)
        return w / (np.abs(w).max() + 1e-9)
    return np.zeros(n)
