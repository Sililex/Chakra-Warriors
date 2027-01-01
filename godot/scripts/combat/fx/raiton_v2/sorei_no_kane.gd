extends RefCounted
## Raiton: Sōrei no Kane v2 (Raiton rehberi kart 009): zeminde üç cenaze çanı halkası.
## Oynanış eskisiyle birebir (raiton_g8.sorei_no_kane): meşguliyet 0.9, çömelme; merkez = ayak altındaki zemin; halkalar 0.20 / 0.52 / 0.84 sn,
## her biri 0.30 sn boyunca 0.03 sn adımla 0.8 → 0.8 + span (span 5 / 6.5 / 8) yayılır; çevreye değen (iç kenar r - 1.2) her rakibe halka
## başına bir kez hasar 0.55, knock 3, heavy, stun 0.5, hitstop 0.04; "thunder" sesi giderek kalın (1.6 / 1.4 / 1.2).
## Görsel: plan/blender/raiton/v2/sorei_no_kane.py → data/fx_sorei_no_kane.bin. Avucun vurduğu yerde dik kıymıklar; yere yatık kırık halka
## gerçek isabet yarıçapıyla birebir büyür (açık kalın ön kenar, ince arka izler); hedefe ulaşan çevre dik çentik çıkarır; üçüncüde halka yanığı.

const ID := "sorei_no_kane"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")
const RR := 6.0   # halka modelinin tasarım yarıçapı


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	pj.anim(c, "crouch", 1.5)
	var v := O.yukle(ID)
	var cw: WeakRef = weakref(c)
	var cen: Vector3 = pj.gp(c.global_position)
	var yuz := R.yassi(c.face_dir())
	var hitk = {}
	for k in 3:
		pj.after(0.2 + k * 0.32, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			Sfx.play("thunder", cen, 1.6 - k * 0.2)
			var span := 5.0 + k * 1.5   # çan her vuruşta daha geniş yayılır
			var yon := Vector3.FORWARD.rotated(Vector3.UP, k * 0.7)
			if not v.is_empty():
				_halka(v, cen, yon, span, k, yuz)
			pj.every(0.3, 0.03, func(_i, kk):
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				var r = 0.8 + kk * span
				for e in pj.enemies_near(c2, cen, r + 0.5):
					if not is_instance_valid(e) or e.is_dead():
						continue
					var key = "%d_%d" % [e.get_instance_id(), k]
					var dd = Vector2(e.global_position.x - cen.x, e.global_position.z - cen.z).length()
					if hitk.has(key) or dd < r - 1.2:
						continue
					hitk[key] = true
					e.take_hit(pj.inf(c2, ID, 0.55, {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "hitstop": 0.04}))
					if not v.is_empty():
						_centik(v, pj.gp(e.global_position), e)))


## Bir çan halkası: gerçek isabet yarıçapını kare kare izler (0.3 sn), sonra arka izler önce, ön kenar en son söner
static func _halka(v: Dictionary, cen: Vector3, yon: Vector3, span: float, k: int, yuz: Vector3) -> void:
	var uzak := O.kamera_uzak(cen)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(yon, Vector3.UP), cen)
	var h := R.kanal(v, "sert_halka", "E", {"titre": 0.05 + 0.02 * k, "sik": 16.0 - 3.0 * k})
	kok.add_child(h)
	var vu := R.kanal(v, "sert_vurus", "E", {"titre": 0.03, "sik": 22.0, "yuru": 0.0})
	kok.add_child(vu)
	vu.position = Vector3(0, 0, -0.45)   # avucun vurduğu yer (yapanın önü)
	vu.global_basis = Basis.looking_at(yuz, Vector3.UP)
	var l := O.isik(kok, 4.0, 10.0)
	if l:
		l.position = Vector3.UP * 0.5
	O.surec(kok, 0.65, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var r := 0.8 + u * span
		h.scale = Vector3(r / RR, 1.0 + 0.4 * (1.0 - u), r / RR)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.35, 0.0, 1.0))
		h.set_instance_shader_parameter("guc", 1.0 - 0.25 * k)   # her çan biraz daha boğuk: çekirdek daralır
		vu.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 2.0))
		vu.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.15, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
	if k == 2:
		R.iz(v, "can", cen, 13.0, 13.0, 10.0, yon)
	if uzak < 30.0:
		R.kivilcim(cen + Vector3.UP * 0.1, 8, Vector3.UP, 75.0)


## Hedefe ulaşan çevrenin dik çentiği (yalnız gerçek isabette)
static func _centik(v: Dictionary, g: Vector3, e: Node3D) -> void:
	var m := R.kanal(v, "sert_centik", "E", {"titre": 0.03, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = g
	m.rotation.y = randf() * TAU
	var hh = e.get("height") if is_instance_valid(e) else null
	m.scale = Vector3.ONE * ((float(hh) / 1.75) if hh != null else 1.0)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	R.sars(v, "sert_centik", e, 0.5)
