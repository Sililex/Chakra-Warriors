extends RefCounted
## Doton: Iwadeppō no Jutsu v2 (Doton rehberi kart 072): ağızdan çıkıp uçarken büyüyen üç sert kaya.
## Oynanış eskisiyle birebir (doton_fx_a.iwadeppo_no_jutsu): hedef 30 m, meşguliyet 1.0, "cast" pozu 1.4; 0.22 / 0.39 / 0.56 sn'de
## ağızdan (gövde + 1.55 m, önde 0.4 m) nişan yönünde (±0.05 rad sapma) 30 m/sn mermi, hasar 0.34 (savurma 6, ağır), ömür 1.5;
## yarıçap 0.32 sn'de 0.25 → 0.95 (doğrusal). (Eski görseldeki dönme kaldırıldı: burun hız yönünde kalır; oynanışa etkisi yok.)
## Görsel: plan/blender/doton/v2/doton_iwadeppo_no_jutsu.py → data/fx_doton_iwadeppo_no_jutsu.bin (palet T). Atıştan hemen önce dudak
## önünde küçük köşeli çekirdek; uçarken altı yüz dışa açılıp kapanarak iri kayaya dönüşür (görsel boy = o anki çarpışma yarıçapı,
## ilk karede tam boy değil); arkasında az kırıntı izi; isabette yüzler ayrı ayrı saçılır, isabet noktasında sert çentik + toz.

const ID := "doton_iwadeppo_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["D0A274", "90664B"]
## kama yönleri (Blender YON → Godot x, z, -y)
const YON := [Vector3(1, 0.05, -0.1), Vector3(-1, 0.1, 0.05), Vector3(0.05, 0.05, -1), Vector3(-0.1, 0, 1), Vector3(0.1, 1, -0.05), Vector3(-0.05, -1, -0.1)]


static func _agiz(c: Node3D) -> Vector3:
	return c.global_position + Vector3.UP * 1.55 + c.face_dir() * 0.4


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.4)
	var tut := {"c": c, "t": tt}   # gecikmeli lambdalar düğüm yakalamaz
	for k in 3:
		if not v.is_empty():
			pj.after(0.16 + k * 0.17, func():
				var c2 = tut["c"]
				if is_instance_valid(c2) and pj.live(c2):
					_cekirdek(v, c2))
		pj.after(0.22 + k * 0.17, func():
			var ca = tut["c"]
			if not is_instance_valid(ca) or not pj.live(ca):
				return
			var t2 = tut["t"]
			if not is_instance_valid(t2):
				t2 = null
			var from := _agiz(ca)
			var d: Vector3 = pj.aim_at(ca, t2, from).rotated(Vector3.UP, randf_range(-0.05, 0.05))
			var kok := Node3D.new()
			var parca: Array = []
			if not v.is_empty():
				parca = _kaya(v, kok)
			var pr = pj.shot(ca, from, d, 30.0, kok, pj.inf(ca, "doton_iwadeppo_no_jutsu", 0.34, {"knock": 6.0, "kind": "heavy", "element": "doton"}), null, false, 1.5, func(p, _h):
				if not v.is_empty():
					_isabet(v, p, d, kok, parca))
			if pr:
				pr.radius = 0.25
				var tw = pr.create_tween()
				tw.tween_property(pr, "radius", 0.95, 0.32)
				if not v.is_empty():
					var yas := [0.0, 0.0]
					var don := randf_range(-5.0, 5.0)
					_buyu(pr, kok, parca, 0.0)
					pr.on_tick = func(p, dt: float) -> void:
						yas[0] += dt
						_buyu(p, kok, parca, yas[0])
						(kok.get_child(0) as Node3D).rotation.z += don * dt   # yalnız burun ekseninde yuvarlanır
					if O.kamera_uzak(from) < 40.0:
						var iz := O.toz(10, 0.25, Vector3(0, 0.2, 1), 25.0, 0.5, 1.5, TOZ, false, 0.45)
						(iz.process_material as ParticleProcessMaterial).scale_min = 0.3
						(iz.process_material as ParticleProcessMaterial).scale_max = 0.7
						kok.add_child(iz)
						iz.position = Vector3(0, 0, 0.6)
			Sfx.play("earth", from, 1.5, 0.5)
			Sfx.play("hit_heavy", from, 0.6 + 0.08 * k, 0.5))   # üç aralıklı kalın atış


## Dudak önünde beliren küçük köşeli çekirdek (0.06 sn), atışla mermiye devrolur
static func _cekirdek(v: Dictionary, c: Node3D) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = _agiz(c)
	n.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP)
	var T := O.tas("T")
	for i in 6:
		n.add_child(O.mi(v, "tas_yuz%d" % i, T, {}, false))
	var tut := {"c": c}
	O.surec(n, 0.07, func(x: float):
		var c2 = tut["c"]
		if is_instance_valid(c2):
			n.global_position = _agiz(c2)
		n.scale = Vector3.ONE * (0.04 + 0.16 * x / 0.07))


