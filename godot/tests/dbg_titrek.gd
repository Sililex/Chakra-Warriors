extends Node
## Yaprak gölgesi titremesi ölçümü. : 14 usta ini, kale, mağara ağzı, sözleşme diyarları. L=ad,ad (boş: hepsi). ODA=köy:oda,köy:oda → oda içleri
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	var kv := Game.village("konoha")
	var yer := {"orman": Vector2(float(kv["x"]) + float(kv["r"]) + 250.0, float(kv["y"])), "koy": Vector2(float(kv["x"]) + 60.0, float(kv["y"]) - 100.0), "uzak": Vector2(-6480.0 + 750.0, 12700.0)}
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	for ad in yer:
		var m: Vector2 = yer[ad]
		var p := Vector3(m.x, 0, -m.y)
		p.y = Game.terrain_height(p.x, p.z)
		pl.global_position = p + Vector3(0, 1, 0)
		cam.global_position = p + Vector3(0, 5, 0)
		cam.look_at(p + Vector3(-10, 6, -40))
		cam.make_current()
		await _w(30.0)
		for d in ["once", "gunes_sabit", "golgesiz", "cizgisiz"]:
			var env = Game.world.env
			env.set_process(d != "gunes_sabit")
			if OS.get_environment("SON") == "":
				_golge(d != "golgesiz")
			elif d == "golgesiz":
				continue
			if env.post:
				env.post.visible = d != "cizgisiz"
			await _w(1.5)
			for k in 14:
				for q in 6:
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("res://../_tmp/vadi/tit_%s_%s_%02d.jpg" % [ad, d, k], 0.95)
	print("VADI bitti")
	get_tree().quit()

func _golge(al: bool) -> void:
	var n := 0
	for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var me: Mesh = null
		if g is MultiMeshInstance3D and g.multimesh:
			me = g.multimesh.mesh
		elif g is MeshInstance3D:
			me = g.mesh
		if me == null:
			continue
		for i in me.get_surface_count():
			var mt = me.surface_get_material(i)
			if mt is BaseMaterial3D and mt.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
				mt.disable_receive_shadows = not al
				n += 1
	print("GOLGE ", al, " ", n)
