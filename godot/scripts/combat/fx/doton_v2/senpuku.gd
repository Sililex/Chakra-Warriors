extends RefCounted
## Senpuku v2 (Doton rehberi kart 005): sessiz yer altı gizlenmesi.
## Oynanış eskisiyle birebir (DotonFXB.senpuku): meşguliyet 0.4, çömelme; beden 0.6 sn'de 2 m iner; oyuncuya 3 sn gizlilik
## (görünmez, hasar almaz); 3 sn sonra 14 m içindeki hedefin 0.8 m arkasından çıkış, kanca hareketi, yarık zemin (2.2 x 1.6),
## 2 m vuruş: hasar 1.0, fırlatma 9, itme 4, ağır.
## Görsel: plan/blender/doton/v2/senpuku.py -> data/fx_senpuku.bin. Dizler kapanırken ayak çevresinde dar toprak halkası; beden
## basamak basamak iner, saç uçları da girince iki dudaklı yarık kapanır ve iz kalmaz (gizlenince düşmana ipucu yok).
## Çıkışta zemin iki yana ayrılır, toprak parçaları savrulur.

const ID := "senpuku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX := preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic)
const MENTESE := 0.68   # dudak menteşesi (model dış kenarı)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.4)
	pj.anim(c, "crouch", 1.6)
	var g0 = pj.gp(c.global_position)
	if not v.is_empty():
		_gir(v, g0, c.face_dir())
	Sfx.play("earth", c.global_position, 0.6)
	var m = c.get("model")
	if m:
		# basamaklı iniş: üç adım (eski toplam süre 0.6 sn ve son derinlik -2 m aynı)
		var tw = m.create_tween()
		tw.tween_property(m, "position:y", -0.55, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.07)
		tw.tween_property(m, "position:y", -1.2, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.07)
		tw.tween_property(m, "position:y", -2.0, 0.21).set_trans(Tween.TRANS_SINE)
	if c is Player:
		Buffs.add("stealth_senpuku", 3.0, {"stealth": 1.0, "armor": 0.0, "_desc": "Yerin altındasın: görünmez, hasar almazsın"})
	pj.after(3.0, func():
		if not pj.live(c):
			return
		var tt = pj.tg(c, t, 14.0)
		if tt:
			c.global_position = pj.gp(tt.global_position + pj.fwd(c, tt) * -0.8)
		if m:
			m.create_tween().tween_property(m, "position:y", 0.0, 0.15)
		pj.anim(c, "hook", 1.6)
		_zone(c.global_position, 2.2 * 1.6)
		if not v.is_empty():
			_cik(v, pj.gp(c.global_position), c.face_dir())
		Sfx.play("hit_heavy", c.global_position, 0.9)
		var hs = pj.hit(c, c.global_position + Vector3.UP * 1.0, 2.0, pj.inf(c, "senpuku", 1.0, {"launch": 9.0, "knock": 4.0, "kind": "heavy"}))
		if not hs.is_empty() and is_instance_valid(hs[0]) and not v.is_empty():
			var hp = hs[0].global_position + Vector3.UP * 1.0
			var tz := O.toz(14, 0.3, Vector3.UP, 35.0, 4.0, 8.0, ["AE9574", "4E3E33"], true, 0.7)
			O.sahne().add_child(tz)
			tz.global_position = hp
			tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free))


## Eski yarık zemin bölgesi (oyun tarafı birebir)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## İki dudak: kok'un çocukları; ac 0 kapalı (düz, birleşik), 1 açık (iki yana kayık, dışa kalkık)
static func _dudaklar(v: Dictionary, kok: Node3D) -> Array:
	var Y := O.tas("Y")
	var out := []
	for s in [1.0, -1.0]:
		var pv := Node3D.new()
		kok.add_child(pv)
		pv.rotation.y = 0.0 if s > 0 else PI
		var h := Node3D.new()   # menteşe
		pv.add_child(h)
		h.position = Vector3(MENTESE, 0, 0)
		var m := O.mi(v, "tas_dudak", Y)
		h.add_child(m)
		m.position = Vector3(-MENTESE, 0, 0)
		out.append(h)
	return out


static func _ac(dudak: Array, ac: float) -> void:
	for h in dudak:
		(h as Node3D).position.x = MENTESE + 0.32 * ac
		(h as Node3D).rotation.z = -0.55 * ac


