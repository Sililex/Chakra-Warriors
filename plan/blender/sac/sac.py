"""Yeni uzun anime saçları (2027-01-01, kullanıcı isteği). Kendi tasarımlarımız; her saç ön / arka / bağlı parçalardan oluşan tutam eğrileri.
Çıktı godot/data/sac_yeni.json: {"parca": {"Back/901": [tutam..]}, "takim": {"901": [parçalar]}} -> scripts/actors/vroid_hair.gd okur ve örer.
tutam: p noktalar, r dışa yön, w en, g en profili (kökten uca, 0..1), h sırt yüksekliği.
  tools/ext/blender-4.2.9-windows-x64/blender.exe -b --python plan/blender/sac/sac.py -- [resim]"""
import bpy, json, math, random, sys
from mathutils import Vector as V, Matrix
K = "D:/Naruto 3D Game/"
M = V((0, -.112, .008)); RX, RYU, RYD, RZF, RZB = .101, .112, .125, .108, .112
LK = [.35, .8, 1, 1, .92, .78, .55, .28, 0]            # kilit: kökte dar, ortada dolgun, uç sivri
DUZ = [.5, .9, 1, 1, 1, 1, .97, .9, .55]               # küt uç
YUK = V((0, 1, 0))


def kafa(az, el, lift=0.):
    """az: 0 ön, 90 sol(+x), 180 arka; el: 90 tepe -> nokta, normal"""
    a, e = math.radians(az), math.radians(el)
    d = V((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)))
    s = V((RX, RYU if d.y > 0 else RYD, RZF if d.z > 0 else RZB))
    n = V((d.x / s.x, d.y / s.y, d.z / s.z)); k = 1 / n.length
    p = M + d * k
    nn = V((d.x / s.x ** 2, d.y / s.y ** 2, d.z / s.z ** 2)).normalized()
    return p + nn * lift, nn


class Sac:
    def __init__(s, tohum):
        s.t = []; s.r = random.Random(tohum)

    def ekle(s, p, r, w, g=LK, h=.34):
        s.t.append({"p": [[round(c, 4) for c in q] for q in p], "r": [[round(c, 3) for c in q] for q in r], "w": round(w, 4), "g": g, "h": h})

    def kilit(s, az0, el0, az1, el1, boy, w, lift=.010, ac=.25, dalga=0., frek=1.5, faz=0., uc=0., yana=0., g=LK, h=.34, kafa_n=5, n=9, omuz=True, lift0=None):
        """kafadan akan tutam: (az0,el0) kökünden (az1,el1) çıkışına deriyi izler, sonra boy kadar düşer.
        ac: düşerken dışa açılma, dalga: yana salınım (m), uc: uçta dışa(+)/içe(-) kıvrılma, yana: +x yönünde savrulma"""
        P, R = [], []
        lift0 = lift * .5 if lift0 is None else lift0
        for i in range(kafa_n):
            t = i / (kafa_n - 1); u = t * t * (3 - 2 * t)
            p, nn = kafa(az0 + (az1 - az0) * u ** .8, el0 + (el1 - el0) * t, lift0 + (lift - lift0) * min(1, t * 1.6) + .004 * math.sin(t * math.pi))
            P.append(p); R.append(nn)
        if boy > 0:
            a = math.radians(az1); dis = V((math.sin(a), 0, math.cos(a))); yan = V((math.cos(a), 0, -math.sin(a)))
            d = (P[-1] - P[-2]).normalized(); q = P[-1].copy(); ad = boy / n
            for i in range(1, n + 1):
                t = i / n
                hedef = (V((0, -1, 0)) + dis * (ac * (1 - t) ** .7 + uc * max(0, t - .55) / .45) + V((yana, 0, 0)) * t).normalized()
                d = (d * .45 + hedef * .55).normalized()
                q = q + d * ad
                if omuz and q.y < -.27:                      # boyun altı: omzun / sırtın arkasında kal
                    k = min(1, (-.27 - q.y) / .10); kat_k = lift / .010
                    if dis.z < .35:
                        q.z = min(q.z, -.094 * k + q.z * (1 - k) - .006 * kat_k)
                dal = yan * (dalga * math.sin((t * frek + faz) * math.tau) * min(1, t * 2.5)) + dis * (dalga * .45 * math.cos((t * frek + faz) * math.tau) * min(1, t * 2.5))
                P.append(q + dal); R.append((dis + YUK * .15 + d * uc * -.4).normalized())
        s.ekle(P, R, w, g, h)

    def serbest(s, noktalar, w, merkez=None, g=LK, h=.34):
        """verilen noktalardan geçen tutam; dışa yön merkeze göre"""
        P = [V(q) for q in noktalar]; c = merkez or (M + V((0, -.05, 0)))
        R = []
        for q in P:
            m = V((c.x, q.y, c.z)) if q.y < -.15 else c
            R.append((q - m).normalized())
        s.ekle(P, R, w, g, h)


def tepe(s, az_lo, az_hi, el1=12, w=.050, adim=13, el0=86, lift=.0055):
    """başın üstünü örten katman (arka saçın altı)"""
    az = az_lo
    while az <= az_hi + .1:
        s.kilit(az if abs(az) > 1 else 1, el0, az, el1, .035, w, lift=lift, ac=.05, kafa_n=6, n=2, g=DUZ, h=.16)
        az += adim
    for k in range(18):                                         # tepe: ön ve arka saçın arası açık kalmasın
        s.kilit(k * 20, 89, k * 20, 48, 0, .052, lift=.0075, lift0=.0075, kafa_n=5, g=DUZ, h=.12)


def orgu(s, bas, yol, w, n):
    """örgü: eksen boyunca sırayla sağdan soldan binen dolgun kısa kilitler"""
    L = [V(q) for q in yol]
    def eg(t):
        x = t * (len(L) - 1); k = min(len(L) - 2, int(x)); f = x - k
        a, b, c, d = L[max(0, k - 1)], L[k], L[k + 1], L[min(len(L) - 1, k + 2)]
        return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    for k in range(n):
        t = k / n; sx = 1 if k % 2 else -1; c = eg(t); d = (eg(min(1, t + .05)) - eg(max(0, t - .05))).normalized()
        dis = V((0, 0, -1)); dis = (dis - d * dis.dot(d)).normalized(); x = d.cross(dis).normalized() * sx
        k2 = w * (1 - .45 * t); ad = (eg(1) - eg(0)).length / n
        for arka in (1, -1):                                    # ön ve arka yüz
            o = dis * arka
            P = [c - x * k2 * .15 + o * k2 * .18 - d * ad * .5, c + x * k2 * .42 + o * k2 * .40, c + x * k2 * .50 + o * k2 * .30 + d * ad * 1.0, c + x * k2 * .12 + o * k2 * .34 + d * ad * 2.0, c - x * k2 * .22 + o * k2 * .12 + d * ad * 2.7]
            s.ekle(P, [(o + x * .5).normalized(), (o + x * .7).normalized(), (o + x * .7).normalized(), o, (o - x * .3).normalized()], k2 * .85, [.5, .9, 1, .8, .35], .42)
    e = eg(1)
    for a in range(5):                                          # bağdan sonra püskül
        x = (a - 2) * .010
        s.serbest([e + V((x * .4, .01, 0)), e + V((x, -.03, -.004)), e + V((x * 1.5, -.07, -.002)), e + V((x * .9, -.115, .004))], .026, merkez=V((0, 0, .1)))


