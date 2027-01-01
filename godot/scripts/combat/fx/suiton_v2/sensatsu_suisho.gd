extends RefCounted
## Hijutsu: Sensatsu Suishō v2 (Suiton rehberi kart 094): her yönden merkeze kilitlenen iğne çemberi.
## Oynanış eskisiyle birebir (suiton_g7.sensatsu_suisho): meşguliyet 0.9, hedef menzili 22 (hedef yoksa 8 m ileri), merkez hedefin 1 m
## üstü (atış anında sabitlenir); 60 iğne 3.5-5 m çevrede; 0.6 sn sonra 0.15 sn'de merkeze saplanır; 2.4 m içine 2.2 hasar
## (savurma 2, ağır, kanama 6).
## Görsel: plan/blender/suiton/v2/sensatsu_suisho.py → data/fx_sensatsu_suisho.bin. Zerreler alttan farklı yüksekliklere kalkıp askıda durur,
## iğneye uzayarak hedefe döner, sonra hep birlikte içeri hızlanır (ortada siluet boşluğu); uçlar kesişince ince beyaz çizgi ağı açılır.
## 60 iğne tek çoklu örnekte (MultiMesh), konumlar her kare.

const ID := "sensatsu_suisho"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const N := 60


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = (tt.global_position + Vector3.UP) if tt else c.global_position + pj.fwd(c, t) * 8.0 + Vector3.UP
	var H := {"c": c}   # sonra çalışan kapanışlar yapanı doğrudan tutmaz (silinmiş yakalama)
	var J := O.su("J")
	var P: Array = []
	for i in N:
		var dir := Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)).normalized()
		var p := at + dir * randf_range(3.5, 5.0)
		var b0 := Basis.from_euler(Vector3(randf() * TAU, randf() * TAU, 0))
		P.append([p, randf() * 0.12, Quaternion(b0), randf_range(0.8, 2.0), randf() * TAU])
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var mz := _mm(v, "zerre", J)
	var mg := _mm(v, "igne", J)
	kok.add_child(mz)
	kok.add_child(mg)
	mg.set_instance_shader_parameter("salinim", 0.02)
	var uzak := O.kamera_uzak(at)
	O.surec(kok, 0.76, func(x: float):
		var zm: MultiMesh = mz.multimesh
		var gm: MultiMesh = mg.multimesh
		for i in N:
			var e: Array = P[i]
			var p: Vector3 = e[0]
			var x2: float = x - float(e[1])
			var ic: Vector3 = (at - p).normalized()
			var lp := p - at
			# A 0-0.3: alttan kalkıp askıda durur
			var ka := 1.0 - pow(1.0 - clampf(x2 / 0.3, 0.0, 1.0), 3.0)
			var zp := lp + Vector3(0, -float(e[3]) * (1.0 - ka), 0) + Vector3(0, 0.05 * sin(x * 9.0 + float(e[4])), 0)
			# B 0.3-0.5: iğneye uzar, hedefe döner; C 0.5-0.6 bekler; D 0.6-0.75 içeri hızlanır (0.45 m boşluk)
			var b := clampf((x2 - 0.3) / 0.2, 0.0, 1.0)
			var zs := 1.0 - b
			zm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.001, zs)), zp))
			var q := (e[2] as Quaternion).slerp(Quaternion(Basis.looking_at(ic, Vector3.UP if absf(ic.y) < 0.98 else Vector3.RIGHT)), b * b * (3.0 - 2.0 * b))
			var d := clampf((x - 0.6) / 0.15, 0.0, 1.0)
			var gp := zp.lerp(-ic * 0.45 - ic * 0.5, d * d)
			var gs := Vector3(1.0, 1.0, maxf(0.001, b)) * (0.0 if b <= 0.0 or x > 0.75 else 1.0) * (1.0 + 0.5 * d)
			gm.set_instance_transform(i, Transform3D(Basis(q).scaled(Vector3.ONE) * Basis.from_scale(Vector3(maxf(gs.x, 0.001), maxf(gs.y, 0.001), maxf(gs.z, 0.001))), gp)))
	Sfx.play("water", c.global_position, 1.5)
	pj.after(0.6, func():
		Sfx.play("whoosh", at, 1.9, 0.7)
		pj.after(0.15, func():
			_patla(pj, v, J, at, uzak)
			if is_instance_valid(H["c"]):
				pj.hit(H["c"], at, 2.4, pj.inf(H["c"], ID, 2.2, {"knock": 2.0, "kind": "heavy", "element": "suiton", "bleed": 6.0}))))


static func _mm(v: Dictionary, ad: String, mat: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = (v.get("m", {}) as Dictionary).get(ad)
	mm.instance_count = N
	for i in N:
		mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-7, -8, -7), Vector3(14, 15, 14))
	m.set_instance_shader_parameter("dalga", 0.0)
	m.set_instance_shader_parameter("kopuk", 1.0)
	return m


## Uçların kesişmesi: ince beyaz çizgi ağı + kısa sivri patlama + damlalar; yerde küçük ıslak iz
static func _patla(pj, v: Dictionary, J: Material, at: Vector3, uzak: float) -> void:
	var ag := O.mi(v, "ag", J, {"dalga": 0.0, "kopuk": 1.0})
	var pt := O.mi(v, "patla", J, {"dalga": 0.05, "akis": -3.0})
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = at
	k.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	k.add_child(ag)
	k.add_child(pt)
	O.surec(k, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 2.0)
		ag.scale = Vector3.ONE * (0.3 + 2.4 * u + 0.6 * x)
		ag.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.3, 0.0, 1.0))
		var w := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 2.0)
		pt.scale = Vector3.ONE * (0.3 + 1.4 * w)
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.35, 0.0, 1.0)))
	if uzak < 50.0:
		var dm := O.damla(30 if uzak < 20.0 else 12, 0.4, Vector3.UP, 180.0, 4.0, 8.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = at
		dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)
	var g: Vector3 = pj.gp(at)
	if at.y - g.y < 3.5:
		O.YI.ekle(g, 2.5, O.YI.SU, 5.0)
		if not WaterWaves.ground_on_water(g, 2.5, "water"):
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
			dc.size = Vector3(5.0, 3.0, 5.0)
			dc.upper_fade = 0.5
			dc.lower_fade = 0.5
			O.sahne().add_child(dc)
			dc.global_position = g + Vector3(0, 0.4, 0)
			dc.rotation.y = randf() * TAU
			var tw := dc.create_tween()
			tw.tween_interval(3.0)
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	Sfx.play("water", at, 1.4)
	Sfx.play("slash", at, 1.3, 0.6)
