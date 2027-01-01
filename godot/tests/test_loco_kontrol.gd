extends Node
## Yürüme / koşu / ninja koşusu / zıplama klipleri karakterde oynuyor mu: kemik hareketi sayısı + yan görüntü
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	Menus.clear()
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var base: Vector3 = Game.TEST_BAHCE
	main.player.respawn(base + Vector3(0, 0.3, -20))
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.player.visible = false
	var cam = Camera3D.new()
	main.add_child(cam)
	cam.current = true
	Game.world.env.attach_post(cam)
	var adlar = ["a/Jog_Fwd", "walk", "run", "ninja_run", "ndash", "dodge_r"]
	var ms = []
	for i in adlar.size():
		var m = CharacterModel.new()
		main.add_child(m)
		m.setup({"gender": "m", "hair_style": "diken", "hair": Color(0.95, 0.8, 0.25), "age": "adult", "band": Color(0.15, 0.22, 0.55)})
		var p = base + Vector3(i * 2.2, 0, 0)
		p.y = Game.terrain_height(p.x, p.z)
		m.global_position = p
		m.rotation.y = PI / 2.0   # yüz +X: kamera yandan bakar
		if "/" in adlar[i]:
			m.anim.play(adlar[i])
		else:
			m.play(adlar[i], 0.0, 1.0)
		ms.append(m)
	await get_tree().create_timer(0.3).timeout
	var once = []
	for m in ms:
		var sk: Skeleton3D = m.find_child("*Skeleton*", true, false)
		once.append(sk.get_bone_pose_rotation(sk.find_bone("LeftUpperLeg")) if sk and sk.find_bone("LeftUpperLeg") >= 0 else Quaternion())
	cam.global_position = base + Vector3(5.5, 1.0, 7.5)
	cam.look_at(base + Vector3(5.5, 0.9, 0), Vector3.UP)
	for f in 4:
		await get_tree().create_timer(0.13).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("../_tmp/loco_shot/k%d.png" % f)
	for i in ms.size():
		var sk: Skeleton3D = ms[i].find_child("*Skeleton*", true, false)
		var q = sk.get_bone_pose_rotation(sk.find_bone("LeftUpperLeg")) if sk and sk.find_bone("LeftUpperLeg") >= 0 else Quaternion()
		print("LOCO ", adlar[i], " anim=", ms[i].get("current") if "current" in ms[i] else "?", " bacak_degisim=", snappedf(rad_to_deg(once[i].angle_to(q)), 0.1))
	get_tree().quit()
