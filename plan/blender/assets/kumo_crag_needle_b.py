"""Kumo kaya iğnesi B: orta iğne (K2): 110 m, düz tepe ~r 10 m (akademi / hastane / antrenman düzlüğü).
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

NAME = "kumo_crag_needle_b"
K.reset()
root = K.root(NAME)
p = U.pal()
o, c, topz = U.kneedle(root, "needle", 110.0, 31.0, 11.0, 23, p, segs=44, layer=(4.0,7.5), bottom=-6.0, top_flat=1.0,
                       waist=(58.0,9.0,0.09), lean=(1.0, 0.6), cracks=11, crack_depth=0.09)
print("NEEDLE_TOP", tuple(round(x, 2) for x in c), round(topz, 2))
U.finish(root, NAME, None, view=(30, 8))