# ---------------------------------------------------------------- arka saçlar
def arka_ipek():
    """beline inen düz akan saç, üç katman; uçlar ince ince"""
    s = Sac(1); tepe(s, 78, 282)
    for kat, (boy, adim, w, lift) in enumerate([(.56, 11, .056, .008), (.47, 13, .048, .014), (.34, 15, .040, .020)]):
        az = 88 + kat * 5
        while az <= 272 - kat * 5:
            k = abs(az - 180) / 92
            s.kilit(az, 84 - kat * 5, az, -12, boy * (1 - .22 * k * k) * s.r.uniform(.88, 1.06), w * s.r.uniform(.85, 1.1), lift=lift, ac=.16, dalga=.006, frek=.8, faz=s.r.random())
            az += adim
    return s


def arka_dalga():
    """sırtın ortasına inen iri dalgalı dolgun saç"""
    s = Sac(2); tepe(s, 76, 284)
    for kat, (boy, adim, w, lift) in enumerate([(.46, 12, .060, .010), (.39, 14, .056, .020), (.27, 17, .048, .028)]):
        az = 84 + kat * 6
        while az <= 276 - kat * 6:
            s.kilit(az, 84 - kat * 5, az, -4, boy * s.r.uniform(.88, 1.05), w * s.r.uniform(.9, 1.12), lift=lift, ac=.42, dalga=.017, frek=1.45, faz=.12 * kat + s.r.uniform(-.06, .06), uc=.25, n=13)
            az += adim
    return s


def arka_yirtik():
    """kürek kemiğine inen katman katman kesik; uçlar dışa savrulan sivri kilitler"""
    s = Sac(3); tepe(s, 74, 286)
    for kat, (boy, adim, w, el, lift) in enumerate([(.33, 13, .054, -14, .008), (.22, 15, .056, -2, .016), (.13, 17, .054, 14, .022), (.07, 21, .048, 32, .026)]):
        az = 80 + kat * 7
        while az <= 280 - kat * 7:
            s.kilit(az, 74 - kat * 4, az + s.r.uniform(-5, 5), el, boy * s.r.uniform(.8, 1.12), w * s.r.uniform(.85, 1.1), lift=lift, ac=.45, uc=.75 + .2 * kat, yana=s.r.uniform(-.25, .25), h=.45, n=7)
            az += adim
    return s


def arka_kesme():
    """kalçaya inen, ucu dümdüz kesilmiş saray saçı"""
    s = Sac(4); tepe(s, 78, 282)
    for kat, (boy, adim, w, lift) in enumerate([(.60, 9, .050, .008), (.585, 11, .046, .015)]):
        az = 90 + kat * 4
        while az <= 270 - kat * 4:
            s.kilit(az, 84 - kat * 4, az, -12, boy, w, lift=lift, ac=.14, g=DUZ, h=.22, n=10)
            az += adim
    return s


def topla(s, cx, cy, cz, w=.048, adim=15, az_lo=62, az_hi=298):
    """saçı toplanma noktasına çeken başa yapışık tutamlar"""
    c = V((cx, cy, cz)); az = az_lo
    while az <= az_hi + .1:
        p0, n0 = kafa(az, -24 if abs(az - 180) < 72 else 4, .0005)
        P = [p0]; R = [n0]
        for i in range(1, 6):
            t = i / 6; q = p0.lerp(c, t); d = (q - M)
            a = math.degrees(math.atan2(d.x, d.z)); e = math.degrees(math.asin(max(-1, min(1, d.normalized().y))))
            k, nn = kafa(a, e, .003 + .009 * t); P.append(k.lerp(c, max(0, t - .7) / .3)); R.append(nn)
        P.append(c); R.append((c - M).normalized())
        s.ekle(P, R, w, [.5, .9, 1, 1, .9, .7, .5], .24); az += adim


def bagli_yuksek():
    """tepeye yakın toplanmış, dolgun ve kıvrılarak inen uzun at kuyruğu"""
    s = Sac(5); c = V((0, -.012, -.100)); tepe(s, 62, 298, el1=24, lift=.001); topla(s, *c)
    for k in range(-5, 6):                                      # önden geriye taranan üst
        p = [kafa(k * 11, 34, .004)[0], kafa(k * 10, 58, .012)[0], kafa(k * 7, 82, .014)[0], kafa(180 - k * 5, 66, .012)[0], c]
        s.serbest(p, .040, merkez=M, g=[.6, 1, 1, .9, .5], h=.24)
    for k in range(17):
        a = k / 17 * math.tau; x, y = math.cos(a) * .020, math.sin(a) * .020; u = s.r.uniform(.86, 1.08); d = .010 * math.sin(a * 2)
        s.serbest([c + V((x * .3, y * .3, .006)), c + V((x * 1.3, .024 + y, -.034)), c + V((x * 2.2, -.004 + y, -.074)), c + V((x * 2.7 + d, -.11 * u, -.104 + y * .6)), c + V((x * 2.8 + .012, -.23 * u, -.088 + y * .6)),
                   c + V((x * 2.5 - .004, -.34 * u, -.072 + y * .5)), c + V((x * 1.9 - .022, -.44 * u, -.082)), c + V((x * 1.1 - .010, -.53 * u, -.104))], .046 * s.r.uniform(.85, 1.1), merkez=c + V((0, 0, -.05)), h=.42)
    return s


def bagli_alcak():
    """ensede bağlanmış, omuzdan öne düşen uzun kuyruk"""
    s = Sac(6); c = V((.030, -.205, -.098)); topla(s, *c, az_lo=66, az_hi=294)
    tepe(s, 78, 282, el1=6, lift=.001)
    for k in range(13):
        a = k / 13 * math.tau; x, y = math.cos(a) * .013, math.sin(a) * .013; u = s.r.uniform(.88, 1.06)
        s.serbest([c + V((x * .4, y * .3, .004)), c + V((.030 + x, -.030 + y, -.022 + y)), c + V((.075 + x * 1.7, -.072 + y, -.006)), c + V((.096 + x * 1.9, -.120 * u, .075 + y)), c + V((.088 + x * 2.1, -.20 * u, .165 + y)),
                   c + V((.074 + x * 2, -.30 * u, .205 + y)), c + V((.066 + x * 1.3, -.39 * u, .212)), c + V((.060 + x * .6, -.46 * u, .208))], .036, merkez=c + V((.07, 0, .10)), h=.42)
    return s


def bagli_orgu():
    """sırttan inen tek kalın örgü"""
    s = Sac(7); c = V((0, -.190, -.104)); topla(s, *c, az_lo=66, az_hi=294); tepe(s, 78, 282, el1=6, lift=.001)
    orgu(s, c, [c + V((0, .012, .004)), c + V((0, -.08, -.020)), c + V((0, -.20, -.040)), c + V((0, -.32, -.052)), c + V((0, -.43, -.056))], .066, 17)
    return s


