extends Node
## Bütün görev yerlerinin yeni modelleri: kur, iki açıdan çek, katı sayısını yaz
var main: Node
func _ready() -> void:
	await get_tree().create_timer(5.0).timeout
	main = get_tree().current_scene
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	while main.loading != null or main.player == null:
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(2.0).timeout
	if Hud.dialog_open():
		Hud.close_dialog()
	Hud.visible = false
	var W = MissionWork.I()
	var p = main.player
	var i := 0
	var c := Camera3D.new()
	add_child(c)
	c.fov = 50
	Missions.active()["id"] = "dbg"
	for k in ["stall_wrecked", "bakery", "well_poisoned", "barn_robbed", "stable_burnt", "workbench", "notice", "checkpoint", "hunt_camp", "guard_post", "beacon", "repair_house", "build_lot", "class_yard", "ambush", "jail", "contraband", "depot", "fish_dock"]:
		var at: Vector3 = p.global_position + Vector3(40 + (i % 5) * 34, 0, (i / 5) * 34 - 40)
		at.y = Game.ground_height(at.x, at.z)
		i += 1
		var d: Dictionary = W.site(k, at)
		if d.is_empty() or not is_instance_valid(d.get("root")):
			print("SO %s KURULMADI" % k)
			continue
		var r: Node3D = d["root"]
		if k == "build_lot":
			for s in 4:
				W.stage_mesh(r, s, float(d["g"]))
		await get_tree().physics_frame
		print("SO %s model=%d kati=%d anahtar=%s" % [k, r.find_children("*", "MeshInstance3D", true, false).size(), r.find_children("*", "CollisionShape3D", true, false).size(), d.keys()])
		var o: Vector3 = r.global_position + (Vector3(0, 0, 0))
		var uz := 13.0 if k in ["checkpoint", "class_yard", "build_lot", "repair_house", "ambush", "fish_dock"] else 8.0
		for y in [[0.55, "a"], [-1.0, "b"]]:
			c.global_position = o + Vector3(sin(y[0]) * uz, uz * 0.45, cos(y[0]) * uz)
			c.global_position.y = maxf(c.global_position.y, Game.ground_height(c.global_position.x, c.global_position.z) + 1.0)
			c.look_at(o + Vector3.UP * 1.1)
			c.make_current()
			await get_tree().create_timer(0.2).timeout
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.resize(640, 360)
			im.save_jpg("../_tmp/gorev/yer_%02d_%s_%s.jpg" % [i, k, y[1]], 0.9)
	print("SO BITTI")
	get_tree().quit()
