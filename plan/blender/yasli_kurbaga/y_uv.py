"""iki gecisli acilim: ilk gecişte ust uste binen yuzler bulunur, ikinci gecişte ayri gruba alinir (doku sizintisi olmasin)"""
import numpy as np
from kit import log


def bindirme(M):
    n = len(M.uv); t = M.t["tri"]; ow = np.full(M.tex ** 2, -1); ow[M.px] = t; b = np.zeros(n, bool); ct = M.P[M.T].mean(1); r = np.linalg.norm(M.P[M.T] - ct[:, None], axis=2).max(1)
    for w in ((1 / 3, 1 / 3, 1 / 3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
        c = np.einsum('j,ijk->ik', np.array(w), M.uv) * M.tex - 0.5; k = np.clip(np.round(c[:, 1]), 0, M.tex - 1).astype(int) * M.tex + np.clip(np.round(c[:, 0]), 0, M.tex - 1).astype(int); o = ow[k]; b |= (o >= 0) & (np.linalg.norm(ct[o] - ct, axis=1) > 2.2 * (r + r[o]))
    return b


def finish2(M, tex, uvboost, ic, tur=3):
    M.finish(tex, uvboost=uvboost, ayir=ic); a = np.asarray(ic, float).copy() > 0.5; P, T = M.P, M.T; en = None
    for i in range(tur):
        b = bindirme(M); log("uv bindirme", int(b.sum()))
        if b.sum() < 4 or i == tur - 1:
            break
        a[T[b].ravel()] ^= True; import bpy; bpy.data.objects.remove(M.obj, do_unlink=True); M.finish(tex, uvboost=uvboost, ayir=a.astype(float))
