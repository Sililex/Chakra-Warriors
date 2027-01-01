extends RefCounted
## Suiton: Suikyū v2 (Suiton rehberi kart 075): baş çevresine yapışan bağımsız su topu (kullanıcıya bağlı hortum yok).
## Elden kopan küçük ön damla yayla hedefin yüzüne gider, yüz hattına yayılıp ensede birleşir; top baş kemiğini izler, gözlerin önünde
## düzensiz açıklık kalır (ağız-burun kapalı). Her hasar vuruşunda hava cepleri yukarı fırlar; bitince top alttan yarılıp omuzlara dökülür.
## Oynanış eskisiyle birebir (suiton_g21.suikyu): meşguliyet 0.6, menzil 20, 0.25 sn sonra hedefe 3 sn "slow", 3 sn boyunca saniyede
## bir 0.4 hasar (knock 0, light, yarıçap radius + 0.3), bitişte yere su (SavasSuyu.bas 1.0), "water" sesleri.
## Görsel: plan/blender/suiton/v2/suiton_suikyu.py → data/fx_suiton_suikyu.bin

const ID := "suiton_suikyu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const ACIK := 0.33   # gözlerin önündeki açıklık (A sırası)


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


## Baş merkezi: gerçek baş kemiği (yoksa boy oranı)
static func _bas(tt: Node3D) -> Vector3:
	var boy := float(tt.get("height")) if tt.get("height") != null else 1.8
	var m = tt.get("model")
	if m != null and m.get("skel") != null and is_instance_valid(m.skel):
		var i: int = m.skel.find_bone("Head")
		if i >= 0:
			return m.skel.global_transform * m.skel.get_bone_global_pose(i).origin + Vector3.UP * 0.12 * boy / 1.8
	return tt.global_position + Vector3.UP * boy * 0.9


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 20.0)
	var h := {"c": c, "tt": tt, "kok": null}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	if tt and not v.is_empty():
		_damla(v, pj.hand_pos(c, true), h)
	pj.after(0.25, func():
		var cc = h["c"]
		var hd = h["tt"]
		if not is_instance_valid(cc) or not pj.live(cc) or hd == null or not is_instance_valid(hd):
			return
		if not v.is_empty():
			h["kok"] = _top(v, hd)
		if hd.has_method("apply_status"):
			hd.apply_status("slow", 3.0)
		Sfx.play("water", _bas(hd), 1.1)
		pj.every(3.0, 1.0, func(_i, _k):
			var c2 = h["c"]
			var t2 = h["tt"]
			if is_instance_valid(t2) and is_instance_valid(c2) and pj.live(t2):
				pj.hit(c2, t2.global_position + Vector3.UP, t2.radius + 0.3, pj.inf(c2, ID, 0.4, {"knock": 0.0, "kind": "light", "element": "suiton"}))
				_cep(v, h)
				Sfx.play("water", _bas(t2), 1.7, 0.35), func():
			var k = h["kok"]
			if k != null and is_instance_valid(k):
				var p: Vector3 = k.global_position
				_dokul(v, k)
				SavasSuyu.bas(pj.gp(p), 1.0)
			else:
				var t3 = h["tt"]
				if is_instance_valid(t3):
					SavasSuyu.bas(pj.gp(_bas(t3)), 1.0)))
	Sfx.play("water", c.global_position, 1.2)


## Elden kopan ön damla: 0.25 sn yayla hedefin yüzüne (hedef kaçarsa son bilinen yere)
static func _damla(v: Dictionary, hand: Vector3, h: Dictionary) -> void:
	var m := O.mi(v, "on_damla", O.su("W"), {"dalga": 0.01, "akis": 2.0, "salinim": 0.02})
	O.sahne().add_child(m)
	m.global_position = hand
	var son := {"to": _bas(h["tt"])}
	O.surec(m, 0.26, func(x: float):
		var t2 = h["tt"]
		if t2 != null and is_instance_valid(t2):
			son["to"] = _bas(t2) + t2.face_dir() * 0.3 if t2.has_method("face_dir") else _bas(t2)
		var to: Vector3 = son["to"]
		var u := clampf(x / 0.25, 0.0, 1.0)
		var mid := hand.lerp(to, 0.5) + Vector3.UP * 1.0
		var p := hand.lerp(mid, u).lerp(mid.lerp(to, u), u)
		var ileri := mid.lerp(to, u) - hand.lerp(mid, u)
		if ileri.length() > 0.01:
			m.look_at(p + ileri, Vector3.UP if absf(ileri.normalized().y) < 0.95 else Vector3.RIGHT)
		m.global_position = p
		m.scale = Vector3.ONE * (0.8 + 0.6 * u))