# ---------------------------------------------------------------- ön saçlar
def on_ortadan():
    """ortadan ayrılan perde kâhkül: yüzü çerçeveler, çene hizasında içe kıvrılır"""
    s = Sac(11)
    for sx in (-1, 1):
        for k, (az1, el1, boy, w) in enumerate([(7, 28, .016, .034), (17, 24, .040, .040), (28, 20, .070, .042), (39, 16, .098, .044), (52, 10, .125, .046), (65, 8, .150, .046), (79, 6, .165, .044)]):
            s.kilit(sx * 4, 80 - k * 2, sx * az1, el1, boy, w, lift=.014 + .002 * (k % 2), ac=.34, uc=-.5, omuz=False, kafa_n=7, n=6, dalga=.003 * sx)
    return s


def on_yana():
    """yandan ayrılıp karşı kaşın üstünden geçen uzun yatay kâhkül; gözler açıkta"""
    s = Sac(12)
    for k, (az1, el1, boy, w) in enumerate([(4, 27, .038, .042), (-10, 25, .042, .046), (-25, 22, .050, .048), (-40, 18, .064, .048), (-55, 14, .085, .046), (-70, 8, .120, .044)]):
        s.kilit(24, 80 - k, az1, el1, boy, w, lift=.016, ac=.18, yana=-.5, uc=.15, omuz=False, kafa_n=7, n=5)
    for az1, el1, boy in ((34, 20, .060), (50, 12, .100), (66, 8, .130)):
        s.kilit(26, 80, az1, el1, boy, .042, lift=.014, ac=.25, uc=-.3, omuz=False, kafa_n=7, n=5)
    return s


def on_sivri():
    """alına düşen sivri iri kilitler; aralarından kaşlar görünür"""
    s = Sac(13)
    for az1, el1, boy, w, y in ((-3, 20, .060, .036, .10), (-17, 24, .042, .040, -.15), (13, 24, .046, .038, .2), (-31, 21, .054, .042, -.3), (28, 21, .050, .042, .3), (-46, 16, .070, .042, -.3), (44, 16, .066, .042, .3), (-62, 10, .100, .040, -.15), (60, 10, .105, .040, .15), (-76, 8, .085, .040, 0), (75, 8, .085, .040, 0)):
        s.kilit(az1 * .3, 82, az1, el1, boy, w, lift=.018, ac=.35, uc=-.15, yana=y, omuz=False, kafa_n=6, n=4, h=.5)
    return s


def on_saray():
    """kaş üstünde dümdüz kesilmiş kâhkül, yanaklarda çeneye inen küt yan saçlar"""
    s = Sac(14)
    for k in range(-5, 6):
        s.kilit(k * 3, 84, k * 9.2, 22, .030, .034, lift=.014, ac=.05, omuz=False, kafa_n=6, n=3, g=DUZ, h=.2)
    for sx in (-1, 1):
        for az1 in (58, 67, 76):
            s.kilit(sx * 20, 80, sx * az1, 8, .150, .034, lift=.014, ac=.12, omuz=False, kafa_n=6, n=5, g=DUZ, h=.24)
    return s


def on_geri():
    """geriye taranmış alın; şakaktan iki ince uzun tel"""
    s = Sac(15)
    for k in range(-6, 7):
        P, R = [], []
        for i in range(6):
            t = i / 5; p, nn = kafa(k * 11 * (1 - t * .15) + (180 * 0), 26 + 62 * t, .004 + .014 * math.sin(min(1, t * 1.5) * math.pi / 2)); P.append(p); R.append(nn)
        s.ekle(P, R, .040, [.55, .9, 1, 1, .9, .7], .3)
    for sx in (-1, 1):
        s.kilit(sx * 26, 50, sx * 47, 16, .170, .020, lift=.012, ac=.34, uc=-.35, omuz=False, n=7, dalga=.005 * sx, frek=1)
        s.kilit(sx * 34, 48, sx * 58, 12, .130, .018, lift=.012, ac=.30, uc=-.2, omuz=False, n=6)
    for az, boy in ((-20, .055), (-9, .040), (14, .060)):       # alna dusen birkac tel: alin bombos kalmasin
        s.kilit(az * .6, 62, az, 24, boy, .020, lift=.020, ac=.30, yana=az * .008, omuz=False, n=5, h=.45)
    return s


# ---------------------------------------------------------------- erkek kesimleri (kendi tasarımımız)
SIV = [.55, 1, 1, .9, .68, .38, 0]


def diken(s, az, el, boy, w, yon, kalk=.5, h=.5, lift=.008):
    """başa yatık başlayıp yon'a akan, ucu kalkan uzun sivri kilit. kalk: uçta deriden açılma"""
    p, n = kafa(az, el, lift); y = V(yon).normalized(); d = (y - n * y.dot(n))
    d = d.normalized() if d.length > .05 else y
    P, R = [p - n * .006], [n]; q = p.copy()
    for i in range(1, 8):
        t = i / 7; m = q - M; nn = V((m.x / RX ** 2, m.y / RYU ** 2, m.z / RZB ** 2)).normalized()
        yat = (y - nn * y.dot(nn)); hedef = (yat * (1 - t * .5) + y * t * .6 + nn * kalk * t * 1.1).normalized()
        d = (d * .5 + hedef * .5).normalized(); q = q + d * boy / 7
        k, kn = kafa(math.degrees(math.atan2((q - M).x, (q - M).z)), math.degrees(math.asin(max(-1, min(1, (q - M).normalized().y)))), lift + .012 * t)
        if (q - k).dot(kn) < 0: q = k
        P.append(q.copy()); R.append((nn + y * -.1).normalized())
    s.ekle(P, R, w, SIV, h)


def arka_yele():
    """geriye ve aşağı savrulan, sırtın ortasında biten kabarık yele; üç boy iri kilit, sol yanı daha uzun"""
    s = Sac(21); tepe(s, 70, 290)
    for kat, (boy, adim, w, el, lift) in enumerate([(.34, 15, .066, -12, .010), (.25, 18, .068, 2, .024), (.16, 22, .064, 20, .034), (.09, 27, .056, 40, .036)]):
        az = 82 + kat * 7
        while az <= 278 - kat * 7:
            s.kilit(az, 80 - kat * 4, az + s.r.uniform(-4, 4), el, boy * s.r.uniform(.84, 1.1) * (1.14 if az < 180 else .92), w * s.r.uniform(.9, 1.1), lift=lift, ac=.62, uc=.40, yana=.16, dalga=.006, frek=.9, h=.5, n=8); az += adim
    return s


