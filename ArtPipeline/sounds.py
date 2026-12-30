"""Sunetele și muzica jocului, sintetizate din formule. Scrie WAV mono 22,05 kHz în Resources/Sunete."""
import os, wave, numpy as np
R = 22050; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../Packages/Ferma/Sources/FermaJoc/Resources/Sunete'; rng = np.random.default_rng(3)
T = lambda d: np.arange(int(R * d)) / R
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def env(t, a, d): return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
def lp(x, f):
    X = np.fft.rfft(x); k = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(X / (1 + (k / f) ** 4) ** .5, len(x))
def hp(x, f): return x - lp(x, f)
def noise(d): return rng.uniform(-1, 1, int(R * d))
def sweep(f0, f1, d, k=1.0): t = T(d); f = f0 * (f1 / f0) ** ((t / d) ** k); return np.sin(2 * np.pi * np.cumsum(f) / R)
def bell(f, d=.6, g=1): t = T(d); return g * sum(a * np.sin(2 * np.pi * f * m * t) * env(t, .002, d / q) for a, m, q in ((1, 1, 3), (.5, 2.01, 5), (.25, 3.9, 9)))
def pluck(f, d=.9, bright=.5):
    """Coardă ciupită (Karplus–Strong), ca o țiteră."""
    n = max(2, int(R / f)); b = lp(noise(n * 4 / R + .01), 900 + 5000 * bright)[:n]; b = b - b.mean(); N = int(R * d); o = np.zeros(N); o[:n] = b[:N]
    for i in range(n, N, n - 1): k = min(n - 1, N - i); p = o[i - n:i - n + k + 1]; p = np.pad(p, (0, k + 1 - len(p))); o[i:i + k] = .497 * (p[:k] + p[1:k + 1])
    return o / (abs(o).max() + 1e-9) * np.minimum(1, (N - np.arange(N)) / 600)
def flute(f, d): t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .25); p = 2 * np.pi * np.cumsum(f * v) / R; e = np.minimum(1, t / .05) * np.minimum(1, (d - t) / .07); return (np.sin(p) + .22 * np.sin(2 * p) + .07 * np.sin(3 * p) + .03 * lp(noise(d + .01)[:len(t)], 3000)) * e
def mix(d, *p):
    o = np.zeros(int(R * d))
    for at, x, g in p: i = int(at * R); k = min(len(x), len(o) - i); o[i:i + k] += x[:k] * g
    return o
def thud(f=120, d=.16): return sweep(f, f * .5, d) * env(T(d), .003, d / 3)
def rustle(d, f, k=3): t = T(d); return hp(lp(noise(d), f * 1.8), f * .6) * env(t, .008, d / k)
def voice(f0, f1, d, form, nas=.4, rough=0):
    """Voce de animal: tren de impulsuri trecut prin formanți."""
    t = T(d); f = f0 + (f1 - f0) * np.sin(np.pi * t / d) ; ph = np.cumsum(f * (1 + rough * lp(noise(d), 60))) / R; s = (ph % 1) * 2 - 1; X = np.fft.rfft(s); k = np.fft.rfftfreq(len(s), 1 / R); H = sum(g / (1 + ((k - c) / w) ** 2) for c, w, g in form); y = np.fft.irfft(X * H, len(s)); return y / abs(y).max() * np.sin(np.pi * np.clip(t / d, 0, 1)) ** nas
