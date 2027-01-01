extends Node
## Bahçede (TEST_ALANI=1) evlerin içi: aileli oyuncu evi + köylü evleri. Her kişi için bastığı yerde eşyaya giriyor mu, üstten görüntü. V=köyler
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(960, 540, Image.INTERPOLATE_LANCZOS)
	im.save_jpg("D:/Naruto 3D Game/_tmp/evk/%s.jpg" % ad, 0.9)
var cam: Camera3D
func _olc(ad: String) -> void:   # bel / göğüs / baş hizasında kemik noktasında katı eşya var mı
	var I = Interiors.inst
	var sp: PhysicsDirectSpaceState3D = I.room.get_world_3d().direct_space_state
	for n in get_tree().get_nodes_in_group("talkers") + get_tree().get_nodes_in_group("villagers"):
		if not is_instance_valid(n) or n.global_position.distance_to(I.origin) > 30.0 or n.has_meta("olc"): continue
		n.set_meta("olc", 1)
		(func(): if is_instance_valid(n): n.remove_meta("olc")).call_deferred()
		var m = n.get("model")
		if m == null or m.get("skel") == null: continue
		var ic: Array = []
		for bn in ["Hips", "Chest", "Head", "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg", "LeftHand", "RightHand"]:
			var b: int = m.skel.find_bone(bn)
			if b < 0: continue
			var p: Vector3 = (m.skel.global_transform * m.skel.get_bone_global_pose(b)).origin
			var q := PhysicsPointQueryParameters3D.new()
			q.position = p; q.collision_mask = 0xFFFFFFFF
			var ex: Array[RID] = []
			if n is CollisionObject3D: ex.append(n.get_rid())
			q.exclude = ex
			for h in sp.intersect_point(q, 4):
				if not h["collider"] is CharacterBody3D: ic.append(bn)
		var o: Vector3 = n.global_position - I.origin
		var hp: int = m.skel.find_bone("Hips")
		var ky: float = ((m.skel.global_transform * m.skel.get_bone_global_pose(hp)).origin - I.origin).y
		print("SO %s %s x %.2f d %.2f y %.2f kalca %.2f %s" % [ad, n.get("display") if n.get("display") != null else n.name, o.x, -o.z, o.y, ky, "ICINDE " + str(ic) if not ic.is_empty() else "ok"])
func _cek(ad: String, W: float, D: float) -> void:
	var I = Interiors.inst
	_olc(ad)
	for q in [["a", Vector3(-W * 0.42, 2.5, 0.8), Vector3(0.4, 0.3, D * 0.6)], ["b", Vector3(W * 0.42, 2.5, D - 0.8), Vector3(-0.4, 0.3, D * 0.4)]]:
		cam.global_position = I.L(q[1].x, q[1].y, q[1].z)
		cam.look_at(I.L(q[2].x, q[2].y, q[2].z))
		cam.current = true
		await _foto(ad + "_" + q[0])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": OS.get_environment("V").split(",")[0], "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "family": true}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	WorldDay.auto = false
	cam = Camera3D.new(); add_child(cam); cam.fov = 78
	Hud.show_game_hud(false)
	for v in OS.get_environment("V").split(","):
		Game.profile["home"] = v; Game.profile["village"] = v
		for oda in OS.get_environment("ODA").split(","):
			for sd in ([11] if oda != "home" else [11, 5]):
				if Interiors.inst.inside != "": await Interiors.inst.exit(); await _w(0.4)
				main.world.env.time_of_day = 0.45
				var pp: Vector3 = Game.player.global_position
				await Interiors.inst.enter({"pos": pp, "out": pp + Vector3(0, 0, 3.0), "room": oda, "kind": "enter", "vid": v, "seed": sd})
				await _w(3.5)
				Hud.close_dialog()
				var W := 11.0 if oda == "home_player" and v in ["konoha", "suna"] else 8.0
				await _cek("%s_%s_%d" % [v, oda, sd], W, W)
				if oda == "home_player" and HomeLife.cur != null:
					HomeLife.cur._sleep()
					await _w(9.0)
					cam.global_position = Interiors.inst.L(0.2, 2.3, 5.2); cam.look_at(Interiors.inst.L(2.3, 0.2, 2.6)); cam.current = true
					await _foto(v + "_uyku")
					await _w(9.0)
					print("SO %s aile %d sofra %s" % [v, HomeLife.cur.folk.size(), HomeLife.cur._table()])
	print("SO bitti")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
