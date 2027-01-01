"""Chomei aksiyon listesi (chomei.py build icinden cagrilir). Parametreler chomei.pose_from'da:
yaw / pitch (+ burun yukari) / roll (+ sag yan asagi) govde C0 cevresinde, hx / hy / hz oteleme; bend, side, breathe, shrug (gogus);
neck, neck_yaw, head, head_yaw, head_roll, jaw (acik derece); belly (karin sisme orani);
abd_curl (+ karin one-alta kivrilir), abd_side, abd_wave, abd_freq; tail_pitch / tail_yaw / tail_wave / tail_freq / tail_curl;
kanat: beat_freq (Hz), beat_amp (derece), beat_ph, wing_sweep (hepsi one + / arkaya -), ws_R / ws_L (yan bazinda), wing_spread (yelpaze acikligi),
wing_fold (0..1 arkaya katla), wing_wrap (0..1 one, govdeyi sar), wing_curl (zar kivrimi), wing_flex;
bacaklar: lift_<F|M|H>[_R|_L], swing_, knee_, tar_ (derece), tuck (0..1 bacaklari topla), grab (pence kapat);
yer temasi: ik_<F|M|H>_<R|L> = 1 ve gx_ / gy_ / gz_ bilek (diz alti ucu) dunya hedefi.
Kok kemigi (root) hic oynamaz: ilerleme / donus oyunda. Chomei hep ucar; havadaki aksiyonlarda en alt nokta >= 0.6 m (olculur ve duzeltilir)."""
import math