S = dict(
    atinge=lambda: mix(.09, (0, sweep(620, 820, .06) * env(T(.06), .003, .02), .5)),
    deschide=lambda: mix(.2, (0, rustle(.14, 1800), .5), (.02, sweep(420, 760, .12) * env(T(.12), .01, .05), .4)),
    inchide=lambda: mix(.16, (0, sweep(620, 380, .1) * env(T(.1), .005, .04), .45)),
    recolta=lambda: mix(.22, (0, rustle(.12, 3200), .8), (.02, sweep(500, 1050, .09) * env(T(.09), .004, .04), .5)),
    planteaza=lambda: mix(.2, (0, thud(170, .12), .8), (.01, rustle(.1, 900), .5)),
    hraneste=lambda: mix(.3, *[(k * .05, rustle(.06, 1500 + 300 * k), .6) for k in range(5)]),
    aduna=lambda: mix(.25, (0, sweep(340, 900, .13, .6) * env(T(.13), .004, .07), .7), (.1, bell(1320, .15), .2)),
    moneda=lambda: mix(.45, (0, bell(1568, .3), .5), (.07, bell(2093, .38), .5)),
    xp=lambda: mix(.35, (0, bell(1175, .3), .35), (.05, bell(1760, .3), .3)),
    diamant=lambda: mix(.7, *[(k * .06, bell(hz(84 + n), .5), .35) for k, n in enumerate((0, 4, 7, 12))]),
    refuz=lambda: mix(.28, (0, sweep(260, 210, .1) * env(T(.1), .005, .05), .6), (.11, sweep(210, 160, .14) * env(T(.14), .005, .06), .6)),
    nivel=lambda: mix(2.2, *[(k * .13, pluck(hz(n), 1.2, .8), .5) for k, n in enumerate((62, 66, 69, 74, 78, 81))], (.8, flute(hz(86), .9), .3), (.8, bell(hz(93), 1.2), .25), (.8, pluck(hz(62), 1.3), .5)),
    camion=lambda: mix(1.1, (0, lp(np.sign(np.sin(2 * np.pi * np.cumsum(46 + 34 * np.minimum(1, T(1.0) / .7)) / R)), 420) * np.sin(np.pi * np.clip(T(1.0), 0, 1)) ** .6, .7), (.05, bell(740, .16), .3), (.2, bell(740, .2), .3)),
    construieste=lambda: mix(.6, *[(k * .15, thud(230 - 20 * k, .1), .9) for k in range(3)], *[(k * .15, rustle(.04, 2600), .7) for k in range(3)], (.45, bell(1047, .15), .3)),
    taie=lambda: mix(.6, (0, thud(150), .9), (0, rustle(.07, 2000), .8), (.2, thud(130), .9), (.2, rustle(.07, 1800), .8), (.34, rustle(.24, 1200, 2), .7)),
    explozie=lambda: mix(.9, (0, lp(noise(.8), 420) * env(T(.8), .004, .2), 3.2), (0, thud(90, .4), 1.1)),
    apa=lambda: mix(.6, *[(k * .06, sweep(500 + 90 * k, 1100 + 80 * k, .07) * env(T(.07), .005, .03), .35) for k in range(5)], (0, rustle(.4, 1400, 2.4), .4)),
    roata=lambda: mix(.05, (0, rustle(.02, 2800), .9), (0, thud(900, .02), .6)),
    foc=lambda: mix(.5, *[(float(rng.random() * .42), rustle(.03, 2500), .6) for _ in range(12)], (0, lp(noise(.5), 500) * np.sin(np.pi * T(.5) / .5), .6)),
    gaina=lambda: mix(.62, *[(at, voice(430, q, d, ((900, 260, 1), (2100, 400, .7), (3300, 500, .3)), .5, .05), .7) for at, q, d in ((0, 520, .09), (.13, 540, .09), (.27, 860, .28))]),
    vaca=lambda: mix(1.15, (0, voice(118, 158, 1.1, ((340, 90, 1), (760, 160, .5), (2200, 400, .1)), .5, .02), .9)),
    porc=lambda: mix(.5, *[(at, voice(105, 170, .17, ((520, 200, 1), (1300, 350, .7)), .4, .5), .8) for at in (0, .22)]),
    oaie=lambda: mix(.85, (0, voice(310, 370, .8, ((700, 160, 1), (1700, 260, .8), (2700, 350, .4)), .4, .02) * (.62 + .38 * np.sin(2 * np.pi * 8.5 * T(.8))), .8)),
    capra=lambda: mix(.75, (0, voice(420, 500, .7, ((820, 180, 1), (1900, 280, .9)), .35, .03) * (.55 + .45 * np.sin(2 * np.pi * 11 * T(.7))), .75)),
)
def music(name, prog, tune, bpm, bars, seed, swing=.0, flute_g=.3, night=False):
    """Melodie originală: țiteră pe acorduri, bas moale, fluier pe temă; se repetă fără întrerupere."""
    r = np.random.default_rng(seed); b = 60 / bpm; L = bars * 4 * b; o = np.zeros(int(R * (L + 2.5)))
    def put(at, x, g): i = int(at * R); o[i:i + len(x)] += x[:len(o) - i] * g
    for k in range(bars):
        ch = prog[k % len(prog)]; t0 = k * 4 * b; put(t0, pluck(hz(ch[0] - 12), 1.6, .1), .5); not night and put(t0 + 2 * b, pluck(hz(ch[2] - 24 if ch[2] - 24 > 38 else ch[2] - 12), 1.4, .1), .38)
        for s in range(8 if not night else 4): n = ch[(0, 2, 1, 2, 3, 2, 1, 2)[s] if not night else (0, 1, 2, 3)[s]]; put(t0 + s * b * (.5 if not night else 1) + (swing * b if s % 2 else 0) + r.uniform(0, .008), pluck(hz(n), 1.1, .35 if not night else .15), .17 + .05 * (s % 4 == 0))
        if not night:
            for s in (1, 3): put(t0 + s * b, rustle(.05, 5200), .10)
    for at, n, d in tune:
        if n: put(at * b, flute(hz(n), d * b * .96), flute_g)
    m = int(R * L); o[:len(o) - m] += o[m:]; o = o[:m]; e = int(.23 * R); return o + .22 * np.roll(o, e) + .1 * np.roll(o, int(e * 1.9))
