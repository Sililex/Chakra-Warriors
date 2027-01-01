"""Suiton'ları YAPANIN hareketi (oyunun iskeletinde, Katon yapan.py araçlarıyla). Duruşlar kaynaktan (_tmp/suiton/kaynak):
Suiryūdan dik durup son mührü göğüste tutar, ejder yükselince işaret eli hedefe; Suijinheki öne eğilip yere püskürtür;
Suikōdan iki avuçla ileri iter; Daibakufu mühürden iki kolu açıp öne savurur; Teppōdama elini ağza dayayıp tükürür.
blender -b --python yapan_su.py -- [id,id|-] [resim]  ->  godot/data/anim/cagiran/k_<id>.json"""
import sys, os, importlib.util
sp = importlib.util.spec_from_file_location("katon_yapan", "D:/Naruto 3D Game/plan/blender/katon/yapan.py"); Y = importlib.util.module_from_spec(sp); sp.loader.exec_module(Y)
from importlib import import_module
Y.K.clear(); Y.RES = "D:/Naruto 3D Game/_tmp/suiton/yapan"
k, D_, g_, G, R, L, iki, iz2, boru, sark, SON = Y.k, Y.D_, Y.g_, Y.G, Y.R, Y.L, Y.iki, Y.iz2, Y.boru, Y.sark, Y.SON
muhur = lambda z=1.22, y=.24: D_(iz2("R", .03, y, z + .05), iz2("L", .045, y, z - .03))                       # göğüste son mühür
itis = lambda x=.18, y=.50, z=1.28: iki(x, y, z, (.1, .2, .95), (-.1, .95, -.1), .1, ac=.8)                     # iki avuç ileri

k("suiton_suiryuudan", .7, 1.0, (0, {}), (.35, D_(g_(4, -.08), G(.20, .04, .20, -.04, 14, -14), muhur())), (.85, D_(g_(-4, -.10, -.03, bk=-8), muhur(1.26, .22)), "d"),
  (1, D_(g_(2, -.12, .04, bk=-14), G(.22, .06, .22, -.06, 16, -16), R(.30, .42, 1.62, (.1, .5, .85), (-.9, .2, -.2), .1, ac=.6), iz2("L", .06, .22, 1.20)), "h"),
  (1.7, D_(g_(4, -.12, .05, bk=-12), R(.30, .46, 1.56, (.1, .7, .7), (-.9, .2, -.2), .1, ac=.6))), (2, SON))
k("suiton_suijinheki", .3, .8, (0, {}), (.6, D_(g_(-10, -.06, -.03, bk=0), muhur(1.30, .20)), "d"),
  (1, D_(g_(26, -.18, .06, bd=6), G(.22, .08, .22, -.06, 16, -16), muhur(1.08, .30)), "h"), (1.55, D_(g_(30, -.20, .07, bd=4), muhur(1.04, .32))), (2, SON))
k("suiton_suikoudan", .5, .7, (0, {}), (.7, D_(g_(6, -.14, -.05, bk=22), G(.20, -.06, .20, .10, 16, -14), iki(.20, -.02, 1.02, (.1, .5, .85), (-.2, .9, .2), .2, ac=.5)), "d"),
  (1, D_(g_(12, -.16, .12, bk=-6), G(.24, .14, .20, -.14, 18, -16), itis()), "h"), (1.5, D_(g_(10, -.15, .10, bk=-4), itis(.20, .46, 1.24))), (2, SON))
k("suiton_daibakufu_no_jutsu", .8, 1.0, (0, {}), (.4, D_(g_(2, -.10), G(.22, .04, .22, -.04, 16, -16), muhur(1.24, .22))), (.85, D_(g_(-8, -.14, -.04, bk=-6), muhur(1.32, .18)), "d"),
  (1, D_(g_(16, -.22, .08), G(.26, .10, .26, -.10, 20, -20), R(.52, .34, 1.30, (.6, .5, .6), (.1, .95, 0), .1, ac=.9), L(.52, .34, 1.30, (.6, .5, .6), (.1, .95, 0), .1, ac=.9)), "h"),
  (1.6, D_(g_(18, -.23, .09), R(.50, .40, 1.22, (.6, .6, .5), (.1, .95, 0), .1, ac=.9), L(.50, .40, 1.22, (.6, .6, .5), (.1, .95, 0), .1, ac=.9))), (2, SON))
k("suiton_teppodama", .45, .6, (0, {}), (.6, D_(g_(-8, -.06, -.04, bk=-6), boru("R"), sark("L", .22, .02, .98)), "d"),
  (1, D_(g_(16, -.12, .08, bk=4), G(.18, .14, .16, -.12), boru("R", .08), L(.26, .10, 1.0, (.2, .5, -.8), (-.5, -.8, 0), .5)), "h"), (1.35, g_(14, -.11, .07, bk=3)), (2, SON))

# ---------------------------------------------------------------- grup 2 (kaynak: _tmp/vs/s_suidanha, s_mizurappa2, s_suigadan, s_daikodan, s_bakusui2)
# Suidanha: mühür göğüste, öne eğilip ağızdan jet; jet savrulurken gövde soldan sağa döner
k("suiton_suidanha", .4, .9, (0, {}), (.7, D_(g_(-6, -.08, -.03, bk=-6), muhur(1.28, .20)), "d"),
  (1, D_(g_(14, -.14, .06, bk=6, yat=-16), G(.22, .06, .22, -.06, 16, -16), muhur(1.14, .26)), "h"), (1.5, D_(g_(14, -.14, .06, bk=6, yat=16), muhur(1.14, .26))), (2, SON))
# Mizurappa: iki avuç ağzın iki yanında borazan gibi, gövde öne itilir
k("suiton_mizurappa", .34, .5, (0, {}), (.6, D_(g_(-8, -.06, -.04, bk=-8), boru("R"), boru("L")), "d"),
  (1, D_(g_(18, -.14, .08, bk=6), G(.22, .10, .20, -.10, 16, -16), boru("R", .08), boru("L", .08)), "h"), (1.4, g_(16, -.13, .07, bk=4)), (2, SON))
# Suigadan: mühürden çömelip avuç yere bastırılır, dişler fırlarken el yukarı kalkar
k("suiton_suigadan", .4, .6, (0, {}), (.5, D_(g_(2, -.10), muhur(1.20, .22))),
  (1, D_(g_(30, -.30, .06, bd=6), G(.24, .10, .24, -.10, 18, -18), R(.26, .46, .50, (0, .9, -.4), (0, .1, -.99), .2, ac=.8), sark("L", .26, .14, .80)), "h"),
  (1.45, D_(g_(18, -.20, .05), R(.30, .44, 1.10, (0, .4, .9), (0, .9, -.3), .5, ac=.6))), (2, SON))
