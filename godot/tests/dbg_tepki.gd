extends Node
## Darbe tepkisi: bahçede bir düşmana baş / karın / omuz / bacak hizasından gerçek vuruş isabeti; karelerden tek pafta + sayılar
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
	Combat.quiet = true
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
	pl.set_physics_process(false)
	var cam := Camera3D.new()
	cam.fov = 38.0
	add_child(cam)
	cam.make_current()
	var pafta := Image.create(6 * 400, 5 * 440, false, Image.FORMAT_RGB8)
	var sira := 0
	for v in [["bas", 1.62, 0.0], ["karin", 1.12, 0.0], ["omuz", 1.35, 0.2], ["bacak", 0.45, 0.12], ["bas_seri", 1.62, 0.1]]:
		e.stun_meter = 0.0
		e.stun_armor_ms = 0
		e.velocity = Vector3.ZERO
		e.target = pl
		e.state = "idle"
		e.state_t = 0.0
		e.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z) + pl.face_dir() * 1.3
		var f: Vector3 = (e.global_position - g) * Vector3(1, 0, 1)
		f = f.normalized()
		e.facing = atan2(f.x, f.z)
		e.attack_cd = 99.0
		e.ranged_cd = 99.0
		await _w(0.5)
		Hud.close_dialog()
		var yan := f.cross(Vector3.UP)
		var pt: Vector3 = e.global_position - f * 0.2 + Vector3.UP * float(v[1]) + yan * float(v[2])
		cam.make_current()
		cam.global_position = e.global_position + yan * 2.9 - f * 1.3 + Vector3.UP * 1.3
		cam.look_at(e.global_position + Vector3.UP * 0.95 + f * 0.2)
		var sk0: Skeleton3D = e.model.skel
		if not sk0.has_meta("olc"):
			sk0.set_meta("olc", true)
			sk0.skeleton_updated.connect(func():
				var gv: Vector3 = sk0.global_transform.basis * (sk0.get_bone_global_pose(sk0.find_bone("Neck")).origin - sk0.get_bone_global_pose(sk0.find_bone("Hips")).origin)
				_egim = rad_to_deg(atan2(-gv.dot(_f), gv.y)))
		_f = f
		var info := {"dmg": 20.0, "knock": 2.0, "launch": 0.0, "kind": "light", "melee": true, "dir": f, "hitstop": 0.0, "no_blood": true}
		var h = Combat.hit_sphere(pl, pt, 0.3, info)
		var ov = e.model.overlay
		print("TEPKI %s isabet %d bölge %d yan %.2f durum %s" % [v[0], h.size(), ov.hit_kind, ov.hit_side, e.state])
		var t0 := Time.get_ticks_msec()
		var ikinci := false
		var enb := 0.0
		var son := Quaternion.IDENTITY
		var ilk := true
		for k in 6:
			var hedef: float = [0.02, 0.07, 0.14, 0.24, 0.4, 0.7][k]
			while (Time.get_ticks_msec() - t0) / 1000.0 < hedef:
				await get_tree().process_frame
				var sk: Skeleton3D = e.model.skel
				var q := sk.get_bone_global_pose(sk.find_bone("Head")).basis.get_rotation_quaternion()
				if not ilk:
					enb = maxf(enb, rad_to_deg(son.angle_to(q)))
				ilk = false
				son = q
				if v[0] == "bas_seri" and not ikinci and (Time.get_ticks_msec() - t0) > 180:
					ikinci = true
					Combat.hit_sphere(pl, pt - yan * 0.25 - Vector3.UP * 0.45, 0.3, info)
			print("TEPKI %s t %.2f öne eğilme %.0f derece" % [v[0], (Time.get_ticks_msec() - t0) / 1000.0, _egim])
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var s := im.get_height()
			im = im.get_region(Rect2i((im.get_width() - int(s * 0.9)) / 2, 0, int(s * 0.9), s))
			im.resize(400, 440)
			pafta.blit_rect(im, Rect2i(0, 0, 400, 440), Vector2i(k * 400, sira * 440))
		print("TEPKI %s başın bir karedeki en büyük dönüşü %.1f derece" % [v[0], enb])
		sira += 1
		await _w(0.6)
	pafta.save_jpg("res://../_tmp/tepki/%s.jpg" % OS.get_environment("ETK"), 0.9)
	get_tree().quit()
