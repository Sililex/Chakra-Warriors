"""Jubi aksiyon listesi (jubi.py build icinden cagrilir). Parametre anlamlari jubi.pose_from.
Kok kemigi (root) hic oynamaz: ilerleme / donus oyunda. Jubi dort uzuvla basar: eller (bilek = hand kemigi basi) ve arka ayaklar
(ayak bilegi) dunya hedefli IK; ofset verilmeyen uzuv dinlenme yerinde SABIT (kaymaz). Yurume / kosu yerinde: basan uzuv sabit hizla
geriye kayar (= oyunun ileri hizi), olculur.
Kaynak hareketleri: Storm 4 Ten Tails boss (vid/storm: govde camelik, kollar yana acik, eller yerde; saldiri = kolu kaldirip yere vurma,
bas one atilip kukreme, agizda top), anime (Ten-Tails emerges: kollari acik kukreme; Jubi_vs_Kurama&Gyuki: kolu yere dayayip egilme)."""
import math


def ACTIONS(M, rig, arm, rep):
    V, FPS = M.V, M.FPS
    curve, ss = M.curve, M.ss
    run_spec, breath_fn = M.run_spec, M.breath_fn
    REST_HAND = M.REST_HAND
    Quaternion = M.Quaternion

    def K(keys, breath=0.0, n=None, base=None, extra=None):
        def fn(f):
            o = {k: curve(v, f) for k, v in keys.items()}
            if breath and n:
                for k, v in breath_fn(n, breath)(f).items():
                    o[k] = o.get(k, 0.0) + v
            if base:
                for k, v in base.items():
                    o.setdefault(k, v)
            if extra:
                extra(o, f)
            return o
        return fn

    def KS(name, n, keys, release=None, notes="", breath=0.4, loop=False, base=None, extra=None, releases=None):
        return run_spec(rig, arm, name, n, K(keys, breath, n, base, extra), loop=loop, release=release, notes=notes, releases=releases)

    BASE = {"tail_wave": 1.8, "tail_freq": 0.3, "curl": 8}

    # ---------------- idle (4 sn: agir nefes, bas yavas doner, kuyruklar yavas dalga, parmaklar yeri kavrar)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 6.0 + 2.0 * (0.5 + 0.5 * math.sin(2 * math.pi * t)), "head_yaw": 5 * math.sin(2 * math.pi * t),
                  "head_roll": 1.5 * math.sin(2 * math.pi * t + 1.0), "roll": 0.8 * math.sin(2 * math.pi * t + 0.7),
                  "tail_wave": 1.8, "tail_freq": 1.0 / 4.0, "curl": 8 + 3 * math.sin(2 * math.pi * t), "shrug": 2 * math.sin(2 * math.pi * t),
                  "hx": 0.4 * math.sin(2 * math.pi * t + 0.7), "tail_spread": 3 * math.sin(2 * math.pi * t)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True, notes="dort uzuv yerde sabit")

    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.5, 2)(f)
        o.update({"lean": 7, "hz": -2.4 + o["hz"], "head": -5 + o["head"], "jaw": 18 + 5 * math.sin(4 * math.pi * t), "curl": 22,
                  "tail_wave": 3.2, "tail_freq": 2.0 / 4.0, "tail_pitch": 14, "tail_spread": 10 + 3 * math.sin(2 * math.pi * t), "shrug": 6,
                  "head_yaw": 7 * math.sin(2 * math.pi * t), "head_roll": 2.5 * math.sin(4 * math.pi * t)})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True, notes="dort uzuv yerde sabit; kuyruklar one kalkik, agiz acik")

    # ---------------- yurume / kosu: ARKA BACAK YOK -> yalniz iki kol uzanir, basar, ceker; arka kutle + kuyruklar yerde surunur.
    # Basan el dunyada sabit (kok oyunda sabit hizla ilerler = el yerelde sabit hizla geri kayar), olculur.
    def gait(name, n, a_half, stance, lift_h, offs, body):
        T_ = n / FPS
        speed = 2 * a_half / (stance * T_)
        limbs = [("L", offs[0]), ("R", offs[1])]

        def fn(f):
            t = f / n
            o = {}
            for s, off in limbs:
                p = (t - off) % 1.0
                if p < stance:
                    k = p / stance
                    yy = a_half - 2 * a_half * k; zz = 0.0; pit = 0.0
                else:
                    k = (p - stance) / (1 - stance)
                    yy = -a_half + 2 * a_half * ss(k)
                    zz = lift_h * math.sin(math.pi * k) ** 0.8
                    pit = 30 * math.sin(math.pi * k) ** 1.5
                o["hdy_" + s] = yy; o["hdz_" + s] = zz; o["hpitch_" + s] = pit
                o["curl_" + s] = 10 + 25 * (zz / max(lift_h, 1e-6))
                o["shrug_" + s] = 8 * (zz / max(lift_h, 1e-6))
            body(o, t)
            return o
        frames = run_spec(rig, arm, name, n, fn, loop=True)
        slip = 0.0; err = 0.0; prev = {}
        for f, (R, Tr, S) in enumerate(frames):
            Mx = rig.fk(R, Tr)
            for s, off in limbs:
                bn = "hand." + s
                p = (f / n - off) % 1.0
                wp = Mx[bn].translation.copy()
                st = p < stance
                if st:
                    k = p / stance
                    err = max(err, (wp - (V(0, a_half - 2 * a_half * k, 0) + REST_HAND[s])).length)
                if bn in prev and prev[bn][0] and st:
                    slip = max(slip, ((wp - prev[bn][1]) + V(0, speed / FPS, 0)).length)
                prev[bn] = (st and ((f + 1) / n - off) % 1.0 < stance, wp)
        rep[name] = {"frames": n, "speed_mps": round(speed, 3), "stance_hand_ik_err_m": round(err, 4), "stance_hand_world_slip_m_per_frame": round(slip, 4),
                     "rear_min_z_m": M.ACT_INFO[name]["ground"]["rear_min_z_m"], "rear_max_z_m": M.ACT_INFO[name]["ground"]["rear_max_z_m"]}
        M.ACT_INFO[name]["root_speed_mps"] = round(speed, 3)
        M.ACT_INFO[name]["foot_slip"] = rep[name]

    def walk_body(o, t):
        ph = 2 * math.pi * t
        pull = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.12))) ** 2          # her el cekisinde on govde kalkar
        o.update({"hz": 1.4 * pull - 0.4, "roll": -3.0 * math.sin(ph), "yaw": 3.5 * math.sin(ph), "twist": -7 * math.sin(ph + 0.6),
                  "lean": 2.0 - 1.5 * pull, "head": -1.0 + 1.5 * pull, "head_roll": 2 * math.cos(ph), "head_yaw": 4 * math.sin(ph + 0.5),
                  "jaw": 6 + 2 * pull, "tail_wave": 2.4, "tail_freq": 1.0 / 3.2, "breathe": 0.8 * math.sin(2 * ph)})

    def run_body(o, t):
        ph = 2 * math.pi * t
        push = max(0.0, math.sin(ph - 0.9))
        o.update({"hz": 4.0 * push - 1.0, "lean": 8.0 - 5 * push, "head": -4 + 3 * push, "roll": -1.5 * math.sin(ph), "jaw": 18 + 6 * push,
                  "tail_pitch": -12, "tail_spread": -4, "tail_wave": 3.2, "tail_freq": 1.0 / 1.6, "breathe": 2 * math.sin(ph)})

    # yurume: sol el, sag el sirayla (her kol 0.62 basili); kosu: iki el neredeyse birlikte ileri atilir, govde ceker (sicrayarak surunme)
    gait("walk", 96, 8.0, 0.62, 8.0, (0.0, 0.5), walk_body)
    gait("run", 48, 12.0, 0.42, 14.0, (0.0, 0.1), run_body)

    # ---------------- yerinde donus (kok donusunu oyun verir: 45 derece dogrusal); her kol 3 adim, biri hep basili; arka yerde doner
    PSI = math.radians(45.0)

    def rz(v, a):
        c, s_ = math.cos(a), math.sin(a)
        return V(c * v.x - s_ * v.y, s_ * v.x + c * v.y, v.z)
    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 60
        psi = PSI * sg
        order = ["R", "L"] if sg > 0 else ["L", "R"]
        wins = {s: [(0.02 + 0.16 * (i + 2 * j), 0.17 + 0.16 * (i + 2 * j)) for j in range(3)] for i, s in enumerate(order)}

        def plant(s, t, wins=wins):
            """(onceki basis orani, simdiki adim k veya None)"""
            done = 0
            for a, b in wins[s]:
                if t >= b:
                    done += 1
                elif t > a:
                    return done, (t - a) / (b - a)
            return done, None

        def turn(f, psi=psi, sg=sg, wins=wins, plant=plant):
            t = f / n
            o = {"head_yaw": sg * 16 * math.sin(math.pi * min(1.0, t * 1.4)), "twist": sg * 6 * math.sin(math.pi * t),
                 "roll": -sg * 2 * math.sin(math.pi * t), "tail_yaw": -sg * 26 * math.sin(math.pi * t), "tail_wave": 2, "curl": 10, "jaw": 6}
            o.update(breath_fn(n)(f))
            for s in ("R", "L"):
                rest = REST_HAND[s]
                done, k = plant(s, t)
                a0 = psi * done / 3.0
                if k is None:
                    wpos = rz(rest, a0)
                    yaw = math.degrees(a0 - psi * t)
                    lift = 0.0
                else:
                    e = ss(k)
                    a1 = psi * (done + 1) / 3.0
                    wpos = rz(rest, a0 + (a1 - a0) * e) + V(0, 0, 7.0 * math.sin(math.pi * k))
                    yaw = math.degrees(a0 + (a1 - a0) * e - psi * t)
                    lift = math.sin(math.pi * k)
                d = rz(wpos, -psi * t) - rest
                o["hdx_" + s], o["hdy_" + s], o["hdz_" + s] = d.x, d.y, d.z
                o["hyaw_" + s] = yaw * (1 if s == "R" else -1)
                o["hpitch_" + s] = 22 * lift
                o["curl_" + s] = 10 + 20 * lift
            return o
        frames = run_spec(rig, arm, name, n, turn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 2.0 sn dogrusal); basan el dunyada sabit, "
                                                        "arka kutle yerde doner (surunur)")
        slip = 0.0; prev = {}
        for f, (R, Tr, S) in enumerate(frames):
            Mx = rig.fk(R, Tr)
            t = f / n
            for s in ("R", "L"):
                bn = "hand." + s
                w = rz(Mx[bn].translation, psi * t)
                st = plant(s, t)[1] is None and plant(s, (f + 1) / n)[1] is None
                if bn in prev and prev[bn][0] and st:
                    slip = max(slip, (w - prev[bn][1]).length)
                prev[bn] = (st, w)
        rep[name] = {"stance_hand_world_slip_m_per_frame": round(slip, 4)}
        M.ACT_INFO[name]["foot_slip"] = rep[name]
        M.ACT_INFO[name]["root_turn_deg"] = 45 * sg

    # ---------------- kukreme: bas once geri, sonra one-yukari; agiz dikey oval acilir, kuyruklar yelpaze acar
    KS("roar", 66, {
        "head": [(0, 0), (10, -10), (20, 18), (48, 14), (66, 0)], "jaw": [(0, 6), (10, 9), (20, 42), (48, 40), (66, 6)],
        "lean": [(0, 0), (10, 6), (20, -9), (48, -7), (66, 0)], "hz": [(0, 0), (10, -1.5), (20, 1.5), (48, 1.2), (66, 0)],
        "breathe": [(0, 0), (10, -3), (20, 6), (48, 5), (66, 0)], "belly": [(0, 0), (10, 1.0), (20, 0.1), (66, 0)],
        "tail_spread": [(0, 0), (20, 22), (48, 18), (66, 0)], "tail_pitch": [(0, 0), (20, 14), (48, 12), (66, 0)],
        "tail_wave": [(0, 1.8), (20, 3.5), (66, 2.0)], "curl": [(0, 8), (20, 34), (48, 34), (66, 8)], "shrug": [(0, 0), (20, 10), (66, 0)],
        "head_roll": [(20, 0), (26, 2.5), (32, -2.5), (38, 2.5), (44, -2.5), (48, 0)]}, release=20, notes="kukreme + ses kare 20; eller yerde")

    # ---------------- pence supurme: kol kalkar, disa acilir, govdenin onunden yatay supurur
    for name, s, sx in (("swipe_r", "R", 1), ("swipe_l", "L", -1)):
        KS(name, 40, {
            "hdx_" + s: [(0, 0), (10, 6 * sx), (14, 2 * sx), (18, -34 * sx), (26, -38 * sx), (40, 0)],
            "hdy_" + s: [(0, 0), (10, -8), (14, 6), (18, 16), (26, 12), (40, 0)],
            "hdz_" + s: [(0, 0), (10, 30), (14, 26), (18, 12), (26, 10), (40, 0)],
            "hpitch_" + s: [(0, 0), (10, 40), (18, 10), (26, 10), (40, 0)], "hyaw_" + s: [(0, 0), (10, -20), (18, 50), (26, 50), (40, 0)],
            "curl_" + s: [(0, 8), (10, 0), (14, 30), (26, 40), (40, 8)], "spread": [(0, 0), (10, 10), (18, 4), (40, 0)],
            "yaw": [(0, 0), (10, -8 * sx), (18, 12 * sx), (26, 10 * sx), (40, 0)], "twist": [(0, 0), (10, -10 * sx), (18, 16 * sx), (40, 0)],
            "roll": [(0, 0), (10, 4 * sx), (18, -5 * sx), (40, 0)], "lean": [(0, 0), (10, -3), (18, 6), (40, 0)],
            "head_yaw": [(0, 0), (10, 8 * sx), (18, -12 * sx), (40, 0)], "jaw": [(0, 6), (14, 26), (26, 20), (40, 6)],
            "tail_yaw": [(0, 0), (10, 10 * sx), (20, -22 * sx), (40, 0)], "hz": [(0, 0), (10, 0.8), (18, -1.6), (40, 0)],
            "shrug_" + s: [(0, 0), (10, 10), (18, -4), (40, 0)]},
            release=18, notes="pence temas kare 18 (yatay supurme %s koldan; diger el yerde sabit)" % ("sag" if sx > 0 else "sol"))

    # ---------------- iki el yere vurma (Storm: govde kalkar, iki kol inip yeri ezer)
    KS("slam", 36, {
        "hdz_R": [(0, 0), (11, 36), (13, 36), (16, 0), (24, 0), (36, 0)], "hdz_L": [(0, 0), (11, 36), (13, 36), (16, 0), (24, 0), (36, 0)],
        "hdy_R": [(0, 0), (11, -8), (16, 12), (24, 12), (36, 0)], "hdy_L": [(0, 0), (11, -8), (16, 12), (24, 12), (36, 0)],
        "hdx_R": [(0, 0), (11, -14), (16, -8), (24, -8), (36, 0)], "hdx_L": [(0, 0), (11, 14), (16, 8), (24, 8), (36, 0)],
        "hpitch_R": [(0, 0), (11, 50), (16, 0), (36, 0)], "hpitch_L": [(0, 0), (11, 50), (16, 0), (36, 0)],
        "lean": [(0, 0), (11, -14), (16, 16), (24, 14), (36, 0)], "hz": [(0, 0), (11, 5.0), (16, -3.0), (24, -2.6), (36, 0)],
        "hy": [(0, 0), (11, -2.0), (16, 3.0), (36, 0)], "head": [(0, 0), (11, 14), (16, -12), (36, 0)], "jaw": [(0, 6), (11, 28), (16, 36), (36, 6)],
        "curl": [(0, 8), (11, 50), (16, 60), (36, 8)], "tail_pitch": [(0, 0), (11, -12), (16, 24), (36, 0)], "tail_spread": [(0, 0), (16, 18), (36, 0)],
        "shrug": [(0, 0), (11, 14), (16, 0)]}, release=16, notes="iki yumruk yere kare 16; vurus merkezi onde ~(+-47, 36, 0) m")

    KS("stomp", 45, {
        "hz": [(0, 0), (12, 4.0), (18, 4.4), (22, -4.0), (30, -3.2), (45, 0)], "lean": [(0, 0), (12, -3), (22, 5), (45, 0)],
        "head": [(0, 0), (12, 12), (22, -10), (45, 0)], "jaw": [(0, 6), (12, 20), (22, 34), (45, 6)], "breathe": [(0, 0), (12, 5), (22, -3), (45, 0)],
        "shrug": [(0, 0), (12, 12), (22, -4), (45, 0)], "curl": [(0, 8), (22, 50), (45, 8)],
        "tail_pitch": [(0, 0), (12, -10), (22, 18), (45, 0)], "tail_spread": [(0, 0), (22, 16), (45, 0)]}, release=22,
        notes="arka bacak yok: govde iki kol uzerinde kalkip gogus loblariyla yere carpar (kare 22, onde ~(0, 18, 0) m); eller yerde sabit")

    KS("tail", 60, {
        "yaw": [(0, 0), (16, 14), (30, -24), (42, -20), (60, 0)], "twist": [(0, 0), (16, 8), (30, -14), (60, 0)],
        "tail_yaw": [(0, 0), (16, 50), (28, -110), (40, -100), (60, 0)], "tail_pitch": [(0, 0), (16, 6), (28, 26), (40, 22), (60, 0)],
        "tail_wave": [(0, 2), (60, 2)], "roll": [(0, 0), (16, 3), (30, -5), (60, 0)], "head_yaw": [(0, 0), (16, -16), (30, 16), (60, 0)],
        "hz": [(0, 0), (16, -1.5), (30, -1.0), (60, 0)], "jaw": [(0, 6), (28, 18), (60, 6)], "curl": [(0, 8), (28, 40), (60, 8)]},
        release=28, notes="on kuyruk yandan one supurur kare 22-34 (vurus kare 28)")

    # ---------------- sicrama: comelir, dort uzuvla iter; havada uzuvlar govdeyle kalkar; inis kare 38
    KS("leap", 54, {
        "free": [(0, 1), (54, 1)],
        "hz": [(0, 0), (10, -2.0), (14, -2.2), (20, 10), (27, 24), (34, 10), (38, 0), (44, -1.0), (54, 0)],
        "hdz_R": [(0, 0), (13, 0), (19, 12), (27, 30), (33, 14), (37, 0), (54, 0)], "hdz_L": [(0, 0), (13, 0), (19, 12), (27, 30), (33, 14), (37, 0), (54, 0)],
        "hdy_R": [(0, 0), (19, 4), (27, 8), (37, 3), (54, 0)], "hdy_L": [(0, 0), (19, 4), (27, 8), (37, 3), (54, 0)],
        "hdx_R": [(0, 0), (27, -6), (37, 0)], "hdx_L": [(0, 0), (27, 6), (37, 0)],
        "hpitch_R": [(0, 0), (19, 20), (33, 10), (37, 0)], "hpitch_L": [(0, 0), (19, 20), (33, 10), (37, 0)],
        "lean": [(0, 0), (12, 10), (20, -6), (30, 4), (38, 10), (54, 0)], "head": [(0, 0), (12, -8), (24, 10), (38, -10), (54, 0)],
        "jaw": [(0, 6), (24, 24), (38, 20), (54, 6)], "tail_pitch": [(0, 0), (14, 10), (27, -26), (38, 20), (54, 0)],
        "tail_spread": [(0, 0), (27, 18), (54, 0)], "curl": [(0, 8), (27, 40), (38, 30), (54, 8)]}, release=38,
        notes="kollarla itip tum govde (arka kutle dahil) 24 m yukselir (kare 27 tepe); oyun ileri hizi verir; eller kare 37, arka kare 38 iner")

    KS("hit", 24, {
        "lean": [(0, 0), (4, -9), (10, -4), (24, 0)], "hy": [(0, 0), (4, -2.5), (12, -1.0), (24, 0)], "head": [(0, 0), (4, 14), (10, 4), (24, 0)],
        "head_yaw": [(0, 0), (4, -14), (12, -5), (24, 0)], "jaw": [(0, 6), (4, 30), (14, 10), (24, 6)], "hz": [(0, 0), (4, 1.0), (24, 0)],
        "tail_pitch": [(0, 0), (4, -14), (24, 0)], "roll": [(0, 0), (4, 3), (12, -2), (24, 0)], "curl": [(0, 8), (4, 40), (24, 8)]},
        release=2, notes="vurus aninda kare 2'de en geri; eller yerde")

    KS("death", 90, {
        "head": [(0, 0), (10, 20), (30, -8), (60, -22), (90, -26)], "jaw": [(0, 6), (10, 34), (40, 22), (90, 16)],
        "hz": [(0, 0), (10, 1.0), (30, -2), (55, -4.0), (90, -4.2)], "hy": [(0, 0), (30, 1.5), (60, 4), (90, 4.5)],
        "lean": [(0, 0), (10, -8), (30, 4), (60, 9), (90, 10)], "roll": [(0, 0), (30, 4), (60, -3), (90, -4)],
        "hdx_R": [(0, 0), (40, 3), (90, 5)], "hdx_L": [(0, 0), (40, -3), (90, -5)], "hdy_R": [(0, 0), (40, 2), (90, 4)], "hdy_L": [(0, 0), (40, 2), (90, 4)],
        "curl": [(0, 8), (30, 40), (90, -6)], "spread": [(0, 0), (90, 8)],
        "tail_pitch": [(0, 0), (30, 10), (70, -18), (90, -22)], "tail_spread": [(0, 0), (90, 16)], "tail_wave": [(0, 2), (60, 0.5), (90, 0)],
        "tail_curl": [(0, 0), (90, -10)]}, release=60, notes="gogus loblari yere kare ~55-60; son kare tutulur")

    KS("summon", 96, {
        "free": [(0, 1), (96, 1)], "noclamp": [(0, 1), (60, 1), (61, 0), (96, 0)], "underground": [(0, 1), (60, 1), (61, 0), (96, 0)],
        "hz": [(0, -84), (52, -6), (60, 0), (66, 0.8), (78, 0), (96, 0)], "lean": [(0, 16), (52, 6), (66, -10), (78, -4), (96, 0)],
        "hdz_R": [(0, -84), (52, -6), (58, 4), (64, 0), (96, 0)], "hdz_L": [(0, -84), (52, -6), (60, 4), (66, 0), (96, 0)],
        "head": [(0, -20), (52, -4), (68, 22), (80, 14), (96, 0)], "jaw": [(0, 6), (60, 10), (68, 42), (82, 38), (96, 6)],
        "tail_pitch": [(0, -30), (52, -10), (70, 16), (96, 0)], "tail_spread": [(0, -10), (68, 24), (96, 0)],
        "tail_wave": [(0, 1), (60, 4), (96, 2)], "curl": [(0, 30), (68, 40), (96, 8)], "shrug": [(0, 10), (68, 12), (96, 0)]},
        release=68, notes="govde -84 m (yer alti) -> 0 (kare 60'ta arka yere oturur), kollar govdeyle cikar; kukreme kare 68. 0-60 bilerek yer alti")

    KS("kneel", 60, {
        "hz": [(0, 0), (30, -3.5), (60, -3.6)], "hy": [(0, 0), (30, 1.5), (60, 1.5)], "lean": [(0, 0), (30, 7), (60, 8)],
        "head": [(0, 0), (30, -18), (60, -22)], "jaw": [(0, 6), (60, 3)], "hdy_R": [(0, 0), (30, 5), (60, 5)], "hdy_L": [(0, 0), (30, 5), (60, 5)],
        "hdz_R": [(0, 0), (12, 4), (30, 0)], "hdz_L": [(0, 0), (14, 4), (32, 0)],
        "tail_pitch": [(0, 0), (40, -16)], "tail_spread": [(0, 0), (40, -8)], "tail_wave": [(0, 1.5), (60, 0.6)], "curl": [(0, 8), (60, 0)]},
        release=30, notes="son poz tutulur (oyun 999 sn oynatir)")

    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        return {"hz": -3.0, "lean": 6 + 4 * math.sin(ph), "head": 14 + 10 * math.sin(2 * ph), "head_yaw": 20 * math.sin(ph), "jaw": 30 + 10 * math.sin(3 * ph),
                "roll": 4 * math.sin(ph + 1), "twist": 7 * math.sin(ph), "hdz_R": 6 + 6 * max(0.0, math.sin(ph)), "hdz_L": 6 + 6 * max(0.0, -math.sin(ph)),
                "hdx_R": 4 * math.sin(ph), "hdx_L": 4 * math.sin(ph), "curl": 55, "spread": 6, "hpitch_R": 10, "hpitch_L": 10,
                "tail_wave": 6, "tail_freq": 2 / 3.0, "tail_pitch": -8, "tail_spread": 20, "breathe": 3 * math.sin(3 * ph)}
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / chakra cekme direnci dongusu (bas savrulur, eller yerden kalkip vurur)")

    KS("ball", 36, {
        "head": [(0, 0), (12, 8), (36, 8)], "jaw": [(0, 6), (12, 44), (36, 44)], "lean": [(0, 0), (12, -5), (36, -5)], "hz": [(0, 0), (12, 2.0), (36, 2.0)],
        "curl": [(0, 8), (12, 34)], "tail_pitch": [(0, 0), (12, 30)], "tail_spread": [(0, 0), (12, 14)], "tail_wave": [(0, 2), (36, 3)], "shrug": [(0, 0), (12, 8)],
        "head_roll": [(12, 0), (18, 1.2), (24, -1.2), (30, 1.2), (36, 0)]}, release=12,
        notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde); kuyruklar basin ustune kavislenir")

    KS("bijudama", 126, {
        "head": [(0, 0), (16, 8), (60, 9), (68, -4), (80, 4), (88, -2), (94, -12), (98, 6), (106, 3), (126, 0)],
        "jaw": [(0, 6), (16, 44), (62, 46), (70, 10), (80, 4), (88, 6), (94, 46), (106, 34), (126, 6)],
        "lean": [(0, 0), (16, -5), (64, -6), (72, 4), (84, -6), (94, 12), (98, 0), (110, 2), (126, 0)],
        "hz": [(0, 0), (16, 2.0), (64, 2.2), (84, 1.0), (94, -2.5), (100, 0.5), (126, 0)],
        "hy": [(0, 0), (94, 1.5), (100, -3.0), (112, -1.0), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 1.0), (88, 0.9), (94, 0.2), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "curl": [(0, 8), (16, 40), (126, 8)], "tail_pitch": [(0, 0), (16, 32), (64, 34), (94, 24), (100, -10), (126, 0)],
        "tail_spread": [(0, 0), (16, 16), (94, 20), (126, 0)], "tail_wave": [(0, 2), (60, 3.5), (94, 1), (126, 2)], "shrug": [(0, 0), (16, 8), (126, 0)],
        "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]},
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma, 94-95 agizdan atis, 98 geri tepme")

    KS("cast", 30, {
        "head": [(0, 0), (8, 10), (11, -10), (18, -6), (30, 0)], "jaw": [(0, 6), (8, 14), (11, 40), (20, 30), (30, 6)],
        "lean": [(0, 0), (8, -5), (11, 8), (20, 5), (30, 0)], "belly": [(0, 0), (8, 0.8), (11, 0.1), (30, 0)],
        "hz": [(0, 0), (8, 0.8), (11, -1.5), (30, 0)], "tail_pitch": [(0, 0), (11, 16), (30, 0)], "curl": [(0, 8), (11, 40), (30, 8)]},
        release=11, notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    KS("breath", 54, {
        "head": [(0, 0), (8, 14), (12, -6), (40, -8), (54, 0)], "jaw": [(0, 6), (8, 10), (11, 42), (40, 40), (54, 6)],
        "lean": [(0, 0), (8, -7), (12, 8), (40, 8), (54, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.2), (40, 0.0), (54, 0)],
        "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 8), (36, -8), (44, 0)],
        "hz": [(0, 0), (12, -1.5), (54, 0)], "curl": [(0, 8), (12, 40), (54, 8)], "tail_pitch": [(0, 0), (12, 16), (54, 0)]},
        release=10, notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli akis kare 10-42")
    KS("rear", 42, {
        "lean": [(0, 0), (14, -16), (20, -18), (25, 16), (32, 14), (42, 0)], "hz": [(0, 0), (14, 6.0), (20, 6.4), (25, -2.6), (42, 0)],
        "hdz_R": [(0, 0), (14, 34), (20, 35), (25, 0), (32, 0), (42, 0)], "hdz_L": [(0, 0), (14, 34), (20, 35), (25, 0), (32, 0), (42, 0)],
        "hdy_R": [(0, 0), (14, -8), (25, 10), (42, 0)], "hdy_L": [(0, 0), (14, -8), (25, 10), (42, 0)],
        "hdx_R": [(0, 0), (14, -10), (25, -4), (42, 0)], "hdx_L": [(0, 0), (14, 10), (25, 4), (42, 0)],
        "hpitch_R": [(0, 0), (14, 50), (25, 0), (42, 0)], "hpitch_L": [(0, 0), (14, 50), (25, 0), (42, 0)],
        "head": [(0, 0), (14, 20), (25, -12), (42, 0)], "jaw": [(0, 6), (14, 36), (25, 26), (42, 6)],
        "tail_pitch": [(0, 0), (14, -16), (25, 24), (42, 0)], "curl": [(0, 8), (14, 50), (42, 8)]},
        release=25, notes="genel 'rear' (1.4 sn, cikis 0.58): govde kalkar, iki el yere vurur")
    KS("guard", 39, {
        "hdz_R": [(0, 0), (10, 34), (32, 34), (39, 0)], "hdz_L": [(0, 0), (10, 34), (32, 34), (39, 0)],
        "hdy_R": [(0, 0), (10, 4), (32, 4), (39, 0)], "hdy_L": [(0, 0), (10, 4), (32, 4), (39, 0)],
        "hdx_R": [(0, 0), (10, -36), (32, -36), (39, 0)], "hdx_L": [(0, 0), (10, 36), (32, 36), (39, 0)],
        "hpitch_R": [(0, 0), (10, 70), (32, 70), (39, 0)], "hpitch_L": [(0, 0), (10, 70), (32, 70), (39, 0)],
        "hyaw_R": [(0, 0), (10, 40), (32, 40), (39, 0)], "hyaw_L": [(0, 0), (10, 40), (32, 40), (39, 0)],
        "lean": [(0, 0), (10, -4), (32, -4), (39, 0)], "hz": [(0, 0), (10, 1.0), (32, 1.0), (39, 0)], "head": [(0, 0), (10, -12), (32, -12), (39, 0)],
        "tail_pitch": [(0, 0), (10, 30), (32, 30), (39, 0)], "tail_spread": [(0, 0), (10, -10), (32, -10), (39, 0)],
        "curl": [(0, 8), (10, 50), (39, 8)], "jaw": [(0, 6), (39, 6)]}, release=10,
        notes="genel 'guard' (1.3 sn, cikis 0.25): kollar yuzun onunde capraz, kuyruklar one kapanir")
    KS("charge", 36, {
        "lean": [(0, 0), (8, -5), (14, 14), (22, 12), (36, 0)], "hy": [(0, 0), (8, -2), (14, 7), (22, 7), (36, 7)], "hz": [(0, 0), (8, 3.0), (14, -2.5), (36, 0)],
        "hdy_R": [(0, 0), (6, 0), (11, 9), (14, 16), (36, 16)], "hdz_R": [(0, 0), (6, 0), (9, 6), (14, 0), (36, 0)],
        "hdy_L": [(0, 0), (10, 0), (15, 9), (18, 16), (36, 16)], "hdz_L": [(0, 0), (10, 0), (13, 6), (18, 0), (36, 0)],
        "head": [(0, 0), (14, -14), (36, 0)], "jaw": [(0, 6), (14, 32), (36, 6)], "tail_pitch": [(0, 0), (14, -20), (36, 0)], "curl": [(0, 8), (14, 40), (36, 8)]},
        release=14, notes="genel 'charge' (1.2 sn): govde one atilir (arka 7 m one surunur), eller 16 m onde biter (oyun kok ilerletir)")
    KS("tails", 36, {
        "yaw": [(0, 0), (10, 8), (18, -8), (36, 0)], "tail_yaw": [(0, 0), (10, 30), (16, -30), (20, -40), (36, 0)],
        "tail_pitch": [(0, 0), (10, -16), (16, 50), (20, 56), (36, 0)], "lean": [(0, 0), (10, -4), (16, 6), (36, 0)], "jaw": [(0, 6), (16, 26), (36, 6)],
        "hz": [(0, 0), (16, -1.5), (36, 0)], "curl": [(0, 8), (16, 30), (36, 8)]}, release=16, notes="genel 'tails' (1.2 sn, cikis 0.45): on kuyruk ustten one kamci")

    # ================= Jubi teknikleri (bijuu_arts.gd "jubi"); efektler jubi_fx.py
    # Jubi Bijudama: kuyruklar basin ustune kavislenip chakra'yi agza yollar, uzun sarj (1.8 sn = 54 kare), sikistir, one atis
    KS("sk_jubi_bijudama", 96, {
        "head": [(0, 0), (12, 10), (54, 11), (60, -2), (64, -12), (70, 4), (96, 0)], "jaw": [(0, 6), (10, 46), (54, 48), (60, 30), (64, 48), (76, 34), (96, 6)],
        "lean": [(0, 0), (12, -6), (54, -7), (60, 0), (64, 10), (70, -2), (96, 0)], "hz": [(0, 0), (12, 2.4), (54, 2.6), (64, -2.0), (70, 0.6), (96, 0)],
        "hy": [(0, 0), (64, 1.2), (68, -3.0), (80, -1.0), (96, 0)], "curl": [(0, 8), (12, 46), (96, 8)],
        "tail_pitch": [(0, 0), (16, 38), (54, 40), (64, 20), (68, -12), (96, 0)], "tail_spread": [(0, 0), (16, 10), (54, 12), (64, 26), (96, 0)],
        "tail_curl": [(0, 0), (16, 14), (54, 16), (64, 0)], "tail_wave": [(0, 2), (54, 4), (64, 1), (96, 2)], "shrug": [(0, 0), (12, 10), (64, 4), (96, 0)],
        "head_roll": [(14, 0), (24, 1.5), (34, -1.5), (44, 1.5), (54, 0)], "breathe": [(0, 0), (54, 4), (64, -3), (96, 0)]},
        release=64, notes="0-54 sarj (on kuyruk ucundan agza chakra, top 'mouth' onunde buyur), 54-60 sikistir, 64 atis (bas one vurur), 68 geri tepme")
    # Bijudama Rendan: hizli sarj, art arda uc top (her atista bas one vurur, govde geri teper)
    rel = [30, 52, 74]
    kh, kj, kl, ky = [(0, 0), (10, 10)], [(0, 6), (8, 44)], [(0, 0), (10, -5)], [(0, 0)]
    for r in rel:
        kh += [(r - 6, 10), (r - 1, 4), (r, -12), (r + 5, 6)]; kj += [(r - 6, 40), (r - 1, 30), (r, 48), (r + 5, 40)]
        kl += [(r - 6, -5), (r, 10), (r + 5, -3)]; ky += [(r - 1, 0.5), (r + 3, -3.0), (r + 9, 0)]
    kh += [(100, 0)]; kj += [(100, 6)]; kl += [(100, 0)]; ky += [(100, 0)]
    KS("sk_bijudama_rendan", 100, {
        "head": kh, "jaw": kj, "lean": kl, "hy": ky, "hz": [(0, 0), (10, 2.0), (80, 2.0), (100, 0)], "curl": [(0, 8), (10, 46), (100, 8)],
        "head_yaw": [(0, 0), (30, -6), (52, 0), (74, 6), (100, 0)],
        "tail_pitch": [(0, 0), (10, 36), (80, 36), (100, 0)], "tail_spread": [(0, 0), (10, 14), (30, 22), (52, 22), (74, 22), (100, 0)],
        "tail_wave": [(0, 2), (20, 4), (100, 2)], "shrug": [(0, 0), (10, 10), (100, 0)]},
        release=30, releases=rel, notes="uc top: kareler 30, 52, 74 (bas -6 / 0 / +6 derece); sarj kare 0-28")
    # Biju Hoko: derin nefes (bas yukari, gogus siser), sonra one egilip koni kukreme; eller yeri kavrar, kuyruklar geriye savrulur
    KS("sk_biju_hoko", 72, {
        "head": [(0, 0), (12, 16), (16, -8), (54, -10), (72, 0)], "jaw": [(0, 6), (12, 12), (16, 50), (54, 48), (72, 6)],
        "lean": [(0, 0), (12, -8), (16, 10), (54, 10), (72, 0)], "hz": [(0, 0), (12, 2.0), (16, -2.0), (54, -2.0), (72, 0)],
        "belly": [(0, 0), (12, 1.0), (18, 0.1), (72, 0)], "breathe": [(0, 0), (12, 7), (18, -3), (72, 0)],
        "curl": [(0, 8), (16, 55), (54, 55), (72, 8)], "spread": [(0, 0), (16, 6), (72, 0)],
        "tail_pitch": [(0, 0), (12, 10), (16, -16), (54, -14), (72, 0)], "tail_spread": [(0, 0), (16, 26), (54, 24), (72, 0)],
        "tail_wave": [(0, 2), (16, 5), (54, 4), (72, 2)], "shrug": [(0, 0), (12, 12), (16, 2), (72, 0)],
        "head_roll": [(16, 0), (20, 2.5), (24, -2.5), (28, 2.5), (32, -2.5), (36, 2.5), (40, -2.5), (44, 0)]},
        release=16, notes="koni sok dalgasi agizdan kare 16-50 (mouth kemigi, ileri)")
    # Shinju no Ne: iki el kalkar, avuclar yere carpar, parmaklar acik bastirir; kuyruk uclari yere iner (kok)
    KS("sk_shinju_ne", 66, {
        "hdz_R": [(0, 0), (12, 24), (15, 24), (18, 0), (54, 0), (66, 0)], "hdz_L": [(0, 0), (12, 24), (15, 24), (18, 0), (54, 0), (66, 0)],
        "hdy_R": [(0, 0), (12, -4), (18, 6), (54, 6), (66, 0)], "hdy_L": [(0, 0), (12, -4), (18, 6), (54, 6), (66, 0)],
        "hdx_R": [(0, 0), (12, -6), (18, -4), (54, -4), (66, 0)], "hdx_L": [(0, 0), (12, 6), (18, 4), (54, 4), (66, 0)],
        "hpitch_R": [(0, 0), (12, 40), (18, 0), (66, 0)], "hpitch_L": [(0, 0), (12, 40), (18, 0), (66, 0)],
        "curl": [(0, 8), (12, 30), (18, -6), (54, -6), (66, 8)], "spread": [(0, 0), (18, 12), (54, 12), (66, 0)],
        "lean": [(0, 0), (12, -8), (18, 12), (54, 12), (66, 0)], "hz": [(0, 0), (12, 3.0), (18, -2.5), (54, -2.5), (66, 0)],
        "head": [(0, 0), (12, 12), (18, -14), (54, -12), (66, 0)], "jaw": [(0, 6), (12, 24), (18, 34), (54, 30), (66, 6)],
        "tail_pitch": [(0, 0), (12, -8), (22, 14), (54, 14), (66, 0)], "tail_curl": [(0, 0), (22, 30), (54, 30), (66, 0)],
        "tail_wave": [(0, 2), (22, 1.0), (54, 1.0), (66, 2)]},
        release=18, notes="avuclar yere kare 18: kokler kare 18'den itibaren kullanicinin dibinden fiskirir; kare 54'e kadar bastirir")
    # Jubi Gowan: sag kol goge kalkar (govde kalkar, bas yukari bakar), yumruk onde yere iner
    KS("sk_jubi_gowan", 60, {
        "hdz_R": [(0, 0), (14, 58), (17, 60), (22, 0), (40, 0), (60, 0)], "hdy_R": [(0, 0), (14, -12), (22, 24), (40, 24), (60, 0)],
        "hdx_R": [(0, 0), (14, -22), (22, -16), (40, -16), (60, 0)], "hpitch_R": [(0, 0), (14, 70), (22, 0), (60, 0)],
        "hroll_R": [(0, 0), (14, 30), (22, 0)], "curl_R": [(0, 8), (12, 70), (40, 70), (60, 8)],
        "lean": [(0, 0), (14, -12), (22, 10), (40, 9), (60, 0)], "hz": [(0, 0), (14, 4.0), (22, -2.0), (40, -1.8), (60, 0)],
        "yaw": [(0, 0), (14, -8), (22, 10), (40, 8), (60, 0)], "twist": [(0, 0), (14, -10), (22, 14), (60, 0)],
        "head": [(0, 0), (14, 22), (22, -12), (40, -10), (60, 0)], "jaw": [(0, 6), (14, 30), (22, 40), (40, 30), (60, 6)],
        "shrug_R": [(0, 0), (14, 18), (22, -2), (60, 0)], "curl_L": [(0, 8), (22, 40), (60, 8)],
        "tail_pitch": [(0, 0), (14, -14), (22, 22), (40, 18), (60, 0)], "tail_spread": [(0, 0), (22, 20), (60, 0)]},
        release=22, notes="sag yumruk yere kare 22 (vurus onde ~(37, 55, 0) m); oyundaki dev kol efekti hedefte ayni karede iner")
    # Tenpenchii: govde kalkar, kollar yukari-disa acilir, bas goge kukrer (gok kararir), kuyruklar tam yelpaze titrer
    KS("sk_tenpenchii", 96, {
        "lean": [(0, 0), (16, -16), (24, -18), (80, -16), (96, 0)], "hz": [(0, 0), (16, 5.0), (80, 5.0), (96, 0)],
        "hdz_R": [(0, 0), (16, 30), (80, 30), (88, 0), (96, 0)], "hdz_L": [(0, 0), (16, 30), (80, 30), (88, 0), (96, 0)],
        "hdx_R": [(0, 0), (16, 8), (80, 8), (88, 0)], "hdx_L": [(0, 0), (16, -8), (80, -8), (88, 0)],
        "hdy_R": [(0, 0), (16, -8), (80, -8), (88, 0)], "hdy_L": [(0, 0), (16, -8), (80, -8), (88, 0)],
        "hpitch_R": [(0, 0), (16, 60), (80, 60), (88, 0)], "hpitch_L": [(0, 0), (16, 60), (80, 60), (88, 0)],
        "curl": [(0, 8), (16, -6), (80, -6), (88, 40), (96, 8)], "spread": [(0, 0), (16, 12), (80, 12), (96, 0)],
        "head": [(0, 0), (16, 26), (24, 32), (80, 30), (96, 0)], "jaw": [(0, 6), (16, 20), (24, 50), (80, 46), (96, 6)],
        "tail_pitch": [(0, 0), (16, -12), (80, -12), (96, 0)], "tail_spread": [(0, 0), (24, 30), (80, 30), (96, 0)],
        "tail_wave": [(0, 2), (24, 5.5), (80, 5.5), (96, 2)], "tail_freq": [(0, 0.3), (24, 0.8), (80, 0.8), (96, 0.3)],
        "head_roll": [(24, 0), (28, 2), (32, -2), (36, 2), (40, -2), (44, 2), (48, -2), (52, 2), (56, -2), (60, 0)],
        "breathe": [(0, 0), (16, 5), (24, -2), (96, 0)], "shrug": [(0, 0), (16, 12), (80, 12), (96, 0)]},
        release=24, notes="goge kukreme kare 24: gok kararir, yildirim / hortum / deprem kare 24-80 arasi hedef alanda (efektler hedefte); eller kare 88'de yere doner")
