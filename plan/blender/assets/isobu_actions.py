"""Isobu aksiyon listesi (isobu.py build icinden cagrilir). Parametreler isobu.pose_from'da:
pitch (+ burun yukari, kalca basinda), yaw, roll, hx/hy/hz kalca kaymasi, bend/side (govde), breathe, belly (karin sisme orani),
retract (0..1 bas kabuga cekilir), neck, neck_yaw, head, head_yaw, head_roll, jaw (acik derece),
tail_pitch / tail_yaw / tail_spread / tail_wave / tail_freq / tail_curl, tp_a/b/c (kuyruk basina egim),
fx_/fy_/fz_/fp_/fyaw_<R|L> on bilek hedefi + pati egimi (fik_ 0 = FK: ua_, uaz_, uay_, fa_), follow = pati hedefleri kalca kaymasini izler.
v6: ARKA BACAK YOK (kanon). Govde arka etek temas noktasi etrafinda doner; hz = on govde (omuz cizgisi) yuksekligi degisimi
(arka yerde kalir). free=1: eski anlam (kalca basi etrafinda donus, hz tum govdeyi tasir: ziplama / takla / donus / cagirma).
noclamp=1: arka etek yer siniri uygulanmaz (takla / cagirma; kendi olculen ground_fix'i var).
Kok kemigi (root) hic oynamaz: ilerleme / donus oyunda."""
import math


