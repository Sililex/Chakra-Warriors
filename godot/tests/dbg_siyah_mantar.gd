extends Node
## Çimen Ülkesi: siyah görünen dev mantar (Discord Rufas 2026-12-31). Her yönden görüntü + malzeme dökümü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "kusa", "element": "katon", "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "hair_style": "diken", "age": "adult", "hair": Color(0.15, 0.13, 0.15), "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	await _w(6.0)
	for i in 30:
		if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.2)
	Interiors.inst.abort()
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var P = load("res://scripts/world/parsel.gd")
	var id: int = P.info["ad"].find("kusa2:ks_mantar")
	if id < 0:
		for q in P.info["ad"].size():
			if "ks_mantar" in String(P.info["ad"][q]): id = q
	var yer: Array = []
	for i in P.info["kare"].size():
		var b: Dictionary = P.info["kare"][i]
		if String(b["ulke"]) != "grass": continue
		var e: PackedFloat32Array = P.veri(i)["e"]
		for k in e.size() / 7:
			if int(e[k * 7]) == id: yer.append(Vector3(e[k * 7 + 1], e[k * 7 + 2], e[k * 7 + 3]))
		if yer.size() > 60: break
	print("SO ks_mantar id=%d yer=%d" % [id, yer.size()])
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.far = 6000.0
	cam.make_current()
	var saatler := [0.42, 0.42, 0.3]
	for t in mini(3, yer.size()):
		var y: Vector3 = yer[t * (yer.size() / 3)]
		y.y = Game.ground_height(y.x, y.z)
		main.world.env.time_of_day = saatler[t]
		main.player.respawn(y + Vector3(34, 1, 0))
		await _w(9.0)
		y.y = Game.ground_height(y.x, y.z)
		for a in 2:
			var r := Vector3(cos(a * PI + 0.6), 0, sin(a * PI + 0.6)) * 46.0
			cam.global_position = Vector3(y.x + r.x, Game.ground_height(y.x + r.x, y.z + r.z) + 5.0, y.z + r.z)
			cam.look_at(y + Vector3(0, 11, 0))
			await _w(1.0)
			get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/sm_%d_%d.png" % [t, a])
		if t == 0:
			for mi in main.world.find_children("*", "MultiMeshInstance3D", true, false):
				var me: Mesh = mi.multimesh.mesh if mi.multimesh else null
				if me == null or mi.global_position.distance_to(y) > 260.0: continue
				var m: Material = mi.material_override if mi.material_override else me.surface_get_material(0)
				if m and m.resource_name == "KS_tek" or "ks_" in me.resource_path:
					print("SO mm %s n=%d mat=%s dizi=%s ozel=%s renk=%s" % [me.resource_path.right(60), mi.multimesh.instance_count, m, m.get_shader_parameter("dizi") if m is ShaderMaterial else null, mi.multimesh.use_custom_data, me.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR])
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
