extends RefCounted
## Araumi Shibuki v2 (Suiton rehberi kart 005): sopa yere iner, önünden tek kırıcı dalga kabarıp 11 m koşar, sonunda öne devrilip kırılır.
## Oynanış eskisiyle birebir (suiton_g15.araumi_shibuki): meşgul 1.0, hedef 18 m, yüz hedefe, sopa vuruşu (slash_c 1.4); 0.25 sn sonra
## dalga başlangıçtan (1.5 m önde, yerde) 0.7 sn'de 11 m ilerler (0.05 adım), ön cephenin 2.6 m içindeki her düşmana bir kez:
## hasar çarpanı 1.6, itme 14, kaldırma 5, ağır, suiton, duraklama 0.08, yön; yavaşlatma 2 sn; sonda kalıcı savaş suyu 5 m, sarsıntı 0.3 / 0.4.
## Görsel: plan/blender/suiton/v2/araumi_shibuki.py → data/fx_araumi_shibuki.bin. Dalga gölgelendiricide yükselir, ikinci yarıda dudak öne devrilir.

const ID := "araumi_shibuki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

static var _m: ShaderMaterial = null

const EK_UNI := """
instance uniform float devir = 0.0;
instance uniform float kabar = 1.0;
"""
const EK_VTX := """
	{
		float hn_ = max(0.0, VERTEX.y / 4.15);
		VERTEX.z -= devir * hn_ * hn_ * 2.5;
		VERTEX.y = (VERTEX.y - devir * hn_ * hn_ * hn_ * 1.5) * kabar;
	}
"""


static func _mat() -> ShaderMaterial:
	if _m == null:
		var taban := O.su("W")
		var kod: String = O.SU_SH.replace("varying vec4 vc;", "varying vec4 vc;\n" + EK_UNI)
		kod = kod.replace("\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);", "\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);\n" + EK_VTX)
		var sh := Shader.new()
		sh.code = Game.sh(kod)
		_m = ShaderMaterial.new()
		_m.shader = sh
		for k in O.UNI:
			_m.set_shader_parameter(k, taban.get_shader_parameter(k))
	return _m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "slash_c", 1.4)
	var cw = weakref(c)
	var start: Vector3 = pj.gp(c.global_position + d * 1.5)
	var Lw := 11.0
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		_kabar(v, start, d)
		Sfx.play("water", start, 0.5)
		pj.shake(0.3)
		var wave := _dalga(v, start, d)
		var tut := {"w": weakref(wave)}
		var hitk = {}
		pj.every(0.7, 0.05, func(i, k):
			var c2 = cw.get_ref()
			var w: Node3D = (tut["w"] as WeakRef).get_ref()
			if c2 == null or not pj.live(c2) or w == null:
				return
			var front: Vector3 = start + d * Lw * k
			_adim(v, w, pj.gp(front), d, k, i)
			for e in pj.enemies_near(c2, front, 2.6):
				var key = e.get_instance_id()
				if hitk.has(key):
					continue
				hitk[key] = true
				e.take_hit(pj.inf(c2, ID, 1.6, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "dir": d}))
				pj.st(e, "slow", 2.0), func():
			var w: Node3D = (tut["w"] as WeakRef).get_ref()
			var end: Vector3 = pj.gp(start + d * Lw)
			_kir(v, w, end, d)
			SavasSuyu.bas(end, 5.0)
			Sfx.play("water", end, 0.6)
			pj.shake(0.4)))


## Hazırlık: sopa ucunda (yapanın önünde) dipten açılan sıçrama
static func _kabar(v: Dictionary, at: Vector3, d: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "kabar", O.su("W"), {"dalga": 0.04, "akis": 2.5})
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), at)
	O.surec(n, 0.6, func(x: float):
		var s := 0.3 + 0.7 * pow(clampf(x / 0.15, 0.0, 1.0), 0.6)
		n.scale = Vector3(s, s * (1.0 - 0.4 * clampf((x - 0.3) / 0.3, 0.0, 1.0)), s)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.35, 0.0, 1.0)))
	if O.kamera_uzak(at) < 40.0:
		var dm := O.damla(20, 0.6, d + Vector3.UP * 1.5, 30.0, 3.0, 7.0, ["C3F4FA", "258BAA"], false)
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 0.3
		dm.emitting = true
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)


