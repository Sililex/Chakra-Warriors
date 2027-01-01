extends RefCounted
## Raiton: Tenrai Chū v2 (Raiton rehberi kart 072, palet G): hedefin üstünde gökte yoğun ışık halkası toplanır, yerde gerçek alanın ince sınırı
## (ön uyarı, düşük yoğunluk) → 0.7 sn'de geniş dik sütun: kalın merkez + kopuk dik lifler birlikte iner (aktif evre) → alt uç yassılaşır,
## çevreye kısa zemin damarları koşar, taş parçaları kalkar; damarlar ve yanık izi art iz olarak daha uzun ve sönük kalır.
## Görsel: plan/blender/raiton/v2/kaminarimon_tenrai.py → data/fx_kaminarimon_tenrai.bin
## Oynanış eskisiyle birebir (raiton_g17.tenrai): meşguliyet 1.1, menzil 30, yer hedefi (yoksa 12 m ileri), 0.7 sn sonra yerden 1 m yukarıda
## 5 m küre (hasar 3.0, geri itme 14, kaldırma 8, felç 1.0, isabet duraksaması 0.15), sarsıntı 1.2.

const ID := "kaminarimon_tenrai"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const GOK := Color(0.6, 0.8, 1.0)
const TAS := ["A09080", "7A6A5C", "4A4038"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var yr := 5.0 * sqrt(maxf(1.0, VFX.yog))   # gerçek vuruş yarıçapı (pj.hit yoğurmayla genişletir)
	_uyari(v, at, yr)
	var cw: WeakRef = weakref(c)
	pj.after(0.7, func():
		_sutun(v, at, yr)
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			return
		pj.hit(cx, at + Vector3.UP, 5.0, pj.inf(cx, ID, 3.0, {"knock": 14.0, "launch": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.15}))
		pj.shake(1.2))
	Sfx.play("thunder", at, 0.6)


## Ön uyarı 0-0.7 sn: gökte halka (6 m) daralıp parlar ve döner; yerde gerçek alanın kesik ince sınırı belirir
static func _uyari(v: Dictionary, at: Vector3, yr: float) -> void:
	var gok := Node3D.new()
	R.sahne().add_child(gok)
	gok.global_position = at + Vector3.UP * 30.0
	var h := R.mi(v, "halka", R.simsek("G", 1.5), {"titre": 0.12, "sik": 14.0, "sonum": 1.0})
	gok.add_child(h)
	var sinir := R.mi(v, "uyari", R.simsek("G", 1.1), {"yuru": 0.0, "titre": 0.0})
	gok.add_child(sinir)
	sinir.top_level = true
	sinir.global_position = at + Vector3.UP * 0.06
	sinir.scale = Vector3.ONE * yr
	Sfx.play("charge", at + Vector3.UP * 20.0, 0.5, 0.5)
	R.surec(gok, 0.95, func(x: float):
		var u := clampf(x / 0.7, 0.0, 1.0)
		h.scale = Vector3.ONE * lerpf(7.5, 4.5, u * u)
		h.rotate_y(0.035 + 0.05 * u)
		h.set_instance_shader_parameter("sonum", clampf(0.75 - u * 0.75, 0.0, 1.0) if x < 0.7 else clampf((x - 0.7) / 0.2, 0.0, 1.0))
		sinir.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.05)
		sinir.set_instance_shader_parameter("sonum", 0.35 if x < 0.7 else clampf(0.35 + (x - 0.7) / 0.15, 0.0, 1.0)))


