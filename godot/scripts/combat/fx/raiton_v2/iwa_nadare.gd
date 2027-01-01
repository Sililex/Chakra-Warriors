extends RefCounted
## Raiton kart 015 · Iwa Nadare v2 (palet G + kaya): bakış yamaçtaki kopma noktasına; ince elektrik arazi boyunca yukarı koşar, kopma noktası
## çatlar, iri pahlı kırıklar eğim aşağı yuvarlanır (yanlarında toz sırtları), alt kenarlarıyla yere çarpıp küçük parçalara ayrılır.
## Oynanış eskisiyle birebir (raiton_g8.iwa_nadare): meşguliyet 1.0, menzil 26, yokuş yönünde 16 m tepe, 0.3 sn'de kopuş (sarsıntı 0.6),
## 14 kaya (0.4 + k·0.08 sn, boy 0.9-1.8, 0.9 sn yuvarlanma, 0.03 sn adım, her 4 adımda boy+0.6 içine 0.35 hasar knock 9 launch 2.5).
## Uygun yamaç şartı eskisi gibi atış öncesinde (CanonRules). Görsel: plan/blender/raiton/v2/iwa_nadare.py → data/fx_iwa_nadare.bin.

const ID := "iwa_nadare"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const CATLAK := ["4A4550", "2A2730", "141218"]
const TOZ := ["C9AE8A", "9C8466", "5E4E3E"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	var cw: WeakRef = weakref(c)
	var up: Vector3 = CanonRules.uphill_dir(c)
	var top: Vector3 = pj.gp(c.global_position + up * 16.0)
	var from: Vector3 = pj.hand_pos(c)
	if not v.is_empty():
		_dalga(pj, v, from, top)
	Sfx.play("thunder", top, 1.1)
	pj.after(0.3, func():
		if not v.is_empty():
			_kopus(v, top, from)
		pj.shake(0.6)
		Sfx.play("earth", top, 0.6))
	var goal: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + c.face_dir() * 10.0)
	for k in 14:   # kayalar yamaçtan yuvarlanarak iner
		var off = Vector3(randf_range(-4.0, 4.0), 0, randf_range(-4.0, 4.0))
		var s = randf_range(0.9, 1.8)
		pj.after(0.4 + k * 0.08, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var a: Vector3 = top + off * 0.5 + Vector3.UP * s
			var b: Vector3 = goal + off + Vector3.UP * s * 0.5
			var rk := Node3D.new()
			pj.scene_add(rk, a)
			var ek: Vector3 = (b - a).cross(Vector3.UP).normalized()
			if ek.length() < 0.5:
				ek = Vector3.RIGHT
			if not v.is_empty():
				_kaya(pj, v, a, b, s, k, ek)
			var rw: WeakRef = weakref(rk)
			var roll = func(_i, u):
				var r = rw.get_ref()
				if r == null:
					return
				r.global_position = pj.gp(a.lerp(b, u)) + Vector3.UP * s * 0.5
				r.rotate(ek, -0.35)
				var c2 = cw.get_ref()
				if c2 != null and _i % 4 == 0:
					for e in pj.enemies_near(c2, r.global_position, s + 0.6):
						if is_instance_valid(e) and not e.is_dead():
							e.take_hit(pj.inf(c2, ID, 0.35, {"knock": 9.0, "launch": 2.5, "kind": "heavy", "hitstop": 0.02, "dir": (b - a).normalized()}))
			pj.every(0.9, 0.03, roll, func():
				var r = rw.get_ref()
				if r != null:
					if not v.is_empty():
						_kir(v, pj.gp(r.global_position), s, (b - a).normalized())
					r.queue_free()))


## Yamaca koşan ince elektrik: arazi boyunca 4 parça, sırayla açılır (0.3 sn'de tepeye varır)
static func _dalga(pj, v: Dictionary, from: Vector3, top: Vector3) -> void:
	var G := RO.simsek("G", 1.6)
	var n := 4
	var onceki := from
	for i in n:
		var p: Vector3 = top + Vector3.UP * 0.5 if i == n - 1 else pj.gp(from.lerp(top, float(i + 1) / n)) + Vector3.UP * 0.15
		var mi := RO.mi(v, "dalga%d" % (i % 2), G)
		RO.sahne().add_child(mi)
		RY.ara(mi, onceki, p, 4.0, Vector2(0.8, 1.4))
		mi.set_instance_shader_parameter("yuru", 0.0)
		mi.set_instance_shader_parameter("titre", 0.05)
		var gec := i * 0.07
		RO.surec(mi, gec + 0.55, func(x: float):
			mi.set_instance_shader_parameter("yuru", clampf((x - gec) / 0.07, 0.0, 1.0) * 1.05 if x < gec + 0.07 else 2.0)
			mi.set_instance_shader_parameter("sonum", clampf((x - gec - 0.2) / 0.35, 0.0, 1.0)))
		onceki = p


