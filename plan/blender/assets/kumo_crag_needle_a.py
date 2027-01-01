"""Kumo kaya iğnesi A: alçak iğne (K1): 40 m, düz tepe ~r 7 m (konut / platform yeri).
Tabandan tepeye içbükey daralan koni; yatay tabakalar (katman sınırında hafif raf, bazı tabakalar koyu bant), tüm boyda
süren dikey çatlak olukları, yukarı bakan yüzler açık taş + yer yer yeşil leke. Bel kısmında hafif daralma (bulut kuşağı
burada durur; bulutu atmosfer sistemi yapar). Taban -6 m'ye gömülü. Çarpışma = kendi şekli (tek -col mesh; raflar ve
oluklar tırmanma yüzeyi). Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png (açık gri-bej, dikey çizgili sivri
koniler, bulut belde). Orijin = taban merkezi (vadi tabanı / zemin).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
import _kumo_kit as U

NAME = "kumo_crag_needle_a"
K.reset()
root = K.root(NAME)
p = U.pal()
o, c, topz = U.kneedle(root, "needle", 40.0, 14.0, 7.0, 11, p, segs=36, layer=(2.5,4.5), bottom=-6.0, top_flat=5.0,
                       waist=(22.0,5.0,0.07), lean=(1.6, 0.6), cracks=11, crack_depth=0.09)
print("NEEDLE_TOP", tuple(round(x, 2) for x in c), round(topz, 2))
U.finish(root, NAME, None, view=(30, 8))
