extends Node
## Tarz filmi (--write-movie ile): SEC=tarz,tarz ... her tarz iki kombo; satır: FILM tarz bas son (kare). Eski başlık: bahçede bir düşmana baş / karın / omuz / bacak hizasından gerçek vuruş isabeti; karelerden tek pafta + sayılar
var main: Node
var e: Enemy
var _egim := 0.0
var _f := Vector3.FORWARD
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	if OS.has_environment("YAS"):
		var yy := float(OS.get_environment("YAS"))
		Aging.set_years(Game.profile, yy)
		pl.model.refresh_years(yy)
		pl.model.apply_age(Aging.stage(yy))
	print("TARZ BEDEN yas %.0f evre %s boy %.2f" % [Aging.player_years(), Aging.stage(Aging.player_years()), pl.model.age_scale])
	Combat.quiet = true
	Game.settings["blood"] = false
	get_viewport().scaling_3d_scale = 1.0
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	e = Enemy.new()
	var a = Enemy.archetype("rogue", 0)
	a.merge({"hp": 99999.0, "level": 20, "guard": 0.0, "sub": 0.0, "jutsu": [], "tools": false}, true)
	e.setup(a)
	get_tree().current_scene.add_child(e)
	var g: Vector3 = pl.global_position
	e.global_position = g + pl.face_dir() * 1.3
	await _w(1.5)
	e.set_process(false)
	var cam := Camera3D.new()
	cam.fov = 38.0
	add_child(cam)
	cam.make_current()
	pl.set_physics_process(true)
	var C = pl.combat
	var yan: Vector3 = pl.face_dir().cross(Vector3.UP).normalized()
	for sid in OS.get_environment("SEC").split(","):
		C.dbg_wid = String(sid)
		await _oyun(0.4)
		var f0 := Engine.get_process_frames()
		for tur in 2:
			C.action = ""
			C.combo_reset = 0.0
			C.branch = ""
			e.stun_meter = 0.0
			e.stun_armor_ms = 0
			e.velocity = Vector3.ZERO
			e.state = "idle"
			e.hp = e.max_hp
			e.set_meta("okunan", {})
			pl.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z)
			pl.velocity = Vector3.ZERO
			pl.facing = 0.0
			pl.model.rotation.y = 0.0
			e.global_position = pl.global_position + pl.face_dir() * 1.5
			C.lock_target = e
			var orta: Vector3 = (pl.global_position + e.global_position) * 0.5
			await _oyun(0.55, cam, pl, yan)
			C.attack()
			var bsay := 0
			var son := -1
			var t := 0.0
			while t < 4.2:
				await get_tree().process_frame
				t += get_process_delta_time()
				e.attack_cd = 99.0
				e.ranged_cd = 99.0
				_kamera(cam, pl, yan)
				var kimlik: int = C.step + 100 * C.bstep
				if C.action == "attack" and kimlik != son:
					son = kimlik
					bsay = 0
				if C.action != "attack" and son >= 0:
					break
				var cc: Dictionary = C._combo(C.step)
				var z := 0.4
				if cc.get("keys") is Dictionary:
					z = float(cc["keys"].get("chain", 0.4)) / float(cc.get("key_spd", 1.0))
				if bsay == 0 and C.t >= z - 0.1:
					bsay = 1
					C.attack()
			await _oyun(1.7, cam, pl, yan)   # düşüş ve kalkış görünsün
		print("FILM %s %d %d" % [sid, f0, Engine.get_process_frames()])
	print("FILM bitti")
	get_tree().quit()


var _o := Vector3.INF
var _uz := 4.6
func _kamera(cam: Camera3D, pl: Node3D, yan: Vector3) -> void:
	var ara: float = clampf(pl.global_position.distance_to(e.global_position), 1.5, 9.0)
	var h: Vector3 = pl.global_position + (e.global_position - pl.global_position).limit_length(9.0) * 0.5
	h.y = pl.global_position.y
	_o = h if _o == Vector3.INF or _o.distance_to(h) > 7.0 else _o.lerp(h, 0.12)
	_uz = lerpf(_uz, 4.6 + (ara - 1.5) * 0.85, 0.1)
	if Hud.dialog_open():
		Hud.close_dialog()
	cam.make_current()
	cam.global_position = _o + yan * _uz + Vector3.UP * 1.45
	cam.look_at(_o + Vector3.UP * 0.95)


func _oyun(s: float, cam: Camera3D = null, pl: Node3D = null, yan := Vector3.ZERO) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		e.attack_cd = 99.0
		e.ranged_cd = 99.0
		if cam != null:
			_kamera(cam, pl, yan)
