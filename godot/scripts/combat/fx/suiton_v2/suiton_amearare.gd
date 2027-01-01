extends RefCounted
## Suiton: Amearare v2 (Suiton rehberi kart 076): yukarı atılıp sert damlalara ayrılan su dolusu. Su tek yay halinde yukarı fırlar, tepeye
## yaklaşınca alt yüzü boncuklanır ve boncuk kümesine ayrılır; alana künt, yuvarlak parlak alınlı damlalar çok kısa izlerle yağar
## (kesici iğne değil). Her damla yere değince minik bir taç, ardından ince bir zemin halkası; alanda seyrek ıslak leke kalır.
## Oynanış eskisiyle birebir (suiton_g4.amearare): meşguliyet 0.8, menzil 26 (hedef yoksa 12 m ileri), yukarı atış (hız 30, ömür 0.4,
## yarıçap 0.6, 0.1 hasar), 0.5 sn sonra 2 sn boyunca 6 m içindeki düşmanlara 0.48 sn'de bir 0.35 hasar (knock 0.5, light).
## Görsel: plan/blender/suiton/v2/suiton_amearare.py → data/fx_suiton_amearare.bin. Damlalar çoklu örnek (her kare konum).

const ID := "suiton_amearare"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const R := 6.0
const SURE := 2.0
const YUK := 16.0


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var bas: Node3D = null
	if not v.is_empty():
		bas = Node3D.new()
		var y := O.mi(v, "yay", O.su("J"), {"dalga": 0.03, "akis": 3.0, "salinim": 0.05, "kopuk": 1.0})
		y.scale = Vector3(0.5, 0.5, 0.3)
		bas.add_child(y)
		var tw := y.create_tween()
		tw.tween_property(y, "scale", Vector3.ONE, 0.12)
	var pr = pj.shot(c, c.global_position + Vector3.UP * 1.5, Vector3.UP, 30.0, bas, pj.inf(c, "suiton_amearare", 0.1, {"element": "suiton"}), null, false, 0.4, func(p, _h):
		if not v.is_empty():
			_boncuk(v, p, at))
	pr.radius = maxf(0.5, 0.6)
	var h := {"c": c}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	pj.after(0.5, func():
		if not v.is_empty():
			_dolu(v, at)
		pj.every(SURE, 0.12, func(i, _k):
			var cc = h["c"]
			if i % 4 == 0 and is_instance_valid(cc):
				for e in pj.enemies_near(cc, at, R):
					if pj.live(e):
						pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, "suiton_amearare", 0.35, {"knock": 0.5, "kind": "light", "element": "suiton"}))
			if i % 3 == 0:
				Sfx.play("step_water", at + Vector3(randf_range(-R, R), 0.3, randf_range(-R, R)), randf_range(1.3, 1.8), 0.45), Callable()))
	Sfx.play("water", c.global_position, 1.0)


## Tepede kütle boncuk kümesine ayrılır, alanın üstüne açılır
static func _boncuk(v: Dictionary, p: Vector3, at: Vector3) -> void:
	var m := O.mi(v, "boncuk", O.su("J"), {"dalga": 0.0, "akis": 1.0})
	O.sahne().add_child(m)
	m.global_position = p
	var hedef := at + Vector3.UP * YUK
	O.surec(m, 0.45, func(x: float):
		var u := _yum(x / 0.35)
		m.global_position = p.lerp(hedef, u * 0.6)
		m.scale = Vector3(0.6 + 2.4 * u, 0.6 + 0.8 * u, 0.6 + 2.4 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.15, 0.0, 1.0)))
	Sfx.play("water", p, 1.5, 0.6)


## Dolu: damla / taç / halka çoklu örnekleri; her kare hesaplanır
static func _dolu(v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var n := 90 if uzak < 30.0 else (50 if uzak < 60.0 else 24)
	var J := O.su("J")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var mm := []
	for ad in ["dolu", "sicra", "halka"]:
		var mmi := MultiMeshInstance3D.new()
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.mesh = (v.get("m", {}) as Dictionary).get(ad)
		m.instance_count = n
		mmi.multimesh = m
		mmi.material_override = J
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.set_instance_shader_parameter("dalga", 0.0)
		mmi.set_instance_shader_parameter("akis", 1.0 if ad == "dolu" else 2.0)
		mmi.custom_aabb = AABB(Vector3(-R - 2.0, -4.0, -R - 2.0), Vector3(R * 2.0 + 4.0, YUK + 6.0, R * 2.0 + 4.0))
		kok.add_child(mmi)
		mm.append(m)
	# damla planı: çıkış anı, yer (yerel), yer yüksekliği, boy
	var plan := []
	for i in n:
		var a := randf() * TAU
		var r := sqrt(randf()) * R
		var q := Vector3(cos(a) * r, 0.0, sin(a) * r)
		var g := Game.jutsu_floor_at(at + q).y - at.y
		plan.append([SURE * float(i) / n + randf_range(0.0, 0.05), q, g, randf_range(0.8, 1.25)])
	var sifir := Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -50, 0))
	O.surec(kok, SURE + 1.4, func(x: float):
		for i in n:
			var e: Array = plan[i]
			var tau: float = x - float(e[0])
			var q: Vector3 = e[1]
			var g: float = e[2]
			var s: float = e[3]
			var yy := YUK - (20.0 * tau + 5.0 * tau * tau)
			var dus := 0.0
			if tau > 0.0 and yy > g:
				(mm[0] as MultiMesh).set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s, s * 1.15, s)), Vector3(q.x, yy, q.z)))
			else:
				(mm[0] as MultiMesh).set_instance_transform(i, sifir)
			if tau > 0.0 and yy <= g:
				# çarpma anı: denklemin köküyle yerel zaman
				var tc := (-20.0 + sqrt(400.0 + 20.0 * (YUK - g))) / 10.0
				dus = tau - tc
			if dus > 0.0 and dus < 0.25:
				var u := _yum(dus / 0.08) * (1.0 - _yum((dus - 0.12) / 0.13))
				(mm[1] as MultiMesh).set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s * (0.8 + 0.6 * dus / 0.25), maxf(0.02, u) * s, s * (0.8 + 0.6 * dus / 0.25))), Vector3(q.x, g + 0.02, q.z)))
			else:
				(mm[1] as MultiMesh).set_instance_transform(i, sifir)
			if dus > 0.05 and dus < 0.55:
				var w := (dus - 0.05) / 0.5
				(mm[2] as MultiMesh).set_instance_transform(i, Transform3D(Basis().scaled(Vector3(0.15 + 0.75 * w, maxf(0.02, 1.0 - w), 0.15 + 0.75 * w) * s), Vector3(q.x, g + 0.03, q.z)))
			else:
				(mm[2] as MultiMesh).set_instance_transform(i, sifir))
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(R * 2.2, 4.0, R * 2.2)
		dc.cull_mask = 0xFFFFF
		dc.modulate.a = 0.0
		O.sahne().add_child(dc)
		dc.global_position = at + Vector3.UP * 1.0
		var tw := dc.create_tween()
		tw.tween_property(dc, "modulate:a", 1.0, 1.2)
		tw.tween_interval(SURE + 2.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
