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
	var pafta := Image.create(8 * 300, 4 * 330, false, Image.FORMAT_RGB8)
	var sira := 0
	for v in [["onden", 1.0], ["arkadan", -1.0], ["onden2", 1.0], ["arkadan2", -1.0]]:
		e.stun_meter = 0.0
		e.stun_armor_ms = 0
		e.sub_inv = 0.0
		e.skill = 0.0
		e.velocity = Vector3.ZERO
		e.state = "idle"
		e.state_t = 0.0
		var f: Vector3 = pl.face_dir()
		e.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z) + f * 1.3
		e.attack_cd = 99.0
		e.ranged_cd = 99.0
		await _w(0.4)
		Hud.close_dialog()
		e.facing = atan2(-f.x * v[1], -f.z * v[1])
		e.model.rotation.y = e.facing
		var yan := f.cross(Vector3.UP)
		var info := {"dmg": 20.0, "knock": 6.0, "launch": 2.0, "kind": "heavy", "force_down": true, "melee": true, "dir": f, "hitstop": 0.0, "no_blood": true}
		var h = Combat.hit_sphere(pl, e.global_position + Vector3.UP * 1.2 - f * 0.2, 0.3, info)
		print("DUS %s isabet %d durum %s klip %s" % [v[0], h.size(), e.state, e.model.anim.current_animation])
		var t0 := Time.get_ticks_msec()
		var son := ""
		var k := 0
		var ds := [0.05, 0.2, 0.4, 0.7, 1.1, 1.45, 1.75, 2.1]
		while k < 8:
			await get_tree().process_frame
			var z := (Time.get_ticks_msec() - t0) / 1000.0
			cam.make_current()
			cam.global_position = e.global_position * Vector3(1, 0, 1) + Vector3.UP * (Game.ground_height(e.global_position.x, e.global_position.z) + 1.3) + yan * 4.6
			cam.look_at(cam.global_position - yan * 4.6 - Vector3.UP * 0.5)
			var kl: String = "%s / %s" % [e.state, e.model.anim.current_animation]
			if kl != son:
				son = kl
				var sk: Skeleton3D = e.model.skel
				var hp: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Hips")).origin
				print("DUS %s t %.2f %s kalça yerden %.2f" % [v[0], z, kl, hp.y - Game.ground_height(hp.x, hp.z)])
			if z >= ds[k]:
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				var s := im.get_height()
				im = im.get_region(Rect2i((im.get_width() - int(s * 0.9)) / 2, 0, int(s * 0.9), s))
				im.resize(300, 330)
				pafta.blit_rect(im, Rect2i(0, 0, 300, 330), Vector2i(k * 300, sira * 330))
				k += 1
		sira += 1
		await _w(0.5)
	pafta.save_jpg("res://../_tmp/tepki/%s.jpg" % OS.get_environment("ETK"), 0.9)
	get_tree().quit()
