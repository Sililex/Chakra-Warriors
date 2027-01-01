extends RefCounted
## Earth Release: Rock Shelter v2 (Doton rehberi kart 040, palet S): dostların üstünü örten dışbükey taş sığınak.
## Oynanış eskisiyle birebir (DotonFXA.earth_release_rock_shelter): meşguliyet 0.7, "crouch" 1.4, atanın yerinde yarık bölgesi (6.0),
## sarsıntı 0.7, oyuncuysa "Kaya Sığınağı" etkisi 5 sn (zırh 0.15). Kubbe eskisi gibi yalnız görseldir (çarpışma eklenmedi), ömrü aynı:
## 0.35 sn'de kurulur, 4.5 sn durur, 0.5 sn'de zemine çekilir. Görsel (plan/blender/doton/v2/earth_release_rock_shelter.py):
## önce dış çemberde alçak destek ayakları yükselir (0-0.15), sonra yedi geniş levha dış alt kenarlarındaki menteşeden içe eğilerek
## kapanır (0.08-0.3), kilit taşı tepeye oturur (0.26-0.35). Arka dilim (kamera tarafı) açık: içerisi görünür, iç yüz sakin toprak
## renginde. Dışarıdan gelen mermi kubbeye yaklaştığında dış yüzden kıymıklar düşer (yalnız görsel). Bitişte bölümler zemine çekilir.

const ID := "earth_release_rock_shelter"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const R0 := 2.6


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	pj.anim(c, "crouch", 1.4)
	var at: Vector3 = pj.gp(c.global_position)
	_crack_zone(at, 6.0)
	if not v.is_empty():
		_kubbe(pj, v, c, at)
	pj.shake(0.7)
	if c is Player:
		Buffs.add("rock_shelter", 5.0, {"armor": 0.15, "_name": "Kaya Sığınağı", "_desc": "kubbenin içindesin: gelen hasar çok azalır"})
	Sfx.play("earth", at, 0.8)


