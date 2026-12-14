import numpy as np
from PIL import Image, ImageFilter
N = 1024
rng = np.random.default_rng(7)
fx = np.fft.fftfreq(N)[:, None]; fy = np.fft.fftfreq(N)[None, :]
fr = np.sqrt(fx**2 + fy**2); fr[0, 0] = 1
def noise(beta, seed, lo=0.0, aniso=1.0):
    r = np.random.default_rng(seed)
    w = r.standard_normal((N, N)) + 1j * r.standard_normal((N, N))
    f = np.sqrt(fx**2 * aniso + fy**2); f[0, 0] = 1
    s = w / f**beta; s[f < lo] = 0; s[0, 0] = 0
    n = np.real(np.fft.ifft2(s)); n = (n - n.mean()) / n.std(); return n   # periodic -> seamless
def pal(sw):
    a = np.asarray(Image.open(sw).convert('RGB')).reshape(-1, 3).astype(np.float32)
    L = a.mean(1); o = np.argsort(L)
    pick = lambda p0, p1: a[o[int(len(o)*p0):max(int(len(o)*p0)+1, int(len(o)*p1))]].mean(0)
    return pick(0.0, 0.04), pick(0.45, 0.55), pick(0.9, 1.0)
def save(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f'/home/claude/work/site2/public/models/tex/{name}.webp', quality=88, method=6)
def marble(sw, name, mode='dark', seed=1, amt=0.6, gold=False, lift=1.0):
    dark, mid, light = pal(sw)
    a = np.asarray(Image.open(sw).convert('RGB')).reshape(-1, 3).astype(np.float32)
    if gold:   # the most saturated pixels of the sample = the gold veins
        sat = a.max(1) - a.min(1); vc = np.minimum(a[np.argsort(sat)[-max(8, len(a)//150):]].mean(0) * 1.35, 255)
    else: vc = dark if mode == 'dark' else np.minimum(light * 1.3, 245)
    base = noise(2.4, seed) * 0.8 + noise(1.6, seed + 1) * 0.2
    y, x = np.mgrid[0:N, 0:N] / N
    vein = np.zeros((N, N))
    for k, (fx_, fy_, w, sharp) in enumerate([(1, 1, 1.0, 34), (2, -1, 0.7, 48), (1, -2, 0.45, 70), (3, 1, 0.3, 90)]):
        t = noise(2.3, seed + 10 + k) * 0.32 + noise(1.5, seed + 20 + k) * 0.05
        v = np.abs(np.sin(np.pi * (fx_ * x + fy_ * y + t)))          # half-period -> one vein per cycle
        m = np.clip(noise(2.0, seed + 30 + k) * 0.8 + 0.4, 0, 1)        # veins fade in and out
        vein = np.maximum(vein, (np.exp(-v * sharp) * 0.85 + np.exp(-v * sharp / 5) * 0.25) * w * m)
    vein = np.clip(vein * amt, 0, 1)[..., None]
    if mode == 'dark':
        bg = np.minimum(light * lift, 240)[None, None] * (1 - 0.045 * base[..., None])
    else:
        bg = mid[None, None] * (0.97 + 0.07 * base[..., None] + 0.03 * noise(1.2, seed + 7)[..., None]) if not gold else dark[None, None] + 6 * base[..., None]
    col = bg * (1 - vein) + vc[None, None] * vein
    save(col, name)
def stone(sw, name, seed=11):
    dark, mid, light = pal(sw)
    n = noise(2.4, seed) * 0.6 + noise(1.5, seed + 1) * 0.3 + noise(0.6, seed + 2) * 0.45
    k = np.clip(0.5 + n * 0.22, 0, 1)[..., None]
    col = dark[None, None] * (1 - k) * 0.25 + mid[None, None] * (0.75 - 0.0) + (light - mid)[None, None] * (k - 0.5)
    col = col + noise(0.05, seed + 3)[..., None] * 9 + noise(0.6, seed + 4)[..., None] * 5   # granular surface
    spk = (noise(0.15, seed + 5) > 2.2)[..., None]
    col = np.where(spk, col * 0.72, col)
    save(col, name)
def resin(sw, name, seed=21):
    dark, mid, light = pal(sw)
    n = noise(2.8, seed) * 0.8 + noise(2.0, seed + 1) * 0.25       # soft trowel clouds
    k = np.clip(0.5 + n * 0.16, 0, 1)[..., None]
    col = mid[None, None] + (light - dark)[None, None] * (k - 0.5) * 0.5
    col += noise(0.1, seed + 2)[..., None] * 1.2                    # fine grain, very subtle
    save(col, name)
S = '/home/claude/work/site2/public/img/'
marble(S + 'sw-bagno-marmo-bianco-235.webp', 'bath_marmo_bianco', 'dark', 1, 0.75, lift=1.36)
marble(S + 'sw-bagno-marmo-grigio-240.webp', 'bath_marmo_grigio', 'light', 5, 0.8)
marble(S + 'sw-bagno-marmo-scuro-170.webp', 'bath_marmo_scuro', 'light', 9, 0.95, gold=True)
stone(S + 'sw-bagno-pietra-202.webp', 'bath_pietra')
resin(S + 'sw-bagno-resina-g-180.webp', 'bath_resina_g')
resin(S + 'sw-bagno-resina-b-192.webp', 'bath_resina_b', 23)
print('ok')
