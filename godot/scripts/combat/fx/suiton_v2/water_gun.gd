extends RefCounted
## Suiton: Mizudeppō (Hōzuki, water_gun) v2 — Suiton rehberi kart 114: Hōzuki parmağından çıkan tek sıkı su kurşunu.
## Oynanış eskisiyle birebir (Jutsu.j_water_gun → FinalFX0.water_gun): hız 42, yarıçap 0.5, hasar 14 × çarpan, itme 5, hafif,
## isabet duraklaması 0.03, çıkış eli, nişan (Jutsu._aim), ses. Atış hareketi eski "palm" duruşu (PathJutsu PANIM, dokunulmadı).
## Görsel: plan/blender/suiton/v2/water_gun.py → data/fx_water_gun.bin. Gövde (basık ön, uzamış kuyruk), iz (ayrı kök, kısa burgulu iplik),
## ağız basınç halkası + parmakta kalan minik buğu, temas tacı (yüzey normaline göre). Hareket her karede; uzakta iz / damla kısılır.

const ID := "water_gun"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(_pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c)
	var pr = Projectile.new()
	pr.shooter = c
	var aim: Vector3 = Jutsu._aim(c, t)
	pr.vel = aim * 42.0   # 70 m/s'de mermi görünmüyordu
	pr.radius = 0.5
	pr.info = {"dmg": 14.0 * m, "knock": 5.0, "kind": "light", "element": "suiton", "hitstop": 0.03}
	var hand: Vector3 = Jutsu._hand(c)
	var uzak := O.kamera_uzak(hand)
	var up := Vector3.UP if absf(aim.y) < 0.95 else Vector3.RIGHT
	var kok := Node3D.new()
	pr.add_child(kok)
	kok.basis = Basis.looking_at(aim, up)
	var J := O.su("J", 0.6)
	var g: MeshInstance3D = null
	var iz: MeshInstance3D = null
	if not v.is_empty():
		g = O.mi(v, "govde", J, {"akis": 4.0, "dalga": 0.012, "salinim": 0.02, "kopuk": 1.0})
		kok.add_child(g)
		if uzak < 45.0:
			iz = O.mi(v, "iz", J, {"akis": 6.0, "dalga": 0.006, "salinim": 0.03, "kopuk": 1.0})
			iz.scale = Vector3(1, 1, 0.05)
			kok.add_child(iz)
		_agiz(v, hand, aim, up, uzak)
	if uzak < 30.0:
		# geride kalan ağır damlalar (merminin kendi çocuğu: bitince söner)
		var d := O.damla(8, 0.06, -aim * 0.6 + Vector3.UP * 0.3, 35.0, 1.0, 3.0, ["E1FFFF", "40C5DE"], false)
		d.lifetime = 0.35
		pr.add_child(d)
	# geç çalışan işlevler düğüm yakalamaz: tutucu sözlük + is_instance_valid
	var h := {"g": g, "iz": iz, "t": 0.0}
	pr.on_tick = func(_p, dt: float) -> void:
		h["t"] += dt
		var u: float = h["t"]
		var gg = h["g"]
		var izz = h["iz"]
		if gg != null and is_instance_valid(gg):
			# ilk 0.06 sn: parmaktan kopan dar çekirdek (boyun) → basık ön; sonra hafif nabız
			var k := clampf(u / 0.06, 0.0, 1.0)
			var nb := 1.0 + 0.05 * sin(u * 38.0)
			gg.scale = Vector3(lerpf(0.55, 1.0, k) * nb, lerpf(0.55, 1.0, k) / nb, lerpf(1.7, 1.0, k))
		if izz != null and is_instance_valid(izz):
			izz.scale = Vector3(1, 1, clampf(u / 0.12, 0.05, 1.0))
	pr.on_hit = func(pos: Vector3, tg: Node3D) -> void:
		_tac(v, pos, aim, tg)
	O.sahne().add_child(pr)
	pr.global_position = hand
	Sfx.play("water", c.global_position, 1.8, 0.6)