# Daikōdan: iki yumruk göğüs önünde birleşir, köpekbalığı çıkarken yumruklar ileri itilir
k("suiton_daikodan_no_jutsu", .5, .8, (0, {}), (.7, D_(g_(4, -.12, -.04, bk=-4), G(.20, -.04, .20, .06, 14, -14), iki(.10, .22, 1.16, (.1, .6, .8), (-.95, .2, 0), 1., .9)), "d"),
  (1, D_(g_(16, -.18, .12, bk=-6), G(.26, .16, .22, -.14, 18, -16), iki(.12, .50, 1.22, (.1, .95, .2), (-.95, .1, 0), 1., .9)), "h"), (1.5, D_(g_(12, -.16, .10), iki(.13, .46, 1.20, (.1, .95, .2), (-.95, .1, 0), 1., .9))), (2, SON))
# Bakusui Shōha: mühür, geriye dolup öne eğilerek ağızdan sel boşaltır; kollar geride
k("suiton_bakusui_shoha", .6, 1.2, (0, {}), (.4, D_(g_(2, -.10), G(.22, .04, .22, -.04, 16, -16), muhur(1.24, .22))), (.85, D_(g_(-12, -.12, -.06, bk=-12), muhur(1.32, .18)), "d"),
  (1, D_(g_(34, -.24, .10, bk=10), G(.28, .12, .26, -.12, 20, -20), R(.34, -.20, .92, (.2, -.6, -.7), (-.9, 0, .3), .3), L(.34, -.20, .92, (.2, -.6, -.7), (-.9, 0, .3), .3)), "h"),
  (1.7, D_(g_(36, -.25, .11, bk=12), R(.34, -.24, .90, (.2, -.6, -.7), (-.9, 0, .3), .3), L(.34, -.24, .90, (.2, -.6, -.7), (-.9, 0, .3), .3))), (2, SON))

# ---------------------------------------------------------------- grup 3 (kaynak: _tmp/vs/s_suishoha, s_suihachi, s_hahonryu, s_suidan, s_mizudeppo)
# Suishōha (Tobirama): avuçlar göğüste birleşik (dua mührü) kalır, öne eğilip ağızdan yere döker
dua = lambda z=1.18, y=.26: iki(.035, y, z, (0, .25, .97), (-1, 0, 0), .05, ac=0.)
k("suiton_suishoha", .45, .7, (0, {}), (.6, D_(g_(-4, -.08, -.03, bk=-6), dua(1.24, .22)), "d"),
  (1, D_(g_(24, -.16, .06, bk=10), G(.24, .06, .24, -.06, 16, -16), dua(1.10, .30)), "h"), (1.6, D_(g_(26, -.17, .07, bk=12), dua(1.08, .30))), (2, SON))
# Suihachi (Yamato): kol öne uzanır, pençe açık; dalga kapanırken yumruğa sıkılır
k("suiton_suihachi", .35, .5, (0, {}), (.6, D_(g_(4, -.10, -.03), R(.26, .30, 1.20, (0, .9, .3), (0, .2, -.97), .3, ac=.9))),
  (1, D_(g_(10, -.14, .08, bk=-4), G(.22, .10, .20, -.10, 16, -14), R(.24, .58, 1.34, (0, .95, .2), (0, .2, -.97), .45, ac=.9), sark("L", .24, .04, .92)), "h"),
  (1.5, D_(g_(10, -.14, .08), R(.24, .56, 1.32, (0, .95, .2), (0, .2, -.97), 1., .9))), (2, SON))
# Hahonryū: avuç yukarı açık öne tutulur, girdap toplanınca ileri itilir
k("suiton_hahonryu", .4, .45, (0, {}), (.7, D_(g_(-4, -.10, -.04), R(.24, .30, 1.06, (0, .95, .2), (0, -.1, .99), .1, ac=.6), sark("L", .24, .06, .92)), "d"),
  (1, D_(g_(16, -.16, .10, bk=-4), G(.22, .14, .20, -.12, 16, -14), R(.20, .58, 1.26, (0, .3, .95), (0, .95, -.2), .1, ac=.8)), "h"), (1.5, g_(14, -.15, .09)), (2, SON))
# Suidan: mühür, öne atılıp ağızdan tükürür
k("suiton_suidan_no_jutsu", .28, .4, (0, {}), (.6, D_(g_(-6, -.06, -.03, bk=-8), muhur(1.28, .20)), "d"),
  (1, D_(g_(18, -.14, .08, bk=6), G(.20, .10, .18, -.10, 16, -14), sark("R", .24, .14, .92), sark("L", .24, .10, .90)), "h"), (1.4, g_(16, -.13, .07, bk=4)), (2, SON))
# Mizudeppō (Hōzuki): kol hedefe dümdüz uzanır, işaret parmağı ucundan tane fırlar
k("mizudeppo_no_jutsu", .12, .3, (0, {}), (1, D_(g_(4, -.06, .03), R(.22, .58, 1.40, (0, 1, .05), (-.97, 0, -.2), .75, .2), sark("L", .22, .04, .92)), "h"),
  (1.5, D_(g_(4, -.06, .03), R(.22, .60, 1.42, (0, 1, .08), (-.97, 0, -.2), .75, .2))), (2, SON))

# ---------------------------------------------------------------- grup 4 (kaynak: _tmp/vs/s_daibakuryu, s_amearare, s_suiben, s_takitsubo, s_suijinchu)
# Daibakuryū: tek el mührü yüz önünde dik tutulur, akıntı salınırken avuç öne itilir
k("suiton_daibakuryu", .35, .55, (0, {}), (.7, D_(g_(2, -.08, -.02), R(.06, .26, 1.40, (0, .1, 1), (-1, 0, 0), .55, .2), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(14, -.16, .10, bk=-4), G(.22, .12, .20, -.12, 16, -14), R(.18, .56, 1.24, (0, .3, .95), (0, .95, -.2), .1, ac=.8)), "h"), (1.5, g_(12, -.15, .09)), (2, SON))
# Amearare: mühürden iki kol yukarı savrulup su öbeğini göğe fırlatır
k("suiton_amearare", .3, .5, (0, {}), (.6, D_(g_(-2, -.14, -.02, bk=10), muhur(1.12, .24)), "d"),
  (1, D_(g_(4, -.04, .02, bk=-26), G(.20, .04, .20, -.04, 12, -12), iki(.26, .16, 1.86, (.1, .1, .99), (0, .9, -.3), .1, ac=.8)), "h"), (1.5, D_(g_(2, -.06, .02, bk=-20), iki(.28, .14, 1.80, (.1, .1, .99), (0, .9, -.3), .1, ac=.8))), (2, SON))
