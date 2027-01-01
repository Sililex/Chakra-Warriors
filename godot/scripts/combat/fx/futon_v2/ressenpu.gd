extends RefCounted
## Ressenpū v2 (Fūton rehberi kart 032, palet V): geniş gövdeli kasırga.
## Oynanış eskisiyle birebir (futon_g5.ressenpu): meşguliyet 1.0, saç / kumaş savrulması, önde 20 m / ±30° / 4 m yükseklik tek alan
## isabeti (hasar 1.3, savurma 14, havaya 10, ağır), sarsıntı 0.6.
## Görsel: plan/blender/futon/v2/ressenpu.py → data/fx_ressenpu.bin.
## Hazırlık (salınımdan önceki 0.35 sn): ayak dibinde dış çemberi belirleyen alçak toz şeridi kendini çizer.
## Etkin: alçak ve geniş gövde koni boyunca yürür (zemine oturur); üç üst kol farklı yükseklikte farklı hızla dışa açılır,
## iç akım ters yönde hızlı döner, orta geniş boş kalır (ince hortum silüeti yok). Çim gövdenin altında yatar, tabanda toz.
## Çözülme: kollar uçtan söner; ağır taş parçaları yakına, hafif toz uzağa düşer. Her hareket her karede (60+ kare/sn).

const ID := "ressenpu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")

static var _tas_mat := {}


static func _tmat(col: Color) -> StandardMaterial3D:
	var key := col.to_html(false)
	if not _tas_mat.has(key):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.albedo_color = col
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		m.roughness = 0.95
		_tas_mat[key] = m
	return _tas_mat[key]


