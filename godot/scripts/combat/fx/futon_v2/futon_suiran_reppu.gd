extends RefCounted
## Fūton: Suiran Reppū v2 (Fūton rehberi kart 058): yeşilimsi rüzgâr burgaçları etrafından yükselir, yaprakları ve düşmanları kesip savurur.
## Oynanış eskisiyle birebir (futon_fx_c.futon_suiran_reppu): meşguliyet 1.0; 0 / 0.2 / 0.4 / 0.6 sn'de atanın 4 m çevresinde dört burgaç,
## her biri 1 m yukarıda 3 m isabet (çarpan 0.4, savurma 6, fırlatma 6, ağır, kanama 2); rüzgâr sesi.
## Görsel: plan/blender/futon/v2/futon_suiran_reppu.py → data/fx_futon_suiran_reppu.bin (yeşim tonlu).
## Her burgaç: ince yeşim sarmallar yerden yükselir, alt kollar dışa, üstler yukarı açılır; tepeden beş küçük yeşim kesik dışa fırlar.
## Gerçek bitki olan yerde sarmallarda kenar döndüren yapraklar tırmanır, sonunda dışa savrulup ağırlaşarak düşer; bitki yoksa yalnız yeşil akım.

const ID := "futon_suiran_reppu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const J3 := ["2F6B55", "7FC79A", "D9F7DF"]
const YP := ["3E5E22", "6E9A3C", "A8C860"]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position)
	for k in 4:
		pj.after(k * 0.2, func():
			var a = TAU * k / 4.0
			var q = at + Vector3(cos(a), 0, sin(a)) * 4.0
			if not v.is_empty():
				_burgac(v, q, k)
			pj.hit(c, q + Vector3.UP, 3.0, pj.inf(c, ID, 0.4, {"knock": 6.0, "launch": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0})))
	Sfx.play("wind", at, 0.8)


static func _burgac(v: Dictionary, q: Vector3, k: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = q
	kok.rotation.y = k * 1.7
	var J := O.akim(J3)
	var su := O.mi(v, "sutun", J, {"yuru": 0.0, "akis": -9.0, "bosluk": 0.3})
	var kl := O.mi(v, "kol", J, {"yuru": 0.0, "akis": 8.0, "bosluk": 0.25})
	kok.add_child(su)
	kok.add_child(kl)
	var uzak := O.kamera_uzak(q)
	var yesil: bool = FutonLib.has_leaves(q)
	var yapraklar: Array = []
	if yesil and uzak < 40.0:
		var YM := O.akim(YP)
		for i in (8 if uzak < 18.0 else 4):
			var y := O.mi(v, "yaprak", YM, {"akis": 0.0, "bosluk": 0.0})
			y.scale = Vector3.ONE * randf_range(1.3, 2.0)
			kok.add_child(y)
			yapraklar.append([y, randf() * TAU, randf_range(0.0, 0.4), randf_range(9.0, 14.0), Vector3.ZERO])
	Sfx.play("wind", q, 1.3, 0.45)
	O.YI.ekle(q, 2.6, O.YI.RUZGAR, 1.0, Vector3.ZERO, 1.2)
	if uzak < 35.0:
		var gc: Color = FutonLib.ground_col(q)
		var z := O.zerre(8, 0.8, Vector3.UP, 40.0, 1.5, 3.5, [gc, gc.darkened(0.3)])
		O.sahne().add_child(z)
		z.global_position = q + Vector3.UP * 0.15
		z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	# tepeden dışa fırlayan beş kesik (0.5 sn'de)
	var hl: Array = []
	for j in 5:
		var h := O.mi(v, "hilal", J, {"yuru": 0.0, "akis": 10.0, "bosluk": 0.1})
		h.visible = false
		kok.add_child(h)
		var a := TAU * j / 5.0 + k
		hl.append([h, Vector3(cos(a), randf_range(-0.3, 0.2), sin(a)).normalized()])
	O.surec(kok, 1.6, func(x: float):
		var ac := clampf(x / 0.3, 0.0, 1.0)
		var son := clampf((x - 1.0) / 0.5, 0.0, 1.0)
		su.set_instance_shader_parameter("yuru", ac * 1.05)
		kl.set_instance_shader_parameter("yuru", clampf((x - 0.12) / 0.3, 0.0, 1.0) * 1.05)
		su.set_instance_shader_parameter("sonum", son)
		kl.set_instance_shader_parameter("sonum", son)
		su.rotation.y = x * 6.5
		kl.rotation.y = x * 3.0
		for e in hl:
			var h: MeshInstance3D = e[0]
			var hu := clampf((x - 0.5) / 0.45, 0.0, 1.0)
			h.visible = x > 0.5 and hu < 1.0
			if h.visible:
				var d: Vector3 = e[1]
				h.position = Vector3(0, 7.6, 0) + d * hu * 4.0
				h.basis = Basis.looking_at(d, Vector3.UP).rotated(d, x * 9.0)
				h.set_instance_shader_parameter("yuru", minf(1.05, hu * 4.0))
				h.set_instance_shader_parameter("sonum", clampf((hu - 0.5) / 0.5, 0.0, 1.0))
		# yapraklar: sarmalda tırmanır, kenar döndürür; 1.0 sn'den sonra dışa savrulup ağırlaşarak düşer
		for e in yapraklar:
			var y: MeshInstance3D = e[0]
			var tu := clampf((x - float(e[2])) / 1.0, 0.0, 1.0)
			if x < 1.0 + float(e[2]) * 0.3:
				var a2: float = float(e[1]) + tu * float(e[3])
				var r := 0.5 + 1.0 * tu
				y.position = Vector3(cos(a2) * r, 0.3 + 6.5 * tu, sin(a2) * r)
				e[4] = Vector3(cos(a2), 0.4, sin(a2)) * 5.0
			else:
				var vel: Vector3 = e[4]
				vel.y -= 9.0 / 60.0
				e[4] = vel * 0.985
				y.position += vel / 60.0
			y.rotation = Vector3(x * 17.0 + float(e[1]), x * 11.0, x * 7.0)
			y.visible = x > float(e[2]))
