extends Node
## Kil yaratık bakış testi (Deidara modelleri): test bahçesinde modeli havaya koyar, birkaç açıdan çeker.
## C2=1: C2 ejder (kil/c2_ejder.gd), FUZE=1 küçük ejder; MODEL=res://...glb düz model. KLIP=fly  OLC=0.6  ACI=az:el:uzak,...
## STD=1: kil boyası yerine düz malzeme (karşılaştırma). SHOT=klasör.
var main: Node


func _e(k: String, v: String) -> String:
	return OS.get_environment(k) if OS.get_environment(k) != "" else v


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = float(_e("SAAT", "0.42"))
	var at: Vector3 = Game.TEST_BAHCE if Game.test_alani() else pl.global_position
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var n: Node3D
	if _e("C2", "") != "" or _e("FUZE", "") != "":
		n = load("res://scripts/combat/fx/kil/c2_ejder.gd").yap(float(_e("OLC", "0.6")), _e("KLIP", "fly"), _e("FUZE", "") != "")
	else:
		n = (load(_e("MODEL", "res://assets/chars/kil/kil_mayin/kil_mayin.glb")) as PackedScene).instantiate()
		n.scale = Vector3.ONE * float(_e("OLC", "1.0"))
		var ap = n.find_children("*", "AnimationPlayer", true, false)
		if not ap.is_empty() and (ap[0] as AnimationPlayer).has_animation(_e("KLIP", "fly")):
			(ap[0] as AnimationPlayer).get_animation(_e("KLIP", "fly")).loop_mode = Animation.LOOP_LINEAR
			(ap[0] as AnimationPlayer).play(_e("KLIP", "fly"))
	get_tree().current_scene.add_child(n)
	var c := at + Vector3(0, float(_e("YUK", "6.0")), -12.0)
	n.global_position = c
	n.rotation.y = float(_e("YON", "0.0"))
	if _e("STD", "") != "":
		var sm := StandardMaterial3D.new()
		sm.albedo_color = Color(0.95, 0.95, 0.95)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			for i in (mi as MeshInstance3D).mesh.get_surface_count():
				(mi as MeshInstance3D).set_surface_override_material(i, sm)
	var cam := Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	cam.current = true
	await get_tree().create_timer(float(_e("BEK", "0.5"))).timeout
	var bak := c + Vector3(0, float(_e("BAKY", "0.0")), 0)
	var i := 0
	for a in _e("ACI", "90:10:16,30:15:16,150:20:18,0:5:14,-60:-25:15").split(","):
		var q := a.split(":")
		var az := deg_to_rad(float(q[0]))
		var el := deg_to_rad(float(q[1]))
		cam.global_position = bak + Vector3(sin(az) * cos(el), sin(el), -cos(az) * cos(el)) * float(q[2])
		cam.look_at(bak, Vector3.UP)
		for k in int(_e("KARE", "1")):
			await get_tree().create_timer(float(_e("ARA", "0.25"))).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/bak_%02d_%d.jpg" % [_e("SHOT", "user://"), i, k], 0.88)
		i += 1
	print("KILBAK bitti")
	get_tree().quit()
