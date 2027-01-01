"""Saiken aksiyon listesi (saiken.py build icinden cagrilir). Parametre anlamlari saiken.pose_from belge dizisinde.
Kok kemigi (root) hic oynamaz: ilerleme / donus oyunda. Govde yerde suruklenen sumuklu bocek: kalca asagi itilmez (hz >= -0.4),
yurumede govde hafifce kalkar + karin ezilip esner (squash), iki kisa ayak sirayla basar (basan ayak dunyada sabit)."""
import math


def ACTIONS(M, rig, arm, rep):
    V, FPS = M.V, M.FPS
    S = M.S
    ss = S.ss
    run_spec, breath_fn = M.run_spec, M.breath_fn
    REST_FOOT = M.REST_FOOT

    def K(keys, breath=0.0, n=None, base=None):
        def fn(f):
            o = {k: S.curve(v, f) for k, v in keys.items()}
            if breath and n:
                for k, v in breath_fn(n, breath)(f).items():
                    if k not in keys:
                        o[k] = o.get(k, 0.0) + v
            if base:
                for k, v in base.items():
                    o.setdefault(k, v)
            return o
        return fn

    def KS(name, n, keys, release=None, notes="", breath=0.4, loop=False, base=None):
        return run_spec(rig, arm, name, n, K(keys, breath, n, base), loop=loop, release=release, notes=notes)

    # ---------------- idle (4 sn: agir nefes, saplar seyirir, kuyruklar yavas dalga, kollar karin ustunde)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 1.0, "head_yaw": 5 * math.sin(2 * math.pi * t), "head_roll": 2 * math.sin(2 * math.pi * t + 1.0),
                  "roll": 1.0 * math.sin(2 * math.pi * t + 0.7), "tail_wave": 2.5, "tail_freq": 1.0 / 4.0, "stalk_wig": 4.0,
                  "tail_spread": 3 * math.sin(2 * math.pi * t), "curl": 15, "hdz_R": 0.3 * math.sin(2 * math.pi * t), "hdz_L": 0.3 * math.sin(2 * math.pi * t + 0.5)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    # ---------------- idle_aggro (one egik, agiz araligi, kuyruklar kalkik ve acik, saplar ileri; Storm savas durusu)
    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"lean": 8, "lean2": 6, "head": -6, "jaw": 8 + 4 * math.sin(4 * math.pi * t), "stalk": -20, "stalk_spread": 10, "stalk_wig": 6,
                  "tail_wave": 4.5, "tail_freq": 2.0 / 4.0, "tail_lift": 18, "tail_spread": 14, "curl": 35, "spread": 10,
                  "hdz_R": 2.0, "hdy_R": 1.5, "hdx_R": 1.0, "hdz_L": 2.0, "hdy_L": 1.5, "hdx_L": -1.0, "hpitch_R": -20, "hpitch_L": -20,
                  "head_yaw": 6 * math.sin(2 * math.pi * t)})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- yurume / kosu (yerinde; basan ayak sabit hizla geri kayar = dunyada sabit)
    def gait(name, n, a_half, stance, lift, sway, bob, lean, extra=None):
        T_ = n / FPS
        speed = 2 * a_half / (stance * T_)
        targets = []

        def fn(f):
            t = f / n
            o = {}
            tg = {}
            for s, off in (("L", 0.0), ("R", 0.5)):
                p = (t - off) % 1.0
                if p < stance:
                    k = p / stance
                    yy = a_half - 2 * a_half * k; zz = 0.0; pt_ = 0.0
                else:
                    k = (p - stance) / (1 - stance)
                    e = ss(k)
                    yy = -a_half + 2 * a_half * e
                    zz = lift * math.sin(math.pi * k) ** 0.8
                    pt_ = -20 * math.sin(math.pi * min(1, k * 1.5)) if k < 0.66 else 10 * math.sin(math.pi * (k - 0.66) / 0.34)
                o["fy_" + s] = yy; o["fz_" + s] = zz; o["fpitch_" + s] = pt_
                tg[s] = V(0, yy, zz) + REST_FOOT[s]
            targets.append(tg)
            ph = 2 * math.pi * t
            pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.05))) ** 3          # iki ayak basisinda cokus (karin ezilir)
            up = 0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.30))                 # salinim aninda govde kalkar
            o.update({"hx": -sway * math.cos(ph), "hz": bob * up, "roll": -5.5 * math.cos(ph) * sway / 1.2,
                      "yaw": 4 * math.sin(ph), "twist": -5 * math.sin(ph), "lean": lean + 1.5 * pk, "lean2": 2 * pk, "head": -lean * 0.5 - 2 * pk,
                      "head_roll": 3.0 * math.cos(ph), "jaw": 2 + 1.5 * pk, "squash": 0.6 * pk - 0.2 * up, "belly": 0.15 * pk,
                      "tail_wave": 3.5, "tail_freq": 2.0 / T_, "stalk_wig": 7.0, "tail_spread": 4 * math.cos(ph),
                      "breathe": 0.8 * math.sin(2 * ph), "curl": 20,
                      "hdz_R": 0.8 + 0.8 * math.cos(ph), "hdz_L": 0.8 - 0.8 * math.cos(ph), "hdy_R": 0.6 * math.sin(ph), "hdy_L": -0.6 * math.sin(ph)})
            if extra:
                extra(o, t)
            return o
        frames = run_spec(rig, arm, name, n, fn, loop=True)
        err = 0.0; slip = 0.0; prev = {}; hmax = {"R": 0.0, "L": 0.0}; hmin = 99.0
        for f, (R, Tr, Sc) in enumerate(frames):
            Mx = rig.fk(R, Tr)
            for s, off in (("L", 0.0), ("R", 0.5)):
                p = (f / n - off) % 1.0
                fp = Mx["foot." + s].translation.copy()
                hmin = min(hmin, fp.z - REST_FOOT[s].z)
                if p < stance:
                    err = max(err, (fp - targets[f][s]).length)
                    if s in prev and prev[s][0]:
                        d = (fp - prev[s][1]) + V(0, speed / FPS, 0)
                        slip = max(slip, d.length)
                else:
                    hmax[s] = max(hmax[s], fp.z - REST_FOOT[s].z)
                prev[s] = (p < stance and ((f + 1) / n - off) % 1.0 < stance, fp)
        rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_ankle_ik_err_m": round(err, 4), "stance_world_slip_m_per_frame": round(slip, 4),
                     "swing_foot_height_max_m": {k: round(v, 2) for k, v in hmax.items()}, "min_foot_height_m": round(hmin, 3)}
        M.ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
        M.ACT_INFO[name]["foot_slip"] = rep[name]

    gait("walk", 72, 2.3, 0.62, 1.5, 1.2, 0.6, 3.0)
    gait("run", 40, 3.2, 0.45, 2.4, 1.0, 1.4, 10.0,
         extra=lambda o, t: o.update({"stalk": -25, "tail_lift": 10, "tail_spread": -6, "jaw": 6, "curl": 35, "tail_wave": 5.0}))

    # ---------------- donus (yerinde iki kisa adim; kok donusunu oyun verir, 45 derece / 1.8 sn onerisi)
    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 54

        def turn(f, sg=sg):
            t = f / n
            o = breath_fn(n)(f)
            o.update({"yaw": sg * 12 * math.sin(math.pi * t), "twist": sg * 10 * math.sin(math.pi * t), "head_yaw": sg * 20 * math.sin(math.pi * min(1, t * 1.4)),
                      "roll": -sg * 3 * math.sin(math.pi * t), "tail_spread": 6 * math.sin(math.pi * t), "tail_wave": 2.5,
                      "ty_a": -sg * 12 * math.sin(math.pi * t), "ty_f": sg * 12 * math.sin(math.pi * t), "stalk_wig": 5})
            for s, t0, t1 in ((("L" if sg > 0 else "R"), 0.1, 0.45), (("R" if sg > 0 else "L"), 0.45, 0.85)):
                k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
                o["fz_" + s] = 1.3 * math.sin(math.pi * k)
                o["fyaw_" + s] = sg * 10 * math.sin(math.pi * k)
            return o
        run_spec(rig, arm, name, n, turn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn onerisi)")

    # ---------------- kukreme (bas geri, agiz yarigi genis acik, saplar geri, kuyruklar yelpaze acilip kalkar)
    KS("roar", 54, {
        "head": [(0, 0), (8, -8), (16, 22), (40, 20), (54, 0)], "jaw": [(0, 1), (8, 4), (16, 30), (40, 28), (54, 1)],
        "lean": [(0, 0), (8, 6), (16, -8), (40, -6), (54, 0)], "breathe": [(0, 0), (8, -3), (16, 5), (40, 4), (54, 0)],
        "stalk": [(0, 0), (16, 35), (40, 30), (54, 0)], "stalk_spread": [(0, 0), (16, 20), (54, 0)], "stalk_wig": [(0, 2), (16, 10), (54, 2)],
        "tail_lift": [(0, 0), (16, 30), (40, 28), (54, 0)], "tail_spread": [(0, 0), (16, 22), (40, 20), (54, 0)], "tail_wave": [(0, 2), (16, 6), (54, 2)],
        "hdx_R": [(0, 0), (16, 3), (40, 3), (54, 0)], "hdx_L": [(0, 0), (16, -3), (40, -3), (54, 0)], "hdz_R": [(0, 0), (16, 3), (54, 0)], "hdz_L": [(0, 0), (16, 3), (54, 0)],
        "curl": [(0, 15), (16, -10), (40, -10), (54, 15)], "spread": [(0, 0), (16, 12), (54, 0)], "belly": [(0, 0), (8, 0.6), (16, 0.2), (54, 0)],
        "head_roll": [(16, 0), (22, 3), (28, -3), (34, 3), (40, 0)]}, release=16, notes="ses + sok dalgasi kare 16")

    # ---------------- kuyruk tokadi (Storm yakin dovus): o taraftaki capraz kuyruk yandan one yatay supurur, govde doner
    for name, t_, s_, sx in (("swipe_r", "b", "R", 1), ("swipe_l", "e", "L", -1)):
        KS(name, 36, {
            "ty_" + t_: [(0, 0), (9, -20), (16, 70), (22, 85), (28, 50), (36, 0)], "tl_" + t_: [(0, 0), (9, 10), (16, -8), (22, -10), (36, 0)],
            "tf_" + t_: [(0, 0), (9, -5), (16, 15), (22, 20), (28, 10), (36, 0)],
            "yaw": [(0, 0), (9, 10 * sx), (18, -16 * sx), (26, -12 * sx), (36, 0)], "twist": [(0, 0), (9, 8 * sx), (18, -14 * sx), (36, 0)],
            "roll": [(0, 0), (9, -3 * sx), (18, 5 * sx), (36, 0)], "lean": [(0, 0), (9, -3), (18, 6), (36, 0)],
            "head_yaw": [(0, 0), (9, -8 * sx), (18, 14 * sx), (36, 0)], "jaw": [(0, 1), (14, 12), (26, 8), (36, 1)],
            "stalk": [(0, 0), (12, 20), (36, 0)], "hdz_" + s_: [(0, 0), (12, 2.5), (36, 0)], "curl": [(0, 15), (16, 40), (36, 15)]},
            release=18, notes="%s kuyruk (tail_%s) %s yandan one yatay supurur; vurus kare 18, uc govdenin onunde ~30 m" % ("sag" if sx > 0 else "sol", t_, "sag" if sx > 0 else "sol"))

    # ---------------- slam (geri kalkar -> karnini one yere vurur; Storm b_076 one yatis)
    KS("slam", 36, {
        "lean": [(0, 0), (10, -14), (14, -16), (19, 30), (25, 28), (36, 0)], "hz": [(0, 0), (10, 1.5), (14, 1.8), (19, 0.3), (25, 0.2), (36, 0)],
        "hy": [(0, 0), (10, -2.0), (19, 3.5), (25, 3.0), (36, 0)], "head": [(0, 0), (10, 16), (19, -14), (25, -10), (36, 0)],
        "jaw": [(0, 1), (10, 18), (19, 26), (36, 1)], "squash": [(0, 0), (10, -0.6), (19, 1.0), (25, 0.8), (36, 0)], "belly": [(0, 0), (10, 0.6), (19, 0.0), (36, 0)],
        "tail_lift": [(0, 0), (10, 35), (19, -10), (36, 0)], "tail_fwd": [(0, 0), (10, 20), (19, 50), (25, 40), (36, 0)], "tail_spread": [(0, 0), (10, 15), (36, 0)],
        "stalk": [(0, 0), (10, 30), (19, -30), (36, 0)], "hdz_R": [(0, 0), (10, 4), (19, -1), (36, 0)], "hdz_L": [(0, 0), (10, 4), (19, -1), (36, 0)],
        "hdy_R": [(0, 0), (19, 3), (36, 0)], "hdy_L": [(0, 0), (19, 3), (36, 0)], "curl": [(0, 15), (10, 40), (19, -10), (36, 15)]},
        release=19, notes="gogus / karin onu yere carpar kare 19; vurus merkezi onde ~(0, 22, 0) m")

    # ---------------- stomp (Storm: yerinde ziplayip iki ayakla iner, toz)
    KS("stomp", 45, {
        "hz": [(0, 0), (8, -0.3), (12, 0.0), (18, 4.5), (22, 4.8), (26, 0.0), (30, -0.4), (38, 0)],
        "fz_R": [(0, 0), (12, 0), (18, 4.0), (22, 4.3), (26, 0), (45, 0)], "fz_L": [(0, 0), (12, 0), (18, 4.0), (22, 4.3), (26, 0), (45, 0)],
        "fpitch_R": [(0, 0), (18, -15), (26, 0)], "fpitch_L": [(0, 0), (18, -15), (26, 0)],
        "squash": [(0, 0), (8, 0.7), (12, 0.8), (16, -0.8), (22, -0.4), (26, 1.0), (32, 0.4), (45, 0)],
        "lean": [(0, 0), (8, 6), (18, -4), (26, 8), (45, 0)], "head": [(0, 0), (8, -6), (18, 8), (26, -8), (45, 0)], "jaw": [(0, 1), (18, 12), (26, 18), (45, 1)],
        "tail_lift": [(0, 0), (12, -10), (20, 25), (26, -12), (36, 0)], "tail_spread": [(0, 0), (20, 15), (26, 20), (45, 0)],
        "stalk": [(0, 0), (18, 25), (26, -25), (40, 0)], "curl": [(0, 15), (18, 40), (45, 15)]}, release=26,
        notes="iki ayak yere kare 26 (yerinde, kok kaymaz); sok dalgasi govde altindan")

    # ---------------- kuyruk savurma (alti kuyruk sirtin ustunden one kamci gibi iner)
    KS("tail", 60, {
        "tail_fwd": [(0, 0), (14, -20), (26, 80), (32, 95), (44, 60), (60, 0)], "tail_lift": [(0, 0), (14, 35), (26, 40), (32, 10), (60, 0)],
        "tail_spread": [(0, 0), (14, 20), (28, -10), (60, 0)], "lean": [(0, 0), (14, -10), (28, 14), (40, 10), (60, 0)],
        "hz": [(0, 0), (14, 0.8), (28, 0.0), (60, 0)], "head": [(0, 0), (14, 10), (28, -14), (60, 0)], "jaw": [(0, 1), (28, 16), (60, 1)],
        "stalk": [(0, 0), (14, 30), (28, -20), (60, 0)], "squash": [(0, 0), (28, 0.6), (40, 0.2), (60, 0)], "tail_wave": [(0, 2), (60, 2)]},
        release=30, notes="kuyruk uclari govdenin onunde yere iner kare 28-32 (vurus 30), ~35 m onde")

    # ---------------- leap (comel -> zipla (kalca +18 m) -> in)
    KS("leap", 45, {
        "hz": [(0, 0), (8, -0.3), (12, -0.3), (16, 7), (24, 18), (32, 7), (36, -0.2), (40, -0.3), (45, 0)],
        "fz_R": [(0, 0), (13, 0), (17, 7), (24, 18), (31, 8), (36, 0), (45, 0)], "fz_L": [(0, 0), (13, 0), (17, 7), (24, 18), (31, 8), (36, 0), (45, 0)],
        "squash": [(0, 0), (8, 0.9), (12, 1.0), (16, -1.0), (24, -0.6), (36, 1.0), (42, 0.3), (45, 0)],
        "lean": [(0, 0), (10, 10), (16, -8), (28, 4), (36, 12), (45, 0)], "head": [(0, 0), (10, -6), (20, 10), (36, -10), (45, 0)],
        "jaw": [(0, 1), (20, 14), (36, 12), (45, 1)], "tail_lift": [(0, 0), (12, -8), (24, 8), (36, -8), (45, 0)], "tail_spread": [(0, 0), (24, 18), (40, 0)],
        "stalk": [(0, 0), (16, -25), (28, 30), (38, 0)], "curl": [(0, 15), (24, 40), (45, 15)],
        "hdz_R": [(0, 0), (24, 3), (45, 0)], "hdz_L": [(0, 0), (24, 3), (45, 0)]}, release=36,
        notes="kalca yerinde 18 m yukselir (kare 24 tepe); oyun ileri hizi verir; yere inis kare 36")

    # ---------------- hit (sarsilma: govde geri, bas yana, saplar geri; jole gibi titrer)
    KS("hit", 24, {
        "lean": [(0, 0), (3, -10), (8, 4), (13, -2), (24, 0)], "hy": [(0, 0), (3, -1.8), (12, -0.6), (24, 0)], "head": [(0, 0), (3, 14), (8, -4), (24, 0)],
        "head_yaw": [(0, 0), (3, -14), (12, -4), (24, 0)], "jaw": [(0, 1), (3, 16), (14, 4), (24, 1)], "stalk": [(0, 0), (3, 40), (10, -10), (24, 0)],
        "squash": [(0, 0), (3, -0.8), (7, 0.8), (11, -0.4), (16, 0.2), (24, 0)], "tail_lift": [(0, 0), (3, 18), (24, 0)], "tail_spread": [(0, 0), (3, 12), (24, 0)],
        "roll": [(0, 0), (3, 4), (10, -2), (24, 0)], "curl": [(0, 15), (3, 40), (24, 15)]}, release=3, notes="vurus aninda kare 3'te en geri; jole titremesi 3-16")

    # ---------------- death (yana-one coker, erir gibi yayilir: karin ezilir, kuyruklar yere duser)
    KS("death", 90, {
        "head": [(0, 0), (10, 18), (30, -10), (60, -22), (90, -26)], "jaw": [(0, 1), (10, 24), (40, 16), (90, 10)],
        "hz": [(0, 0), (10, 0.6), (40, -0.2), (90, -0.4)], "hy": [(0, 0), (30, 2), (60, 4), (90, 4.5)],
        "lean": [(0, 0), (10, -8), (30, 10), (60, 30), (90, 34)], "roll": [(0, 0), (30, 6), (60, 10), (90, 12)],
        "squash": [(0, 0), (30, 0.6), (60, 1.4), (90, 1.6)], "belly": [(0, 0), (60, 0.6), (90, 0.8)],
        "stalk": [(0, 0), (20, 30), (60, -40), (90, -55)], "stalk_spread": [(0, 0), (60, 35), (90, 40)],
        "tail_lift": [(0, 0), (20, 15), (60, -50), (90, -60)], "tail_spread": [(0, 0), (60, 25), (90, 30)], "tail_wave": [(0, 2), (60, 0.5), (90, 0)],
        "hdy_R": [(0, 0), (60, 3), (90, 3)], "hdy_L": [(0, 0), (60, 3), (90, 3)], "hdz_R": [(0, 0), (60, -1), (90, -1.5)], "hdz_L": [(0, 0), (60, -1), (90, -1.5)],
        "curl": [(0, 15), (30, 40), (90, 5)]}, release=60, breath=0.0,
        notes="karin one coker kare ~60; son kare tutulur")

    # ---------------- summon (sumuk havuzundan yukselir: kalca -40 m'den yukari)
    KS("summon", 90, {
        "hz": [(0, -40), (50, -5), (64, 1.0), (76, -0.3), (90, 0)], "lean": [(0, 20), (50, 6), (64, -10), (78, -4), (90, 0)],
        "head": [(0, -20), (50, -4), (64, 22), (78, 14), (90, 0)], "jaw": [(0, 1), (58, 6), (64, 28), (80, 22), (90, 1)],
        "squash": [(0, -1.0), (50, -0.6), (66, 0.8), (78, -0.2), (90, 0)], "stalk": [(0, -40), (60, -20), (66, 35), (90, 0)],
        "tail_lift": [(0, -40), (50, -20), (68, 32), (90, 0)], "tail_spread": [(0, -20), (68, 24), (90, 0)], "tail_wave": [(0, 1), (60, 5), (90, 2)],
        "curl": [(0, 40), (66, -10), (90, 15)]}, release=64, breath=0.0,
        notes="kalca -40 m (tamamen yer alti) -> 0; kukreme kare 64. Ayak IK hedefi yerde: alt kareler gizli kalir")

    # ---------------- kneel (boyun egme: govde basilir, bas egik, saplar duser, kuyruklar yere yayilir)
    KS("kneel", 60, {
        "squash": [(0, 0), (30, 0.8), (60, 0.9)], "lean": [(0, 0), (30, 14), (60, 16)], "hz": [(0, 0), (30, -0.3), (60, -0.3)],
        "head": [(0, 0), (30, -20), (60, -24)], "jaw": [(0, 1), (60, 1)], "stalk": [(0, 0), (30, -45), (60, -50)], "stalk_spread": [(0, 0), (30, 25)],
        "tail_lift": [(0, 0), (40, -35), (60, -38)], "tail_spread": [(0, 0), (40, 18)], "tail_wave": [(0, 1.5), (60, 0.5)],
        "hdy_R": [(0, 0), (30, 2.5)], "hdy_L": [(0, 0), (30, 2.5)], "hdz_R": [(0, 0), (30, -1.0)], "hdz_L": [(0, 0), (30, -1.0)], "curl": [(0, 15), (60, 5)]},
        release=30, notes="son poz tutulur (oyun 999 sn oynatir)")

    # ---------------- extract (muhur / cekip alma direnci dongusu: govde kivranir, kuyruklar cirpinir)
    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        return {"lean": 6 + 4 * math.sin(ph), "head": 14 + 10 * math.sin(2 * ph), "head_yaw": 20 * math.sin(ph), "jaw": 22 + 8 * math.sin(3 * ph),
                "roll": 6 * math.sin(ph + 1), "twist": 8 * math.sin(ph), "squash": 0.4 + 0.4 * math.sin(3 * ph), "stalk": 25 + 15 * math.sin(3 * ph),
                "stalk_spread": 20, "stalk_wig": 12, "tail_wave": 8, "tail_freq": 2 / 3.0, "tail_lift": 15 + 10 * math.sin(2 * ph), "tail_spread": 20,
                "curl": 40, "spread": 10, "hdx_R": 1.5, "hdx_L": -1.5, "hdz_R": 2 + 1.0 * math.sin(2 * ph), "hdz_L": 2 - 1.0 * math.sin(2 * ph),
                "breathe": 3 * math.sin(3 * ph)}
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / biju cekme direnci dongusu")

    # ---------------- ball (kisa top sarji: bas one-yukari, agiz acik) 1.2 sn
    KS("ball", 36, {
        "head": [(0, 0), (12, 8), (36, 8)], "jaw": [(0, 1), (12, 32), (36, 32)], "lean": [(0, 0), (12, -4), (36, -4)], "squash": [(0, 0), (12, -0.4)],
        "stalk": [(0, 0), (12, 30)], "stalk_spread": [(0, 0), (12, 15)], "tail_lift": [(0, 0), (12, 30)], "tail_spread": [(0, 0), (12, 25)], "tail_wave": [(0, 2), (36, 5)],
        "hdz_R": [(0, 0), (12, 3)], "hdz_L": [(0, 0), (12, 3)], "curl": [(0, 15), (12, 40)], "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)]},
        release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginin ~9 m onunde)")

    # ---------------- bijudama (sarj -> sikistir -> yutma (karin sisi) -> agizdan atis -> geri tepme) 4.2 sn
    KS("bijudama", 126, {
        "head": [(0, 0), (16, 8), (60, 10), (72, -12), (80, 4), (88, -2), (94, -14), (98, 10), (106, 4), (126, 0)],
        "jaw": [(0, 1), (16, 32), (64, 34), (72, 6), (80, 2), (88, 6), (94, 36), (106, 28), (126, 1)],
        "lean": [(0, 0), (16, -4), (64, -4), (72, 8), (84, -6), (94, 14), (98, -4), (110, 0), (126, 0)],
        "hy": [(0, 0), (94, 2.0), (100, -2.5), (112, -0.8), (126, 0)], "hz": [(0, 0), (80, 0.6), (94, 0), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 1.2), (88, 1.1), (94, 0.2), (126, 0)], "squash": [(0, 0), (80, -0.8), (94, 0.8), (110, 0), (126, 0)],
        "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "stalk": [(0, 0), (16, 30), (72, 30), (94, -20), (100, 30), (126, 0)], "stalk_spread": [(0, 0), (16, 15), (126, 0)],
        "tail_lift": [(0, 0), (16, 30), (94, 34), (100, -12), (126, 0)], "tail_spread": [(0, 0), (16, 25), (94, 25), (126, 0)],
        "tail_wave": [(0, 2), (60, 5), (94, 1), (126, 2)], "curl": [(0, 15), (16, 40), (94, 45), (126, 15)],
        "hdz_R": [(0, 0), (16, 3), (94, 3), (126, 0)], "hdz_L": [(0, 0), (16, 3), (94, 3), (126, 0)],
        "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]}, release=95, breath=0.0,
        notes="0-60 sarj (top 'mouth' onunde buyur), 64-72 sikistirma, 72-80 yutma (karin sisi), 94-95 agizdan atis, 98 geri tepme")

    # ---------------- oyunun genel teknik hareketleri (BijuuArts.ANIM)
    KS("cast", 30, {
        "head": [(0, 0), (8, 10), (11, -10), (18, -6), (30, 0)], "jaw": [(0, 1), (8, 8), (11, 30), (20, 24), (30, 1)],
        "lean": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "belly": [(0, 0), (8, 0.8), (11, 0.1), (30, 0)], "squash": [(0, 0), (8, -0.5), (11, 0.6), (30, 0)],
        "stalk": [(0, 0), (8, 25), (11, -15), (30, 0)], "tail_lift": [(0, 0), (11, 16), (30, 0)], "curl": [(0, 15), (11, 35), (30, 15)]},
        release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    KS("breath", 54, {
        "head": [(0, 0), (8, 14), (12, -6), (40, -8), (54, 0)], "jaw": [(0, 1), (8, 6), (11, 30), (40, 28), (54, 1)],
        "lean": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.2), (40, 0.0), (54, 0)],
        "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 8), (36, -8), (44, 0)], "squash": [(0, 0), (8, -0.5), (14, 0.5), (40, 0.4), (54, 0)],
        "stalk": [(0, 0), (8, 30), (14, -20), (54, 0)], "tail_lift": [(0, 0), (12, 16), (54, 0)], "curl": [(0, 15), (12, 35), (54, 15)]},
        release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli nefes kare 10-42")
    KS("rear", 42, {
        "lean": [(0, 0), (14, -16), (20, -18), (25, 22), (32, 20), (42, 0)], "hz": [(0, 0), (14, 2.0), (25, 0.0), (42, 0)], "hy": [(0, 0), (14, -1.5), (25, 2.5), (42, 0)],
        "squash": [(0, 0), (14, -0.8), (25, 1.0), (32, 0.6), (42, 0)], "head": [(0, 0), (14, 18), (25, -12), (42, 0)], "jaw": [(0, 1), (14, 24), (25, 18), (42, 1)],
        "stalk": [(0, 0), (14, 35), (25, -30), (42, 0)], "tail_lift": [(0, 0), (14, 35), (25, -15), (42, 0)], "tail_fwd": [(0, 0), (25, 30), (42, 0)],
        "hdz_R": [(0, 0), (14, 5), (25, -1), (42, 0)], "hdz_L": [(0, 0), (14, 5), (25, -1), (42, 0)], "curl": [(0, 15), (14, 40), (25, -10), (42, 15)]},
        release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): saha kalkip karnini one yere vurur")
    KS("guard", 39, {
        "tail_fwd": [(0, 0), (10, 70), (32, 70), (39, 0)], "tail_spread": [(0, 0), (10, -25), (32, -25), (39, 0)], "tail_lift": [(0, 0), (10, 10), (32, 10), (39, 0)],
        "lean": [(0, 0), (10, 8), (32, 8), (39, 0)], "squash": [(0, 0), (10, 0.7), (32, 0.7), (39, 0)], "head": [(0, 0), (10, -16), (32, -16), (39, 0)],
        "stalk": [(0, 0), (10, -50), (32, -50), (39, 0)], "stalk_spread": [(0, 0), (10, 20), (32, 20), (39, 0)],
        "hdz_R": [(0, 0), (10, 3), (32, 3), (39, 0)], "hdz_L": [(0, 0), (10, 3), (32, 3), (39, 0)], "hdx_R": [(0, 0), (10, -2), (39, 0)], "hdx_L": [(0, 0), (10, 2), (39, 0)],
        "curl": [(0, 15), (10, 40), (39, 15)], "jaw": [(0, 1), (39, 1)]}, release=10,
        notes="genel 'guard' (1.3 sn, cikis 0.25): alti kuyruk sirtin ustunden one kapanir (kalkan), saplar iceri cekilir")
    KS("charge", 30, {
        "lean": [(0, 0), (8, -8), (14, 24), (22, 22), (30, 0)], "hy": [(0, 0), (8, -2), (14, 7), (22, 7), (30, 0)], "hz": [(0, 0), (8, 0.5), (14, 0.6), (30, 0)],
        "fy_R": [(0, 0), (6, 0), (12, 3.5), (16, 6.5), (30, 6.5)], "fz_R": [(0, 0), (6, 0), (10, 1.8), (14, 0), (30, 0)],
        "fy_L": [(0, 0), (14, 0), (20, 3.5), (24, 6.5), (30, 6.5)], "fz_L": [(0, 0), (16, 0), (19, 1.8), (22, 0), (30, 0)],
        "squash": [(0, 0), (8, -0.6), (14, 0.8), (30, 0)], "head": [(0, 0), (14, -16), (30, 0)], "jaw": [(0, 1), (14, 20), (30, 1)],
        "stalk": [(0, 0), (14, -40), (30, 0)], "tail_lift": [(0, 0), (14, 25), (30, 0)], "tail_spread": [(0, 0), (14, -10), (30, 0)]},
        release=14, notes="genel 'charge' (1.0 sn): govde one kayar, ayaklar 6.5 m onde biter")
    KS("tails", 36, {
        "yaw": [(0, 0), (10, 12), (18, -14), (36, 0)], "tail_fwd": [(0, 0), (10, -10), (16, 70), (20, 80), (36, 0)],
        "tail_lift": [(0, 0), (10, 30), (16, 10), (36, 0)], "lean": [(0, 0), (10, -4), (16, 8), (36, 0)], "jaw": [(0, 1), (16, 16), (36, 1)],
        "stalk": [(0, 0), (10, 20), (16, -20), (36, 0)], "squash": [(0, 0), (16, 0.5), (36, 0)]}, release=16,
        notes="genel 'tails' (1.2 sn, cikis 0.45): kuyruklar ustten one kamci")

    # ================= Saiken teknikleri (kendi hareketleri; etkiler saiken_fx.py)
    # Fukuso: karin sisirip agizdan bir dizi asit baloncugu ufler (Storm Utakata/Saiken baloncuk atisi)
    KS("sk_fukuso", 36, {
        "belly": [(0, 0), (10, 1.1), (14, 0.5), (24, 0.1), (36, 0)], "breathe": [(0, 0), (10, 6), (16, -2), (36, 0)],
        "head": [(0, 0), (10, 12), (14, -6), (24, -4), (36, 0)], "jaw": [(0, 1), (10, 3), (13, 14), (24, 12), (36, 1)],
        "lean": [(0, 0), (10, -6), (14, 8), (24, 6), (36, 0)], "squash": [(0, 0), (10, -0.6), (14, 0.5), (36, 0)],
        "stalk": [(0, 0), (10, 25), (14, -10), (36, 0)], "tail_lift": [(0, 0), (10, 10), (14, 18), (36, 0)], "curl": [(0, 15), (14, 35), (36, 15)],
        "head_yaw": [(14, 0), (18, 5), (22, -5), (26, 0)]}, release=14, notes="baloncuklar agizdan kare 14-26")
    # Yapiskan sumuk: bas asagi, agiz genis, sumuk yere kusulur (gol kare 18'den yayilir)
    KS("sk_slime", 54, {
        "head": [(0, 0), (10, 14), (16, -22), (40, -20), (54, 0)], "jaw": [(0, 1), (10, 6), (16, 30), (40, 28), (54, 1)],
        "lean": [(0, 0), (10, -8), (16, 18), (40, 16), (54, 0)], "belly": [(0, 0), (10, 1.0), (20, 0.3), (54, 0)], "squash": [(0, 0), (10, -0.6), (16, 0.9), (40, 0.7), (54, 0)],
        "hy": [(0, 0), (16, 2.0), (40, 2.0), (54, 0)], "stalk": [(0, 0), (10, 30), (16, -30), (54, 0)],
        "tail_lift": [(0, 0), (16, 20), (54, 0)], "curl": [(0, 15), (16, 40), (54, 15)], "head_roll": [(18, 0), (24, 3), (30, -3), (36, 3), (42, 0)]},
        release=16, notes="sumuk agizdan yere kare 16-40, gol hedefte buyur")
    # Asit sisi: derin nefes, govde kabarir, agiz + delik sirasindan yesil sis ufler (Wisdom Wolf Decay gazi)
    KS("sk_acid_mist", 60, {
        "belly": [(0, 0), (14, 1.2), (20, 0.4), (48, 0.0), (60, 0)], "breathe": [(0, 0), (14, 7), (20, -2), (60, 0)],
        "head": [(0, 0), (14, 16), (20, -8), (48, -6), (60, 0)], "jaw": [(0, 1), (14, 4), (18, 22), (48, 20), (60, 1)],
        "lean": [(0, 0), (14, -8), (20, 8), (48, 8), (60, 0)], "squash": [(0, 0), (14, -0.8), (20, 0.6), (48, 0.5), (60, 0)],
        "head_yaw": [(20, 0), (30, 12), (40, -12), (48, 0)], "stalk": [(0, 0), (14, 35), (20, -10), (60, 0)],
        "tail_lift": [(0, 0), (14, 15), (20, 25), (48, 25), (60, 0)], "tail_spread": [(0, 0), (20, 30), (48, 30), (60, 0)], "tail_wave": [(0, 2), (20, 6), (60, 2)],
        "curl": [(0, 15), (20, 35), (60, 15)]}, release=18, notes="sis agizdan kare 18-48, bas saga sola savurur (yayilan bulut)")
    # Fukuso Arashi (destansi): dikilir, agiz goge, kuyruklar yukari yelpaze titrer, gok baloncuk firtinasiyla dolar
    KS("sk_fukuso_arashi", 96, {
        "lean": [(0, 0), (16, -14), (70, -16), (84, 4), (96, 0)], "head": [(0, 0), (16, 30), (70, 32), (84, -6), (96, 0)],
        "jaw": [(0, 1), (16, 10), (22, 30), (70, 30), (84, 4), (96, 1)], "hz": [(0, 0), (16, 1.2), (70, 1.2), (84, 0), (96, 0)],
        "belly": [(0, 0), (16, 1.2), (24, 0.3), (70, 0.2), (96, 0)], "squash": [(0, 0), (16, -0.8), (70, -0.6), (84, 0.6), (96, 0)],
        "stalk": [(0, 0), (16, 40), (70, 40), (96, 0)], "stalk_spread": [(0, 0), (16, 25), (96, 0)], "stalk_wig": [(0, 2), (22, 14), (70, 14), (96, 2)],
        "tail_lift": [(0, 0), (16, 45), (70, 45), (84, 0), (96, 0)], "tail_spread": [(0, 0), (16, 25), (70, 25), (96, 0)],
        "tail_wave": [(0, 2), (22, 9), (70, 9), (96, 2)], "tail_freq": [(0, 0.3), (22, 1.2), (70, 1.2), (96, 0.3)],
        "hdz_R": [(0, 0), (16, 5), (70, 5), (96, 0)], "hdz_L": [(0, 0), (16, 5), (70, 5), (96, 0)], "curl": [(0, 15), (16, -10), (70, -10), (96, 15)],
        "spread": [(0, 0), (16, 12), (96, 0)]}, release=22, breath=0.0,
        notes="agizdan goge baloncuk seli kare 22-70; firtina hedef ustunde kare 30'dan itibaren")
    # Nenko Shinshoku (destansi): sahlanip karnini one vurur, agizdan + karin altindan sumuk seli one akar
    KS("sk_nenko_shinshoku", 72, {
        "lean": [(0, 0), (14, -16), (20, -18), (26, 26), (54, 24), (72, 0)], "hz": [(0, 0), (14, 2.0), (26, 0.2), (54, 0.2), (72, 0)],
        "hy": [(0, 0), (14, -1.5), (26, 3.5), (54, 3.5), (72, 0)], "head": [(0, 0), (14, 20), (26, -20), (54, -16), (72, 0)],
        "jaw": [(0, 1), (14, 26), (26, 34), (54, 32), (72, 1)], "squash": [(0, 0), (14, -0.9), (26, 1.2), (54, 1.0), (72, 0)],
        "belly": [(0, 0), (14, 1.2), (26, 0.4), (72, 0)], "stalk": [(0, 0), (14, 40), (26, -35), (72, 0)],
        "tail_lift": [(0, 0), (14, 40), (26, -20), (54, -20), (72, 0)], "tail_fwd": [(0, 0), (26, 35), (54, 30), (72, 0)], "tail_spread": [(0, 0), (14, 20), (72, 0)],
        "hdz_R": [(0, 0), (14, 5), (26, -1), (72, 0)], "hdz_L": [(0, 0), (14, 5), (26, -1), (72, 0)], "curl": [(0, 15), (14, 40), (26, -10), (72, 15)]},
        release=26, notes="karin yere kare 26; sumuk seli kare 26-60 one 90 m akar")
    # Hiruma: agizdan sulugumsu ipler hedefe atilir, yapisir, govde nabiz gibi emer (chakra + can), ipler kopar
    KS("sk_hiruma", 75, {
        "head": [(0, 0), (8, 10), (12, -8), (60, -6), (66, 10), (75, 0)], "jaw": [(0, 1), (8, 6), (12, 26), (60, 22), (66, 8), (75, 1)],
        "lean": [(0, 0), (8, -6), (12, 8), (60, 4), (66, -8), (75, 0)], "hy": [(0, 0), (12, 1.0), (60, 0.0), (66, -1.2), (75, 0)],
        "belly": [(16, 0), (22, 0.6), (28, 0.1), (34, 0.7), (40, 0.1), (46, 0.8), (52, 0.1), (58, 0.9), (66, 0.2), (75, 0)],
        "squash": [(16, 0), (22, -0.4), (28, 0.3), (34, -0.4), (40, 0.3), (46, -0.5), (52, 0.3), (58, -0.5), (75, 0)],
        "stalk": [(0, 0), (12, -20), (60, -20), (66, 30), (75, 0)], "tail_lift": [(0, 0), (12, 15), (60, 15), (75, 0)], "tail_wave": [(0, 2), (20, 4), (75, 2)],
        "curl": [(0, 15), (12, 40), (75, 15)]}, release=12,
        notes="ipler agizdan kare 12 (hedefe 0.35 sn), emme nabizlari 22/34/46/58 (karin sisi), kopma kare 64")
    # Chiroku: bas hafif asagi, agiz yarigi ve delik sirasindan yogun asit gazi konisi (Acid_Spray)
    KS("sk_chirokyu", 54, {
        "head": [(0, 0), (8, 14), (12, -8), (40, -6), (54, 0)], "jaw": [(0, 1), (8, 5), (12, 34), (40, 32), (54, 1)],
        "lean": [(0, 0), (8, -10), (12, 12), (40, 12), (54, 0)], "belly": [(0, 0), (8, 1.2), (16, 0.3), (40, 0.0), (54, 0)],
        "squash": [(0, 0), (8, -0.6), (12, 0.8), (40, 0.6), (54, 0)], "breathe": [(0, 0), (8, 6), (14, -3), (54, 0)],
        "stalk": [(0, 0), (8, 30), (12, -30), (54, 0)], "tail_lift": [(0, 0), (12, 20), (40, 20), (54, 0)], "tail_spread": [(0, 0), (12, 15), (54, 0)],
        "hdx_R": [(0, 0), (12, 2), (40, 2), (54, 0)], "hdx_L": [(0, 0), (12, -2), (40, -2), (54, 0)], "curl": [(0, 15), (12, 45), (54, 15)],
        "head_roll": [(14, 0), (20, 2), (26, -2), (32, 2), (38, 0)]}, release=12, notes="gaz konisi agizdan kare 12-42 (Acid_Spray)")
    # Mizuame Nabara: bas geri -> one savurur, agizdan kahve-amber surup yaylimi yere cizilir (Starch Syrup Capturing Field)
    KS("sk_mizuame_nabara", 48, {
        "head": [(0, 0), (10, 16), (16, -18), (24, -14), (34, -10), (48, 0)], "jaw": [(0, 1), (10, 8), (16, 30), (34, 26), (48, 1)],
        "lean": [(0, 0), (10, -8), (16, 14), (34, 10), (48, 0)], "head_yaw": [(16, -14), (24, 0), (32, 14), (40, 0)],
        "belly": [(0, 0), (10, 1.0), (18, 0.2), (48, 0)], "squash": [(0, 0), (10, -0.5), (16, 0.7), (48, 0)],
        "stalk": [(0, 0), (10, 25), (16, -25), (48, 0)], "tail_lift": [(0, 0), (16, 18), (48, 0)], "curl": [(0, 15), (16, 40), (48, 15)]},
        release=16, notes="surup agizdan yere kare 16-34 (bas soldan saga suruler: genis serit)")
    # Shabondama: yanaklar sisir, agizdan dev sabun kopugu ufler -> hedefe suzulur
    KS("sk_shabondama", 48, {
        "belly": [(0, 0), (12, 1.3), (20, 0.2), (48, 0)], "breathe": [(0, 0), (12, 8), (20, -2), (48, 0)],
        "head": [(0, 0), (12, 10), (18, 0), (30, -2), (48, 0)], "jaw": [(0, 1), (12, 3), (16, 16), (30, 14), (36, 4), (48, 1)],
        "lean": [(0, 0), (12, -6), (20, 6), (48, 0)], "squash": [(0, 0), (12, -0.7), (20, 0.4), (48, 0)],
        "stalk": [(0, 0), (12, 20), (24, 35), (48, 0)], "stalk_wig": [(0, 2), (24, 8), (48, 2)],
        "tail_lift": [(0, 0), (20, 12), (48, 0)], "hdz_R": [(0, 0), (12, 2), (48, 0)], "hdz_L": [(0, 0), (12, 2), (48, 0)], "curl": [(0, 15), (12, 35), (48, 15)]},
        release=18, notes="dev kopuk agizda kare 14-30 sisirilir, kare 30'da kopar ve hedefe suzulur (fx bastan sona)")
    # Homatsu (destansi): kuyruklar ve govde titrer, her yerden yuzlerce kucuk kopuk fiskirir
    KS("sk_homatsu", 66, {
        "tail_wave": [(0, 2), (10, 10), (52, 10), (66, 2)], "tail_freq": [(0, 0.3), (10, 2.0), (52, 2.0), (66, 0.3)],
        "tail_lift": [(0, 0), (10, 30), (52, 30), (66, 0)], "tail_spread": [(0, 0), (10, 30), (52, 30), (66, 0)],
        "squash": [(0, 0), (6, -0.6), (10, 0.6), (14, -0.4), (18, 0.5), (22, -0.3), (52, 0.2), (66, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.3), (66, 0)],
        "head": [(0, 0), (8, 14), (14, -6), (52, -4), (66, 0)], "jaw": [(0, 1), (8, 4), (12, 22), (52, 20), (66, 1)],
        "lean": [(0, 0), (8, -6), (14, 6), (52, 4), (66, 0)], "stalk": [(0, 0), (10, 30), (52, 30), (66, 0)], "stalk_wig": [(0, 2), (10, 15), (52, 15), (66, 2)],
        "roll": [(10, 0), (16, 3), (22, -3), (28, 3), (34, -3), (40, 3), (46, -3), (52, 0)],
        "curl": [(0, 15), (10, -10), (52, -10), (66, 15)], "spread": [(0, 0), (10, 12), (66, 0)]}, release=10, breath=0.0,
        notes="kopukler agiz + kuyruklardan kare 10-52; alan 60 m yaricap bulutu")