# Suiben: sağ kol soldan sağa kamçı savurur, gövde ardından döner. 2026-12-21 kullanıcı "ters hareket ediyor, elinden çıkmıyor": savuruş
# hazırlıkta bitiyordu, kırbaç ise bırakışta (vuruş karesi) doğuyor -> vuruş karesinde kol SOLDA kurulu, savuruş bırakıştan sonra kırbaçla birlikte
k("suiton_suiben", .25, .4, (0, {}), (.8, D_(g_(-6, -.08, -.04), G(.22, .10, .20, -.10, 16, -14), R(-.34, .22, 1.32, (-.7, .45, .5), (0, -.2, -.98), .8, .9), sark("L", .24, .06, .92)), "d"),
  (1, D_(g_(-2, -.10, -.02), G(.22, .10, .20, -.10, 16, -14), R(-.30, .34, 1.30, (-.6, .6, .5), (0, -.2, -.98), .8, .9)), "h"),
  (1.3, D_(g_(12, -.14, .08), G(.22, .10, .20, -.10, 16, -14), R(.40, .50, 1.20, (.7, .7, .1), (0, -.2, -.98), .8, .9))),
  (1.6, D_(g_(10, -.13, .06), R(.62, .20, 1.12, (.9, .1, -.3), (0, -.2, -.98), .8, .9))), (2, SON))
# Takitsubo (Yamato): kollar göğüs önünde yatay üst üste (bir önkol öbürünün üstünde), öne eğilir
capraz = lambda z=1.16: D_(R(-.16, .30, z, (-1, .1, 0), (0, 0, -1), .2, ac=0.), L(-.16, .33, z - .07, (-1, .1, 0), (0, 0, 1), .6, ac=0.))
k("suiton_takitsubo_no_jutsu", .35, .5, (0, {}), (.7, D_(g_(4, -.10, -.02), capraz(1.20)), "d"),
  (1, D_(g_(22, -.20, .05, bk=8), G(.24, .08, .24, -.08, 16, -16), capraz(1.08)), "h"), (1.5, D_(g_(22, -.20, .05, bk=8), capraz(1.06))), (2, SON))
# Suijinchū (Mei): avuçlar göğüste birleşik, öne atılıp ağızdan dev su kütlesi boşaltır
k("suiton_suijinchu", .35, .6, (0, {}), (.6, D_(g_(-6, -.08, -.03, bk=-6), muhur(1.26, .22)), "d"),
  (1, D_(g_(24, -.18, .08, bk=10), G(.24, .10, .22, -.10, 18, -16), muhur(1.08, .30)), "h"), (1.6, D_(g_(24, -.18, .08, bk=10), muhur(1.06, .30))), (2, SON))

# ---------------------------------------------------------------- grup 5 (kaynak: _tmp/vs/s_suichu, s_daikaisuidan, s_haran, s_janokuchi, s_nicho)
# Suichū (Kajika): mühürden çömelip iki avuç aşağı, yere doğru bastırılır; sütun çıkınca avuçlar yukarı kalkar
k("suiton_suichu", .3, .45, (0, {}), (.6, D_(g_(-4, -.08, -.03), muhur(1.22, .22)), "d"),
  (1, D_(g_(20, -.26, .06, bd=6), G(.24, .10, .24, -.10, 18, -18), iki(.24, .42, .62, (0, .9, -.4), (0, .1, -.99), .2, ac=.8)), "h"),
  (1.5, D_(g_(10, -.16, .04), iki(.26, .40, 1.20, (0, .4, .9), (0, .9, -.3), .3, ac=.6))), (2, SON))
# Daikaisuidan: mühür göğüste, geriye dolup öne eğilerek ağızdan dev küreyi bırakır; kollar yana açılır
k("suiton_daikaisuidan", .45, .6, (0, {}), (.4, D_(g_(2, -.10), G(.22, .04, .22, -.04, 16, -16), muhur(1.24, .22))), (.85, D_(g_(-10, -.12, -.02, bk=-10), muhur(1.32, .18)), "d"),
  (1, D_(g_(24, -.18, .04, bk=8), G(.22, .05, .22, -.045, 16, -16), R(.36, -.10, 1.00, (.3, -.5, -.8), (-.9, 0, .3), .3), L(.36, -.10, 1.00, (.3, -.5, -.8), (-.9, 0, .3), .3)), "h"),
  (1.6, D_(g_(22, -.18, .04, bk=6), R(.36, -.12, .98, (.3, -.5, -.8), (-.9, 0, .3), .3), L(.36, -.12, .98, (.3, -.5, -.8), (-.9, 0, .3), .3))), (2, SON))
# Haran Banshō: kollar açılıp göğüste çaprazlanır, diz çöküp iki avuç yere basılır
k("suiton_haran_bansho", .35, .6, (0, {}), (.5, D_(g_(-2, -.10), iki(.10, .20, 1.24, (-.6, .3, .7), (0, .9, .3), .5, ac=.8)), "d"),
  (1, D_(g_(34, -.44, .04, bd=4), G(.26, .14, .26, -.14, 18, -18), iki(.30, .40, .10, (0, .95, -.3), (0, .05, -.99), .1, ac=.9)), "h"),
  (1.5, D_(g_(34, -.44, .04, bd=4), iki(.30, .40, .10, (0, .95, -.3), (0, .05, -.99), .1, ac=.9))), (2, SON))
# Ja no Kuchi (kaynak 6:59-7:02): parmaklar göğüste kenetli, sonra kol açık avuçla hedefe uzanır
k("suiton_ja_no_kuchi", .4, .7, (0, {}), (.6, D_(g_(-2, -.08, -.02), muhur(1.20, .24)), "d"),
  (1, D_(g_(12, -.14, .08, bk=-4), G(.22, .10, .20, -.10, 16, -14), R(.24, .58, 1.36, (0, .95, .25), (0, .2, -.97), .1, ac=.9), sark("L", .24, .06, .92)), "h"),
  (1.5, D_(g_(12, -.14, .08), R(.24, .56, 1.34, (0, .95, .25), (0, .2, -.97), .1, ac=.9))), (2, SON))