## Eski yarık bölgesi (DotonFXA._crack_zone birebir)
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _kubbe(pj, v: Dictionary, c: Node3D, at: Vector3) -> void:
	var mat := O.tas("S")
	var face: Vector3 = c.face_dir()
	face.y = 0.0
	face = face.normalized() if face.length() > 0.01 else Vector3.FORWARD
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()   # süreç taşıyıcı; bütün parçalar onun çocuğu, onunla birlikte silinir
	O.sahne().add_child(kok)
	var H := {"c": c}   # sonradan çalışan süreç düğümü doğrudan tutmaz
	var levha := []
	var ayak := []
	var hsum := 0.0
	for i in 8:
		var dir := face.rotated(Vector3.UP, i * TAU / 8.0)
		if i != 4:   # arka dilim açık (kamera tarafı)
			var hp: Vector3 = pj.gp(at + dir * R0)
			hsum += hp.y
			var m := O.mi(v, "tas_levha%d" % (i % 3), mat, {}, uzak < 50.0)
			kok.add_child(m)
			m.global_position = hp - Vector3.UP * 0.05
			var b := Basis.looking_at(dir, Vector3.UP)
			levha.append([m, b, randf_range(-0.02, 0.06), hp - Vector3.UP * 0.05])
			m.global_basis = b * Basis(Vector3.RIGHT, deg_to_rad(-80.0))
			m.visible = false
		var da := face.rotated(Vector3.UP, (i + 0.5) * TAU / 8.0)
		var fp: Vector3 = pj.gp(at + da * (R0 + 0.05))
		var f := O.mi(v, "tas_ayak%d" % (i % 3), mat, {}, uzak < 35.0)
		kok.add_child(f)
		f.global_basis = Basis.looking_at(da, Vector3.UP)
		f.global_position = fp - Vector3.UP * 0.8
		ayak.append([f, fp])
	var kh := hsum / 7.0
	var kilit := O.mi(v, "tas_kilit", mat, {}, uzak < 50.0)
	kok.add_child(kilit)
	var kp := Vector3(at.x, kh, at.z)
	kilit.global_basis = Basis(Vector3.UP, atan2(-face.x, -face.z))
	kilit.global_position = kp + Vector3.UP * 1.6
	kilit.visible = false
	var st := {"toz": false, "son": false, "tara": 0.0, "px": 0.0}
	O.surec(kok, 5.35, func(x: float):
		var dt: float = x - st["px"]
		st["px"] = x
		var bit := clampf((x - 4.85) / 0.5, 0.0, 1.0)
		# ayaklar: 0-0.15 yükselir; bitişte iner
		for e in ayak:
			var f: MeshInstance3D = e[0]
			var u := clampf(x / 0.15, 0.0, 1.0)
			var eu := 1.0 - (1.0 - u) * (1.0 - u)
			f.global_position = (e[1] as Vector3) - Vector3.UP * (0.8 * (1.0 - eu) + 0.9 * bit * bit)
			f.set_instance_shader_parameter("sonum", bit * 0.7)
		# levhalar: 0.08-0.3 menteşeden içe kapanır (her biri biraz farklı), bitişte dışa açılıp çekilir
		for i in levha.size():
			var e: Array = levha[i]
			var m: MeshInstance3D = e[0]
			var g: float = e[2]
			var u := clampf((x - 0.08 - g - i * 0.012) / 0.22, 0.0, 1.0)
			var eu := 1.0 + 2.0 * pow(u - 1.0, 3.0) + 1.0 * pow(u - 1.0, 2.0)   # hafif aşıp oturur
			m.visible = x > 0.06
			var ac := -80.0 * (1.0 - eu) - 35.0 * bit
			m.global_basis = (e[1] as Basis) * Basis(Vector3.RIGHT, deg_to_rad(ac))
			m.set_instance_shader_parameter("titre", 0.012 if (u > 0.85 and x < 0.42) else 0.0)
			m.set_instance_shader_parameter("sonum", bit * 0.75)
			m.global_position = (e[3] as Vector3) - Vector3.UP * 1.1 * bit * bit
		# kilit taşı: 0.26-0.35 tepeye iner; bitişte önce o çözülür
		var ku := clampf((x - 0.26) / 0.09, 0.0, 1.0)
		kilit.visible = x > 0.24
		kilit.global_position = kp + Vector3.UP * (1.6 * (1.0 - ku * ku) + 0.3 * bit)
		kilit.set_instance_shader_parameter("sonum", clampf(bit * 1.4, 0.0, 1.0))
		kilit.set_instance_shader_parameter("titre", 0.015 if (ku >= 1.0 and x < 0.42) else 0.0)
		if x >= 0.35 and not st["toz"]:
			st["toz"] = true
			Sfx.play("hit_heavy", kp + Vector3.UP * 2.3, 0.5, 0.6)
			if uzak < 45.0:
				var tz := O.toz(14 if uzak < 18.0 else 5, R0, Vector3.UP, 60.0, 0.8, 2.4, ["BA9268", "5E4A3C"], true, 0.8)
				O.sahne().add_child(tz)
				tz.global_position = at + Vector3.UP * 0.1
				tz.emitting = true
				tz.get_tree().create_timer(1.1).timeout.connect(tz.queue_free)
		# dış vuruş: kubbeye yaklaşan düşman mermisi dış yüzden kıymık düşürür (görsel)
		st["tara"] += dt
		if st["tara"] > 0.1 and x > 0.35 and bit <= 0.0 and uzak < 40.0:
			st["tara"] = 0.0
			for pr in kok.get_tree().get_nodes_in_group("projectiles"):
				var sh = pr.get("shooter")
				if pr.has_meta("kv_siginak") or sh == null or not is_instance_valid(sh) or not is_instance_valid(H["c"]) or not Combat.hostile(H["c"], sh):
					continue
				var pp: Vector3 = pr.global_position
				var dx := Vector3(pp.x - at.x, 0, pp.z - at.z)
				if dx.length() < R0 + 0.8 and dx.length() > R0 - 0.6 and pp.y < kh + 2.8 and dx.normalized().dot(face) > -0.8:
					pr.set_meta("kv_siginak", true)
					_kiymik(v, at + dx.normalized() * R0 + Vector3.UP * clampf(pp.y - at.y, 0.3, 2.0), dx.normalized())
		pass)
	O.YI.ekle(at, 5.0, O.YI.YARIK, 5.4)


static func _kiymik(v: Dictionary, p: Vector3, dis: Vector3) -> void:
	Sfx.play("step_stone", p, 1.3, 0.7)   # dıştan sert çarpma
	for i in 3:
		var kr := O.mi(v, "tas_kiymik%d" % (i % 2), O.tas("S"), {}, false)
		O.sahne().add_child(kr)
		kr.global_position = p
		var st := {"v": dis * randf_range(1.5, 3.0) + Vector3(randf_range(-1, 1), randf_range(0.5, 2.0), randf_range(-1, 1)), "x": 0.0}
		O.surec(kr, 0.9, func(x: float):
			var dt: float = x - st["x"]
			st["x"] = x
			st["v"] += Vector3(0, -18.0, 0) * dt
			var np: Vector3 = kr.global_position + st["v"] * dt
			var yer := Game.terrain_height(np.x, np.z)
			if np.y < yer + 0.03:
				np.y = yer + 0.03
				st["v"] = st["v"] * Vector3(0.3, -0.2, 0.3)
			kr.global_position = np
			kr.rotation += Vector3(10, 7, 4) * dt
			kr.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.3, 0.0, 1.0)))