static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": c}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.after(maxf(0.0, rt - 0.35), func():
		if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
			return
		var g: Vector3 = pj.gp((tut["c"] as Node3D).global_position)
		var tb := O.mi(v, "taban", O.akim("V"), {"yuru": 0.0, "akis": 2.0, "bosluk": 0.3})
		O.sahne().add_child(tb)
		tb.global_position = g + Vector3.UP * 0.02
		tb.scale = Vector3(2.2, 1.6, 2.2)
		Sfx.play("wind", g, 0.6, 0.4)
		O.surec(tb, 0.55, func(x: float):
			if is_instance_valid(tut["c"]) and pj.live(tut["c"]):
				tb.global_position = pj.gp((tut["c"] as Node3D).global_position) + Vector3.UP * 0.02
			tb.rotation.y = x * 2.5
			tb.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.2)
			tb.set_instance_shader_parameter("sonum", clampf((x - 0.38) / 0.17, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var from = c.global_position + Vector3.UP * 1.0
	Dangle.gust(from + d * 10.0, d * 28.0, 12.0, 0.7)
	Combat.hit_zone(c, c.global_position, d, 20.0, 30.0, 4.0, pj.inf(c, ID, 1.3, {"knock": 14.0, "launch": 10.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	pj.shake(0.6)
	Sfx.play("wind", c.global_position, 0.5)
	if not v.is_empty():
		_govde(pj, v, c.global_position, Vector3(d.x, 0.0, d.z).normalized())


static func _govde(pj, v: Dictionary, c0: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(c0 + d * 8.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pj.gp(c0 + d * 1.5)
	var V := O.akim("V")
	var par: Array = []
	for e in [["taban", 2.0, 0.25, 1.5], ["ic", 4.0, 0.3, -12.0], ["kol0", 3.2, 0.4, 7.0], ["kol1", 2.8, 0.45, 5.0], ["kol2", 2.4, 0.5, 3.6]]:
		if uzak > 45.0 and e[0] == "ic":
			continue
		var m := O.mi(v, e[0], V, {"yuru": 0.0, "akis": e[1], "bosluk": e[2], "salinim": 0.04})
		kok.add_child(m)
		m.rotation.y = randf() * TAU
		par.append([m, float(e[3]), e[0] == "taban"])
	var son := {"t": 0.0, "iz": 0.0, "toz": 0.0, "dag": false}
	Sfx.play("whoosh", kok.global_position, 0.55, 0.9)
	O.surec(kok, 1.3, func(t: float):
		var dt := clampf(t - float(son["t"]), 0.0, 0.1)
		son["t"] = t
		var u := clampf(t / 0.85, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.2)
		var s := lerpf(1.5, 15.0, e)
		var R := lerpf(2.4, 6.2, e)
		var H := lerpf(3.0, 4.8, e)
		var g: Vector3 = pj.gp(c0 + d * s)
		kok.global_position = g
		var ac := clampf(t / 0.18, 0.0, 1.0)
		var sn := clampf((t - 0.85) / 0.4, 0.0, 1.0)
		for p in par:
			var m: MeshInstance3D = p[0]
			m.rotation.y += float(p[1]) * dt
			m.scale = Vector3(R * 1.05, 2.0, R * 1.05) if p[2] else Vector3(R, H, R)
			m.set_instance_shader_parameter("yuru", ac * 2.0)
			m.set_instance_shader_parameter("sonum", sn)
		# zemin tepkisi: çim gövde altında yatar; tabandan alçak toz dışa savrulur (tehlike çizgisinden soluk)
		son["iz"] = float(son["iz"]) + dt
		if float(son["iz"]) > 0.1 and t < 0.95:
			son["iz"] = 0.0
			O.YI.ekle(g, R * 0.9, O.YI.RUZGAR, 1.6, d, 1.0)
		son["toz"] = float(son["toz"]) + dt
		if float(son["toz"]) > 0.16 and t < 0.9 and uzak < 40.0:
			son["toz"] = 0.0
			var gc := FutonLib.ground_col(g)
			var a := randf() * TAU
			var z := O.zerre(6 if uzak < 15.0 else 3, 0.6, Vector3(cos(a), 0.35, sin(a)), 35.0, 2.0, 4.5, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = g + Vector3(cos(a), 0.0, sin(a)) * R * 0.85 + Vector3.UP * 0.15
			z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
		if t >= 0.85 and not son["dag"]:
			son["dag"] = true
			_dagil(pj, v, g, R, H, d, uzak))


## Dağılma: ağır parçalar yakına (gövde kenarından 1-3 m), hafif toz uzağa düşer
static func _dagil(pj, v: Dictionary, g: Vector3, R: float, H: float, d: Vector3, uzak: float) -> void:
	var gc := FutonLib.ground_col(g)
	var mat := _tmat(gc.darkened(0.35))
	var adet := 7 if uzak < 15.0 else (4 if uzak < 40.0 else 0)
	for i in adet:
		var a := randf() * TAU
		var p := g + Vector3(cos(a), 0.0, sin(a)) * R * randf_range(0.5, 0.8) + Vector3.UP * randf_range(1.0, H * 0.5)
		var m := MeshInstance3D.new()
		m.mesh = (v["m"] as Dictionary).get("tas_parca%d" % (i % 2))
		m.material_override = mat
		m.scale = Vector3.ONE * randf_range(0.8, 1.5)
		O.sahne().add_child(m)
		m.global_position = p
		m.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
		var hiz := Vector3(cos(a), 0.0, sin(a)) * randf_range(1.5, 3.5) + Vector3.UP * randf_range(0.5, 2.5)
		var don := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		var yer := FutonLib.floor_at(p).y
		var st := {"t": 0.0, "v": hiz, "yer": false}
		O.surec(m, 2.6, func(x: float):
			var dt := clampf(x - float(st["t"]), 0.0, 0.1)
			st["t"] = x
			if not st["yer"]:
				var vv: Vector3 = st["v"]
				vv.y -= 14.0 * dt
				st["v"] = vv
				var q := m.global_position + vv * dt
				if q.y <= yer + 0.08:
					q.y = yer + 0.08
					st["yer"] = true
					Sfx.play("step_stone", q, randf_range(0.8, 1.2), 0.25)
				else:
					m.rotation += don * dt
				m.global_position = q
			if x > 2.0:
				m.global_position.y -= dt * 0.25)   # yavaşça zemine gömülür
	if uzak < 40.0:
		for k in 3:
			var a := k * TAU / 3.0 + randf_range(-0.5, 0.5)
			var z := O.zerre(10 if uzak < 15.0 else 4, R * 0.5, Vector3(cos(a), 0.6, sin(a)), 45.0, 4.0, 8.0, [gc.to_html(false), gc.lightened(0.15).to_html(false)])
			(z.process_material as ParticleProcessMaterial).gravity = Vector3(0, -1.5, 0)
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * H * 0.5
			z.get_tree().create_timer(1.6).timeout.connect(z.queue_free)
	Sfx.play("wind", g, 0.4, 0.6)