# Mizudeppō Nichō (Gengetsu): iki kol hedefe uzanır, iki işaret parmağı tabanca gibi
k("mizudeppo_nicho", .2, 1.0, (0, {}), (1, D_(g_(4, -.06, .03), R(.22, .58, 1.40, (0, 1, .05), (-.97, 0, -.2), .75, .2), L(.22, .58, 1.40, (0, 1, .05), (-.97, 0, -.2), .75, .2)), "h"),
  (1.5, D_(g_(4, -.06, .03), R(.22, .60, 1.42, (0, 1, .08), (-.97, 0, -.2), .75, .2), L(.22, .60, 1.42, (0, 1, .08), (-.97, 0, -.2), .75, .2))), (2, SON))

# ---------------------------------------------------------------- grup 6 (kaynak: _tmp/vs/s_senshoku, s_mizuame, s_suiro, s_eboshi, s_gosuiwan)
yumruk = Y.yumruk
# Senshokukō (12:20): mühürden öne çöküp sağ kol açık avuçla ileri uzanır, sel önünden akar
k("suiton_senshokuko", .5, 1.0, (0, {}), (.6, D_(g_(-4, -.08, -.03, bk=-6), muhur(1.26, .22)), "d"),
  (1, D_(g_(18, -.24, .08, bd=4), G(.26, .12, .24, -.12, 18, -18), R(.30, .56, 1.20, (0, .95, .2), (0, .2, -.97), .1, ac=.9), sark("L", .26, .10, .86)), "h"),
  (1.5, D_(g_(18, -.24, .08, bd=4), R(.30, .58, 1.18, (0, .95, .2), (0, .2, -.97), .1, ac=.9))), (2, SON))
# Mizuame Nabara (12:39-12:41): kaplan mührü göğüste, öne eğilip ağızdan şurup döker; mühür bozulmaz
k("suiton_mizuame_nabara", .35, .5, (0, {}), (.6, D_(g_(-6, -.06, -.03, bk=-8), muhur(1.30, .22)), "d"),
  (1, D_(g_(18, -.14, .08, bk=6), G(.22, .10, .20, -.10, 16, -16), muhur(1.16, .28)), "h"), (1.5, D_(g_(16, -.13, .07, bk=4), muhur(1.16, .28))), (2, SON))
# Suirō (12:08-12:11): mühür, sonra sağ kol açık avuçla küreye uzanıp içinde kalır
k("suiro_no_jutsu", .4, 1.0, (0, {}), (.6, D_(g_(-2, -.08, -.02), muhur(1.22, .24)), "d"),
  (1, D_(g_(8, -.12, .06), G(.22, .08, .20, -.08, 14, -14), R(.26, .60, 1.36, (0, .95, .25), (-.2, .1, -.97), .1, ac=.9), sark("L", .24, .04, .92)), "h"),
  (1.6, D_(g_(8, -.12, .06), R(.26, .60, 1.36, (0, .95, .25), (-.2, .1, -.97), .1, ac=.9))), (2, SON))
# Tate Eboshi (9:00): çömelip iki avuç yere (suya) basılır, kubbe kalkarken avuçlar yukarı itilir
k("suiton_tate_eboshi", .3, .6, (0, {}), (.6, D_(g_(-2, -.10), muhur(1.24, .22)), "d"),
  (1, D_(g_(26, -.40, .04, bd=4), G(.26, .14, .26, -.14, 18, -18), iki(.30, .40, .20, (0, .95, -.3), (0, .05, -.99), .1, ac=.9)), "h"),
  (1.5, D_(g_(6, -.12, .02), iki(.34, .36, 1.50, (0, .3, .95), (0, .95, -.2), .1, ac=.9))), (2, SON))
# Gōsuiwan (4:11-4:13): çömelip şişen sağ kol geriye çekilir, gövde dönerek düz dev yumruk
k("suiton_gosuiwan_no_jutsu", .35, .5, (0, {}), (.7, D_(g_(-4, -.20, -.06, yat=12), G(.28, .18, .24, -.15, 18, -18), R(.30, -.22, 1.10, (.05, .95, -.2), (-1, 0, 0), 1., .9), L(.26, .30, 1.20, (0, .9, .3), (.9, 0, -.3), 1., .9)), "d"),
  (1, D_(g_(16, -.22, .12, yat=-10), G(.28, .18, .24, -.15, 18, -18), R(.18, .78, 1.30, (0, 1, .05), (-1, 0, 0), 1., .9), yumruk("L", .24, .10, 1.0)), "h"),
  (1.5, D_(g_(14, -.20, .10, yat=-8), R(.18, .74, 1.30, (0, 1, .05), (-1, 0, 0), 1., .9))), (2, SON))

# ---------------------------------------------------------------- grup 7 (kaynak: _tmp/vs/s_bakujo, s_teppo, s_nensui, s_urami, s_sensatsu)
# Mizuame Bakujō (2:01): mühürden başı öne uzatıp ağızdan şurup fışkırtır; kollar yanda geride
k("mizuame_bakujo", .25, .45, (0, {}), (.6, D_(g_(-6, -.06, -.03, bk=-8), muhur(1.28, .22)), "d"),
  (1, D_(g_(16, -.13, .08, bk=10), G(.22, .10, .20, -.10, 16, -14), sark("R", .26, -.02, .90), sark("L", .26, -.02, .90)), "h"), (1.4, D_(g_(16, -.13, .08, bk=12), sark("R", .26, -.04, .90), sark("L", .26, -.04, .90))), (2, SON))
# Mizuame Teppō (2:19-2:22): geriye dolup göğsü şişirir, öne atılıp ağızdan ağır kütleyi tükürür; iki el karın önünde
k("mizuame_teppo", .3, .45, (0, {}), (.7, D_(g_(-12, -.08, -.06, bk=-14), iki(.20, .16, .98, (.1, .6, .8), (-.95, .2, 0), .6, ac=.4)), "d"),
  (1, D_(g_(20, -.16, .10, bk=8), G(.24, .12, .22, -.12, 18, -16), iki(.24, .26, .92, (.1, .8, .5), (-.95, .2, 0), .6, ac=.4)), "h"), (1.4, g_(18, -.15, .09, bk=6)), (2, SON))