static func _dalga(v: Dictionary, at: Vector3, d: Vector3) -> Node3D:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), at)
	if v.is_empty():
		return k
	var mi := O.mi(v, "dalga", _mat(), {"dalga": 0.08, "akis": 3.0, "kopuk": 1.0, "kabar": 0.3})
	mi.name = "d"
	k.add_child(mi)
	if O.kamera_uzak(at) < 45.0:   # tepeden geriye savrulan köpük
		var dm := O.damla(40, 2.6, Vector3(0, 0.6, 1), 35.0, 2.0, 5.0, ["C3F4FA", "D8F7FB"], false)
		dm.name = "tepe"
		dm.position = Vector3(0, 3.8, -1.0)
		k.add_child(dm)
		dm.emitting = true
	return k


## Koşu adımı: kabarır (eski eğri), ikinci yarıda dudak devrilir; ardında ıslak iz
static func _adim(v: Dictionary, w: Node3D, g: Vector3, d: Vector3, k: float, i: int) -> void:
	w.global_position = g
	var mi: MeshInstance3D = w.get_node_or_null("d")
	if mi:
		mi.set_instance_shader_parameter("kabar", 0.3 + 0.7 * sin(minf(1.0, k * 1.6) * PI * 0.5))
		var dv := clampf((k - 0.55) / 0.45, 0.0, 1.0)
		mi.set_instance_shader_parameter("devir", dv * dv)
	var tp := w.get_node_or_null("tepe") as Node3D
	if tp:
		tp.position.y = 3.8 * (0.3 + 0.7 * sin(minf(1.0, k * 1.6) * PI * 0.5))
	if i % 3 == 0 and not v.is_empty():
		O.YI.ekle(g - d * 1.2, 2.4, O.YI.SU, 6.0, d, 0.7)
		_leke(v, g - d * 1.2, d, Vector3(5.0, 2.5, 2.8), 4.0)
	var wl := WaterWaves.surface_at(g, 2.0)
	if not is_nan(wl) and i % 2 == 0:
		WaterWaves.react(Vector3(g.x, wl, g.z), 2.5, "water")


## Kırılış: dudak yere çöker, yere yayılan köpüklü yelpaze, geniş ıslak leke
static func _kir(v: Dictionary, w: Node3D, end: Vector3, d: Vector3) -> void:
	if w != null:
		var mi: MeshInstance3D = w.get_node_or_null("d")
		for ch in w.get_children():
			if ch is GPUParticles3D:
				ch.emitting = false
		O.surec(w, 0.4, func(x: float):
			if mi:
				mi.set_instance_shader_parameter("devir", 1.0 + 0.4 * x / 0.4)
				mi.set_instance_shader_parameter("kabar", 1.0 - 0.85 * x / 0.4)
				mi.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	if v.is_empty():
		return
	var kr := O.mi(v, "kir", O.su("W"), {"dalga": 0.05, "akis": 2.5, "kopuk": 1.0})
	O.sahne().add_child(kr)
	kr.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), end)   # yelpaze Blender +Y = ileri → Godot -Z
	O.surec(kr, 0.9, func(x: float):
		var s := 0.35 + 0.65 * pow(clampf(x / 0.25, 0.0, 1.0), 0.5)
		kr.scale = Vector3(s, 1.0 - 0.5 * clampf((x - 0.3) / 0.6, 0.0, 1.0), s)
		kr.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.5, 0.0, 1.0)))
	if O.kamera_uzak(end) < 45.0:
		var dm := O.damla(50, 2.5, d * 1.2 + Vector3.UP * 0.6, 35.0, 3.0, 7.0)
		O.sahne().add_child(dm)
		dm.global_position = end + Vector3.UP * 0.6
		dm.emitting = true
		dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)
	O.YI.ekle(end + d * 1.5, 4.5, O.YI.SU, 20.0, d, 1.0)
	_leke(v, end + d * 1.5, d, Vector3(7.0, 3.0, 9.0), 18.0)
	var wl := WaterWaves.surface_at(end, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(end.x, wl, end.z), 5.0, "water")


static func _leke(v: Dictionary, p: Vector3, d: Vector3, boy: Vector3, omur: float) -> void:
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("islak")
	dc.size = boy
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.5
	dc.rotation.y = atan2(d.x, d.z)
	var tw := dc.create_tween()
	tw.tween_interval(omur)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
