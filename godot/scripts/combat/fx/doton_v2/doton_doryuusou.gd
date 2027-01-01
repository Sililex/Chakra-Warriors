extends RefCounted
## Doton: Doryuusou v2 (Doton rehberi kart 001): yarılmış zeminden uzayan ince toprak mızrakları.
## Oynanış eskisiyle birebir (DotonFXD.doryuusou): 8 grup, k * 0.06 sn arayla, c + d * (2 + k * 1.8); her grupta tek isabet küresi
## (p + 1 m yukarı, yarıçap 1.6, hasar 9 * çarpan, itme 4, fırlatma 9, ağır, 0.03 duraklama) + yarık zemin bölgesi (3.0 * destan ölçeği).
## Görsel: plan/blender/doton/v2/doton_doryuusou.py -> data/fx_doton_doryuusou.bin. Mühürler biterken hedef hattında kısa yarıklar açılır;
## her grupta üç mızrak: koyu kök yakası yerinde kalır, açık uçlu gövde zeminin ALTINDAN 0.10 sn'de çıkar, 1.20 sn durur,
## uç kırılıp dibe düşer, gövde 0.40 sn'de geri çekilir; iri parçalar dipte kalıp çözülür. Her şey her karede (60+ kare/sn).

const ID := "doton_doryuusou"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX := preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic)
const BOY := [2.7, 3.2, 3.6, 2.95]          # mızrak boyu (Blender)
const KIR := [1.753, 1.965, 2.201, 1.938]   # kırılma yüksekliği (Blender çıktısı)
const T_CIK := 0.10
const T_DUR := 1.20
const T_IN := 0.40


## Mühür biterken (salınımdan 0.3 sn önce): avuç inerken hedef hattında kısa çatlaklar
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.3), func():
		if not pj.live(c):
			return
		var v := O.yukle(ID)
		if v.is_empty():
			return
		var d: Vector3 = c.face_dir()
		d.y = 0.0
		d = d.normalized() if d.length() > 0.01 else Vector3.FORWARD
		for k in 3:
			var p := Game.jutsu_floor_at(c.global_position + d * (1.6 + k * 1.5))
			_yarik(v, p, d, 0.25 + k * 0.06, 0.18, 0.4 + 0.3 * (2 - k)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "doton")
	var d: Vector3 = Jutsu._aim(c, t)
	d.y = 0
	d = d.normalized()
	var side := d.cross(Vector3.UP)
	side = side.normalized() if side.length() > 0.01 else Vector3.RIGHT
	Sfx.play("earth", c.global_position, 1.2)
	for k in 8:
		Jutsu.get_tree().create_timer(k * 0.06).timeout.connect(func():
			if not is_instance_valid(c):
				return
			var p = c.global_position + d * (2.0 + k * 1.8)
			p.y = Game.jutsu_floor_at(p).y
			if not v.is_empty():
				_grup(v, p, d, side, k)
			_zone(p, 3.0)
			Combat.hit_sphere(c, p + Vector3.UP, 1.6, {"dmg": 9.0 * m, "element": "doton", "knock": 4.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.03}))


## Eski yarık zemin bölgesi (oyun tarafı birebir)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Yarık: uzunlamasına açılır (0 -> 1), kalır, sonra kapanıp çözülür
static func _yarik(v: Dictionary, p: Vector3, d: Vector3, acilma: float, olc: float, ek_omur: float) -> void:
	var y := O.mi(v, "tas_yarik%d" % randi_range(0, 1), O.tas("T"), {}, false)
	O.sahne().add_child(y)
	y.global_position = p + Vector3.UP * 0.01
	y.rotation.y = atan2(d.x, d.z) + randf_range(-0.25, 0.25)
	var s0 := 0.85 + olc
	var omur := T_CIK + T_DUR + T_IN + ek_omur + 0.6
	O.surec(y, omur, func(x: float):
		var u := clampf(x / acilma, 0.0, 1.0)
		y.scale = Vector3(s0 * (0.3 + 0.7 * u), 1.0, s0 * u * (2.0 - u))
		y.set_instance_shader_parameter("sonum", clampf((x - omur + 0.5) / 0.5, 0.0, 1.0)))
	O.YI.ekle(p, 1.2, O.YI.YARIK, omur, d, 0.8)


