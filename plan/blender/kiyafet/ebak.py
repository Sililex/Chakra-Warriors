"""ebak.py <set> <m|f> <poz:açı,açı;...> [boy] [ham] : üstte oyun görüntüsü (ya da 'ham' ile aynı çizerle oyunun ağı), altta cik/ dosyası. Yazılan dosyanın kendisi çizilir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS, takim as TK, ham
from PIL import Image


def kat(ad, yer):
    o = ham.oku(ad) if yer == "ham" else ham.oku(ad, yer); f = o["f"].copy(); v = o["v"]; t = (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * o["n"][f].sum(1)).sum(1) < 0; f[t] = f[t][:, ::-1]                    # oyunda ışık köşe normalinden gelir: ters sarılı kutular (kese, toka) çizimde kararmasın
    from ayir import bilesen
    from elle import kaynak
    n = o["n"].astype(float).copy(); inv = kaynak(v); _, l = bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv[f[:, 0]]]; mer = np.stack([np.bincount(lt, v[f].mean(1)[:, k]) for k in range(3)], 1) / np.maximum(np.bincount(lt), 1)[:, None]; q = v[f] - mer[lt][:, None]; hac = np.bincount(lt, (np.cross(q[:, 0], q[:, 1]) * q[:, 2]).sum(1)); say = np.bincount(lt); bl = np.stack([[np.ptp(v[f[lt == k]].reshape(-1, 3), axis=0) if 0 < c_ < 1500 else np.full(3, 9.0)] for k, c_ in enumerate(say)])[:, 0]; kutu = (hac / 6 < -.25 * np.prod(np.maximum(bl, 1e-4), 1)) & (say < 1500) & (say > 0); tk = kutu[lt]; f[tk] = f[tk][:, ::-1]; n[np.unique(f[tk])] *= -1 if tk.any() else 1
    return ("kiy", o["v"].astype(float), n, f, np.c_[o["c"][:, :3], np.zeros(len(o["v"]))], None, o["W"], None)


def taban(P):
    """oyunda ayrı duran sandalet tabanı (dokunulmaz, yalnız görüntüde)"""
    r = P.rig
    if r is None: return []
    f = r["f"][(r["vd"][r["f"]][:, :, 1] < .045).all(1)]; return [("rig", r["vd"].astype(float), r["nd"].astype(float), f, np.c_[np.tile(P.pal[6][:3] * 0.35, (len(r["v"]), 1)), np.zeros(len(r["v"]))], None, r["W"], None)]


def cek(P, sid, g, yer, poz, ac, en, boy, on):
    y = os.path.join(K.TMP, "e_sahne.npz"); OS.ciz(P, y, "durus" if poz == "kol" else poz, [kat(sid + "_" + g, yer)] + taban(P), M=__import__("gecme").pozlar(P)["kol"] if poz == "kol" else None); c = os.path.join(K.TMP, on); TK.blender("cek.py", y, c, str(en), str(boy), *[OS.gor(k, g) if isinstance(k, str) else k[1] for k in ac]); return [Image.open("%s_%s.png" % (c, k if isinstance(k, str) else k[0])).convert("RGB") for k in ac]


if __name__ == "__main__":
    sid, g = sys.argv[1:3]; boy = int(sys.argv[4]) if len(sys.argv) > 4 else 900; en = int(boy * .62); P = OS.Kisi(sid, g); ust, alt = [], []
    for b in sys.argv[3].split(";"):
        poz, ac = b.split(":"); ac = ac.split(","); alt += cek(P, sid, g, "cik", poz, ac, en, boy, "e_" + g + "_" + poz)
        ust += cek(P, sid, g, "ham", poz, ac, en, boy, "eh_" + g + "_" + poz) if "ham" in sys.argv else [Image.open(os.path.join(P.O["yol"], "oyun_%s.png" % k)).convert("RGB").resize((en, boy), Image.LANCZOS) for k in ac]
    s = Image.new("RGB", (en * len(ust), boy * 2))
    for i, (a, b) in enumerate(zip(ust, alt)): s.paste(a, (en * i, 0)); s.paste(b, (en * i, boy))
    s.save(os.path.join(K.TMP, "s.jpg"), quality=90); print(s.size)