def arka_ruzgar():
    """ensede kısa; tepeden sola arkaya savrulan rüzgârlı uzun dikenler"""
    s = Sac(22); tepe(s, 66, 294, el1=-20, lift=.002)
    for el, adim, boy, w in ((82, 38, .17, .070), (60, 30, .165, .070), (36, 27, .145, .066), (12, 25, .115, .058), (-10, 24, .080, .048)):
        az = 76 + el * .1
        while az <= 286:
            a = math.radians(az); diken(s, az + s.r.uniform(-7, 7), el + s.r.uniform(-5, 5), boy * s.r.uniform(.75, 1.2), w * s.r.uniform(.85, 1.1), (math.sin(a) * .55 + .50, -.55 + el / 130, math.cos(a) * .6 - .2), kalk=s.r.uniform(.35, .75)); az += adim
    return s


def arka_topuz():
    """tepede sıkı savaşçı topuzu: kısa fırça uç, ensede dökülen birkaç tel"""
    s = Sac(23); c = V((0, .006, -.072)); tepe(s, 62, 298, el1=24, lift=.001); topla(s, *c)
    for k in range(-5, 6):
        s.serbest([kafa(k * 11, 34, .004)[0], kafa(k * 10, 60, .011)[0], kafa(k * 6, 84, .012)[0], c], .040, merkez=M, g=[.6, 1, 1, .6], h=.24)
    for k in range(11):
        a = k / 11 * math.tau; x, y = math.cos(a), math.sin(a); u = s.r.uniform(.8, 1.15)
        s.serbest([c, c + V((x * .012, .030, -.008 + y * .010)), c + V((x * .030, .052 * u, -.030 + y * .022)), c + V((x * .046, .050 * u, -.062 + y * .030))], .030, merkez=c, g=[.7, 1, .75, 0], h=.45)
    for az in (158, 172, 190, 205):
        s.kilit(az, -10, az, -24, .085 * s.r.uniform(.8, 1.2), .022, lift=.006, ac=.3, omuz=False, n=5)
    return s


def arka_yarim():
    """omza inen sert katlar; üst yarısı arkada küçük bir kuyrukta toplu"""
    s = Sac(24); tepe(s, 74, 286); c = V((0, -.045, -.118))
    for kat, (boy, adim, w, el, lift) in enumerate([(.215, 14, .056, -14, .008), (.150, 17, .056, -4, .016)]):
        az = 80 + kat * 7
        while az <= 280 - kat * 7:
            s.kilit(az, 70, az, el, boy * s.r.uniform(.85, 1.1), w, lift=lift, ac=.34, uc=.35, h=.45, n=6); az += adim
    for k in range(-5, 6):
        s.serbest([kafa(k * 20, 40, .016)[0], kafa(k * 21, 60, .021)[0], kafa(180 - k * 16 if k else 180, 58, .022)[0], c], .046, merkez=M, g=[.5, 1, .95, .5], h=.26)
    for k in range(8):
        a = k / 8 * math.tau; x, y = math.cos(a) * .012, math.sin(a) * .010; u = s.r.uniform(.8, 1.15)
        s.serbest([c, c + V((x, .006 + y, -.024)), c + V((x * 2.2, -.040 * u, -.044 + y)), c + V((x * 2.8, -.105 * u, -.036 + y))], .030, merkez=c + V((0, 0, .03)), g=[.6, 1, .8, 0], h=.45)
    return s


def arka_kisa_yan():
    """yanları ve ensesi başa yapışık kısa; yalnız tepe uzun, yana ve geriye yatık"""
    s = Sac(25); tepe(s, 62, 298, el1=-22, lift=.0005)
    for el, boy, adim in ((84, .15, 30), (62, .125, 27), (44, .095, 25)):
        az = 98
        while az <= 262:
            diken(s, az, el, boy * s.r.uniform(.85, 1.15), .058, (-.55, -.30, -.55), kalk=.32, h=.42); az += adim
    return s


def arka_ense():
    """kısa sert katlı arka, ensede ince uzun tek kuyruk"""
    s = Sac(26); tepe(s, 66, 294, el1=-22, lift=.002)
    for el, adim, boy, w in ((80, 40, .15, .068), (54, 31, .145, .066), (26, 27, .120, .060), (-2, 25, .085, .050)):
        az = 78
        while az <= 284:
            a = math.radians(az); diken(s, az + s.r.uniform(-6, 6), el + s.r.uniform(-5, 5), boy * s.r.uniform(.8, 1.15), w, (math.sin(a) * .5, -.9, math.cos(a) * .4), kalk=s.r.uniform(.3, .7)); az += adim
    c = kafa(180, -38, .004)[0]
    for k in range(6):
        a = k / 6 * math.tau; x, y = math.cos(a) * .007, math.sin(a) * .006
        s.serbest([kafa(180 + x * 1500, -18, .004)[0], c + V((x * .7, 0, -.002)), c + V((x, -.05, -.022 + y)), c + V((x * 1.8 + .006, -.13, -.040 + y)), c + V((x * 1.5 - .006, -.22, -.046 + y)), c + V((x * .5, -.30, -.050))], .022, merkez=c + V((0, 0, .1)), g=[.8, .9, 1, 1, .7, 0], h=.5)
    return s


def on_yele():
    """alından geriye akan uzun iri kilitler, iki şakakta öne düşen sivri tutam; yüz açık"""
    s = Sac(31)
    for el, liste, boy in ((27, (-58, -37, -15, 9, 31, 53), .17), (56, (-62, -30, 2, 34, 64), .16), (76, (-45, 0, 45), .15)):
        for az in liste:
            diken(s, az + s.r.uniform(-4, 4), el, boy * s.r.uniform(.85, 1.15), .060, (math.sin(math.radians(az)) * .55 + .10, .05, -.9), kalk=.55, h=.46, lift=.012)
    for az, boy in ((-30, .070), (-14, .050), (10, .062), (27, .080)):   # alna dusen sivri tutamlar
        s.kilit(az * .5, 74, az, 23, boy, .034, lift=.026, ac=.36, yana=az * .010, omuz=False, kafa_n=6, n=4, h=.5)
    for az, boy in ((-58, .13), (-70, .18), (60, .16), (73, .22)):
        s.kilit(az * .7, 62, az, 12, boy, .036, lift=.020, ac=.38, uc=.2, omuz=False, kafa_n=6, n=6, h=.5)
    return s


def on_ruzgar():
    """aynı yana savrulan dikenli kâhkül"""
    s = Sac(32)
    for az, boy, el in ((-60, .060, 14), (-42, .060, 23), (-25, .058, 26), (-8, .060, 27), (9, .062, 26), (26, .066, 24), (43, .072, 18), (60, .080, 10)):
        s.kilit(az - 30, 78, az, el, boy, .042, lift=.018, ac=.42, yana=.75, omuz=False, kafa_n=6, n=4, h=.5)
    for az in (-50, -25, 0, 25, 50):
        diken(s, az, 66, .135, .060, (.75, -.25, .45), kalk=.45, lift=.022)
    return s


