"""Çizilmiş yüz gölgesi haritası (liste 61). Yüz şablonunun UV'sine, ışığın yüze göre yatay açısı kaç dereceyi geçince o noktanın
gölgeye girdiği yazılır (0 = önden, 180 = arkadan). R: ışık karakterin solundan (+X), G: sağından (-X).
Şekiller gerçek yüz kabartısından değil, sade bir baştan (yumurta + burun kaması) gelir: kenar temiz, burun / yanak lekesi olmaz.
Çalıştır: python tools/yuz/yuz_golge.py  ->  godot/assets/vroid_face/yuz_golge.png (+ _tmp/yuzgolge/onizleme.png)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, "_tmp/yuzgolge")
from olc import yuz

R = yuz("godot/assets/vrm/VR_F1.glb")
A = [k for k in R if "SKIN" in k][0]
P, N, T, U = R[A]
I = [v for k, v in R.items() if "Iris" in k][0]
ip = I[0][np.unique(I[2])]; EY = ip[:, 1].mean(); EX = ip[ip[:, 0] > 0][:, 0].mean()

# --- sade baş: ön ızgara (x, y) -> z
S = 0.0005
xs = np.arange(-0.12, 0.1201, S); ys = np.arange(EY - 0.125, EY + 0.155, S)
X, Y = np.meshgrid(xs, ys)
yc = EY + 0.012
def yari(y):   # yüzün yarı genişliği: çeneye doğru daralır
    t = np.clip((yc - 0.012 - y) / 0.092, 0, 1)
    return 0.092 * (1 - 0.62 * t ** 2.2)
hw = yari(Y)
q = np.clip(X / hw, -1.2, 1.2)
r2 = np.abs(q) ** 2.35
v = np.clip((Y - yc) / 0.145, -1, 1)
Z = 0.082 * np.sqrt(np.clip(1 - r2, 0, 1)) * np.sqrt(np.clip(1 - 0.55 * v ** 2, 0.05, 1))
# burun: köprüden uca yükselen kama
kb, ku = EY + 0.004, EY - 0.036
s = np.clip((kb - Y) / (kb - ku), 0, 1)
yuk = 0.0165 * s ** 1.25 * np.where(Y < ku, np.exp(-((ku - Y) / 0.0042) ** 2), 1.0)
gen = 0.0042 + 0.0052 * s
Z += yuk * np.exp(-(np.abs(X) / gen) ** 1.6)
# göz çukuru (hafif) ve elmacık
Z -= 0.0030 * np.exp(-(((np.abs(X) - EX * 0.8) / 0.020) ** 2 + ((Y - EY - 0.002) / 0.012) ** 2))
Z += 0.0022 * np.exp(-(((np.abs(X) - EX * 1.15) / 0.017) ** 2 + ((Y - EY + 0.030) / 0.014) ** 2))
ic = np.abs(q) < 0.995

gy, gx = np.gradient(nd.gaussian_filter(Z, 3.0), S)
nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nx = -gx * nz; ny = -gy * nz
YUK = np.radians(24.0)      # gölge biçiminin çizildiği güneş yüksekliği

def aydinlik(th):
    a = np.radians(th)
    L = np.array([np.sin(a) * np.cos(YUK), np.sin(YUK) * 0.55, np.cos(a) * np.cos(YUK)])
    d = nx * L[0] + ny * L[1] + nz * L[2]
    m = d > 0.10
    # burun (ve yanak) gölgesi: ışığa doğru yürü
    if L[2] > 0.02:
        perde = np.zeros_like(Z, bool)
        for k in np.arange(0.0015, 0.060, 0.0010):
            dx, dy, dz = L * k
            zz = nd.shift(Z, (-dy / S, -dx / S), order=1, mode="nearest") if False else nd.map_coordinates(Z, [((Y + dy) - ys[0]) / S, ((X + dx) - xs[0]) / S], order=1, mode="nearest")
            perde |= zz > Z + dz + 0.0008
        m &= ~perde
    return m

ACI = np.arange(0, 181, 6.0)
mask = []
onceki = np.ones_like(ic)
for th in ACI:
    m = aydinlik(th) if th > 0 else np.ones_like(ic)
    m = nd.gaussian_filter(m.astype(float), 5.0) > 0.5      # yumuşak kavis: çizgi gibi temiz kenar
    m &= onceki                                              # ışık döndükçe gölge yalnız büyür
    onceki = m; mask.append(m)
mask[-1] = np.zeros_like(ic)
sd = [nd.distance_transform_edt(m) - nd.distance_transform_edt(~m) for m in mask]
E = np.full(Z.shape, 0.0)
for k in range(len(ACI) - 1):
    a, b = sd[k], sd[k + 1]
    g = mask[k] & ~mask[k + 1]
    f = np.where(g, a / np.maximum(a - b, 1e-6), 0)
    E[g] = ACI[k] + np.clip(f[g], 0, 1) * (ACI[k + 1] - ACI[k])
E[mask[-2]] = 178
# yüz sınırının dışı (kulak, yan): kenardaki değer + yana dönüklük
E = nd.gaussian_filter(E, 2.2)
kenar = np.where(X > 0, 172.0, 8.0)
w = np.clip((np.abs(q) - 0.90) / 0.10, 0, 1); w = w * w * (3 - 2 * w)
E = E * (1 - w) + kenar * w
E = nd.gaussian_filter(E, 1.5)

def al(px, py):
    return nd.map_coordinates(E, [(py - ys[0]) / S, (px - xs[0]) / S], order=1, mode="nearest")

# --- UV'ye bas
B = 512
hx = np.zeros((B, B, 3)); dolu = np.zeros((B, B), bool)
for t in T:
    uv = U[t] * B - 0.5; p = P[t]
    x0, y0 = np.floor(uv.min(0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, B - 1), min(y1, B - 1)
    if x1 < x0 or y1 < y0: continue
    gx_, gy_ = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    d = (uv[1, 0] - uv[0, 0]) * (uv[2, 1] - uv[0, 1]) - (uv[2, 0] - uv[0, 0]) * (uv[1, 1] - uv[0, 1])
    if abs(d) < 1e-9: continue
    b1 = ((gx_ - uv[0, 0]) * (uv[2, 1] - uv[0, 1]) - (uv[2, 0] - uv[0, 0]) * (gy_ - uv[0, 1])) / d
    b2 = ((uv[1, 0] - uv[0, 0]) * (gy_ - uv[0, 1]) - (gx_ - uv[0, 0]) * (uv[1, 1] - uv[0, 1])) / d
    b0 = 1 - b1 - b2; e = 0.02
    g = (b0 >= -e) & (b1 >= -e) & (b2 >= -e)
    pos = b0[..., None] * p[0] + b1[..., None] * p[1] + b2[..., None] * p[2]
    hx[gy_[g], gx_[g]] = pos[g]; dolu[gy_[g], gx_[g]] = True
idx = nd.distance_transform_edt(~dolu, return_distances=False, return_indices=True)
hx = hx[idx[0], idx[1]]
def kanal(isa):
    e = al(hx[..., 0] * isa, hx[..., 1])
    yan = np.clip((0.012 - hx[..., 2]) / 0.03, 0, 1)      # kulak / şakak arkası: ışık o yandaysa aydınlık
    return e * (1 - yan) + np.where(hx[..., 0] * isa > 0, 168.0, 12.0) * yan
im = np.stack([kanal(1), kanal(-1), np.zeros((B, B))], -1) / 180.0 * 255
im = np.clip(im + (np.random.default_rng(1).random(im.shape) - 0.5) * 0.9, 0, 255)
Image.fromarray(np.round(im).astype(np.uint8)).save("godot/assets/vroid_face/yuz_golge.png")

# --- önizleme: şablon yüzü önden, ışık 9 açıdan
W = 300; px = 0.00075; tab = np.zeros((W, W, 3)); zb = np.full((W, W), -9.0); hh = np.zeros((W, W, 2)); dl = np.zeros((W, W), bool)
yo = EY + 0.035
for t in T:
    p = P[t]; s2 = np.stack([p[:, 0] / px + W / 2, (yo - p[:, 1]) / px + W / 2], -1)
    x0, y0 = np.maximum(np.floor(s2.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(s2.max(0)).astype(int), W - 1)
    if x1 < x0 or y1 < y0: continue
    a, b_ = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    d = (s2[1, 0] - s2[0, 0]) * (s2[2, 1] - s2[0, 1]) - (s2[2, 0] - s2[0, 0]) * (s2[1, 1] - s2[0, 1])
    if abs(d) < 1e-9: continue
    w1 = ((a - s2[0, 0]) * (s2[2, 1] - s2[0, 1]) - (s2[2, 0] - s2[0, 0]) * (b_ - s2[0, 1])) / d
    w2 = ((s2[1, 0] - s2[0, 0]) * (b_ - s2[0, 1]) - (a - s2[0, 0]) * (s2[1, 1] - s2[0, 1])) / d
    w0 = 1 - w1 - w2; g = (w0 >= -1e-3) & (w1 >= -1e-3) & (w2 >= -1e-3)
    zz = w0 * p[0, 2] + w1 * p[1, 2] + w2 * p[2, 2]; g &= zz > zb[b_, a]
    uv = w0[..., None] * U[t[0]] + w1[..., None] * U[t[1]] + w2[..., None] * U[t[2]]
    zb[b_[g], a[g]] = zz[g]; hh[b_[g], a[g]] = uv[g]; dl[b_[g], a[g]] = True
doku = np.asarray(Image.open("godot/assets/vroid_face/yuz_golge.png")).astype(float) / 255 * 180
Sx = np.clip(hh[..., 0] * B - 0.5, 0, B - 1); Sy = np.clip(hh[..., 1] * B - 0.5, 0, B - 1)
kar = []
for th in (20, 35, 50, 65, 80, 95, 110, 130, 150, -50, -80, -110):
    e = nd.map_coordinates(doku[..., 0 if th > 0 else 1], [Sy, Sx], order=1)
    t_ = np.clip((e - abs(th)) / 3 + 0.5, 0, 1)[..., None]
    c = np.array([250, 214, 188.]) * t_ + np.array([196, 140, 128.]) * (1 - t_)
    c = np.where(dl[..., None], c, 40)
    for sx in (-1, 1):   # göz yeri işareti
        ex = int(sx * EX / px + W / 2); ey = int((yo - EY) / px + W / 2); c[ey - 2:ey + 3, ex - 14:ex + 15] = 60
    kar.append(c)
O = np.concatenate([np.concatenate(kar[i:i + 6], 1) for i in (0, 6)], 0)
Image.fromarray(O.astype(np.uint8)).save("_tmp/yuzgolge/onizleme.png")
print("tamam", im.min(), im.max(), "göz", round(EX, 3), round(EY, 3), "dolu", dolu.mean().round(2))
