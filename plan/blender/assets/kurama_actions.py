"""Kurama aksiyon listesi (kurama.py build icinden cagrilir). Parametreler kurama.pose_from'da:
pitch (+ burun yukari, kalca basinda), yaw, roll, hx/hy/hz kalca kaymasi, bend, side, twist, neck, head, jaw (acik derece), ears_back,
tail_pitch / tail_yaw / tail_spread / tail_wave / tail_freq / tail_curl, tp_<a..i> / ty_<a..i> tek kuyruk, swell (gogus),
fx_/fy_/fz_/fp_<R|L> on bilek hedefi + el egimi, fik_ 0 = FK (ua_, uaz_, uay_, fa_, faz_), curl_<R|L> parmak kapanmasi,
bx_/by_/bz_/bp_ arka topuk hedefi, follow = ayak hedefleri kalca kaymasini izler (havada).
Kaynak: Storm 4 (refs/bijuu/kurama/storm): dort ayak tilki kosusu (s4_252-312), yari dik dovus (s4_37, s4_342), el ile Bijudama / Rasengan."""
import math

TL = "abcdefghi"


def ACTIONS(M, rig, arm, rep):
    V, ss, FPS = M.V, M.ss, M.FPS
    front, hind, run_spec, breath_fn = M.front, M.hind, M.run_spec, M.breath_fn
    F_ = ("R", "L")

    def KS(name, n, keys, release=None, notes="", breath=0.5, loop=False, releases=None):
        M.KS(rig, arm, name, n, keys, release, notes, breath, loop, releases)

    def upright(t0, t1, t2, t3, pitch=42, hy=-5.0, hz=1.0, arms=True):
        """yari dik kalkis (Storm 4 s4_342): t0-t1 kalkar, t2-t3 iner; arka ayaklar IK ile yerde"""
        k = {"pitch": [(0, 0), (t0, -2), (t1, pitch), (t2, pitch), (t3, 0)], "hy": [(0, 0), (t1, hy), (t2, hy), (t3, 0)],
             "hz": [(0, 0), (t0, -1.5), (t1, hz), (t2, hz), (t3, 0)], "bend": [(0, 0), (t1, 6), (t2, 6), (t3, 0)],
             "neck": [(0, 0), (t1, -26), (t2, -26), (t3, 0)], "head": [(0, 0), (t1, -16), (t2, -16), (t3, 0)]}
        for s in F_:
            k["by_" + s] = [(0, 0), (t1, 2.5), (t2, 2.5), (t3, 0)]
            if arms:
                k["fik_" + s] = [(0, 1), (t0, 1), (t0 + 6, 0), (t3 - 6, 0), (t3, 1)]
                k["ua_" + s] = [(t0, 0), (t1, -20), (t2, -20), (t3, 0)]
                k["fa_" + s] = [(t0, 0), (t1, -40), (t2, -40), (t3, 0)]
                k["uaz_" + s] = [(t0, 0), (t1, 10), (t2, 10), (t3, 0)]
        return k

    # ---------------- idle (4 sn): Kurama2 comelmis durus, bas alcak sirit, dokuz kuyruk agir dalga
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 2.0, "head_yaw": 5 * math.sin(2 * math.pi * t), "neck_yaw": 3 * math.sin(2 * math.pi * t - 0.4),
                  "roll": 0.6 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 5.0, "tail_freq": 1.0 / 4.0, "tail_pitch": 0, "tail_spread": 0,
                  "hx": 0.3 * math.sin(2 * math.pi * t + 0.7), "hy": 0.6, "bend": -1.0, "neck": 0.0, "head": o["head"]})
        if 0.55 < t < 0.62:
            o["ear_flick_R"] = 12 * math.sin((t - 0.55) / 0.07 * math.pi)
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"hz": -3.6 + o["hz"], "hy": 1.6, "bend": -5, "pitch": -4.0, "neck": -12, "head": 10, "jaw": 14 + 4 * math.sin(4 * math.pi * t),
                  "ears_back": 22, "tail_wave": 8.0, "tail_freq": 3.0 / 4.0, "tail_pitch": 14, "tail_spread": 10, "head_yaw": 3 * math.sin(2 * math.pi * t)})
        o.update(front("R", 2.0, 3.0, 0)); o.update(front("L", -2.0, 1.4, 0))
        o.update(hind("R", 0.8, 1.6, 0)); o.update(hind("L", -0.8, 1.0, 0))
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- yurume (yanal sira) / kosu (doner dortnala; Storm 4 s4_252-312 tilki kosusu)
    def walk_x(o, t):
        ph = 2 * math.pi * t
        pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.1))) ** 3
        o.update({"hz": -0.4 - 0.6 * pk, "hy": 0.6, "roll": 2.0 * math.sin(ph), "side": 5 * math.sin(ph + 0.6), "yaw": 1.8 * math.sin(ph),
                  "bend": -1.0 + 1.0 * math.sin(2 * ph), "neck": -1 + 2 * pk, "head": 3 - 2 * pk, "head_yaw": -4 * math.sin(ph + 0.6), "jaw": 3,
                  "tail_wave": 6.0, "tail_freq": 1.0 / (84 / FPS), "tail_pitch": -4, "tail_spread": -4, "breathe": 0.6 * math.sin(2 * ph)})
    M.gait(rig, arm, rep, "walk", 84, 5.0, 0.70, {"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}, 4.2, 3.8, walk_x)

    def run_x(o, t):
        ph = 2 * math.pi * t
        o.update({"hz": -2.2 + 1.4 * math.sin(ph - 0.9), "hy": 0.4, "pitch": -1.5 + 3.5 * math.sin(ph + 0.4), "bend": -10 * math.cos(ph - 0.2),
                  "neck": -8 - 3 * math.sin(ph), "head": 10 + 3 * math.sin(ph), "ears_back": 30, "jaw": 8,
                  "tail_wave": 6.0, "tail_freq": 1.0 / (40 / FPS), "tail_pitch": -18, "tail_spread": -14, "roll": 1.2 * math.sin(ph)})
    M.gait(rig, arm, rep, "run", 40, 7.5, 0.40, {"HL": 0.0, "HR": 0.08, "FL": 0.45, "FR": 0.53}, 7.5, 6.8, run_x)

    M.turn(rig, arm, rep, "turn_l", 1)
    M.turn(rig, arm, rep, "turn_r", -1)

    # ---------------- kukreme (Kyuubi_attack_on_Konoha: bas one-yukari, agiz sonuna kadar acik)
    KS("roar", 54, {"hz": [(0, 0), (10, -2.6), (18, -1.0), (40, -1.0), (54, 0)], "bend": [(0, 0), (10, -6), (18, 6), (40, 5), (54, 0)],
                    "neck": [(0, 0), (10, -14), (18, 12), (40, 10), (54, 0)], "head": [(0, 0), (10, -6), (18, 14), (40, 10), (54, 0)],
                    "jaw": [(0, 2), (10, 6), (18, 40), (40, 36), (48, 6), (54, 2)], "ears_back": [(0, 0), (12, 30), (44, 30), (54, 0)],
                    "swell": [(0, 0), (10, 0.06), (18, 0.0)], "tail_pitch": [(0, 0), (18, 24), (44, 20), (54, 0)], "tail_spread": [(0, 0), (18, 14), (54, 0)],
                    "tail_wave": [(0, 4), (18, 9), (54, 4)], "tail_freq": [(0, 0.5)]},
       release=18, notes="ses + sok dalgasi kare 18 (agiz)")
    for s, sx in (("R", 1), ("L", -1)):
        o_ = "L" if s == "R" else "R"
        KS("swipe_" + s.lower(), 36, {
            "fx_" + s: [(0, 0), (8, 8 * sx), (16, -6 * sx), (24, -4 * sx), (36, 0)], "fy_" + s: [(0, 0), (8, 3), (16, 12), (24, 7), (36, 0)],
            "fz_" + s: [(0, 0), (8, 14), (16, 5), (24, 2), (32, 0)], "fp_" + s: [(0, 0), (8, -40), (16, 10), (36, 0)],
            "curl_" + s: [(0, 0), (8, -10), (16, 20), (36, 0)],
            "fx_" + o_: [(0, 0), (8, 0.8 * sx)], "twist": [(0, 0), (8, -10 * sx), (16, 12 * sx), (36, 0)],
            "side": [(0, 0), (8, 6 * sx), (16, -10 * sx), (36, 0)], "roll": [(0, 0), (8, -5 * sx), (16, 4 * sx), (36, 0)],
            "hz": [(0, 0), (8, -1.0), (16, -2.0), (36, 0)], "head_yaw": [(0, 0), (8, 10 * sx), (16, -14 * sx), (36, 0)],
            "jaw": [(0, 2), (12, 24), (20, 10), (36, 2)], "ears_back": [(0, 0), (10, 25), (30, 0)], "tail_yaw": [(0, 0), (16, -20 * sx), (36, 0)],
            "bend": [(0, 0), (8, 4), (16, -3), (36, 0)]},
           release=16, notes="pence temas kare 16 (%s el disaridan iceri)" % ("sag" if s == "R" else "sol"))
    slam_k = {"hz": [(0, 0), (8, 1.4), (16, -1.6), (22, -1.0), (30, 0)], "bend": [(0, 0), (8, 14), (16, -6), (30, 0)],
              "pitch": [(0, 0), (8, 8), (16, -2), (30, 0)], "neck": [(0, 0), (8, 6), (16, -12), (30, 0)], "head": [(0, 0), (16, 6), (30, 0)],
              "jaw": [(0, 2), (8, 20), (16, 34), (24, 8), (30, 2)], "ears_back": [(0, 0), (8, 30), (30, 0)], "tail_pitch": [(0, 0), (8, 20), (16, 6), (30, 0)]}
    for s in F_:
        slam_k.update({"fy_" + s: [(0, 0), (8, 3), (16, 7), (24, 6), (30, 0)], "fz_" + s: [(0, 0), (8, 14), (16, 0)], "fp_" + s: [(0, 0), (8, -50), (16, 0)],
                       "curl_" + s: [(0, 0), (8, 60), (16, 70), (26, 0)]})
    KS("slam", 30, slam_k, release=16, notes="iki yumruk yere kare 16; vurus merkezi onde ~(0, 24, 0) m")
    KS("stomp", 45, {"bz_R": [(0, 0), (14, 8), (24, 0)], "by_R": [(0, 0), (14, 3), (24, 3), (45, 3)], "bp_R": [(0, 0), (12, -30), (24, 0)],
                     "roll": [(0, 0), (12, 4), (24, -2), (45, 0)], "hz": [(0, 0), (12, 0.8), (24, -1.8), (45, 0)], "pitch": [(0, 0), (12, 4), (24, -2), (45, 0)],
                     "jaw": [(0, 2), (20, 18), (45, 2)], "ears_back": [(0, 0), (16, 22), (45, 0)], "tail_pitch": [(0, 0), (14, 14), (24, -4), (45, 0)]},
       release=24, notes="sag arka ayak yere kare 24")
    KS("tail", 60, {"tail_yaw": [(0, 0), (18, -50), (28, 60), (34, 70), (60, 0)], "tail_pitch": [(0, 0), (18, 15), (28, -10), (60, 0)],
                    "tail_wave": [(0, 4), (20, 2), (40, 6)], "tail_freq": [(0, 0.5)], "yaw": [(0, 0), (18, 6), (28, -8), (60, 0)],
                    "side": [(0, 0), (18, 8), (28, -12), (60, 0)], "head_yaw": [(0, 0), (18, -10), (28, 16), (60, 0)], "jaw": [(0, 2), (26, 14), (60, 2)]},
       release=28, notes="dokuz kuyruk yandan one supurur kare 22-34 (vurus 28)")
    leap_k = {"hz": [(0, 0), (10, -3.4), (13, -1.8), (24, 22), (36, -1.8), (40, -0.8), (45, 0)], "follow": [(0, 0), (12, 0), (14, 1), (34, 1), (36, 0)],
              "bend": [(0, 0), (10, -6), (16, 8), (24, 0), (36, -4), (45, 0)], "pitch": [(0, 0), (16, 10), (24, 0), (32, -6), (45, 0)],
              "neck": [(0, 0), (10, -8), (24, 6), (36, -6), (45, 0)], "ears_back": [(0, 0), (12, 30), (40, 0)],
              "tail_pitch": [(0, 0), (16, -20), (24, 15), (36, 0)], "tail_spread": [(0, 0), (24, -20), (40, 0)], "jaw": [(0, 2), (24, 12), (45, 2)]}
    for s in F_:
        leap_k.update({"fz_" + s: [(0, 0), (14, 0), (20, 4), (28, 2), (34, 0.5), (36, 0)], "fy_" + s: [(0, 0), (14, 0), (20, 4), (30, 4), (36, 0)],
                       "fp_" + s: [(0, 0), (13, 0), (17, -40), (24, -50), (32, 0)],
                       "bz_" + s: [(0, 0), (14, 0), (20, 3), (30, 2), (35, 0)], "by_" + s: [(0, 0), (14, 0), (20, -3), (30, 1), (35, 0)],
                       "bp_" + s: [(0, 0), (13, 0), (16, -30), (24, -10), (34, 0)]})
    KS("leap", 45, leap_k, release=24, notes="kalca 22 m yukselir (kare 24 tepe); oyun ileri hizi verir; inis kare 36")
    KS("charge", 30, {"hz": [(0, 0), (12, -3.0), (30, -3.0)], "bend": [(0, 0), (12, -6), (30, -6)], "neck": [(0, 0), (12, -10), (24, 4), (30, 2)],
                      "head": [(0, 0), (12, 6), (24, 12), (30, 10)], "jaw": [(0, 2), (12, 18), (24, 40), (30, 36)], "swell": [(0, 0), (16, 0.08), (24, 0.02)],
                      "ears_back": [(0, 0), (10, 30)], "tail_pitch": [(0, 0), (14, 30)], "tail_spread": [(0, 0), (14, 16)], "tail_wave": [(0, 4), (14, 10)],
                      "tail_freq": [(0, 1.0)]},
       release=24, notes="agiz onunde chakra toplanir 6-24, cikis kare 24")
    KS("hit", 24, {"hy": [(0, 0), (3, -2.5), (24, 0)], "pitch": [(0, 0), (3, 7), (24, 0)], "head": [(0, 0), (3, 14), (12, -4), (24, 0)],
                   "neck": [(0, 0), (3, 8), (24, 0)], "jaw": [(0, 2), (3, 22), (24, 2)], "ears_back": [(0, 0), (3, 35), (20, 0)],
                   "roll": [(0, 0), (3, 3), (24, 0)], "tail_pitch": [(0, 0), (4, 24), (24, 0)]}, notes="vurus aninda kare 3'te en geri")
    dk = {"hz": [(0, 0), (20, -2.5), (34, -4), (55, -15.5), (90, -15.5)], "roll": [(0, 0), (20, -4), (34, 6), (58, 80), (64, 76), (90, 78)],
          "hx": [(0, 0), (58, -1.5)], "neck": [(0, 0), (20, 10), (55, -6), (90, -10)], "head": [(0, 0), (20, 16), (60, -4), (90, -6)],
          "head_roll": [(0, 0), (60, 10)], "jaw": [(0, 2), (20, 34), (50, 20), (90, 10)], "ears_back": [(0, 0), (20, 30), (90, 20)],
          "tail_pitch": [(0, 0), (30, 10), (60, -30), (90, -34)], "tail_wave": [(0, 6), (60, 2), (90, 0)], "tail_freq": [(0, 0.5)]}
    for s, sx in (("R", 1), ("L", -1)):
        dk.update({"fik_" + s: [(0, 1), (33, 1), (34, 0)], "bik_" + s: [(0, 1), (33, 1), (34, 0)],
                   "ua_" + s: [(34, 0), (60, 18 if s == "R" else 30), (90, 20 if s == "R" else 26)],
                   "fa_" + s: [(34, 0), (60, -20), (90, -24)], "fp_" + s: [(34, 0), (60, -30)], "curl_" + s: [(0, 0), (60, 40)],
                   "th_" + s: [(34, 0), (60, 14 if s == "R" else 24)], "sh_" + s: [(34, 0), (60, -16)], "bp_" + s: [(34, 0), (60, -24)]})
    KS("death", 90, dk, notes="yana devrilir kare 55-60; son kare tutulur", breath=0.0)
    KS("summon", 90, {"hz": [(0, -55), (60, 0)], "follow": [(0, 1), (58, 1), (60, 0)], "follow_neg": [(0, 1)], "bend": [(0, 8), (60, 0), (66, 6), (80, 0)],
                      "neck": [(0, 14), (60, 0), (66, 14), (82, 0)], "head": [(0, 10), (60, 0), (66, 14), (82, 0)],
                      "jaw": [(0, 10), (56, 6), (66, 40), (80, 6), (90, 2)], "ears_back": [(0, 20), (60, 0), (66, 30), (90, 0)],
                      "tail_pitch": [(0, 30), (66, 30), (90, 0)], "tail_spread": [(0, 10), (66, 20), (90, 0)], "tail_wave": [(0, 8), (90, 4)], "tail_freq": [(0, 0.6)]},
       release=66, notes="kalca -55 m (tamamen yer alti) -> 0 (kare 60); kukreme kare 66. Alt kareler yer altinda (oyunda kesilir)")
    kk = {"hz": [(0, 0), (40, -17.0), (60, -17.0)], "neck": [(0, 0), (40, 18), (60, 16)], "head": [(0, 0), (40, -16), (60, -14)],
          "ears_back": [(0, 0), (30, 8)], "tail_pitch": [(0, 0), (40, -30)], "tail_spread": [(0, 0), (40, 20)], "tail_wave": [(0, 4), (40, 2)], "jaw": [(0, 2)]}
    for s, sx in (("R", 1), ("L", -1)):
        kk.update({"fy_" + s: [(0, 0), (20, 4), (40, 8)], "fz_" + s: [(0, 0), (14, 3), (40, -1.4)], "fp_" + s: [(0, 0), (14, -40), (40, 30)],
                   "by_" + s: [(0, 0), (40, 9.5)], "bz_" + s: [(0, 0), (40, -4.6)], "bp_" + s: [(0, 0), (40, 72)]})
    KS("kneel", 60, kk, notes="yere yatar (Kurama_Sealed gibi) kare 40; son poz tutulur", breath=0.4)
    ek = {k: list(v) for k, v in dk.items()}
    ek["hz"] = [(0, 0), (20, -15.5), (90, -15.5)]; ek["roll"] = [(0, 0), (20, 78), (90, 78)]
    ek["jaw"] = [(0, 2), (20, 40), (40, 30), (60, 44), (90, 38)]; ek["head"] = [(0, 0), (20, 20), (40, 6), (60, 22), (90, 14)]
    ek["neck"] = [(0, 0), (20, 14), (40, 0), (60, 16), (90, 10)]
    ek["tail_wave"] = [(0, 10), (90, 12)]; ek["tail_freq"] = [(0, 1.4)]; ek["tail_pitch"] = [(0, 0), (90, -10)]
    for s in F_:
        ek["fik_" + s] = [(0, 1), (1, 0)]; ek["bik_" + s] = [(0, 1), (1, 0)]
        ek["ua_" + s] = [(0, 0), (20, 30), (35, 10), (50, 34), (70, 12), (90, 28)]
        ek["th_" + s] = [(0, 0), (20, 20), (40, 34), (60, 12), (80, 30), (90, 22)]
        ek["fa_" + s] = [(0, 0), (20, -30), (90, -30)]; ek["sh_" + s] = [(0, 0), (20, -20), (90, -20)]
    KS("extract", 90, ek, notes="yan yatmis, kivranir (Kurama_extraction)", breath=1.0)
    KS("ball", 36, {"neck": [(0, 0), (12, 10), (20, -8), (36, 0)], "head": [(0, 0), (12, 10), (20, -6), (36, 0)], "hy": [(0, 0), (12, -1.5), (20, 1.5), (36, 0)],
                    "jaw": [(0, 2), (12, 10), (20, 34), (28, 10), (36, 2)], "swell": [(0, 0), (12, 0.06), (20, 0)], "hz": [(0, 0), (20, -1.2), (36, 0)]},
       release=20, notes="agizdan cikis kare 20")
    # Bijudama (Kurama_forming_Bijuudama: agiz onunde toplanir, yutulur, agizdan atilir)
    bk = {"hz": [(0, 0), (8, -3.0), (126, -3.0)], "bend": [(0, 0), (8, 4), (72, 4), (90, -4), (100, 4), (126, 0)],
          "neck": [(0, 0), (10, 12), (72, 12), (82, 16), (92, -4), (96, -4), (104, 8), (126, 0)],
          "head": [(0, 0), (10, 14), (72, 14), (82, 18), (92, -6), (96, -6), (104, 8), (126, 0)],
          "jaw": [(0, 2), (8, 44), (70, 44), (78, 2), (90, 4), (94, 42), (104, 30), (126, 2)],
          "swell": [(0, 0), (72, 0), (80, 0.13), (92, 0.10), (95, 0.0)], "hy": [(0, 0), (94, 0), (98, -5), (110, -2), (126, 0)],
          "pitch": [(0, 0), (94, 0), (98, 7), (112, 0)], "ears_back": [(0, 0), (10, 30), (120, 30), (126, 0)],
          "tail_pitch": [(0, 0), (10, 34), (110, 34), (126, 0)], "tail_spread": [(0, 0), (10, 20), (126, 0)], "tail_wave": [(0, 4), (10, 7)], "tail_freq": [(0, 0.8)]}
    for s, sx in (("R", 1), ("L", -1)):
        bk.update({"fx_" + s: [(0, 0), (8, 2.2 * sx)], "fy_" + s: [(0, 0), (8, 2.0)], "bx_" + s: [(0, 0), (8, 1.4 * sx)], "by_" + s: [(0, 0), (8, -1.5)],
                   "curl_" + s: [(0, 0), (8, 40)]})
    KS("bijudama", 126, bk, release=95, notes="agiz acik toplama 8-70, yutma 72-80 (gogus siser), nisan 82-92, atis kare 95, geri tepme 95-110")
    KS("cast", 30, {"neck": [(0, 0), (8, 8), (14, -6), (30, 0)], "head": [(0, 0), (8, 8), (14, -8), (30, 0)], "jaw": [(0, 2), (8, 8), (14, 30), (22, 8), (30, 2)],
                    "hz": [(0, 0), (14, -1.0), (30, 0)], "ears_back": [(0, 0), (10, 25), (30, 0)]},
       release=14, notes="genel teknik cikisi kare 14 (agiz)")
    KS("breath", 54, {"hz": [(0, 0), (10, -2.2), (54, -2.2)], "bend": [(0, 0), (10, -4)], "neck": [(0, 0), (8, 10), (12, -6), (46, -6), (54, 0)],
                      "head": [(0, 0), (8, 10), (12, -2), (46, -2), (54, 0)], "jaw": [(0, 2), (8, 10), (12, 40), (46, 40), (54, 4)],
                      "head_yaw": [(12, 0), (24, 8), (36, -8), (46, 0)], "swell": [(0, 0), (8, 0.07), (14, 0)], "ears_back": [(0, 0), (10, 30), (50, 0)],
                      "tail_pitch": [(0, 0), (12, 20), (54, 0)]},
       release=12, notes="surekli agiz akisi 12-46")
    rk = upright(8, 20, 30, 42)
    rk.update({"jaw": [(0, 2), (16, 20), (22, 40), (32, 30), (42, 2)], "ears_back": [(0, 0), (16, 30), (40, 0)],
               "tail_pitch": [(0, 0), (20, 30), (30, 28), (42, 0)], "tail_spread": [(0, 0), (20, 20), (42, 0)], "tail_wave": [(0, 4), (20, 9)], "tail_freq": [(0, 0.7)]})
    for s in F_:
        rk["curl_" + s] = [(0, 0), (20, 30), (30, 30), (42, 0)]
    KS("rear", 42, rk, release=22, notes="arka ayaklar ustune yari dik kalkar (Storm 4 s4_342), tepe 20-30, kukreme 22; eller kare 42'de yerde")
    gk = {"hz": [(0, 0), (14, -5.0), (39, -5.0)], "bend": [(0, 0), (14, -8)], "neck": [(0, 0), (14, -14)], "head": [(0, 0), (14, 4)],
          "ears_back": [(0, 0), (12, 40)], "jaw": [(0, 2), (14, 12)], "tail_spread": [(0, 0), (16, -50)],
          "tail_pitch": [(0, 0), (16, 10)], "tail_curl": [(0, 0), (16, 90)], "tail_wave": [(0, 4), (16, 1.5)], "tail_freq": [(0, 0.4)]}
    for s, sx in (("R", 1), ("L", -1)):
        gk.update({"fx_" + s: [(0, 0), (14, 1.5 * sx)], "fy_" + s: [(0, 0), (14, -1.0)]})
    KS("guard", 39, gk, notes="savunma: alcalir, dokuz kuyruk kivrilip govdenin arkasinda-ustunde kalkan olur (kare 16'dan sonra tutulur)")
    KS("tails", 36, {"tail_pitch": [(0, 0), (10, 20), (18, 110), (26, 90), (36, 0)], "tail_spread": [(0, 0), (10, 20), (18, -20), (36, 0)],
                     "tail_wave": [(0, 4), (18, 1)], "tail_freq": [(0, 0.5)], "hz": [(0, 0), (10, -1.5), (18, -2.0), (36, 0)],
                     "bend": [(0, 0), (10, 6), (18, -6), (36, 0)], "jaw": [(0, 2), (18, 30), (36, 2)], "ears_back": [(0, 0), (12, 25), (34, 0)]},
       release=18, notes="dokuz kuyruk bas ustunden one kamci gibi iner, vurus kare 18")

    # ================== teknik aksiyonlari (sk_*) - efektler kurama_fx.json'da
    # Chakra Kaina: sag el one uzanir (chakra kolu ondan cikar) kare 18 yakalar, 30-44 geri ceker, 50 ezer (yumruk)
    ck = {"hz": [(0, 0), (12, -1.6), (50, -1.6), (66, 0)], "hy": [(0, 0), (18, 2.4), (44, -1.6), (66, 0)], "twist": [(0, 0), (18, -8), (44, 6), (66, 0)],
          "neck": [(0, 0), (18, -6), (44, 4), (66, 0)], "head": [(0, 0), (18, 8), (66, 0)], "jaw": [(0, 2), (18, 20), (50, 34), (66, 2)],
          "ears_back": [(0, 0), (12, 28), (60, 0)], "tail_pitch": [(0, 0), (18, 16), (66, 0)], "tail_spread": [(0, 0), (18, 12), (66, 0)],
          "fy_R": [(0, 0), (10, 3), (18, 11), (30, 9), (44, 1), (66, 0)], "fz_R": [(0, 0), (10, 8), (18, 6), (30, 6), (44, 5), (50, 3), (60, 0)],
          "fx_R": [(0, 0), (18, -2.0), (44, 0.5), (66, 0)], "fp_R": [(0, 0), (10, -30), (18, 20), (44, -10), (60, 0)],
          "curl_R": [(0, 0), (10, -15), (18, -10), (22, 60), (44, 60), (50, 90), (60, 0)]}
    KS("sk_chakra_kaina", 66, ck, release=18, releases=[18, 30, 44, 50],
       notes="Chakra Kaina: sag el one, chakra kolu yakalar kare 18, geri ceker 30-44, ezer 50 (efekt hand.R'den hedefe)")
    # Biju Hoko: govde toplanir, bas one firlar, sok dalgasi kukreme kare 16
    KS("sk_biju_hoko", 48, {"hz": [(0, 0), (8, -2.6), (16, -1.0), (40, -1.0), (48, 0)], "hy": [(0, 0), (8, -2.0), (16, 2.0), (40, 1.0), (48, 0)],
                            "bend": [(0, 0), (8, -6), (16, 4), (48, 0)], "neck": [(0, 0), (8, 10), (16, -14), (40, -12), (48, 0)],
                            "head": [(0, 0), (8, 10), (16, 12), (40, 10), (48, 0)], "jaw": [(0, 2), (8, 10), (16, 48), (38, 44), (48, 2)],
                            "swell": [(0, 0), (8, 0.10), (16, 0.0)], "ears_back": [(0, 0), (8, 40), (44, 0)],
                            "tail_pitch": [(0, 0), (16, 30), (40, 28), (48, 0)], "tail_spread": [(0, 0), (16, 24), (48, 0)], "tail_wave": [(0, 4), (16, 10)],
                            "tail_freq": [(0, 0.9)]},
       release=16, notes="Biju Hoko: agizdan koni sok dalgasi kare 16, 16-38 surer")
    # Bijudama Rasengan: yari dik kalkar, sag elde top doner (16-40), one atilip yere bastirir kare 46
    br = upright(6, 16, 36, 60, pitch=38, hy=-4.0)
    br["ua_R"] = [(6, 0), (16, 70), (36, 70), (42, 95), (46, 40), (56, 0)]
    br["fa_R"] = [(6, 0), (16, 25), (36, 25), (42, 10), (46, -10), (56, 0)]
    br["uaz_R"] = [(6, 0), (16, -10), (36, -10), (46, 0)]
    br["fik_R"] = [(0, 1), (6, 1), (12, 0), (50, 0), (58, 1)]
    br.update({"pitch": [(0, 0), (6, -2), (16, 38), (36, 38), (46, 10), (60, 0)], "hz": [(0, 0), (6, -1.5), (16, 1.0), (36, 1.0), (46, -3.0), (60, 0)],
               "hy": [(0, 0), (16, -4.0), (36, -4.0), (46, 3.0), (60, 0)], "twist": [(0, 0), (16, -6), (36, -12), (46, 10), (60, 0)],
               "jaw": [(0, 2), (16, 20), (36, 24), (46, 44), (56, 6), (60, 2)], "ears_back": [(0, 0), (16, 30), (56, 0)],
               "tail_pitch": [(0, 0), (16, 34), (46, 10), (60, 0)], "tail_spread": [(0, 0), (16, 20), (60, 0)], "tail_wave": [(0, 6), (16, 8)], "tail_freq": [(0, 0.9)],
               "curl_R": [(0, 0), (16, -10), (40, -10), (46, 20), (60, 0)]})
    KS("sk_bijudama_rasengan", 60, br, release=46, notes="Bijudama Rasengan: sag el ustunde top 12-44 (hand.R), yere bastirma kare 46 = kubbe patlama")
    # Kyubi Biso: dokuz kuyruk sirayla yukari kalkar ve yere carpar (her biri 4 kare arayla, 16-48)
    kb = {"hz": [(0, 0), (10, -2.0), (56, -2.0), (66, 0)], "bend": [(0, 0), (10, -4), (66, 0)], "neck": [(0, 0), (10, -8), (66, 0)],
          "head": [(0, 0), (10, 10), (66, 0)], "jaw": [(0, 2), (12, 30), (50, 26), (66, 2)], "ears_back": [(0, 0), (10, 30), (60, 0)],
          "tail_wave": [(0, 2)], "tail_freq": [(0, 0.3)]}
    order = [4, 3, 5, 2, 6, 1, 7, 0, 8]
    hits = []
    for j, i in enumerate(order):
        t = TL[i]
        h = 16 + 4 * j
        hits.append(h)
        kb["tp_" + t] = [(0, 0), (h - 10, 0), (h - 4, 70), (h, -70), (h + 6, -60), (min(66, h + 16), 0)]
    KS("sk_kyubi_biso", 66, kb, release=16, releases=hits,
       notes="Kyubi Biso: kuyruklar orta -> dis sirayla yere carpar; vurus kareleri %s (her biri kendi tail_<x>_12 ucunda)" % hits)
    # Bijudama Rendan: uc top ardarda (40, 70, 100)
    rd = {"hz": [(0, 0), (8, -3.0), (110, -3.0), (120, 0)], "ears_back": [(0, 0), (8, 30), (114, 0)],
          "tail_pitch": [(0, 0), (8, 34), (110, 34), (120, 0)], "tail_spread": [(0, 0), (8, 24), (120, 0)], "tail_wave": [(0, 6)], "tail_freq": [(0, 1.0)]}
    jw = [(0, 2)]; nk = [(0, 0)]; hd = [(0, 0)]; sw = [(0, 0)]; hy = [(0, 0)]
    for r_ in (40, 70, 100):
        jw += [(r_ - 24, 44), (r_ - 10, 4), (r_ - 2, 10), (r_, 44), (r_ + 6, 30)]
        nk += [(r_ - 24, 12), (r_ - 4, 16), (r_, -6), (r_ + 8, 6)]
        hd += [(r_ - 24, 14), (r_ - 4, 18), (r_, -6), (r_ + 8, 8)]
        sw += [(r_ - 12, 0), (r_ - 4, 0.12), (r_, 0.0)]
        hy += [(r_ - 1, 0), (r_ + 3, -4.0), (r_ + 12, -1.0)]
    jw += [(120, 2)]; nk += [(120, 0)]; hd += [(120, 0)]; hy += [(120, 0)]
    rd.update({"jaw": jw, "neck": nk, "head": hd, "swell": sw, "hy": hy})
    KS("sk_bijudama_rendan", 120, rd, release=40, releases=[40, 70, 100], notes="Bijudama Rendan: uc dev top ardarda agizdan, kare 40 / 70 / 100")
    # Kokuho: uc hizli sikistirilmis mermi (12, 20, 28) - kisa bas vuruslari
    kh = {"hz": [(0, 0), (6, -1.5), (34, -1.5), (42, 0)], "ears_back": [(0, 0), (6, 30), (40, 0)], "tail_pitch": [(0, 0), (8, 16), (42, 0)],
          "swell": [(0, 0), (6, 0.08), (12, 0.04), (20, 0.02), (28, 0.0)]}
    jw = [(0, 2), (6, 6)]; hd = [(0, 0), (6, 6)]; hy = [(0, 0)]
    for r_ in (12, 20, 28):
        jw += [(r_ - 2, 8), (r_, 36), (r_ + 3, 10)]
        hd += [(r_ - 2, 6), (r_, -6), (r_ + 3, 4)]
        hy += [(r_ - 1, 0), (r_ + 1, -1.4), (r_ + 4, 0)]
    jw += [(42, 2)]; hd += [(42, 0)]; hy += [(42, 0)]
    kh.update({"jaw": jw, "head": hd, "hy": hy})
    KS("sk_kokuho", 42, kh, release=12, releases=[12, 20, 28], notes="Kokuho: uc sikistirilmis chakra mermisi agizdan kare 12 / 20 / 28")
    # Kyubi Tatsumaki: kuyruklar bas ustunde doner (6-20), on eller yere kare 20 = hedefte hortum
    kt = {"hz": [(0, 0), (8, 1.0), (20, -2.4), (50, -1.6), (60, 0)], "pitch": [(0, 0), (8, 8), (20, -2), (60, 0)],
          "neck": [(0, 0), (8, 6), (20, -10), (60, 0)], "head": [(0, 0), (20, 10), (60, 0)], "jaw": [(0, 2), (20, 40), (40, 30), (60, 2)],
          "ears_back": [(0, 0), (10, 30), (56, 0)], "tail_pitch": [(0, 0), (8, 40), (20, 50), (44, 40), (60, 0)], "tail_spread": [(0, 0), (8, -30), (44, -30), (60, 0)],
          "tail_yaw": [(0, 0), (6, 50), (10, -50), (14, 50), (18, -50), (22, 50), (26, -50), (30, 50), (34, -50), (38, 40), (44, 0)],
          "tail_wave": [(0, 6), (8, 10)], "tail_freq": [(0, 1.4)]}
    for s in F_:
        kt.update({"fz_" + s: [(0, 0), (8, 10), (20, 0)], "fy_" + s: [(0, 0), (8, 2), (20, 4), (50, 4), (60, 0)], "fp_" + s: [(0, 0), (8, -40), (20, 0)],
                   "curl_" + s: [(0, 0), (8, 50), (20, 70), (40, 0)]})
    KS("sk_kyubi_tatsumaki", 60, kt, release=20, notes="Kyubi Tatsumaki: kuyruklar doner 6-38, yumruklar yere kare 20 = hedefte chakra hortumu")
    # Fu Kanchi: bas alcalir, gozler kapanir gibi yere egilir, kulaklar dik, sonra bas kalkar - algilama dalgasi kare 18
    KS("sk_fu_kanchi", 54, {"hz": [(0, 0), (12, -3.0), (40, -3.0), (54, 0)], "neck": [(0, 0), (12, -14), (18, 4), (40, 4), (54, 0)],
                            "head": [(0, 0), (12, -10), (18, 16), (40, 14), (54, 0)], "jaw": [(0, 2), (12, 0), (18, 10), (54, 2)],
                            "ears_back": [(0, 0), (12, -14), (40, -14), (54, 0)], "ear_flick_R": [(14, 0), (18, 12), (24, 0)],
                            "ear_flick_L": [(16, 0), (20, -12), (26, 0)], "head_yaw": [(18, 0), (28, 12), (38, -12), (46, 0)],
                            "tail_pitch": [(0, 0), (12, -10), (18, 20), (54, 0)], "tail_wave": [(0, 2), (18, 6)], "tail_freq": [(0, 0.5)]},
       release=18, notes="Fu Kanchi (Kotu Niyet Algisi): bas kalkar kare 18 = algi dalgasi head'den yayilir")
    # Kyubi Soga: sag pence 12, sol pence 22, iki el yere 36
    sg = {"hz": [(0, 0), (6, -1.0), (30, 1.4), (36, -1.8), (50, 0)], "bend": [(0, 0), (30, 12), (36, -6), (50, 0)],
          "pitch": [(0, 0), (30, 8), (36, -2), (50, 0)], "twist": [(0, 0), (6, -10), (12, 12), (16, 10), (22, -12), (28, 0)],
          "side": [(0, 0), (6, 6), (12, -8), (16, -6), (22, 8), (28, 0)], "jaw": [(0, 2), (12, 30), (22, 30), (36, 40), (50, 2)],
          "ears_back": [(0, 0), (6, 30), (46, 0)], "head_yaw": [(0, 0), (6, 8), (12, -12), (16, -8), (22, 12), (28, 0)],
          "tail_pitch": [(0, 0), (12, 20), (36, 6), (50, 0)], "tail_spread": [(0, 0), (12, 20), (50, 0)]}
    for s, sx, t0 in (("R", 1, 12), ("L", -1, 22)):
        sg.update({"fx_" + s: [(0, 0), (t0 - 6, 8 * sx), (t0, -6 * sx), (t0 + 4, -4 * sx), (30, 0)],
                   "fy_" + s: [(0, 0), (t0 - 6, 3), (t0, 12), (t0 + 4, 8), (30, 3), (36, 7), (50, 0)],
                   "fz_" + s: [(0, 0), (t0 - 6, 14), (t0, 5), (t0 + 4, 3), (30, 14), (36, 0)],
                   "fp_" + s: [(0, 0), (t0 - 6, -40), (t0, 10), (30, -50), (36, 0)],
                   "curl_" + s: [(0, 0), (t0 - 6, -10), (t0, 20), (t0 + 6, 0), (30, 60), (36, 70), (46, 0)]})
    KS("sk_kyubi_soga", 50, sg, release=12, releases=[12, 22, 36],
       notes="Kyubi Soga: sag pence kare 12, sol pence kare 22, iki yumruk yere kare 36 (yarik onde ~24 m)")
    # Biju Rasenshuriken: yari dik, sag el yukarida (16-56) shuriken buyur, kare 60 firlatir
    rs = upright(6, 16, 62, 80, pitch=40, hy=-4.5)
    rs["ua_R"] = [(6, 0), (16, 140), (54, 140), (60, 70), (66, 20), (80, 0)]
    rs["fa_R"] = [(6, 0), (16, 10), (54, 10), (60, -10), (80, 0)]
    rs["uaz_R"] = [(6, 0), (16, -15), (54, -15), (60, 0)]
    rs.update({"twist": [(0, 0), (16, -8), (54, -16), (60, 14), (72, 0)], "jaw": [(0, 2), (16, 20), (54, 24), (60, 44), (72, 8), (80, 2)],
               "ears_back": [(0, 0), (16, 30), (74, 0)], "tail_pitch": [(0, 0), (16, 40), (60, 20), (80, 0)], "tail_spread": [(0, 0), (16, 26), (80, 0)],
               "tail_wave": [(0, 6), (16, 10)], "tail_freq": [(0, 1.0)], "curl_R": [(0, 0), (16, -20), (54, -20), (60, 10), (80, 0)]})
    KS("sk_biju_rasenshuriken", 80, rs, release=60, notes="Biju Rasenshuriken: sag el yukarida shuriken 16-58 buyur (hand.R), firlatma kare 60")
