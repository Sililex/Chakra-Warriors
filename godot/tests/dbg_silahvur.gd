extends Node
## Silahla vuruş anındaki tutuş: WPN listesindeki her silahla gerçek kombo; her adımın vuruş karesi + el-sap uzaklıkları. Pafta -> _tmp/silah/<ETK>.jpg
var main: Node
var e: Enemy
var _egim := 0.0
var _f := Vector3.FORWARD
var enk_r := 0.0
var enk_l := 0.0
var iki := false
var say_n := 0
var say_k := 0
var _sk: Skeleton3D
## İskelet düzelticileri bittikten sonra: el kemiği ile silah ekseni arasındaki uzaklık (silah, tutucunun el kemiğine göre yerinden kurulur)
func _olc(pl) -> void:
	if pl.combat.action != "attack":
		return
	for w in pl.model.weapons:
		if w["side"] != "Right" or not pl.model.n_in_hand(w):
			continue
		var n: Node3D = w["node"]
		var h: Node3D = w["hand"]
		var rb: Transform3D = _sk.get_bone_global_pose(_sk.find_bone("RightHand"))
		var nx: Transform3D = rb * h.transform * n.transform
		var ax: Vector3 = nx.basis.z.normalized()
		var r: Vector3 = rb.origin - nx.origin
		enk_r = maxf(enk_r, (r - ax * r.dot(ax)).length())
		if pl.model.rig.two_hand_w > 0.95:
			iki = true
			r = _sk.get_bone_global_pose(_sk.find_bone("LeftHand")).origin - nx.origin
			var ol: float = (r - ax * r.dot(ax)).length()
			enk_l = maxf(enk_l, ol)
			say_n += 1
			if ol > 0.1:
				say_k += 1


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
	var cam := Camera3D.new()
	cam.fov = 38.0
	add_child(cam)
	cam.make_current()
	pl.set_physics_process(true)
	var ids := Array(OS.get_environment("WPN").split(",", false))
	var cw := 250
	var ch := 280
	var pafta := Image.create(8 * cw, ((ids.size() + 1) / 2) * ch, false, Image.FORMAT_RGB8)
	var C = pl.combat
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	e.set_physics_process(false)
	for si in ids.size():
		var wid := String(ids[si]).split(":")[0]
		WeaponRig.KAYMA = float(String(ids[si]).split(":")[1]) if ":" in String(ids[si]) else 0.5
		say_n = 0
		say_k = 0
		C.action = ""
		Gear.grant(Game.profile, wid, "sag")
		Gear.apply_look(Game.profile)
		pl.rebuild_model()
		await _w(0.7)
		Hud.close_dialog()
		Game.profile["weapon_drawn"] = true
		pl.model.set_drawn(true, false)
		C.combo_reset = 0.0
		C.branch = ""
		e.state = "idle"
		e.stun_meter = 0.0
		e.velocity = Vector3.ZERO
		e.hp = e.max_hp
		pl.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z)
		pl.velocity = Vector3.ZERO
		pl.facing = 0.0
		pl.model.rotation.y = 0.0
		var f: Vector3 = pl.face_dir()
		e.global_position = pl.global_position + f * 1.7
		C.lock_target = e
		await _w(0.5)
		var t0 := Time.get_ticks_msec()
		var son := -1
		var kare := 0
		enk_r = 0.0
		enk_l = 0.0
		iki = false
		C.attack()
		while (Time.get_ticks_msec() - t0) < 3200 and kare < 4:
			await get_tree().process_frame
			pl.hp = pl.max_hp
			e.attack_cd = 99.0
			e.ranged_cd = 99.0
			if C.action in ["", "attack"]:
				C.attack()
			if C.action != "attack":
				continue
			var cc: Dictionary = C._combo(C.step)
			if pl.model.skel != _sk:
				_sk = pl.model.skel
				_sk.skeleton_updated.connect(_olc.bind(pl))
			if C.step == son or C.t < float(cc["hit"]) - 0.015:
				continue
			son = C.step
			var yan := f.cross(Vector3.UP)
			var or2: Vector3 = (pl.global_position + e.global_position) * 0.5
			cam.make_current()
			cam.global_position = or2 + yan * 5.0 - f * 0.6 + Vector3.UP * 1.4
			cam.look_at(or2 + Vector3.UP * 1.05)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var s := im.get_height()
			im = im.get_region(Rect2i((im.get_width() - int(s * 0.9)) / 2, 0, int(s * 0.9), s))
			im.resize(cw, ch)
			pafta.blit_rect(im, Rect2i(0, 0, cw, ch), Vector2i(((si % 2) * 4 + kare) * cw, (si / 2) * ch))
			kare += 1
		print("VUR %d %s kare %d sag_el %.2f iki_el %s sol_el %.2f kopuk_kare %d/%d kayma %.1f sn %.1f" % [si, wid, kare, enk_r, iki, enk_l, say_k, say_n, WeaponRig.KAYMA, Time.get_ticks_msec() / 1000.0])
		pafta.save_jpg("res://../_tmp/silah/%s.jpg" % OS.get_environment("ETK"), 0.9)
	print("VUR BITTI")
	get_tree().quit()