static func _kaya(v: Dictionary, kok: Node3D) -> Array:
	var ic := Node3D.new()
	kok.add_child(ic)
	var T := O.tas("T")
	var out: Array = []
	for i in 6:
		var m := O.mi(v, "tas_yuz%d" % i, T, {})
		ic.add_child(m)
		out.append(m)
	return out


## Büyüme: görsel ölçek = o anki çarpışma yarıçapı / 0.95; büyürken yüzler dışa açılıp kapanır (yay), sonra sıkı kaya
static func _buyu(pr, kok: Node3D, parca: Array, t: float) -> void:
	var r: float = pr.radius
	var s := clampf(r / 0.95, 0.05, 2.0)
	var ac := sin(clampf(t / 0.32, 0.0, 1.0) * PI) * 0.22
	for i in parca.size():
		var m: MeshInstance3D = parca[i]
		m.position = (YON[i] as Vector3).normalized() * ac * s
		m.scale = Vector3.ONE * s
		m.set_instance_shader_parameter("titre", 0.01 if t < 0.32 else 0.0)


## İsabet: yüzler ayrı ayrı saçılır (kendi ağırlığıyla), noktada sert çentik + toz; uzakta yalnız çentik
static func _isabet(v: Dictionary, p: Vector3, d: Vector3, kok: Node3D, parca: Array) -> void:
	var uzak := O.kamera_uzak(p)
	var yer: float = Game.terrain_height(p.x, p.z)
	var yerde := p.y - yer < 1.2
	var T := O.tas("T")
	var s := 1.0
	if parca.size() > 0 and is_instance_valid(parca[0]):
		s = (parca[0] as Node3D).scale.x
	if uzak < 50.0:
		for i in parca.size():
			var m0: MeshInstance3D = parca[i] if is_instance_valid(parca[i]) else null
			if not is_instance_valid(m0):
				continue
			var tf: Transform3D = m0.global_transform
			var m := O.mi(v, "tas_yuz%d" % i, T, {}, false)
			O.sahne().add_child(m)
			m.global_transform = tf
			var dis: Vector3 = (tf.basis * (YON[i] as Vector3)).normalized()
			var hiz: Vector3 = dis * randf_range(3.0, 6.0) - d * randf_range(1.0, 3.0) + Vector3.UP * randf_range(2.0, 4.0)
			_dus(m, hiz, yer if yerde else p.y - 6.0)
	# çentik: yüzey normali (yerde yukarı, duvarda geliş yönünün tersi)
	var n := Vector3.UP if yerde else -d.normalized()
	var ce := O.mi(v, "tas_centik", T, {}, false)
	O.sahne().add_child(ce)
	ce.global_position = (Vector3(p.x, yer, p.z) if yerde else p) + n * 0.02
	var yan := n.cross(Vector3.RIGHT if absf(n.x) < 0.9 else Vector3.FORWARD).normalized()
	ce.global_basis = Basis(yan, n, yan.cross(n)).rotated(n, randf() * TAU)
	var cs := clampf(s, 0.4, 1.0) * 1.3
	O.surec(ce, 5.0, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		ce.scale = Vector3.ONE * cs * (0.6 + 0.4 * u)
		ce.set_instance_shader_parameter("sonum", clampf((x - 4.0) / 1.0, 0.0, 1.0)))
	if uzak < 45.0:
		var tz := O.toz(14 if uzak < 25.0 else 6, 0.5, n, 70.0, 2.5, 6.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = p + n * 0.2
		tz.emitting = true
		tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	if yerde:
		O.YI.ekle(Vector3(p.x, yer, p.z), 1.6, O.YI.YARIK, 4.0)
	Sfx.play("hit_heavy", p, 0.7, 0.8)


static func _dus(m: MeshInstance3D, hiz: Vector3, yer: float) -> void:
	var don := Vector3(randf_range(-8, 8), randf_range(-5, 5), randf_range(-8, 8))
	var st := [m.global_position, hiz, false, 0.0]
	O.surec(m, 1.6, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if not st[2]:
			st[1] += Vector3(0, -22.0, 0) * dt
			var q: Vector3 = st[0] + st[1] * dt
			m.rotation += don * dt
			if (st[1] as Vector3).y < 0.0 and q.y < yer + 0.12:
				q.y = yer + 0.12
				st[2] = true
			st[0] = q
			m.global_position = q
		m.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.6, 0.0, 1.0)))
