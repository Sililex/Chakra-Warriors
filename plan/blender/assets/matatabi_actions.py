"""Matatabi aksiyon listesi (matatabi.py build icinden cagrilir). Parametreler matatabi.pose_from'da:
pitch (+ burun yukari, kalca basinda), yaw, roll, hx/hy/hz kalca kaymasi, bend (+ on govde yukari), side, twist, neck, head, jaw (acik derece),
ears_back, tail_pitch / tail_yaw / tail_spread / tail_wave / tail_freq / tail_curl, swell (gogus sisme),
fx_/fy_/fz_/fp_<R|L> on bilek hedefi + pati egimi, fik_ 0 = FK (ua_, fa_), bx_/by_/bz_/bp_ arka topuk hedefi, bik_ 0 = FK (th_, sh_),
follow = ayak hedefleri kalca kaymasini izler (havada)."""
import math


def ACTIONS(M, rig, arm, rep):
    V, ss, FPS, REST = M.V, M.ss, M.FPS, M.REST
    front, hind, run_spec, breath_fn = M.front, M.hind, M.run_spec, M.breath_fn
    F_ = ("R", "L")

    def KS(name, n, keys, release=None, notes="", breath=0.5, loop=False):
        M.KS(rig, arm, name, n, keys, release, notes, breath, loop)

    # ---------------- idle (4 sn: nefes, bas bakinir, kulak seyirmesi, kuyruklar agir dalga)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        # v11 (kullanici: "atik durmuyor"): avci durusu - agirlik on bacaklarda, bas alcak-onde, sirt kalcaya dogru yukselir, kuyruklar kalkik
        o.update({"jaw": 1.5, "head_yaw": 6 * math.sin(2 * math.pi * t), "neck_yaw": 3 * math.sin(2 * math.pi * t - 0.4),
                  "roll": 0.8 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 6.0, "tail_freq": 1.0 / 4.0, "tail_pitch": 20, "tail_spread": 6,
                  "hx": 0.3 * math.sin(2 * math.pi * t + 0.7), "hy": 1.4, "pitch": -1.5, "bend": -2.0, "neck": 3.0,
                  "head": 3 + o["head"]})
        if 0.55 < t < 0.62:
            o["ear_flick_R"] = 16 * math.sin((t - 0.55) / 0.07 * math.pi)
        if 0.2 < t < 0.26:
            o["ear_flick_L"] = -14 * math.sin((t - 0.2) / 0.06 * math.pi)
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    # ---------------- idle_aggro (Matatabi.png: alcak, bas one, agiz acik hirlama, kulaklar geride, on patiler acik)
    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        # v11: sicramaya hazir kedi - on govde alcak, kalca yukarida + atilis oncesi kalca kipirdatmasi, arka ayaklar govde altinda toplu
        wig = math.sin(math.pi * min(1.0, max(0.0, (t - 0.5) / 0.3))) ** 2
        o.update({"hz": -4.4 + o["hz"], "hy": 2.2, "bend": -6, "pitch": -5.5, "neck": -16, "head": 12, "jaw": 16 + 4 * math.sin(4 * math.pi * t),
                  "ears_back": 30, "tail_wave": 9.0, "tail_freq": 3.0 / 4.0, "tail_pitch": 28, "tail_spread": 14, "head_yaw": 3 * math.sin(2 * math.pi * t),
                  "hx": 0.9 * wig * math.sin(2 * math.pi * 6 * t), "roll": 1.6 * wig * math.sin(2 * math.pi * 6 * t + 0.6)})
        o.update(front("R", 1.6, 3.4, 0)); o.update(front("L", -1.6, 1.8, 0))
        o.update(hind("R", 0.6, 1.8, 0)); o.update(hind("L", -0.6, 1.2, 0))
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- yurume (yanal sira: SolA, SolO, SagA, SagO) / kosu (doner dortnala)
    def walk_x(o, t):
        ph = 2 * math.pi * t
        pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.1))) ** 3
        # v11: kedi yuruyusu - omuz kurekleri sirayla kalkar, govde S kivrilir (side), bas sabit ve alcak, kuyruk kalkik
        o.update({"hz": -0.4 - 0.6 * pk, "hy": 0.8, "pitch": -1.2, "roll": 2.4 * math.sin(ph), "side": 6 * math.sin(ph + 0.6), "yaw": 2.0 * math.sin(ph),
                  "bend": -1.5 + 1.2 * math.sin(2 * ph), "neck": -2 + 2 * pk, "head": 5 - 2.5 * pk, "head_yaw": -4.5 * math.sin(ph + 0.6), "jaw": 2,
                  "tail_wave": 7.0, "tail_freq": 1.0 / (72 / FPS), "tail_pitch": 16, "tail_spread": 5, "breathe": 0.6 * math.sin(2 * ph)})
    # v11: uzun bacak = uzun adim (4.2 -> 4.6 m), basma payi 0.65 -> 0.712: kok hizi ayni (5.385 m/sn)
    M.gait(rig, arm, rep, "walk", 72, 4.6, 0.712, {"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}, 3.4, 3.0, walk_x)

    def run_x(o, t):
        ph = 2 * math.pi * t
        # v11: doner dortnala - omurga toplanip acilir (bend +-12), kalca yaylanir, bas sabit-alcak, kuyruk dengede yukarida
        o.update({"hz": -2.0 + 1.3 * math.sin(ph - 0.9), "hy": 0.6, "pitch": -1.0 + 4.0 * math.sin(ph + 0.4), "bend": -12 * math.cos(ph - 0.2),
                  "neck": -6 - 3 * math.sin(ph), "head": 9 + 3 * math.sin(ph), "ears_back": 34, "jaw": 8,
                  "tail_wave": 8.0, "tail_freq": 1.0 / (36 / FPS), "tail_pitch": 10, "tail_spread": 4, "roll": 1.5 * math.sin(ph)})
    # v11: uzanan adim (6.0 -> 6.6 m), basma payi 0.36 -> 0.396: kok hizi ayni (27.778 m/sn); pati yuksek salinir, yumusak iner
    M.gait(rig, arm, rep, "run", 36, 6.6, 0.396, {"HL": 0.0, "HR": 0.08, "FL": 0.45, "FR": 0.53}, 6.6, 6.0, run_x)

    M.turn(rig, arm, rep, "turn_l", 1)
    M.turn(rig, arm, rep, "turn_r", -1)

    # ---------------- kukreme
    KS("roar", 54, {"hz": [(0, 0), (10, -2.4), (18, -1.0), (40, -1.0), (54, 0)], "bend": [(0, 0), (10, -6), (18, 6), (40, 5), (54, 0)],
                    "neck": [(0, 0), (10, -14), (18, 14), (40, 12), (54, 0)], "head": [(0, 0), (10, -6), (18, 14), (40, 10), (54, 0)],
                    "jaw": [(0, 2), (10, 6), (18, 42), (40, 38), (48, 6), (54, 2)], "ears_back": [(0, 0), (12, 30), (44, 30), (54, 0)],
                    "swell": [(0, 0), (10, 0.06), (18, 0.0)], "tail_pitch": [(0, 5), (18, 40), (44, 35), (54, 5)], "tail_spread": [(0, 0), (18, 20), (54, 0)],
                    "tail_wave": [(0, 4), (18, 9), (54, 4)], "tail_freq": [(0, 0.5)]},
       release=18, notes="ses + mavi alev sok dalgasi kare 18")
    # ---------------- pence savurma (sag / sol)
    for s, sx in (("R", 1), ("L", -1)):
        o_ = "L" if s == "R" else "R"
        KS("swipe_" + s.lower(), 36, {
            "fx_" + s: [(0, 0), (8, 7 * sx), (16, -5 * sx), (24, -4 * sx), (36, 0)], "fy_" + s: [(0, 0), (8, 2), (16, 10), (24, 6), (36, 0)],
            "fz_" + s: [(0, 0), (8, 11), (16, 5), (24, 2), (32, 0)], "fp_" + s: [(0, 0), (8, -40), (16, 10), (36, 0)],
            "fx_" + o_: [(0, 0), (8, 0.6 * sx)], "twist": [(0, 0), (8, -10 * sx), (16, 12 * sx), (36, 0)],
            "side": [(0, 0), (8, 6 * sx), (16, -10 * sx), (36, 0)], "roll": [(0, 0), (8, -5 * sx), (16, 4 * sx), (36, 0)],
            "hz": [(0, 0), (8, -1.0), (16, -2.0), (36, 0)], "head_yaw": [(0, 0), (8, 10 * sx), (16, -16 * sx), (36, 0)],
            "jaw": [(0, 2), (12, 24), (20, 10), (36, 2)], "ears_back": [(0, 0), (10, 25), (30, 0)], "tail_yaw": [(0, 0), (16, -30 * sx), (36, 0)],
            "bend": [(0, 0), (8, 4), (16, -3), (36, 0)]},
           release=16, notes="pence temas kare 16 (%s on pati disaridan iceri)" % ("sag" if s == "R" else "sol"))
    # ---------------- iki pati yere carpar
    slam_k = {"hz": [(0, 0), (8, 1.0), (16, -1.4), (22, -0.9), (30, 0)], "bend": [(0, 0), (8, 14), (16, -6), (30, 0)],
              "pitch": [(0, 0), (8, 6), (16, -2), (30, 0)], "neck": [(0, 0), (8, 6), (16, -12), (30, 0)], "head": [(0, 0), (16, 6), (30, 0)],
              "jaw": [(0, 2), (8, 20), (16, 34), (24, 8), (30, 2)], "ears_back": [(0, 0), (8, 30), (30, 0)], "tail_pitch": [(0, 5), (8, 30), (16, 10), (30, 5)]}
    for s in F_:
        slam_k.update({"fy_" + s: [(0, 0), (8, 3), (16, 6), (24, 5), (30, 0)], "fz_" + s: [(0, 0), (8, 12), (16, 0)], "fp_" + s: [(0, 0), (8, -50), (16, 0)]})
    KS("slam", 30, slam_k, release=16, notes="iki on pati yere kare 16; vurus merkezi onde ~(0, 24, 0) m")
    KS("stomp", 45, {"fz_R": [(0, 0), (14, 9), (24, 0)], "fy_R": [(0, 0), (14, 3), (24, 3), (45, 3)], "fp_R": [(0, 0), (12, -45), (24, 0)],
                     "fx_R": [(0, 0), (14, 1.0), (24, 0.6), (45, 0.6)],
                     "roll": [(0, 0), (12, -3), (24, 2), (45, 0)], "hz": [(0, 0), (12, 0.5), (24, -1.8), (45, 0)], "bend": [(0, 0), (12, 5), (24, -3), (45, 0)],
                     "jaw": [(0, 2), (20, 18), (45, 2)], "ears_back": [(0, 0), (16, 22), (45, 0)]},
       release=24, notes="sag on pati yere kare 24; sonunda pati 3 m onde kalir (oyunda kok kaymaz)")
    KS("tail", 60, {"tail_yaw": [(0, 0), (18, -60), (28, 70), (34, 85), (60, 0)], "tail_pitch": [(0, 5), (18, 25), (28, 10), (60, 5)],
                    "tail_wave": [(0, 4), (20, 2), (40, 6)], "tail_freq": [(0, 0.5)], "yaw": [(0, 0), (18, 6), (28, -8), (60, 0)],
                    "side": [(0, 0), (18, 8), (28, -12), (60, 0)], "head_yaw": [(0, 0), (18, -10), (28, 16), (60, 0)], "jaw": [(0, 2), (26, 14), (60, 2)]},
       release=28, notes="iki kuyruk govdenin yanindan one supurur kare 22-34 (vurus kare 28)")
    leap_k = {"hz": [(0, 0), (10, -3.0), (13, -1.6), (24, 20), (36, -1.6), (40, -0.8), (45, 0)], "follow": [(0, 0), (12, 0), (14, 1), (34, 1), (36, 0)],
              "bend": [(0, 0), (10, -6), (16, 8), (24, 0), (36, -4), (45, 0)], "pitch": [(0, 0), (16, 10), (24, 0), (32, -6), (45, 0)],
              "neck": [(0, 0), (10, -8), (24, 6), (36, -6), (45, 0)], "ears_back": [(0, 0), (12, 30), (40, 0)],
              "tail_pitch": [(0, 5), (16, -10), (24, 25), (36, 10), (45, 5)], "jaw": [(0, 2), (24, 12), (45, 2)]}
    for s in F_:
        leap_k.update({"fz_" + s: [(0, 0), (14, 0), (20, 4), (28, 2), (34, 0.5), (36, 0)], "fy_" + s: [(0, 0), (14, 0), (20, 3), (30, 3), (36, 0)],
                       "fp_" + s: [(0, 0), (13, 0), (17, -40), (24, -50), (32, 0)],
                       "bz_" + s: [(0, 0), (14, 0), (20, 3), (30, 2), (35, 0)], "by_" + s: [(0, 0), (14, 0), (20, -3), (30, 1), (35, 0)],
                       "bp_" + s: [(0, 0), (13, 0), (16, -30), (24, -10), (34, 0)]})
    KS("leap", 45, leap_k, release=24, notes="kalca 20 m yukselir (kare 24 tepe); oyun ileri hizi verir; yere inis kare 36")
    KS("pounce", 45, M.pounce_k(45, 16, 30), release=30, notes="kedi atilmasi: arka sallanir (6-14), ucus 16-30, on patiler yere kare 30; oyun ileri hizi verir")
    KS("bite", 36, {"hy": [(0, 0), (8, -1.5), (16, 4.0), (24, 1.0), (36, 0)], "hz": [(0, 0), (8, -0.5), (16, -2.0), (36, 0)],
                    "neck": [(0, 0), (8, 8), (16, -10), (36, 0)], "head": [(0, 0), (8, 10), (16, -14), (36, 0)],
                    "jaw": [(0, 2), (10, 44), (16, 0), (22, 4), (36, 2)], "ears_back": [(0, 0), (8, 30), (30, 0)],
                    "bend": [(0, 0), (8, 4), (16, -6), (36, 0)], "tail_pitch": [(0, 5), (16, 20), (36, 5)]},
       release=16, notes="cene kapanir kare 16 (agiz kemigi onunde ~4 m)")
    KS("charge", 30, {"hz": [(0, 0), (12, -3.0), (30, -3.0)], "bend": [(0, 0), (12, -6), (30, -6)], "neck": [(0, 0), (12, -10), (24, 4), (30, 2)],
                      "head": [(0, 0), (12, 6), (24, 12), (30, 10)], "jaw": [(0, 2), (12, 18), (24, 40), (30, 36)], "swell": [(0, 0), (16, 0.08), (24, 0.02)],
                      "ears_back": [(0, 0), (10, 30)], "tail_pitch": [(0, 5), (14, 40)], "tail_spread": [(0, 0), (14, 20)], "tail_wave": [(0, 4), (14, 10)],
                      "tail_freq": [(0, 1.0)]},
       release=24, notes="agizda mavi alev toplanir 6-24, cikis kare 24 (Ao-bi Dama / Byoen Hoka oncesi)")
    KS("hit", 24, {"hy": [(0, 0), (3, -2.5), (24, 0)], "pitch": [(0, 0), (3, 7), (24, 0)], "head": [(0, 0), (3, 14), (12, -4), (24, 0)],
                   "neck": [(0, 0), (3, 8), (24, 0)], "jaw": [(0, 2), (3, 22), (24, 2)], "ears_back": [(0, 0), (3, 35), (20, 0)],
                   "roll": [(0, 0), (3, 3), (24, 0)], "tail_pitch": [(0, 5), (4, 30), (24, 5)]}, notes="vurus aninda kare 3'te en geri")
    # ---------------- olum: sendeler, yana devrilir (son kare tutulur)
    dk = {"hz": [(0, 0), (20, -2.5), (34, -4), (55, -13.6), (90, -13.6)], "roll": [(0, 0), (20, -4), (34, 6), (58, 82), (64, 78), (90, 80)],
          "hx": [(0, 0), (58, -1.5)], "neck": [(0, 0), (20, 10), (55, -6), (90, -10)], "head": [(0, 0), (20, 16), (60, -4), (90, -6)],
          "head_roll": [(0, 0), (60, 10)], "jaw": [(0, 2), (20, 34), (50, 20), (90, 10)], "ears_back": [(0, 0), (20, 30), (90, 20)],
          "tail_pitch": [(0, 5), (30, 20), (60, -20), (90, -24)], "tail_wave": [(0, 6), (60, 2), (90, 0)], "tail_freq": [(0, 0.5)]}
    for s, sx in (("R", 1), ("L", -1)):
        dk.update({"fik_" + s: [(0, 1), (33, 1), (34, 0)], "bik_" + s: [(0, 1), (33, 1), (34, 0)],
                   "ua_" + s: [(34, 0), (60, 18 if s == "R" else 30), (90, 20 if s == "R" else 26)],
                   "fa_" + s: [(34, 0), (60, -20), (90, -24)], "fp_" + s: [(34, 0), (60, -30)],
                   "th_" + s: [(34, 0), (60, 14 if s == "R" else 24)], "sh_" + s: [(34, 0), (60, -16)], "bp_" + s: [(34, 0), (60, -24)]})
    KS("death", 90, dk, notes="yana devrilir kare 55-60; son kare tutulur", breath=0.0)
    KS("summon", 90, {"hz": [(0, -48), (60, 0)], "follow": [(0, 1), (58, 1), (60, 0)], "follow_neg": [(0, 1)], "bend": [(0, 8), (60, 0), (66, 6), (80, 0)],
                      "neck": [(0, 14), (60, 0), (66, 14), (82, 0)], "head": [(0, 10), (60, 0), (66, 14), (82, 0)],
                      "jaw": [(0, 10), (56, 6), (66, 42), (80, 6), (90, 2)], "ears_back": [(0, 20), (60, 0), (66, 30), (90, 0)],
                      "tail_pitch": [(0, 40), (66, 40), (90, 5)], "tail_wave": [(0, 8), (90, 4)], "tail_freq": [(0, 0.6)]},
       release=66, notes="kalca -48 m (tamamen yer alti) -> 0 (kare 60); kukreme kare 66. Alt kareler yer altinda (oyunda kesilir)")
    kk = {"hz": [(0, 0), (40, -15.5), (60, -15.5)], "neck": [(0, 0), (40, 18), (60, 16)], "head": [(0, 0), (40, -16), (60, -14)],
          "ears_back": [(0, 0), (30, 8)], "tail_pitch": [(0, 5), (40, -20)], "tail_spread": [(0, 0), (40, 30)], "tail_wave": [(0, 4), (40, 2)], "jaw": [(0, 2)]}
    for s, sx in (("R", 1), ("L", -1)):
        kk.update({"fy_" + s: [(0, 0), (20, 4), (40, 8)], "fz_" + s: [(0, 0), (14, 3), (40, -1.6)], "fp_" + s: [(0, 0), (14, -40), (40, 40)],
                   "by_" + s: [(0, 0), (40, 9.0)], "bz_" + s: [(0, 0), (40, -4.4)], "bp_" + s: [(0, 0), (40, 72)], "fpitch_" + s: [(0, 0), (40, -10)]})
    KS("kneel", 60, kk, notes="yere yatar (sfenks) kare 40; son poz tutulur (oyun 999 sn oynatir)", breath=0.4)
    ek = {k: list(v) for k, v in dk.items()}
    ek["hz"] = [(0, 0), (20, -13.6), (90, -13.6)]; ek["roll"] = [(0, 0), (20, 80), (90, 80)]
    ek["jaw"] = [(0, 2), (20, 40), (40, 30), (60, 44), (90, 38)]; ek["head"] = [(0, 0), (20, 20), (40, 6), (60, 22), (90, 14)]
    ek["neck"] = [(0, 0), (20, 14), (40, 0), (60, 16), (90, 10)]
    ek["tail_wave"] = [(0, 10), (90, 12)]; ek["tail_freq"] = [(0, 1.4)]; ek["tail_pitch"] = [(0, 0), (90, 0)]
    for s in F_:
        ek["fik_" + s] = [(0, 1), (1, 0)]; ek["bik_" + s] = [(0, 1), (1, 0)]
        ek["ua_" + s] = [(0, 0), (20, 30), (35, 10), (50, 34), (70, 12), (90, 28)]
        ek["th_" + s] = [(0, 0), (20, 20), (40, 34), (60, 12), (80, 30), (90, 22)]
        ek["fa_" + s] = [(0, 0), (20, -30), (90, -30)]; ek["sh_" + s] = [(0, 0), (20, -20), (90, -20)]
    KS("extract", 90, ek, notes="yan yatmis, kivranir (Akatsuki_extracting_Matatabi)", breath=1.0)
    KS("ball", 36, {"neck": [(0, 0), (12, 10), (20, -8), (36, 0)], "head": [(0, 0), (12, 10), (20, -6), (36, 0)], "hy": [(0, 0), (12, -1.5), (20, 1.5), (36, 0)],
                    "jaw": [(0, 2), (12, 10), (20, 34), (28, 10), (36, 2)], "swell": [(0, 0), (12, 0.06), (20, 0)], "hz": [(0, 0), (20, -1.2), (36, 0)]},
       release=20, notes="agizdan cikis kare 20")
    bk = {"hz": [(0, 0), (8, -2.6), (126, -2.6)], "bend": [(0, 0), (8, 4), (72, 4), (90, -4), (100, 4), (126, 0)],
          "neck": [(0, 0), (10, 12), (72, 12), (82, 16), (92, -4), (96, -4), (104, 8), (126, 0)],
          "head": [(0, 0), (10, 14), (72, 14), (82, 18), (92, -6), (96, -6), (104, 8), (126, 0)],
          "jaw": [(0, 2), (8, 46), (70, 46), (78, 2), (90, 4), (94, 44), (104, 30), (126, 2)],
          "swell": [(0, 0), (72, 0), (80, 0.13), (92, 0.10), (95, 0.0)], "hy": [(0, 0), (94, 0), (98, -5), (110, -2), (126, 0)],
          "pitch": [(0, 0), (94, 0), (98, 7), (112, 0)], "ears_back": [(0, 0), (10, 30), (120, 30), (126, 0)],
          "tail_pitch": [(0, 5), (10, 45), (110, 45), (126, 5)], "tail_spread": [(0, 0), (10, 25), (126, 0)], "tail_wave": [(0, 4), (10, 7)], "tail_freq": [(0, 0.8)]}
    for s, sx in (("R", 1), ("L", -1)):
        bk.update({"fx_" + s: [(0, 0), (8, 1.8 * sx)], "fy_" + s: [(0, 0), (8, 2.0)], "bx_" + s: [(0, 0), (8, 1.2 * sx)], "by_" + s: [(0, 0), (8, -1.5)]})
    KS("bijudama", 126, bk, release=95, notes="agiz acik toplama 8-70, yutma 72-80 (gogus siser), nisan 82-92, atis kare 95, geri tepme 95-110")
    KS("cast", 30, {"neck": [(0, 0), (8, 8), (14, -6), (30, 0)], "head": [(0, 0), (8, 8), (14, -8), (30, 0)], "jaw": [(0, 2), (8, 8), (14, 30), (22, 8), (30, 2)],
                    "hz": [(0, 0), (14, -1.0), (30, 0)], "ears_back": [(0, 0), (10, 25), (30, 0)]},
       release=14, notes="genel teknik cikisi kare 14 (agiz)")
    KS("breath", 54, {"hz": [(0, 0), (10, -2.2), (54, -2.2)], "bend": [(0, 0), (10, -4)], "neck": [(0, 0), (8, 10), (12, -6), (46, -6), (54, 0)],
                      "head": [(0, 0), (8, 10), (12, -2), (46, -2), (54, 0)], "jaw": [(0, 2), (8, 10), (12, 40), (46, 40), (54, 4)],
                      "head_yaw": [(12, 0), (24, 8), (36, -8), (46, 0)], "swell": [(0, 0), (8, 0.07), (14, 0)], "ears_back": [(0, 0), (10, 30), (50, 0)],
                      "tail_pitch": [(0, 5), (12, 30), (54, 5)]},
       release=12, notes="mavi alev nefesi: surekli akis 12-46 (agiz)")
    rk = {"pitch": [(0, 0), (8, -3), (20, 50), (30, 48), (42, 0)], "hz": [(0, 0), (8, -2.5), (20, 0.5), (30, 0.5), (42, 0)],
          "hy": [(0, 0), (20, -4.0), (30, -4.0), (42, 0)],
          "bend": [(0, 0), (20, -6), (30, -6), (42, 0)], "neck": [(0, 0), (20, -18), (30, -16), (42, 0)], "head": [(0, 0), (20, -14), (30, -12), (42, 0)],
          "jaw": [(0, 2), (16, 20), (22, 42), (32, 30), (42, 2)], "ears_back": [(0, 0), (16, 30), (40, 0)], "tail_pitch": [(0, 5), (20, 60), (30, 58), (42, 5)],
          "tail_wave": [(0, 4), (20, 9)], "tail_freq": [(0, 0.7)]}
    for s in F_:
        rk.update({"fik_" + s: [(0, 1), (8, 1), (15, 0), (31, 0), (39, 1)], "ua_" + s: [(8, 0), (20, 38), (30, 30), (38, 0)],
                   "fa_" + s: [(8, 0), (20, -70), (30, -60), (38, 0)], "fp_" + s: [(0, 0), (9, 0), (20, -40), (30, -30), (42, 0)],
                   "by_" + s: [(0, 0), (20, 2.0), (30, 2.0), (42, 0)]})
    KS("rear", 42, rk, release=22, notes="arka ayaklar ustune kalkar, tepe kare 20-30, kukreme kare 22; on patiler kare 38'de yerde")
    gk = {"hz": [(0, 0), (14, -5.0), (39, -5.0)], "bend": [(0, 0), (14, -8)], "neck": [(0, 0), (14, -14)], "head": [(0, 0), (14, 4)],
          "ears_back": [(0, 0), (12, 40)], "jaw": [(0, 2), (14, 12)], "tail_spread": [(0, 0), (16, 80)],
          "tail_pitch": [(0, 5), (16, 30)], "tail_curl": [(0, 0), (16, 90)], "tail_wave": [(0, 4), (16, 1.5)], "tail_freq": [(0, 0.4)]}
    for s, sx in (("R", 1), ("L", -1)):
        gk.update({"fx_" + s: [(0, 0), (14, 1.5 * sx)], "fy_" + s: [(0, 0), (14, -1.0)]})
    KS("guard", 39, gk, notes="savunma: alcalir, kuyruklar one sarilir (kare 16'dan sonra tutulur)")
    KS("tails", 36, {"tail_pitch": [(0, 5), (10, 30), (18, 150), (26, 120), (36, 5)], "tail_spread": [(0, 0), (10, 30), (18, 8), (36, 0)],
                     "tail_wave": [(0, 4), (18, 1)], "tail_freq": [(0, 0.5)], "hz": [(0, 0), (10, -1.5), (18, -2.0), (36, 0)],
                     "bend": [(0, 0), (10, 6), (18, -6), (36, 0)], "jaw": [(0, 2), (18, 30), (36, 2)], "ears_back": [(0, 0), (12, 25), (34, 0)]},
       release=18, notes="iki kuyruk bas ustunden one kamci gibi iner, vurus kare 18")

    # ================== teknik aksiyonlari (sk_*) - efekt glb'leri matatabi_fx.json'da
    KS("sk_neko_pounce", 45, M.pounce_k(45, 14, 26, fwd=9.0, up=10.0), release=26,
       notes="Bakeneko Sicrayisi: ucus 14-26, patiler yere kare 26 = uc pence yarigi + konma halkasi")
    KS("sk_aobi_dama", 36, {"neck": [(0, 0), (8, 12), (14, -8), (20, -4), (36, 0)], "head": [(0, 0), (8, 12), (14, -8), (36, 0)],
                            "hy": [(0, 0), (8, -1.8), (14, 1.6), (36, 0)], "jaw": [(0, 2), (8, 14), (14, 40), (22, 12), (36, 2)],
                            "swell": [(0, 0), (8, 0.08), (14, 0)], "hz": [(0, 0), (14, -1.5), (36, 0)], "ears_back": [(0, 0), (8, 30), (32, 0)],
                            "tail_pitch": [(0, 5), (14, 30), (36, 5)]},
       release=14, notes="Ao-bi Dama: agizdan mavi alev topu kare 14 (tekrar ateslemede aksiyon yeniden oynatilir)")
    KS("sk_kaen_breath", 72, {"hz": [(0, 0), (10, -2.6), (72, -2.6)], "bend": [(0, 0), (10, -5)], "neck": [(0, 0), (10, 12), (14, -6), (60, -6), (72, 0)],
                              "head": [(0, 0), (10, 10), (14, -3), (60, -3), (72, 0)], "jaw": [(0, 2), (10, 10), (14, 44), (60, 44), (68, 4)],
                              "head_yaw": [(14, 0), (28, -16), (46, 16), (60, 0)], "neck_yaw": [(14, 0), (28, -8), (46, 8), (60, 0)],
                              "swell": [(0, 0), (10, 0.09), (16, 0)], "ears_back": [(0, 0), (10, 30), (66, 0)], "tail_pitch": [(0, 5), (14, 30), (72, 5)]},
       release=14, notes="Kaen: surekli mavi alev nefesi 14-60, bas sola-saga supurur (aci agiz kemiginden)")
    rr = {"pitch": [(0, 0), (8, -3), (24, 38), (30, 30), (34, 0), (60, 0)], "hz": [(0, 0), (8, -2.5), (24, 0.5), (34, -3.0), (46, -2.0), (60, 0)],
          "hy": [(0, 0), (24, -3.0), (34, 0)], "neck": [(0, 0), (24, -10), (34, -14), (46, 10), (60, 0)], "head": [(0, 0), (24, -6), (34, -8), (46, 14), (60, 0)],
          "jaw": [(0, 2), (20, 20), (34, 30), (42, 44), (54, 6), (60, 2)], "ears_back": [(0, 0), (16, 30), (56, 0)],
          "tail_pitch": [(0, 5), (24, 85), (34, 20), (60, 5)], "tail_spread": [(0, 0), (24, 40), (60, 0)], "tail_wave": [(0, 6), (24, 10)], "tail_freq": [(0, 0.8)]}
    for s in F_:
        rr.update({"fik_" + s: [(0, 1), (8, 1), (15, 0), (28, 0), (34, 1)], "ua_" + s: [(8, 0), (24, 40), (30, 20), (34, 0)],
                   "fa_" + s: [(8, 0), (24, -70), (30, -30), (34, 0)], "fp_" + s: [(0, 0), (9, 0), (24, -40), (34, 0)],
                   "fy_" + s: [(0, 0), (32, 0), (34, 3.0), (48, 3.0), (60, 0)]})
    KS("sk_aobi_rinkaku", 60, rr, release=34, notes="Ao-bi Rinkaku: arka ayaklar ustune kalkar (24), iki pati yere kare 34 = hedef cevresinde halka; kukreme 42 = orta patlar")
    hops = ((0, 20), (24, 44), (48, 68))
    hz = [(0, 0)]; fol = [(0, 0)]; pit = [(0, 0)]; jw = [(0, 2)]
    for (a, b) in hops:
        hz += [(a + 4, -2.4), ((a + b) // 2 + 2, 9.0), (b, -1.2)]
        fol += [(a + 5, 0), (a + 6, 1), (b - 1, 1), (b, 0)]
        pit += [(a + 5, -3), ((a + b) // 2, 10), (b, -2)]
        jw += [(a + 6, 30), (b, 36), (b + 3, 12)]
    hz += [(75, 0)]; pit += [(75, 0)]; jw += [(75, 2)]
    bkr = {"hz": hz, "follow": fol, "pitch": pit, "jaw": jw, "ears_back": [(0, 30), (70, 30), (75, 0)], "neck": [(0, -10), (75, 0)],
           "tail_pitch": [(0, 10), (75, 10)], "tail_wave": [(0, 8)], "tail_freq": [(0, 1.2)]}
    for s in F_:
        fy = [(0, 0)]; fz = [(0, 0)]; fp = [(0, 0)]
        for (a, b) in hops:
            fy += [(a + 6, 0), (a + 12, 7), (b, 5), (b + 3, 5)]
            fz += [(a + 6, 0), (a + 12, 5), (b - 2, 2), (b, 0), (b + 3, 0)]
            fp += [(a + 6, 0), (a + 12, -30), (b - 2, 15), (b, 0)]
        fy += [(75, 0)]; fz += [(75, 0)]
        bkr.update({"fy_" + s: fy, "fz_" + s: fz, "fp_" + s: fp})
    KS("sk_bakeneko_rengeki", 75, bkr, release=20, notes="Bakeneko Rengeki: uc sicrayis, pence temaslari kare 20 / 44 / 68 (oyun her sicrayista kok hedefe tasir)")
    KS("sk_byoen_hoka", 54, {"hz": [(0, 0), (16, -1.0), (30, -2.8), (54, 0)], "hy": [(0, 0), (16, -3.0), (30, 2.0), (38, -1.5), (54, 0)],
                             "pitch": [(0, 0), (16, 6), (30, -3), (38, 4), (54, 0)], "neck": [(0, 0), (16, 22), (30, -10), (40, 0), (54, 0)],
                             "head": [(0, 0), (16, 20), (30, -10), (40, 2), (54, 0)], "jaw": [(0, 2), (12, 20), (16, 34), (30, 48), (40, 20), (54, 2)],
                             "swell": [(0, 0), (16, 0.12), (28, 0.10), (31, 0)], "ears_back": [(0, 0), (12, 35), (50, 0)],
                             "tail_pitch": [(0, 5), (16, 50), (30, 15), (54, 5)], "tail_spread": [(0, 0), (16, 30), (54, 0)]},
       release=30, notes="Byoen Hoka: bas geri, gogus siser (6-28), dev ates topu agizdan kare 30, geri tepme 30-40")
    ds = {"pitch": [(0, 0), (10, 22), (20, 4), (40, 0)], "hz": [(0, 0), (10, 0.5), (20, -2.5), (40, 0)], "hy": [(0, 0), (10, -2.0), (20, 1.5), (40, 0)],
          "neck": [(0, 0), (10, -8), (20, -10), (40, 0)], "head": [(0, 0), (10, -2), (20, -4), (40, 0)], "jaw": [(0, 2), (10, 26), (20, 40), (30, 10), (40, 2)],
          "ears_back": [(0, 0), (8, 35), (36, 0)], "tail_pitch": [(0, 5), (10, 40), (40, 5)]}
    for s, sx in (("R", 1), ("L", -1)):
        ds.update({"fx_" + s: [(0, 0), (10, 5 * sx), (20, -4 * sx), (28, -2 * sx), (40, 0)], "fy_" + s: [(0, 0), (10, 4), (20, 9), (40, 0)],
                   "fz_" + s: [(0, 0), (10, 13), (20, 0.0), (40, 0)], "fp_" + s: [(0, 0), (10, -60), (20, 5), (40, 0)]})
    KS("sk_daibyo_sogeki", 40, ds, release=20, notes="Daibyo Sogeki: iki on pati yukaridan capraz iner (X), temas kare 20, onde ~(0, 26, 0)")
    rg = {"hz": [(0, 0), (12, -3.5), (30, -3.0), (38, -4.0), (50, -2.0), (66, 0)], "bend": [(0, 0), (12, -6), (30, 6), (38, -8), (66, 0)],
          "neck": [(0, 0), (12, -10), (30, 14), (38, -12), (50, 14), (66, 0)], "head": [(0, 0), (30, 16), (38, -6), (50, 14), (66, 0)],
          "jaw": [(0, 2), (30, 30), (38, 10), (48, 46), (60, 6), (66, 2)], "ears_back": [(0, 0), (10, 30), (62, 0)],
          "tail_pitch": [(0, 5), (12, 60), (30, 110), (38, 20), (66, 5)], "tail_spread": [(0, 0), (12, 40), (30, 10), (38, 30), (66, 0)],
          "tail_yaw": [(0, 0), (14, 40), (20, -40), (26, 40), (32, 0), (66, 0)], "tail_wave": [(0, 6), (12, 3)], "tail_freq": [(0, 1.0)]}
    for s in F_:
        rg.update({"fz_" + s: [(0, 0), (30, 0), (34, 5), (38, 0)], "fy_" + s: [(0, 0), (34, 2.5), (38, 3.0), (66, 0)], "fp_" + s: [(0, 0), (30, 0), (34, -40), (38, 0)]})
    KS("sk_nibi_rengokuen", 66, rg, release=38, notes="Nibi Rengokuen: kuyruklar bas ustunde doner (12-32), patiler yere kare 38 = hedef altindan hortum; kukreme 48")
