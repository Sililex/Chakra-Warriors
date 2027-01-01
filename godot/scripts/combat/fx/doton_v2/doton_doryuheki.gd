extends RefCounted
## Doton: Doryūheki v2 (Doton rehberi kart 002): üstüne çıkılabilen katmanlı toprak duvar (köpek başı kabartmalı).
## Oynanış eskisiyle birebir (DotonFXB.doryuheki): 3.5 m önde, StaticBody3D + BoxShape 12 x 7 x 2 (x destan ölçeği 1-1.4), merkez 3.5 m;
## element duvarı kaydı (güç 45 x çarpan); 0.5 sn'de (TRANS_BACK) yükselir, 14 sn durur, 0.6 sn'de iner; yarık zemin bölgesi 10;
## sarsıntı 0.4. Görsel: plan/blender/doton/v2/doton_doryuheki.py -> data/fx_doton_doryuheki.bin, görsel kutuyla aynı yerde
## (tepe düz yürüyüş yüzeyi 7 m). Eğimde taban köşeleri ölçülür, gerekirse ek etek. Taban molozu yerde kalkar, tepeden çakıl dökülür.

const ID := "doton_doryuheki"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX := preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic)
## köpek başı kabartmaları: x, ön yüz (Blender y = 1 -> oyunda z = -1), yükseklik, eğim (Blender çıktısı)
const X := preload("res://scripts/combat/fx/stil5_fx.gd")   # görünüş
const KOPEK := [[-4.2, 3.51, -0.075], [-1.4, 3.78, -0.112], [1.4, 3.72, 0.104], [4.2, 3.68, -0.115]]


