"""Aile 5: mekanik / kola takılı aletler (Kara Kum, Boruto devri ninja aletleri, Kiri / Kumo aletleri). Bunlar oyunda çok parçalı
makine olarak kurulu (kutu, silindir, halka, yassı profil, tüp); hepsi kurgusal alet olduğundan biçim kaynağı oyunun kendi modeli +
anime kareleri (refs/<id>). Yöntem: oyun kodu çevrilir (gd2py) ve aynı parçalar Blender'da yeniden kurulur: yüksek kesit, pah
(ışık yakalayan kenar), gerçek PBR doku (çizik, pas, kir, yağ lekesi). Ölçü oyundakiyle birebir (vekil aynı işlemlerden)."""
import os
import wkit as W
import w_proc as P
from weapons_bl import finish_weapon

RF = "refs/"


def _srcs(*names):
    out = []
    for n in names:
        d = os.path.join(W.ROOT, "refs", n)
        if os.path.isdir(d):
            out += [RF + n + "/" + f for f in sorted(os.listdir(d)) if f.lower().endswith((".png", ".jpg", ".jpeg"))][:3]
        elif os.path.isfile(d):
            out.append(RF + n)
    return out


LEVELS = [(1.0, 2, True), (0.7, 1, True), (0.0, 1, True), (0.0, 1, False)]


def _count(body, A):
    import bpy
    coll = bpy.data.collections.new("_cnt")
    mat = bpy.data.materials.new("_cnt")
    ob = W.to_object(body, A, mat, coll, "_cnt")
    n = W.tri_count([ob])
    me = ob.data
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.materials.remove(mat); bpy.data.collections.remove(coll)
    return n


def budget(body):
    lo, hi = body.aabb()
    D = max(hi[k] - lo[k] for k in range(3))
    return 15000 if D > 1.0 else (8000 if D > 0.5 else 5000)


def gen(wid, notes, refs=(), hints=None, tex=None, plate_y=False, face_z=False, mb=None):
    mb = mb if mb is not None else P.wm_mb(wid)
    for up, seg, bev in LEVELS:
        P.UP = up
        P.ROUND_N = 3 if up > 0.5 else 2
        body, A, pr, info = P.realize(mb, wid, hints=hints, tex=tex)
        W.BEVEL = P.bevel_for(body) if bev else 0.0
        W.BEVEL_SEG = seg
        W.WELD = 1e-6
        n = _count(body, A)
        if n <= budget(body):
            break
    P.UP = 1.0
    W.SHARP_ANGLE = 62.0     # 6 kesitli silindir (60°) oyundaki gibi yumuşak gölgeli; kutu / plaka kenarları keskin
    try:
        finish_weapon(wid, body, A, pr, notes=notes + " | malzemeler: " + ", ".join(sorted(set(info["regions"].values()))),
                      sources=_srcs(*refs), plate_y=plate_y, face_z=face_z)
    finally:
        W.BEVEL = 0.0
        W.BEVEL_SEG = 2
        W.SHARP_ANGLE = 0.0
        W.WELD = 0.0


SPEC = {
    "tenro_doriru": ("Tenrō matkabı (kola takılı burgu): manşon + vida dişli uç", ("tenro_doriru",)),
    "tenro_doriru_k": ("Tenrō matkabı manşonu (dönmeyen parça)", ("tenro_doriru",)),
    "tenro_doriru_u": ("Tenrō matkabı burgu ucu (dönen parça)", ("tenro_doriru",)),
    "doriru_ude": ("mekanik matkap kol (Kara Kum kuklası kolu)", ("doriru_ude",)),
    "doriru_ude_g": ("matkap kol gövdesi", ("doriru_ude",)),
    "doriru_ude_e": ("matkap kol başı (dönen)", ("doriru_ude",)),
    "nobi_ude": ("uzayan kablo kol (geri sarılan kablo + pençe el)", ("nobi_ude",)),
    "nobi_ude_sap": ("uzayan kol makarası / sapı", ("nobi_ude",)),
    "nobi_ude_el": ("uzayan kolun pençe eli", ("nobi_ude",)),
    "hasami_kote": ("Kamikiri makas kolluk (iki ağızlı kesici)", ("hasami_kote",)),
    "hasami_kote_k": ("makas kolluk gövdesi", ("hasami_kote",)),
    "hasami_kote_a": ("makas kolluk ağzı (hareketli)", ("hasami_kote",)),
    "soha_kote": ("çift ağızlı bilek kolluğu", ("soha_kote",)),
    "enmaku_kote": ("duman perdesi bilek atıcısı", ("enmaku_kote",)),
    "shinobigote": ("shinobi kolluğu (zırhlı bilek koruyucu, mühür eli serbest)", ("shinobigote",)),
    "igne_tufegi": ("iğne tüfeği (Injection Shot / iğne keskin nişancı)", ("igne_tufegi",)),
    "kunai_hasshaki": ("kunai fırlatıcı (Boruto devri bilek tabancası)", ("kunai_hasshaki",)),
    "katoringu": ("Ao'nun bilek silahı (döner namlu, katoringu)", ("katoringu",)),
    "katoringu_namlu": ("katoringu döner namlu tamburu", ("katoringu",)),
    "nester": ("chakra neşteri (tıbbi kesici)", ("nester",)),
    "tsurukame": ("Tsuru-Kame (turna-kaplumbağa kalkan aleti)", ("tsurukame",)),
    "tsurukame_kirik": ("Tsuru-Kame kırık hali", ("tsurukame",)),
    "jidanda": ("Jidanda (Ōnoki'nin çekici / damga topuzu)", ("jidanda",)),
    "jidanda_sap": ("Jidanda sapı", ("jidanda",)),
    "jidanda_top": ("Jidanda başı", ("jidanda",)),
    "jidanda_acik": ("Jidanda açılmış başı", ("jidanda",)),
    "dako": ("Dako (balık / ahtapot çapası, Kiri yedi kılıcı dışı alet)", ("dako",)),
    "dako_sap": ("Dako sapı", ("dako",)),
    "dako_bas": ("Dako başı", ("dako",)),
    "kyomei_supika": ("Kyōmei hoparlörü (yankı hoparlörü, ses dalgası silahı)", ("kyomei_supika",)),
    "kyomei_plaka": ("Kyōmei hoparlör plakası", ("kyomei_supika",)),
    "bilek_senbon": ("bilek senbon atıcısı", ("bilek_senbon",)),
    "bilek_senbon_k": ("bilek senbon atıcısı gövdesi", ("bilek_senbon",)),
    "kuwa": ("kuwa (çapa)", ("kuwa",)),
    "naitosodo": ("Knight Sword (uzayan şövalye kılıcı)", ("naitosodo",)),
    "naitosodo_uzun": ("Knight Sword uzamış hali", ("naitosodo",)),
    "mateki": ("mateki (Tayuya'nın şeytan flütü): flüt, iki bilezik, üfleme deliği, 7 parmak deliği", ("mateki", "tayuya")),
}

BUILDERS = {}
for _k, (_n, _r) in SPEC.items():
    BUILDERS[_k] = (lambda k=_k, n=_n, r=_r: gen(k, n, r))