## Parmak ucu: dar basınç halkası açılır (0.12 sn), minik buğu 0.4 sn kalıp çözülür
static func _agiz(v: Dictionary, hand: Vector3, aim: Vector3, up: Vector3, uzak: float) -> void:
	var J := O.su("J", 0.6)
	var h := O.mi(v, "agiz", J, {"akis": 2.0, "dalga": 0.004, "kopuk": 1.0})
	O.sahne().add_child(h)
	h.global_position = hand + aim * 0.18
	h.global_basis = Basis.looking_at(aim, up)
	O.surec(h, 0.16, func(x: float):
		var k := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 2.0)
		h.scale = Vector3.ONE * (0.4 + 1.2 * k)
		h.global_position = hand + aim * (0.18 + 0.5 * k)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.1, 0.0, 1.0)))
	if uzak > 25.0:
		return
	var b := O.mi(v, "bugu", O.su("K", 0.6), {"akis": 0.5, "dalga": 0.006, "kopuk": 0.6})
	O.sahne().add_child(b)
	b.global_position = hand + aim * 0.05
	b.rotation.y = randf() * TAU
	O.surec(b, 0.45, func(x: float):
		b.scale = Vector3.ONE * (0.6 + 0.6 * clampf(x / 0.15, 0.0, 1.0))
		b.global_position = hand + aim * 0.05 + Vector3.UP * 0.12 * x
		b.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))


## Temas: ön yüz ezilir (0-0.06), yüzey normaline göre dar basınç tacı yayılır (0.06-0.3), ağır damlalar düşer.
## Suda: su yüzeyi tepkisi; yerde kısa ıslak leke; havada / hedefte yer izi yok.
static func _tac(v: Dictionary, pos: Vector3, aim: Vector3, tg: Node3D) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(pos)
	var J := O.su("J", 0.6)
	var n := -aim
	var yerde := false
	var wl := WaterWaves.surface_at(pos, 0.8)
	if tg == null:
		if not is_nan(wl):
			n = Vector3.UP
			pos = Vector3(pos.x, wl, pos.z)
			WaterWaves.react(pos, 0.7)
		else:
			var gy: float = Game.jutsu_floor_at(pos).y   # eskisiyle aynı zemin sorgusu (köprü / kaya üstü dahil)
			if pos.y - gy < 0.6:
				n = Vector3.UP
				yerde = true
				pos = Vector3(pos.x, gy, pos.z)
	var up := Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT
	# ezilen ön
	var ez := O.mi(v, "govde", J, {"akis": 2.0, "dalga": 0.01, "kopuk": 1.0})
	O.sahne().add_child(ez)
	ez.global_position = pos - aim * 0.1
	ez.global_basis = Basis.looking_at(aim, Vector3.UP if absf(aim.y) < 0.95 else Vector3.RIGHT)
	O.surec(ez, 0.1, func(x: float):
		var k := clampf(x / 0.06, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.9 * k, 1.0 + 0.9 * k, 1.0 - 0.75 * k)
		ez.set_instance_shader_parameter("sonum", clampf((x - 0.04) / 0.06, 0.0, 1.0)))
	var tc := O.mi(v, "tac", J, {"akis": 1.5, "dalga": 0.01, "salinim": 0.02, "kopuk": 1.0})
	O.sahne().add_child(tc)
	tc.global_position = pos + n * 0.03
	tc.global_basis = Basis.looking_at(n, up)
	tc.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	tc.scale = Vector3.ONE * 0.01
	O.surec(tc, 0.34, func(x: float):
		var k := 1.0 - pow(1.0 - clampf((x - 0.03) / 0.16, 0.0, 1.0), 3.0)
		tc.scale = Vector3(0.3 + 1.1 * k, 0.3 + 1.1 * k, 0.4 + 0.8 * k)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.2, 0.0, 1.0)))
	if uzak < 35.0:
		var d := O.damla(10 if uzak < 15.0 else 5, 0.08, n + Vector3.UP * 0.4, 55.0, 1.5, 4.0, ["E1FFFF", "40C5DE"], true)
		d.lifetime = 0.5
		O.sahne().add_child(d)
		d.global_position = pos + n * 0.08
		d.get_tree().create_timer(0.8).timeout.connect(d.queue_free)
	if yerde:
		O.YI.ekle(pos, 0.6, O.YI.SU, 3.0)
	Sfx.play("water", pos, 2.2, 0.35)
