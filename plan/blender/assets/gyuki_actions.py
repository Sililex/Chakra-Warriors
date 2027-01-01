"""Gyuki aksiyon listesi (gyuki.py build icinden cagrilir). Parametre anlamlari gyuki.body_pose / tent_params.
Kok kemigi (root) hic oynamaz: ilerleme / donus oyunda. Bacak yok: yerdeki 4 kol (c, d, e, f) basma noktalari dunyada sabit
kalir (yurume / kosuda yerinde geriye kayar = oyunun ileri hizi), havadaki 4 kol (a, b, g, h) ikincil hareketle dalgalanir.
Kaynak hareketleri: Storm Revolution Gyuki hareket seti (vid/fr_a): govde dik, kollar yere yakin, arkada dik kollar;
kombo = el + kol tokatlari; yakalama = kolla sarip carpma; Tsunoori = boynuz toslamasi (wiki/Tsunoori)."""
import math


def ACTIONS(M, rig, arm, rep):
    V, FPS = M.V, M.FPS
    curve, ss = M.curve, M.ss
    run_spec, breath_fn = M.run_spec, M.breath_fn
    REST_C, REST_TC = M.REST_C, M.REST_TC
    Quaternion = M.Quaternion
    GROUND = "cdef"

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

    # ---------------- idle (4 sn: agir nefes, omuzlar kalkar, havadaki kollar yavas dalga, yerdeki kol uclari kivrilir)
    n = 120

    def idle(f):
        t = f / n
        o = breath_fn(n)(f)
        o.update({"jaw": 1.5 + 1.0 * (0.5 + 0.5 * math.sin(2 * math.pi * t)), "head_yaw": 5 * math.sin(2 * math.pi * t),
                  "head_roll": 1.5 * math.sin(2 * math.pi * t + 1.0), "roll": 1.0 * math.sin(2 * math.pi * t + 0.7),
                  "tail_wave": 1.6, "tail_freq": 1.0 / 4.0, "tip_wave": 1.2, "curl": 18, "shrug": 2 * math.sin(2 * math.pi * t),
                  "hdz_R": 0.6 + 0.5 * math.sin(2 * math.pi * t), "hdz_L": 0.6 + 0.5 * math.sin(2 * math.pi * t + 1),
                  "hx": 0.25 * math.sin(2 * math.pi * t + 0.7), "tail_spread": 2 * math.sin(2 * math.pi * t)})
        return o
    run_spec(rig, arm, "idle", n, idle, loop=True)

    def idle_ag(f):
        t = f / n
        o = breath_fn(n, 1.4, 2)(f)
        o.update({"lean": 10, "hz": -1.6 + o["hz"], "hy": 1.0, "head": -6, "jaw": 9 + 3 * math.sin(4 * math.pi * t),
                  "hdy_R": 4.0, "hdz_R": 5.0, "hdx_R": -2.0, "hdy_L": 4.0, "hdz_L": 5.0, "hdx_L": 2.0, "curl": 55,
                  "hpitch_R": -25, "hpitch_L": -25, "tail_wave": 3.0, "tail_freq": 2.0 / 4.0, "tail_lift": 8, "tail_spread": 8,
                  "tip_wave": 2.5, "shrug": 6, "tc_c": 0.25, "tc_f": 0.25})
        return o
    run_spec(rig, arm, "idle_aggro", n, idle_ag, loop=True)

    # ---------------- yurume / kosu: capraz ciftler (d + f, e + c) sirayla basar; basan nokta yerde sabit (yerinde geriye kayar)
    def gait(name, n, a_half, stance, lift, sway, bob, lean, arm_sw, extra=None):
        T_ = n / FPS
        speed = 2 * a_half / (stance * T_)
        offs = {"d": 0.0, "f": 0.0, "e": 0.5, "c": 0.5}
        planted = []

        def fn(f):
            t = f / n
            o = {}
            pl = {}
            for tt, off in offs.items():
                p = (t - off) % 1.0
                if p < stance:
                    k = p / stance
                    yy = a_half - 2 * a_half * k; zz = 0.0
                    pl[tt] = True
                    o["tc_" + tt] = 0.0
                else:
                    k = (p - stance) / (1 - stance)
                    e = ss(k)
                    yy = -a_half + 2 * a_half * e
                    zz = lift * math.sin(math.pi * k) ** 0.9
                    pl[tt] = False
                    o["tc_" + tt] = 0.35 * math.sin(math.pi * k)
                o["gy_" + tt] = yy; o["gz_" + tt] = zz
            planted.append(pl)
            ph = 2 * math.pi * t
            pk = (0.5 + 0.5 * math.cos(4 * math.pi * (t - 0.05))) ** 3
            o.update({"hx": -sway * math.cos(ph), "hz": -0.4 - bob * pk, "roll": -3.0 * math.cos(ph), "yaw": 4 * math.sin(ph),
                      "twist": -7 * math.sin(ph), "lean": lean + 2 * pk, "head": -lean * 0.5 - 1.5 * pk, "head_roll": 2.0 * math.cos(ph),
                      "jaw": 3 + 2 * pk, "tail_wave": 2.2, "tail_freq": 1.0 / T_, "breathe": 0.8 * math.sin(2 * ph), "tip_wave": 0.6})
            for s, sx in (("R", 1), ("L", -1)):
                sw = math.cos(ph) * (1 if s == "L" else -1)
                o["hdy_" + s] = 1.5 + arm_sw * sw
                o["hdz_" + s] = 3.5 + 2.0 * max(0, -sw)
                o["hdx_" + s] = -1.0 * sx
                o["hpitch_" + s] = -10 + 14 * sw
                o["curl_" + s] = 45
            if extra:
                extra(o, t)
            return o
        frames = run_spec(rig, arm, name, n, fn, loop=True, plant=lambda f: planted[f] if f < len(planted) else {}, speed=speed)
        rep[name] = {"frames": n, "speed_mps": round(speed, 3), "slip_m_per_frame": M.CHECKS[name].get("planted_tentacle_slip_m_per_frame")}

    gait("walk", 90, 4.6, 0.62, 3.2, 1.2, 0.7, 4.0, 3.0)
    gait("run", 40, 4.6, 0.48, 5.0, 0.9, 1.4, 12.0, 6.0,
         extra=lambda o, t: o.update({"tail_lift": -10, "jaw": 12, "curl_R": 60, "curl_L": 60, "tail_wave": 3.0, "head": -10}))

    for name, sg in (("turn_l", 1), ("turn_r", -1)):
        n = 54
        # yerinde donus: yerdeki kollar sirayla kalkip donus yonune basar (oyun koku 45 derece / 1.8 sn dondurur)
        seq = [("d" if sg < 0 else "e", 0.05, 0.35), ("c" if sg < 0 else "f", 0.25, 0.55), ("e" if sg < 0 else "d", 0.45, 0.75), ("f" if sg < 0 else "c", 0.62, 0.92)]

        def turn(f, sg=sg, seq=seq):
            t = f / n
            o = {"yaw": sg * 14 * math.sin(math.pi * t), "twist": sg * 10 * math.sin(math.pi * t), "head_yaw": sg * 22 * math.sin(math.pi * min(1, t * 1.4)),
                 "roll": -sg * 3 * math.sin(math.pi * t), "tail_yaw": -sg * 14 * math.sin(math.pi * t), "tail_wave": 1.6, "curl": 25}
            for tt, t0, t1 in seq:
                k = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
                o["gz_" + tt] = 3.0 * math.sin(math.pi * k)
                o["gyaw_" + tt] = sg * 12 * ss(k) * math.sin(math.pi * min(1.0, t * 1.0))
            o.update(breath_fn(n)(f))
            return o
        run_spec(rig, arm, name, n, turn, notes="yerinde donus: kok donusunu oyun verir (45 derece / 1.8 sn onerisi)")

    # ---------------- kukreme: bas geri, agiz cok acik, kollar yana gerili, arka kollar yukari acilir
    KS("roar", 60, {
        "head": [(0, 0), (8, -8), (16, 26), (44, 24), (60, 0)], "jaw": [(0, 2), (8, 6), (16, 34), (44, 32), (60, 2)],
        "lean": [(0, 0), (8, 6), (16, -14), (44, -12), (60, 0)], "breathe": [(0, 0), (8, -3), (16, 7), (44, 6), (60, 0)],
        "hz": [(0, 0), (8, -1.5), (16, 1.5), (60, 0)],
        "hdx_R": [(0, 0), (16, 9), (44, 9), (60, 0)], "hdx_L": [(0, 0), (16, -9), (44, -9), (60, 0)],
        "hdz_R": [(0, 0), (16, 14), (44, 14), (60, 0)], "hdz_L": [(0, 0), (16, 14), (44, 14), (60, 0)],
        "hdy_R": [(0, 0), (16, -6), (44, -6), (60, 0)], "hdy_L": [(0, 0), (16, -6), (44, -6), (60, 0)],
        "curl": [(0, 18), (16, 80), (44, 80), (60, 18)], "tail_lift": [(0, 0), (16, 22), (44, 20), (60, 0)], "tail_spread": [(0, 0), (16, 16), (44, 14), (60, 0)],
        "tail_wave": [(0, 1.5), (16, 3.0), (60, 1.5)], "shrug": [(0, 0), (16, 12), (60, 0)], "tip_wave": [(0, 1), (16, 3), (60, 1)],
        "head_roll": [(16, 0), (22, 3), (28, -3), (34, 3), (40, 0)]}, release=16, notes="kukreme + ses kare 16")

    for name, s, sx in (("swipe_r", "R", 1), ("swipe_l", "L", -1)):
        o_ = "L" if s == "R" else "R"
        KS(name, 36, {
            "hdx_" + s: [(0, 0), (9, 8 * sx), (14, -4 * sx), (18, -26 * sx), (26, -22 * sx), (36, 0)],
            "hdy_" + s: [(0, 0), (9, -6), (14, 14), (18, 16), (26, 10), (36, 0)],
            "hdz_" + s: [(0, 0), (9, 22), (14, 18), (18, 12), (26, 10), (36, 0)],
            "hpitch_" + s: [(0, 0), (9, -40), (16, 40), (26, 30), (36, 0)], "hyaw_" + s: [(0, 0), (9, -30 * sx), (18, 40 * sx), (36, 0)],
            "curl_" + s: [(0, 18), (9, 10), (14, 60), (26, 60), (36, 18)], "spread": [(0, 0), (9, 8), (18, 2), (36, 0)],
            "yaw": [(0, 0), (9, -12 * sx), (18, 18 * sx), (26, 15 * sx), (36, 0)], "twist": [(0, 0), (9, -12 * sx), (18, 20 * sx), (36, 0)],
            "roll": [(0, 0), (9, 4 * sx), (18, -6 * sx), (36, 0)], "lean": [(0, 0), (9, -2), (18, 10), (36, 0)],
            "head_yaw": [(0, 0), (9, 6 * sx), (18, -14 * sx), (36, 0)], "jaw": [(0, 2), (14, 20), (26, 14), (36, 2)],
            "hdz_" + o_: [(0, 0), (18, 2), (36, 0)], "tail_yaw": [(0, 0), (9, 8 * sx), (20, -16 * sx), (36, 0)],
            "hz": [(0, 0), (9, -0.8), (18, -1.6), (36, 0)], "curl_" + o_: [(0, 18), (36, 18)]},
            release=16, notes="pence / yumruk temas kare 16 (yatay supurme, %s yandan)" % ("sag" if sx > 0 else "sol"))

    KS("slam", 30, {
        "hdz_R": [(0, 0), (10, 30), (13, 30), (16, -3.8), (22, -3.8), (30, 0)], "hdz_L": [(0, 0), (10, 30), (13, 30), (16, -3.8), (22, -3.8), (30, 0)],
        "hdy_R": [(0, 0), (10, -8), (16, 9), (22, 9), (30, 0)], "hdy_L": [(0, 0), (10, -8), (16, 9), (22, 9), (30, 0)],
        "hdx_R": [(0, 0), (10, -8), (16, -7), (30, 0)], "hdx_L": [(0, 0), (10, 8), (16, 7), (30, 0)],
        "hpitch_R": [(0, 0), (10, -70), (16, 0), (30, 0)], "hpitch_L": [(0, 0), (10, -70), (16, 0), (30, 0)],
        "lean": [(0, 0), (10, -14), (16, 22), (22, 20), (30, 0)], "hz": [(0, 0), (10, 1.5), (16, -2.0), (22, -2.0), (30, 0)],
        "hy": [(0, 0), (10, -1.5), (16, 2.0), (30, 0)], "head": [(0, 0), (10, 16), (16, -12), (30, 0)], "jaw": [(0, 2), (10, 26), (16, 32), (30, 2)],
        "curl": [(0, 18), (10, 80), (30, 18)], "tail_lift": [(0, 0), (10, 10), (16, -6), (30, 0)], "tail_spread": [(0, 0), (16, 10), (30, 0)],
        "shrug": [(0, 0), (10, 14), (16, 0), (30, 0)]}, release=16, notes="iki yumruk yere carpar kare 16; vurus merkezi onde ~(0, 22, 0) m")

    # stomp: bacak yok -> on sag kol (d) kalkar ve yere tokmak gibi iner (Storm 'Tilt')
    KS("stomp", 45, {
        "gw_d": [(0, 1), (6, 0.0), (20, 0.0), (24, 1.0), (45, 1)], "tl_d": [(0, 0), (8, 40), (18, 60), (24, 0), (45, 0)],
        "gy_d": [(0, 0), (24, 4.0), (45, 4.0)], "tc_d": [(0, 0), (10, 0.6), (22, -0.3), (26, 0), (45, 0)],
        "hx": [(0, 0), (12, -1.8), (22, -1.6), (26, -0.3), (45, 0)], "roll": [(0, 0), (12, -6), (22, -5), (26, 2), (45, 0)],
        "hz": [(0, 0), (12, 0.8), (22, 1.0), (25, -2.0), (34, -1.0), (45, 0)], "lean": [(0, 0), (20, -6), (25, 10), (45, 0)],
        "head": [(0, 0), (20, 8), (25, -10), (45, 0)], "jaw": [(0, 2), (20, 16), (26, 26), (45, 2)],
        "hdz_R": [(0, 0), (20, 8), (25, 3), (45, 0)], "hdz_L": [(0, 0), (20, 5), (25, 1), (45, 0)], "curl": [(0, 18), (24, 60), (45, 18)],
        "tail_lift": [(0, 0), (20, 12), (25, -6), (45, 0)]}, release=24, notes="on sag kol (d) yere kare 24; sonunda basma noktasi 4 m onde kalir")

    # tail: havadaki kollar yandan one supurur
    KS("tail", 60, {
        "yaw": [(0, 0), (16, 16), (30, -26), (42, -20), (60, 0)], "twist": [(0, 0), (16, 10), (30, -16), (60, 0)],
        "tail_yaw": [(0, 0), (16, 30), (28, -70), (40, -64), (60, 0)], "tail_lift": [(0, 0), (16, 10), (28, -30), (40, -26), (60, 0)],
        "tail_wave": [(0, 1.5), (60, 1.5)], "roll": [(0, 0), (16, 4), (30, -6), (60, 0)], "head_yaw": [(0, 0), (16, -20), (30, 20), (60, 0)],
        "hz": [(0, 0), (16, -1.5), (30, -1.0), (60, 0)], "jaw": [(0, 2), (28, 16), (60, 2)], "curl": [(0, 18), (60, 18)],
        "hdz_R": [(0, 0), (16, 3), (60, 0)], "hdz_L": [(0, 0), (16, 3), (60, 0)]}, release=28,
        notes="havadaki 4 kol yandan one supurur kare 22-34 (vurus kare 28)")

    # leap: comelir (yerdeki kollar basili), firlar (kollar toplanir), iner
    def leap_extra(o, f):
        up = 1.0 if 14 <= f <= 36 else 0.0
        k = curve([(0, 0), (12, 0), (16, 1), (34, 1), (38, 0), (45, 0)], f)
        for tt in GROUND:
            o["gw_" + tt] = 1 - k
            o["tl_" + tt] = 25 * k
    KS("leap", 45, {
        "hz": [(0, 0), (8, -3.0), (12, -3.2), (16, 8), (24, 22), (32, 8), (36, -3.4), (40, -2.0), (45, 0)],
        "hdz_R": [(0, 0), (8, -0.5), (16, 12), (24, 28), (32, 14), (36, 0), (45, 0)], "hdz_L": [(0, 0), (8, -0.5), (16, 12), (24, 28), (32, 14), (36, 0), (45, 0)],
        "hdy_R": [(0, 0), (24, 6), (36, 2), (45, 0)], "hdy_L": [(0, 0), (24, 6), (36, 2), (45, 0)],
        "hdx_R": [(0, 0), (24, 4), (45, 0)], "hdx_L": [(0, 0), (24, -4), (45, 0)],
        "lean": [(0, 0), (10, 14), (16, -6), (28, 6), (36, 16), (45, 0)], "head": [(0, 0), (10, -8), (20, 10), (36, -10), (45, 0)],
        "jaw": [(0, 2), (20, 20), (36, 18), (45, 2)], "tail_lift": [(0, 0), (12, 10), (24, -20), (36, 14), (45, 0)], "tail_spread": [(0, 0), (24, 14), (45, 0)],
        "curl": [(0, 18), (24, 60), (45, 18)]}, release=36, extra=leap_extra,
        notes="kalca yerinde 22 m yukselir (kare 24 tepe), yerdeki kollar havada toplanir; oyun ileri hizi verir; yere inis kare 36")

    KS("hit", 24, {
        "lean": [(0, 0), (4, -12), (10, -6), (24, 0)], "hy": [(0, 0), (4, -2.0), (12, -1.0), (24, 0)], "head": [(0, 0), (4, 14), (10, 4), (24, 0)],
        "head_yaw": [(0, 0), (4, -16), (12, -6), (24, 0)], "jaw": [(0, 2), (4, 24), (14, 8), (24, 2)],
        "hdz_R": [(0, 0), (4, 6), (24, 0)], "hdz_L": [(0, 0), (4, 6), (24, 0)], "hdx_R": [(0, 0), (4, 3), (24, 0)], "hdx_L": [(0, 0), (4, -3), (24, 0)],
        "tail_lift": [(0, 0), (4, 14), (24, 0)], "roll": [(0, 0), (4, 4), (12, -2), (24, 0)], "curl": [(0, 18), (4, 50), (24, 18)],
        "tip_wave": [(0, 1), (4, 4), (24, 1)]}, release=2, notes="vurus aninda kare 2'de en geri")

    # death: govde geriye cokup yana devrilir, kollar gevser
    def death_extra(o, f):
        k = curve([(0, 0), (40, 0.3), (70, 1.0), (90, 1.0)], f)
        o["tail_wave"] = 1.5 * (1 - k)
        o["tail_lift"] = -34 * k
        o["tip_wave"] = 1 - k
    KS("death", 90, {
        "head": [(0, 0), (10, 20), (30, -10), (60, -24), (90, -30)], "jaw": [(0, 2), (10, 30), (40, 20), (90, 12)],
        "hz": [(0, 0), (10, 0.5), (30, -2.5), (55, -4.6), (90, -5.0)], "hy": [(0, 0), (30, -1.5), (60, -3.0), (90, -3.5)],
        "lean": [(0, 0), (10, -8), (30, 4), (60, 26), (90, 30)], "roll": [(0, 0), (30, 6), (60, -4), (90, -5)],
        "hdz_R": [(0, 0), (10, 8), (30, 3), (60, -2.5), (90, -2.5)], "hdz_L": [(0, 0), (10, 8), (30, 3), (60, -2.5), (90, -2.5)],
        "hdy_R": [(0, 0), (30, 4), (60, 10), (90, 11)], "hdy_L": [(0, 0), (30, 4), (60, 10), (90, 11)],
        "hdx_R": [(0, 0), (60, 4), (90, 5)], "hdx_L": [(0, 0), (60, -4), (90, -5)], "curl": [(0, 18), (30, 50), (90, 8)],
        "hpitch_R": [(0, 0), (60, 30), (90, 35)], "hpitch_L": [(0, 0), (60, 30), (90, 35)]}, release=60, breath=0.0, extra=death_extra,
        notes="gogus one cokup yere kare ~55-60; son kare tutulur")

    # summon: govde kollarin icine sarili comelmis halden acilir + kukreme (kaynak: Biju_released / B_transformed)
    def summon_extra(o, f):
        k = curve([(0, 1), (40, 1), (62, 0), (90, 0)], f)
        o["tail_curl"] = 1.4 * k
        o["tail_lift"] = o.get("tail_lift", 0) - 20 * k
        for tt in GROUND:
            o["gw_" + tt] = 1 - 0.85 * k
            o["tl_" + tt] = 50 * k
    KS("summon", 90, {
        "hz": [(0, -4.0), (40, -3.5), (62, 1.0), (74, -0.4), (90, 0)], "lean": [(0, 24), (40, 20), (62, -12), (74, -4), (90, 0)],
        "head": [(0, -24), (40, -18), (62, 24), (76, 16), (90, 0)], "jaw": [(0, 2), (56, 6), (62, 34), (80, 30), (90, 2)],
        "hdz_R": [(0, 6), (40, 6), (62, 16), (80, 14), (90, 0)], "hdz_L": [(0, 6), (40, 6), (62, 16), (80, 14), (90, 0)],
        "hdx_R": [(0, -10), (40, -10), (62, 8), (80, 8), (90, 0)], "hdx_L": [(0, 10), (40, 10), (62, -8), (80, -8), (90, 0)],
        "hdy_R": [(0, 4), (62, -6), (90, 0)], "hdy_L": [(0, 4), (62, -6), (90, 0)],
        "curl": [(0, 70), (62, 80), (90, 18)], "tail_spread": [(0, -10), (62, 18), (90, 0)], "tail_wave": [(0, 0.6), (62, 3.5), (90, 1.5)],
        "shrug": [(0, 14), (62, 12), (90, 0)]}, release=62, breath=0.0, extra=summon_extra,
        notes="kollar govdeye sarili topak (kare 0-40) -> acilir; kukreme kare 62-80 (oyun ortaya cikis efektini kare 0-40 verir)")

    KS("kneel", 60, {
        "hz": [(0, 0), (30, -4.0), (60, -4.4)], "hy": [(0, 0), (30, 2.0), (60, 2.0)], "lean": [(0, 0), (30, 22), (60, 24)],
        "head": [(0, 0), (30, -18), (60, -22)], "jaw": [(0, 2), (60, 2)],
        "hdz_R": [(0, 0), (30, -3.2), (60, -3.2)], "hdz_L": [(0, 0), (30, -3.2), (60, -3.2)], "hdy_R": [(0, 0), (30, 4), (60, 4)], "hdy_L": [(0, 0), (30, 4), (60, 4)],
        "hdx_R": [(0, 0), (30, -4)], "hdx_L": [(0, 0), (30, 4)], "tail_lift": [(0, 0), (40, -30)], "tail_wave": [(0, 1.5), (60, 0.5)],
        "curl": [(0, 18), (60, 10)], "tip_wave": [(0, 1), (60, 0.2)]}, release=30, breath=0.3, notes="son poz tutulur (oyun 999 sn oynatir)")

    n = 90

    def extract(f):
        t = f / n; ph = 2 * math.pi * t
        o = {"hz": -2.5, "lean": 8 + 4 * math.sin(ph), "head": 14 + 10 * math.sin(2 * ph), "head_yaw": 22 * math.sin(ph), "jaw": 26 + 8 * math.sin(3 * ph),
             "roll": 5 * math.sin(ph + 1), "twist": 8 * math.sin(ph), "hdx_R": 10 + 2 * math.sin(ph), "hdx_L": -10 + 2 * math.sin(ph),
             "hdz_R": 12 + 3 * math.sin(ph * 2), "hdz_L": 12 - 3 * math.sin(ph * 2), "hdy_R": -2.0, "hdy_L": -2.0, "curl": 70, "spread": 6,
             "tail_wave": 4.5, "tail_freq": 2 / 3.0, "tail_lift": 12, "tail_spread": 10, "tip_wave": 4.0, "breathe": 3 * math.sin(3 * ph)}
        return o
    run_spec(rig, arm, "extract", n, extract, loop=True, notes="muhurleme / biju cekme direnci dongusu (zincirli: kollar yana gerili, Hachibi_subduing)")

    KS("ball", 36, {
        "head": [(0, 0), (12, -12), (36, -10)], "jaw": [(0, 2), (12, 36), (36, 36)], "lean": [(0, 0), (12, 12), (36, 12)], "hz": [(0, 0), (12, -2.0), (36, -2.0)],
        "hy": [(0, 0), (12, 1.5)], "hdy_R": [(0, 0), (12, 3)], "hdy_L": [(0, 0), (12, 3)], "hdx_R": [(0, 0), (12, -1)], "hdx_L": [(0, 0), (12, 1)],
        "curl": [(0, 18), (12, 75)], "tail_lift": [(0, 0), (12, 18)], "tail_spread": [(0, 0), (12, 14)],
        "tail_wave": [(0, 1.5), (36, 3)], "shrug": [(0, 0), (12, 8)], "head_roll": [(12, 0), (18, 1.5), (24, -1.5), (30, 1.5), (36, 0)]},
        release=12, notes="agiz acik sarj pozu kare 12'den itibaren (top 'mouth' kemiginde)")

    KS("bijudama", 126, {
        "head": [(0, 0), (16, -12), (60, -10), (72, -16), (80, 6), (88, -4), (94, -14), (98, 8), (106, 4), (126, 0)],
        "jaw": [(0, 2), (16, 36), (64, 38), (72, 8), (80, 2), (88, 6), (94, 38), (106, 30), (126, 2)],
        "lean": [(0, 0), (16, 12), (64, 14), (72, 8), (84, -6), (94, 16), (98, 2), (110, 2), (126, 0)],
        "hz": [(0, 0), (16, -2.0), (64, -2.5), (84, -1.0), (94, -3.0), (100, -0.5), (126, 0)],
        "hy": [(0, 0), (16, 1.5), (94, 2.5), (100, -3.0), (112, -1.0), (126, 0)],
        "belly": [(0, 0), (72, 0), (80, 1.0), (88, 0.9), (94, 0.2), (126, 0)], "breathe": [(0, 0), (72, 0), (80, 6), (94, -2), (126, 0)],
        "hdy_R": [(0, 0), (16, 3), (94, 4), (126, 0)], "hdy_L": [(0, 0), (16, 3), (94, 4), (126, 0)],
        "hdx_R": [(0, 0), (16, -1), (126, 0)], "hdx_L": [(0, 0), (16, 1), (126, 0)],
        "curl": [(0, 18), (16, 75), (126, 18)], "tail_lift": [(0, 0), (16, 18), (94, 24), (100, -10), (126, 0)], "tail_spread": [(0, 0), (16, 16), (94, 20), (126, 0)],
        "tail_wave": [(0, 1.5), (60, 3), (94, 0.8), (126, 1.5)], "shrug": [(0, 0), (16, 8), (126, 0)],
        "head_roll": [(20, 0), (30, 1.5), (40, -1.5), (50, 1.5), (60, -1.5), (64, 0)]}, breath=0.0,
        release=95, notes="0-60 sarj (top 'mouth' kemiginde buyur), 64-72 sikistirma, 72-80 yutma, 94-95 agizdan atis, 98 geri tepme")

    KS("cast", 30, {
        "head": [(0, 0), (8, 10), (11, -10), (18, -6), (30, 0)], "jaw": [(0, 2), (8, 12), (11, 32), (20, 26), (30, 2)],
        "lean": [(0, 0), (8, -6), (11, 10), (20, 6), (30, 0)], "belly": [(0, 0), (8, 0.7), (11, 0.1), (30, 0)],
        "hdy_R": [(0, 0), (8, 2), (11, 4), (30, 0)], "hdy_L": [(0, 0), (8, 2), (11, 4), (30, 0)], "hz": [(0, 0), (8, 0.6), (11, -1.5), (30, 0)],
        "tail_lift": [(0, 0), (11, 14), (30, 0)], "curl": [(0, 18), (11, 60), (30, 18)]}, release=11,
        notes="genel 'cast' (1.0 sn, cikis 0.36): agizdan mermi")
    KS("breath", 54, {
        "head": [(0, 0), (8, 14), (12, -6), (40, -8), (54, 0)], "jaw": [(0, 2), (8, 8), (11, 34), (40, 32), (54, 2)],
        "lean": [(0, 0), (8, -8), (12, 10), (40, 10), (54, 0)], "belly": [(0, 0), (8, 1.0), (14, 0.2), (40, 0.0), (54, 0)],
        "breathe": [(0, 0), (8, 5), (14, -2), (54, 0)], "head_yaw": [(12, 0), (24, 8), (36, -8), (44, 0)],
        "hdy_R": [(0, 0), (12, 3), (54, 0)], "hdy_L": [(0, 0), (12, 3), (54, 0)], "hz": [(0, 0), (12, -1.5), (54, 0)],
        "curl": [(0, 18), (12, 60), (54, 18)], "tail_lift": [(0, 0), (12, 14), (54, 0)]}, release=10,
        notes="genel 'breath' (1.8 sn, cikis 0.18): agizdan surekli puskurtme kare 10-42")
    KS("rear", 42, {
        "lean": [(0, 0), (14, -16), (20, -18), (25, 20), (32, 18), (42, 0)], "hz": [(0, 0), (14, 3.0), (25, -2.2), (42, 0)],
        "hdz_R": [(0, 0), (14, 30), (20, 31), (25, -3.8), (32, -3.8), (42, 0)], "hdz_L": [(0, 0), (14, 30), (20, 31), (25, -3.8), (32, -3.8), (42, 0)],
        "hdy_R": [(0, 0), (14, -8), (25, 9), (42, 0)], "hdy_L": [(0, 0), (14, -8), (25, 9), (42, 0)],
        "hdx_R": [(0, 0), (14, -6), (25, -2), (42, 0)], "hdx_L": [(0, 0), (14, 6), (25, 2), (42, 0)],
        "hpitch_R": [(0, 0), (14, -60), (25, 0), (42, 0)], "hpitch_L": [(0, 0), (14, -60), (25, 0), (42, 0)],
        "head": [(0, 0), (14, 20), (25, -12), (42, 0)], "jaw": [(0, 2), (14, 32), (25, 24), (42, 2)],
        "tail_lift": [(0, 0), (14, 24), (25, -8), (42, 0)], "curl": [(0, 18), (14, 80), (42, 18)]}, release=25,
        notes="genel 'rear' (1.4 sn, cikis 0.58): saha kalkip iki yumrugu yere vurur")

    # guard: kollar yuzun onunde capraz + yerdeki on kollar one kalkip kalkan olur (Gyuki kollarla korunur)
    def guard_extra(o, f):
        k = curve([(0, 0), (10, 1), (32, 1), (39, 0)], f)
        for tt, side in (("d", 1), ("e", -1)):
            if k > 0:
                C = V(6.0 * side, 22.0, 18.0 + 4.0 * k)
                o["reach_" + tt] = (REST_C[tt].lerp(C, k), V(-side * 0.5, 0.2, 1.0).normalized(), 1.0, M.K_CONTACT)
                o["rcurl_" + tt] = 1.6
    KS("guard", 39, {
        "hdz_R": [(0, 0), (10, 26), (32, 26), (39, 0)], "hdz_L": [(0, 0), (10, 26), (32, 26), (39, 0)],
        "hdy_R": [(0, 0), (10, 5), (32, 5), (39, 0)], "hdy_L": [(0, 0), (10, 5), (32, 5), (39, 0)],
        "hdx_R": [(0, 0), (10, -17), (32, -17), (39, 0)], "hdx_L": [(0, 0), (10, 17), (32, 17), (39, 0)],
        "hpitch_R": [(0, 0), (10, -80), (32, -80), (39, 0)], "hpitch_L": [(0, 0), (10, -80), (32, -80), (39, 0)],
        "lean": [(0, 0), (10, 10), (32, 10), (39, 0)], "hz": [(0, 0), (10, -2.0), (32, -2.0), (39, 0)], "head": [(0, 0), (10, -16), (32, -16), (39, 0)],
        "tail_lift": [(0, 0), (10, -14), (32, -14), (39, 0)], "tail_yaw": [(0, 0), (10, 0), (39, 0)],
        "curl": [(0, 18), (10, 75), (39, 18)], "jaw": [(0, 2), (39, 2)]}, release=10, extra=guard_extra,
        notes="genel 'guard' (1.3 sn, cikis 0.25): kollar yuzun onunde capraz, on iki kol one kalkip siper")

    # charge: boga atilisi - bas egik boynuzlar onde, govde one atilir; yerdeki kollar geriye iter
    def charge_extra(o, f):
        for tt in GROUND:
            o["gy_" + tt] = curve([(0, 0), (6, 0), (14, -6), (22, -7), (30, 0)], f) if tt in "de" else curve([(0, 0), (8, 0), (16, -5), (24, -5), (30, 0)], f)
    KS("charge", 30, {
        "lean": [(0, 0), (8, -6), (14, 24), (22, 22), (30, 0)], "hy": [(0, 0), (8, -2), (14, 6), (22, 6), (30, 0)], "hz": [(0, 0), (8, -1), (14, -2.5), (30, 0)],
        "hdy_R": [(0, 0), (14, 10), (30, 6)], "hdy_L": [(0, 0), (14, 10), (30, 6)], "hdz_R": [(0, 0), (14, 4), (30, 0)], "hdz_L": [(0, 0), (14, 4), (30, 0)],
        "head": [(0, 0), (14, 24), (30, 0)], "jaw": [(0, 2), (14, 22), (30, 2)], "tail_lift": [(0, 0), (14, -20), (30, 0)], "curl": [(0, 18), (14, 70), (30, 18)]},
        release=14, extra=charge_extra, notes="genel 'charge' (1.0 sn): bas egik boynuzlar onde, govde one atilir")

    # tails: havadaki kollar ustten one kamci gibi iner
    KS("tails", 36, {
        "yaw": [(0, 0), (10, 10), (18, -10), (36, 0)], "tail_lift": [(0, 0), (10, 40), (16, -40), (20, -46), (36, 0)],
        "tail_curl": [(0, 0), (10, 0.6), (16, -0.5), (36, 0)], "tail_wave": [(0, 1.5), (10, 4), (36, 1.5)],
        "lean": [(0, 0), (10, -4), (16, 8), (36, 0)], "jaw": [(0, 2), (16, 22), (36, 2)], "hz": [(0, 0), (16, -1.5), (36, 0)], "curl": [(0, 18), (36, 18)]},
        release=16, notes="genel 'tails' (1.2 sn, cikis 0.45): havadaki kollar ustten one kamci")

    # ================= Gyuki teknikleri (kendi hareketleri; efektler gyuki_fx.py)
    # sumi: gogus sisirir, bas one, agizdan murekkep jeti (kare 14-44), bas hafif supurur
    KS("sk_sumi", 54, {
        "head": [(0, 0), (8, 14), (14, -10), (44, -8), (54, 0)], "jaw": [(0, 2), (8, 6), (13, 34), (44, 32), (54, 2)],
        "head_yaw": [(14, -8), (30, 8), (44, 0)], "lean": [(0, 0), (8, -8), (14, 12), (44, 12), (54, 0)],
        "belly": [(0, 0), (8, 1.0), (16, 0.3), (44, 0.0), (54, 0)], "breathe": [(0, 0), (8, 6), (16, -2), (54, 0)],
        "hz": [(0, 0), (8, 0.8), (14, -1.6), (44, -1.6), (54, 0)], "hdy_R": [(0, 0), (14, 3), (54, 0)], "hdy_L": [(0, 0), (14, 3), (54, 0)],
        "curl": [(0, 18), (14, 70), (54, 18)], "tail_lift": [(0, 0), (14, 14), (54, 0)], "shrug": [(0, 0), (8, 10), (14, 2), (54, 0)]},
        release=14, notes="agizdan murekkep jeti kare 14-44 (bas -8..+8 derece supurur); efekt 'mouth' kemiginde")

    # tako_ude: on sag kol (d) geri kivrilir, one firlar (kare 18'de 44 m ilerde yakalar), kaldirir, yana-one yere carpar (kare 46)
    TGT = V(0.0, 44.0, 6.0)

    def tako_extra(o, f):
        k_out = curve([(0, 0), (10, 0), (18, 1), (26, 1), (36, 1), (46, 1), (56, 0.4), (66, 0)], f)
        if f < 10:
            o["gw_d"] = 1 - ss(f / 10.0)
            o["tl_d"] = 30 * ss(f / 10.0); o["tc_d"] = 0.8 * ss(f / 10.0)
            return
        # hedef yolu: yakalama noktasi -> yukari kaldir -> sag-one carp
        path = [(10, REST_C["d"] + V(0, 0, 14)), (18, TGT), (26, TGT + V(0, -2, 3)), (36, V(10, 30, 30)), (46, V(18, 34, 4.0)), (56, V(18, 34, 4.0)),
                (66, REST_C["d"])]
        P = None
        for i in range(len(path) - 1):
            f0, a = path[i]; f1, b = path[i + 1]
            if f0 <= f <= f1:
                P = a.lerp(b, ss((f - f0) / (f1 - f0)))
        if P is None:
            P = path[-1][1]
        tC = V(0.2, 1.0, -0.15).normalized() if f < 36 else V(0.6, 0.6, -0.5).normalized()
        if f >= 56:
            tC = REST_TC["d"].lerp(V(0.6, 0.6, -0.5).normalized(), 1 - ss((f - 56) / 10.0)).normalized()
        kc = 9 if f < 56 else M.K_CONTACT + int(round(4 * (1 - ss((f - 56) / 10.0))))
        o["reach_d"] = (P, tC, 1.0, kc)
        o["rcurl_d"] = 2.2 if 16 <= f <= 50 else 1.0
        o["rl0_d"] = 25.0 * k_out
        o["rtilt_d"] = 90.0 if 16 <= f <= 50 else -65.0
    KS("sk_tako_ude", 70, {
        "yaw": [(0, 0), (10, -10), (18, 10), (36, -6), (46, 18), (70, 0)], "twist": [(0, 0), (10, -10), (18, 12), (46, 16), (70, 0)],
        "lean": [(0, 0), (10, -6), (18, 10), (36, -8), (46, 14), (70, 0)], "hz": [(0, 0), (18, -1.5), (36, 0.8), (46, -2.0), (70, 0)],
        "head": [(0, 0), (10, 8), (18, -8), (36, 10), (46, -12), (70, 0)], "head_yaw": [(0, 0), (18, 6), (46, 20), (70, 0)],
        "jaw": [(0, 2), (18, 22), (36, 14), (46, 34), (70, 2)], "hdz_R": [(0, 0), (18, 8), (46, 12), (70, 0)], "hdx_R": [(0, 0), (46, 6), (70, 0)],
        "curl": [(0, 18), (18, 70), (70, 18)], "tail_lift": [(0, 0), (18, 10), (46, -6), (70, 0)], "tail_wave": [(0, 1.5), (46, 3), (70, 1.5)]},
        release=18, releases=[18, 46], extra=tako_extra,
        notes="kol d: kare 18'de hedefi (0, 44, 6) yakalar (kol ucu 'tail_d_10..12' hedefi sarar), kare 36 havada, kare 46 sag-onde (18, 34, 0) yere carpar")

    # tako_bunshin: comelir, govdeden murekkep bulutu patlar (kare 14), geriye kacip alcalir (klonlari efekt / oyun birakir)
    def tb_extra(o, f):
        k = curve([(0, 0), (10, 0.3), (14, 1), (34, 1), (48, 0)], f)
        for tt in GROUND:
            o["gy_" + tt] = -6.0 * curve([(0, 0), (14, 0), (24, 1), (36, 1), (48, 0)], f)
    KS("sk_tako_bunshin", 48, {
        "hz": [(0, 0), (10, -3.0), (14, -2.0), (24, -3.5), (36, -3.0), (48, 0)], "hy": [(0, 0), (14, 0), (24, -5.0), (36, -5.0), (48, 0)],
        "lean": [(0, 0), (10, 18), (14, -10), (24, 14), (36, 12), (48, 0)], "head": [(0, 0), (10, -16), (14, 16), (24, -10), (48, 0)],
        "jaw": [(0, 2), (12, 30), (16, 30), (24, 6), (48, 2)], "hdx_R": [(0, 0), (10, -8), (14, 10), (24, 2), (48, 0)], "hdx_L": [(0, 0), (10, 8), (14, -10), (24, -2), (48, 0)],
        "hdz_R": [(0, 0), (10, 4), (14, 16), (24, 2), (48, 0)], "hdz_L": [(0, 0), (10, 4), (14, 16), (24, 2), (48, 0)],
        "curl": [(0, 18), (10, 80), (14, -5), (24, 60), (48, 18)], "spread": [(0, 0), (14, 14), (24, 0)],
        "tail_lift": [(0, 0), (10, -14), (14, 30), (24, -10), (48, 0)], "tail_spread": [(0, 0), (14, 24), (24, 0)], "tail_wave": [(0, 1.5), (14, 5), (48, 1.5)],
        "belly": [(0, 0), (10, 1.0), (14, 0)]}, release=14, extra=tb_extra,
        notes="murekkep bulutu govdeden kare 14 (efekt 'hips' / kok); govde kare 14-24 geriye-asagi kacar (klonlar kok cevresinde)")

    # sumi_nami: dogrulur, havadaki kollar ve kollar yukari (kare 20), hepsi one-asagi carpar (kare 28): onde murekkep tsunamisi
    def nami_extra(o, f):
        k = curve([(0, 0), (20, 1), (28, 0), (60, 0)], f)
        for tt in GROUND:
            o["gw_" + tt] = 1 - 0.7 * k
            o["tl_" + tt] = 40 * k
            o["gy_" + tt] = curve([(0, 0), (28, 0), (30, 3.0), (60, 3.0), (72, 0)], f)
    KS("sk_sumi_nami", 72, {
        "hz": [(0, 0), (12, -2.0), (20, 3.0), (28, -3.0), (50, -2.5), (72, 0)], "lean": [(0, 0), (12, 10), (20, -22), (28, 26), (50, 22), (72, 0)],
        "head": [(0, 0), (20, 26), (28, -14), (72, 0)], "jaw": [(0, 2), (20, 36), (28, 38), (50, 30), (72, 2)],
        "hdz_R": [(0, 0), (20, 34), (28, -3.6), (50, -3.6), (72, 0)], "hdz_L": [(0, 0), (20, 34), (28, -3.6), (50, -3.6), (72, 0)],
        "hdy_R": [(0, 0), (20, -6), (28, 12), (50, 12), (72, 0)], "hdy_L": [(0, 0), (20, -6), (28, 12), (50, 12), (72, 0)],
        "hdx_R": [(0, 0), (20, 4), (28, -4), (72, 0)], "hdx_L": [(0, 0), (20, -4), (28, 4), (72, 0)],
        "hpitch_R": [(0, 0), (20, -90), (28, 10), (72, 0)], "hpitch_L": [(0, 0), (20, -90), (28, 10), (72, 0)],
        "curl": [(0, 18), (20, -5), (28, 10), (72, 18)], "spread": [(0, 0), (20, 12), (28, 14), (72, 0)],
        "tail_lift": [(0, 0), (20, 34), (28, -34), (50, -30), (72, 0)], "tail_spread": [(0, 0), (20, 20), (28, -6), (72, 0)],
        "tail_wave": [(0, 1.5), (20, 3), (72, 1.5)], "shrug": [(0, 0), (20, 14), (28, 0)]}, release=28, breath=0.0, extra=nami_extra,
        notes="kollar + 8 kol one-asagi carpar kare 28: murekkep dalgasi onde 25 m'den kalkar, kare 28-70 ileri kosar")

    # hachi_ude: sekiz kol sirayla hedefin cevresine iner (kareler 16..58), yer yarilir
    TG = V(0.0, 40.0, 0.0)
    ORDER = ["d", "e", "c", "f", "b", "g", "a", "h"]
    HITS = [16 + 6 * i for i in range(8)]
    RING = {t: TG + V(13.0 * math.sin(math.radians(a)), 13.0 * math.cos(math.radians(a)), 0) for t, a in
            zip(ORDER, (-30, 30, -80, 80, -130, 130, -170, 170))}

    def hachi_extra(o, f):
        for t, fh in zip(ORDER, HITS):
            kind = M.TENT[t][1]
            L = M.TL[kind]
            kc = 10 if kind != "ground" else 9
            P_up = RING[t] * 0.55 + V(0, 0, 34.0)
            P_hit = RING[t] + V(0, 0, M.tent_radius(kc / M.N_TAIL) + 0.12)
            if f < fh - 12:
                continue
            if f <= fh - 5:
                k = ss((f - (fh - 12)) / 7.0)
                if kind == "ground":
                    P = REST_C[t].lerp(P_up, k); w = 1.0
                else:
                    P = P_up; w = k
            elif f <= fh:
                P = P_up.lerp(P_hit, ((f - (fh - 5)) / 5.0) ** 2); w = 1.0
            elif f <= 66:
                P = P_hit; w = 1.0
            else:
                k = ss((f - 66) / 12.0)
                if kind == "ground":
                    P = P_hit.lerp(REST_C[t], k); w = 1.0
                else:
                    P = P_hit + V(0, 0, 20 * k); w = 1.0 - k
            tC = (RING[t] - TG).normalized()
            tC = V(tC.x, tC.y, 0).normalized()
            o["reach_" + t] = (P, tC, w, kc)
            o["rcurl_" + t] = 0.6
            o["rl0_" + t] = 30.0 if kind != "ground" else 10.0
    KS("sk_hachi_ude", 80, {
        "hz": [(0, 0), (10, 2.0), (16, -2.0), (60, -2.0), (80, 0)], "lean": [(0, 0), (10, -12), (16, 14), (60, 12), (80, 0)],
        "head": [(0, 0), (10, 18), (16, -8), (60, -6), (80, 0)], "jaw": [(0, 2), (10, 30), (60, 30), (80, 2)],
        "hdz_R": [(0, 0), (10, 20), (16, -3.6), (60, -3.6), (80, 0)], "hdz_L": [(0, 0), (10, 20), (16, -3.6), (60, -3.6), (80, 0)],
        "hdy_R": [(0, 0), (10, -4), (16, 8), (60, 8), (80, 0)], "hdy_L": [(0, 0), (10, -4), (16, 8), (60, 8), (80, 0)],
        "hdx_R": [(0, 0), (16, -4), (80, 0)], "hdx_L": [(0, 0), (16, 4), (80, 0)], "curl": [(0, 18), (10, 80), (80, 18)],
        "head_roll": [(16, 0), (22, 2), (28, -2), (34, 2), (40, -2), (46, 2), (52, -2), (58, 0)]}, release=16, releases=HITS, breath=0.0, extra=hachi_extra,
        notes="kollar sirayla d,e,c,f,b,g,a,h hedef (0,40,0) cevresinde 13 m halkaya iner: kareler 16,22,28,34,40,46,52,58")

    # manjigatame: el muhur (avuclar birlesir), agizdan murekkep tukurur (kare 16) -> 3 sn muhur tutusu, kollar ileri uzanir
    KS("sk_manjigatame", 90, {
        "hdx_R": [(0, 0), (10, -16), (16, -15), (30, -6), (84, -6), (90, 0)], "hdx_L": [(0, 0), (10, 16), (16, 15), (30, 6), (84, 6), (90, 0)],
        "hdz_R": [(0, 0), (10, 22), (16, 22), (30, 16), (84, 16), (90, 0)], "hdz_L": [(0, 0), (10, 22), (16, 22), (30, 16), (84, 16), (90, 0)],
        "hdy_R": [(0, 0), (10, 4), (16, 6), (30, 16), (84, 16), (90, 0)], "hdy_L": [(0, 0), (10, 4), (16, 6), (30, 16), (84, 16), (90, 0)],
        "hpitch_R": [(0, 0), (10, -70), (30, -20), (90, 0)], "hpitch_L": [(0, 0), (10, -70), (30, -20), (90, 0)],
        "curl": [(0, 18), (10, 0), (30, 30), (84, 30), (90, 18)], "spread": [(0, 0), (30, 12), (84, 12), (90, 0)],
        "head": [(0, 0), (10, 8), (16, -12), (30, -8), (90, 0)], "jaw": [(0, 2), (12, 10), (16, 30), (24, 10), (84, 8), (90, 2)],
        "lean": [(0, 0), (16, 10), (30, 14), (84, 14), (90, 0)], "hz": [(0, 0), (16, -1.5), (84, -1.5), (90, 0)],
        "tail_lift": [(0, 0), (16, 14), (84, 14), (90, 0)], "tail_wave": [(0, 1.5), (30, 2.5), (90, 1.5)],
        "head_roll": [(30, 0), (50, 2), (70, -2), (84, 0)]}, release=16, breath=0.3,
        notes="agizdan murekkep kare 16 hedefe; muhur halkalari kare 30-90 (3 sn) hedefin cevresinde daralir; kollar ileri uzanip muhuru tutar")

    # hachimaki: yerdeki dort kol hedefi (0, 34, 8) cevreleyip sarar (kare 24), sikar (kare 30-60 nabiz), birakir
    HT = V(0.0, 34.0, 9.0)
    WRAP = {"c": (-1, 0), "d": (1, 1), "e": (-1, 1), "f": (1, 0)}

    def hm_extra(o, f):
        sq = curve([(0, 0), (24, 0), (30, 1), (36, 0.5), (42, 1), (48, 0.5), (54, 1), (62, 0), (72, 0)], f)
        for t, (side, lvl) in WRAP.items():
            k = curve([(0, 0), (8, 0), (24, 1), (62, 1), (72, 0)], f)
            if k <= 0:
                continue
            az = math.radians(M.TENT[t][0])
            ap = HT + V(5.5 * math.sin(az) * (1.0 - 0.15 * sq), -2.0 + 2.0 * math.cos(az), -2.0 + 3.0 * lvl)
            P = REST_C[t].lerp(ap, ss(k))
            tC = V(-math.cos(az), math.sin(az), 0.25 * (1 if lvl else -1)).normalized() * side
            o["reach_" + t] = (P, tC, 1.0, 8)
            o["rcurl_" + t] = 1.0 + 2.6 * ss(k)
            o["rtilt_" + t] = 80.0 * side
            o["rl0_" + t] = 18.0 * ss(k)
    KS("sk_hachimaki", 72, {
        "lean": [(0, 0), (12, -6), (24, 12), (62, 12), (72, 0)], "hz": [(0, 0), (24, -1.5), (62, -1.5), (72, 0)],
        "head": [(0, 0), (12, 10), (24, -10), (30, -14), (62, -10), (72, 0)], "jaw": [(0, 2), (24, 20), (30, 34), (42, 34), (54, 34), (72, 2)],
        "hdx_R": [(0, 0), (24, -8), (62, -8), (72, 0)], "hdx_L": [(0, 0), (24, 8), (62, 8), (72, 0)],
        "hdz_R": [(0, 0), (24, 14), (62, 14), (72, 0)], "hdz_L": [(0, 0), (24, 14), (62, 14), (72, 0)],
        "hdy_R": [(0, 0), (24, 6), (62, 6), (72, 0)], "hdy_L": [(0, 0), (24, 6), (62, 6), (72, 0)],
        "curl": [(0, 18), (24, 85), (72, 18)], "shrug": [(0, 0), (30, 12), (36, 6), (42, 12), (48, 6), (54, 12), (72, 0)],
        "tail_lift": [(0, 0), (24, 16), (62, 16), (72, 0)], "tail_wave": [(0, 1.5), (30, 3.5), (72, 1.5)]}, release=24, releases=[24, 30, 42, 54],
        breath=0.0, extra=hm_extra, notes="yerdeki 4 kol hedefi (0, 34, 9) sarar kare 24; sikma nabizlari kare 30, 42, 54; birakir kare 62-72")

    # sumi_bunshin: uc kez agizdan murekkep topu tukurur (kare 12, 20, 28): yere duser, klon olup kosar
    rel = [12, 20, 28]
    kh, kj, kl = [(0, 0), (6, 12)], [(0, 2), (6, 8)], [(0, 0), (6, -6)]
    for r in rel:
        kh += [(r - 2, 8), (r, -12), (r + 3, -4)]; kj += [(r - 2, 14), (r, 34), (r + 3, 20)]; kl += [(r - 2, -2), (r, 9), (r + 3, 4)]
    kh += [(40, 0)]; kj += [(40, 2)]; kl += [(40, 0)]
    KS("sk_sumi_bunshin", 40, {
        "head": kh, "jaw": kj, "lean": kl, "head_yaw": [(0, 0), (12, -14), (20, 0), (28, 14), (40, 0)],
        "belly": [(0, 0), (6, 1.0), (12, 0.5), (20, 0.3), (28, 0.0)], "hz": [(0, 0), (6, 0.5), (12, -1.2), (34, -1.2), (40, 0)],
        "hdz_R": [(0, 0), (6, 3), (40, 0)], "hdz_L": [(0, 0), (6, 3), (40, 0)], "curl": [(0, 18), (6, 60), (40, 18)],
        "tail_lift": [(0, 0), (12, 12), (40, 0)], "tail_wave": [(0, 1.5), (40, 2.5)]}, release=12, releases=rel,
        notes="3 murekkep topu agizdan: kareler 12, 20, 28 (bas -14 / 0 / +14 derece); toplar yere dusup klon olur")

    # tsuno_tsuki (Tsunoori): bas egilir, boynuzlar onde one atilir (kare 14 temas), sonra bas yukari savurur (kare 20: hedef havaya)
    def tsuno_extra(o, f):
        for tt in GROUND:
            o["gy_" + tt] = curve([(0, 0), (6, 0), (14, -7), (20, -7), (34, -7), (44, 0)], f) * (1.0 if tt in "de" else 0.7)
    KS("sk_tsuno_tsuki", 44, {
        "lean": [(0, 0), (8, -8), (14, 30), (20, 18), (32, 10), (44, 0)], "hy": [(0, 0), (8, -2.5), (14, 8.0), (20, 7.0), (34, 6.0), (44, 0)],
        "hz": [(0, 0), (8, 1.0), (14, -3.0), (20, -1.5), (44, 0)],
        "head": [(0, 0), (8, -10), (14, 30), (18, 26), (22, -28), (30, -20), (44, 0)], "jaw": [(0, 2), (14, 16), (22, 30), (44, 2)],
        "hdy_R": [(0, 0), (8, -6), (14, 12), (22, 6), (44, 0)], "hdy_L": [(0, 0), (8, -6), (14, 12), (22, 6), (44, 0)],
        "hdx_R": [(0, 0), (14, 4), (44, 0)], "hdx_L": [(0, 0), (14, -4), (44, 0)], "hdz_R": [(0, 0), (14, 5), (22, 12), (44, 0)], "hdz_L": [(0, 0), (14, 5), (22, 12), (44, 0)],
        "curl": [(0, 18), (14, 80), (44, 18)], "shrug": [(0, 0), (14, 14), (22, 4), (44, 0)],
        "tail_lift": [(0, 0), (14, -22), (22, 20), (44, 0)], "tail_wave": [(0, 1.5), (22, 3.5), (44, 1.5)]}, release=14, releases=[14, 22], extra=tsuno_extra,
        notes="boynuz temasi kare 14 (bas onunde ~ (0, 22, 30)), kare 22 bas yukari savurur: hedef havaya")

    # hachibi_kaiten: comelir, sekiz kol yana acilir, govde bir tur doner (kare 8-30), yakindakileri savurur
    def kaiten_extra(o, f):
        k = curve([(0, 0), (8, 1), (32, 1), (42, 0)], f)
        for tt in GROUND:
            o["gw_" + tt] = 1 - k
            o["tl_" + tt] = 12 * k
        spin = 360.0 * ss(min(1.0, max(0.0, (f - 8) / 22.0)))
        o["spin"] = spin
    KS("sk_hachibi_kaiten", 48, {
        "hz": [(0, 0), (8, -2.5), (30, -2.0), (42, 0)], "lean": [(0, 0), (8, 10), (30, 8), (42, 0)],
        "tail_spread": [(0, 0), (8, 30), (30, 30), (42, 0)], "tail_lift": [(0, 0), (8, -30), (30, -30), (42, 0)],
        "tail_curl": [(0, 0), (8, -0.6), (30, -0.6), (42, 0)], "tail_wave": [(0, 1.5), (8, 2.5), (48, 1.5)],
        "hdx_R": [(0, 0), (8, 10), (30, 10), (42, 0)], "hdx_L": [(0, 0), (8, -10), (30, -10), (42, 0)],
        "hdz_R": [(0, 0), (8, 12), (30, 12), (42, 0)], "hdz_L": [(0, 0), (8, 12), (30, 12), (42, 0)],
        "head": [(0, 0), (8, -10), (30, -8), (42, 0)], "jaw": [(0, 2), (8, 24), (30, 24), (42, 2)], "curl": [(0, 18), (8, 80), (42, 18)]},
        release=18, breath=0.0, extra=kaiten_extra,
        notes="kalca bir tur doner kare 8-30 (vurus araligi 12-28, en hizli kare 18); 8 kol yana yatay acik; sonunda ayni yone bakar")
