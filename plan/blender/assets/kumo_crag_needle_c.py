"""Kumo kaya iğnesi C: yüksek iğne (K3-K4): 180 m, sivri tepe (gözetleme / bulut üstü).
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

NAME = "kumo_crag_needle_c"
K.reset()
root = K.root(NAME)
p = U.pal()
o, c, topz = U.kneedle(root, "needle", 180.0, 36.0, 4.5, 37, p, segs=44, layer=(5.0,9.0), bottom=-6.0, top_flat=0.0,
                       waist=(95.0,14.0,0.10), lean=(-3.0, 0.6), cracks=11, crack_depth=0.09)
print("NEEDLE_TOP", tuple(round(x, 2) for x in c), round(topz, 2))
U.finish(root, NAME, None, view=(30, 8))
