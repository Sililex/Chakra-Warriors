extends RefCounted
## Raiton v2 kart 081-090 küçük yerleştirme araçları (görünen şekil YOK: her teknik kendi data/fx_<id>.bin meshini verir).
## Kayıt bu dosyayı teknik sanmaz (adı bir jutsu kimliği değil).

const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


## Blender +Y (Godot -Z) boyunca 0..1 kurulmuş şeridi a'dan b'ye gerer (boy ölçeği yalnız uzun eksende)
static func ger(n: Node3D, a: Vector3, b: Vector3, kalin := 1.0) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.02 or not n.is_inside_tree():
		return
	var up := Vector3.UP if absf(d.y / L) < 0.97 else Vector3.RIGHT
	n.global_transform = Transform3D(Basis.looking_at(d / L, up).scaled(Vector3(kalin, kalin, L)), a)


## Şimşek kanalı örneği (sahneye eklenir); prm: yuru, sonum, titre, sik, guc
static func kanal(v: Dictionary, ad: String, aile, prm := {}, parlak := 1.6) -> MeshInstance3D:
	var m := O.mi(v, ad, O.simsek(aile, parlak), prm)
	return m


## a → b arası kısa ömürlü kanal: kökten uca yürür (0.04 sn), durur, ince lifler önce söner
static func kopru(v: Dictionary, ad: String, aile, a: Vector3, b: Vector3, sure := 0.3, kalin := 1.0, titre := 0.06) -> MeshInstance3D:
	var m := kanal(v, ad, aile, {"titre": titre, "yuru": 0.0})
	O.sahne().add_child(m)
	ger(m, a, b, kalin)
	O.surec(m, sure, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - sure * 0.35) / (sure * 0.65), 0.0, 1.0)))
	return m


## Yer izi (tekniğin kendi dokusu), yavaşça silinir
static func iz(v: Dictionary, doku: String, at: Vector3, boyut: float, omur := 8.0, don := -1.0) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(doku)
	if tx == null or WaterWaves.ground_on_water(at, boyut * 0.5, "decal"):   # suda iz yok, alçak halka
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boyut, 2.0, boyut)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU if don < 0.0 else don
	var tw := dc.create_tween()
	tw.tween_interval(omur * randf_range(0.8, 1.1))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Pahlı taş parçaları (tekniğin kendi taşları): yerden kalkar, döner, düşer, yerde kısa durup çözülür
static func taslar(v: Dictionary, adlar: Array, at: Vector3, adet: int, hiz: float, renk3: Array, yukari := 1.0, olcek := 1.0) -> void:
	if O.kamera_uzak(at) > 45.0:
		return
	var mat := O.govde(renk3)
	for i in adet:
		var t := DO.mi(v, String(adlar[i % adlar.size()]), mat, {}, false)
		O.sahne().add_child(t)
		var yon := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
		var p0 := at + yon * randf_range(0.2, 1.0) + Vector3.UP * 0.1
		t.global_position = p0
		t.scale = Vector3.ONE * randf_range(0.6, 1.2) * olcek
		var vel := yon * hiz * randf_range(0.35, 1.0) + Vector3.UP * hiz * yukari * randf_range(0.8, 1.4)
		var don := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		var st := {"p": p0, "v": vel, "yer": false, "son": 0.0}
		var sure := randf_range(1.6, 2.2)
		O.surec(t, sure, func(x: float):
			var dt := 1.0 / maxf(30.0, Engine.get_frames_per_second())
			if not st["yer"]:
				st["v"] = Vector3(st["v"]) + Vector3(0, -22.0, 0) * dt
				st["p"] = Vector3(st["p"]) + Vector3(st["v"]) * dt
				var g := Game.terrain_height(st["p"].x, st["p"].z)
				if st["p"].y < g + 0.08 and st["v"].y < 0.0:
					st["p"] = Vector3(st["p"].x, g + 0.08, st["p"].z)
					st["yer"] = true
				t.rotation += don * dt
				t.global_position = st["p"]
			t.set_instance_shader_parameter("sonum", clampf((x - sure + 0.5) / 0.5, 0.0, 1.0)))


## Toprakta kısa kuru toz (yüzey: su yoksa)
static func toz(at: Vector3, adet: int, yaricap: float, hiz: float) -> void:
	if O.kamera_uzak(at) > 50.0:
		return
	var wl := WaterWaves.surface_at(at, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), yaricap, "impact")
		return
	var p := DO.toz(adet, yaricap, Vector3.UP, 70.0, hiz * 0.5, hiz, ["B6A58C", "6E6457"], true, 0.8)
	O.sahne().add_child(p)
	p.global_position = at + Vector3.UP * 0.1
	p.get_tree().create_timer(1.4).timeout.connect(p.queue_free)


## Temas kıvılcımı (taşta / metalde keskin kısa çizgiler); renkler [açık, ana]
static func kivilcim(at: Vector3, adet: int, yon: Vector3, renk := ["E8FCFF", "64CFFF"]) -> void:
	var u := O.kamera_uzak(at)
	if u > 40.0:
		return
	var k := O.kivilcim(adet if u < 15.0 else maxi(2, adet / 3), 0.15, yon, 70.0, 4.0, 10.0, renk)
	O.sahne().add_child(k)
	k.global_position = at
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)


## Kısa ışık (gölgesiz, en çok 4): enerji 'sure' boyunca söner
static func isik(at: Vector3, enerji: float, menzil: float, sure: float, renk := Color(0.45, 0.75, 1.0)) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l := O.isik(n, enerji, menzil, renk)
	O.surec(n, sure, func(x: float):
		if l:
			l.light_energy = enerji * (1.0 - x / sure))
