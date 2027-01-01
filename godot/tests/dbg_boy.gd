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
	# aile: eski kayitta anne baskasiyla evli
	var K = LazyFx.g("Kin")
	Game.profile["kin_fate"] = {"ev": "ikisi", "care": "", "sib": []}
	Game.profile.erase("kin_made")
	K.ensure()
	var ki: Dictionary = Game.profile["kin_ids"]
	var fs: Dictionary = Friends.all()
	var el := String(Friends._make_friend("Deneme Kisi", "", fs[ki["baba"]]["look"].duplicate(), 10, ""))
	Friends._wed(ki["anne"], el)
	Game.profile.erase("es_kur")
	K.es_kur()
	for q in [ki["anne"], ki["baba"], el]:
		print("KAN aile ", fs[q]["name"], " -> ", (fs[q]["family"] as Array).map(func(m): return [m["rel"], m["name"], m["alive"]]))
	# canavar boylari
	Hud.visible = false
	var BM = LazyFx.g("BeastModels")
	var x := 0
	for b in BM.INFO:
		if b == "raiju":
			continue
		var rg = BM.build(b, 0.0)
		main.add_child(rg)
		rg.global_position = at + Vector3(0, -4, -140)
		await _w(0.35)
		var ust := -1e9
		for m in rg.find_children("*", "MeshInstance3D", true, false):
			if m.is_visible_in_tree():
				ust = maxf(ust, (m.global_transform * m.get_aabb()).end.y)
		print("KAN boy ", b, " tablo ", BM.INFO[b]["height"], " rig ", rg.height_m, " gorunen ", snappedf(ust - rg.global_position.y, 0.1))
		if b in ["kurama", "shukaku", "jubi"]:
			cam.look_at_from_position(at + Vector3(0, 3, 20), at + Vector3(0, 30, -140))
			await _w(0.1)
			await _cek("boy_" + b)
		rg.queue_free()
	get_tree().quit()
