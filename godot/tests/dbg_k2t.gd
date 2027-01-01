extends Node
## Yeni Konoha seti: görüntü + FPS, sonra yıkım. K2V: virgüllü görünüm dizini; K2R=1: yıkım da
var main: Node
var cam: Camera3D


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(tag: String, a: Vector3, b: Vector3) -> void:
	var KB = Game.konoha_bl
	main.player.global_position = KB.O + Vector3(a.x, KB.h(a.x, a.z) + 0.5, a.z)
	cam.global_position = KB.O + a
	cam.look_at(KB.O + b)
	cam.make_current()
	await _w(2.5)
	var f := 0.0
	var mn := 999.0
	for k in 6:
		await _w(0.4)
		f += Engine.get_frames_per_second()
		mn = minf(mn, Engine.get_frames_per_second())
	print("K2 %s FPS %.0f (en az %.0f) nesne %d çizim %d üçgen %.1fM vram %d MB" % [tag, f / 6.0, mn, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_%s.png" % tag)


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
	var KB = Game.konoha_bl
	var say := {}
	var orn := {}
	for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var me: Mesh = null
		if g is MeshInstance3D:
			me = g.mesh
		elif g is MultiMeshInstance3D and g.multimesh:
			me = g.multimesh.mesh
		if me == null or not g.is_inside_tree():
			continue
		var p: Vector3 = g.global_transform * g.get_aabb().get_center() - KB.O
		if absf(p.x) > 1100 or absf(p.z) > 1100 or p.y > 400 or p.y < -60:
			continue
		var bl := "world_bl" in me.resource_path or "assets/" in me.resource_path
		var t: Node = g
		var chain := []
		var script := ""
		while t != null and t != get_tree().root:
			if t.has_meta("kb_nm"):
				bl = true
			if t.scene_file_path.contains("assets/"):
				bl = true
			if script == "" and t.get_script():
				script = String(t.get_script().resource_path).get_file()
			var nn := String(t.name)
			var tmz := ""
			for ch in nn:
				if not ch.is_valid_int() and ch != "@":
					tmz += ch
			chain.append(tmz)
			t = t.get_parent()
		if script in ["character_model.gd", "villager.gd", "enemy.gd", "player.gd", "cat.gd"]:
			continue
		chain.reverse()
		var k := "%s | %s | %s | %s" % ["BL" if bl else "KOD", script, "/".join(chain.slice(1, 5)), me.resource_name if bl else me.get_class()]
		var cnt: int = g.multimesh.instance_count if g is MultiMeshInstance3D else 1
		say[k] = int(say.get(k, 0)) + cnt
		orn[k] = [p.round(), (g.get_aabb().size * g.global_transform.basis.get_scale()).round()]
	var ks := say.keys().filter(func(a): return a.begins_with("KOD"))
	ks.sort_custom(func(a, b): return say[a] > say[b])
	print("TARA kod yapımı tür ", ks.size())
	for k in ks.slice(0, 120):
		print("TARA ", say[k], " ", k, " örnek ", orn[k])
	print("TARA bitti")
	get_tree().quit()
