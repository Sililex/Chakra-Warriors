extends RefCounted
## Doton: Dochū Kussaku v2 (Doton rehberi kart 048, palet Y): dal ve hedef dibinde dik çık.
## Oynanış eskisiyle birebir (path_jutsu.p_doton_dochu_kussaku): meşguliyet 0.9; hedef 20 m; model hemen gizlenir; çıkış noktası
## hedefin 0.8 m berisi (hedef yoksa 10 m önü) zemini; 0.6 sn sonra (yaşıyorsa) oraya ışınlanır, model görünür, 2 m yarıçaplı isabet
## (hasar 1.0, geri itme 4, kaldırma 8, ağır, doton). Toprak sesi.
## Görsel (plan/blender/doton/v2/doton_dochu_kussaku.py → data/fx_doton_dochu_kussaku.bin): ayak çevresinde tek dar kuyu ağzı açılır
## (kabuk dudakları kalkar, koyu delik), dalıştan sonra kapanır; yol boyunca hiçbir iz yok (gizlilik). Yalnız onaylı çıkışta: çatlaklar
## içten kalkar, baş ve önkol üstünden taş tacı dışa savrulur, toz yalnız orada.

const ID := "doton_dochu_kussaku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 20.0)
	var v := O.yukle(ID)
	if not v.is_empty():
		_giris(pj, v, pj.gp(c.global_position))
	var m = c.get("model")
	if m:
		m.visible = false
	var mh := Y.tut(m)   # model bu arada değişebilir: kutudan alınır
	var dest = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * 0.8) if tt else pj.gp(c.global_position + c.face_dir() * 10.0)
	pj.after(0.6, func():
		if not pj.live(c):
			return
		c.global_position = dest
		var mm = Y.al(mh)
		if mm != null:
			mm.visible = true
		if not v.is_empty():
			_cikis(v, dest, c)
		pj.hit(c, dest + Vector3.UP, 2.0, pj.inf(c, ID, 1.0, {"knock": 4.0, "launch": 8.0, "kind": "heavy", "element": "doton"})))
	Sfx.play("earth", c.global_position, 1.1)


## Giriş: ayak çevresinde tek dar kuyu (dudaklar kalkar), dalıştan sonra dudaklar düşüp kapanır
static func _giris(pj, v: Dictionary, g: Vector3) -> void:
	var Yt := O.tas("Y")
	Sfx.play("whoosh", g, 0.6, 0.4)
	var su := not is_nan(WaterWaves.surface_at(g, 1.5))
	if su:
		WaterWaves.react(g, 1.0, "quiet")
		return
	Y.iz(v, "delik", g, Vector2(1.3, 1.3), randf() * TAU, 0.55, 0.25)
	var k := O.mi(v, "tas_kuyu", Yt)
	O.sahne().add_child(k)
	k.rotation.y = randf() * TAU
	var ty := Y.taban(g, 0.6)
	O.surec(k, 0.9, func(tm: float):
		var u := tm / 0.12
		var kap := clampf((tm - 0.45) / 0.3, 0.0, 1.0)
		k.global_position = Vector3(g.x, ty - 0.3 * (1.0 - Y.geri(u)) - 0.25 * kap, g.z)
		k.scale = Vector3(1.0 - 0.35 * kap, 1.0, 1.0 - 0.35 * kap)
		k.set_instance_shader_parameter("titre", 0.015 if tm < 0.15 else 0.0)
		k.set_instance_shader_parameter("sonum", kap))
	Y.toz(g + Vector3.UP * 0.1, 6, 0.3, Vector3.UP, 35.0, 1.0, 2.5, ["AE9574", "4F3F33"], 0.5)


## Onaylı çıkış: zemin kabukları içten kalkar, taş tacı dışa savrulur, toz yalnız burada
static func _cikis(v: Dictionary, dest: Vector3, c: Node3D) -> void:
	var Yt := O.tas("Y")
	var uzak := O.kamera_uzak(dest)
	Sfx.play("land", dest, 0.7, 0.6)
	Sfx.play("earth", dest, 1.3, 0.5)
	var su := not is_nan(WaterWaves.surface_at(dest, 1.5))
	if su:
		WaterWaves.react(dest, 1.6, "quiet")
	else:
		Y.iz(v, "catlak", dest, Vector2(3.6, 3.6), randf() * TAU, 1.6, 0.5)
		Y.iz(v, "delik", dest, Vector2(1.5, 1.5), randf() * TAU, 0.6, 0.3)
		O.YI.ekle(dest, 1.4, O.YI.YARIK, 4.0)
		var kb := O.mi(v, "tas_kabuk", Yt)
		O.sahne().add_child(kb)
		kb.rotation.y = randf() * TAU
		var ty := Y.taban(dest, 1.0)
		O.surec(kb, 1.3, func(tm: float):
			var u := tm / 0.08
			var son := clampf((tm - 0.85) / 0.45, 0.0, 1.0)
			kb.global_position = Vector3(dest.x, ty - 0.45 * (1.0 - Y.geri(u)) - 0.35 * son * son, dest.z)
			kb.set_instance_shader_parameter("titre", 0.03 if tm < 0.12 else 0.0)
			kb.set_instance_shader_parameter("sonum", son))
	# taş tacı: baş ve önkol hizasından dışa
	var bas := Y.kemik_yer(c, "Head", dest + Vector3.UP * 1.6)
	if uzak < 40.0:
		for i in 6:
			var a := i * TAU / 6.0 + randf_range(-0.3, 0.3)
			var dv := Vector3(cos(a), 0, sin(a))
			Y.savur(v, "tas_tac%d" % (i % 3), Yt, bas + dv * 0.25 + Vector3.UP * 0.1, dv * randf_range(2.5, 4.5) + Vector3.UP * randf_range(4.0, 6.5), randf_range(0.8, 1.2), 1.0, dest.y)
	Y.toz(dest + Vector3.UP * 0.15, 18, 0.7, Vector3.UP, 60.0, 2.0, 5.5, ["AE9574", "4F3F33"], 0.8)
