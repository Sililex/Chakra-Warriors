extends Node
## Arayüz ölçeğinde ninja menüsü + Kumo panosu / kuklaları
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste01/u_%s.png" % ad)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "kumo", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	get_tree().create_timer(75.0, true).timeout.connect(func(): print("L02 SURE"); get_tree().quit())
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	var tp: Vector3 = Exams.find_point(["training"])
	main.player.global_position = tp + Vector3.UP
	await _w(7.0)
	var ku := 0
	for n in get_tree().get_nodes_in_group("fighters"):
		if n is TrainingDummy and n.global_position.distance_to(tp) < 15.0:
			ku += 1
			print("L02 kukla ", n.global_position - tp)
	print("L02 %s kumo talim kukla %d" % ["GECTI" if ku >= 3 else "KALDI", ku])
	for it in Interact.items:
		if String(it.get("kind", "")) == "mission_board" and it["pos"].distance_to(tp) < 900.0:
			print("L02 gorev masasi ", it["pos"])
		if String(it.get("kind", "")) == "bounty_board" and it["pos"].distance_to(tp) < 900.0:
			var q: Vector3 = it["pos"]
			var yakin := 1e9
			for k in Game.kumo_bl.segs:
				yakin = minf(yakin, Geometry3D.get_closest_point_to_segment(q, Game.kumo_bl.O + k[0], Game.kumo_bl.O + k[1]).distance_to(q))
			print("L02 pano ", q, " en yakin kopru ", yakin)
			var cam := Camera3D.new()
			cam.far = 5000.0
			get_tree().current_scene.add_child(cam)
			cam.global_position = q + Vector3(9, 7, 12)
			cam.look_at(q)
			cam.make_current()
			main.player.global_position = q + Vector3(2, 0.5, 2)
			await _w(2.0)
			Hud.visible = false
			await _cek("pano")
			Hud.visible = true
	var L := OS.get_environment("OLCEK").split(",")
	for o in L:
		Game.settings["ui_scale"] = float(o)
		get_tree().root.content_scale_factor = float(o)
		for t in ["inv", "jutsu", "skills", "missions", "relations", "eyes"]:
			LazyFx.g("Menus").ninja_menu(main, t)
			await _w(0.5)
			print("L02 olcek ", o, " ", t, " carpan ", get_tree().root.content_scale_factor)
			await _cek("%s_%s" % [o, t])
	LazyFx.g("Menus").clear()
	await _w(0.3)
	print("L02 %s menu kapaninca olcek %s" % ["GECTI" if is_equal_approx(get_tree().root.content_scale_factor, float(L[-1])) else "KALDI", get_tree().root.content_scale_factor])
	Game.settings["ui_scale"] = 1.0
	get_tree().quit()