def on_tarali():
    """tepeden tek yana taranmış uzun üst; öteki yan kısa"""
    s = Sac(33)
    for k, (az1, el1, boy) in enumerate([(18, 27, .030), (4, 25, .036), (-10, 24, .042), (-24, 23, .050), (-37, 21, .060), (-48, 21, .075), (-62, 14, .095)]):
        s.kilit(38, 74 - k, az1, el1, boy, .050, lift=.026 - k * .001, ac=.45, yana=-.45, uc=.25, omuz=False, kafa_n=7, n=5, h=.44)
    for az in (14, 30, 46):
        diken(s, az, 56, .130, .054, (-.75, .05, -.30), kalk=.40, lift=.020)
    return s


# ---------------------------------------------------------------- iki cinse de uyan kesimler (kendi tasarımımız)
def arka_kurt():
    """kurt kesimi: tepede kısa kabarık katlar, ensede incelen uzun uçlar"""
    s = Sac(41); tepe(s, 72, 288)
    for boy, adim, w, el, lift, ac in ((.24, 15, .050, -16, .006, .22), (.13, 17, .060, 2, .020, .50), (.095, 21, .062, 24, .032, .62)):
        az = 82
        while az <= 278:
            s.kilit(az, 80, az + s.r.uniform(-4, 4), el, boy * s.r.uniform(.82, 1.15), w, lift=lift, ac=ac, uc=.35, h=.48, n=7); az += adim
    return s


def arka_asimetrik():
    """bir yanı omza inen, öteki yana doğru kısalan küt"""
    s = Sac(42); tepe(s, 74, 286)
    for kat, lift in enumerate((.008, .018)):
        az = 80 + kat * 6
        while az <= 280 - kat * 6:
            u = (280 - az) / 200; s.kilit(az, 78, az, -8 + kat * 8, (.045 + .165 * u) * (1 - kat * .12), .054, lift=lift, ac=.16, uc=.75, h=.28, n=6); az += 13
    return s


def arka_yelpaze():
    """yanları yatık; tepeden enseye inen tek sıra iri yele"""
    s = Sac(43); tepe(s, 62, 298, el1=-22, lift=.0005)
    for el, boy, w in ((86, .15, .070), (68, .17, .074), (50, .18, .074), (32, .17, .070), (14, .15, .064), (-4, .12, .056)):
        for yan in (-13, 0, 13):
            diken(s, 180 + yan, el, boy * (1 if yan == 0 else .82) * s.r.uniform(.9, 1.1), w, (-yan * .010, -.55 + el / 110, -.70), kalk=.60, h=.5)
    return s


def arka_cift():
    """ensede iki yana ayrılmış, göğse doğru genişleyip sivrilen çift alçak kuyruk"""
    s = Sac(44); tepe(s, 64, 296, el1=-20, lift=.002)
    for yon in (-1, 1):
        c = kafa(180 + yon * 48, -24, .012)[0]
        for k in range(-3, 4):
            s.serbest([kafa(180 + yon * (4 + k * 3), 74 - abs(k) * 3, .010)[0], kafa(180 + yon * (22 + k * 9), 34, .013)[0], kafa(180 + yon * (40 + k * 4), 0, .012)[0], c], .046, merkez=M, g=[.6, 1, .9, .45], h=.26)
        for k in range(8):
            a = k / 8 * math.tau; x, y = math.cos(a) * .014, math.sin(a) * .012; u = s.r.uniform(.85, 1.12); d = -yon
            s.serbest([c, c + V((d * .018 + x, -.020, -.010 + y)), c + V((d * .034 + x * 2, -.095 * u, -.004 + y * 2)), c + V((d * .030 + x * 1.7, -.180 * u, .012 + y * 1.6)), c + V((d * .020 + x * .5, -.260 * u, .020))], .034, merkez=c + V((0, -.1, 0)), g=[.5, 1, 1, .7, 0], h=.45)
    return s


def arka_bulut():
    """çene hizasında kabarık dalgalı kısa"""
    s = Sac(45); tepe(s, 76, 284)
    for boy, adim, el, lift, ac in ((.120, 17, -10, .010, .35), (.125, 21, 14, .026, .42)):
        az = 80
        while az <= 282:
            s.kilit(az, 80, az + s.r.uniform(-5, 5), el, boy * s.r.uniform(.9, 1.1), .070, lift=lift, ac=ac, uc=.45, dalga=.007, frek=.9, h=.42, n=8); az += adim
    return s


def arka_yarim_topuz():
    """sırta inen hafif dalgalı uzun saç, üst yarısı arkada yuvarlak topuz"""
    s = Sac(46); tepe(s, 76, 284); c = kafa(180, 44, .034)[0]
    for boy, adim, el, lift in ((.36, 14, -12, .008), (.27, 18, 0, .018)):
        az = 82
        while az <= 278:
            s.kilit(az, 66, az, el, boy * s.r.uniform(.88, 1.08), .054, lift=lift, ac=.20, uc=.40, dalga=.008, frek=1.1, h=.4, n=9); az += adim
    for k in range(-5, 6):
        s.serbest([kafa(k * 18, 48, .016)[0], kafa(k * 20, 66, .020)[0], c], .046, merkez=M, g=[.6, 1, .5], h=.26)
    for k in range(9):
        a = k / 9 * math.tau; q = [c + V((math.cos(a + t * 1.9) * .030, math.sin(a + t * 1.9) * .030, .010 - t * .040)) * 1.0 for t in (0, .33, .66, 1)]
        s.serbest(q + [c + V((0, 0, -.036))], .030, merkez=c, g=[.7, 1, 1, .8, .3], h=.4)
    return s


# ---------------------------------------------------------------- üçüncü parti (kendi tasarımımız)
def katlar(s, liste, az_lo=80, az_hi=280, **ek):
    """(boy, adım, genişlik, çıkış açısı, kalkıklık) katmanları"""
    for boy, adim, w, el, lift in liste:
        az = az_lo
        while az <= az_hi:
            s.kilit(az, 78, az + s.r.uniform(-4, 4), el, boy * s.r.uniform(.88, 1.1), w, lift=lift, **ek); az += adim


def demet(s, c, yol, n=8, r=.013, w=.032, sivri=True):
    """bağdan çıkan dolgun kuyruk: yol = c'ye göre ara noktalar"""
    for k in range(n):
        a = k / n * math.tau; x, z = math.cos(a) * r, math.sin(a) * r; u = s.r.uniform(.90, 1.08); P = [V(c)]
        for i, q in enumerate(yol):
            t = (i + 1) / len(yol); e = (1 + math.sin(min(1, t * 1.25) * math.pi) * 1.1) * (1 - .55 * t)
            P.append(V(c) + V((q[0] + x * e, q[1] * (u if i else 1), q[2] + z * e)))
        s.serbest(P, w, merkez=V(c) + V((yol[-1][0] * .5, yol[-1][1] * .5, yol[-1][2] * .5)), g=[.55, 1, 1, .8, 0 if sivri else .6], h=.45)