## Baş topu (hedefin çocuğu: hedef silinince onunla gider). 0-0.2 sn yüzden yayılıp ensede birleşir; sonra kemiği izler.
static func _top(v: Dictionary, hd: Node3D) -> Node3D:
	var boy := float(hd.get("height")) if hd.get("height") != null else 1.8
	var s := clampf(boy / 1.8, 0.6, 3.0)
	var kok := Node3D.new()
	hd.add_child(kok)
	var kr := O.mi(v, "kure", O.su("W"), {"dalga": 0.012, "akis": 0.9, "salinim": 0.0, "kopuk": 1.0, "sonum": 0.95})
	kok.add_child(kr)
	kok.global_position = _bas(hd)
	O.surec(kok, 30.0, func(x: float):
		var pa := kok.get_parent() as Node3D
		if pa == null:
			return
		kok.global_position = _bas(pa)
		if pa.has_method("face_dir"):
			var fd: Vector3 = pa.face_dir()
			fd.y = 0.0
			if fd.length() > 0.1:
				kok.look_at(kok.global_position + fd, Vector3.UP)   # Blender +Y (yüz) = Godot -Z
		# yayılma: önden arkaya (sonum 0.95 → açıklık), önce yüzde basık, ensede tamamlanır
		var u := _yum(x / 0.22)
		kr.set_instance_shader_parameter("sonum", lerpf(0.95, ACIK, u))
		kr.position = Vector3(0, 0, -0.12 * (1.0 - u))
		var nef := 1.0 + 0.025 * sin(x * 7.0)
		kok.scale = Vector3(s * nef * (0.8 + 0.2 * u), s / nef * (0.8 + 0.2 * u), s * nef)
		if kok.has_meta("bit"):
			kok.queue_free())
	return kok


## Hasar vuruşu: hava cepleri yüzeyden yukarı fırlar
static func _cep(v: Dictionary, h: Dictionary) -> void:
	var k = h["kok"]
	if k == null or not is_instance_valid(k):
		return
	for i in 2:
		var m := O.mi(v, "cep", O.su("W"), {"dalga": 0.005, "akis": 1.0})
		O.sahne().add_child(m)
		var p0: Vector3 = (k as Node3D).global_position + Vector3(randf_range(-0.12, 0.12), 0.22, randf_range(-0.12, 0.12))
		var dx := Vector3(randf_range(-0.3, 0.3), 0.0, randf_range(-0.3, 0.3))
		m.global_position = p0
		O.surec(m, 0.5, func(x: float):
			m.global_position = p0 + Vector3.UP * (1.6 * x - 1.2 * x * x) + dx * x
			m.scale = Vector3.ONE * (0.6 + 0.8 * _yum(x / 0.1))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))


## Bitiş: top alttan yarılır, yaka omuzlara dökülür
static func _dokul(v: Dictionary, k: Node3D) -> void:
	var pa := k.get_parent() as Node3D
	var gt := k.global_transform
	k.set_meta("bit", true)
	var kr := O.mi(v, "kure", O.su("W"), {"dalga": 0.02, "akis": 1.5, "kopuk": 1.0, "sonum": ACIK})
	var dk := O.mi(v, "dokulme", O.su("W"), {"dalga": 0.02, "akis": 3.0, "salinim": 0.03, "kopuk": 1.0, "sonum": 1.0})
	var n := Node3D.new()
	if pa != null and is_instance_valid(pa):
		pa.add_child(n)
	else:
		O.sahne().add_child(n)
	n.global_transform = gt
	n.add_child(kr)
	n.add_child(dk)
	O.surec(n, 0.8, func(x: float):
		var u := _yum(x / 0.3)
		kr.scale = Vector3(1.0 + 0.25 * u, 1.0 - 0.6 * u, 1.0 + 0.25 * u)
		kr.position = Vector3(0, -0.12 * u, 0)
		kr.set_instance_shader_parameter("sonum", lerpf(ACIK, 1.0, clampf(x / 0.35, 0.0, 1.0)))
		dk.set_instance_shader_parameter("sonum", clampf(1.0 - x / 0.25, 0.0, 1.0) if x < 0.35 else clampf((x - 0.35) / 0.45, 0.0, 1.0)))
	Sfx.play("water", gt.origin, 0.9, 0.6)
