extends RefCounted
## Kazanami v2 (Fūton rehberi 070, palet H): avuç noktasından ardışık yer halkaları.
## Oynanış eskisiyle birebir (futon_g3.kazanami): meşguliyet 0.7; 0.25 sn'de merkez atanın ayağında (yerde) sabitlenir;
## 0 / 0.16 / 0.32 sn'de 5 / 8 / 11 m halka: rüzgâr yanan zemini büyütür, içindeki düşmanlara vuruş 0.35 (savurma 9 dışa, kaldırma 1, ağır);
## sarsıntı 0.4.
## Görsel: plan/blender/futon/v2/kazanami.py → data/fx_kazanami.bin. Avuç yere basınca basık basınç halkası + ışınsal çizgiler; her halka
## aynı noktadan genişler (kalın kalkık ön yay + arkada kesik ince halkalar, her birinin kırığı ayrı); ön çizgi geçince çim ve toz
## sırayla yatar; ön kenar hedefe varınca orada küçük itiş yayı açılır. Merkez dünyada sabittir (atanın sonraki adımına taşınmaz).

const ID := "kazanami"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const ACIL := 0.24   # halkanın tam yarıçapa açılma süresi


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	if not v.is_empty():
		_avuc(v, pj.gp(pj.hand_pos(c, true)))
	var h := {"c": c}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.25, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var at: Vector3 = pj.gp(cc.global_position) + Vector3.UP * 0.4
		for k in 3:
			pj.after(k * 0.16, func():
				var R := 5.0 + k * 3.0
				if not v.is_empty():
					_halka(v, at - Vector3.UP * 0.4, R, k)
				GroundFX.wind(at, R)   # rüzgâr yanan zemini büyütür
				var c2 = h["c"]
				if not is_instance_valid(c2):
					return
				for e in pj.enemies_near(c2, at, R):
					if pj.live(e):
						var dv: Vector3 = e.global_position - at
						dv.y = 0
						pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c2, ID, 0.35, {"knock": 9.0, "launch": 1.0, "kind": "heavy", "element": "fuuton", "dir": dv.normalized()}))
						if not v.is_empty():
							_itis_gec(pj, v, e.global_position, dv, R)
				Sfx.play("wind", at, 0.8 + 0.1 * k, 0.6))
		pj.shake(0.4)
		Sfx.play("wind", at, 0.9))


## Avuç basışı (0.2-0.5 sn): yerde basık halka içe çöker, kısa ışınsal çizgiler
static func _avuc(v: Dictionary, p: Vector3) -> void:
	var m := O.mi(v, "avuc", O.akim("H"), {"yuru": 0.0, "akis": 3.0, "bosluk": 0.1})
	O.sahne().add_child(m)
	m.global_position = p + Vector3.UP * 0.03
	m.visible = false
	O.surec(m, 0.5, func(x: float):
		if x < 0.18:
			return
		m.visible = true
		var u := (x - 0.18) / 0.32
		m.scale = Vector3(lerpf(1.6, 0.9, u), 1.0, lerpf(1.6, 0.9, u))
		m.set_instance_shader_parameter("yuru", clampf(u / 0.25, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))


## Halka: aynı merkezden 0.24 sn'de R'ye açılır (ön yay kalkık), sonra hafif ileri kayarak söner; çim / toz ön çizgiyle yatar
static func _halka(v: Dictionary, g: Vector3, R: float, k: int) -> void:
	var m := O.mi(v, "halka%d" % k, O.akim("H"), {"yuru": 2.0, "akis": 2.0, "bosluk": 0.05})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.05
	m.rotation.y = randf() * TAU
	m.scale = Vector3(0.3, 2.5, 0.3)
	O.surec(m, ACIL + 0.3, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / ACIL, 0.0, 1.0), 2.0)
		var r := lerpf(0.3, R, u) + maxf(0.0, x - ACIL) * 4.0
		m.scale = Vector3(r, 2.5 + 1.5 * (1.0 - u), r)
		m.set_instance_shader_parameter("sonum", clampf((x - ACIL) / 0.3, 0.0, 1.0)))
	O.YI.ekle(g, R, O.YI.RUZGAR, 0.6, Vector3.ZERO, 1.2)
	var uzak := O.kamera_uzak(g)
	if uzak < 45.0:
		var yc := FutonLib.ground_col(g)
		var renk := ["5E8A3A", "3E5F2A"] if FutonLib.has_leaves(g) else [yc.to_html(false), yc.darkened(0.3).to_html(false)]
		var z := O.zerre(14 if uzak < 15.0 else 6, 0.4, Vector3.UP, 30.0, 0.5, 1.5, renk)
		var pm := z.process_material as ParticleProcessMaterial
		pm.radial_velocity_min = R / ACIL * 0.7
		pm.radial_velocity_max = R / ACIL * 0.9
		pm.damping_min = 12.0
		pm.damping_max = 18.0
		O.sahne().add_child(z)
		z.global_position = g + Vector3.UP * 0.15
		z.get_tree().create_timer(1.0).timeout.connect(z.queue_free)


## Ön kenar hedefe vardığında (uzaklık / R oranında gecikmeyle) hedefte dışa bakan küçük itiş yayı
static func _itis_gec(pj, v: Dictionary, ep: Vector3, dv: Vector3, R: float) -> void:
	var dis := dv.normalized() if dv.length() > 0.1 else Vector3.FORWARD
	var gec := clampf(dv.length() / R, 0.0, 1.0) * ACIL * 0.7
	pj.after(gec, func():
		var m := O.mi(v, "itis", O.akim("H"), {"yuru": 0.0, "akis": 4.0, "bosluk": 0.1})
		O.sahne().add_child(m)
		m.global_position = Vector3(ep.x, FutonLib.floor_at(ep).y, ep.z)
		m.look_at(m.global_position + dis, Vector3.UP)
		var p0 := m.global_position
		O.surec(m, 0.35, func(x: float):
			m.global_position = p0 + dis * (6.0 * x - 6.0 * x * x / 0.7)   # 6 m/sn başlar, yavaşlayarak durur
			m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 2.0)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0))))