## Gömülme: ayakta dar halka (0.2 sn), yarık açık başlar; beden indikçe kapanır (0.65 sn'de tam), sonra her şey toprağa çekilir
static func _gir(v: Dictionary, g0: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g0 + Vector3.UP * 0.02
	kok.rotation.y = atan2(fd.x, fd.z)
	var hk := O.mi(v, "tas_halka", O.tas("Y"))
	kok.add_child(hk)
	var dd := _dudaklar(v, kok)
	var tz := O.toz(8, 0.5, Vector3.UP, 60.0, 1.0, 2.5, ["AE9574", "68503F"], true, 0.6)
	O.sahne().add_child(tz)
	tz.global_position = g0 + Vector3.UP * 0.15
	tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	O.surec(kok, 1.0, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		hk.position.y = -0.25 + 0.25 * (1.0 - (1.0 - u) * (1.0 - u)) - 0.4 * clampf((x - 0.55) / 0.3, 0.0, 1.0)
		hk.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.3, 0.0, 1.0))
		# yarık: 0.15'te açık belirir, 0.45-0.65 arası kapanır (saç uçları girdikten sonra)
		var ac := 1.0 - clampf((x - 0.45) / 0.2, 0.0, 1.0)
		_ac(dd, ac * clampf(x / 0.15, 0.0, 1.0))
		for h in dd:
			(h as Node3D).position.y = -0.3 * clampf((x - 0.7) / 0.25, 0.0, 1.0)
			var m: MeshInstance3D = (h as Node3D).get_child(0)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.25, 0.0, 1.0)))
	Sfx.play("wind", g0, 0.5, 0.35)   # boğuk kum sürtünmesi


## Çıkış: kapalı yarık belirir ve iki yana ayrılır, toprak parçaları savrulur, ince kırıntı
static func _cik(v: Dictionary, g: Vector3, fd: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g + Vector3.UP * 0.02
	kok.rotation.y = atan2(fd.x, fd.z) + PI * 0.5
	var dd := _dudaklar(v, kok)
	var Y := O.tas("Y")
	var parca: Array = []
	if uzak < 35.0:
		for i in 6:
			var p := O.mi(v, "tas_parca%d" % (i % 3), Y)
			O.sahne().add_child(p)
			var a := TAU * (i + randf_range(-0.3, 0.3)) / 6.0
			var vel := Vector3(cos(a) * randf_range(2.0, 3.5), randf_range(4.0, 6.5), sin(a) * randf_range(2.0, 3.5))
			p.global_position = g + Vector3(cos(a), 0.1, sin(a)) * 0.4
			parca.append([p, p.global_position, vel, Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9)), Game.jutsu_floor_at(p.global_position).y])
	O.surec(kok, 2.6, func(x: float):
		_ac(dd, clampf(x / 0.12, 0.0, 1.0) * (1.0 - 0.3 * clampf((x - 1.5) / 0.6, 0.0, 1.0)))
		for h in dd:
			(h as Node3D).position.y = -0.5 * clampf((x - 2.0) / 0.6, 0.0, 1.0)
			var m: MeshInstance3D = (h as Node3D).get_child(0)
			m.set_instance_shader_parameter("sonum", clampf((x - 2.1) / 0.5, 0.0, 1.0))
		for e in parca:
			var p: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(p):
				continue
			var p0: Vector3 = e[1]
			var vel: Vector3 = e[2]
			var y := p0.y + vel.y * x - 9.0 * x * x
			var zemin: float = e[4]
			var tx := x if y > zemin else (vel.y + sqrt(maxf(0.0, vel.y * vel.y + 36.0 * (p0.y - zemin)))) / 18.0
			p.global_position = Vector3(p0.x + vel.x * tx, maxf(y, zemin), p0.z + vel.z * tx)
			p.rotation = (e[3] as Vector3) * tx
			p.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.6, 0.0, 1.0)))
	kok.tree_exiting.connect(func():
		for e in parca:
			if is_instance_valid(e[0]):
				e[0].queue_free())
	if uzak < 45.0:
		var tz := O.toz(22 if uzak < 20.0 else 8, 0.6, Vector3.UP, 45.0, 5.0, 10.0, ["AE9574", "4E3E33"], true, 0.8)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.3
		tz.get_tree().create_timer(1.1).timeout.connect(tz.queue_free)
	O.YI.ekle(g, 1.6, O.YI.YARIK, 4.0)
	Sfx.play("earth", g, 1.1, 0.7)
