"""Hokage kayalığı modülü B: 70 m yüksek, 40 m geniş, 24 m derin okra / bej granit yüz (Konoha'nın kuzey yarı).
Kaynak: refs/konoha/_sheet.jpg + _tmp/plan_ref/konoha.jpg (Hokage binasının arkasında açık okra / ten rengi dik kayalık,
dikey sütunlu ve çatlaklı yüz, raflarda ve tepede koyu yeşil ağaç / çalı kümeleri; Konoha_Destroyed: dikey yarıklı yar).
Yapı: dikey sütunlar (her biri farklı geri çekilme), dikey çizgili gürültü, yatay raflar (rafın üstü geri, altı ileri -> düz
basılabilir sekiler), derin dar çatlaklar (koyu), hafif geriye yatma (1:14), tepe kenarı yuvarlatılmış. Raf üstleri yosun /
açık kaya, çatlaklarda ve raflarda çam + çalı gerçek geometri. Kayanın kendisi çarpışmalı (-col, görselin şekli).
Döşeme: a/b/c modülleri x yönünde 40 m aralıkla yan yana dizilir (kenar profilleri ortak). Orijin = taban ön orta, z=0
(taban -3 m'ye gömülü); yüz -Y'ye (köye) bakar; tepe z=70, kenarlarda tepe ön çizgisi y = 6,1.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_wall_kit as W

W.cliff_module(os.path.splitext(os.path.basename(__file__))[0], {"a": 3, "b": 17, "c": 29}[__file__[-4]])