# Nensuikai (8:41): iki kol başın üstüne kalkar, mercek orada toplanır; sonra kollar öne-aşağı savrulup fırlatır
k("nensuikai", .25, .45, (0, {}), (.7, D_(g_(-4, -.10, -.04, bk=-6), G(.22, .10, .20, -.10, 16, -14), iki(.26, .16, 1.78, (.1, .3, .95), (0, .95, -.3), .1, ac=.8)), "d"),
  (1, D_(g_(16, -.16, .10, bk=-4), iki(.24, .56, 1.30, (0, .95, .2), (0, .2, -.97), .1, ac=.9)), "h"), (1.4, D_(g_(14, -.15, .09, bk=-4), iki(.24, .54, 1.24, (0, .95, .1), (0, .2, -.97), .1, ac=.9))), (2, SON))
# Uramiame (11:03-11:06): karın önünde sol avuç sağ yumruğun üstünde, dik durup mührü tutar
mh = lambda z=1.0: D_(yumruk("R", .04, .24, z), L(.02, .26, z + .08, (-1, .05, 0), (0, 0, -1), .1, ac=.2))
k("uramiame", .4, .5, (0, {}), (.7, D_(g_(-2, -.06, -.02), mh(1.04)), "d"), (1, D_(g_(4, -.08, .02, bk=-6), G(.20, .04, .20, -.04, 12, -12), mh(1.0)), "h"), (1.5, D_(g_(4, -.08, .02, bk=-6), mh(1.0))), (2, SON))
# Sensatsu Suishō (11:22-11:26): tek el mühür yüz önünde (işaret + orta yukarı), diğer kol yanda
k("sensatsu_suisho", .3, .5, (0, {}), (.7, D_(g_(-2, -.06, -.02), iz2("R", .04, .22, 1.42), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(4, -.10, .03, bk=-4), G(.20, .06, .20, -.06, 14, -12), iz2("R", .03, .24, 1.50), sark("L", .26, .02, .90)), "h"), (1.5, D_(g_(4, -.10, .03, bk=-4), iz2("R", .03, .24, 1.50))), (2, SON))

# ---------------------------------------------------------------- grup 8 (kaynak: _tmp/vs/s_mizuf, s_yoame, s_amek, s_suigun, s_ukoji)
# Mizufūsen (11:35-11:40): avuç yukarı göğüs önünde toplanır, sonra sağ avuç öne-yukarı açılıp balonu bırakır; sol kol yanda
k("mizufusen_no_jutsu", .25, .4, (0, {}), (.7, D_(g_(-4, -.06, -.03, bk=-4), R(.20, .24, 1.16, (0, 0, 1), (0, 1, 0), .25, ac=.6), sark("L", .24, .02, .92)), "d"),
  (1, D_(g_(10, -.10, .06), R(.24, .56, 1.34, (0, .3, .95), (0, .95, -.3), .1, ac=.9), sark("L", .26, .02, .90)), "h"),
  (1.5, D_(g_(8, -.10, .05), R(.24, .54, 1.30, (0, .3, .95), (0, .95, -.3), .1, ac=.9))), (2, SON))
# Yōame no Mai (13:40-13:41): iki el göğüs önünde pençe gibi kıvrık parmaklarla ipleri çeker, sonra öne-yukarı açılır
k("kugutsu_suiton_yoame", .3, .5, (0, {}), (.7, D_(g_(-4, -.08, -.03, bk=-4), iki(.24, .26, 1.22, (0, .95, .2), (0, .2, .97), .5, ac=.9)), "d"),
  (1, D_(g_(8, -.14, .06, bk=-6), G(.22, .08, .20, -.08, 14, -14), iki(.30, .46, 1.46, (0, .95, .2), (0, .25, .96), .45, ac=.95)), "h"),
  (1.5, D_(g_(8, -.14, .06, bk=-6), iki(.30, .44, 1.50, (0, .95, .2), (0, .25, .96), .5, ac=.95))), (2, SON))
# Ame Kakure (14:18-14:20): mühürden sağ kol öne-yukarı kalkar, yumruk baş hizasında; dik durur
k("ame_kakure", .25, .35, (0, {}), (.7, D_(g_(-2, -.06, -.02), muhur(1.22, .24)), "d"),
  (1, D_(g_(2, -.08, .02, bk=-4), yumruk("R", .18, .40, 1.62), sark("L", .24, .02, .92)), "h"),
  (1.5, D_(g_(2, -.08, .02, bk=-4), yumruk("R", .18, .40, 1.62))), (2, SON))
# Suigun Suima (14:45-14:46): öne eğilip göğüste mühür tutar, dizler kırık
k("suiton_suigun_suima", .35, .55, (0, {}), (.6, D_(g_(-4, -.08, -.03, bk=-6), muhur(1.26, .22)), "d"),
  (1, D_(g_(14, -.20, .06, bd=4), G(.24, .10, .22, -.10, 16, -16), muhur(1.16, .30)), "h"), (1.5, D_(g_(14, -.20, .06, bd=4), muhur(1.16, .30))), (2, SON))
# Ukojizai (3:56-3:58, Pain): parmaklar kenetli iki el çene önünde, baş hafif eğik
k("ukojizai_no_jutsu", .4, .6, (0, {}), (.7, D_(g_(-2, -.06, -.02), iki(.06, .20, 1.36, (-1, 0, 0), (0, .2, .98), .5, ac=.3)), "d"),
  (1, D_(g_(4, -.08, .02, bk=8), G(.20, .04, .20, -.04, 12, -12), iki(.04, .22, 1.48, (-1, 0, 0), (0, .2, .98), .6, ac=.3)), "h"),
  (1.5, D_(g_(4, -.08, .02, bk=8), iki(.04, .22, 1.48, (-1, 0, 0), (0, .2, .98), .6, ac=.3))), (2, SON))
# ---------------------------------------------------------------- grup 9 (kaynak: _tmp/vs/s_kanchi)
# Kanchi Suikyū: sol el göğüste tek mühür (odak), sağ avuç yukarı bakarak öne uzanır, küre avucun üstünde durur; gövde hafif dik, baş eğik
k("kanchi_suikyu", .4, .5, (0, {}), (.6, D_(g_(2, -.08, -.02), muhur(1.24, .22)), "d"),
  (1, D_(g_(4, -.10, .03, bk=6), G(.18, .04, .18, -.04, 10, -10), R(.20, .42, 1.12, (0, .9, .3), (0, .1, .99), .25, .2), iz2("L", .06, .22, 1.25)), "h"),
  (1.6, D_(g_(4, -.10, .03, bk=6), R(.20, .44, 1.13, (0, .9, .3), (0, .1, .99), .25, .2), iz2("L", .06, .22, 1.25))), (2, SON))