## Aktif evre: sütun 0.04 sn'de gökten yere iner, 0.25 sn tam, sonra lifler önce söner; taban yassılaşır, damarlar dışa koşar (art iz 1.6 sn)
static func _sutun(v: Dictionary, at: Vector3, yr: float) -> void:
	var uzak := R.kamera_uzak(at)
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var s := R.mi(v, "sutun", R.simsek("G", 1.7), {"yuru": 0.0, "titre": 0.25, "sik": 12.0})
	kok.add_child(s)
	var tb := R.mi(v, "taban", R.simsek("G", 1.7), {"titre": 0.05, "sik": 20.0, "sonum": 1.0})
	kok.add_child(tb)
	var dm := R.mi(v, "damar", R.simsek("G", 1.3), {"yuru": 0.0, "titre": 0.03, "sik": 10.0})
	kok.add_child(dm)
	dm.scale = Vector3(yr / 5.0, 1.0, yr / 5.0)
	var l := R.isik(kok, 9.0, 20.0, GOK)
	if l:
		l.position = Vector3.UP * 3.0
	Sfx.play("thunder", at, 0.45, 1.0)
	Sfx.play("boom", at, 0.6, 0.6)
	R.surec(kok, 1.7, func(x: float):
		s.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.4, 0.0, 1.0))
		var yas := clampf((x - 0.04) / 0.08, 0.0, 1.0)
		tb.scale = Vector3(0.6 + 0.6 * yas, 1.0 - 0.6 * yas, 0.6 + 0.6 * yas)
		tb.set_instance_shader_parameter("sonum", 1.0 - yas if x < 0.2 else clampf((x - 0.2) / 0.35, 0.0, 1.0))
		dm.set_instance_shader_parameter("yuru", clampf((x - 0.04) / 0.2, 0.0, 1.0) * 1.05)
		dm.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 1.4, 0.0, 1.0))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf((x - 0.1) / 0.5, 0.0, 1.0)))
	# taş parçaları ve kuru toz (yalnız yakında); suda halka
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 2.5, "impact")
	elif uzak < 45.0:
		_taslar(v, at)
		var toz := R.KO.kor(14, 1.2, Vector3.UP, 60.0, 2.0, 6.0, true, false)
		var pm := toz.process_material as ParticleProcessMaterial
		var gr := Gradient.new()
		gr.colors = PackedColorArray([Color(0.6, 0.53, 0.44), Color(0.42, 0.37, 0.32)])
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		pm.color_ramp = gt
		pm.gravity = Vector3(0, -5.0, 0)
		R.sahne().add_child(toz)
		toz.global_position = at + Vector3.UP * 0.2
		toz.get_tree().create_timer(1.0).timeout.connect(toz.queue_free)
		var k := R.kivilcim(16, 0.8, Vector3.UP, 75.0, 4.0, 11.0, ["D9F5FF", "559CED"])
		R.sahne().add_child(k)
		k.global_position = at + Vector3.UP * 0.3
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(yr * 2.0, 3.0, yr * 2.0)
	dc.cull_mask = 0xFFFFF
	R.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(9.0)
	tw.tween_property(dc, "modulate:a", 0.0, 3.0)
	tw.tween_callback(dc.queue_free)
	R.YI.ekle(at, yr * 1.4, R.YI.RUZGAR, 0.8, Vector3.ZERO, 1.4)
	R.YI.ekle(at, yr * 0.8, R.YI.YANIK, 12.0)


## Yerden kalkan pahlı taşlar: balistik yay, yere düşünce durur, sonra çözülür
static func _taslar(v: Dictionary, at: Vector3) -> void:
	var mat := R.govde(TAS)
	for k in 5:
		var m := R.mi(v, "kaya%d" % (k % 3), mat)
		R.sahne().add_child(m)
		var a := randf() * TAU
		var p := at + Vector3(cos(a), 0.2, sin(a)) * randf_range(0.8, 1.8)
		m.global_position = p
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var hz := Vector3(cos(a) * randf_range(2.0, 4.5), randf_range(6.0, 9.5), sin(a) * randf_range(2.0, 4.5))
		var don := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		var st := {"p": p, "v": hz, "yerde": false, "x": 0.0}
		R.surec(m, 2.2, func(x: float):
			var dt: float = x - float(st["x"])
			st["x"] = x
			if not st["yerde"]:
				st["v"] += Vector3(0, -22.0, 0) * dt
				st["p"] += st["v"] * dt
				var g := Game.terrain_height(st["p"].x, st["p"].z)
				if st["p"].y < g + 0.08 and st["v"].y < 0.0:
					st["p"].y = g + 0.08
					st["yerde"] = true
				m.global_position = st["p"]
				m.rotation += don * dt
			m.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.6, 0.0, 1.0)))
