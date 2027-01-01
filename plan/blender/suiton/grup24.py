"""Suiton grup 24 — Suien S rütbe: Seisui Ryūjin no Taki (kutsal su ejder tanrısı şelalesi).
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup24.py -- [id]
Kaynak: kullanıcının klan sayfası (Desktop/image.png, 2026-12-14) + eski oyun kodu (suien_fx.gd): 45 m'den inen şelale, 13 m havuz,
iki ejder r 7 m sarmalda 2.25 tur dönerek 24 m'ye yükselir (1.3 sn), tepede buluşup (0.2 sn) ortaya çakılır (0.25 sn), 14 m patlama."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from grup21 import _sicrama, _patla, _halka, _ejder_bas, BK, BF, BP

fr = lambda x: x - np.floor(x)
H, RR = 24.0, 7.0


class _AlDon:
    """damga / murekkep çağrılarını yerel çerçeveden (x sağ, y ileri, z yukarı) dünyaya çevirir"""
    def __init__(s, al, o, f):
        f = np.asarray(f, float); f /= np.linalg.norm(f)
        z = np.array([0, 0, 1.]) if abs(f[2]) < .97 else np.array([0, 1., 0])
        sd = np.cross(f, z); sd /= np.linalg.norm(sd); up = np.cross(sd, f)
        s.al, s.o, s.M = al, np.asarray(o, float), np.stack([sd, f, up], 1)
    def damga(s, p, *a, **k):
        a = list(a)
        if len(a) > 3: a[3] = s.M @ np.asarray(a[3], float)
        return s.al.damga(s.M @ np.asarray(p, float) + s.o, *a, **k)
    def murekkep(s, P, *a, **k): return s.al.murekkep(np.asarray(P, float) @ s.M.T + s.o, *a, **k)
    def __getattr__(s, n): return getattr(s.al, n)


def _yol(s, a0):
    s = np.asarray(s, float); a = a0 + s * TP * 2.25; r = RR * (1 - .35 * s)
    return np.stack([np.cos(a) * r, np.sin(a) * r, s * H + np.sin(s * 9) * .6], -1)


def j_seisui_ryujin_no_taki():
    """'selale' gökten inen şelale (döngü; merkez TEPE, gövde aşağı 45 m; oyunda boyu 0→1 açılır); 'havuz' 13 m dönen kollu kutsal havuz
    (döngü); 'ejderler' iki ejder sarmalda yükselir, tepede buluşup ortaya çakılır (1.85 sn); 'carp' çakılış: 30 m fışkırma + 18 m'ye
    yayılan dalga."""
    T = Teknik('seisui_ryujin_no_taki')
    S = .5
    def selale(al, t):
        f = TP * t / S
        n = 150
        for j in range(n):
            v = j / (n - 1.); z = -45 * v; rr = 3.0 * (.75 + .25 * v) * (1 + .05 * np.sin(v * 50 + f * 2))
            for i in range(14):
                a = i * TP / 14 + v * 2
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), .55, .08 + .85 * (np.sin(a * 3 + v * 60 + f * 2) > .8), .5, (0, 0, -9))
    T.parca('selale', 6, S, ((-4.6, -4.6, -46.), (4.6, 4.6, .8)), .15, .13, selale, dongu=True, adapt=.3, pay=.2, boya=BF)
    Sh = 1.2; R = 13.
    def havuz(al, t):
        f = TP * t / Sh
        for k in range(4):
            w = np.linspace(0, 1, 40); r = R * (1 - w * .92); a = k * TP / 4 + f + w * 4
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, .1 + 0 * w], 1), .7 * (1 - .6 * w) + .1, .1 + .85 * (np.sin(w * 26 - f * 3) > .7), (0, 0, 0))
        for i in range(70):
            a = i * TP / 70 - f * .3
            al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .15 + .1 * np.sin(a * 6 + f)]), .35, .8 * (i % 4 == 0) + .1, .5, (-np.sin(a), np.cos(a), 0))
    T.parca('havuz', 8, Sh, ((-14.2, -14.2, -.4), (14.2, 14.2, .9)), .12, .1, havuz, dongu=True, adapt=.3, pay=.12, boya=BK)
    D = 1.85
    def ejderler(al, t):
        sh = .02 + .98 * (.5 - .5 * np.cos(np.pi * min(1, t / 1.3)))      # yükseliş (sinüs)
        bul = ss(1.35, 1.55, t); dal = ss(1.55, 1.8, t); er = ss(1.55, 1.85, t)
        for d in range(2):
            a0 = d * np.pi
            n = max(4, int(sh * 120)); s = np.linspace(0, sh, n)
            P = _yol(s, a0); rad = (1.7 + (.55 - 1.7) * s) * (1 + .12 * np.sin(s * 60)) * (1 - er)
            if rad.max() > .05:
                yol_damga(al, P, np.maximum(rad, .01), .06 + .9 * (np.sin(s * 80 - t * 20) > .85), (0, 0, 3), 0, 1)
                for i in range(int(sh * 26)):                                                              # sırt yelesi
                    u = (i + .5) / 26
                    if u > sh: break
                    p = _yol(u, a0); tn = _yol(min(1, u + .01), a0) - _yol(max(0, u - .01), a0); tn /= np.linalg.norm(tn)
                    q = np.linspace(0, 1, 6); rr = (1.7 + (.55 - 1.7) * u) * (1 - er)
                    yol_damga(al, p + np.outer(q, -tn * rr * 1.1 + np.array([0, 0, rr * 1.2])), .25 * rr * (1 - q) + .03, .2 + .7 * q, -tn)
            # baş: sarmalın ucunda, yönü teğet; sonra tepeye buluşur ve aşağı dalar
            p = _yol(sh, a0); tn = _yol(min(1, sh + .02), a0) - _yol(max(0, sh - .02), a0)
            top = np.array([0, 0, H + 6.]); bot = np.array([0, 0, .5])
            if bul > 0:
                p = p + (top - p) * bul; tn = tn * (1 - bul) + np.array([0, 0, 1.]) * bul
            if dal > 0:
                p = top + (bot - top) * dal ** 2; tn = np.array([.01 * (1 - 2 * d), 0, -1.])
            if t < 1.82:
                _ejder_bas(_AlDon(al, p, tn), t * 12, 2.1)
    T.parca('ejderler', 24, D, ((-10.5, -10.5, -1.0), (10.5, 10.5, 34.0)), .12, .1, ejderler, adapt=.35, pay=.15, boya=BF)
    C = 1.3
    def carp(al, t):
        f = TP * t / .3
        cik = ss(0, .2, t); cok = ss(.5, C, t)
        Hh = 30.0 * cik * (1 - cok * .97) + .1; r0 = 5.0 * (1 + .6 * cok)
        n = int(max(4, Hh / .7))
        for j in range(n):
            v = j / (n - 1.); rr = r0 * (1 - .45 * v) * (1 + .06 * np.sin(v * 14 - f))
            for i in range(22):
                a = i * TP / 22 + v * 4 - f * .4
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, Hh * v]), .8, .08 + .85 * (np.sin(a * 2 - v * 12 + f) > .8), .5, (0, 0, 9))
        u = ss(0, C, t); Rw = 4 + 14 * (1 - (1 - u) ** 2)
        for i in range(110):
            a = i * TP / 110
            for q in range(4):
                v = q / 3.
                al.damga(np.array([np.cos(a) * (Rw - v * 1.2), np.sin(a) * (Rw - v * 1.2), .1 + 1.6 * np.sin(np.pi * v) * (1 - ss(C * .5, C, t))]), .4 * (1 - .6 * ss(C * .5, C, t)) + .05, .1 + .85 * (q == 1), .5, (np.cos(a) * 5, np.sin(a) * 5, 0))
        _patla(al, ss(0, .4, t), ss(.4, C, t), R=12, n=36, kal=.4, seed=241, gr=6, yon=(0, 0, 1.5))
    T.parca('carp', 12, C, ((-19.5, -19.5, -.4), (19.5, 19.5, 32.0)), .18, .16, carp, adapt=.35, pay=.2, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.92, .6, r + .12 * g(5, 3)))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
