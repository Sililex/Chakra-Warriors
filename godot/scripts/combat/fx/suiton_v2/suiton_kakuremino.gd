extends RefCounted
## 087 Suiton: Kakuremino v2 (Suiton rehberi): birikintiye yatay erime ve çıkışta saldırı.
## Oynanış eskisiyle birebir (suiton_g14.kakuremino): ikinci kullanım "çık ve vur"; meşguliyet 0.4; 0.55 sn'de beden gizlenir, birikinti
## yapanla kayar; sayaç yok: 0.1 sn'de bir 0.1 chakra, oyuncuya 0.3 sn gizlilik; chakra < 0.5, ikinci kullanım, ölüm ya da 2.5 m içinde
## düşman çıkışı tetikler: beden görünür, 2.6 m vuruş (0.6, itme 8, fırlatma 4, ağır), SavasSuyu 2.
## Görsel: plan/blender/suiton/v2/suiton_kakuremino.py → data/fx_suiton_kakuremino.bin. Beden çizgisi suya katlanıp yayılır, sakin birikinti
## yapanı her karede izler (köpük / iz bırakmaz), çıkışta yüzey birden kabarır ve saldırı yönüne devrilen asimetrik taç açılır.

const ID := "suiton_kakuremino"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")


static func _ch(c: Node3D) -> float:
	return float(c.get("chakra")) if c.get("chakra") != null else 0.0


static func _ode(c: Node3D, m: float) -> void:
	c.set("chakra", maxf(0.0, _ch(c) - m))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	if c.has_meta("kakuremino"):   # ikinci kez: çık ve vur
		c.set_meta("kakuremino_cik", true)
		return
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var g: Vector3 = pj.gp(c.global_position)
	_erime(v, c, g)
	Sfx.play("water", g, 1.0)
	var m = c.get("model")
	c.set_meta("kakuremino", true)
	var bir := Node3D.new()
	var H := {"c": c, "bir": bir, "hedef": g}   # gecikmeli lambdalar silinebilen düğümleri tutucudan okur
	pj.after(0.55, func():
		if not pj.live(c):
			return
		if m:
			m.visible = false
		pj.get_tree().current_scene.add_child(bir)
		bir.add_child(O.mi(v, "birikinti", O.su("W", 0.6), {"dalga": 0.006, "akis": 0.4, "kopuk": 0.8}))
		bir.global_position = pj.gp(c.global_position)
		H.hedef = bir.global_position
		_izle(bir, H)
		var tik := func(self_fn):
			var b = H.bir
			if not is_instance_valid(b):
				return
			var cc = H.c
			var cik: bool = not is_instance_valid(cc) or not pj.live(cc) or _ch(cc) < 0.5 or cc.has_meta("kakuremino_cik") or not pj.enemies_near(cc, cc.global_position, 2.5).is_empty()
			if cik:
				var p: Vector3 = b.global_position
				b.queue_free()
				if is_instance_valid(cc):
					cc.remove_meta("kakuremino")
					if cc.has_meta("kakuremino_cik"):
						cc.remove_meta("kakuremino_cik")
					var mm = cc.get("model")
					if mm:
						mm.visible = true
				_cik(pj, v, p, cc)
				SavasSuyu.bas(p, 2.0)
				if is_instance_valid(cc) and pj.live(cc):
					pj.hit(cc, p + Vector3.UP, 2.6, pj.inf(cc, ID, 0.6, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "suiton"}))
				Sfx.play("water", p, 1.3)
				return
			_ode(cc, 0.1)
			if cc is Player:
				Buffs.add("suiton_kakuremino", 0.3, {"stealth": 1.0})
			H.hedef = pj.gp(cc.global_position)   # birikinti yapanla birlikte kayar (her karede yumuşak)
			pj.after(0.1, func(): self_fn.call(self_fn))
		tik.call(tik))


## Birikinti her karede hedef noktaya kayar (yapan silinirse kendini siler)
static func _izle(bir: Node3D, H: Dictionary) -> void:
	var son := [0.0]
	bir.create_tween().tween_method(func(x: float):
		var dt := clampf(x - float(son[0]), 0.0, 0.1)
		son[0] = x
		if not is_instance_valid(H.c):
			bir.queue_free()
			return
		var h: Vector3 = H.hedef
		bir.global_position = bir.global_position.lerp(h, 1.0 - exp(-14.0 * dt)), 0.0, 3600.0, 3600.0)


## Erime: dizler suya iner, beden çizgisi yüzeye katlanıp yayılır (0.55 sn), tepeden çözülür
static func _erime(v: Dictionary, c: Node3D, g: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	var fd: Vector3 = c.face_dir()
	kok.rotation.y = atan2(-fd.x, -fd.z)
	var boy := float(c.get("height")) / 1.75 if c.get("height") != null else 1.0
	var e := O.mi(v, "erime", O.su("W", 0.6), {"dalga": 0.03, "akis": 1.6, "salinim": 0.02})
	kok.add_child(e)
	var b := O.mi(v, "birikinti", O.su("W", 0.6), {"dalga": 0.01, "akis": 0.8})
	kok.add_child(b)
	O.surec(kok, 0.75, func(x: float):
		var u := clampf(x / 0.55, 0.0, 1.0)
		var k := u * u
		e.scale = Vector3(boy * (1.0 + 1.2 * k), boy * maxf(0.04, 1.0 - k), boy * (1.0 + 1.2 * k))
		e.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0))
		b.scale = Vector3.ONE * (0.2 + 0.8 * clampf((x - 0.1) / 0.45, 0.0, 1.0))
		b.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.15, 0.0, 1.0)))
	AW.islat(g, 0.9, 3.0)


## Çıkış: yüzey birden kabarır (0.08 sn), saldırı yönüne devrilen asimetrik taç açılır, damlalar arkaya dökülür
static func _cik(pj, v: Dictionary, p: Vector3, cc) -> void:
	var yon := Vector3.FORWARD
	if is_instance_valid(cc):
		yon = cc.face_dir()
		var yak: Array = pj.enemies_near(cc, p, 6.0)
		if not yak.is_empty():
			yon = (yak[0].global_position - p)
	yon.y = 0.0
	yon = yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = atan2(-yon.x, -yon.z)
	var kb := O.mi(v, "kabarma", O.su("W", 0.6), {"dalga": 0.03, "akis": 1.5})
	kok.add_child(kb)
	var tc := O.mi(v, "cik", O.su("W", 0.6), {"dalga": 0.04, "salinim": 0.05, "akis": 2.5})
	kok.add_child(tc)
	tc.scale = Vector3.ONE * 0.05
	O.surec(kok, 0.9, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		kb.scale = Vector3(0.6 + 0.5 * u, 0.2 + 0.8 * u, 0.6 + 0.5 * u)
		kb.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.15, 0.0, 1.0))
		var b := 1.0 - pow(1.0 - clampf((x - 0.06) / 0.16, 0.0, 1.0), 3.0)
		tc.scale = Vector3(1.0, maxf(0.05, b), 1.0) * (0.5 + 0.5 * b)
		tc.rotation.x = -0.25 * clampf((x - 0.2) / 0.4, 0.0, 1.0)   # taç öne devrilir
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.55, 0.0, 1.0)))
	if O.kamera_uzak(p) < 35.0:
		var d := O.damla(16, 0.5, -yon + Vector3.UP * 1.5, 45.0, 2.5, 5.5, ["C3F4FA", "289BBF"])
		O.sahne().add_child(d)
		d.global_position = p + Vector3.UP * 0.5
		d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	AW.islat(p, 1.3, 5.0)
	Sfx.play("step_water", p, 0.7, 0.8)