## Bir grup: yarık + üç mızrak + toz; tek süreç her karede üç mızrağı sürer
static func _grup(v: Dictionary, p: Vector3, d: Vector3, side: Vector3, k: int) -> void:
	var uzak := O.kamera_uzak(p)
	_yarik(v, p, d, 0.08, 0.3, 0.0)
	var T := O.tas("T")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var mz: Array = []
	for s in 3:
		var q := Game.jutsu_floor_at(p + side * randf_range(-0.7, 0.7) + d * randf_range(-0.4, 0.4))
		var vi := (k * 3 + s) % 4
		var lean := (d * randf_range(0.2, 0.45) + side * randf_range(-0.25, 0.25) + Vector3.UP).normalized()
		var x := lean.cross(Vector3.FORWARD if absf(lean.z) < 0.9 else Vector3.RIGHT).normalized()
		var bas := Basis(x, lean, x.cross(lean).normalized()).rotated(lean, randf() * TAU)
		var sap := O.mi(v, "tas_sap%d" % vi, T, {"titre": 0.0})
		var uc := O.mi(v, "tas_uc%d" % vi, T)
		var yk := O.mi(v, "tas_kok%d" % (s % 2), T)
		kok.add_child(sap)
		kok.add_child(uc)
		kok.add_child(yk)
		yk.global_position = q
		yk.rotation.y = randf() * TAU
		yk.scale = Vector3(1, 0.01, 1)
		var parca: MeshInstance3D = null
		if uzak < 30.0:
			parca = O.mi(v, "tas_parca%d" % randi_range(0, 2), T)
			kok.add_child(parca)
			parca.visible = false
		var bas_dus := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
		if bas_dus.length() < 0.1:
			bas_dus = side
		mz.append({"q": q, "b": bas, "sap": sap, "uc": uc, "yk": yk, "vi": vi, "parca": parca,
			"dus": bas_dus, "don": Vector3(randf_range(-1, 1), randf_range(-0.3, 0.3), randf_range(-1, 1)).normalized(), "gec": s * 0.012})
	# toz: yerden yukarı ve ileri iki tonlu kırıntı; her üç grupta bir yana yayılan iri toz
	if uzak < 45.0:
		var tz := O.toz(10 if uzak < 20.0 else 5, 0.6, (Vector3.UP + d * 0.4).normalized(), 45.0, 4.0, 9.0, ["D0A274", "6E4E3B"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = p + Vector3.UP * 0.3
		tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
		if k % 3 == 1:
			var tz2 := O.toz(8, 0.5, side, 35.0, 1.0, 2.5, ["B8916A", "7A5A45"], true, 0.8)
			(tz2.process_material as ParticleProcessMaterial).gravity = Vector3(0, -2.0, 0)
			O.sahne().add_child(tz2)
			tz2.global_position = p + Vector3.UP * 0.5 + side * 0.9
			tz2.get_tree().create_timer(1.2).timeout.connect(tz2.queue_free)
	if k % 2 == 0:
		Sfx.play("earth", p, randf_range(1.3, 1.6), 0.45)   # kuru seri çatlama (gruplar arası tek ses)
	var son := T_CIK + T_DUR + T_IN + 1.0
	O.surec(kok, son, func(x: float):
		for e in mz:
			_mizrak(e, x))


## Bir mızrağın anlık durumu (x = gruptan beri geçen süre)
static func _mizrak(e: Dictionary, x: float) -> void:
	var q: Vector3 = e["q"]
	var b: Basis = e["b"]
	var vi: int = e["vi"]
	var H: float = BOY[vi]
	var f: float = KIR[vi]
	var sap = e["sap"]
	var uc = e["uc"]
	var yk = e["yk"]
	var t := x - float(e["gec"])
	var ax := b.y
	# kök yakası: ilk 0.06 sn'de zemin kalkar, geri çekilişten sonra çöker
	var ky := clampf(t / 0.06, 0.0, 1.0)
	var kin := clampf((t - T_CIK - T_DUR - 0.15) / 0.5, 0.0, 1.0)
	yk.scale = Vector3(1, maxf(0.01, ky * (1.0 - kin)), 1)
	yk.set_instance_shader_parameter("sonum", kin)
	# gövde: alttan çıkış (ease-out), dur, geri çekiliş (ease-in)
	var cik := clampf(t / T_CIK, 0.0, 1.0)
	cik = 1.0 - (1.0 - cik) * (1.0 - cik)
	var gin := clampf((t - T_CIK - T_DUR) / T_IN, 0.0, 1.0)
	gin = gin * gin
	var derin := (H + 1.0) * (1.0 - cik) + (f + 1.0) * gin
	sap.global_transform = Transform3D(b, q - ax * derin)
	sap.set_instance_shader_parameter("titre", 0.03 if t > 0.0 and t < T_CIK + 0.05 else 0.0)
	sap.visible = t > 0.0
	# uç: kırılana dek gövdeyle; T_CIK + T_DUR'da kopar, dönerek dibe düşer, yatar, çözülür
	var tk := t - T_CIK - T_DUR
	if tk < 0.0:
		uc.global_transform = sap.global_transform
		uc.visible = t > 0.0
	else:
		var p0: Vector3 = q + ax * f
		var dus: Vector3 = e["dus"]
		var tl := minf(tk, 0.32)
		var pos := p0 + dus * 2.2 * tl + Vector3.UP * (1.5 * tl - 0.5 * 18.0 * tl * tl)
		pos.y = maxf(pos.y, q.y + 0.12)
		var dn: Vector3 = e["don"]
		var aci := minf(tk / 0.32, 1.0) * 1.7
		var ub := Basis(dn, aci) * b
		# uç kendi kırılma noktası etrafında döner (model kırılma yüksekliği f'de)
		uc.global_transform = Transform3D(ub, pos - ub * Vector3(0, f, 0))
		var sn := clampf((tk - 0.9) / 0.45, 0.0, 1.0)
		uc.set_instance_shader_parameter("sonum", sn)
		var pc = e["parca"]
		if pc:
			pc.visible = tk > 0.3 and sn < 1.0
			if pc.visible and not pc.has_meta("y"):
				pc.set_meta("y", true)
				pc.global_position = q + dus * 0.45
				pc.rotation = Vector3(randf() * 0.6, randf() * TAU, randf() * 0.6)
				Sfx.play("hit_heavy", q, 1.6, 0.18)
			pc.set_instance_shader_parameter("sonum", sn)