def arka_selale():
    """uyluğa inen çok uzun saç, aşağıda gevşek bağla toplanıp yeniden açılır"""
    s = Sac(51); tepe(s, 76, 284); katlar(s, ((.40, 13, .056, -12, .008), (.33, 18, .054, 0, .018)), ac=.14, uc=-.30, h=.36, n=9)
    for k in range(-4, 5):                                      # sırttan bağa akan tutamlar
        u = k * .020; s.serbest([kafa(180 - k * 11, -4, .022)[0], V((u * 1.15, -.22, -.118)), V((u * .95, -.34, -.126)), V((u * .55, -.43, -.126)), V((u * .15, -.478, -.122))], .050, merkez=V((0, -.3, .1)), g=[.8, 1, 1, .8, .45], h=.36)
    demet(s, (0, -.470, -.120), [(0, -.05, -.012), (0, -.13, -.016), (0, -.21, -.014), (0, -.29, -.008)], n=9, r=.018, w=.040); return s


def arka_yan_orgu():
    """bir omuzdan öne inen kalın yan örgü"""
    s = Sac(52); tepe(s, 62, 298, el1=-20, lift=.002); c = kafa(128, -26, .010)[0]; topla(s, *c)
    orgu(s, c, [c + V((0, .01, 0)), c + V((.030, -.070, .020)), c + V((.030, -.160, .090)), c + V((.018, -.260, .125)), c + V((.010, -.340, .130))], .058, 14); return s


def arka_cift_orgu():
    """ensede ikiye ayrılan, sırta inen çift örgü"""
    s = Sac(53); tepe(s, 64, 296, el1=-20, lift=.002)
    for y in (-1, 1):
        c = kafa(180 + y * 42, -24, .010)[0]
        for k in range(-3, 4):
            s.serbest([kafa(180 + y * (4 + k * 3), 74 - abs(k) * 3, .010)[0], kafa(180 + y * (22 + k * 9), 34, .013)[0], kafa(180 + y * (36 + k * 4), 0, .012)[0], c], .046, merkez=M, g=[.6, 1, .9, .45], h=.26)
        orgu(s, c, [c + V((0, .01, 0)), c + V((-y * .012, -.08, -.022)), c + V((-y * .016, -.18, -.036)), c + V((-y * .012, -.29, -.040))], .046, 13)
    return s


def arka_kivircik():
    """omuz altına inen sarmal bukleler"""
    s = Sac(54); tepe(s, 76, 284); katlar(s, ((.235, 15, .044, -10, .012), (.190, 18, .046, 4, .026), (.130, 23, .046, 24, .036)), ac=.45, uc=.20, dalga=.013, frek=2.2, h=.5, n=13); return s


def arka_tuy():
    """kısa, tüy gibi ince katlı; uçlar enseye yatık"""
    s = Sac(55); tepe(s, 70, 290, el1=-14, lift=.002)
    for el, boy, adim in ((72, .120, 26), (46, .110, 20), (20, .095, 17), (-4, .070, 15)):
        az = 78
        while az <= 284:
            a = math.radians(az); diken(s, az + s.r.uniform(-4, 4), el, boy * s.r.uniform(.85, 1.15), .040, (math.sin(a) * .35, -1, math.cos(a) * .25), kalk=.14, h=.42); az += adim
    return s


def arka_ense_topuz():
    """ensede gevşek yuvarlak topuz, yanlarda kaçan teller"""
    s = Sac(56); tepe(s, 62, 298, el1=-18, lift=.002); c = kafa(180, -14, .030)[0]; topla(s, *c)
    for k in range(10):
        a = k / 10 * math.tau
        s.serbest([c + V((math.cos(a + t * 2.0) * .036, math.sin(a + t * 2.0) * .034, .016 - t * .048)) for t in (0, .33, .66, 1)] + [c + V((0, 0, -.038))], .034, merkez=c, g=[.7, 1, 1, .8, .3], h=.42)
    for az in (112, 138, 220, 246): s.kilit(az, 4, az, -20, .085 * s.r.uniform(.8, 1.2), .018, lift=.008, ac=.25, uc=-.3, omuz=False, n=6)
    return s


def arka_yan_kuyruk():
    """başın yanında yüksek, omza düşen tek kuyruk"""
    s = Sac(57); tepe(s, 62, 298, el1=-20, lift=.002); c = kafa(118, 42, .018)[0]; topla(s, *c)
    demet(s, c, [(.040, .020, -.012), (.070, -.050, -.020), (.072, -.160, -.010), (.050, -.270, .006)], n=9, r=.015, w=.036); return s


def arka_ice():
    """çene altında içe kıvrılan dolgun kısa küt"""
    s = Sac(58); tepe(s, 76, 284); katlar(s, ((.125, 12, .050, -8, .012), (.130, 15, .052, 8, .024)), ac=.42, uc=-1.5, g=DUZ, h=.28, n=8); return s


def arka_disa():
    """omuzda biten, uçları dışa kalkan katlı saç"""
    s = Sac(59); tepe(s, 76, 284); katlar(s, ((.195, 14, .052, -12, .010), (.135, 17, .056, 4, .022), (.085, 22, .056, 26, .032)), ac=.18, uc=1.5, h=.48, n=8); return s


def arka_uc_bag():
    """sırta inen tek kuyruk; üç yerden bağlı, her boğumu kabarık"""
    s = Sac(60); tepe(s, 62, 298, el1=-20, lift=.002); c = kafa(180, -6, .014)[0]; topla(s, *c)
    for i, (y, z) in enumerate(((0, 0), (-.105, -.030), (-.205, -.036))):
        demet(s, c + V((0, y, z)), [(0, -.030, -.012), (0, -.065, -.014), (0, -.100, -.008), (0, -.135, -.002)], n=8, r=.020 - i * .003, w=.034 - i * .003, sivri=i == 2)
    return s


def on_seyrek():
    """kaşa değen seyrek ince teller; yanlar yanağı çerçeveler"""
    s = Sac(61)
    for k in range(-6, 7): s.kilit(k * 3, 82, k * 7.5, 23, .046 + .006 * abs(k % 2), .026, lift=.016, ac=.14, yana=s.r.uniform(-.12, .12), omuz=False, kafa_n=6, n=4, h=.4)
    for y in (-1, 1):
        for az, boy in ((56, .095), (66, .130), (77, .155)): s.kilit(y * 20, 80, y * az, 10, boy, .032, lift=.016, ac=.24, uc=-.3, omuz=False, kafa_n=6, n=6, h=.4)
    return s


def on_perde():
    """tek gözün üstünü yarı örten uzun yan perde; öteki yan kulak arkasında"""
    s = Sac(62)
    for k, (az, el, boy, w) in enumerate(((20, 26, .030, .040), (6, 25, .044, .042), (-8, 24, .070, .044), (-22, 22, .100, .046), (-36, 19, .135, .046), (-51, 15, .160, .046), (-67, 10, .175, .044))): s.kilit(36, 78 - k, az, el, boy, w, lift=.018, ac=.26, yana=-.16, uc=-.35, omuz=False, kafa_n=7, n=6)
    for az, el in ((36, 24), (52, 16), (68, 10)): s.kilit(38, 80, az, el, .030, .044, lift=.012, ac=.10, omuz=False, kafa_n=7, n=3)
    return s