# Santōka (kaynak _tmp/vs/s_santoka): sağ el ağızda boru tutar gibi, üflerken gövde hafif öne, sol kol yanda gevşek
k("santoka", .2, .4, (0, {}), (.6, D_(g_(-2, -.04, .0, bk=-2), boru("R"), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(6, -.06, .02, bk=2), boru("R", .06), sark("L", .26, .06, .90)), "h"), (1.5, D_(g_(5, -.06, .02, bk=2), boru("R", .05))), (2, SON))

# ---------------------------------------------------------------- grup 10 (kaynak: _tmp/vs/s_mizukagami, s_shimo, s_kamakiri, s_hiromori, s_tadayoi)
# Mizukagami (1:34-1:36): mühürden sağ kol öne-yukarı uzanır, dik daireyi çizerek aşağı iner; sol kol yanda açık
k("suiton_mizukagami_no_jutsu", .4, .7, (0, {}), (.6, D_(g_(-2, -.06, -.02), muhur(1.24, .22)), "d"),
  (1, D_(g_(6, -.10, .05, bk=-4), R(.30, .50, 1.66, (0, .6, .8), (-.9, .2, -.2), .1, ac=.6), sark("L", .30, .02, .96)), "h"),
  (1.6, D_(g_(6, -.10, .05, bk=-4), R(.34, .52, .98, (0, .9, -.4), (-.9, .2, -.2), .1, ac=.6), sark("L", .30, .02, .96))), (2, SON))
# Shimogakure (3:05-3:09): dua mührü göğüste, baş hafif eğik, dimdik oturur gibi durur
k("shimogakure_no_jutsu", .4, .4, (0, {}), (.6, D_(g_(-2, -.06, -.02), dua(1.24, .22)), "d"),
  (1, D_(g_(4, -.08, .02, bk=8), dua(1.20, .24)), "h"), (1.5, D_(g_(4, -.08, .02, bk=8), dua(1.20, .24))), (2, SON))
# Mizukamakiri (4:41-4:42, 4:47): dua mührü, sonra iki önkol dik kalkar (orak kollar), dizler kırık
k("iryo_suiton_mizukamakiri", .2, .45, (0, {}), (.6, D_(g_(-2, -.06, -.02), dua(1.22, .24)), "d"),
  (1, D_(g_(8, -.10, .04), R(.30, .32, 1.40, (0, .3, .95), (-.9, .2, 0), .5, ac=.6), L(.30, .32, 1.40, (0, .3, .95), (-.9, .2, 0), .5, ac=.6)), "h"),
  (1.5, D_(g_(8, -.10, .04), R(.30, .32, 1.40, (0, .3, .95), (-.9, .2, 0), .5, ac=.6), L(.30, .32, 1.40, (0, .3, .95), (-.9, .2, 0), .5, ac=.6))), (2, SON))
# Hiromori / Tadayoi (5:22, Utakata): sağ el ağızda boruyu tutar, üfler; sol kol yanda gevşek
k("homatsu_hiromori", .3, .5, (0, {}), (.6, D_(g_(-2, -.04, .0, bk=-4), boru("R"), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(6, -.06, .02, bk=2), boru("R", .06), sark("L", .26, .06, .90)), "h"), (1.5, D_(g_(5, -.06, .02, bk=2), boru("R", .05))), (2, SON))
k("homatsu_tadayoi", .3, .5, (0, {}), (.6, D_(g_(-2, -.04, .0, bk=-4), boru("R"), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(4, -.06, .02, bk=-2, yat=-10), boru("R", .06), sark("L", .26, .06, .90)), "h"), (1.5, D_(g_(4, -.06, .02, bk=-2, yat=10), boru("R", .05))), (2, SON))

# ---------------------------------------------------------------- grup 11-13 (kaynak: _tmp/vs2/K_hepsi.jpg, suiton.mp4)
# Kirigakure (15:04, Mei): iki el göğüste tek mühür, baş eğik, dimdik; sis ayaktan kabarırken mühür tutulur
k("kirigakure_no_jutsu", .5, .6, (0, {}), (.6, D_(g_(-2, -.06, -.02), muhur(1.24, .22)), "d"),
  (1, D_(g_(4, -.10, .02, bk=10), G(.20, .04, .20, -.04, 12, -12), muhur(1.18, .24)), "h"), (1.6, D_(g_(4, -.10, .02, bk=10), muhur(1.18, .24))), (2, SON))
# Mizu Bunshin (8:09, Kisame): kısa mühür, sonra sağ el yana açılıp kopyanın çıktığı yeri gösterir
k("mizu_bunshin_no_jutsu", .25, .45, (0, {}), (.6, D_(g_(-2, -.06, -.02), muhur(1.22, .22)), "d"),
  (1, D_(g_(4, -.08, .02, yat=-14), R(.48, .20, 1.10, (.8, .3, -.4), (0, .2, .98), .3, ac=.5), iz2("L", .06, .22, 1.18)), "h"), (1.5, D_(g_(4, -.08, .02, yat=-14), R(.46, .22, 1.06, (.8, .3, -.4), (0, .2, .98), .3, ac=.5))), (2, SON))
# Gōsuiwan (4:07, Suigetsu): sağ kol geriye çekilip şişer, gövde döner, yumruk ileri
k("suiton_gosuiwan_no_jutsu", .3, .5, (0, {}), (.55, D_(g_(-6, -.12, -.06, bk=-6, yat=24), G(.24, .02, .22, -.06, 16, -14), R(.30, -.24, 1.20, (0, -.6, .8), (-.9, 0, -.3), 1., .9), L(.30, .34, 1.24, (0, .9, .4), (-.9, .2, 0), .5, ac=.6)), "d"),
  (1, D_(g_(14, -.16, .14, bk=4, yat=-22), G(.28, .18, .22, -.16, 18, -16), R(.20, .66, 1.30, (0, 1, 0), (-.9, .1, 0), 1., .9), L(.30, .10, 1.10, (0, .3, .9), (-.9, .2, 0), .6, ac=.6)), "h"),
  (1.45, D_(g_(12, -.15, .12, yat=-16), R(.20, .62, 1.28, (0, 1, 0), (-.9, .1, 0), 1., .9))), (2, SON))
