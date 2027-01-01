extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	# çimensiz görüş: kişiler yüksekte bir taban üstünde
	var tb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(40, 1, 40)
	cs.shape = bx
	tb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.55, 0.52, 0.46)
	bm.material = mt
	mi.mesh = bm
	tb.add_child(mi)
	main.add_child(tb)
	tb.global_position = b0 + Vector3(0, 4.0, 0)
	at = b0 + Vector3(0, 4.52, 0)
	pl.global_position = at
	await _w(0.6)
	# 1) oyuncunun üstünde kan
	pl.max_hp = 1000.0
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	main.add_child(e)
	e.set_physics_process(false)
	e.global_position = at + Vector3(0, 0, -1.6)
	e.rotation.y = PI
	cam.look_at_from_position(at + Vector3(0.9, 1.3, -1.9), at + Vector3(0, 0.95, 0))
	FX.kan().hazirla()
	Hud.visible = true
	e.hp_bar.visible = true
	Missions.has_marker = true
	Missions.target_marker = at + Vector3(0, 0, -60)
	cam.look_at_from_position(at + Vector3(2, 2.2, 4), at + Vector3(0, 1.2, -3))
	var v := Villager.new()
	main.add_child(v)
	v.global_position = at + Vector3(1.6, 0, -2.5)
	v.say("Bugün hava ne güzel!", 30.0)
	Hud.dialog("Deneme", "Merhaba, nasılsın?", [["Tamam", func(): pass]])
	await _w(0.5)
	await _cek("f11_once")
	var ev := InputEventAction.new()
	ev.action = "hide_ui"
	ev.pressed = true
	Input.parse_input_event(ev)
	await _w(0.4)
	Combat.popup_text(at + Vector3(0, 2, -2), "YAZI")
	await _w(0.2)
	await _cek("f11_gizli")
	Hud.close_dialog()
	await _w(0.3)
	await _cek("f11_gizli2")
	print("KAN isik sutunu ", Hud.beam != null and Hud.beam.visible and Hud.beam.layers != 0, " balon ", v.bubble.layers, " gorunur ", v.bubble.visible)
	print("KAN gizli: arayuz ", Hud.game_hud.visibility_layer, " pencere acik ", Hud.dialog_open(), " can bari katman ", e.hp_bar.layers, " isim ", e.nameplate.layers)
	Input.parse_input_event(ev.duplicate())
	await _w(0.4)
	await _cek("f11_geri")
	print("KAN geri: arayuz ", Hud.game_hud.visibility_layer, " can bari katman ", e.hp_bar.layers)
	get_tree().quit()
