"""Kumo oyma sarmal merdiven dilimi (B-Ku3), tekrar edilebilir 90° modül.
İğneyi saran merdiven: iğne ekseni orijinde, yürüme çizgisi yarıçapı ~12,4 m, genişlik 2,0 m. Bir dilim = yarım sahanlık
(1,2) + 3 x [12 rıht x 0,16 / basış 0,34] + 2 tam sahanlık (2,4) + yarım sahanlık (1,2) -> 90°'de 5,76 m yükselir; dilimler
uç uca (her biri 90° döndürülüp 5,76 m yükseltilerek) eklenir, birleşimde yarım sahanlıklar 2,4 m'lik sahanlık olur.
Kayadan oyulmuş: iç taraf iğne yüzü (basamakların 3 m üstüne), dış taraf kayadan oyulmuş 1,1 m dolu parapet, altında
kaya kütlesi. Basamaklar oyma taş (iç basış 0,31 / dış 0,37). Yürüme çarpışması helisel rampa (-colonly), kaya kendi şekli.
Kaynak: refs/kumo/Kumogakure.png (iğnelere oyulmuş merdivenler), DUNYA_PLANI §5 B-Ku3 / K3 "Raikage iğnesini saran dev oyma
merdiven". Orijin = iğne ekseni, dilim başı kotu z=0 (dilim +X yönünde başlar, saat yönü tersine çıkar).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _kiri_kit as KK
import _kumo_kit as U

NAME = "kumo_carved_stair_spiral"
K.reset()
root = K.root(NAME)
p = U.pal()
G = BK.Geo(root)
ztop, aend = U.stair_slice(G, root, p, 0.0, 0.0, name="s0")
print("SLICE rise=%.2f end_angle=%.1f deg rw=%.3f ri=%.3f ro=%.3f" % (ztop, math.degrees(aend), U.S_RW, U.S_RI, U.S_RO))
G.flush()
U.finish(root, NAME, None, view=(40, 30), zoom=0.8, ground=-5.0)