## Mühür biterken: avuçlar zemine, ön hat boyunca çakıl kalkar (0.35 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.35), func():
		if not pj.live(c):
			return
		var v := O.yukle(ID)
		if v.is_empty():
			return
		var d: Vector3 = c.face_dir()
		d.y = 0.0
		d = d.normalized() if d.length() > 0.01 else Vector3.FORWARD
		var yan := d.cross(Vector3.UP).normalized()
		var T := X.mat("kaya")
		for i in 9:
			var p := Game.jutsu_floor_at(c.global_position + d * 3.5 + yan * (-5.0 + i * 1.25 + randf_range(-0.3, 0.3)))
			var ck := O.mi(v, "tas_cakil%d" % (i % 3), T)
			O.sahne().add_child(ck)
			ck.global_position = p
			ck.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			var gec := i * 0.025
			var zip_ := randf_range(0.18, 0.35)
			O.surec(ck, 0.75, func(x: float):
				var u := clampf((x - gec) / 0.35, 0.0, 1.0)
				ck.global_position = p + Vector3.UP * (zip_ * 4.0 * u * (1.0 - u))
				ck.rotation.x += 0.08
				ck.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.25, 0.0, 1.0))))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var d = Jutsu._aim_flat(c, _t)
	var pos = c.global_position + d * 3.5
	pos.y = Game.jutsu_floor_at(pos).y
	var wall = StaticBody3D.new()
	var wk = clampf(VX.epic, 1.0, 1.4)
	for sh in X.duvar_carpisma(wk):   # görünen eğri tepeyle aynı şekil: görünmez köşe yok
		var cs = CollisionShape3D.new()
		cs.shape = sh
		wall.add_child(cs)
	var side_v = d.cross(Vector3.UP).normalized()
	if not v.is_empty():
		var vis := _gorsel(v, pos, d, side_v, wk)
		vis.scale = Vector3.ONE * wk
		wall.add_child(vis)
	Jutsu.get_tree().current_scene.add_child(wall)
	Jutsu._element_wall(wall, "doton", c, Vector3(0, 3.5, 0) * wk, Vector3(6, 3.5, 1) * wk, 45.0 * Jutsu._mult(c))
	wall.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), pos - Vector3(0, 7.5 * wk, 0))
	var tw = wall.create_tween()
	tw.tween_property(wall, "global_position:y", pos.y, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(14.0)
	tw.tween_property(wall, "global_position:y", pos.y - 7.5 * wk, 0.6)
	tw.tween_callback(wall.queue_free)
	_zone(pos, 10.0)
	if not v.is_empty():
		_zemin(v, pos, d, side_v, wk, wall)
	Sfx.play("earth", pos)
	if Game.world:
		Game.world.env.add_shake(0.4)


## Eski yarık zemin bölgesi (oyun tarafı birebir)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Duvarın kendi görseli (duvar gövdesinin çocuğu: çarpışmayla aynı hareket eder)
static func _gorsel(v: Dictionary, pos: Vector3, d: Vector3, side_v: Vector3, wk: float) -> Node3D:
	var vis := Node3D.new()
	var S := X.mat("kaya")
	X.duvar(vis)
	# eğim: taban köşelerinde zemin ölçülür; en alçak köşe tabandan 1.3 m'den aşağıdaysa ek etek (görünmez boşluk / havada taban yok)
	var en_alt := 0.0
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var q := Game.jutsu_floor_at(pos + side_v * sx * 6.0 * wk + d * sz * 1.0 * wk)
			en_alt = minf(en_alt, q.y - pos.y)
	if en_alt < -1.2:
		var et := O.mi(v, "tas_etek", S)
		vis.add_child(et)
		if en_alt < -3.8:
			var et2 := O.mi(v, "tas_etek", S)
			et2.position.y = -2.7
			vis.add_child(et2)
	return vis


## Zemin: taban molozu yerde kalkar (duvarla yükselmez), yan tozlar, tepeden dökülen çakıl, yarık izi
static func _zemin(v: Dictionary, pos: Vector3, d: Vector3, side_v: Vector3, wk: float, wall: Node3D) -> void:
	var uzak := O.kamera_uzak(pos)
	var S := X.mat("kaya")
	var mz := O.mi(v, "tas_moloz", S)
	O.sahne().add_child(mz)
	mz.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP).scaled(Vector3.ONE * wk), pos - Vector3.UP * 0.4)
	var omur := 0.5 + 14.0 + 0.6
	O.surec(mz, omur + 0.2, func(x: float):
		var u := clampf((x - 0.05) / 0.3, 0.0, 1.0)
		var inis := clampf((x - omur + 0.6) / 0.6, 0.0, 1.0)
		mz.global_position.y = pos.y - 0.4 + 0.4 * (1.0 - (1.0 - u) * (1.0 - u)) - 0.5 * inis
		mz.set_instance_shader_parameter("sonum", inis))
	for k in 3:
		O.YI.ekle(pos + side_v * (k - 1) * 4.2 * wk, 3.4 * wk, O.YI.YARIK, 14.5, d, 0.7)
	if uzak < 50.0:
		for k in 4:
			var bp = pos + side_v * (-4.5 + k * 3.0) * wk
			for fs in [-1.0, 1.0]:
				if randf() < 0.6:
					var tz := O.toz(10 if uzak < 25.0 else 4, 0.8, (d * fs * 1.6 + Vector3.UP * 0.6).normalized(), 30.0, 1.5, 3.5, ["BA9268", "5E4636"], true, 1.1)
					(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -3.0, 0)
					O.sahne().add_child(tz)
					tz.global_position = bp + d * fs * 1.6 * wk + Vector3.UP * 0.3
					tz.get_tree().create_timer(1.6).timeout.connect(tz.queue_free)
	# yükselişte tabakalar arası derin sürtünme sesi, 0.5 sn'de taş oturuşu
	Sfx.play("earth", pos, 0.6, 0.7)
	wall.get_tree().create_timer(0.48).timeout.connect(func():
		if is_instance_valid(wall):
			Sfx.play("hit_heavy", pos, 0.55, 0.6))
	# tepeden dökülen çakıl (0.3 sn): kenardan düşen birkaç taş + ince kırıntı
	wall.get_tree().create_timer(0.3).timeout.connect(func():
		if not is_instance_valid(wall) or uzak > 45.0:
			return
		for k in 4:
			var tp: Vector3 = pos + Vector3.UP * 7.0 * wk + side_v * randf_range(-5.0, 5.0) * wk + d * randf_range(-0.9, 0.9) * wk
			var tz := O.toz(6, 0.6, Vector3.DOWN, 25.0, 0.5, 2.0, ["BA9268", "82604B"], true, 1.1)
			(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -14.0, 0)
			O.sahne().add_child(tz)
			tz.global_position = tp
			tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)
			var ck := O.mi(v, "tas_cakil%d" % (k % 3), S)
			O.sahne().add_child(ck)
			var p0: Vector3 = tp + d * (1.05 if randf() < 0.5 else -1.05) * wk
			var zemin := Game.jutsu_floor_at(p0).y
			var vy0 := randf_range(0.0, 1.0)
			var don := randf_range(-8.0, 8.0)
			ck.global_position = p0
			O.surec(ck, 1.6, func(x: float):
				var y := p0.y + vy0 * x - 7.0 * x * x
				ck.global_position = Vector3(p0.x, maxf(y, zemin + 0.05), p0.z)
				if y > zemin + 0.05:
					ck.rotation.x = don * x
				ck.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 0.4, 0.0, 1.0))))
