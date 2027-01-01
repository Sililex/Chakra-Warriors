# köy köy halk (2026-12-27 kullanıcı: "boş npcler her köye özel olsun, hepsi konoha tarzı olmasın"). Kaynak: refs/halk/sayfa_*.jpg
# Suna: Chiyo / Ebizō / Matsuri (sarık, boyunluk) · Kiri: Chōjūrō / Yamame (kaburgalı yaka, yelek, çizgili tozluk) · Kumo: Dodai / Karui (bere, omuz kanadı, kolsuz)
# Iwa: Akatsuchi / Kitsuchi (bandana, kalın atkı, tek kol) · Ame: Fuyō / Suiren / Ajisai (yağmur pelerini, maske) · Nami: Tazuna / Tsunami / Inari (havlu, kova şapka, tulum) · Taki: Shibuki / Himatsu
# 'k1' köyün kumaşı, 'k2' ikinci kumaş, onaltılık = sabit renk.   ek: sırayla eklenen parçalar (ozel.py)
def _t(beden, sac, alt, hem, kol, yaka, *ek, **k): return dict(beden=beden, sac=(sac, None) if sac else None, giysi='ozel', alt=alt, hem=hem, kol=kol, yakasi=yaka, ek=ek, **k)
A_, B_, C_, F1, M_ = 'AvatarSample_A', 'AvatarSample_B', 'AvatarSample_C', 'VR_F1', 'HairSample_Male'
YAS = dict(kambur=1, baston=1, boy=.93); COC = dict(kucuk=1, boy=.66, bas=1.28)
HALK = {
 'suna': {
  'k_kimono': _t('fem', None, None, (.09, .17, .15, 'k1'), ('genis', 1.), None, ('ortu', 'k2'), ('kemer', .07, .10, '8a5a34'), ('serit_on', 'k2')),
  'k_onluk': _t('fem', A_, None, (.22, .155, .135, 'k1'), ('genis', .75), 'v', ('sarik', 'k2'), ('cowl', 'k2', 0), ('onluk', 'a9744a'), ('kemer', .08, .14, '7d4a30')),
  'k_genc': _t('fem', F1, ('salvar', 'k2'), (.62, .175, .155, 'k1'), ('dar', .4), None, ('cowl', 'k2', 1), ('kemer', .05, .10, '6e4a3a'), ('kolluk', 'e6dcc4', 'cdbb98')),
  'e_kimono': _t('masc', None, None, (.10, .165, .145, 'k1'), ('genis', 1.), 'v', ('sarik', 'k2'), ('ense', 'k2'), ('kemer', .05, .12, 'k2')),
  'e_isci': _t('masc', C_, ('salvar', 'k2'), (.80, .18, .155, 'k1'), ('dar', .2), None, ('sarik', 'e6dcc4'), ('cowl', 'k2', 0), ('kemer', .06, .13, '7d4a30'), ('kolluk', 'e6dcc4', 'cdbb98')),
  'e_tuccar': _t('masc', None, None, (.12, .16, .14, 'k2'), ('genis', 1.), None, ('yelek', 'k1', .38, .075), ('sarik', 'k1'), ('ense', 'k1'), ('cowl', 'k2', 0), ('kemer', .05, .11, '6e4a3a'), sirt=1),
  'yasli': _t('masc', None, None, (.12, .16, .14, 'k1'), ('genis', 1.), None, ('sarik', 'efe8d6'), ('cowl', 'k2', 0), ('sakal',), ('kemer', .05, .10, 'k2'), **YAS),
  'cocuk': _t('masc', M_, ('salvar', 'k2'), (.70, .17, .15, 'k1'), ('dar', .4), None, ('cowl', 'k2', 1), ('kemer', .02, .06, '7d4a30'), **COC)},
 'kiri': {
  'k_kimono': _t('fem', A_, None, (.32, .15, .13, 'k1'), ('dar', 1.), 'balikci', ('panco', 'k2', .30, 0), ('tozluk', 'c9d0d2', '4a5560'), ('kemer', .07, .11, '39454f')),
  'k_onluk': _t('fem', B_, None, (.36, .155, .14, 'k1'), ('dar', .75), 'balikci', ('onluk', 'dfe4e6'), ('basortu', 'k2'), ('kolluk', 'c9d0d2', '4a5560'), ('tozluk', 'c9d0d2', '4a5560')),
  'k_genc': _t('fem', F1, None, (.50, .17, .15, 'k2'), ('dar', 1.), 'balikci', ('yelek', 'k1', .84, .05), ('tozluk', 'c9d0d2', '4a5560'), ust_renk='c3cccb'),
  'e_kimono': _t('masc', C_, ('dar', 'k2'), (.86, .165, .14, 'e4e8ea'), ('dar', 1.), 'dik', ('yelek', 'k1', .83, .028), ('kemer', .0, .035, '2f3a44')),
  'e_isci': _t('masc', M_, ('dar', 'k2'), (.84, .165, .14, 'k1'), ('dar', .75), 'balikci', ('tulum', 'k2'), ('kova', 'k2'), ('cizme', '2f3a44')),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.86, .165, .14, 'c3cccb'), ('dar', 1.), 'balikci', ('yelek', 'k1', .36, .06), ('kolustu', 'k1'), ('bere', 'k1'), ('tozluk', 'c9d0d2', '4a5560'), sirt=1),
  'yasli': _t('masc', None, None, (.12, .155, .135, 'k1'), ('genis', 1.), 'v', ('atkilik', 'b59a45'), ('kemer', .05, .10, '39454f'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.84, .165, .14, 'k1'), ('dar', 1.), 'balikci', ('tozluk', 'c9d0d2', '4a5560'), **COC)},
 'kumo': {
  'k_kimono': _t('fem', A_, None, (.18, .165, .145, 'k1'), ('dar', .2), 'dik', ('kanat', 'k1'), ('kemer', .05, .19, 'k2'), topuz=1),
  'k_onluk': _t('fem', B_, None, (.30, .16, .14, 'k1'), ('dar', .4), 'dik', ('onluk', 'efe9dc'), ('bandana', 'e8e3d6'), ('kemer', .08, .16, 'k2')),
  'k_genc': _t('fem', F1, ('dar', 'k2'), (.72, .17, .15, 'k1'), ('dar', .2), 'dik', ('kanat', 'k1'), ('kemer', .05, .15, 'e8e3d6'), ('capraz', 'f1ece0')),
  'e_kimono': _t('masc', C_, ('dar', 'k2'), (.60, .18, .155, 'k1'), ('genis', 1.), 'v', ('kemer', .03, .17, 'k2'), ('capraz', 'f1ece0')),
  'e_isci': _t('masc', M_, ('salvar', 'k2'), (.90, .165, .14, 'k1'), ('dar', .2), None, ('kemer', .0, .13, 'e8e3d6'), ('capraz', 'f1ece0'), ('kolluk', 'f1ece0', 'cfc6b2'), bant=1),
  'e_tuccar': _t('masc', None, ('dar', 'k2'), (.52, .18, .155, 'k1'), ('dar', 1.), 'dik', ('bere', 'k1'), ('panco', 'e8e3d6', .26, 0), ('kemer', .05, .10, '4a3b33'), ('capraz', 'f1ece0'), sirt=1),
  'yasli': _t('masc', None, None, (.14, .16, .14, 'k1'), ('genis', 1.), 'dik', ('bere', 'k2'), ('sakal',), ('kemer', .03, .15, 'k2'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.84, .165, .14, 'k1'), ('dar', .2), 'dik', ('kemer', .0, .06, 'e8e3d6'), ('bandana', 'e8e3d6'), **COC)},
 'iwa': {
  'k_kimono': _t('fem', A_, None, (.16, .16, .14, 'k1'), ('tek', 1.), 'v', ('cowl', 'd8a03c', 0), ('kemer', .07, .15, '4f3528'), topuz=1),
  'k_onluk': _t('fem', B_, None, (.26, .16, .14, 'k1'), ('dar', .75), 'v', ('onluk', '7a5238'), ('bandana', '7c2c34'), ('kemer', .08, .13, '4f3528')),
  'k_genc': _t('fem', F1, ('salvar', 'k2'), (.68, .175, .155, 'k1'), ('tek', 1.), 'v', ('kemer', .05, .13, '4f3528'), ('bandana', '7c2c34')),
  'e_kimono': _t('masc', None, ('salvar', 'k1'), (.62, .19, .165, 'k1'), ('dar', 1.), None, ('yelek', 'k2', .66, .05), ('cowl', 'd8a03c', 1), ('bandana', '7c2c34'), ('kemer', .03, .10, '4f3528')),
  'e_isci': _t('masc', C_, ('salvar', 'k2'), (.84, .17, .145, 'k1'), ('dar', .2), None, ('onluk', '7a5238'), ('bandana', '7c2c34'), ('kolluk', 'd1b48a', 'a88a62'), ('cizme', '4a352a')),
  'e_tuccar': _t('masc', C_, ('salvar', 'k2'), (.64, .18, .155, 'k1'), ('tek', 1.), 'v', ('yelek', '6a4a38', .60, .07), ('kemer', .03, .11, 'd8a03c'), kasa=1, sirt=1),
  'yasli': _t('masc', None, None, (.16, .165, .145, 'k1'), ('genis', 1.), 'dik', ('atkilik', 'd8b04a'), ('sakal',), ('kemer', .05, .10, '4f3528'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.80, .17, .15, 'k1'), ('tek', 1.), 'v', ('kemer', .0, .05, 'd8a03c'), ('bandana', '7c2c34'), **COC)},
 'ame': {
  'k_kimono': _t('fem', A_, None, (.14, .15, .13, 'k2'), ('dar', 1.), 'dik', ('pelerin', 'k1', .42), kasa=1),
  'k_onluk': _t('fem', B_, ('dar', 'k2'), (.56, .165, .145, 'k1'), ('dar', .75), 'dik', ('onluk', '6a7076'), ('kemer', .07, .11, '2b2a38'), ('basortu', 'k2'), ('cizme', '2b2a30')),
  'k_genc': _t('fem', F1, ('capri', 'k2'), (.74, .165, .145, 'k1'), ('dar', 1.), 'dik', ('atkilik', '4a3150'), ('kemer', .03, .09, '8a5a34'), ('canta', '8a5a34')),
  'e_kimono': _t('masc', None, ('dar', 'k2'), (.80, .165, .14, 'k2'), ('dar', 1.), 'dik', ('pelerin', 'k1', .46), ('kukuleta', 'k1'), ('maske',), ('cizme', '2b2a30')),
  'e_isci': _t('masc', M_, ('dar', 'k1'), (.84, .165, .14, 'k1'), ('dar', .75), 'dik', ('kemer', .0, .05, '8a5a34'), ('canta', '8a5a34'), ('maske',), ('bandana', 'k2'), ('kolluk', '4a4e54', '2f3238'), ('cizme', '2b2a30')),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.50, .165, .145, 'k2'), ('dar', 1.), 'dik', ('pelerin', 'k1', .34), ('maske',), ('cizme', '2b2a30'), kasa=1),
  'yasli': _t('masc', None, None, (.16, .15, .13, 'k2'), ('dar', 1.), 'dik', ('pelerin', 'k1', .62), ('sakal',), kasa=1, **YAS),
  'cocuk': _t('masc', None, ('sort', '2b2a38'), (.80, .165, .14, 'k2'), ('dar', 1.), None, ('pelerin', 'c9a545', .66), ('kukuleta', 'c9a545'), ('cizme', '2b2a30'), **COC)},
 'yu': {
  'k_kimono': _t('fem', A_, None, (.10, .15, .13, 'k1'), ('genis', 1.), 'v', ('kemer', .09, .21, 'k2', 1), ('benek', 'f6efe2'), topuz=1),
  'k_onluk': _t('fem', A_, None, (.16, .15, .13, 'k1'), ('genis', .75), 'v', ('onluk', 'f6f1e6'), ('kemer', .09, .20, 'k2', 1), ('tasuki', 'b8433a'), topuz=1),
  'k_genc': _t('fem', F1, None, (.40, .16, .14, 'k1'), ('genis', .75), 'v', ('kemer', .08, .15, 'k2', 1), ('havlu', 'f4f1ea'), ('benek', 'f6efe2')),
  'e_kimono': _t('masc', C_, None, (.22, .15, .13, 'k1'), ('genis', 1.), 'v', ('kemer', .05, .10, 'k2'), ('havlu', 'f4f1ea'), ('etekucu', 'f4f1ea')),
  'e_isci': _t('masc', M_, ('sort', 'e9e4d8'), (.70, .185, .16, 'k1'), ('genis', .75), 'v', ('kemer', .05, .09, 'f4f1ea'), ('etekucu', 'f4f1ea'), bant=1),
  'e_tuccar': _t('masc', C_, None, (.18, .15, .13, 'k2'), ('genis', 1.), 'v', ('yelek', 'k1', .42, .06), ('kolustu', 'k1'), ('kemer', .05, .10, '4a4038'), kasa=1, sirt=1),
  'yasli': _t('masc', None, None, (.22, .15, .13, 'k1'), ('genis', 1.), 'v', ('tenugui', 'f4f1ea'), ('sakal',), ('kemer', .05, .10, 'k2'), ('havlu', 'dfe8ea'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k1'), (.76, .18, .155, 'k1'), ('genis', .4), 'v', ('kemer', .0, .04, 'f4f1ea'), ('tenugui', 'f4f1ea'), **COC)},
 'nami': {
  'k_kimono': _t('fem', A_, None, (.16, .165, .145, 'k2'), ('dar', .4), 'v', ('kemer', .06, .10, '6b4a34'), ust_renk='e0a3a8'),
  'k_onluk': _t('fem', B_, None, (.30, .17, .15, 'k1'), ('dar', .4), 'v', ('onluk', 'efe9dc'), ('hasir', 'd9b96f'), ('kemer', .08, .12, '6b4a34')),
  'k_genc': _t('fem', F1, None, (.50, .175, .155, 'k2'), ('dar', .4), None, ('havlu', 'f4f1ea'), ('kemer', .06, .09, '6b4a34'), ust_renk='k1'),
  'e_kimono': _t('masc', C_, ('capri', 'k2'), (.76, .185, .16, 'k1'), ('genis', .75), 'v', ('kemer', .04, .09, 'd8cdb4'), bant=1),
  'e_isci': _t('masc', M_, ('salvar', 'k2'), (.86, .17, .145, 'k1'), ('dar', .2), None, ('havlu', 'f4f1ea'), ('kemer', .0, .04, '5a4030'), ('cizme', '4a3a2e')),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.84, .165, .14, 'k1'), ('dar', .75), None, ('tulum', 'k2'), ('kova', 'e4e0d2'), ('cizme', '3a444a')),
  'yasli': _t('masc', None, ('capri', 'k2'), (.84, .17, .145, 'k1'), ('dar', .2), None, ('havlu', 'f4f1ea'), ('sakal',), ('kemer', .0, .05, '5a4030'), kasa=1, **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.84, .165, .14, 'efe6cc'), ('dar', .4), None, ('tulum', 'k2'), ('kova', 'f0efe8', '35588c'), **COC)},
 'taki': {
  'k_kimono': _t('fem', A_, None, (.12, .16, .14, 'k1'), ('genis', 1.), 'dik', ('kemer', .06, .14, 'k2'), ('atkilik', 'k2')),
  'k_onluk': _t('fem', B_, None, (.34, .16, .14, 'k1'), ('dar', .75), 'dik', ('onluk', 'e6e4d2'), ('basortu', 'k2'), ('kemer', .08, .13, '3c4a4a')),
  'k_genc': _t('fem', F1, None, (.56, .175, .155, 'k2'), ('dar', .4), 'dik', ('kemer', .05, .11, '8a5a34'), ('kolluk', 'f0efe8', 'cfd4cc'), ust_renk='k1'),
  'e_kimono': _t('masc', B_, ('dar', 'k2'), (.42, .165, .145, 'k1'), ('genis', 1.), 'dik', ('cowl', 'k2', 1), ('kemer', .04, .11, '5a3a5c')),
  'e_isci': _t('masc', M_, ('capri', 'k2'), (.76, .175, .15, 'k1'), ('dar', .4), 'v', ('bandana', 'k2'), ('kemer', .03, .09, '6b4a34'), ('kolluk', 'e6e4d2', 'c4c2ae')),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.56, .17, .15, 'k1'), ('dar', 1.), 'dik', ('mino', '8fa06a', .50), ('kemer', .04, .10, '6b4a34'), kasa=1, sirt=1),
  'yasli': _t('masc', None, None, (.14, .16, .14, 'k1'), ('genis', 1.), 'dik', ('atkilik', 'k2'), ('sakal',), ('kemer', .05, .10, '6b4a34'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.80, .17, .145, 'k1'), ('dar', 1.), None, ('cowl', 'k1', 0), **COC)},
 'kusa': {
  'k_kimono': _t('fem', A_, ('salvar', 'k2'), (.74, .175, .155, 'k1'), ('genis', .75), 'v', ('onluk', 'k2'), ('hasir', 'd9b96f'), ('kemer', .06, .11, '5a4a34'), ('benek', 'e6ecd2')),
  'k_onluk': _t('fem', B_, ('salvar', 'k2'), (.66, .175, .155, 'k1'), ('dar', .75), 'v', ('onluk', 'e6e4cc'), ('basortu', 'k2'), ('kufe', '9a7a48')),
  'k_genc': _t('fem', F1, ('salvar', 'k2'), (.60, .175, .155, 'k1'), ('dar', .4), 'v', ('kemer', .05, .11, '7a5a34'), ('cowl', 'k2', 0)),
  'e_kimono': _t('masc', C_, ('salvar', 'k2'), (.66, .18, .155, 'k1'), ('dar', .75), 'v', ('mino', 'b8a45e', .70), ('kemer', .03, .08, '7a5a34'), ('capraz', 'd8d2b0')),
  'e_isci': _t('masc', M_, ('capri', 'k2'), (.76, .18, .155, 'k1'), ('dar', .75), 'v', ('kemer', .03, .08, 'd8d2b0'), ('capraz', 'd8d2b0'), kasa=1),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.40, .16, .14, 'k1'), ('genis', 1.), 'v', ('kufe', '9a7a48'), ('kemer', .05, .10, '5a4a34'), ('canta', '7a5a34'), kasa=1),
  'yasli': _t('masc', None, ('salvar', 'k2'), (.60, .175, .15, 'k1'), ('genis', 1.), 'v', ('mino', 'b8a45e', .62), ('sakal',), kasa=1, **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.80, .17, .145, 'k1'), ('dar', .4), 'v', ('kemer', .0, .05, '7a5a34'), ('hasir', 'd9b96f'), **COC)},
 'oto': {
  'k_kimono': _t('fem', A_, None, (.12, .155, .135, 'k1'), ('genis', 1.), 'dik', ('ip', '6a4690'), ('omuzluk', 'k2')),
  'k_onluk': _t('fem', B_, None, (.28, .155, .135, 'k1'), ('dar', .75), 'dik', ('onluk', 'd6d2dc'), ('ip', '6a4690'), ('basortu', 'k2')),
  'k_genc': _t('fem', F1, ('dar', 'k2'), (.62, .17, .15, 'k1'), ('dar', 1.), 'dik', ('ip', '6a4690'), ('kolluk', '3a3644', '6a6478')),
  'e_kimono': _t('masc', C_, ('dar', 'k2'), (.56, .17, .15, 'k1'), ('dar', 1.), None, ('cowl', 'k2', 1), ('ip', '6a4690')),
  'e_isci': _t('masc', M_, ('capri', 'k2'), (.80, .175, .15, 'k1'), ('dar', .2), 'v', ('ip', '6a4690'), ('kolluk', 'd6d2dc', 'a8a2b4'), kasa=1),
  'e_tuccar': _t('masc', None, None, (.16, .155, .135, 'k1'), ('genis', 1.), 'v', ('sepetbas', 'b89a5c'), ('ip', '6a4690'), ('atkilik', 'k2')),
  'yasli': _t('masc', None, None, (.12, .155, .135, 'k1'), ('genis', 1.), None, ('kukuleta', 'k2'), ('omuzluk', 'k2'), ('sakal',), ('ip', '6a4690'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.76, .17, .15, 'k1'), ('dar', 1.), 'dik', ('ip', '6a4690'), **COC)},
 'shimo': {
  'k_kimono': _t('fem', None, None, (.20, .19, .17, 'k1'), ('kalin', 1.), None, ('ortu', 'k2'), ('kurk', 'efe9df', .20, .19, .17), ('kemer', .06, .11, '6b4a3a'), ('cizme', '5a4234')),
  'k_onluk': _t('fem', B_, None, (.32, .185, .165, 'k1'), ('kalin', 1.), None, ('kurklu', 'e2d8ca'), ('onluk', 'd8d4ca'), ('cowl', 'k2', 0), ('cizme', '5a4234')),
  'k_genc': _t('fem', F1, ('dar', 'k2'), (.56, .195, .175, 'k1'), ('kalin', 1.), None, ('kurk', 'efe9df', .56, .195, .175), ('kurklu', 'efe9df'), ('kemer', .05, .10, '6b4a3a'), ('cizme', '5a4234')),
  'e_kimono': _t('masc', C_, ('salvar', 'k2'), (.50, .20, .18, 'k1'), ('kalin', 1.), None, ('kurk', 'cfc3b2', .50, .20, .18), ('kurklu', '8a7460'), ('kemer', .03, .10, '5a4030'), ('cizme', '4a382c')),
  'e_isci': _t('masc', M_, ('salvar', 'k2'), (.70, .195, .175, 'k1'), ('kalin', 1.), None, ('kurk', 'a89480', .70, .195, .175), ('kurklu', '6a5646'), ('kemer', .03, .11, '5a4030'), ('cizme', '4a382c')),
  'e_tuccar': _t('masc', C_, ('salvar', 'k2'), (.44, .19, .17, 'k1'), ('kalin', 1.), None, ('mino', 'd2c49a', .52), ('cowl', 'k2', 0), ('cizme', '4a382c'), kasa=1, sirt=1),
  'yasli': _t('masc', None, None, (.18, .185, .165, 'k1'), ('kalin', 1.), None, ('kurk', 'efe9df', .18, .185, .165), ('kurklu', 'e2d8ca'), ('sakal',), ('cizme', '5a4234'), **YAS),
  'cocuk': _t('masc', M_, ('dar', 'k2'), (.56, .195, .175, 'k1'), ('kalin', 1.), None, ('kurk', 'efe9df', .56, .195, .175), ('kurklu', 'efe9df'), ('cizme', '5a4234'), **COC)},
 'tani': {
  'k_kimono': _t('fem', A_, None, (.12, .175, .155, 'k2'), ('dar', 1.), None, ('panco', 'k1', .46, 1), ('kemer', .07, .11, '7a4a30'), topuz=1),
  'k_onluk': _t('fem', B_, None, (.24, .17, .15, 'k1'), ('dar', .75), 'v', ('onluk', 'c8643c'), ('bandana', 'k2'), ('kemer', .08, .14, 'e0c890'), ('etekucu', 'e0c890')),
  'k_genc': _t('fem', F1, None, (.38, .18, .16, 'k2'), ('dar', .75), None, ('panco', 'k1', .32, 1), ('etekucu', 'e0c890')),
  'e_kimono': _t('masc', C_, ('salvar', 'k2'), (.84, .17, .145, 'e6dcc4'), ('dar', 1.), None, ('panco', 'k1', .56, 1), ('hasir', 'c9a866')),
  'e_isci': _t('masc', M_, ('salvar', 'k2'), (.80, .17, .145, 'e6dcc4'), ('dar', .75), 'v', ('yelek', 'k1', .80, .05), ('kemer', .0, .12, 'c8643c'), ('cowl', 'k2', 0)),
  'e_tuccar': _t('masc', C_, ('salvar', 'k2'), (.70, .18, .155, 'k2'), ('dar', 1.), None, ('panco', 'k1', .60, 1), ('hasir', '7a5a3c'), sirt=1),
  'yasli': _t('masc', None, None, (.16, .165, .145, 'k2'), ('dar', 1.), None, ('panco', 'k1', .42, 1), ('hasir', 'c9a866'), ('sakal',), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.84, .165, .14, 'e6dcc4'), ('dar', .75), None, ('panco', 'k1', .32, 1), **COC)},
 'tetsu': {
  'k_kimono': _t('fem', A_, None, (.08, .15, .13, 'k2'), ('dolgu', 1.), 'v', ('yelek', 'k1', .66, .055, .03), ('cowl', 'k2', 0), ('kemer', .07, .15, '3a3440'), topuz=1),
  'k_onluk': _t('fem', B_, None, (.16, .155, .135, 'k1'), ('dolgu', .75), 'v', ('onluk', 'dcd8cc'), ('ortu', 'k2'), ('kemer', .08, .14, '3a3440')),
  'k_genc': _t('fem', F1, ('hakama', 'k2'), (.86, .165, .145, 'k1'), ('genis', 1.), 'v', ('kemer', .05, .12, 'e4e0d6')),
  'e_kimono': _t('masc', C_, ('hakama', 'k2'), (.86, .17, .145, 'e4e0d6'), ('genis', 1.), 'v', ('yelek', 'k1', .62, .075), ('kolustu', 'k1'), ('kemer', .04, .10, '2a2830'), ('kilic',), topuz=1),
  'e_isci': _t('masc', M_, ('hakama', 'k2'), (.86, .17, .145, 'k1'), ('dar', .4), 'v', ('onluk', '5a4030'), ('kolluk', '4a4440', '2e2a28'), ('kemer', .04, .10, '2a2830'), bant=1),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.50, .18, .16, 'k1'), ('dolgu', 1.), 'v', ('mino', 'cdbb8a', .46), ('capraz', 'dcd8cc'), kasa=1, sirt=1),
  'yasli': _t('masc', None, None, (.12, .155, .135, 'k2'), ('dolgu', 1.), 'v', ('yelek', 'k1', .56, .05, .03), ('cowl', 'k2', 0), ('sakal',), ('kemer', .05, .10, '3a3440'), **YAS),
  'cocuk': _t('masc', M_, ('dar', 'k2'), (.72, .19, .17, 'k1'), ('dolgu', 1.), None, ('cowl', 'c9473f', 1), **COC)},
 'uzushio': {
  'k_kimono': _t('fem', A_, None, (.12, .155, .135, 'k1'), ('genis', 1.), 'v', ('kemer', .07, .17, 'k2'), ('girdap', 'e8e2d4'), topuz=1),
  'k_onluk': _t('fem', B_, None, (.24, .16, .14, 'k1'), ('genis', .75), 'v', ('onluk', 'd8cdb4'), ('bandana', 'k2'), ('kemer', .08, .13, '6b4a34')),
  'k_genc': _t('fem', F1, ('capri', 'k2'), (.60, .17, .15, 'k1'), ('dar', .4), 'v', ('kemer', .05, .12, 'e8e2d4'), ('girdap', 'e8e2d4')),
  'e_kimono': _t('masc', B_, ('dar', 'k2'), (.40, .165, .145, 'k1'), ('genis', 1.), 'v', ('kemer', .04, .11, 'e8e2d4'), ('girdap', 'e8e2d4')),
  'e_isci': _t('masc', M_, ('salvar', 'k2'), (.82, .17, .145, 'k1'), ('dar', .2), 'v', ('kemer', .0, .09, 'e8e2d4'), ('kolluk', 'e8e2d4', 'c9c0ac'), ('girdap', 'e8e2d4'), bant=1),
  'e_tuccar': _t('masc', C_, ('dar', 'k2'), (.46, .17, .15, 'k2'), ('dar', 1.), None, ('pelerin', 'k1', .40), ('cowl', 'k2', 0), sirt=1),
  'yasli': _t('masc', None, None, (.14, .16, .14, 'k1'), ('genis', 1.), 'v', ('atkilik', 'e8e2d4'), ('sakal',), ('kemer', .05, .10, 'k2'), ('girdap', 'e8e2d4'), **YAS),
  'cocuk': _t('masc', M_, ('sort', 'k2'), (.80, .17, .145, 'k1'), ('dar', .4), 'v', ('kemer', .0, .05, 'e8e2d4'), ('girdap', 'e8e2d4'), **COC)},
}
# elindeki işin aleti ve taşıdığı yük (kepçe, süpürge, çekiç, şemsiye herkeste ortak): kazma yuvası / kürek yuvası / önde / başta / sırıkta
ALET = {
 'konoha': dict(kazma='capa', kurek='kurek', on='sandik', bas='sepet', sirik='kova'), 'suna': dict(kazma='kazma', kurek='kurek', on='hali', bas='testi', sirik='testi'), 'kiri': dict(kazma='kazma', kurek='kurek', on='balikkasa', bas='sepet', sirik='balik'),
 'kumo': dict(kazma='kazma', kurek='kurek', on='cuval', bas='sepet', sirik='kova'), 'iwa': dict(kazma='kazma', kurek='kurek', on='tas', bas='testi', sirik='tas'), 'ame': dict(kazma='kazma', kurek='kurek', on='demir', bas='sepet', sirik='kova'),
 'yu': dict(kazma='capa', kurek='kurekyu', on='havlu', bas='sepet', sirik='kova'), 'nami': dict(kazma='balta', kurek='kurek', on='balikkasa', bas='sepet', sirik='balik'), 'taki': dict(kazma='balta', kurek='kurek', on='sandik', bas='testi', sirik='kova'),
 'kusa': dict(kazma='capa', kurek='kurek', on='ot', bas='sepet', sirik='ot'), 'oto': dict(kazma='capa', kurek='kurek', on='ot', bas='sepet', sirik='ot'), 'shimo': dict(kazma='balta', kurek='kurek', on='odun', bas='sepet', sirik='odun'),
 'tani': dict(kazma='capa', kurek='kurek', on='cuval', bas='sepet', sirik='testi'), 'tetsu': dict(kazma='balta', kurek='kurek', on='odun', bas='sepet', sirik='odun'), 'uzushio': dict(kazma='kazma', kurek='kurek', on='tas', bas='testi', sirik='kova')}
# köyde görülen işler (plan/halk_is.py ile aynı tablo): yalnız bunların aleti modele girer
ISLER = json.load(open(os.path.join(BUR, 'isler.json'), encoding='utf8'))