# Tenkyū: sağ el ağız önünde iki parmak, dudaktan tükürür; baş öne uzar
k("tenkyu", .25, .4, (0, {}), (.6, D_(g_(-4, -.04, -.02, bk=-6), boru("R"), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(10, -.08, .06, bk=10), boru("R", .10), sark("L", .26, .06, .90)), "h"), (1.4, D_(g_(8, -.07, .05, bk=6), boru("R", .08))), (2, SON))
# Köpük teknikleri (7:23-8:08, Utakata): sağ el ağızda boruyu tutar, üfler; Obore'de sol el hedefe uzanır
k("obore_awa", .3, .6, (0, {}), (.6, D_(g_(-2, -.04, .0, bk=-4), boru("R"), sark("L", .24, .04, .92)), "d"),
  (1, D_(g_(6, -.06, .02, bk=2), boru("R", .06), L(.30, .46, 1.30, (0, .9, .3), (0, .2, .98), .3, ac=.4)), "h"), (1.6, D_(g_(6, -.06, .02, bk=2), boru("R", .05), L(.30, .48, 1.30, (0, .9, .3), (0, .2, .98), .3, ac=.4))), (2, SON))
for _i, _y in (("kibaku_awa", 0), ("mekura_awa", -8), ("sumi_awa_bakuhatsu", 8), ("sekken_awa", 0), ("bubble_clone_technique", -16)):
    k(_i, .3, .5, (0, {}), (.6, D_(g_(-2, -.04, .0, bk=-4), boru("R"), sark("L", .24, .04, .92)), "d"),
      (1, D_(g_(6, -.06, .02, bk=2, yat=_y), boru("R", .06), sark("L", .26, .06, .90)), "h"), (1.5, D_(g_(5, -.06, .02, bk=2, yat=_y), boru("R", .05))), (2, SON))
# Suirō Sameodori (Kisame): iki el yere / göğse mühür, sonra iki kol iki yana açılıp küreyi kaldırır
k("suiro_sameodori_no_jutsu", .7, .9, (0, {}), (.6, D_(g_(-4, -.08, -.03), muhur(1.24, .22)), "d"),
  (1, D_(g_(-6, -.10, .0, bk=-10), G(.26, .04, .26, -.04, 18, -18), R(.50, .10, 1.58, (.6, 0, .8), (0, 1, 0), .1, ac=.8), L(.50, .10, 1.58, (.6, 0, .8), (0, 1, 0), .1, ac=.8)), "h"),
  (1.6, D_(g_(-6, -.10, .0, bk=-10), R(.52, .10, 1.60, (.6, 0, .8), (0, 1, 0), .1, ac=.8), L(.52, .10, 1.60, (.6, 0, .8), (0, 1, 0), .1, ac=.8))), (2, SON))
# Suikō Sandan: çömelip iki avucu yere bastırır (köpekbalıkları yerin içinden çıkar)
k("suiton_suikosandan_no_jutsu", .4, .6, (0, {}), (.5, D_(g_(2, -.10), muhur(1.20, .22))),
  (1, D_(g_(32, -.34, .08, bd=6), G(.26, .12, .26, -.12, 20, -20), iki(.22, .40, .58, (0, .9, -.4), (0, .1, -.99), .2, ac=.8)), "h"),
  (1.45, D_(g_(28, -.30, .07), iki(.22, .40, .60, (0, .9, -.4), (0, .1, -.99), .2, ac=.8))), (2, SON))
# Hoshigaki Same: iki avuç ileri itilir, sürü avuçlardan fırlar
k("hoshigaki_same", .4, .6, (0, {}), (.7, D_(g_(6, -.14, -.05, bk=22), G(.20, -.06, .20, .10, 16, -14), iki(.20, -.02, 1.02, (.1, .5, .85), (-.2, .9, .2), .2, ac=.5)), "d"),
  (1, D_(g_(12, -.16, .12, bk=-6), G(.24, .14, .20, -.14, 18, -16), itis()), "h"), (1.5, D_(g_(10, -.15, .10, bk=-4), itis(.20, .46, 1.24))), (2, SON))
# Mizu Shuriken: sağ el gövde önünden yana savrulur (fırlatış), sol el göğüste
k("suiton_mizu_shuriken", .2, .4, (0, {}), (.6, D_(g_(-4, -.08, -.02, yat=20), R(-.20, .30, 1.20, (-.8, .4, .2), (0, 1, 0), .3, ac=.6), iz2("L", .06, .22, 1.18)), "d"),
  (1, D_(g_(8, -.10, .04, yat=-20), R(.44, .38, 1.22, (.9, .3, 0), (0, 1, 0), .3, ac=.6), iz2("L", .06, .22, 1.18)), "h"), (1.4, D_(g_(6, -.09, .03, yat=-14), R(.44, .36, 1.20, (.9, .3, 0), (0, 1, 0), .3, ac=.6))), (2, SON))
# Suisandan: mühür, öne eğilip ağızdan yelpaze gibi püskürtür (baş soldan sağa)
k("suiton_suisandan", .4, .7, (0, {}), (.7, D_(g_(-6, -.08, -.03, bk=-6), muhur(1.28, .20)), "d"),
  (1, D_(g_(14, -.14, .06, bk=6, yat=-12), G(.22, .06, .22, -.06, 16, -16), muhur(1.14, .26)), "h"), (1.5, D_(g_(14, -.14, .06, bk=6, yat=12), muhur(1.14, .26))), (2, SON))

# ---------------------------------------------------------------- grup 14 (kaynak: _tmp/vs3/s14.jpg)
# Jōki Bōi (Gengetsu): mühür, sonra çömelip iki avucu yere bastırır (buhar adamı birikintiden kalkar)
k("joki_boi", .5, .6, (0, {}), (.5, D_(g_(2, -.10), muhur(1.20, .22))),
  (1, D_(g_(28, -.30, .06, bd=6), G(.24, .10, .24, -.10, 18, -18), iki(.22, .40, .58, (0, .9, -.4), (0, .1, -.99), .2, ac=.8)), "h"),
  (1.45, D_(g_(24, -.26, .05), iki(.22, .40, .60, (0, .9, -.4), (0, .1, -.99), .2, ac=.8))), (2, SON))