def ACTIONS(M, rig, arm, rep):
    V, ss, FPS = M.V, M.S.ss, M.FPS
    run_spec = M.run_spec

    def hover(n, beats, amp=13.0, bob=0.7, cyc=1, grab=0.15):
        def fn(f):
            t = f / n
            ph = 2 * math.pi * beats * t
            b = math.sin(2 * math.pi * cyc * t)
            return {"beat_freq": beats * FPS / n, "beat_amp": amp, "hz": bob * math.sin(ph - 1.2) + 0.4 * b, "breathe": 1.4 * b, "head": -1.2 * b,
                    "abd_wave": 2.5, "abd_freq": cyc * FPS / n, "tail_wave": 3.0, "tail_freq": cyc * FPS / n, "grab": grab + 0.1 * b,
                    "lift_F": 2.0 * b, "lift_M": 1.5 * math.sin(2 * math.pi * cyc * t + 0.8), "lift_H": 1.5 * math.sin(2 * math.pi * cyc * t + 1.6),
                    "abd_curl": 1.5 * b, "pitch": 0.6 * math.sin(ph)}
        return fn

    def KS(name, n, keys, release=None, notes="", beats=None, amp=13.0, loop=False, contact=False):
        beats = beats if beats is not None else max(1, round(n / 20))
        M.KS(rig, arm, name, n, keys, release, notes, hover(n, beats, amp), loop, contact)

    def legs_ik(o, key, s, gx, gy, gz):
        o["ik_%s_%s" % (key, s)] = 1.0
        o["gx_%s_%s" % (key, s)] = gx; o["gy_%s_%s" % (key, s)] = gy; o["gz_%s_%s" % (key, s)] = gz

    # ---------------- idle (4 sn: havada asili, 6 kanat cirpisi, pence acilip kapanir, bas bakinir)
    n = 120
    base = hover(n, 6)

    def idle(f):
        t = f / n
        o = base(f)
        o.update({"head_yaw": 8 * math.sin(2 * math.pi * t), "neck_yaw": 4 * math.sin(2 * math.pi * t - 0.4), "jaw": 1.0 + 1.5 * (0.5 + 0.5 * math.sin(4 * math.pi * t)),
                  "roll": 1.2 * math.sin(2 * math.pi * t + 0.7), "hx": 0.4 * math.sin(2 * math.pi * t + 0.7)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True, notes="havada asili durus (en alt nokta >= 0.6 m); 6 kanat cirpisi / 4 sn")

    # ---------------- idle_aggro (one egik, pence kalkik ve acik, cene titrer, hizli cirpma)
    base2 = hover(n, 10, 19, 0.9)

    def idle_ag(f):
        t = f / n
        o = base2(f)
        o.update({"pitch": o["pitch"] - 6, "neck": 6, "head": -8 + o["head"], "jaw": 14 + 6 * math.sin(8 * math.pi * t), "head_yaw": 6 * math.sin(2 * math.pi * t),
                  "lift_F": 22 + 3 * math.sin(4 * math.pi * t), "swing_F": 18, "knee_F": -10, "tar_F": -12, "grab": -0.35 + 0.25 * math.sin(6 * math.pi * t),
                  "lift_M": 10, "wing_spread": 8, "tail_wave": 5.0, "tail_pitch": 14, "abd_curl": 8})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True, notes="saldiri bekleyisi: one egik, on pence kalkik / acik")

    # ---------------- walk / run: ucus (kok oyunda ilerler). Govde burun asagi, bacaklar toplu, karin arkada salinir
    n = 60
    bw = hover(n, 5, 16, 0.9)

    def walk(f):
        t = f / n
        o = bw(f)
        o.update({"pitch": o["pitch"] - 14, "head": 8, "neck": 4, "tuck": 0.35, "abd_curl": -12 + 3 * math.sin(2 * math.pi * t), "abd_wave": 4.0,
                  "wing_sweep": -8, "tail_wave": 5.0, "tail_pitch": -6, "roll": 2.5 * math.sin(2 * math.pi * t), "jaw": 2})
        return o
    run_spec(rig, arm, "walk", n, walk, loop=True, notes="yavas ucus (yurume yerine): oneri kok hizi 16 m/s, yerden yukseklik oyunun verdigi")
    ACT_X = M.ACT_INFO
    ACT_X["walk"]["root_speed_mps"] = 16.0
    n = 40
    br = hover(n, 5, 24, 1.1)

    def run(f):
        t = f / n
        o = br(f)
        o.update({"pitch": o["pitch"] - 26, "head": 18, "neck": 8, "tuck": 0.8, "abd_curl": -22 + 4 * math.sin(2 * math.pi * t), "abd_wave": 5.0,
                  "wing_sweep": -18, "wing_spread": -8, "tail_wave": 7.0, "tail_pitch": -14, "roll": 3.5 * math.sin(2 * math.pi * t), "jaw": 4})
        return o
    run_spec(rig, arm, "run", n, run, loop=True, notes="hizli ucus: oneri kok hizi 42 m/s")
    ACT_X["run"]["root_speed_mps"] = 42.0

    # ---------------- donusler: kok oyunda 45 derece / 1.8 sn doner; govde onden donup yana yatar
    for nm, sg in (("turn_l", 1), ("turn_r", -1)):
        KS(nm, 54, {"yaw": [(0, 0), (16, 14 * sg), (40, 8 * sg), (54, 0)], "roll": [(0, 0), (16, -12 * sg), (40, -6 * sg), (54, 0)],
                    "head_yaw": [(0, 0), (12, 16 * sg), (40, 6 * sg), (54, 0)], "abd_side": [(0, 0), (20, -18 * sg), (54, 0)],
                    "tail_yaw": [(0, 0), (24, -30 * sg), (54, 0)], "ws_R": [(0, 0), (16, 8 * sg), (54, 0)], "ws_L": [(0, 0), (16, -8 * sg), (54, 0)]},
           notes="yerinde donus (kok donusunu oyun verir 45 derece / 1.8 sn)", beats=4, amp=16)

    # ---------------- roar
    KS("roar", 60, {"pitch": [(0, 0), (10, -6), (20, 10), (46, 8), (60, 0)], "hz": [(0, 0), (10, -1.2), (20, 1.5), (60, 0)],
                    "neck": [(0, 0), (10, -8), (20, 12), (46, 10), (60, 0)], "head": [(0, 0), (10, -10), (20, 18), (46, 14), (60, 0)],
                    "jaw": [(0, 1), (10, 6), (20, 38), (46, 34), (54, 6), (60, 1)], "head_roll": [(20, 0), (25, 3), (30, -3), (35, 3), (40, -3), (46, 0)],
                    "wing_spread": [(0, 0), (20, 16), (46, 14), (60, 0)], "beat_amp": [(0, 14), (20, 26), (46, 24), (60, 14)],
                    "lift_F": [(0, 0), (20, 28), (46, 24), (60, 0)], "swing_F": [(0, 0), (20, 14), (60, 0)], "tar_F": [(0, 0), (20, -18), (60, 0)],
                    "lift_M": [(0, 0), (20, 16), (60, 0)], "tail_pitch": [(0, 0), (20, 24), (60, 0)], "abd_curl": [(0, 0), (10, 8), (20, -10), (60, 0)]},
       release=20, notes="kukreme + kanat titresimi kare 20", beats=4)

    # ---------------- pence savurma (on bacak geri-yukari -> yandan ice biçer)
    for s, sx in (("R", 1), ("L", -1)):
        o_ = "L" if s == "R" else "R"
        KS("swipe_" + s.lower(), 36, {
            "lift_F_" + s: [(0, 0), (9, 46), (16, 6), (24, 2), (36, 0)], "swing_F_" + s: [(0, 0), (9, -18), (16, 62), (24, 50), (36, 0)],
            "knee_F_" + s: [(0, 0), (9, 30), (16, -14), (36, 0)], "tar_F_" + s: [(0, 0), (9, 20), (16, -20), (36, 0)],
            "yaw": [(0, 0), (9, 10 * sx), (16, -14 * sx), (36, 0)], "roll": [(0, 0), (9, 6 * sx), (16, -6 * sx), (36, 0)],
            "head_yaw": [(0, 0), (9, 10 * sx), (16, -16 * sx), (36, 0)], "jaw": [(0, 1), (12, 24), (22, 10), (36, 1)],
            "lift_F_" + o_: [(0, 0), (9, 10), (36, 0)], "pitch": [(0, 0), (9, 4), (16, -8), (36, 0)], "hy": [(0, 0), (16, 2.5), (36, 0)]},
           release=16, notes="pence temasi kare 16 (on bacak %s yandan ice, oneri vurus noktasi govdenin ~(%d, 24, 22) m)" % ("sag" if sx > 0 else "sol", -6 * sx),
           beats=2)

    # ---------------- slam: dalis, iki on pence birden yere
    def slam(f):
        o = hover(40, 2, 14)(f)
        K = M.S.K({"hz": [(0, 0), (10, 3), (20, -13.5), (28, -12.5), (40, 0)], "pitch": [(0, 0), (10, 10), (20, -16), (28, -14), (40, 0)],
                   "jaw": [(0, 1), (10, 20), (20, 32), (40, 1)], "head": [(0, 0), (10, 10), (20, -6), (40, 0)], "tail_pitch": [(0, 0), (10, -10), (20, 20), (40, 0)],
                   "wing_sweep": [(0, 0), (10, -24), (20, 30), (30, 10), (40, 0)], "lift_M": [(0, 0), (20, 18), (40, 0)], "abd_curl": [(0, 0), (10, 10), (20, -12), (40, 0)]})(f)
        for k, v in K.items():
            o[k] = o.get(k, 0.0) + v
        k = ss((f - 12) / 8.0) * (1 - ss((f - 30) / 8.0))
        for s, sx in (("R", 1), ("L", -1)):
            if k > 0.01:
                legs_ik(o, "F", s, sx * 13.0, 15.0, 4.6 + (1 - k) * 18.0)
            else:
                o["lift_F_" + s] = 30 * ss(f / 10.0)
        return o
    run_spec(rig, arm, "slam", 40, slam, release=20, contact=True, notes="iki on pence yere kare 20; vurus merkezi onde ~(0, 22, 0) m")

    def stomp(f):
        o = hover(45, 2, 14)(f)
        K = M.S.K({"hz": [(0, 0), (12, 2), (24, -12.5), (32, -11.5), (45, 0)], "pitch": [(0, 0), (12, 6), (24, -12), (45, 0)], "roll": [(0, 0), (12, -6), (24, 4), (45, 0)],
                   "jaw": [(0, 1), (14, 14), (26, 26), (45, 1)], "head_yaw": [(0, 0), (24, 8), (45, 0)], "lift_F_L": [(0, 0), (20, 20), (45, 0)],
                   "wing_sweep": [(0, 0), (12, -20), (24, 24), (45, 0)]})(f)
        for k, v in K.items():
            o[k] = o.get(k, 0.0) + v
        k = ss((f - 16) / 8.0) * (1 - ss((f - 34) / 8.0))
        if k > 0.01:
            legs_ik(o, "F", "R", 13.5, 15.5, 4.6 + (1 - k) * 18.0)
        else:
            o["lift_F_R"] = 34 * ss(f / 12.0)
        return o
    run_spec(rig, arm, "stomp", 45, stomp, release=24, contact=True, notes="sag on pence yere kare 24, vurus ~(13, 18, 0) m")

    KS("tail", 60, {"yaw": [(0, 0), (16, 14), (30, -20), (42, -16), (60, 0)], "tail_yaw": [(0, 0), (16, 70), (28, -120), (40, -110), (60, 0)],
                    "tail_pitch": [(0, 0), (16, 14), (28, 24), (60, 0)], "abd_side": [(0, 0), (16, 22), (28, -30), (60, 0)], "abd_curl": [(0, 0), (16, 10), (28, 14), (60, 0)],
                    "roll": [(0, 0), (16, 6), (30, -8), (60, 0)], "head_yaw": [(0, 0), (16, -16), (30, 16), (60, 0)], "jaw": [(0, 1), (28, 14), (60, 1)],
                    "ws_R": [(0, 0), (28, 20), (60, 0)], "ws_L": [(0, 0), (28, -10), (60, 0)]},
       release=28, notes="kuyruk + karin yandan one kamci kare 20-36 (vurus kare 28)", beats=3)

    KS("leap", 54, {"hz": [(0, 0), (12, -2.5), (28, 18), (36, 14), (42, 1), (54, 0)], "pitch": [(0, 0), (12, 6), (24, 12), (34, -20), (42, -12), (54, 0)],
                    "beat_amp": [(0, 14), (12, 30), (28, 30), (36, 10), (42, 26), (54, 14)], "wing_sweep": [(0, 0), (12, -26), (20, 24), (34, -20), (42, 10), (54, 0)],
                    "tuck": [(0, 0), (20, 0.8), (34, 0.6), (40, 0), (54, 0)], "lift_F": [(0, 0), (36, 0), (40, 34), (54, 0)], "tar_F": [(0, 0), (38, -20), (42, 20), (54, 0)],
                    "jaw": [(0, 1), (36, 6), (40, 30), (54, 1)], "abd_curl": [(0, 0), (12, 14), (24, -16), (40, 10), (54, 0)]},
       release=40, notes="kalca +18 m yukselir (kare 28), sonra hedefe dalis: pence vurusu kare 40 (havada; oyun ileri hiz verir)", beats=3)

    KS("charge", 30, {"pitch": [(0, 0), (8, 6), (14, -30), (24, -26), (30, 0)], "hy": [(0, 0), (8, -2.5), (14, 7), (24, 6), (30, 0)], "hz": [(0, 0), (8, 1.0), (14, -3), (30, 0)],
                      "head": [(0, 0), (8, 8), (14, -18), (24, -14), (30, 0)], "wing_fold": [(0, 0), (8, 0.0), (14, 0.55), (24, 0.5), (30, 0)],
                      "tuck": [(0, 0), (14, 0.7), (30, 0)], "jaw": [(0, 1), (14, 12), (30, 1)], "abd_curl": [(0, 0), (14, -20), (30, 0)]},
       release=14, notes="genel 'charge' (1.0 sn): boynuz onde govde one atilir, kanatlar arkaya yatar", beats=2, amp=20)

    KS("hit", 24, {"pitch": [(0, 0), (4, 10), (12, 3), (24, 0)], "hy": [(0, 0), (4, -3.0), (12, -1.0), (24, 0)], "hz": [(0, 0), (4, 1.5), (24, 0)],
                   "head": [(0, 0), (4, 16), (12, 4), (24, 0)], "head_yaw": [(0, 0), (4, -14), (12, -5), (24, 0)], "jaw": [(0, 1), (4, 22), (14, 6), (24, 1)],
                   "abd_curl": [(0, 0), (4, 16), (24, 0)], "wing_sweep": [(0, 0), (4, 20), (14, -6), (24, 0)], "roll": [(0, 0), (4, 6), (12, -3), (24, 0)],
                   "grab": [(0, 0), (4, 0.6), (24, 0)]},
       release=2, notes="vurus aninda kare 2-4 en geri", beats=1)

    KS("death", 90, {"hz": [(0, 0), (12, 2), (60, -42), (90, -42)], "pitch": [(0, 0), (12, 10), (60, -6), (90, -8)], "roll": [(0, 0), (40, 14), (70, 22), (90, 24)],
                     "beat_amp": [(0, 14), (12, 30), (40, 6), (60, 0), (90, 0)], "wing_fold": [(0, 0), (40, 0.3), (64, 0.75), (90, 0.8)],
                     "wing_curl": [(0, 0), (64, -10), (90, -12)], "head": [(0, 0), (12, 20), (50, -14), (90, -20)], "jaw": [(0, 1), (12, 34), (50, 14), (90, 8)],
                     "lift_F": [(0, 0), (30, 20), (70, -30), (90, -34)], "lift_M": [(0, 0), (70, -30), (90, -34)], "lift_H": [(0, 0), (70, -26), (90, -30)],
                     "knee_F": [(0, 0), (60, -30), (90, -40)], "knee_M": [(0, 0), (60, -30), (90, -40)], "knee_H": [(0, 0), (60, -30), (90, -40)],
                     "abd_curl": [(0, 0), (30, 20), (64, -30), (90, -34)], "tail_wave": [(0, 3), (60, 0.5), (90, 0)], "abd_wave": [(0, 2.5), (60, 0.3), (90, 0)]},
       release=60, contact=True, notes="kanatlar durur, yere duser (karin + bacaklar yere ~kare 60, yere girme olculup engellendi); son kare tutulur", beats=3)

    KS("summon", 90, {"hz": [(0, -62), (50, -8), (64, 2.0), (76, -0.6), (90, 0)], "pitch": [(0, 30), (50, 12), (64, -4), (90, 0)],
                      "wing_fold": [(0, 1.0), (40, 0.9), (60, 0.0)], "wing_spread": [(50, 0), (66, 18), (80, 10), (90, 0)], "beat_amp": [(0, 2), (50, 6), (62, 30), (90, 14)],
                      "neck": [(0, -10), (50, -4), (66, 12), (90, 0)], "head": [(0, -16), (50, -4), (66, 18), (78, 12), (90, 0)],
                      "jaw": [(0, 1), (60, 8), (66, 36), (80, 30), (90, 1)], "tuck": [(0, 1.0), (50, 0.8), (66, 0.0)], "abd_curl": [(0, 20), (50, 10), (66, -8), (90, 0)]},
       release=66, contact="below", notes="kalca -62 m'den (yer alti) yukari cikar, kanatlar acilir + kukreme kare 66. Alt kareler yerin altinda (gizli)", beats=6)

    def kneel(f):
        o = hover(60, 2, 8, 0.3)(f)
        K = M.S.K({"hz": [(0, 0), (30, -16.5), (60, -17.0)], "pitch": [(0, 0), (30, -6), (60, -6)], "head": [(0, 0), (30, -10), (60, -12)], "neck": [(0, 0), (30, -6), (60, -8)],
                   "wing_fold": [(0, 0), (30, 0.6), (60, 0.7)], "beat_amp": [(0, 6), (30, 2), (60, 0)], "abd_curl": [(0, 0), (30, -28), (60, -30)],
                   "tail_wave": [(0, 1.5), (60, 0.3)], "lift_H": [(0, 0), (30, -18), (60, -20)], "jaw": [(0, 1), (60, 2)]})(f)
        for k, v in K.items():
            o[k] = o.get(k, 0.0) + v
        k = ss(f / 30.0)
        for s, sx in (("R", 1), ("L", -1)):
            legs_ik(o, "F", s, sx * 15.0, 16.0, 4.6 + (1 - k) * 14.0)
            legs_ik(o, "M", s, sx * 19.0, 6.0, 4.6 + (1 - k) * 12.0)
        return o
    run_spec(rig, arm, "kneel", 60, kneel, release=30, contact=True, notes="yere iner: on + orta penceler yerde, kanatlar arkaya katli, karin yere yakin; son poz tutulur")

    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        o = hover(n, 9, 26, 1.0)(f)
        o.update({"pitch": 6 + 4 * math.sin(ph), "neck": 10 + 6 * math.sin(2 * ph), "head": 14 + 8 * math.sin(2 * ph), "head_yaw": 20 * math.sin(ph),
                  "neck_yaw": 10 * math.sin(ph), "jaw": 26 + 8 * math.sin(3 * ph), "roll": 6 * math.sin(ph + 1), "yaw": 5 * math.sin(ph),
                  "tail_wave": 9, "abd_wave": 7, "abd_curl": 10 * math.sin(2 * ph), "wing_spread": 10 + 8 * math.sin(2 * ph),
                  "lift_F": 26 + 10 * math.sin(3 * ph), "lift_M": 16 + 8 * math.sin(3 * ph + 1), "grab": -0.4 + 0.5 * math.sin(4 * ph)})
        return o
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / bijū cekme direnci dongusu")

    KS("ball", 36, {"neck": [(0, 0), (12, 10)], "head": [(0, 0), (12, 16)], "jaw": [(0, 1), (12, 40), (36, 40)], "pitch": [(0, 0), (12, 6)],
                    "wing_spread": [(0, 0), (12, 18)], "lift_F": [(0, 0), (12, 30)], "swing_F": [(0, 0), (12, 20)], "tar_F": [(0, 0), (12, -20)],
                    "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)], "abd_curl": [(0, 0), (12, 12)]},
       release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde), on penceler topu cevreler", beats=3)

    KS("bijudama", 126, {
        "neck": [(0, 0), (16, 10), (60, 10), (72, -4), (80, 4), (90, 0), (94, 14), (100, 6), (126, 0)],
        "head": [(0, 0), (16, 16), (60, 14), (72, -6), (80, 6), (88, -2), (94, 10), (98, 2), (126, 0)],
        "jaw": [(0, 1), (16, 40), (64, 42), (72, 6), (80, 4), (88, 6), (94, 44), (106, 32), (126, 1)],
        "pitch": [(0, 0), (16, 6), (64, 6), (84, -2), (94, 6), (100, -6), (112, -2), (126, 0)],
        "hy": [(0, 0), (94, 1.5), (100, -4.0), (112, -1.2), (126, 0)], "hz": [(0, 0), (94, -1.0), (100, 1.4), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 0.14), (88, 0.12), (94, 0.02), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "wing_spread": [(0, 0), (16, 20), (94, 22), (100, 8), (126, 0)], "beat_amp": [(0, 14), (16, 22), (94, 24), (100, 34), (126, 14)],
        "lift_F": [(0, 0), (16, 30), (64, 30), (72, 10), (126, 0)], "swing_F": [(0, 0), (16, 22), (64, 22), (72, 0)], "tar_F": [(0, 0), (16, -20), (64, -20), (72, 0)],
        "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)], "abd_curl": [(0, 0), (16, 12), (94, 14), (100, -16), (126, 0)]},
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma (karin sisi), 94-95 agizdan atis, 98-100 geri tepme", beats=8)

    KS("cast", 30, {"neck": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "head": [(0, 0), (8, -6), (11, 8), (30, 0)],
                    "jaw": [(0, 1), (8, 8), (11, 34), (20, 24), (30, 1)], "belly": [(0, 0), (8, 0.06), (11, 0.0)], "hy": [(0, 0), (8, -1.0), (11, 1.2), (30, 0)],
                    "wing_sweep": [(0, 0), (8, -14), (11, 16), (30, 0)], "abd_curl": [(0, 0), (8, 8), (11, -6), (30, 0)]},
       release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi", beats=2)
    KS("breath", 54, {"neck": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "head": [(0, 0), (8, -6), (12, 6), (40, 6), (54, 0)],
                      "jaw": [(0, 1), (8, 6), (11, 36), (40, 34), (54, 1)], "belly": [(0, 0), (8, 0.1), (14, 0.02), (40, 0.0), (54, 0)],
                      "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 9), (36, -9), (44, 0)], "neck_yaw": [(12, 0), (24, 5), (36, -5), (44, 0)],
                      "wing_spread": [(0, 0), (12, 12), (54, 0)], "beat_amp": [(0, 14), (12, 24), (44, 24), (54, 14)]},
       release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan / kanattan surekli akis kare 10-42", beats=4)
    KS("rear", 42, {"pitch": [(0, 0), (14, 22), (20, 24), (25, -8), (32, -6), (42, 0)], "hz": [(0, 0), (14, 3.0), (25, -2.0), (42, 0)],
                    "lift_F": [(0, 0), (14, 50), (20, 54), (25, -6), (42, 0)], "knee_F": [(0, 0), (14, 30), (25, -10), (42, 0)], "tar_F": [(0, 0), (14, -20), (25, 20), (42, 0)],
                    "neck": [(0, 0), (14, 12), (25, -6), (42, 0)], "jaw": [(0, 1), (14, 28), (25, 20), (42, 1)], "wing_sweep": [(0, 0), (14, -30), (25, 30), (42, 0)],
                    "abd_curl": [(0, 0), (14, 18), (25, -14), (42, 0)]},
       release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): dikilir, on penceler asagi biçer (kare 25)", beats=2)
    KS("guard", 39, {"wing_wrap": [(0, 0), (10, 1.0), (32, 1.0), (39, 0)], "beat_amp": [(0, 14), (10, 2), (32, 2), (39, 14)], "tuck": [(0, 0), (10, 1.0), (32, 1.0), (39, 0)],
                     "head": [(0, 0), (10, -14), (32, -14), (39, 0)], "abd_curl": [(0, 0), (10, 30), (32, 30), (39, 0)], "jaw": [(0, 1), (39, 1)]},
       release=10, notes="genel 'guard' (1.3 sn, cikis 0.25): alti kanat one kapanip govdeyi kalkan gibi sarar", beats=2)
    KS("tails", 36, {"wing_sweep": [(0, 0), (10, -34), (18, 46), (26, 10), (36, 0)], "tail_pitch": [(0, 0), (10, 50), (16, 90), (22, 20), (36, 0)],
                     "tail_curl": [(0, 0), (10, 30), (16, 50), (22, 10), (36, 0)], "abd_curl": [(0, 0), (10, -10), (18, 24), (36, 0)],
                     "pitch": [(0, 0), (10, 6), (18, -8), (36, 0)], "jaw": [(0, 1), (16, 18), (36, 1)], "hy": [(0, 0), (18, 2.0), (36, 0)]},
       release=18, notes="genel 'tails' (1.2 sn, cikis 0.5): kanatlar + kuyruk one kamci", beats=1, amp=8)

    # =================================================================== Chomei teknikleri (efektler chomei_fx.py)
    KS("sk_hane_flight", 60, {"hz": [(0, 0), (10, -3.0), (16, 2), (34, 14), (60, 12)], "pitch": [(0, 0), (10, 8), (16, -4), (34, 6), (60, 0)],
                              "beat_amp": [(0, 14), (10, 34), (34, 30), (60, 18)], "wing_spread": [(0, 0), (10, 22), (34, 18), (60, 6)],
                              "wing_sweep": [(0, 0), (10, -30), (14, 30), (22, 0)], "tuck": [(0, 0), (16, 0.6), (60, 0.3)],
                              "head": [(0, 0), (10, -6), (20, 14), (60, 4)], "jaw": [(0, 1), (16, 22), (40, 6), (60, 1)], "abd_curl": [(0, 0), (10, 16), (20, -14), (60, -4)]},
       release=14, notes="dev asagi cirpis kare 14 (ruzgar halkasi yerde), sonra yukselis +14 m (sonda havada kalir; kok oyunda yukselir)", beats=8, amp=24)
    KS("sk_rinpun", 54, {"wing_sweep": [(0, 0), (10, -36), (16, 44), (24, 30), (54, 0)], "beat_amp": [(0, 14), (10, 4), (24, 4), (54, 14)],
                         "wing_spread": [(0, 0), (10, 20), (16, 26), (40, 20), (54, 0)], "pitch": [(0, 0), (10, 8), (16, -8), (54, 0)],
                         "head": [(0, 0), (10, -6), (16, 10), (54, 0)], "jaw": [(0, 1), (14, 20), (30, 12), (54, 1)], "hy": [(0, 0), (16, 1.5), (54, 0)],
                         "abd_curl": [(0, 0), (10, 10), (16, -16), (54, 0)], "lift_F": [(0, 0), (16, 18), (54, 0)]},
       release=16, notes="kanatlar one carpar kare 16: pul tozu one savrulur (0.35 sn sonra kor eden parlama)", beats=3)
    KS("sk_mushi_swarm", 40, {"neck": [(0, 0), (8, -8), (12, 12), (28, 10), (40, 0)], "head": [(0, 0), (8, -8), (12, 10), (28, 8), (40, 0)],
                              "jaw": [(0, 1), (8, 10), (12, 40), (30, 36), (40, 1)], "hy": [(0, 0), (8, -1.0), (12, 2.0), (40, 0)], "belly": [(0, 0), (8, 0.08), (12, 0)],
                              "head_roll": [(12, 0), (16, 2), (20, -2), (24, 2), (28, 0)], "lift_F": [(0, 0), (12, 20), (40, 0)], "tar_F": [(0, 0), (12, -24), (40, 0)],
                              "abd_curl": [(0, 0), (8, 10), (12, -8), (40, 0)]},
       release=12, notes="bocek surusu agizdan kare 12-30 (14 bocek, 0.04 sn arayla)", beats=3)
    KS("sk_rinpun_kosen", 84, {"hz": [(0, 0), (20, 8), (84, 6)], "pitch": [(0, 0), (20, 10), (70, 8), (84, 0)], "wing_spread": [(0, 0), (20, 28), (70, 28), (84, 0)],
                               "beat_amp": [(0, 14), (16, 34), (70, 32), (84, 14)], "head": [(0, 0), (20, 14), (70, 12), (84, 0)], "jaw": [(0, 1), (20, 30), (70, 24), (84, 1)],
                               "lift_F": [(0, 0), (20, 36), (70, 30), (84, 0)], "lift_M": [(0, 0), (20, 26), (84, 0)], "tar_F": [(0, 0), (20, -22), (84, 0)],
                               "abd_curl": [(0, 0), (20, 16), (84, 0)]},
       release=20, notes="yukselir, alti kanat sonuna kadar acik ve hizli: alana pul tozu sisi kare 20'den itibaren, 6 parlama 0.25 sn arayla", beats=12)
    KS("sk_mushi_arashi", 66, {"pitch": [(0, 0), (12, -6), (18, 12), (60, 8), (66, 0)], "neck": [(0, 0), (12, -8), (18, 14), (60, 10), (66, 0)],
                               "head": [(0, 0), (12, -10), (18, 18), (60, 12), (66, 0)], "jaw": [(0, 1), (12, 8), (18, 42), (24, 30), (30, 42), (36, 30), (42, 42), (48, 30), (54, 42), (66, 1)],
                               "wing_spread": [(0, 0), (18, 22), (60, 18), (66, 0)], "beat_amp": [(0, 14), (18, 30), (60, 28), (66, 14)],
                               "lift_F": [(0, 0), (18, 30), (60, 26), (66, 0)], "lift_M": [(0, 0), (18, 20), (66, 0)], "abd_curl": [(0, 0), (12, 14), (18, -12), (66, 0)],
                               "belly": [(0, 0), (12, 0.1), (18, 0.0), (24, 0.06), (30, 0), (36, 0.06), (42, 0), (48, 0.06), (54, 0)]},
       release=18, notes="bes surunun her biri agizdan kare 18, 24, 30, 36, 42 (0.18 sn arayla; cene her suruyle acilir)", beats=6)
    KS("sk_mushikui", 40, {"hy": [(0, 0), (8, -2.5), (16, 9), (24, 7), (40, 0)], "pitch": [(0, 0), (8, 8), (16, -14), (24, -10), (40, 0)], "hz": [(0, 0), (8, 1), (16, -3), (40, 0)],
                           "jaw": [(0, 1), (8, 20), (13, 44), (16, 0), (20, 8), (24, 0), (40, 1)], "head": [(0, 0), (8, 10), (16, -12), (40, 0)],
                           "lift_F": [(0, 0), (8, 40), (16, 6), (24, 4), (40, 0)], "swing_F": [(0, 0), (8, 30), (16, 10), (40, 0)], "grab": [(0, 0), (8, -0.6), (16, 1.0), (30, 0.8), (40, 0)],
                           "wing_sweep": [(0, 0), (8, -26), (16, 30), (40, 0)], "abd_curl": [(0, 0), (8, 14), (16, -18), (40, 0)]},
       release=16, notes="atilip isirir: cene kare 13 sonuna kadar acik, kare 16 kapanir (isirik); on penceler hedefi kavrar", beats=2, amp=18)
    KS("sk_gekito_yokaku", 54, {"pitch": [(0, 0), (14, 14), (22, -34), (34, -30), (54, 0)], "hy": [(0, 0), (14, -4), (24, 14), (34, 12), (54, 0)],
                                "hz": [(0, 0), (14, 2.0), (24, -4), (54, 0)], "head": [(0, 0), (14, 12), (22, -22), (34, -20), (54, 0)], "neck": [(0, 0), (14, 8), (22, -10), (54, 0)],
                                "wing_fold": [(0, 0), (14, 0), (22, 0.65), (36, 0.6), (54, 0)], "beat_amp": [(0, 14), (14, 30), (22, 8), (40, 8), (54, 14)],
                                "wing_sweep": [(0, 0), (14, -30), (20, 30)], "tuck": [(0, 0), (22, 0.9), (40, 0.8), (54, 0)], "jaw": [(0, 1), (24, 16), (54, 1)],
                                "abd_curl": [(0, 0), (14, 16), (24, -26), (54, 0)]},
       release=24, notes="boynuz parlar (kare 0-22, 'horn_tip'), kare 22-34 boynuz onde duz cizgi hucum (oyun koku iter), delis kare 24", beats=3)
    KS("sk_kokun", 90, {"wing_wrap": [(0, 0), (10, 0.5), (28, 1.0), (74, 1.0), (80, 0.0)], "wing_spread": [(74, 0), (80, 30), (90, 0)],
                        "beat_amp": [(0, 14), (12, 4), (28, 1), (74, 1), (80, 36), (90, 14)], "tuck": [(0, 0), (24, 1.0), (74, 1.0), (82, 0)],
                        "abd_curl": [(0, 0), (24, 34), (74, 34), (82, -10), (90, 0)], "head": [(0, 0), (24, -16), (74, -16), (80, 16), (90, 0)],
                        "hz": [(0, 0), (24, -1.5), (74, -1.5), (80, 2), (90, 0)], "jaw": [(0, 1), (74, 1), (80, 30), (90, 1)]},
       release=30, notes="kare 0-28 alti kanat one kapanir (koza ipeksi kabugu kare 30'da tam), kare 78-80 koza patlar, kanatlar acilir", beats=6)
    KS("sk_chakra_kyushu", 72, {"wing_spread": [(0, 0), (14, 26), (60, 26), (72, 0)], "beat_amp": [(0, 14), (14, 6), (60, 6), (72, 14)],
                                "head": [(0, 0), (14, 18), (60, 16), (72, 0)], "jaw": [(0, 1), (14, 26), (60, 22), (72, 1)], "pitch": [(0, 0), (14, 8), (60, 6), (72, 0)],
                                "lift_F": [(0, 0), (14, 34), (60, 30), (72, 0)], "lift_M": [(0, 0), (14, 26), (72, 0)], "lift_H": [(0, 0), (14, 16), (72, 0)],
                                "swing_F": [(0, 0), (14, 20), (72, 0)], "tar_F": [(0, 0), (14, -26), (72, 0)], "grab": [(0, 0), (14, -0.6), (60, -0.5), (72, 0)],
                                "breathe": [(14, 0), (30, 4), (46, 0), (60, 4), (72, 0)], "belly": [(14, 0), (30, 0.05), (46, 0.02), (60, 0.06), (72, 0)]},
       release=14, notes="kanat + bacaklar sonuna kadar acik: cevreden chakra zerreleri kare 14-60 govdeye akar (chest)", beats=4)
    KS("sk_hane_arashi", 48, {"wing_sweep": [(0, 0), (14, -44), (20, -46), (24, 56), (32, 40), (48, 0)], "beat_amp": [(0, 14), (14, 2), (30, 2), (48, 14)],
                              "wing_spread": [(0, 0), (14, 20), (24, 26), (48, 0)], "pitch": [(0, 0), (14, 10), (24, -10), (48, 0)], "hy": [(0, 0), (14, -2), (24, 2.5), (48, 0)],
                              "head": [(0, 0), (14, -8), (24, 10), (48, 0)], "jaw": [(0, 1), (22, 26), (48, 1)], "abd_curl": [(0, 0), (14, 14), (24, -20), (48, 0)],
                              "tuck": [(0, 0), (24, 0.5), (48, 0)]},
       release=22, notes="alti kanat geri kalkar (kare 14-20), tek dev one cirpis kare 22-26: one dogru ruzgar firtinasi", beats=1)
