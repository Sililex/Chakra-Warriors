"""Kokuo aksiyon listesi (kokuo.py build icinden cagrilir). Parametreler kokuo.pose_from'da:
pitch (+ burun yukari, kalca basinda), yaw, roll, hx/hy/hz kalca kaymasi, bend (+ on govde yukari), side, twist, neck (+ yukari), head (+ burun yukari),
jaw (acik derece), tail_pitch / tail_yaw / tail_spread / tail_fan_up / tail_wave / tail_freq / tail_curl, swell (gogus sisme),
fx_/fy_/fz_/fp_<R|L> on bilek (karpus) hedefi + incik egimi, fik_ 0 = FK (ua_, fa_), bx_/by_/bz_/bp_ arka topuk hedefi, bik_ 0 = FK (th_, sh_),
ftoe_ / toe_ bilek-toynak egimi, follow = toynak hedefleri kalca kaymasini izler (havada).
Kanon / Storm: at gibi ince bacaklar, boynuzlarla toslama (Tsunoori, Gyuki'yi savurur), bas asagi-one saldiri tasimasi, arka ayaklar ustune kalkma."""
import math


def ACTIONS(M, rig, arm, rep):
    V, ss, FPS, REST = M.V, M.ss, M.FPS, M.REST
    front, hind, run_spec, breath_fn = M.front, M.hind, M.run_spec, M.breath_fn
    F_ = ("R", "L")

    def KS(name, n, keys, release=None, notes="", breath=0.5, loop=False):
        M.KS(rig, arm, name, n, keys, release, notes, breath, loop)

    # ---------------- idle (4 sn: nefes, bas bakinir, kuyruklar agir yelpaze dalgasi, burun soluk)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 2.0 + 2.5 * max(0.0, math.sin(2 * math.pi * (t - 0.35))) ** 6, "head_yaw": 6 * math.sin(2 * math.pi * t),
                  "neck_yaw": 3 * math.sin(2 * math.pi * t - 0.4), "roll": 0.8 * math.sin(2 * math.pi * t + 0.7),
                  "tail_wave": 4.5, "tail_freq": 1.0 / 4.0, "tail_pitch": 4, "tail_spread": 6, "hx": 0.3 * math.sin(2 * math.pi * t + 0.7)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    # ---------------- idle_aggro (Storm c_036 / a_013: bas asagi, boynuzlar one, on ayaklar acik, sag on toynak yeri esler)
    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"hz": -1.8 + o["hz"], "bend": -4, "pitch": -2, "neck": -16, "head": -16, "jaw": 8 + 3 * math.sin(4 * math.pi * t),
                  "tail_wave": 7.0, "tail_freq": 2.0 / 4.0, "tail_pitch": 18, "tail_spread": 14, "tail_fan_up": 6, "head_yaw": 4 * math.sin(2 * math.pi * t)})
        o.update(front("L", -0.8, 1.6, 0)); o.update(hind("R", 0.6, -1.2, 0)); o.update(hind("L", -0.6, -1.2, 0))
        # esleme: sag on toynak kalkar, one uzanir, yeri geriye kazir (t 0.30-0.60); dongu basinda yerinde
        k = (t - 0.30) / 0.30
        if 0.0 <= k <= 1.0:
            y_ = 1.2 + 2.2 * math.sin(math.pi * k) - 2.6 * ss(min(1.0, max(0.0, (k - 0.55) / 0.45))) * 0.0
            z_ = 2.4 * math.sin(math.pi * min(1.0, k * 1.6)) if k < 0.62 else 0.4 * math.sin(math.pi * (k - 0.62) / 0.38)
            o.update(front("R", 0.6, y_ - 2.0 * max(0.0, k - 0.62) / 0.38, max(0.0, z_), -40 * math.sin(math.pi * min(1.0, k * 1.6)) if k < 0.62 else 0.0))
        else:
            o.update(front("R", 0.6, 1.2, 0))
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- yurume (yanal sira: SolA, SolO, SagA, SagO) / kosu (doner dortnal)
    def walk_x(o, t):
        ph = 2 * math.pi * t
        pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.1))) ** 3
        o.update({"hz": -0.5 - 0.4 * pk, "roll": 1.6 * math.sin(ph), "side": 3 * math.sin(ph + 0.6), "yaw": 1.2 * math.sin(ph),
                  "neck": -2 + 3 * pk, "head": -1 - 3 * pk, "head_yaw": -3 * math.sin(ph + 0.6), "jaw": 2,
                  "tail_wave": 5.0, "tail_freq": 1.0 / (72 / FPS), "tail_pitch": 2, "tail_spread": 4, "breathe": 0.6 * math.sin(2 * ph)})
    M.gait(rig, arm, rep, "walk", 72, 4.4, 0.62, {"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}, 3.4, 2.8, walk_x)

    def run_x(o, t):
        ph = 2 * math.pi * t
        o.update({"hz": -2.2 + 1.0 * math.sin(ph - 0.9), "pitch": 4.0 * math.sin(ph + 0.4), "bend": -6 * math.cos(ph - 0.2),
                  "neck": -8 - 6 * math.sin(ph), "head": -6 + 5 * math.sin(ph), "jaw": 6,
                  "tail_wave": 6.0, "tail_freq": 1.0 / (36 / FPS), "tail_pitch": -10, "tail_spread": -4, "roll": 1.2 * math.sin(ph)})
    M.gait(rig, arm, rep, "run", 36, 5.6, 0.36, {"HL": 0.0, "HR": 0.10, "FL": 0.44, "FR": 0.54}, 6.5, 5.5, run_x, fp_sw=-110.0, bp_sw=-50.0)

    M.turn(rig, arm, rep, "turn_l", 1)
    M.turn(rig, arm, rep, "turn_r", -1)

    # ---------------- kukreme: boyun yukari-geri, agiz sonuna kadar acik, on govde kalkar
    KS("roar", 54, {"hz": [(0, 0), (10, -1.8), (18, -0.4), (40, -0.4), (54, 0)], "bend": [(0, 0), (10, -5), (18, 9), (40, 8), (54, 0)],
                    "neck": [(0, 0), (10, -14), (18, 22), (40, 20), (54, 0)], "head": [(0, 0), (10, -8), (18, 24), (40, 20), (54, 0)],
                    "jaw": [(0, 2), (10, 6), (18, 42), (40, 38), (48, 6), (54, 2)],
                    "swell": [(0, 0), (10, 0.05), (18, 0.0)], "tail_pitch": [(0, 4), (18, 36), (44, 30), (54, 4)], "tail_spread": [(0, 0), (18, 26), (54, 0)],
                    "tail_fan_up": [(0, 0), (18, 10), (54, 0)], "tail_wave": [(0, 4), (18, 9), (54, 4)], "tail_freq": [(0, 0.5)]},
       release=18, notes="ses + buhar sok dalgasi kare 18 (agiz)")
    # ---------------- on toynak savurma (sag / sol): bacak yukari-disa kalkip iceri vurur, boynuzlar ayni yone savrulur
    for s, sx in (("R", 1), ("L", -1)):
        o_ = "L" if s == "R" else "R"
        KS("swipe_" + s.lower(), 36, {
            "fx_" + s: [(0, 0), (8, 4 * sx), (16, -3 * sx), (24, -2 * sx), (36, 0)], "fy_" + s: [(0, 0), (8, 3), (16, 7), (24, 4), (36, 0)],
            "fz_" + s: [(0, 0), (8, 9), (16, 3), (22, 0.5), (28, 0)], "fp_" + s: [(0, 0), (8, -80), (16, 10), (36, 0)],
            "fx_" + o_: [(0, 0), (8, 0.5 * sx)], "twist": [(0, 0), (8, -8 * sx), (16, 12 * sx), (36, 0)],
            "side": [(0, 0), (8, 5 * sx), (16, -10 * sx), (36, 0)], "roll": [(0, 0), (8, -4 * sx), (16, 4 * sx), (36, 0)],
            "hz": [(0, 0), (8, -0.6), (16, -1.6), (36, 0)], "head_yaw": [(0, 0), (8, 16 * sx), (16, -26 * sx), (36, 0)],
            "neck_yaw": [(0, 0), (8, 10 * sx), (16, -14 * sx), (36, 0)], "head_roll": [(0, 0), (16, -12 * sx), (36, 0)],
            "neck": [(0, 0), (8, 4), (16, -10), (36, 0)], "head": [(0, 0), (8, 4), (16, -14), (36, 0)],
            "jaw": [(0, 2), (12, 22), (20, 10), (36, 2)], "tail_yaw": [(0, 0), (16, -30 * sx), (36, 0)],
            "bend": [(0, 0), (8, 5), (16, -3), (36, 0)]},
           release=16, notes="toynak + boynuz savurma temas kare 16 (%s on toynak disaridan iceri, bas ayni yone)" % ("sag" if s == "R" else "sol"))
    # ---------------- iki on toynak yere carpar (yarim kalkis)
    slam_k = {"hz": [(0, 0), (10, 1.5), (20, -2.4), (26, -1.6), (40, 0)], "bend": [(0, 0), (10, 18), (20, -6), (40, 0)],
              "pitch": [(0, 0), (10, 9), (20, -3), (40, 0)], "neck": [(0, 0), (10, 10), (20, -16), (40, 0)], "head": [(0, 0), (10, 6), (20, -12), (40, 0)],
              "jaw": [(0, 2), (10, 20), (20, 32), (30, 8), (40, 2)], "tail_pitch": [(0, 4), (10, 30), (20, 8), (40, 4)]}
    for s in F_:
        slam_k.update({"fy_" + s: [(0, 0), (10, 3), (20, 5), (30, 4), (40, 0)], "fz_" + s: [(0, 0), (10, 11), (20, 0)], "fp_" + s: [(0, 0), (10, -70), (20, 0)]})
    KS("slam", 40, slam_k, release=20, notes="iki on toynak yere kare 20; vurus merkezi onde ~(0, 18, 0) m")
    KS("stomp", 45, {"fz_R": [(0, 0), (14, 10), (24, 0)], "fy_R": [(0, 0), (14, 4), (24, 3), (45, 3)], "fp_R": [(0, 0), (12, -85), (24, 0)],
                     "fx_R": [(0, 0), (14, 0.8), (24, 0.5), (45, 0.5)],
                     "roll": [(0, 0), (12, -3), (24, 2), (45, 0)], "hz": [(0, 0), (12, 0.5), (24, -1.6), (45, 0)], "bend": [(0, 0), (12, 6), (24, -3), (45, 0)],
                     "neck": [(0, 0), (12, 6), (24, -8), (45, 0)], "jaw": [(0, 2), (20, 18), (45, 2)]},
       release=24, notes="sag on toynak yere kare 24; sonunda toynak 3 m onde kalir (oyunda kok kaymaz)")
    KS("tail", 60, {"tail_yaw": [(0, 0), (18, -60), (28, 70), (34, 85), (60, 0)], "tail_pitch": [(0, 4), (18, 25), (28, 10), (60, 4)],
                    "tail_spread": [(0, 0), (18, 30), (28, -10), (60, 0)],
                    "tail_wave": [(0, 4), (20, 2), (40, 6)], "tail_freq": [(0, 0.5)], "yaw": [(0, 0), (18, 6), (28, -8), (60, 0)],
                    "side": [(0, 0), (18, 8), (28, -12), (60, 0)], "head_yaw": [(0, 0), (18, -10), (28, 16), (60, 0)], "jaw": [(0, 2), (26, 14), (60, 2)]},
       release=28, notes="bes kuyruk govdenin yanindan one supurur kare 22-34 (vurus kare 28)")
    leap_k = {"hz": [(0, 0), (10, -3.5), (13, -1.5), (24, 20), (36, -2.5), (40, -1.2), (45, 0)], "follow": [(0, 0), (12, 0), (14, 1), (34, 1), (36, 0)],
              "bend": [(0, 0), (10, -6), (16, 10), (24, 0), (36, -4), (45, 0)], "pitch": [(0, 0), (16, 12), (24, 0), (32, -8), (45, 0)],
              "neck": [(0, 0), (10, -8), (24, 8), (36, -6), (45, 0)], "head": [(0, 0), (16, 8), (36, -6), (45, 0)],
              "tail_pitch": [(0, 4), (16, 6), (24, 25), (36, 10), (45, 4)], "jaw": [(0, 2), (24, 12), (45, 2)]}
    for s in F_:
        leap_k.update({"fz_" + s: [(0, 0), (14, 0), (20, 6), (28, 4), (34, 0.5), (36, 0)], "fy_" + s: [(0, 0), (14, 0), (20, 3), (30, 3), (36, 0)],
                       "fp_" + s: [(0, 0), (14, -60), (24, -100), (32, 0)],
                       "bz_" + s: [(0, 0), (14, 0), (20, 3), (30, 2), (35, 0)], "by_" + s: [(0, 0), (14, 0), (20, -4), (30, 1), (35, 0)],
                       "bp_" + s: [(0, 0), (14, -40), (24, -10), (34, 0)]})
    KS("leap", 45, leap_k, release=24, notes="kalca 20 m yukselir (kare 24 tepe); oyun ileri hizi verir; yere inis kare 36; on bacaklar at gibi katlanir")
    KS("charge", 36, {"hz": [(0, 0), (12, -2.4), (36, -2.4)], "bend": [(0, 0), (12, -5), (36, -5)], "neck": [(0, 0), (12, -12), (24, 6), (36, 4)],
                      "head": [(0, 0), (12, -8), (24, 10), (36, 8)], "jaw": [(0, 2), (12, 16), (24, 40), (36, 36)], "swell": [(0, 0), (16, 0.08), (24, 0.02)],
                      "tail_pitch": [(0, 4), (14, 36)], "tail_spread": [(0, 0), (14, 24)], "tail_wave": [(0, 4), (14, 10)], "tail_freq": [(0, 1.0)]},
       release=24, notes="agizda chakra / buhar toplanir 6-24, cikis kare 24")
    KS("hit", 24, {"hy": [(0, 0), (3, -2.5), (24, 0)], "pitch": [(0, 0), (3, 7), (24, 0)], "head": [(0, 0), (3, 16), (12, -4), (24, 0)],
                   "neck": [(0, 0), (3, 10), (24, 0)], "jaw": [(0, 2), (3, 24), (24, 2)],
                   "roll": [(0, 0), (3, 3), (24, 0)], "tail_pitch": [(0, 4), (4, 30), (24, 4)]}, notes="vurus aninda kare 3'te en geri")
    # ---------------- olum: sendeler, yana devrilir (son kare tutulur)
    FOLD_F = {"ua": -10, "fa": 75, "fp": -160}
    FOLD_H = {"th": -6, "sh": -38, "bp": -49}
    dk = {"hz": [(0, 0), (14, -2.5), (36, -11.5), (46, -12.0), (64, -17.0), (90, -17.0)],
          "roll": [(0, 0), (14, -4), (36, 2), (64, 84), (70, 80), (90, 82)], "pitch": [(0, 0), (20, -3), (36, 0)], "tail_yaw": [(0, 0), (40, 0), (62, -45)],
          "hx": [(0, 0), (64, -1.5)], "neck": [(0, 0), (20, 12), (55, -10), (90, -14)], "head": [(0, 0), (20, 18), (60, -4), (90, -6)],
          "head_roll": [(0, 0), (60, 10)], "jaw": [(0, 2), (20, 34), (50, 20), (90, 10)],
          "tail_pitch": [(0, 4), (30, 20), (60, 0), (90, 0)], "tail_spread": [(0, 0), (40, 0), (60, -36)],
          "tail_wave": [(0, 4), (40, 2), (70, 0.5)], "tail_freq": [(0, 0.5)]}
    for s in F_:
        dk.update({"fik_" + s: [(0, 1), (1, 0)], "bik_" + s: [(0, 1), (1, 0)],
                   "ua_" + s: [(0, 0), (16, -5), (36, FOLD_F["ua"]), (90, FOLD_F["ua"] + (6 if s == "L" else 0))],
                   "fa_" + s: [(0, 0), (16, 40), (36, FOLD_F["fa"]), (90, FOLD_F["fa"] - (40 if s == "L" else 0))],
                   "fp_" + s: [(0, 0), (16, -90), (36, FOLD_F["fp"]), (90, FOLD_F["fp"] + (60 if s == "L" else 0))], "ftoe_" + s: [(0, 0), (16, 30), (36, 40)],
                   "th_" + s: [(0, 0), (16, -3), (36, FOLD_H["th"]), (90, FOLD_H["th"] + (12 if s == "L" else 0))],
                   "sh_" + s: [(0, 0), (16, -20), (36, FOLD_H["sh"]), (90, FOLD_H["sh"] + (20 if s == "L" else 0))],
                   "bp_" + s: [(0, 0), (16, -30), (36, FOLD_H["bp"])]})
    KS("death", 90, dk, notes="sendeler, bacaklar katlanip cokar (16-36), yana devrilir (36-64); son kare tutulur", breath=0.0)
    KS("summon", 90, {"hz": [(0, -52), (60, 0)], "follow": [(0, 1), (58, 1), (60, 0)], "follow_neg": [(0, 1)], "bend": [(0, 8), (60, 0), (66, 8), (80, 0)],
                      "neck": [(0, 14), (60, 0), (66, 20), (82, 0)], "head": [(0, 10), (60, 0), (66, 20), (82, 0)],
                      "jaw": [(0, 10), (56, 6), (66, 40), (80, 6), (90, 2)],
                      "tail_pitch": [(0, 40), (66, 40), (90, 4)], "tail_spread": [(0, 20), (66, 30), (90, 0)], "tail_wave": [(0, 8), (90, 4)], "tail_freq": [(0, 0.6)]},
       release=66, notes="kalca -52 m (tamamen yer alti) -> 0 (kare 60); kukreme kare 66. Alt kareler yer altinda (oyunda kesilir)")
    # ---------------- cokme: at gibi once on dizler, sonra arka (yere yatar)
    kk = {"hz": [(0, 0), (24, -5.5), (44, -11.5), (60, -11.5)], "pitch": [(0, 0), (22, -3), (44, 0), (60, 0)],
          "neck": [(0, 0), (40, 8), (60, 6)], "head": [(0, 0), (40, 6), (60, 4)],
          "tail_pitch": [(0, 4), (44, -16)], "tail_spread": [(0, 0), (44, 30)], "tail_wave": [(0, 4), (44, 2)], "jaw": [(0, 2)]}
    for s, sx in (("R", 1), ("L", -1)):
        # olculmus isaret: qx(+) kemigi one (+Y) dondurur. At yatisi: pazu geri-asagi, on kol one yatay, incik (kanon) on kolun altina geriye katlanir
        # (yuruyusteki salinim gibi negatif), arka incik ve topuk geriye yatay
        kk.update({"fik_" + s: [(0, 1), (1, 0)], "ua_" + s: [(0, 0), (20, -5), (44, -10), (60, -10)], "fa_" + s: [(0, 0), (20, 40), (44, 75), (60, 75)],
                   "fp_" + s: [(0, 0), (20, -90), (44, -160), (60, -160)], "ftoe_" + s: [(0, 0), (20, 30), (44, 40)],
                   "bik_" + s: [(0, 1), (1, 0)], "th_" + s: [(0, 0), (20, -3), (44, -6), (60, -6)], "sh_" + s: [(0, 0), (20, -20), (44, -38), (60, -38)],
                   "bp_" + s: [(0, 0), (20, -30), (44, -49), (60, -49)]})
    KS("kneel", 60, kk, notes="at gibi cokme: on dizler kare 20, yere yatar kare 44; son poz tutulur (oyun 999 sn oynatir)", breath=0.4)
    ek = {"hz": [(0, 0), (6, -2.0), (14, -11.5), (18, -11.5), (28, -17.0), (90, -17.0)], "roll": [(0, 0), (14, 4), (28, 82), (90, 82)],
          "hx": [(0, 0), (26, -1.5)], "jaw": [(0, 2), (20, 40), (40, 30), (60, 44), (90, 38)],
          "head": [(0, 0), (20, 24), (40, 6), (60, 26), (90, 14)], "neck": [(0, 0), (20, 16), (40, 0), (60, 18), (90, 10)],
          "head_roll": [(0, 0), (30, 10)], "tail_wave": [(0, 2.0)], "tail_freq": [(0, 1.4)], "tail_pitch": [(0, 0)], "tail_spread": [(0, 0), (20, -36)], "tail_yaw": [(0, 0), (20, -45)]}
    for s in F_:
        ek.update({"fik_" + s: [(0, 1), (1, 0)], "bik_" + s: [(0, 1), (1, 0)],
                   "ua_" + s: [(0, 0), (10, -10), (35, -22), (50, 0), (70, -18), (90, -10)], "fa_" + s: [(0, 0), (10, 75), (50, 40), (90, 75)],
                   "fp_" + s: [(0, 0), (10, -160), (50, -110), (90, -160)], "ftoe_" + s: [(0, 0), (10, 40)],
                   "th_" + s: [(0, 0), (10, -6), (40, 6), (60, -12), (80, 4), (90, -6)], "sh_" + s: [(0, 0), (10, -38), (60, -20), (90, -38)],
                   "bp_" + s: [(0, 0), (10, -49)]})
    KS("extract", 90, ek, notes="cokup yana yatar (0-26), katli bacaklarla kivranir (bijuu cekme)", breath=1.0)
    KS("ball", 36, {"neck": [(0, 0), (12, 12), (20, -8), (36, 0)], "head": [(0, 0), (12, 12), (20, -6), (36, 0)], "hy": [(0, 0), (12, -1.5), (20, 1.5), (36, 0)],
                    "jaw": [(0, 2), (12, 10), (20, 34), (28, 10), (36, 2)], "swell": [(0, 0), (12, 0.06), (20, 0)], "hz": [(0, 0), (20, -1.0), (36, 0)]},
       release=20, notes="agizdan cikis kare 20")
    bk = {"hz": [(0, 0), (8, -2.0), (126, -2.0)], "bend": [(0, 0), (8, 4), (72, 4), (90, -4), (100, 4), (126, 0)],
          "neck": [(0, 0), (10, 14), (72, 14), (82, 18), (92, -6), (96, -6), (104, 8), (126, 0)],
          "head": [(0, 0), (10, 16), (72, 16), (82, 20), (92, -4), (96, -4), (104, 8), (126, 0)],
          "jaw": [(0, 2), (8, 44), (70, 44), (78, 2), (90, 4), (94, 42), (104, 30), (126, 2)],
          "swell": [(0, 0), (72, 0), (80, 0.13), (92, 0.10), (95, 0.0)], "hy": [(0, 0), (94, 0), (98, -5), (110, -2), (126, 0)],
          "pitch": [(0, 0), (94, 0), (98, 7), (112, 0)],
          "tail_pitch": [(0, 4), (10, 42), (110, 42), (126, 4)], "tail_spread": [(0, 0), (10, 30), (126, 0)], "tail_fan_up": [(0, 0), (10, 10), (126, 0)],
          "tail_wave": [(0, 4), (10, 7)], "tail_freq": [(0, 0.8)]}
    for s, sx in (("R", 1), ("L", -1)):
        bk.update({"fx_" + s: [(0, 0), (8, 1.4 * sx)], "fy_" + s: [(0, 0), (8, 1.6)], "bx_" + s: [(0, 0), (8, 1.0 * sx)], "by_" + s: [(0, 0), (8, -1.4)]})
    KS("bijudama", 126, bk, release=95, notes="agiz acik toplama 8-70, yutma 72-80 (gogus siser), nisan 82-92, atis kare 95, geri tepme 95-110")
    KS("cast", 30, {"neck": [(0, 0), (8, 10), (14, -6), (30, 0)], "head": [(0, 0), (8, 10), (14, -8), (30, 0)], "jaw": [(0, 2), (8, 8), (14, 30), (22, 8), (30, 2)],
                    "hz": [(0, 0), (14, -0.8), (30, 0)]},
       release=14, notes="genel teknik cikisi kare 14 (agiz)")
    KS("breath", 54, {"hz": [(0, 0), (10, -1.8), (54, -1.8)], "bend": [(0, 0), (10, -4)], "neck": [(0, 0), (8, 12), (12, -6), (46, -6), (54, 0)],
                      "head": [(0, 0), (8, 12), (12, -2), (46, -2), (54, 0)], "jaw": [(0, 2), (8, 10), (12, 40), (46, 40), (54, 4)],
                      "head_yaw": [(12, 0), (24, 8), (36, -8), (46, 0)], "swell": [(0, 0), (8, 0.07), (14, 0)],
                      "tail_pitch": [(0, 4), (12, 30), (54, 4)]},
       release=12, notes="kaynar buhar nefesi: surekli akis 12-46 (agiz)")
    # ---------------- arka ayaklar ustune kalkma (at: on bacaklar havada tepinir)
    rk = {"pitch": [(0, 0), (8, -3), (20, 46), (30, 44), (42, 0)], "hz": [(0, 0), (8, -2.0), (20, 1.0), (30, 1.0), (42, 0)],
          "hy": [(0, 0), (20, -5.0), (30, -5.0), (42, 0)],
          "bend": [(0, 0), (20, -4), (30, -4), (42, 0)], "neck": [(0, 0), (20, -10), (30, -8), (42, 0)], "head": [(0, 0), (20, -12), (30, -10), (42, 0)],
          "jaw": [(0, 2), (16, 20), (22, 40), (32, 30), (42, 2)], "tail_pitch": [(0, 4), (20, 44), (30, 42), (42, 4)], "tail_spread": [(0, 0), (20, 20), (42, 0)],
          "tail_wave": [(0, 4), (20, 9)], "tail_freq": [(0, 0.7)]}
    for s, sx in (("R", 1), ("L", -1)):
        ph = 0 if s == "R" else 3
        rk.update({"fik_" + s: [(0, 1), (9, 1), (10, 0), (37, 0), (38, 1)],
                   "ua_" + s: [(10, 0), (18 + ph, 40), (24 + ph, 20), (30 + ph, 42), (38, 0)],
                   "fa_" + s: [(10, 0), (18 + ph, -110), (24 + ph, -40), (30 + ph, -100), (38, 0)], "fp_" + s: [(0, 0), (20, -40), (30, -30), (42, 0)],
                   "by_" + s: [(0, 0), (20, 2.0), (30, 2.0), (42, 0)]})
    KS("rear", 42, rk, release=22, notes="arka ayaklar ustune kalkar, tepe kare 20-30, kukreme kare 22; on toynaklar havada tepinir, kare 38'de yerde")
    gk = {"hz": [(0, 0), (14, -3.6), (39, -3.6)], "bend": [(0, 0), (14, -6)], "neck": [(0, 0), (14, -20)], "head": [(0, 0), (14, -22)],
          "jaw": [(0, 2), (14, 10)], "tail_spread": [(0, 0), (16, 60)],
          "tail_pitch": [(0, 4), (16, 40)], "tail_curl": [(0, 0), (16, 80)], "tail_wave": [(0, 4), (16, 1.5)], "tail_freq": [(0, 0.4)]}
    for s, sx in (("R", 1), ("L", -1)):
        gk.update({"fx_" + s: [(0, 0), (14, 1.2 * sx)], "fy_" + s: [(0, 0), (14, 1.2)], "by_" + s: [(0, 0), (14, -1.0)]})
    KS("guard", 39, gk, notes="savunma: alcalir, bas egik boynuzlar one kalkan gibi, kuyruklar one sarilir (kare 16'dan sonra tutulur)")
    KS("tails", 36, {"tail_pitch": [(0, 4), (10, 30), (18, 150), (26, 120), (36, 4)], "tail_spread": [(0, 0), (10, 40), (18, 8), (36, 0)],
                     "tail_wave": [(0, 4), (18, 1)], "tail_freq": [(0, 0.5)], "hz": [(0, 0), (10, -1.2), (18, -1.8), (36, 0)],
                     "bend": [(0, 0), (10, 6), (18, -6), (36, 0)], "jaw": [(0, 2), (18, 30), (36, 2)]},
       release=18, notes="bes kuyruk bas ustunden one kamci gibi iner, vurus kare 18")

    # ================== teknik aksiyonlari (sk_*) - efekt glb'leri kokuo_fx.json'da
    KS("sk_futton_boil", 54, {"hz": [(0, 0), (12, -1.6), (22, -0.6), (54, 0)], "bend": [(0, 0), (12, -4), (22, 6), (40, 4), (54, 0)],
                              "neck": [(0, 0), (12, -10), (22, 14), (40, 10), (54, 0)], "head": [(0, 0), (12, -6), (22, 8), (40, 6), (54, 0)],
                              "jaw": [(0, 2), (12, 6), (22, 34), (40, 30), (48, 4), (54, 2)], "swell": [(0, 0), (12, 0.10), (22, 0.0)],
                              "tail_pitch": [(0, 4), (22, 34), (54, 4)], "tail_spread": [(0, 0), (22, 30), (54, 0)], "tail_fan_up": [(0, 0), (22, 10), (54, 0)],
                              "tail_wave": [(0, 4), (22, 8)], "tail_freq": [(0, 0.8)]},
       release=22, notes="Futton Kaishin: gogus siser (4-12), bas kalkip buhar salinir kare 22 = hedefte kaynar bulut")
    hr = {"hz": [(0, 0), (10, -3.0), (14, -2.6), (18, -1.6), (30, -1.0), (40, 0)], "pitch": [(0, 0), (10, -3), (16, -8), (24, -4), (40, 0)],
          "hy": [(0, 0), (10, -2.5), (16, 3.0), (24, 1.5), (40, 0)],
          "bend": [(0, 0), (10, -6), (16, -2), (40, 0)], "neck": [(0, 0), (10, -18), (16, -26), (26, -20), (40, 0)],
          "head": [(0, 0), (10, -20), (16, -30), (26, -22), (40, 0)], "jaw": [(0, 2), (10, 12), (18, 18), (40, 2)],
          "tail_pitch": [(0, 4), (14, -14), (30, 0), (40, 4)], "tail_spread": [(0, 0), (14, -8), (40, 0)], "tail_wave": [(0, 4), (14, 8)], "tail_freq": [(0, 1.2)]}
    for s in F_:
        hr.update({"fy_" + s: [(0, 0), (10, -1.0), (16, 4.0), (24, 3.0), (40, 0)], "fz_" + s: [(0, 0), (12, 0), (15, 2.5), (20, 0)], "fp_" + s: [(0, 0), (12, 0), (15, -60), (20, 0)],
                   "by_" + s: [(0, 0), (10, 0.5), (16, -5.0), (24, -3.0), (40, 0)], "bp_" + s: [(0, 0), (16, 25), (24, 10), (40, 0)]})
    KS("sk_horn_ram", 40, hr, release=16,
       notes="Boynuz Hucumu: cokme + bas asagi (0-10), arka toynaklardan buhar itisi kare 10, boynuz temas kare 16; oyun koku 0.6 sn'de 32 m tasir")
    sb = {"hz": [(0, 0), (10, -3.0), (16, 0.8), (26, 0.2), (40, 0)], "bend": [(0, 0), (10, -8), (16, 6), (40, 0)], "neck": [(0, 0), (10, -14), (16, 18), (40, 0)],
          "head": [(0, 0), (10, -10), (16, 16), (40, 0)], "jaw": [(0, 2), (10, 8), (16, 36), (30, 10), (40, 2)], "swell": [(0, 0), (10, 0.12), (16, -0.02), (24, 0)],
          "tail_pitch": [(0, 4), (10, -10), (16, 50), (40, 4)], "tail_spread": [(0, 0), (10, -10), (16, 60), (40, 0)], "tail_fan_up": [(0, 0), (16, 14), (40, 0)],
          "tail_wave": [(0, 4), (16, 10)], "tail_freq": [(0, 1.0)]}
    for s, sx in (("R", 1), ("L", -1)):
        sb.update({"fx_" + s: [(0, 0), (10, -0.6 * sx), (16, 1.6 * sx), (40, 0)], "bx_" + s: [(0, 0), (10, -0.5 * sx), (16, 1.4 * sx), (40, 0)]})
    KS("sk_steam_burst", 40, sb, release=16, notes="Joki Boi: govde buzulur (0-10), kare 16'da her yone patlar (kuyruklar acilir)")
    mj = {"pitch": [(0, 0), (10, -3), (24, 40), (30, 38), (36, -4), (50, 0), (90, 0)], "hz": [(0, 0), (10, -2.0), (24, 1.0), (30, 1.0), (36, -2.6), (50, -1.4), (90, 0)],
          "hy": [(0, 0), (24, -4.5), (36, 0)],
          "neck": [(0, 0), (24, -8), (36, -14), (50, 16), (80, 12), (90, 0)], "head": [(0, 0), (24, -10), (36, -12), (50, 20), (80, 16), (90, 0)],
          "jaw": [(0, 2), (20, 20), (36, 24), (50, 44), (80, 40), (90, 2)], "swell": [(0, 0), (20, 0.10), (36, 0.0)],
          "tail_pitch": [(0, 4), (24, 46), (36, 44), (50, 60), (80, 55), (90, 4)], "tail_spread": [(0, 0), (36, 50), (80, 50), (90, 0)],
          "tail_fan_up": [(0, 0), (40, 16), (80, 16), (90, 0)], "tail_wave": [(0, 6), (36, 12)], "tail_freq": [(0, 1.2)]}
    for s in F_:
        mj.update({"fik_" + s: [(0, 1), (14, 1), (15, 0), (33, 0), (34, 1)], "ua_" + s: [(15, 0), (24, 44), (30, 30), (34, 0)],
                   "fa_" + s: [(15, 0), (24, -110), (30, -50), (34, 0)], "fp_" + s: [(0, 0), (24, -40), (34, 0)],
                   "fy_" + s: [(0, 0), (33, 0), (36, 3.0), (90, 3.0)]})
    KS("sk_futton_mojo", 90, mj, release=36,
       notes="Futton Mojo: arka ayaklar ustune kalkar (24), on toynaklar yere kare 36 = govdeden dev buhar firtinasi; kukreme 50-80 (alan kaynar)")
    hops = ((0, 12), (26, 38), (51, 63))
    gt = {"hz": [(0, 0)], "hy": [(0, 0)], "neck": [(0, 0)], "head": [(0, 0)], "pitch": [(0, 0)], "jaw": [(0, 2)],
          "tail_pitch": [(0, 4), (84, 4)], "tail_wave": [(0, 8)], "tail_freq": [(0, 1.4)], "tail_spread": [(0, -6)]}
    for (a, r) in hops:
        gt["hz"] += [(a + 4, -2.8), (r, -1.6), (r + 8, -1.0)]
        gt["hy"] += [(a + 4, -2.0), (r, 3.0), (r + 8, 1.0)]
        gt["neck"] += [(a + 4, -16), (r, -26), (r + 8, -10)]
        gt["head"] += [(a + 4, -18), (r, -30), (r + 8, -12)]
        gt["pitch"] += [(a + 4, -2), (r, -8), (r + 8, -2)]
        gt["jaw"] += [(a + 4, 10), (r, 20), (r + 8, 8)]
    for k_ in ("hz", "hy", "neck", "head", "pitch"):
        gt[k_] += [(84, 0)]
    gt["jaw"] += [(84, 2)]
    for s in F_:
        fy = [(0, 0)]; fz = [(0, 0)]; fp = [(0, 0)]; by = [(0, 0)]; bp = [(0, 0)]
        for (a, r) in hops:
            fy += [(a + 4, -0.8), (r, 3.5), (r + 8, 1.5)]
            fz += [(a + 6, 0), (a + 9, 2.4), (r, 0), (r + 8, 0)]
            fp += [(a + 6, 0), (a + 9, -60), (r, 0)]
            by += [(a + 4, 0.5), (r, -4.5), (r + 8, -1.5)]
            bp += [(a + 4, 0), (r, 22), (r + 8, 0)]
        fy += [(84, 0)]; fz += [(84, 0)]; by += [(84, 0)]; bp += [(84, 0)]
        gt.update({"fy_" + s: fy, "fz_" + s: fz, "fp_" + s: fp, "by_" + s: by, "bp_" + s: bp})
    KS("sk_gokaku_totsugeki", 84, gt, release=12,
       notes="Gokaku Totsugeki: uc boynuz hucumu, temaslar kare 12 / 38 / 63 (oyun 0.85 sn arayla her seferinde hedefe dondurup 0.6 sn'de tasir)")
    tk = {"hz": [(0, 0), (10, -3.2), (18, 0.6), (28, 0.2), (40, 0)], "hy": [(0, 0), (10, -1.0), (18, 2.0), (40, 0)],
          "pitch": [(0, 0), (10, -6), (18, 10), (28, 6), (40, 0)], "bend": [(0, 0), (10, -6), (18, 10), (40, 0)],
          "neck": [(0, 0), (10, -26), (18, 24), (28, 18), (40, 0)], "head": [(0, 0), (10, -32), (18, 34), (28, 24), (40, 0)],
          "jaw": [(0, 2), (10, 10), (18, 30), (30, 8), (40, 2)], "tail_pitch": [(0, 4), (10, -8), (18, 40), (40, 4)],
          "tail_spread": [(0, 0), (18, 30), (40, 0)], "tail_wave": [(0, 4), (18, 9)], "tail_freq": [(0, 1.0)]}
    for s in F_:
        tk.update({"fy_" + s: [(0, 0), (10, 1.5), (18, 1.0), (40, 0)], "by_" + s: [(0, 0), (10, 0.8), (18, -1.0), (40, 0)]})
    KS("sk_tsunoori", 40, tk, release=18, notes="Tsunoori: bas yere kadar egilir (10), boynuzlarla asagidan yukari savurur, temas kare 18 (boynuz uclari)")
    km = {"hz": [(0, 0), (12, -3.0), (24, -2.2), (30, -2.8), (60, -1.2)], "bend": [(0, 0), (12, -6), (24, 4), (30, -2), (60, 0)],
          "neck": [(0, 0), (12, -16), (24, 18), (30, 10), (60, -6)], "head": [(0, 0), (12, -14), (24, 20), (30, 8), (60, -8)],
          "jaw": [(0, 2), (12, 10), (24, 40), (34, 30), (50, 8), (60, 6)], "swell": [(0, 0), (12, 0.12), (24, 0.06), (30, 0.03)],
          "roll": [(0, 0), (26, 2), (30, -2), (34, 1.5), (38, -1), (60, 0)],
          "tail_pitch": [(0, 4), (24, 40), (60, 20)], "tail_spread": [(0, 0), (24, 44), (60, 20)], "tail_fan_up": [(0, 0), (24, 14), (60, 6)],
          "tail_wave": [(0, 4), (24, 10), (60, 7)], "tail_freq": [(0, 1.4)]}
    km.update({"fz_R": [(0, 0), (16, 0), (22, 8), (30, 0)], "fy_R": [(0, 0), (22, 3), (30, 2), (60, 2)], "fp_R": [(0, 0), (16, 0), (22, -80), (30, 0)]})
    KS("sk_kairiki_muso", 60, km, release=30,
       notes="Futton Kairiki Muso: chakra kaynar (gogus siser 0-12), kukreme 24, sag on toynak yere kare 30 = guc acilir; govdeden buhar (dongulu efekt)")
    jy = {"hz": [(0, 0), (14, -2.6), (24, -1.2), (60, -0.8)], "bend": [(0, 0), (14, -6), (24, 2), (60, 0)],
          "neck": [(0, 0), (14, -14), (24, 6), (60, 0)], "head": [(0, 0), (14, -10), (24, 4), (60, 0)],
          "jaw": [(0, 2), (14, 8), (24, 26), (40, 8), (60, 2)], "swell": [(0, 0), (14, 0.11), (24, 0.0)],
          "roll": [(0, 0), (16, 1.5), (18, -1.5), (20, 1.2), (22, -1.0), (24, 0)],
          "tail_pitch": [(0, 4), (24, 24), (60, 12)], "tail_spread": [(0, 0), (24, 36), (60, 20)], "tail_wave": [(0, 4), (24, 8)], "tail_freq": [(0, 1.0)]}
    for s, sx in (("R", 1), ("L", -1)):
        jy.update({"fx_" + s: [(0, 0), (14, 0.8 * sx)], "bx_" + s: [(0, 0), (14, 0.8 * sx)]})
    KS("sk_joki_no_yoroi", 60, jy, release=24, notes="Joki no Yoroi: govde gerilir, titrer (14-22), kare 24'te buhar zirhi acilir (dongulu efekt bedeni sarar)")
    fk = {"hy": [(0, 0), (8, -2.5), (14, 4.0), (22, 3.0), (34, 1.0), (48, 0)], "hz": [(0, 0), (8, -2.6), (14, 1.5), (22, 2.0), (34, 0.5), (48, 0)],
          "pitch": [(0, 0), (8, -4), (14, 24), (22, 34), (30, 20), (40, 0), (48, 0)], "bend": [(0, 0), (14, -4), (22, -8), (40, 0)],
          "neck": [(0, 0), (8, -12), (14, -6), (22, -16), (34, -4), (48, 0)], "head": [(0, 0), (8, -10), (22, -18), (48, 0)],
          "jaw": [(0, 2), (14, 18), (22, 30), (34, 10), (48, 2)],
          "tail_pitch": [(0, 4), (14, 20), (22, 34), (30, 24), (40, 4)], "tail_wave": [(0, 6), (14, 10)], "tail_freq": [(0, 1.2)]}
    for s in F_:
        fk.update({"fik_" + s: [(0, 1), (9, 1), (10, 0), (39, 0), (40, 1)],
                   "ua_" + s: [(10, 0), (16, 30), (22, -30), (28, -10), (40, 0)], "fa_" + s: [(10, 0), (16, -120), (22, -10), (28, -30), (40, 0)],
                   "fp_" + s: [(0, 0), (16, -30), (22, 10), (40, 0)],
                   "by_" + s: [(0, 0), (8, 0.0), (14, 4.0), (22, 4.0), (40, 0)], "bz_" + s: [(0, 0), (10, 0), (13, 1.2), (16, 0)]})
    KS("sk_fungokyaku", 48, fk, release=22,
       notes="Fungokyaku: arka toynaklardan buhar patlamasi kare 10-14 (atilir), arka ayaklar ustune kalkip iki on toynakla tekme, temas kare 22")
    KS("sk_joki_ho", 36, {"neck": [(0, 0), (10, 16), (18, -10), (24, -4), (36, 0)], "head": [(0, 0), (10, 16), (18, -10), (36, 0)],
                          "hy": [(0, 0), (10, -1.8), (18, 1.6), (36, 0)], "jaw": [(0, 2), (10, 12), (18, 40), (26, 12), (36, 2)],
                          "swell": [(0, 0), (10, 0.10), (18, 0)], "hz": [(0, 0), (18, -1.2), (36, 0)],
                          "tail_pitch": [(0, 4), (18, 30), (36, 4)]},
       release=18, notes="Futton Joki Ho: bas geri, gogus siser (0-10), basincli buhar topu agizdan kare 18")