D, G, A, Bm, Em = (50 + 12, 66, 69, 74), (55, 62, 67, 71), (57, 64, 69, 73), (59, 66, 71, 74), (52 + 12, 67, 71, 76)
def phrase(p, start): 
    o = []; t = start
    for n, d in p: o.append((t, n, d)); t += d
    return o
P1 = [(74, 1), (78, .5), (81, .5), (79, 1), (78, 1), (76, 1.5), (74, .5), (76, 1), (69, 1), (71, 1), (74, .5), (76, .5), (78, 1), (76, 1), (74, 3), (0, 1)]
P2 = [(81, 1.5), (83, .5), (81, 1), (78, 1), (79, 1.5), (81, .5), (79, 1), (76, 1), (78, 1), (76, .5), (74, .5), (73, 1), (76, 1), (74, 3), (0, 1)]
N1 = [(69, 3), (71, 1), (74, 4), (73, 2), (71, 2), (69, 4), (66, 3), (69, 1), (71, 4), (69, 2), (66, 2), (62, 4)]
def save(n, x, peak=.8): x = x / (abs(x).max() + 1e-9) * peak; w = wave.open(f'{OUT}/{n}.wav', 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); [os.remove(f'{OUT}/{f}') for f in os.listdir(OUT)]
    for n, f in S.items(): save(n, f())
    save('muzica_zi', music('zi', (D, G, A, D, Bm, G, A, D), phrase(P1, 0) + phrase(P2, 32) , 96, 16, 1, .06), .6)
    save('muzica_seara', music('seara', (D, Bm, G, D, G, Em, A, D), phrase(N1, 0), 66, 8, 2, 0, .22, True), .5)
    for f in sorted(os.listdir(OUT)): x = np.frombuffer(open(f'{OUT}/{f}', 'rb').read()[44:], '<i2') / 32768; print(f, round(len(x) / R, 2), 's', os.path.getsize(f'{OUT}/{f}') // 1024, 'KB vârf', round(abs(x).max(), 2), 'rms', round(float((x ** 2).mean() ** .5), 3))
