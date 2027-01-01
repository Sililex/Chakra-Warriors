## TASLAK, oyunda denenmedi. katon_alev.gd'ye ve futon_fx_*.gd'ye eklenecek parçalar. Vuruş / hasar satırları olduğu gibi kalır;
## yalnız eski çizim satırları bunlarla değişir. KA = katon_alev.gd. Zamanlar plan/blender/futon_yeni/j_<id>.py içindeki olaylar() ile aynı.

# ---- 1) katon_alev.gd
# static var _hava := {}
# _yukle():   _hava = JSON.parse_string(FileAccess.get_file_as_string("res://data/futon_ruzgar.json")); for k in _hava: _veri[k] = _hava[k]
# dizin(id):  if _hava.has(id): return "res://assets/fx_bl/futon/"
# _golge():   if _hava.has(id): return load("res://shaders/futon/futon_serit.gdshader")
# boya():     if _hava.has(id): for i in 8: m.set_shader_parameter("p%d" % i, palet rengi)   (futon_ruzgar.json "palet" = AgX sonrası doğrusal RGB üçlüleri)
# "palet" bir parça DEĞİL: isit_boya / cubuk_boya / ilerlet içindeki parça döngülerinde "kor" gibi atlanmalı.

# ---- 2) cast_anim.gd, _bl_pose(): tuş basılıyken yoğurma döngüsü (şimdi poz donuyor)
# var tut_t := 0.0
# if tut and t >= release_t - 0.04 and st.has("bl_yog"):
#     tut_t += dt; var yi = BlClip.info(st["bl_yog"]); _blp = {"bl": st["bl_yog"], "f": fmod(tut_t * 30.0, float(yi["n"])), "k": 1.0}; return true
# Döngünün 0. karesi atış klibinin kurulu pozuyla aynı; bırakınca atış klibi kendi vuruşuna geçer.

# ---- 3) PathJutsu.PANIM: "<id>": {"base": ..., "bl": "f_<id>", "bl_yog": "f_<id>_yog", "pre": <LISTE'deki>, "post": <LISTE'deki>}

# ---- 4) çizimler (büyüme kur() içindeki VFX.yog'dan gelir; elle çarpma)
static func kazekiri(pj, d, mermi_dugumu, savurma_yeri) -> void:
	KA.koy(pj, KA.kur("futon_kazekiri_no_jutsu", "savurma", 1.0, {}), savurma_yeri, d)           # t = 0
	mermi_dugumu.add_child(KA.kur("futon_kazekiri_no_jutsu", "mermi", 1.0, {"omur": 9.0}))        # atış +.12 (oyundaki gibi)
	# isabette: "carpma" isabet noktasında; "bicme" zeminde

static func uzu(pj, d, hedef) -> void:
	KA.koy(pj, KA.kur("futon_uzu", "girdap", 1.0, {}), hedef, d)                                  # t = 0; kaldırma .20, çakılma 1.0 karelerin içinde
	KA.koy(pj, KA.kur("futon_uzu", "iz", 1.0, {}), hedef, d)

static func kazanami_(pj, d, avuc_yeri) -> void:                                                  # pj.after(0.25) içinde
	KA.koy(pj, KA.kur("kazanami", "dalga", 1.0, {}), avuc_yeri, d); KA.koy(pj, KA.kur("kazanami", "iz", 1.0, {}), avuc_yeri, d)

static func kamaitachi(pj, c, d) -> void:
	# "yelpaze" parçası sağ el kemiğine: el ekseninde yer (.09, 0, -.035), sap yönü (.62, .78, 0), yüz avuç yönü (Blender dinlenme ekseni)
	KA.koy(pj, KA.kur("kamaitachi_no_jutsu", "savrulus", 1.0, {}), c.global_position, d)
	for k in 9:
		pj.after(0.16 + k * 0.11, func(): KA.koy(pj, KA.kur("kamaitachi_no_jutsu", "makas", [1.0, .86, 1.12][k % 3], {}), pj.gp(c.global_position + d * (3.0 + 2.2 * k)) + Vector3.UP, d))
		pj.after(0.24 + k * 0.11, func(): KA.koy(pj, KA.kur("kamaitachi_no_jutsu", "iz", 1.0, {}), pj.gp(c.global_position + d * (3.0 + 2.2 * k)), d))
# Ötekiler aynı kalıpla: parça adı, gecikme, yer, yön, ölçek sırası j_<id>.py -> olaylar() dönüşündeki demetlerin aynısı (Blender (x, y, z) -> Godot (x, z, -y)).
