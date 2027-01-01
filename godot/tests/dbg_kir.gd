extends Node
## Yeni Konoha seti: görüntü + FPS, sonra yıkım. K2V: virgüllü görünüm dizini; K2R=1: yıkım da
var main: Node
var cam: Camera3D


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


var say := {}


func _git(tag: String, p: Vector3, r: float, aci: float) -> void:
	var yd := p + Vector3(sin(aci), 0.0, cos(aci)) * r
	main.player.global_position = Vector3(yd.x, Game.terrain_height(yd.x, yd.z) + 0.5, yd.z)
	cam.global_position = Vector3(yd.x, maxf(Game.terrain_height(yd.x, yd.z), p.y) + r * 0.42 + 1.0, yd.z)
	cam.look_at(p + Vector3(0, 2.5, 0))
	cam.make_current()
	await _w(9.0)
	p.y = Game.terrain_height(p.x, p.z)
	cam.global_position.y = maxf(Game.terrain_height(yd.x, yd.z), p.y) + r * 0.42 + 1.0
	cam.look_at(p + Vector3(0, 2.5, 0))
	await _w(1.0)
	print("KIR %s FPS %.0f çizim %d" % [tag, Engine.get_frames_per_second(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/k_%s.png" % tag)
	for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var me: Mesh = g.mesh if g is MeshInstance3D else (g.multimesh.mesh if g is MultiMeshInstance3D and g.multimesh else null)
		if me == null or not g.is_visible_in_tree():
			continue
		var c: Vector3 = g.global_transform * g.get_aabb().get_center()
		if Vector2(c.x - p.x, c.z - p.z).length() > 60.0:
			continue
		var bl := "assets/" in me.resource_path or me.has_meta("bl_far")
		var t: Node = g
		var yol := ""
		var sc := ""
		while t != null and t != get_tree().root:
			bl = bl or t.scene_file_path.contains("assets/")
			if sc == "" and t.get_script():
				sc = String(t.get_script().resource_path).get_file()
			yol = String(t.name).substr(0, 12) + "/" + yol
			t = t.get_parent()
		if bl or sc in ["character_model.gd", "villager.gd", "enemy.gd", "player.gd", "cat.gd", "terrain.gd", "grass.gd", "road_map.gd"]:
			continue
		var k := sc + " | " + yol.substr(0, 90)
		if not say.has(k):
			say[k] = [tag, (g.get_aabb().size * g.global_transform.basis.get_scale()).snapped(Vector3.ONE * 0.1)]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	var t0 := Time.get_ticks_msec()
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	print("K2 yükleme sn ", (Time.get_ticks_msec() - t0) / 1000.0)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Hud.visible = false
	main.player.set_physics_process(false)
	main.player.visible = false
	if Game.world and Game.world.env:
		Game.world.env.time_of_day = 0.42
	cam = Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	var bas := Game.village("konoha")
	var kt := {}
	var ist := OS.get_environment("KIR")
	for t in ["hamlet", "inn", "camp", "ruin", "shrine", "onsen", "dock", "checkpoint", "tower", "monument"]:
		var en := 1e12
		for p in Game.pois:
			var d := Vector2(float(p["x"]) - float(bas["x"]), float(p["y"]) - float(bas["y"])).length()
			if p["t"] == t and d < en:
				en = d
				kt[t] = [Vector3(float(p["x"]), 0.0, -float(p["y"])), 30.0, deg_to_rad(float(p.get("yaw", 0.0))) + 0.5]
	var R = load("res://scripts/world/roadside.gd")
	R.init()
	for rk in R.slots_by_region:
		for s in R.slots_by_region[rk]:
			var t := "y_" + String(s["t"])
			var d := Vector2(float(s["x"]) - float(bas["x"]), float(s["y"]) - float(bas["y"])).length()
			if d > 1300.0 and (not kt.has(t) or d < float(kt[t][3])):
				kt[t] = [Vector3(float(s["x"]), 0.0, -float(s["y"])), 46.0 if s["t"] in ["farm", "giant_tree", "bridge", "deck", "cave"] else 17.0, deg_to_rad(float(s.get("yaw", 0.0))) + 0.5, d]
	for t in kt:
		if ist != "" and not t in ist.split(","):
			continue
		await _git(t, kt[t][0], kt[t][1], kt[t][2])
	for k in say:
		print("KODYAPIMI ", k, " ", say[k])
	print("KIR bitti")
	get_tree().quit()