def ACTIONS(M, rig, arm, rep):
    V, ss, FPS = M.V, M.S.ss, M.FPS
    front, run_spec, breath_fn = M.front, M.run_spec, M.breath_fn
    qx, qy, qz = M.S.qx, M.S.qy, M.S.qz

    def KS(name, n, keys, release=None, notes="", breath=0.5, loop=False, **kw):
        M.KS(rig, arm, name, n, keys, release, notes, breath, loop, **kw)

    def pivot(o, C, lift):
        """kalca donusunu govde merkezi C etrafinda yap (kalca basi yerine): hx/hy/hz'yi ayarla"""
        q = qz(o.get("yaw", 0.0)) @ qx(o.get("pitch", 0.0)) @ qy(o.get("roll", 0.0))
        h = rig.head["hips"]
        tr = C + lift - h - q @ (C - h)
        o["hx"], o["hy"], o["hz"] = tr.x, tr.y, tr.z

    # v6 kollar kabugun icine (sayisal arama _tmp/isobu/v6/tucksearch.py: dirsek/bilek/tirnak kabuk elipsoidinin icinde)
    TUCK = getattr(M, "TUCK", {"ua": -90.0, "uaz": 0.0, "uay": 90.0, "fa": -90.0, "fp": -30.0, "ft": -40.0})

    def tuck(o, k):
        """v6: iki on kolu kabugun altina katla (FK, govdeyle doner): k 0..1"""
        for s in ("R", "L"):
            o["fik_" + s] = 0.0
            o["ua_" + s] = TUCK["ua"] * k; o["uay_" + s] = TUCK["uay"] * k; o["uaz_" + s] = TUCK["uaz"] * k
            o["fa_" + s] = TUCK["fa"] * k; o["fp_" + s] = TUCK["fp"] * k; o["ftoe_" + s] = TUCK["ft"] * k

    C0 = V(0, -6, 14 + M.LIFT)
    DROP = M.LIFT                       # v4: govde LIFT kadar yukarida; karin yere icin ek inis
    GEO = M.GEO

    # ---------------- idle (4 sn: agir nefes, bas bakinir, kuyruklar yerde agir dalga)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 1.0, "head_yaw": 7 * math.sin(2 * math.pi * t), "neck_yaw": 4 * math.sin(2 * math.pi * t - 0.4),
                  "roll": 0.6 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 2.5, "tail_freq": 1.0 / 4.0, "tail_spread": 2 * math.sin(2 * math.pi * t),
                  "hx": 0.25 * math.sin(2 * math.pi * t + 0.7)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    # ---------------- idle_aggro (alcak, bas one uzanmis, agiz acik hirlama, kuyruklar kalkik)
    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"hz": -1.2 + o["hz"], "pitch": -2, "neck": 8, "head": -6, "jaw": 12 + 4 * math.sin(4 * math.pi * t), "head_yaw": 5 * math.sin(2 * math.pi * t),
                  "tail_wave": 5.0, "tail_freq": 2.0 / 4.0, "tail_pitch": 18, "tail_spread": 10, "shrug": 3})
        o.update(front("R", 1.2, 1.5, 0)); o.update(front("L", -1.2, 1.0, 0))
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- v6 yurume: iki on kol sirayla uzanir, basar ve ceker; on govde her cekiste hafif kalkar ve one
    # atilir, arka etek ile kuyruklar yerde surunur (arka bacak yok). Hiz 2.778 m/sn (a_half 3.0, stance 0.72, 90 kare)
    def walk_x(o, t, phs):
        ph = 2 * math.pi * t
        pull = 0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.14))          # iki cekis / dongu (her kol basinca)
        o.update({"hz": -0.35 + 0.95 * pull ** 2, "hy": 0.45 * math.sin(4 * math.pi * (t - 0.02)),
                  "roll": -1.4 * math.sin(ph + 0.5), "side": 2.0 * math.sin(ph + 0.9), "yaw": 1.6 * math.sin(ph + 0.4),
                  "shrug": 2.0 * pull, "neck": 1 + 3 * pull, "head": -1 - 3 * pull, "head_yaw": -4 * math.sin(ph + 0.6), "jaw": 1.5,
                  "tail_wave": 4.0, "tail_freq": 1.0 / (90 / FPS), "tail_yaw": 4 * math.sin(ph - 1.2), "breathe": 0.6 * math.sin(2 * ph)})
    M.gait(rig, arm, rep, "walk", 90, 3.0, 0.72, {"FR": 0.0, "FL": 0.5}, 2.6, walk_x)

    # ---------------- v6 kosu: iki kol neredeyse birlikte (sicrayarak cekis): kollar one atilir, basar, govdeyi one-yukari
    # ceker; kollar havadayken on govde iner ve govde arka etek uzerinde one kayar. 11.25 m/sn (a_half 4.5, stance 0.5, 48 kare)
    def run_x(o, t, phs):
        ph = 2 * math.pi * t
        o.update({"hz": 0.2 + 1.5 * math.sin(ph - 0.35), "hy": -1.3 * math.cos(ph - 0.2), "roll": 1.2 * math.sin(ph),
                  "neck": 7 - 3 * math.sin(ph - 0.35), "head": -4 + 3 * math.sin(ph - 0.35), "jaw": 8 + 4 * math.sin(ph), "yaw": 1.5 * math.sin(ph),
                  "shrug": 3 + 3 * math.sin(ph - 0.35), "tail_wave": 6.0, "tail_freq": 1.0 / (48 / FPS), "tail_pitch": 4,
                  "tail_yaw": 5 * math.sin(ph - 1.0)})
    M.gait(rig, arm, rep, "run", 48, 4.5, 0.5, {"FR": 0.0, "FL": 0.05}, 3.6, run_x)

    M.turn(rig, arm, rep, "turn_l", 1)
    M.turn(rig, arm, rep, "turn_r", -1)

    # ---------------- kukreme (bas one-yukari uzanir, cene ardina kadar, tac dikenleri titrer)
    KS("roar", 60, {"hz": [(0, 0), (10, -1.4), (20, 0.6), (46, 0.5), (60, 0)], "pitch": [(0, 0), (10, -2), (20, 4), (46, 3), (60, 0)],
                    "neck": [(0, 0), (10, -8), (20, 14), (46, 12), (60, 0)], "head": [(0, 0), (10, -8), (20, 18), (46, 14), (60, 0)],
                    "jaw": [(0, 1), (10, 6), (20, 38), (46, 34), (54, 6), (60, 1)], "belly": [(0, 0), (10, 0.05), (20, 0.0)],
                    "breathe": [(0, 0), (10, 5), (20, -3), (60, 0)], "head_roll": [(20, 0), (25, 3), (30, -3), (35, 3), (40, -3), (46, 0)],
                    "tail_pitch": [(0, 0), (20, 30), (46, 26), (60, 0)], "tail_spread": [(0, 0), (20, 16), (60, 0)],
                    "tail_wave": [(0, 3), (20, 7), (60, 3)], "tail_freq": [(0, 0.6)], "shrug": [(0, 0), (20, 6), (60, 0)]},
       release=20, notes="kukreme + sok dalgasi kare 20")

    # ---------------- pence savurma (on ayak kalkar, yandan ice supurur)
    for s, sx in (("R", 1), ("L", -1)):
        o_ = "L" if s == "R" else "R"
        KS("swipe_" + s.lower(), 36, {
            "fx_" + s: [(0, 0), (9, 5 * sx), (16, -9 * sx), (24, -7 * sx), (36, 0)], "fy_" + s: [(0, 0), (9, 1), (16, 9), (24, 6), (36, 0)],
            "fz_" + s: [(0, 0), (9, 9), (16, 4), (22, 1.5), (30, 0)], "fp_" + s: [(0, 0), (9, -40), (16, 15), (36, 0)],
            "fx_" + o_: [(0, 0), (9, 0.8 * sx)], "yaw": [(0, 0), (9, -6 * sx), (16, 8 * sx), (36, 0)],
            "roll": [(0, 0), (9, -4 * sx), (16, 3 * sx), (36, 0)], "hz": [(0, 0), (9, 0.4), (16, -1.0), (36, 0)],
            "head_yaw": [(0, 0), (9, 10 * sx), (16, -16 * sx), (36, 0)], "neck_yaw": [(0, 0), (16, -8 * sx), (36, 0)],
            "jaw": [(0, 1), (12, 22), (22, 10), (36, 1)], "tail_yaw": [(0, 0), (16, -24 * sx), (36, 0)], "tail_wave": [(0, 3)]},
           release=16, notes="pence temasi kare 16 (on ayak %s yandan ice)" % ("sag" if sx > 0 else "sol"))

    # ---------------- slam (on govde kalkar, iki on ayak birden yere)
    KS("slam", 40, {"pitch": [(0, 0), (12, 10), (16, 11), (20, -3), (28, -2), (40, 0)], "hz": [(0, 0), (12, 1.0), (20, -1.4), (28, -1.0), (40, 0)],
                    "fz_R": [(0, 0), (12, 11), (16, 12), (20, 0), (40, 0)], "fz_L": [(0, 0), (12, 11), (16, 12), (20, 0), (40, 0)],
                    "fy_R": [(0, 0), (12, 2), (20, 3), (40, 0)], "fy_L": [(0, 0), (12, 2), (20, 3), (40, 0)],
                    "fp_R": [(0, 0), (12, -40), (17, 0)], "fp_L": [(0, 0), (12, -40), (17, 0)],
                    "neck": [(0, 0), (12, 10), (20, -6), (40, 0)], "head": [(0, 0), (12, 10), (20, -10), (40, 0)], "jaw": [(0, 1), (12, 22), (20, 30), (40, 1)],
                    "tail_pitch": [(0, 0), (12, -10), (20, 20), (40, 0)], "follow": [(0, 0)]},
       release=20, notes="iki on ayak yere kare 20; vurus merkezi onde ~(0, 25, 0) m")
    # ---------------- stomp (sag on ayak kalkar, agirlik sola, vurur)
    KS("stomp", 45, {"fz_R": [(0, 0), (10, 4), (20, 9), (24, 0), (45, 0)], "fy_R": [(0, 0), (20, 2.0), (24, 2.4), (45, 2.4)],
                     "fp_R": [(0, 0), (18, -30), (22, 0)], "hx": [(0, 0), (12, -1.6), (22, -1.4), (26, -0.3), (45, 0)],
                     "roll": [(0, 0), (12, -4), (22, -3), (26, 2), (45, 0)], "hz": [(0, 0), (20, 0.5), (25, -1.4), (34, -0.6), (45, 0)],
                     "pitch": [(0, 0), (20, 3), (25, -2), (45, 0)], "head": [(0, 0), (20, 6), (25, -8), (45, 0)], "jaw": [(0, 1), (20, 12), (26, 22), (45, 1)],
                     "tail_pitch": [(0, 0), (20, 12), (25, -4), (45, 0)]},
       release=24, notes="sag on ayak yere kare 24; sonunda ayak 2.4 m onde kalir")
    # ---------------- tail (uc kuyruk yandan one supurur)
    KS("tail", 60, {"yaw": [(0, 0), (16, 12), (30, -18), (42, -14), (60, 0)], "tail_yaw": [(0, 0), (16, 50), (28, -110), (40, -100), (60, 0)],
                    "tail_pitch": [(0, 0), (16, 8), (28, 14), (40, 10), (60, 0)], "tail_spread": [(0, 0), (16, 10), (40, 4), (60, 0)],
                    "tail_wave": [(0, 2), (60, 2)], "roll": [(0, 0), (16, 3), (30, -4), (60, 0)], "head_yaw": [(0, 0), (16, -16), (30, 16), (60, 0)],
                    "hz": [(0, 0), (16, -0.8), (30, -0.5), (60, 0)], "jaw": [(0, 1), (28, 12), (60, 1)]},
       release=28, notes="kuyruklar govdenin yanindan one supurur kare 20-36 (vurus kare 28)")
    # ---------------- leap (comel -> zipla (kalca +16 m) -> agir inis)
    KS("leap", 54, {"free": [(0, 1)], "hz": [(0, 0), (14, 0), (20, 6), (28, 16), (36, 7), (40, 0), (54, 0)],
                    "follow": [(0, 0), (14, 0), (16, 1), (38, 1), (40, 0)],
                    "fz_R": [(0, 0), (14, 0), (20, 2), (28, -3), (36, 0.5), (40, 0)], "fz_L": [(0, 0), (14, 0), (20, 2), (28, -3), (36, 0.5), (40, 0)],
                    "fy_R": [(0, 0), (14, 0), (24, 3), (40, 2), (54, 0)], "fy_L": [(0, 0), (14, 0), (24, 3), (40, 2), (54, 0)],
                    "fp_R": [(0, 0), (14, 0), (22, -20), (38, 10), (40, 0)], "fp_L": [(0, 0), (14, 0), (22, -20), (38, 10), (40, 0)],
                    "pitch": [(0, 0), (10, -4), (14, -4.5), (20, 6), (30, 0), (38, -3), (41, -5), (46, -3), (54, 0)], "neck": [(0, 0), (12, -6), (24, 6), (40, -6), (54, 0)],
                    "jaw": [(0, 1), (24, 18), (40, 16), (54, 1)], "tail_pitch": [(0, 0), (14, 10), (28, -16), (40, 14), (54, 0)]},
       release=40, notes="comelme on govdeyle (burun asagi), kalca yerinde 16 m yukselir (kare 28 tepe); oyun ileri hizi verir; yere inis kare 40 (once on kollar + karin)")
    # ---------------- hit
    KS("hit", 24, {"pitch": [(0, 0), (4, 5), (12, 2), (24, 0)], "hy": [(0, 0), (4, -1.6), (12, -0.8), (24, 0)], "neck": [(0, 0), (4, -10), (12, -3), (24, 0)],
                   "head": [(0, 0), (4, 14), (12, 4), (24, 0)], "head_yaw": [(0, 0), (4, -14), (12, -5), (24, 0)], "jaw": [(0, 1), (4, 20), (14, 6), (24, 1)],
                   "retract": [(0, 0), (4, 0.25), (16, 0.05), (24, 0)], "tail_pitch": [(0, 0), (4, 14), (24, 0)], "roll": [(0, 0), (4, 3), (12, -2), (24, 0)]},
       release=2, notes="vurus aninda kare 2-4 en geri")
    # ---------------- death (bas kabuga cekilir, on govde yere coker, kollar acilir, kuyruklar duser)
    KS("death", 90, {"retract": [(0, 0), (20, 0.2), (60, 0.55), (90, 0.6)], "head": [(0, 0), (12, 16), (40, -18), (90, -24)], "jaw": [(0, 1), (12, 28), (50, 14), (90, 8)],
                     "hz": [(0, 0), (12, 0.4), (40, -1.0 - 0.6 * DROP), (60, -1.6 - DROP), (90, -1.7 - DROP)], "roll": [(0, 0), (40, 4), (70, 6), (90, 6)], "pitch": [(0, 0), (40, -2), (90, -3)],
                     "fx_R": [(0, 0), (60, 3.0), (90, 3.4)], "fx_L": [(0, 0), (60, -3.0), (90, -3.4)], "fy_R": [(0, 0), (60, 1.5)], "fy_L": [(0, 0), (60, 1.5)],
                     "tail_pitch": [(0, 0), (20, 14), (60, -4), (90, -6)],
                     "tail_wave": [(0, 2), (60, 0.4), (90, 0)], "tail_spread": [(0, 0), (60, 8), (90, 10)], "neck": [(0, 0), (40, -12), (90, -16)]},
       release=60, notes="karin yere kare ~60; son kare tutulur")
    # ---------------- summon (yerden / sudan yukselir: kalca -36 m'den yukari, kukreme)
    KS("summon", 90, {"free": [(0, 1)], "noclamp": [(0, 1)], "hz": [(0, -36 - 2 * DROP), (50, -5), (64, 0.8), (76, -0.4), (90, 0)], "pitch": [(0, 14), (50, 5), (64, -2), (90, 0)],
                      "neck": [(0, -10), (50, -4), (66, 14), (78, 10), (90, 0)], "head": [(0, -16), (50, -4), (66, 18), (78, 12), (90, 0)],
                      "jaw": [(0, 1), (60, 8), (66, 36), (80, 30), (90, 1)], "tail_pitch": [(0, -30), (50, -10), (70, 20), (90, 0)],
                      "tail_wave": [(0, 1), (60, 5), (90, 3)], "retract": [(0, 0.5), (50, 0.2), (60, 0)]},
       tail_ground=False, release=66, notes="kalca -%d m (yer / su alti) -> 0;" % (36 + 2 * DROP) + " kukreme kare 66. Ayak hedefleri yerde: alt kareler gizli kalir")
    # ---------------- kneel (boyun egme / muhur: karin yere, bas yere uzanir)
    KS("kneel", 60, {"hz": [(0, 0), (30, -1.6 - 0.55 * DROP), (60, -1.7 - 0.55 * DROP)], "pitch": [(0, 0), (30, -2), (60, -2)], "neck": [(0, 0), (30, -5), (60, -6)],
                     "head": [(0, 0), (30, -4), (60, -5)], "jaw": [(0, 1), (60, 2)], "fx_R": [(0, 0), (30, 2.0)], "fx_L": [(0, 0), (30, -2.0)],
                     "fy_R": [(0, 0), (30, 2.0)], "fy_L": [(0, 0), (30, 2.0)], "tail_pitch": [(0, 0), (40, -4)], "tail_wave": [(0, 1.5), (60, 0.5)]},
       release=30, notes="son poz tutulur")
    # ---------------- extract (muhurleme direnci: kivranir, bas sallanir, kuyruklar savrulur) dongu
    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        o = {"hz": -1.0, "pitch": 3 + 2 * math.sin(ph), "neck": 10 + 6 * math.sin(2 * ph), "head": 12 + 8 * math.sin(2 * ph), "head_yaw": 20 * math.sin(ph),
             "neck_yaw": 10 * math.sin(ph), "jaw": 24 + 8 * math.sin(3 * ph), "roll": 4 * math.sin(ph + 1), "yaw": 4 * math.sin(ph),
             "tail_wave": 8, "tail_freq": 2 / 3.0, "tail_pitch": 18 + 8 * math.sin(2 * ph), "tail_spread": 14, "breathe": 3 * math.sin(3 * ph)}
        o.update(front("R", 1.5, 0.5, 0)); o.update(front("L", -1.5, 0.5, 0))
        return o
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / bijū cekme direnci dongusu")
    # ---------------- ball (top sarji pozu: bas one-yukari, agiz cok acik)
    KS("ball", 36, {"neck": [(0, 0), (12, 10)], "head": [(0, 0), (12, 14)], "jaw": [(0, 1), (12, 38), (36, 38)], "pitch": [(0, 0), (12, 3)], "hz": [(0, 0), (12, -0.8)],
                    "tail_pitch": [(0, 0), (12, 24)], "tail_spread": [(0, 0), (12, 14)], "tail_wave": [(0, 2), (36, 4)],
                    "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)]},
       release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde)")
    # ---------------- bijudama (Isobu's_Tailed_Beast_Ball: sarj -> sikistir -> yut -> agizdan atis -> geri tepme)
    KS("bijudama", 126, {
        "neck": [(0, 0), (16, 10), (60, 10), (72, -4), (80, 4), (90, 0), (94, 14), (100, 6), (126, 0)],
        "head": [(0, 0), (16, 14), (60, 12), (72, -6), (80, 6), (88, -2), (94, 10), (98, 2), (126, 0)],
        "jaw": [(0, 1), (16, 38), (64, 40), (72, 6), (80, 4), (88, 6), (94, 42), (106, 32), (126, 1)],
        "pitch": [(0, 0), (16, 3), (64, 4), (84, -2), (94, 5), (100, -3), (112, -1), (126, 0)],
        "hz": [(0, 0), (16, -0.8), (64, -1.0), (84, -0.4), (94, -1.4), (100, 0.4), (126, 0)],
        "hy": [(0, 0), (94, 1.0), (100, -2.4), (112, -0.8), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 0.12), (88, 0.1), (94, 0.02), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "tail_pitch": [(0, 0), (16, 24), (94, 30), (100, -6), (126, 0)], "tail_spread": [(0, 0), (16, 16), (100, 8), (126, 0)],
        "tail_wave": [(0, 2), (60, 4), (94, 1), (126, 2)], "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]},
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma (karin sisi), 94-95 agizdan atis, 98-100 geri tepme")
    # ---------------- genel teknik hareketleri (BijuuArts.ANIM): cast / breath / rear / guard / charge / tails
    KS("cast", 30, {"neck": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "head": [(0, 0), (8, -6), (11, 8), (30, 0)],
                    "jaw": [(0, 1), (8, 8), (11, 32), (20, 24), (30, 1)], "belly": [(0, 0), (8, 0.06), (11, 0.0)], "hz": [(0, 0), (8, 0.4), (11, -0.8), (30, 0)],
                    "tail_pitch": [(0, 0), (11, 14), (30, 0)]}, release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    KS("breath", 54, {"neck": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "head": [(0, 0), (8, -6), (12, 6), (40, 6), (54, 0)],
                      "jaw": [(0, 1), (8, 6), (11, 34), (40, 32), (54, 1)], "belly": [(0, 0), (8, 0.1), (14, 0.02), (40, 0.0), (54, 0)],
                      "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 9), (36, -9), (44, 0)], "neck_yaw": [(12, 0), (24, 5), (36, -5), (44, 0)],
                      "hz": [(0, 0), (12, -0.8), (54, 0)], "tail_pitch": [(0, 0), (12, 14), (54, 0)]},
       release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli nefes kare 10-42")
    KS("rear", 42, {"pitch": [(0, 0), (14, 13), (20, 14), (25, -3), (32, -2), (42, 0)], "hz": [(0, 0), (14, 1.2), (25, -1.4), (42, 0)],
                    "fz_R": [(0, 0), (14, 13), (20, 14), (25, 0), (42, 0)], "fz_L": [(0, 0), (14, 13), (20, 14), (25, 0), (42, 0)],
                    "fy_R": [(0, 0), (14, 1), (25, 3), (42, 0)], "fy_L": [(0, 0), (14, 1), (25, 3), (42, 0)],
                    "fp_R": [(0, 0), (14, -50), (22, 0)], "fp_L": [(0, 0), (14, -50), (22, 0)],
                    "neck": [(0, 0), (14, 12), (25, -6), (42, 0)], "jaw": [(0, 1), (14, 26), (25, 20), (42, 1)], "tail_pitch": [(0, 0), (14, -12), (25, 24), (42, 0)]},
       release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): on govde kalkar, iki on ayak yere")
    KS("guard", 39, {"retract": [(0, 0), (10, 1.0), (32, 1.0), (39, 0)], "hz": [(0, 0), (10, -1.5 - 0.45 * DROP), (32, -1.5 - 0.45 * DROP), (39, 0)],
                     "fx_R": [(0, 0), (10, -3.0), (32, -3.0), (39, 0)], "fx_L": [(0, 0), (10, 3.0), (32, 3.0), (39, 0)],
                     "tail_curl": [(0, 0), (10, 30), (32, 30), (39, 0)], "tail_pitch": [(0, 0), (10, -2), (39, 0)], "jaw": [(0, 1), (39, 1)]},
       release=10, notes="genel 'guard' (1.3 sn, cikis 0.25): bas kabuga cekilir, on govde yere iner, kollar ice (kabuk kalkani)")
    KS("charge", 30, {"pitch": [(0, 0), (8, 3), (14, -4), (22, -3), (30, 0)], "hy": [(0, 0), (8, -1.5), (14, 5), (22, 5), (30, 0)], "hz": [(0, 0), (8, -0.8), (14, -1.2), (30, 0)],
                      "fy_R": [(0, 0), (6, 0), (12, 3), (16, 5), (30, 5)], "fz_R": [(0, 0), (6, 0), (10, 2), (14, 0), (30, 0)],
                      "fy_L": [(0, 0), (14, 0), (20, 3), (24, 5), (30, 5)], "fz_L": [(0, 0), (16, 0), (19, 2), (22, 0), (30, 0)],
                      "retract": [(0, 0), (10, 0.35), (22, 0.35), (30, 0)], "jaw": [(0, 1), (14, 20), (30, 1)], "tail_pitch": [(0, 0), (14, 20), (30, 0)]},
       release=14, notes="genel 'charge' (1.0 sn): kabuk onde govde one atilir, on ayaklar 5 m onde biter")
    KS("tails", 36, {"yaw": [(0, 0), (10, 8), (18, -8), (36, 0)], "tail_pitch": [(0, 0), (10, 60), (16, 90), (20, 30), (26, -6), (36, 0)],
                     "tail_curl": [(0, 0), (10, 40), (16, 60), (20, 10), (36, 0)], "tail_spread": [(0, 0), (10, 14), (36, 0)],
                     "pitch": [(0, 0), (10, -2), (18, 3), (36, 0)], "jaw": [(0, 1), (16, 18), (36, 1)], "hz": [(0, 0), (16, -0.8), (36, 0)]},
       release=18, notes="genel 'tails' (1.2 sn, cikis 0.5): uc kuyruk sirtin ustunden one kamci")

    # =================================================================== Isobu teknikleri (etkiler isobu_fx.py)
    # Sango (mercan dikeni): on govde kalkar, iki on avuc yere gomulur -> mercan oktan one / hedef altina
    KS("sk_sango", 60, {"pitch": [(0, 0), (14, 9), (18, 10), (24, -2), (40, -2), (60, 0)], "hz": [(0, 0), (14, 1.0), (24, -1.4), (40, -1.2), (60, 0)],
                        "fz_R": [(0, 0), (14, 10), (18, 11), (24, -0.3), (40, -0.3), (48, 0), (60, 0)], "fz_L": [(0, 0), (14, 10), (18, 11), (24, -0.3), (40, -0.3), (48, 0), (60, 0)],
                        "fy_R": [(0, 0), (14, 1), (24, 2.5), (60, 0)], "fy_L": [(0, 0), (14, 1), (24, 2.5), (60, 0)],
                        "fp_R": [(0, 0), (14, -40), (24, 10), (40, 10), (60, 0)], "fp_L": [(0, 0), (14, -40), (24, 10), (40, 10), (60, 0)],
                        "neck": [(0, 0), (14, 10), (24, -4), (60, 0)], "head": [(0, 0), (14, 8), (24, -10), (40, -8), (60, 0)],
                        "jaw": [(0, 1), (14, 20), (26, 30), (44, 20), (60, 1)], "tail_pitch": [(0, 0), (14, -8), (24, 24), (60, 0)],
                        "head_roll": [(26, 0), (30, 2), (34, -2), (38, 2), (42, 0)]},
       release=24, notes="avuclar yere kare 24: mercan dikenleri o anda zeminden cikar (yol 24-40)")
    # Shell roll: bas + bacaklar kabuga, kabuk dikenli tekerlek gibi iki tur doner (oyun koku ileri iter)
    n = 96
    # v6 kuyruklar karnin altindan one sarilir (kabugu kapatir, top silueti); bend = esit egilme (eksi = asagi-one)
    RT = getattr(M, "ROLL_TAIL", {"curl": 0.0, "pitch": 0.0, "spread": -12.0, "bend": 0.0, "wrap": -205.0, "head": -20.0, "neck": -10.0})

    def roll(f):
        t = f / n
        o = {}
        k_in = ss((f - 0) / 12.0); k_out = 1 - ss((f - 84) / 12.0)
        k = min(k_in, k_out)
        tuck(o, k)
        o["retract"] = 2.0 * k
        a = 720.0 * ss((f - 12) / 72.0) if f > 12 else 0.0
        o["pitch"] = -a                         # one dogru takla (burun asagi-ileri)
        lift = V(0, 0, GEO["roll_lift"] * min(ss((f - 6) / 12.0), 1 - ss((f - 84) / 10.0)))
        pivot(o, C0, lift)
        o["free"] = 1.0; o["noclamp"] = 1.0
        o["tail_curl"] = RT["curl"] * k; o["tail_pitch"] = RT["pitch"] * k; o["tail_spread"] = RT["spread"] * k; o["tail_wave"] = 0.3
        o["tail_bend"] = RT["bend"] * k; o["tail_wrap"] = RT["wrap"] * k
        o["tail_gz"] = 2.0 + 5.0 * math.sin(math.pi * max(0.0, min(1.0, k)))
        o["head"] = RT["head"] * k; o["neck"] = RT["neck"] * k
        o["jaw"] = 1
        return o
    run_spec(rig, arm, "sk_shell_roll", n, roll, release=14, tail_stiff=(1.0, 0.0), tail_ground=True,
             notes="kare 0-12 bas/ayak/kuyruk kabuga, 12-84 iki tam takla (kok yerinde; oyun ileri iter ~45 m/s), carpma suresi 14-84, 84-96 acilis")
    # Kiri genjutsu: derin nefes, kabuk deliklerinden ve agizdan sis; bas asagi, goz parlar
    KS("sk_kiri_genjutsu", 60, {"belly": [(0, 0), (14, 0.12), (24, 0.0), (60, 0)], "breathe": [(0, 0), (14, 7), (24, -3), (60, 0)],
                                "neck": [(0, 0), (14, 8), (24, -4), (50, -4), (60, 0)], "head": [(0, 0), (14, 10), (24, -8), (50, -6), (60, 0)],
                                "jaw": [(0, 1), (14, 6), (20, 26), (46, 22), (60, 1)], "head_yaw": [(20, 0), (30, 12), (40, -12), (50, 0)],
                                "hz": [(0, 0), (14, 0.5), (24, -0.8), (60, 0)], "tail_wave": [(0, 2), (24, 5), (60, 2)], "tail_freq": [(0, 0.4)]},
       release=20, notes="sis agizdan ve kabuktan kare 20'den itibaren yayilir (40 sn alan)")
    # Sango Mori: iki on kolla yere bastirir, kukreyerek chakrayi yere akitir -> sarmal mercan ormani
    KS("sk_sango_mori", 84, {"hz": [(0, 0), (16, 1.0), (26, -1.6), (70, -1.5), (84, 0)], "pitch": [(0, 0), (16, 8), (26, -2), (70, -1), (84, 0)],
                             "fz_R": [(0, 0), (16, 9), (26, 0), (84, 0)], "fz_L": [(0, 0), (16, 9), (26, 0), (84, 0)],
                             "fp_R": [(0, 0), (16, -40), (23, 0)], "fp_L": [(0, 0), (16, -40), (23, 0)], "fx_R": [(0, 0), (26, 1.5), (84, 0)], "fx_L": [(0, 0), (26, -1.5), (84, 0)],
                             "neck": [(0, 0), (16, 6), (30, 16), (64, 14), (84, 0)], "head": [(0, 0), (16, 6), (30, 22), (64, 18), (84, 0)],
                             "jaw": [(0, 1), (26, 8), (32, 40), (64, 36), (76, 4), (84, 1)], "head_roll": [(32, 0), (37, 3), (42, -3), (47, 3), (52, -3), (58, 0)],
                             "tail_pitch": [(0, 0), (26, 10), (32, 34), (64, 30), (84, 0)], "tail_spread": [(0, 0), (32, 20), (84, 0)], "tail_wave": [(0, 3), (32, 8), (84, 3)],
                             "tail_freq": [(0, 0.8)], "shrug": [(0, 0), (26, 6), (84, 0)]},
       release=30, notes="ayaklar yere kare 26, kukreme + mercan ormani sarmali kare 30'dan itibaren (30-80 buyur)")
    # Suiro Kyudan: agizdan su kuresi firlatir (kare 18), hedefte kapanir; cene sertce kapanir (kare 52) -> kure patlar
    KS("sk_suiro_kyudan", 72, {"belly": [(0, 0), (12, 0.1), (18, 0.0), (72, 0)], "neck": [(0, 0), (12, -6), (18, 12), (40, 10), (52, 16), (60, 6), (72, 0)],
                               "head": [(0, 0), (12, -6), (18, 10), (40, 8), (52, 14), (72, 0)], "jaw": [(0, 1), (12, 10), (18, 36), (30, 30), (46, 30), (52, 0), (60, 4), (72, 1)],
                               "hz": [(0, 0), (12, 0.5), (18, -0.8), (52, -1.2), (72, 0)], "pitch": [(0, 0), (18, 2), (52, 3), (72, 0)],
                               "head_roll": [(52, 0), (55, 3), (58, -3), (62, 0)], "tail_pitch": [(0, 0), (18, 16), (52, 24), (72, 0)], "tail_spread": [(0, 0), (18, 10), (72, 0)]},
       release=18, notes="su kuresi agizdan kare 18; hapis kare 24-52; cene kapanir = kure patlar kare 52")
    # Chodan Koro (agir top darbesi): zipla, havada ters don, kabuk sirtiyla yere cak, dikenler patlar, geri don
    n = 90

    def chodan(f):
        o = {}
        up = 26.0 * math.sin(math.pi * min(1.0, max(0.0, (f - 12) / 30.0))) if f < 42 else 0.0
        k = min(ss((f - 8) / 8.0), 1 - ss((f - 60) / 14.0))
        tuck(o, k)
        o["retract"] = 2.0 * k
        rl = 180.0 * ss((f - 14) / 22.0) * (1 - ss((f - 58) / 18.0))
        o["roll"] = rl
        land = GEO["chodan_land"] * ss((f - 36) / 6.0) * (1 - ss((f - 58) / 18.0))      # ters dururken kabuk tepesi yere degsin
        crouch = -1.4 * math.sin(math.pi * min(1.0, max(0.0, f / 12.0))) if f < 12 else 0.0
        bounce = -1.2 * math.sin(math.pi * min(1.0, max(0.0, (f - 42) / 8.0))) if 42 <= f < 50 else 0.0
        pivot(o, C0, V(0, 0, up + land + crouch + bounce))       # yere girme duzeltmesi run_spec'te (ground_fix)
        o["free"] = 1.0; o["noclamp"] = 1.0
        o["tail_curl"] = RT["curl"] * k; o["tail_pitch"] = RT["pitch"] * k; o["tail_spread"] = RT["spread"] * k; o["tail_wave"] = 0.6
        o["tail_bend"] = RT["bend"] * k; o["tail_wrap"] = RT["wrap"] * k
        o["tail_gz"] = 2.0 + 5.0 * math.sin(math.pi * max(0.0, min(1.0, k)))
        o["head"] = RT["head"] * k; o["neck"] = RT["neck"] * k
        o["jaw"] = 1 + 20 * k * (1 - k)
        return o
    run_spec(rig, arm, "sk_chodan_koro", n, chodan, release=42, tail_stiff=(1.0, 0.0), tail_ground=True,
             notes="kare 12-42 sicrama (kalca +26 m) + havada 180 derece ters donus, kare 42 kabuk sirti yere carpar (dikenler patlar), 58-76 geri doner")
    # Daikaisuidan (dev su kutlesi mermisi): karin sisir, bas geri, agizdan dev su kutlesi firlat
    KS("sk_daikaisuidan", 66, {"belly": [(0, 0), (20, 0.16), (28, 0.0), (66, 0)], "breathe": [(0, 0), (20, 8), (28, -4), (66, 0)],
                               "neck": [(0, 0), (20, -10), (28, 14), (44, 10), (66, 0)], "head": [(0, 0), (20, -10), (28, 8), (44, 6), (66, 0)],
                               "jaw": [(0, 1), (20, 10), (27, 42), (44, 36), (56, 4), (66, 1)], "hz": [(0, 0), (20, 0.8), (28, -1.0), (66, 0)],
                               "hy": [(0, 0), (20, -1.0), (28, 1.0), (32, -2.0), (44, -0.5), (66, 0)], "pitch": [(0, 0), (20, 4), (28, -2), (66, 0)],
                               "tail_pitch": [(0, 0), (20, -6), (28, 24), (66, 0)], "tail_spread": [(0, 0), (28, 14), (66, 0)]},
       release=28, notes="su kutlesi agizdan kare 28 (geri tepme 28-32), hedefte dalgaya doner")
    # Kagenade (kuyruk supurmesi): govde doner, uc kuyruk yerde yarim daire supurur
    KS("sk_kagenade", 60, {"yaw": [(0, 0), (14, 14), (26, -14), (36, -18), (60, 0)], "tail_yaw": [(0, 0), (14, 80), (26, -60), (36, -100), (60, 0)],
                           "tail_pitch": [(0, 0), (14, 4), (36, 4), (60, 0)], "tail_spread": [(0, 0), (14, 6), (36, 3), (60, 0)], "tail_wave": [(0, 1.5)],
                           "roll": [(0, 0), (14, 3), (26, -4), (60, 0)], "head_yaw": [(0, 0), (14, -20), (30, 18), (60, 0)], "neck_yaw": [(0, 0), (14, -10), (30, 10), (60, 0)],
                           "hz": [(0, 0), (14, -0.6), (36, -0.6), (60, 0)], "jaw": [(0, 1), (26, 16), (60, 1)]},
       release=20, notes="kuyruklar yerde sagdan sola yarim daire supurur kare 14-36 (vurus kare 20-30)")
    # Daibakufu (dev selale dalgasi): on govde dikilir, on ayaklar havada, cakar -> one dev su duvari
    KS("sk_daibakufu", 84, {"pitch": [(0, 0), (20, 15), (28, 16), (34, -3), (60, -2), (84, 0)], "hz": [(0, 0), (20, 1.6), (34, -1.6), (60, -1.2), (84, 0)],
                            "fz_R": [(0, 0), (20, 15), (28, 16), (34, 0), (84, 0)], "fz_L": [(0, 0), (20, 15), (28, 16), (34, 0), (84, 0)],
                            "fy_R": [(0, 0), (20, 1), (34, 3), (84, 0)], "fy_L": [(0, 0), (20, 1), (34, 3), (84, 0)],
                            "fp_R": [(0, 0), (20, -55), (31, 0)], "fp_L": [(0, 0), (20, -55), (31, 0)],
                            "neck": [(0, 0), (20, 14), (34, 4), (60, 4), (84, 0)], "head": [(0, 0), (20, 16), (34, 6), (60, 8), (84, 0)],
                            "jaw": [(0, 1), (20, 30), (34, 40), (60, 34), (84, 1)], "tail_pitch": [(0, 0), (20, -14), (34, 30), (84, 0)],
                            "tail_spread": [(0, 0), (34, 18), (84, 0)], "tail_wave": [(0, 3), (34, 8), (84, 3)], "breathe": [(0, 0), (20, 6), (34, -4), (84, 0)]},
       release=34, notes="on ayaklar yere kare 34: dev su duvari kare 34'ten itibaren one akar (34-80)")
    # Ko bunshin (dort kucuk dikenli kaplumbaga): kabuk titrer, sacak altindan dort kopya cikar
    KS("sk_ko_bunshin", 60, {"hz": [(0, 0), (12, -1.0), (22, 0.8), (30, -0.4), (60, 0)], "roll": [(10, 0), (13, 3), (16, -3), (19, 3), (22, 0)],
                             "pitch": [(0, 0), (12, -2), (22, 3), (60, 0)], "neck": [(0, 0), (12, -6), (24, 12), (44, 10), (60, 0)],
                             "head": [(0, 0), (12, -6), (24, 14), (44, 10), (60, 0)], "jaw": [(0, 1), (22, 6), (26, 34), (44, 30), (60, 1)],
                             "tail_pitch": [(0, 0), (22, 26), (60, 0)], "tail_spread": [(0, 0), (22, 20), (60, 0)], "tail_wave": [(0, 3), (22, 8), (60, 3)],
                             "shrug": [(0, 0), (22, 6), (60, 0)]},
       release=22, notes="dort kopya sacak altindan kare 22'de cikar ve hedefe kosar")
