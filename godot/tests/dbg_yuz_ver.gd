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
	var cm = pl.model
	var fd: Dictionary = cm._donor_part("VR_F1", "Face")
	var o := []
	for si in fd["arrs"].size():
		var a: Array = fd["arrs"][si]
		var v := []; var n := []; var u := []
		for q in a[Mesh.ARRAY_VERTEX]: v.append([snappedf(q.x, 1e-6), snappedf(q.y, 1e-6), snappedf(q.z, 1e-6)])
		for q in a[Mesh.ARRAY_NORMAL]: n.append([snappedf(q.x, 1e-4), snappedf(q.y, 1e-4), snappedf(q.z, 1e-4)])
		for q in a[Mesh.ARRAY_TEX_UV]: u.append([q.x, q.y])
		var mt = fd["mats"][si]
		print("KAN yuzey ", si, " ", mt.resource_name if mt else "", " ", v.size(), " custom ", a[Mesh.ARRAY_CUSTOM0] != null)
		o.append({"mat": mt.resource_name if mt else "", "v": v, "n": n, "u": u, "i": Array(a[Mesh.ARRAY_INDEX])})
	FileAccess.open("res://../_tmp/sakal_yuz.json", FileAccess.WRITE).store_string(JSON.stringify(o))
	print("KAN fix ", cm.head_fix, " aabb ", fd["aabb"], " sekil ", fd["mesh"].has_meta("sekil"))
	get_tree().quit()
