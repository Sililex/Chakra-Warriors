extends Node
## Katon yapan hareketi ölçümü: düz zeminde kalça / ayak / baş yükseklikleri, klibin kendisiyle yan yana
var main
var pl
var _son := {}
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var en := Vector3.ZERO
	var eb := 1e9
	for oz in [500.0, 700.0, 900.0, 1100.0, 1400.0]:   # açık alanların en düzü
		var q: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, oz), 80.0)
		for i in 60:
			var a := q + Vector3(randf_range(-12, 12), 0, randf_range(-12, 12))
			a.y = Game.ground_height(a.x, a.z)
			var s := 0.0
			for k in 8:
				s = maxf(s, absf(Game.ground_height(a.x + sin(k * 0.785) * 3.0, a.z + cos(k * 0.785) * 3.0) - a.y))
			if s < eb:
				eb = s
				en = a
	print("KP yer ", en, " egim ", eb)
	pl.respawn(en + Vector3.UP * 0.3)
	await _w(4.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	pl.max_chakra = 99999.0
	pl.chakra = 99999.0
	var cam := Camera3D.new()
	main.add_child(cam)
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var sk: Skeleton3D = null
	for n in pl.find_children("*", "Skeleton3D", true, false):
		if n.is_visible_in_tree() and (sk == null or n.get_bone_count() > sk.get_bone_count()):
			sk = n
	sk.skeleton_updated.connect(func():   # poz katmanları uygulandıktan sonraki gerçek hâl
		for b in ["Hips", "Head", "LeftFoot", "RightFoot", "LeftHand", "RightHand"]:
			_son[b] = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b))).origin - pl.global_position)
	for id in OS.get_environment("ID").split(","):
		pl.respawn(en + Vector3.UP * 0.3)
		pl.facing = 0.0
		pl.yaw = 0.0
		await _w(1.0)
		cam.current = true
		_yaz(id, -1.0, sk)
		var ca = CastAnim.play(pl, id)
		ca._track = false
		var an := [ca.seal_end * 0.5, ca.seal_end + (ca.release_t - ca.seal_end) * 0.5, ca.release_t - 0.05, ca.release_t + 0.15, ca.release_t + 0.4]
		var t := 0.0
		for i in an.size():
			while t < float(an[i]):
				await get_tree().process_frame
				t += get_process_delta_time()
			var c: Vector3 = pl.global_position + Vector3.UP * 0.9
			cam.global_position = c + Vector3(2.4, 0.4, -1.6)
			cam.look_at(c)
			await RenderingServer.frame_post_draw
			_yaz(id, t, sk)
			get_viewport().get_texture().get_image().save_jpg("../_tmp/katon/poz_%s_%d.jpg" % [id, i])
		await _w(1.5)
	print("KP bitti")
	get_tree().quit()
func _yaz(id: String, t: float, sk: Skeleton3D) -> void:
	var y0: float = pl.global_position.y
	var s := "KP %s t=%.2f yerden=%.2f basiyor=%s hiz=%.2f" % [id, t, y0 - Game.ground_height(pl.global_position.x, pl.global_position.z), str(pl.is_on_floor()), pl.velocity.length()]
	for b in _son:
		s += " %s=(%.2f %.2f %.2f)" % [b, _son[b].x, _son[b].y, _son[b].z]
	var a = pl.get_node_or_null("CastAnim")
	print(s, " iskelet_y=%.2f" % (sk.global_position.y - y0), " poz=", (str(a._blp.get("bl", "")) + " " + str(a._blp.get("f", ""))) if a else "-", " modlar=", sk.get_child_count())
