extends Node
## Hareketin ağırlığı: gerçek tuşlarla yürü / koş / ninja koşusu / dön / ters dön / dur / zıpla / takla / atıl / çömel.
## --fixed-fps 30 ile koşulur; her kare _tmp/agirlik/k_%04d.jpg (video), sayılar "AG" satırlarında.
var main: Node
var pl: Node3D
var cam: Camera3D
var n := 0
var ad := ""
var kay := {}        # klip -> [toplam basan ayak hızı, sayı]
var on := {}
var adim := 0
var sph := -1.0
var aci := 90.0
var uz := 4.6
var cz := 1.0


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(1.0).timeout
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	pl.max_chakra = 9999.0
	pl.chakra = 9999.0
	pl.yaw = 0.0
	cam = Camera3D.new()
	cam.fov = 48.0
	main.add_child(cam)
	Game.world.env.attach_post(cam)
	cam.current = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/agirlik"))
	aci = 25.0
	uz = 3.2
	await b("durus", [], 2.0)
	aci = 90.0
	uz = 4.6
	pl.walking = true
	await b("yuru", ["forward"], 1.8)
	pl.walking = false
	await b("kos", ["forward"], 1.4)
	await b("ninja", ["forward", "dash"], 1.8)
	var f0: float = pl.facing
	var t0 := n
	aci = 150.0
	uz = 5.5
	await b("sag_don", ["right", "dash"], 0.9)
	print("AG 90 derece donus: aci %.0f" % rad_to_deg(absf(wrapf(pl.facing - f0, -PI, PI))))
	var p0: Vector3 = pl.global_position
	await b("ters_don", ["left", "dash"], 1.1)
	print("AG ters donus kaymasi %.2f m hiz %.1f" % [(pl.global_position - p0).length(), Vector2(pl.velocity.x, pl.velocity.z).length()])
	p0 = pl.global_position
	await b("dur", [], 1.0)
	print("AG durma mesafesi %.2f m klip %s" % [(pl.global_position - p0).length(), pl.model.current])
	aci = 90.0
	pl._jump()
	await b("zipla", [], 1.3)
	pl._jump()
	await b("cift_a", ["forward"], 0.42)
	pl.jumps = 1
	pl.jump_ms = 0
	pl._jump()
	await b("cift_b", ["forward"], 1.3)
	aci = 60.0
	await b("ara", [], 0.8)
	pl._jump()
	await b("atil", ["forward"], 0.07, func(): pl._jump())
	await b("atil2", [], 1.0)
	for yon in ["right", "left"]:
		aci = 0.0
		pl._jump()
		await b("yan_" + yon, [yon], 0.07, func(): pl._jump())
		await b("yan2_" + yon, [], 0.75)
	aci = 90.0
	uz = 5.5
	for i in 4:
		pl._jump()
		await b("geri_%d" % i, ["back"], 0.07, func(): pl._jump())
		await b("geri2_%d" % i, [], 0.85)
	uz = 4.0
	pl.global_position += Vector3.UP * 14.0
	pl.grounded = false
	await b("yuvarlan", ["forward"], 1.9)
	pl.global_position += Vector3.UP * 14.0
	pl.grounded = false
	await b("agir_inis", [], 1.8)
	pl.lay_low = true
	aci = 60.0
	await b("comel", [], 1.2)
	aci = 90.0
	await b("comel_yuru", ["forward"], 1.6)
	pl.lay_low = false
	await b("son", [], 0.6)
	for k in kay:
		print("AG kayma %-10s ort %.2f m/sn (%d olcum)" % [k, kay[k][0] / kay[k][1], kay[k][1]])
	print("AG adim sesi %d kare %d BITTI" % [adim, n])
	get_tree().quit()


func b(a: String, tus: Array, sn: float, sonra := Callable()) -> void:
	ad = a
	for t in tus:
		_tus(t, true)
	var gor := {}
	var enk := 0.0
	var ses0 := adim
	for i in int(sn * 30.0):
		await get_tree().process_frame
		var p: Vector3 = pl.global_position
		var g := Game.terrain_height(p.x, p.z)
		var q := Vector3(p.x, lerpf(p.y, g, 0.35) + cz, p.z)
		var y := deg_to_rad(aci)
		cam.global_position = q + Vector3(sin(y), 0.12, -cos(y)) * uz
		cam.look_at(q - Vector3.UP * 0.1, Vector3.UP)
		gor[pl.model.current] = int(gor.get(pl.model.current, 0)) + 1
		enk = maxf(enk, Vector2(pl.velocity.x, pl.velocity.z).length())
		_olc()
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(960, 540, Image.INTERPOLATE_BILINEAR)
		im.save_jpg("../_tmp/agirlik/k_%04d.jpg" % n, 0.85)
		n += 1
	print("AG %-10s kare %d..%d klipler %s en hizli %.1f adim %d" % [a, n - int(sn * 30.0), n - 1, gor, enk, adim - ses0])
	for t in tus:
		_tus(t, false)
	if sonra.is_valid():
		sonra.call()


func _olc() -> void:
	var m = pl.model
	if m.footstep_cross(sph):
		adim += 1
	sph = m.anim_progress()
	var sk: Skeleton3D = m.skel
	for s in ["LeftFoot", "RightFoot"]:
		var q: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(s)).origin
		var h := q.y - pl.global_position.y
		if on.has(s) and pl.grounded and h < 0.13 and on[s].y - pl.global_position.y < 0.13 and m.current in ["idle", "walk", "walk_slow", "jog", "run", "ninja_run", "sneak", "crouch"]:
			var v := Vector2(q.x - on[s].x, q.z - on[s].z).length() * 30.0
			if not kay.has(m.current):
				kay[m.current] = [0.0, 0]
			kay[m.current][0] += v
			kay[m.current][1] += 1
		on[s] = q


## gerçek fiziksel tuş olayı (depar yalnız fiziksel tuşu kabul eder)
func _tus(t: String, bas: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = int(Keys.binds[t][0])
	e.keycode = e.physical_keycode
	e.pressed = bas
	Input.parse_input_event(e)
	if bas:
		Input.action_press(t)
	else:
		Input.action_release(t)
