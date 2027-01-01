extends RefCounted
## Suiton: Hatō v2 (Suiton rehberi kart 050): tek yöne akan temiz dalga sırtı.
## Oynanış eskisiyle birebir (suiton_g19.hato): meşguliyet 1.0; düz ileri yönde 0.06 sn arayla 9 nokta (2 → 18 m, zemin):
## 2.4 m içine hasar 0.3, knock 6, launch 9, heavy; her 3. noktada savaş suyu basılır (1.5).
## Görsel: plan/blender/suiton/v2/suiton_hato.py → data/fx_suiton_hato.bin. Önde iki yandan yükselen su merkezde uzun çizgide birleşir;
## tek cephe dalga (koyu düz ön duvar, ince taraklı köpüklü tepe, yan uçlar geride) noktaları izleyerek ilerler, arkasında uzun kesik
## köpük çizgileri kalır; sonda sırt öne kırılır. Çok yönlü Suishōha halkasından farklı: yalnız tek cephe.

const ID := "suiton_hato"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var d = _duz(pj.fwd(c, t))
	var c0: Vector3 = c.global_position
	_birlesim(pj, v, c0, d)
	_dalga(pj, v, c0, d)
	for k in 9:
		pj.after(k * 0.06, func():
			var q = pj.gp(c.global_position + d * (2.0 + k * 2.0))
			_iz(v, q, d, k == 8)
			if k % 3 == 0:
				SavasSuyu.bas(q, 1.5)
			pj.hit(c, q + Vector3.UP, 2.4, pj.inf(c, ID, 0.3, {"knock": 6.0, "launch": 9.0, "kind": "heavy", "element": "suiton"})))
	Sfx.play("water", c.global_position, 0.6)


## Hazırlık: iki yandan yükselen alçak sırtlar önde merkezde birleşir (0.25 sn)
static func _birlesim(pj, v: Dictionary, c0: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "birlesim", O.su("W", 0.6), {"akis": 3.0, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = pj.gp(c0 + d * 0.5) + Vector3.UP * 0.02
	m.look_at(m.global_position + d, Vector3.UP)
	O.surec(m, 0.4, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		m.scale = Vector3(1.6 - 0.9 * u, 0.3 + 0.9 * u, 0.6 + 0.4 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.15, 0.0, 1.0)))


## Tek cephe dalga: 2 → 18 m (0.48 sn), boyu 0.8 → 1.2; sonra öne kırılır (0.35 sn)
static func _dalga(pj, v: Dictionary, c0: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var piv := Node3D.new()
	kok.add_child(piv)
	var m := O.mi(v, "sirt", O.su("W", 0.6), {"akis": 3.5, "dalga": 0.06, "salinim": 0.05, "kopuk": 1.0})
	piv.add_child(m)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 7.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 0.5
	a.autoplay = true
	kok.add_child(a)
	var son := [false]
	O.surec(kok, 0.9, func(x: float):
		var u := clampf(x / 0.48, 0.0, 1.0)
		var dist := 2.0 + 16.0 * u
		var p: Vector3 = pj.gp(c0 + d * dist)
		kok.global_position = p
		kok.look_at(p + d, Vector3.UP)
		var boy := lerpf(0.8, 1.2, u) * minf(1.0, x / 0.1 + 0.2)
		if x < 0.48:
			piv.rotation.x = 0.0
			piv.scale = Vector3(1.0, boy, 1.0)
		else:
			# sırt öne kırılır: öne devrilir, alçalır, kenardan çözülür
			var k := (x - 0.48) / 0.42
			piv.rotation.x = -k * 0.9
			piv.scale = Vector3(1.0 + 0.15 * k, boy * (1.0 - 0.55 * k), 1.0 + 0.4 * k)
			m.set_instance_shader_parameter("sonum", clampf((k - 0.2) / 0.8, 0.0, 1.0))
			if not son[0]:
				son[0] = true
				var dm := O.damla(40 if O.kamera_uzak(p) < 25.0 else 14, 1.6, d + Vector3.UP * 0.5, 50.0, 4.0, 9.0, ["C3F4FA", "289BBF"], true)
				O.sahne().add_child(dm)
				dm.global_position = p + Vector3.UP * 1.6
				dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)
				Sfx.play("water", p, 0.6, 0.9))


## Dalganın geçtiği yer ıslanır / su tepki verir; sırtın kırıldığı son noktada TEK uzun, kesik köpük çizgisi kalır (2.5 sn)
static func _iz(v: Dictionary, q: Vector3, d: Vector3, cizgi: bool) -> void:
	if cizgi:
		var m := O.mi(v, "kopuk_iz", O.su("W", 0.6), {"akis": 0.4, "dalga": 0.0, "kopuk": 1.0})
		O.sahne().add_child(m)
		m.global_position = q + Vector3.UP * 0.02 - d * 0.5
		m.look_at(m.global_position + d, Vector3.UP)
		O.surec(m, 2.5, func(x: float):
			m.scale = Vector3(1.15, 1.0, 1.0 + 1.4 * minf(1.0, x / 0.5))
			m.set_instance_shader_parameter("sonum", 0.12 + 0.88 * clampf((x - 1.5) / 1.0, 0.0, 1.0)))
	var wl := WaterWaves.surface_at(q, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(q.x, wl, q.z), 2.4, "water")
	else:
		O.YI.ekle(q, 2.4, O.YI.RUZGAR, 0.6, d, 1.0)
