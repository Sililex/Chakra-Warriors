"""önizleme sahneleri: kid -> [{'manken': [yer], 'olay': [(parça, kare, yer, yön, ölçek[, boy])], 'kam': [(göz, hedef)]}]
Blender ekseni: ileri +Y, yukarı +Z. Yapan (0,0,0), hedef (0,1.6,0) (oyundaki yerleşimin aynısı)."""
import math

F = (0, 1, 0)
UP = (0, 0, 1)
KAM3 = [((3.6, -2.2, 2.6), (0, .9, .9)), ((-2.6, 3.8, 2.0), (0, .8, 1.0)), ((.4, -1.6, 6.5), (0, .9, 0))]


def _hakke(kid, r, buyuk):
    o = [('alan', 0, (0, .8, .03), F, r), ('dalga', 3, (0, .8, .05), F, r * 1.5), ('el', 1, (.3, .45, 1.15), (0, .3, 1), 1.), ('el', 2, (-.3, .5, 1.25), (0, .3, 1), 1.)]
    for k, (x, z) in enumerate(((.05, 1.5), (-.12, 1.1), (.1, .85), (-.05, 1.3))):
        o.append(('avuc', 1 if k % 2 == 0 else 2, (x, 1.45, z), F, .7 + (128 if buyuk else 32) / 160))
    o.append(('serit', 0, (.3, .45, 1.15), (-.25, 1., .35), 1., (1, 1, 1.05)))
    o.append(('serit', 1, (-.3, .5, 1.25), (.18, .95, -.4), 1., (1, 1, 1.0)))
    if buyuk:
        for k in range(3):
            a = k * 2.1; o.append(('aslan', 1, (math.cos(a) * 1.4, 1.6 + math.sin(a) * 1.4, 1.2 + k * .3), (-math.cos(a), -math.sin(a), 0), 1.4))
    son = [('alan', 0, (0, .8, .03), F, r), ('son', 2, (0, 1.6, 1.1), F, 1.), ('dalga', 2, (0, .8, .05), F, r * 1.7)]
    return [dict(manken=[(0, 0), (0, 1.6)], olay=o, kam=KAM3), dict(olay=son, kam=KAM3[:2])]


SAHNE = {
    'hakke_sanjuni_sho': _hakke('hakke_sanjuni_sho', 4.5, False),
    'hakke_hyakunijuhachi_sho': _hakke('hakke_hyakunijuhachi_sho', 8.0, True),
    'hakke_hasangeki': [
        dict(manken=[(0, 0), (0, 1.8)], olay=[('el', 1, (.25, .45, 1.15), (0, .3, 1), 1.), ('topla', 1, (.25, .5, 1.15), F, 1.)], kam=[((2.6, -1.6, 2.0), (0, .6, 1.1))]),
        dict(olay=[('dev', 0, (0, 3.2, 1.1), F, 1.6), ('dev', 0, (0, 2.2, 1.1), F, .9), ('basinc', 2, (0, .9, 1.1), F, 1.), ('parilti', 1, (0, 1.8, 1.1), (0, -1, 0), 1.), ('moloz', 4, (0, 0, 0), F, 1.)],
             kam=[((5.5, -2.5, 3.0), (0, 4, 1.2)), ((-3.5, 9, 2.4), (0, 2, 1.2)), ((1.5, -3.0, 1.6), (0, 3, 1.3))]),
    ],
}