def on_capraz():
    """iki yana çapraz açılan iri tutamlar, ortada tek sivri uç"""
    s = Sac(63); s.kilit(0, 82, 1, 24, .060, .036, lift=.026, ac=.30, omuz=False, kafa_n=6, n=4, h=.5)
    for y in (-1, 1):
        for az, el, boy, sav in ((15, 25, .048, .55), (31, 22, .062, .6), (47, 17, .080, .5), (63, 11, .110, .3), (77, 8, .100, .1)): s.kilit(y * 5, 80, y * az, el, boy, .044, lift=.018, ac=.34, yana=y * sav, uc=.2, omuz=False, kafa_n=6, n=5, h=.5)
    return s


YAS = [.95, 1, .96, .84, .62, .34, 0]                       # kökte geniş, uçta ince


def savruk(s, az, el, boy, w, yon, egri, h=.30, lift=.010):
    """kafadan çıkıp hafif kavisle kıvrılan yassı tutam; egri: uca doğru eklenen yön"""
    p0, n0 = kafa(az, el, lift * .3); pa, na = kafa(az, el, lift)
    y = V(yon).normalized(); e = V(egri); d = (n0 * .35 + y * .65).normalized()
    P, R, q = [p0], [n0], pa.copy()
    for i in range(1, 7):
        t = i / 6; d = (d * .72 + (y + e * t).normalized() * .28).normalized(); q = q + d * boy / 6
        r = (na - d * na.dot(d)); r = r.normalized() if r.length > .15 else R[-1]
        P.append(q.copy()); R.append(r)
    s.ekle(P, R, w, YAS, h)


def on_hayal():
    s = Sac(71)
    # üç katman çapraz perçem: ayrım solda, sağ kaşı geçip gözün dışına iner
    for kat, (lift, liste) in enumerate((
            (.010, ((-8, 27, .034, .040), (-19, 24, .066, .044), (-31, 21, .104, .046), (-44, 17, .134, .046))),
            (.018, ((-3, 30, .034, .036), (-14, 27, .070, .038), (-26, 23, .112, .038), (-39, 19, .146, .036))),
            (.026, ((-10, 32, .058, .024), (-22, 27, .106, .026), (-34, 23, .140, .022))))):
        for az, el, boy, w in liste:
            s.kilit(24 - kat * 3, 80, az, el, boy, w, lift=lift, ac=.20, yana=-.34, uc=-.12, omuz=False, kafa_n=7, n=6, g=YAS, h=.30)
    # sol alın açık: kısa, geriye / dışa taranmış tutamlar
    for az, el, boy, w in ((16, 36, .026, .036), (31, 32, .036, .038), (46, 26, .050, .038), (60, 18, .070, .036)):
        s.kilit(30, 80, az, el, boy, w, lift=.012, ac=.35, yana=.55, omuz=False, kafa_n=7, n=5, g=YAS, h=.30)
    # yanlar: şakaktan çeneye ve omza, uçlar dışa
    for y, L in ((-1, ((58, 12, .135, .040), (69, 8, .190, .042), (80, 3, .235, .042), (64, 10, .165, .022), (75, 5, .120, .020))),
                 (1, ((66, 10, .120, .036), (76, 5, .180, .040), (86, 2, .220, .040), (71, 8, .150, .020)))):
        for k, (az, el, boy, w) in enumerate(L):
            s.kilit(y * 22, 78, y * az, el, boy, w, lift=.014 + .004 * (k % 2), ac=.16, uc=.95, omuz=False, kafa_n=7, n=8, g=YAS, h=.32)
    return s


def arka_hayal():
    s = Sac(72); tepe(s, 74, 286)
    # dört katman: en alt en uzun ve ortada toplanır, tepe noktası merkezin solunda (az 170 -> +x)
    for kat, (boy, adim, w, el, lift, ac, uc) in enumerate(((.47, 11, .046, -12, .008, .14, .10), (.37, 13, .048, -2, .016, .22, .30), (.26, 15, .048, 13, .024, .34, .55), (.155, 18, .046, 30, .031, .48, .80))):
        az = 82 + kat * 5
        while az <= 278 - kat * 5:
            k = (az - 168) / 95
            bb = boy * max(.42, 1 - .62 * k * k) * s.r.uniform(.86, 1.08)
            a = math.radians(az)
            s.kilit(az, 78 - kat * 7, az + s.r.uniform(-4, 4), el, bb, w * s.r.uniform(.85, 1.15), lift=lift, ac=ac, uc=uc * s.r.uniform(.5, 1.3), yana=-math.sin(a) * .22 * (kat < 2) + s.r.uniform(-.12, .12), g=YAS, h=.30, n=9)
            if s.r.random() < .55:                          # araya ince tutam
                s.kilit(az + adim * .5, 74 - kat * 7, az + adim * .5, el + 4, bb * s.r.uniform(.6, .9), w * .42, lift=lift + .005, ac=ac + .1, uc=uc * 1.4, yana=s.r.uniform(-.25, .25), g=YAS, h=.34, n=8)
            az += adim
    # tepe: yukarı ve geriye, düzensiz boy; iri / orta / ince karışık
    for sira, (el0, n, boy, w, yuk) in enumerate(((78, 7, .150, .036, .62), (60, 11, .135, .038, .46), (42, 13, .115, .036, .26), (26, 11, .100, .032, .02))):
        for k in range(n):
            az = -118 + 236 * (k + .5 * (sira % 2)) / (n - 1) + s.r.uniform(-9, 9)
            az = 180 + az                                        # arkadan iki yana; alın ortası perçeme kalır
            a = math.radians(az); x = math.sin(a)
            bb = boy * s.r.choice((.62, .8, 1, 1.12, 1.35)); ww = w * s.r.choice((.62, .85, 1, 1.15))
            savruk(s, az, el0 + s.r.uniform(-7, 7), bb, ww, (x * (.55 - .10 * sira) + .08 + s.r.uniform(-.16, .16), yuk - .14 * sira + s.r.uniform(-.14, .16), -.80), (x * .12 + s.r.uniform(-.2, .2), -.95, -.15), h=.5, lift=.008 + .003 * sira)
    for az, el, boy, w, x in ((34, 70, .150, .034, .25), (-38, 68, .120, .030, -.35), (12, 78, .135, .030, .10), (-14, 76, .105, .026, -.12), (58, 56, .125, .032, .45), (-62, 54, .145, .034, -.5)):
        savruk(s, az, el, boy, w, (x, .50, -.85), (x * .4, -.75, -.2), h=.5)
    return s


def orgu_hayal():
    s = Sac(73); c = kafa(97, -14, .024)[0]
    yol = [c, c + V((.012, -.060, .004)), c + V((.014, -.130, .008)), c + V((.010, -.200, .008))]
    orgu(s, c, yol, .027, 13)
    return s, yol[-1], (yol[-1] - yol[-2]).normalized()


