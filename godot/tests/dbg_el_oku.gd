extends Node
## Sahne pozunda okunan el yeri ile elin gerçek yeri aynı mı (kemik okuması / kemiğe bağlı düğüm)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var pl = main.player
	var MW = LazyFx.g("MissionWork").I()
	var v := Villager.new()
	v.set_meta("gecici", true)
	get_tree().current_scene.add_child(v)
	v.global_position = pl.global_position - Vector3(sin(pl.facing), 0, cos(pl.facing)) * 2.0
	v.stay = true
	v.set_physics_process(false)
	await _w(1.5)
	var ba := BoneAttachment3D.new()
	ba.bone_name = "LeftHand"
	v.model.skel.add_child(ba)
	print("EL islem ", v.model.skel.modifier_callback_mode_process, " grup ", v.model.process_thread_group)
	MW._pose(v, "eat", {"anim": "idle", "sit": "seiza"})
	for i in 6:
		await _w(0.4)
		print("EL kemik ", MW._hand(v, "Left") - v.global_position, " bagli ", ba.global_position - v.global_position, " kase ", MW.st[v]["props"]["bowl"].global_position - v.global_position if MW.st[v].has("props") else "yok")
	var cam := Camera3D.new()
	add_child(cam)
	cam.global_position = v.global_position + MW._fd(v) * 1.7 + Vector3(0.5, 1.0, 0)
	cam.look_at(v.global_position + Vector3.UP * 0.7)
	cam.current = true
	MW.board_pos = v.global_position + MW._fd(v) * 0.5 + Vector3.UP * 0.85
	MW.pot_pos = MW.board_pos
	for k in [["eat", {"anim": "idle", "sit": "seiza"}], ["tea", {"anim": "idle", "sit": "seiza", "table": v.global_position + MW._fd(v) * 0.4 + Vector3.UP * 0.4}], ["chop", {}], ["stir", {}], ["sweep", {}], ["eat", {"anim": "idle", "sit": "agura"}]]:
		MW._clear_pose(v)
		MW._pose(v, k[0], k[1])
		for j in 2:
			await _w(1.0)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.resize(1600, 900)
			im.save_jpg("res://../_tmp/senlik/o_el_%s%d%s.jpg" % [k[0], j, k[1].get("sit", "")], 0.9)
	get_tree().quit()