## Kopma noktası: kısa yaylar + koyu çatlak (yavaş kararıp silinir), mavi ışık
static func _kopus(v: Dictionary, top: Vector3, from: Vector3) -> void:
	var yon := Vector3(top.x - from.x, 0.0, top.z - from.z)
	var a := atan2(-yon.x, -yon.z) if yon.length() > 0.1 else 0.0
	var k := RO.mi(v, "kopus", RO.simsek("G", 1.7))
	RO.sahne().add_child(k)
	k.global_position = top
	k.rotation.y = a
	RY.oynat(k, 0.04, 0.12, 0.25, 0.08, 20.0)
	var ct := RO.mi(v, "sert_catlak", RO.govde(CATLAK))
	RO.sahne().add_child(ct)
	ct.global_position = top + Vector3.UP * 0.02
	ct.rotation.y = a
	RO.surec(ct, 10.0, func(x: float):
		ct.set_instance_shader_parameter("sonum", clampf((x - 7.0) / 3.0, 0.0, 1.0)))
	RY.flas(top + Vector3.UP, 4.0, 10.0, 0.15)
	RY.kivil(top + Vector3.UP * 0.2, 12, Vector3.UP, 60.0, Vector2(2.0, 6.0), ["D9F5FF", "559CED"])


## Yuvarlanan kaya görseli: oynanış düğümüyle aynı yol (a→b, zemin + s/2), ama her karede (60+) akıcı; yanlarında toz sırtı
static func _kaya(pj, v: Dictionary, a: Vector3, b: Vector3, s: float, k: int, ek: Vector3) -> void:
	var uzak := RO.kamera_uzak(b)
	var kok := Node3D.new()
	RO.sahne().add_child(kok)
	var g := RO.mi(v, "kaya%d" % (k % 3), RO.govde(DO.AILE["T"]))
	g.scale = Vector3.ONE * s
	kok.add_child(g)
	var tel: MeshInstance3D = null
	if k % 3 == 0 and uzak < 50.0:   # kayaların arasında ince şimşek telleri
		tel = RO.mi(v, "tel", RO.simsek("G", 1.6))
		tel.scale = Vector3.ONE * s
		kok.add_child(tel)
		tel.set_instance_shader_parameter("titre", 0.03)
	# yol boyunca zemin (oynanıştaki 30 adımla aynı örnekler), arası doğrusal
	var yer := PackedFloat32Array()
	for i in 31:
		yer.append(pj.gp(a.lerp(b, i / 30.0)).y)
	var yan := ek
	var son_toz := [0.0]
	kok.global_position = Vector3(a.x, yer[0] + s * 0.5, a.z)
	RO.surec(kok, 0.9, func(x: float):
		var u := clampf(x / 0.9, 0.0, 1.0)
		var f := u * 30.0
		var i := mini(int(f), 29)
		var h := lerpf(yer[i], yer[i + 1], f - i)
		var p := a.lerp(b, u)
		kok.global_position = Vector3(p.x, h + s * 0.5, p.z)
		kok.global_basis = Basis(ek, -0.35 * x / 0.03)
		if tel:
			tel.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.3, 0.0, 1.0))
		if uzak < 45.0 and x - float(son_toz[0]) > 0.2:
			son_toz[0] = x
			var taraf := 1.0 if int(x * 5.0) % 2 == 0 else -1.0
			_toz(v, Vector3(p.x, h, p.z) + yan * taraf * s * 0.55, (b - a).normalized(), s * 0.8))


## Toz sırtı: opak kabarık, kayanın yanında yükselip yavaşça çözülür
static func _toz(v: Dictionary, p: Vector3, yon: Vector3, s: float) -> void:
	var t := RO.mi(v, "toz%d" % randi_range(0, 1), RO.govde(TOZ))
	RO.sahne().add_child(t)
	t.global_position = p
	t.rotation.y = atan2(-yon.x, -yon.z) + randf_range(-0.3, 0.3)
	var s0 := s * randf_range(0.8, 1.1)
	RO.surec(t, 0.8, func(x: float):
		var u := clampf(x / 0.8, 0.0, 1.0)
		t.scale = Vector3(s0 * (0.6 + 0.7 * u), s0 * (0.5 + 0.9 * sqrt(u)) * (1.0 - 0.3 * u), s0 * (0.6 + 0.7 * u))
		t.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))


## Kayanın sonu: alt kenarıyla yere vurur, küçük parçalara ayrılır (parçalar fırlar, düşer, çözülür) + toz
static func _kir(v: Dictionary, p: Vector3, s: float, yon: Vector3) -> void:
	if RO.kamera_uzak(p) > 60.0:
		return
	var m := RO.govde(DO.AILE["T"])
	for i in 6:
		var pc := RO.mi(v, "kirik%d" % (i % 3), m)
		RO.sahne().add_child(pc)
		var p0 := p + Vector3(randf_range(-0.3, 0.3) * s, 0.25 * s, randf_range(-0.3, 0.3) * s)
		var hz := (yon * randf_range(1.0, 3.5) + Vector3(randf_range(-2.5, 2.5), randf_range(2.5, 5.0), randf_range(-2.5, 2.5)))
		var dn := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		pc.scale = Vector3.ONE * s * randf_range(0.8, 1.2)
		pc.global_position = p0
		RO.surec(pc, 0.8, func(x: float):
			var q := p0 + hz * x + Vector3.DOWN * 9.0 * x * x
			q.y = maxf(q.y, p.y + 0.08)
			pc.global_position = q
			pc.rotation = dn * x
			pc.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.3, 0.0, 1.0)))
	_toz(v, p, yon, s * 1.1)
	Sfx.play("earth", p, 1.3, 0.35)