# Mizukurage: iki avuç göğüs önünde küre tutar gibi, sonra göğse bastırılır
k("iryo_suiton_mizukurage", .3, .5, (0, {}), (.6, D_(g_(-2, -.06, -.02), iki(.14, .30, 1.20, (0, .9, .3), (-.95, .1, 0), .3, ac=.6)), "d"),
  (1, D_(g_(4, -.08, .02, bk=6), iki(.12, .18, 1.22, (0, .2, .98), (-.95, .2, 0), .3, ac=.6)), "h"), (1.5, D_(g_(4, -.08, .02, bk=6), iki(.12, .16, 1.22, (0, .2, .98), (-.95, .2, 0), .3, ac=.6))), (2, SON))
# Kakuremino: mühür, dizler kırılıp çöker (birikintiye karışır)
k("suiton_kakuremino", .3, .5, (0, {}), (.5, D_(g_(-2, -.06), muhur(1.22, .22))),
  (1, D_(g_(20, -.42, .02, bd=8), G(.26, .10, .26, -.10, 22, -22), muhur(.92, .26)), "h"), (1.5, D_(g_(22, -.48, .02), muhur(.86, .26))), (2, SON))
# Mizu Arare: iki avuç birleşik öne uzanır, seri atış boyunca hafif titrer
k("suiton_mizu_arare", .3, .6, (0, {}), (.6, D_(g_(-4, -.08, -.03), muhur(1.24, .22)), "d"),
  (1, D_(g_(10, -.14, .08, bk=-4), G(.22, .10, .20, -.10, 16, -16), itis(.10, .52, 1.26)), "h"), (1.5, D_(g_(10, -.14, .08, bk=-4), itis(.10, .50, 1.24))), (2, SON))
# Taihōdan: mühür, gövde geriye dolar, öne eğilip ağızdan top atar (el ağızda boru)
k("suiton_taihodan", .4, .6, (0, {}), (.6, D_(g_(-10, -.06, -.04, bk=-8), boru("R"), sark("L", .22, .02, .98)), "d"),
  (1, D_(g_(18, -.12, .08, bk=6), G(.18, .14, .16, -.12), boru("R", .08), sark("L", .26, .10, .95)), "h"), (1.4, g_(14, -.11, .07, bk=3)), (2, SON))

# ---------------------------------------------------------------- grup 15 (Kiri / Yagura)
# Kaisui Hōdan: mühür, iki kol başın üstüne kalkıp suyu toplar, sonra öne-aşağı indirilir (kütle rakibin üstüne iner)
k("suiton_kaisui_hodan", .55, .6, (0, {}), (.45, D_(g_(2, -.08), muhur(1.22, .22))),
  (.8, D_(g_(-10, -.06, -.04, bk=-10), G(.22, .04, .22, -.04, 16, -16), iki(.24, .10, 1.92, (0, .2, .98), (-.9, .3, 0), .3, ac=.9)), "d"),
  (1, D_(g_(18, -.16, .08, bk=6), G(.24, .10, .22, -.10, 18, -16), iki(.26, .52, 1.02, (0, .9, -.4), (-.9, .2, 0), .3, ac=.9)), "h"),
  (1.5, D_(g_(16, -.15, .07), iki(.26, .50, 1.00, (0, .9, -.4), (-.9, .2, 0), .3, ac=.9))), (2, SON))
# Suijun: sağ avuçta su topu geriye çekilir, öne itilerek atılır; kalkan açılınca avuç önde dik tutulur
k("suiton_suijun", .2, .5, (0, {}), (.6, D_(g_(-6, -.08, -.03, yat=14), R(.22, -.10, 1.18, (.2, .4, .9), (-.2, .9, .3), .3, ac=.5), sark("L", .22, .04, .98)), "d"),
  (1, D_(g_(10, -.12, .08, yat=-6), G(.22, .10, .20, -.10, 16, -16), R(.16, .54, 1.30, (0, .2, .98), (-.95, .1, 0), .3, ac=.9), L(.20, .30, 1.20, (.1, .6, .8), (.9, .2, 0), .3, ac=.6)), "h"),
  (1.6, D_(g_(8, -.11, .07), R(.16, .50, 1.30, (0, .2, .98), (-.95, .1, 0), .3, ac=.9))), (2, SON))

# ---------------------------------------------------------------- grup 16
# Meikyō Shisui: mühür, sonra iki avuç göğüs önünde dik açılır (ayna önde dikilir)
k("suiton_meikyo_shisui", .3, .5, (0, {}), (.6, D_(g_(-2, -.06), muhur(1.22, .22)), "d"),
  (1, D_(g_(4, -.10, .02), G(.22, .06, .22, -.06), iki(.24, .40, 1.30, (0, .1, .99), (-.95, .2, 0), .3, ac=.9)), "h"),
  (1.5, D_(g_(4, -.10, .02), iki(.24, .40, 1.30, (0, .1, .99), (-.95, .2, 0), .3, ac=.9))), (2, SON))
# Dogō Tatsumaki: mühür, kollar iki yana açılıp yukarı süpürülür (hortum yerden kalkar)
k("suiton_dogo_tatsumaki", .45, .6, (0, {}), (.45, D_(g_(2, -.08), muhur(1.20, .22))),
  (.8, D_(g_(-4, -.16, 0, bd=4), G(.28, .0, .28, .0, 20, -20), iki(.50, .10, .80, (0, .3, -.9), (-.9, .3, 0), .3, ac=.9)), "d"),
  (1, D_(g_(-8, -.06, -.02, bk=-8), G(.28, .0, .28, .0, 20, -20), iki(.46, .10, 1.80, (0, .2, .98), (-.9, .3, 0), .3, ac=.9)), "h"),
  (1.5, D_(g_(-6, -.06, -.02), iki(.46, .10, 1.80, (0, .2, .98), (-.9, .3, 0), .3, ac=.9))), (2, SON))
# Ketsueki Henkan: sağ avuç rakibe açık uzanır, sol el bileği tutar (kan çekilir)
k("ketsueki_henkan_no_jutsu", .25, .5, (0, {}), (.6, D_(g_(-2, -.06), muhur(1.22, .22)), "d"),
  (1, D_(g_(8, -.12, .06, yat=-8), G(.22, .10, .20, -.10, 16, -16), R(.14, .56, 1.30, (0, .2, .98), (-.95, .1, 0), .3, ac=.9), L(.06, .34, 1.24, (.2, .8, .5), (.9, .2, 0), .3, ac=.5)), "h"),
  (1.6, D_(g_(8, -.12, .06, yat=-8), R(.14, .54, 1.30, (0, .2, .98), (-.95, .1, 0), .3, ac=.9))), (2, SON))

if __name__ == "__main__": Y.main()