def arka_hayal_tam():
    """arka + örgü + ucunda iki koyu metal halka (m: 1 -> oyunda saç rengi almaz, metal kalır)"""
    s = arka_hayal(); b, uc, yon = orgu_hayal(); s.t += b.t
    for t in s.t: t["h"] = round(max(.55, t["h"] * 1.7), 3)
    a = yon.cross(V((0, 0, 1))).normalized(); k = yon.cross(a)
    for ot in (.002, .018):
        d = [a * math.cos(i / 12 * math.tau) + k * math.sin(i / 12 * math.tau) for i in range(13)]
        s.ekle([uc - yon * ot + q * .0125 for q in d], d, .0135, [1, 1], .45); s.t[-1]["m"] = 1
    return s


def on_hayal_tam():
    s = on_hayal()
    for t in s.t: t["h"] = round(max(.55, t["h"] * 1.7), 3)
    return s


PARCA = {"Back/901": arka_ipek, "Back/902": arka_dalga, "Back/903": arka_yirtik, "Back/904": arka_kesme, "Back/905": bagli_yuksek, "Back/906": bagli_alcak, "Back/907": bagli_orgu,
         "Front/901": on_ortadan, "Front/902": on_yana, "Front/903": on_sivri, "Front/904": on_saray, "Front/905": on_geri,
         "Back/911": arka_yele, "Back/912": arka_ruzgar, "Back/913": arka_topuz, "Back/914": arka_yarim, "Back/915": arka_kisa_yan, "Back/916": arka_ense,
         "Front/911": on_yele, "Front/912": on_ruzgar, "Front/915": on_tarali,
         "Back/917": arka_kurt, "Back/918": arka_asimetrik, "Back/919": arka_yelpaze, "Back/920": arka_cift, "Back/921": arka_bulut, "Back/922": arka_yarim_topuz,
         "Back/923": arka_selale, "Back/924": arka_yan_orgu, "Back/925": arka_cift_orgu, "Back/926": arka_kivircik, "Back/927": arka_tuy, "Back/928": arka_ense_topuz,
         "Back/929": arka_yan_kuyruk, "Back/930": arka_ice, "Back/931": arka_disa, "Back/932": arka_uc_bag, "Front/923": on_seyrek, "Front/924": on_perde, "Front/925": on_capraz,
         "Front/933": on_hayal_tam, "Back/933": arka_hayal_tam}
TAKIM = {"901": ["Front/901", "Back/901"], "902": ["Front/902", "Back/902"], "903": ["Front/903", "Back/903"], "904": ["Front/904", "Back/904"],
         "905": ["Front/905", "Back/905"], "906": ["Front/902", "Back/906"], "907": ["Front/901", "Back/907"], "908": ["Front/903", "Back/905"],
         "911": ["Front/911", "Back/911"], "912": ["Front/912", "Back/912"], "913": ["Front/905", "Back/913"], "914": ["Front/903", "Back/914"], "915": ["Front/915", "Back/915"], "916": ["Front/912", "Back/916"],
         "917": ["Front/903", "Back/917"], "918": ["Front/902", "Back/918"], "919": ["Front/911", "Back/919"], "920": ["Front/904", "Back/920"], "921": ["Front/902", "Back/921"], "922": ["Front/901", "Back/922"],
         "923": ["Front/923", "Back/923"], "924": ["Front/924", "Back/924"], "925": ["Front/923", "Back/925"], "926": ["Front/902", "Back/926"], "927": ["Front/925", "Back/927"],
         "928": ["Front/923", "Back/928"], "929": ["Front/925", "Back/929"], "930": ["Front/924", "Back/930"], "931": ["Front/925", "Back/931"], "932": ["Front/924", "Back/932"], "933": ["Front/933", "Back/933"]}
P = {k: f().t for k, f in PARCA.items()}
json.dump({"parca": P, "takim": TAKIM}, open(K + "godot/data/sac_yeni.json", "w"), separators=(",", ":"))
for k in P: print("SAC", k, len(P[k]), "tutam")


def cr(p):
    q = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; o = []
    for i in range(1, len(q) - 2):
        for j in range(6):
            t = j / 6; a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [p[-1]]


if "resim" in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
    sc.render.resolution_x, sc.render.resolution_y = 2000, 1640
    def mat(c): m = bpy.data.materials.new("m"); m.diffuse_color = (*c, 1); return m
    mt, mk, mg, mb = mat((.9, .68, .52)), mat((.30, .15, .08)), mat((.15, .15, .2)), mat((.25, .3, .42))
    R = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    Y = json.load(open(K + "_tmp/sakal_yuz.json"))
    def koy(vs, fs, m, yer, don):
        me = bpy.data.meshes.new("m"); me.from_pydata([R @ V(v) for v in vs], [], fs); me.materials.append(m)
        for f in me.polygons: f.use_smooth = True
        o = bpy.data.objects.new("o", me); sc.collection.objects.link(o); o.location = yer; o.rotation_euler = (0, 0, don)
    yuz = [([(V(v) - V((0, .2263 - .0233 + 0, 0)) + V((0, 0, 0))) for v in y["v"]], [tuple(y["i"][k:k + 3]) for k in range(0, len(y["i"]), 3)], mt if "SKIN" in y["mat"] else mg) for y in Y]
    def elips(c, r, n=24):
        vs = [V(c) + V((r[0] * math.sin(t) * math.cos(f), r[1] * math.cos(t), r[2] * math.sin(t) * math.sin(f))) for t in (math.pi * i / 16 for i in range(17)) for f in (math.tau * j / n for j in range(n))]
        return vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(16) for j in range(n)]
    govde = [elips((0, -.112, .004), (.098, .108, .104)) + (mt,), elips((0, -.29, -.012), (.045, .09, .045)) + (mt,), elips((0, -.60, -.02), (.19, .27, .085)) + (mb,)]
    for q, (ad, ks) in enumerate([t for t in TAKIM.items() if "erkek" not in sys.argv or t[0] > "922"]):
        vs, fs = [], []
        for t in (x for k in ks for x in P[k]):
            c = cr([V(a) for a in t["p"]]); r = cr([V(a) for a in t["r"]]); n = len(c); b0 = len(vs); g = t["g"]
            for k in range(n):
                tg = (c[min(k + 1, n - 1)] - c[max(k - 1, 0)]).normalized(); rad = (r[k] - tg * r[k].dot(tg)).normalized(); sd = tg.cross(rad)
                x = k / (n - 1) * (len(g) - 1); i = min(len(g) - 2, int(x)); ww = t["w"] * .6 * (g[i] + (g[i + 1] - g[i]) * (x - i))
                vs += [c[k] - sd * ww, c[k] + rad * ww * t["h"], c[k] + sd * ww]
            for k in range(n - 1):
                for e in (0, 1): fs.append((b0 + 3 * k + e, b0 + 3 * k + 3 + e, b0 + 3 * k + 4 + e, b0 + 3 * k + 1 + e))
        for j, don in enumerate((0, math.radians(75), math.pi)):
            yer = ((q % 4) * 1.36 + j * .44, 0, -(q // 4) * 1.0)
            for a in yuz + govde + [(vs, fs, mk)]: koy(a[0], a[1], a[2], yer, don)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 5.45; cam.location = (2.48, -4, -.86); cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 2700, 1000
    sc.render.filepath = K + "_tmp/sac_on.png"; bpy.ops.render.render(write_still=True)
