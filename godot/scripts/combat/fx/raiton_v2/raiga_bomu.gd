extends RefCounted
## Raigā Bomu v2 (Raiton rehberi kart 023, palet A): sarmal elektrikle kaldırıp yere çakma. Yapanın bedeninde kısa Raiton yayları,
## kavramadan sonra iki bedeni saran sarmal kuşak (gövde dönüşüyle sürüklenir), yere temas noktasında kısa geniş yıldırım halkası + kaya kırıntısı.
## Oynanış eskisiyle birebir (raiton_g6.raiga_bomu): hedef 16 m (yoksa mesaj), meşguliyet 1.7, 2.2 m'den uzaksa 30 m/sn hücum (en çok 0.5 sn),
## kavrama: bağ 1.3 sn, 0.9 sn kaldırış (1/30 adım, 7 m, tepede ters döner), çakma: 3 m küre x2.4 (knock 10, launch 2, hitstop 0.15), sarsıntı 1.1.
## Görsel: plan/blender/raiton/v2/raiga_bomu.py → data/fx_raiga_bomu.bin. Sonraki işler yapanı / hedefi yalnız sözlük tutucuyla görür.

const ID := "raiga_bomu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const KAYA := ["8E8478", "5E574F", "2F2B27"]


static func _boy(n: Node3D) -> float:
	var hh = n.get("height")
	return float(hh) / 1.75 if hh != null else 1.0


## Raiton zırhı yayları: yapanın bedenine bağlı, sn sonra söner
static func zirh(v: Dictionary, c: Node3D, sn: float) -> void:
	if not is_instance_valid(c):
		return
	var b := O.mi(v, "sert_beden", O.simsek("A", 1.5), {"yuru": 0.0, "titre": 0.02, "sik": 24.0})
	c.add_child(b)
	b.scale = Vector3.ONE * _boy(c)
	O.surec(b, sn, func(x: float):
		b.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		b.set_instance_shader_parameter("sonum", clampf((x - (sn - 0.25)) / 0.25, 0.0, 1.0)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	zirh(v, c, 1.8)
	var tt = pj.tg(c, t, 16.0)
	if tt == null:
		Hud.msg("Raigā Bomu: yakında hedef yok", Color(0.8, 0.9, 1))
		return
	pj.busy(c, 1.7)
	var h := {"c": c, "tt": tt}
	var grab = func():
		var cc = h["c"]
		var t2 = h["tt"]
		if not (is_instance_valid(cc) and is_instance_valid(t2) and pj.live(cc) and pj.live(t2)):
			return
		pj.st(t2, "bind", 1.3)
		pj.anim(cc, "jump", 1.4)
		var base: Vector3 = pj.gp(t2.global_position)
		var fd: Vector3 = cc.face_dir()
		var ku := _kusak(v, base, fd)
		h["ku"] = ku
		pj.every(0.9, 1.0 / 30.0, func(_i, k):
			var hh = sin(minf(k * 1.4, 1.0) * PI * 0.5) * 7.0 if k < 0.7 else lerpf(7.0, 0.0, (k - 0.7) / 0.3)
			var t3 = h["tt"]
			if is_instance_valid(t3) and pj.live(t3):
				t3.global_position = base + Vector3.UP * hh
				t3.rotation.x = lerpf(0.0, PI, clampf((k - 0.55) / 0.2, 0.0, 1.0))   # tepede ters döner
			var c3 = h["c"]
			if is_instance_valid(c3):
				c3.global_position = base + Vector3.UP * (hh + 1.3) - fd * 0.5
				c3.velocity = Vector3.ZERO
			var k2 = h.get("ku")
			if is_instance_valid(k2):
				(k2 as Node3D).global_position = base + Vector3.UP * (hh - 0.4), func():
			var t4 = h["tt"]
			if is_instance_valid(t4) and pj.live(t4):
				t4.global_position = base
				t4.rotation.x = 0.0
			var c4 = h["c"]
			if is_instance_valid(c4):
				pj.anim(c4, "slash_c", 2.0)
			var k3 = h.get("ku")
			if is_instance_valid(k3):
				k3.queue_free()
			_carp(pj, v, base)
			if is_instance_valid(c4):
				pj.hit(c4, base + Vector3.UP, 3.0, pj.inf(c4, ID, 2.4, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "element": "raiton", "hitstop": 0.15}))
			pj.shake(1.1)
			Sfx.play("thunder", base, 0.8))
	if c.global_position.distance_to(tt.global_position) > 2.2:
		Jutsu._dash(c, tt, minf(0.5, c.global_position.distance_to(tt.global_position) / 30.0), 30.0, func(_pt):
			var c5 = h["c"]
			if is_instance_valid(c5) and c5.get("model"):
				c5.model.play("run", 0.06, 2.0), grab)
	else:
		grab.call()


## Sarmal kuşak: iki bedenle birlikte yükselir, gövde dönüşüyle döner (dünya düğümü; konumu kaldırış adımı günceller)
static func _kusak(v: Dictionary, base: Vector3, fd: Vector3) -> Node3D:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = base
	var m := O.mi(v, "sert_kusak", O.simsek("A", 1.6), {"yuru": 0.0, "titre": 0.03, "sik": 20.0})
	k.add_child(m)
	var l := O.isik(k, 2.5, 7.0)
	if l:
		l.position = Vector3.UP * 1.3
	O.surec(k, 0.95, func(x: float):
		m.rotation.y = -x * 9.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.2, 0.0, 1.0)))
	Sfx.play("chidori", base, 1.1, 0.6)
	return k


## Çakma: temas noktasından kısa geniş halka + kaya kırıntısı + çatlak izi + kıvılcım
static func _carp(pj, v: Dictionary, base: Vector3) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = base
	k.rotation.y = randf() * TAU
	var hl := O.mi(v, "sert_halka", O.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.03, "sik": 18.0})
	k.add_child(hl)
	var l := O.isik(k, 8.0, 14.0)
	if l:
		l.position = Vector3.UP
	O.surec(k, 0.6, func(x: float):
		hl.scale = Vector3.ONE * (0.5 + 0.6 * clampf(x / 0.12, 0.0, 1.0))
		hl.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 8.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	if O.kamera_uzak(base) < 45.0:
		for i in 7:
			var kr := O.mi(v, "kaya%d" % (i % 2), O.govde(KAYA))
			var a := randf() * TAU
			var hz := Vector3(cos(a) * randf_range(1.5, 4.0), randf_range(3.0, 6.0), sin(a) * randf_range(1.5, 4.0))
			kr.scale = Vector3.ONE * randf_range(0.7, 1.4)
			O.sahne().add_child(kr)
			var p0 := base + Vector3.UP * 0.2
			kr.global_position = p0
			var dn := Vector3(randf_range(-9, 9), randf_range(-9, 9), 0)
			O.surec(kr, 0.9, func(x: float):
				var p := p0 + hz * x + Vector3.DOWN * 4.9 * x * x
				p.y = maxf(p.y, base.y + 0.08)
				kr.global_position = p
				kr.rotation = dn * x
				kr.set_instance_shader_parameter("sonum", clampf((x - 0.65) / 0.25, 0.0, 1.0)))
	var kv := O.kivilcim(12, 0.4, Vector3.UP, 70.0, 3.0, 8.0, ["CBF9FF", "4FAFFF"])
	O.sahne().add_child(kv)
	kv.global_position = base + Vector3.UP * 0.2
	kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	var tx = (v.get("t", {}) as Dictionary).get("yarik")
	if tx != null:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(6.8, 2.0, 6.8) * Vector3(VFX.yog, 1.0, VFX.yog)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = base + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(10.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
