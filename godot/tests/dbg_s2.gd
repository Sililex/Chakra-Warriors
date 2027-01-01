extends Node
## Yeni Sunagakure seti: görüntü + FPS, kapılar, köprü / tel, oyuncu evi, yıkım. S2V: görünümler; S2D=1 kapı listesi; S2I=1 ev içi; S2R=1 yıkım; S2T=1 köprü/tel
var main: Node
var cam: Camera3D
var C := Vector3.ZERO
var OUT := "res://../_tmp/suna2/%s_%s.png"
var PRE := "s"


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func gy(x: float, z: float) -> float:
	return Game.terrain_height(C.x + x, C.z + z)


func _save(tag: String) -> void:
	get_viewport().get_texture().get_image().save_png(OUT % [PRE, tag])


## a, b: köy merkezine göre x, yerden yükseklik, z
func _shot(tag: String, a: Vector3, b: Vector3) -> void:
	main.player.global_position = C + Vector3(a.x, 0, a.z) + Vector3.UP * (gy(a.x, a.z) - C.y + 0.5)
	cam.global_position = Vector3(C.x + a.x, gy(a.x, a.z) + a.y, C.z + a.z)
	cam.look_at(Vector3(C.x + b.x, gy(b.x, b.z) + b.y, C.z + b.z))
	cam.make_current()
	await _w(3.0)
	var f := 0.0
	var mn := 999.0
	for k in 6:
		await _w(0.4)
		f += Engine.get_frames_per_second()
		mn = minf(mn, Engine.get_frames_per_second())
	print("S2 %s FPS %.0f (en az %.0f) nesne %d çizim %d üçgen %.1fM vram %d MB" % [tag, f / 6.0, mn, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
	_save(tag)


func _ready() -> void:
	if OS.get_environment("S2PRE") != "":
		PRE = OS.get_environment("S2PRE")
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "fuuton", "village": "suna", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	var t0 := Time.get_ticks_msec()
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	print("S2 yükleme sn ", (Time.get_ticks_msec() - t0) / 1000.0)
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
	cam.far = 5000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	for v in Game.world_info["villages"]:
		if String(v["id"]) == "suna":
			C = Vector3(float(v["x"]), 0.0, -float(v["y"]))
			print("S2 köy ", v)
	C.y = Game.terrain_height(C.x, C.z)
	var hp: Vector3 = main.player.global_position
	print("S2 oyuncu başlangıç (köye göre) ", hp - C)
	main.player.global_position = C + Vector3(0, 60, 120)
	await _w(12.0)
	while Game.world.get("building") == true:
		await _w(1.0)
	var SBk = load("res://scripts/world/suna_bl.gd")
	for i in 90:
		if SBk.son != null or not SBk.var_mi():
			break
		await _w(1.0)
	await _w(4.0 if SBk.var_mi() else 45.0)
	if OS.get_environment("S2D") != "":
		for it in Interact.items:
			var p: Vector3 = it["pos"]
			if Vector2(p.x - C.x, p.z - C.z).length() < 1500.0:
				print("S2K %s|%s|%s|%.1f,%.1f,%.1f|yer %.1f|out %s" % [it.get("kind", ""), it.get("room", ""), String(it.get("text", it.get("label", ""))).left(40), p.x - C.x, p.y - C.y, p.z - C.z, Game.terrain_height(p.x, p.z) - C.y, (it["out"] - C) if it.has("out") and it["out"] is Vector3 else "-"])
	await _extra()
	var V := {"genis": [Vector3(-150, 48, 330), Vector3(0, 30, 0)], "cadde": [Vector3(30, 8, 230), Vector3(0, 12, 0)], "sokak": [Vector3(-2, 3, 92), Vector3(40, 5, 190)], "cati": [Vector3(220, 32, -120), Vector3(0, 18, -20)], "kus": [Vector3(0, 260, 620), Vector3(0, 0, -50)], "meydan": [Vector3(6, 3, 40), Vector3(0, 14, -70)], "carsi": [Vector3(3, 2.2, 150), Vector3(-1, 3, 60)]}
	var want := OS.get_environment("S2V")
	for k in V:
		if want == "" or k in want.split(","):
			await _shot(k, V[k][0], V[k][1])
	if OS.get_environment("S2TARA") != "":
		_tara()
	if OS.get_environment("S2G") != "":
		Game.world.env.time_of_day = 0.9
		await _w(4.0)
		await _shot("gece", Vector3(3, 3.2, 150), Vector3(-1, 5, 60))
		await _shot("gece_cati", Vector3(220, 32, -120), Vector3(0, 18, -20))
		Game.world.env.time_of_day = 0.42
		await _w(3.0)
	await _son()
	print("S2 bitti")
	get_tree().quit()


func _extra() -> void:
	if OS.get_environment("S2D") == "":
		return
	var VL = load("res://scripts/world/village_life.gd")
	var CI = load("res://scripts/world/city_infill.gd")
	for st in VL.sites.get("suna", []):
		print("S2SITE ", st.get("type", "") if st is Dictionary else st, " ", (st["pos"] - C) if st is Dictionary and st.has("pos") else "-", " ", (st as Dictionary).keys() if st is Dictionary else "")
	print("S2DOOR ", VL.doors.get("suna", []).size(), " lots ", CI.lots_by.get("suna", []).size(), " ", CI.lots_by.get("suna", []).slice(0, 4))
	for n in get_tree().root.find_children("*", "", true, false):
		if n is Node3D and n.get_script() != null and Vector2(n.global_position.x - C.x, n.global_position.z - C.z).length() < 1300.0 and not (n is GeometryInstance3D):
			print("S2N ", n.get_script().resource_path.get_file(), " ", n.name, " ", (n.global_position - C).round())


func _son() -> void:
	var SB = load("res://scripts/world/suna_bl.gd").son
	if SB == null:
		return
	var dun := func(v: Vector3) -> Vector3:
		return Vector3(C.x + v.x, v.y, C.z + v.z)
	if OS.get_environment("S2W") != "":   # yapı başına yakın kare: akademi, talim, arena, gözcü, ev
		for e in SB.binalar:
			var nm: String = e["nm"]
			if nm in ["s2_akademi", "s2_talim", "s2_arena", "s2_ev_oyuncu", "s2_hastane", "s2_silahci", "s2_kukla", "s2_gozcu", "s2_kazekage"] and not has_meta(nm):
				set_meta(nm, 1)
				var o2 = SB.O2
				var k: float = maxf(9.0, float(o2.FP[nm][1]) * 1.1)
				var a: Vector3 = e["xf"] * Vector3(k * 0.55, 0, float(o2.FP[nm][3]) + k * 1.25)
				var b: Vector3 = (e["xf"] as Transform3D).origin
				await _shot("b_" + nm, Vector3(a.x, 9.0 if k < 30 else 34.0, a.z), Vector3(b.x, 3.5 if nm != "s2_gozcu" else 18.0, b.z))
	if OS.get_environment("S2T") != "":
		await _yuru(SB, dun)
		await _vur(SB)
	if OS.get_environment("S2I") != "":
		await _ic()
	if OS.get_environment("S2R") != "":
		await _yik(SB)


func _birak(p: Vector3, sn := 1.6) -> void:
	main.player.global_position = p
	main.player.velocity = Vector3.ZERO
	main.player.set_physics_process(true)
	main.player.visible = true
	await _w(sn)


func _yuru(SB, dun: Callable) -> void:
	var say := {"s2_kopru": [0, 0], "s2_tel": [0, 0], "halka": [0, 0]}
	for mmi in SB.root.find_children("S2Y_s2_*", "MultiMeshInstance3D", true, false):
		var nm := "s2_kopru" if "S2Y_s2_kopru_" in String(mmi.name) and not "ayak" in String(mmi.name) else "s2_tel" if "S2Y_s2_tel_" in String(mmi.name) else ""
		if nm == "" or say[nm][0] >= 8:
			continue
		var i: int = mini(1, mmi.multimesh.instance_count - 1)
		var xf: Transform3D = mmi.global_transform * mmi.multimesh.get_instance_transform(i)
		var p := xf.origin
		if nm == "s2_tel":
			p = xf * Vector3(0.5, 0, 0) - Vector3(0, mmi.multimesh.get_instance_custom_data(i).r, 0)
		await _birak(p + Vector3.UP * 1.2)
		var dy: float = main.player.global_position.y - p.y
		say[nm][0] += 1
		say[nm][1] += int(absf(dy) < 0.5 and main.player.is_on_floor())
		if absf(dy) >= 0.5:
			print("S2T düştü %s %s fark %.2f" % [nm, (p - C).round(), dy])
		if say[nm][0] == 1:
			cam.global_position = p + xf.basis.x.normalized() * 6.0 + xf.basis.z.normalized() * 4.5 + Vector3.UP * 2.6
			cam.look_at(p + Vector3.UP)
			cam.make_current()
			await _w(0.6)
			_save("dur_" + nm)
	for e in SB.binalar:
		if SB.O2.KOPRU.has(e["nm"]) and say["halka"][0] < 8:
			var h: Array = SB._hub(e)
			var q := Vector3(C.x + h[0].x + 0.71 * (h[1] - 0.7), h[2], C.z + h[0].y + 0.71 * (h[1] - 0.7))
			await _birak(q + Vector3.UP * 1.0)
			say["halka"][0] += 1
			say["halka"][1] += int(absf(main.player.global_position.y - q.y) < 0.5)
	print("S2T üstünde durma [denenen, duran]: ", say)
	# her işlevli kapının önünde durulabiliyor, kapıya 2.5 m'den engelsiz yürünebiliyor mu
	var sp := get_tree().root.get_world_3d().direct_space_state
	var kap := [0, 0]
	for it in Interact.items:
		if String(it.get("kind", "")) != "enter" or it.get("interior", false) or Vector2(it["pos"].x - C.x, it["pos"].z - C.z).length() > 1000.0:
			continue
		var p: Vector3 = it["pos"]
		var o: Vector3 = it["out"] if it.get("out") is Vector3 else p
		var r := PhysicsRayQueryParameters3D.create(o + Vector3.UP * 1.0, p + Vector3.UP * 1.0)
		r.exclude = [main.player.get_rid()]
		var v2: Dictionary = sp.intersect_ray(r)
		kap[0] += 1
		kap[1] += int(v2.is_empty())
		if not v2.is_empty():
			print("S2T kapı kapalı ", it.get("room", ""), " ", (p - C).round(), " engel ", v2["collider"])
	print("S2T kapı [denenen, açık]: ", kap)
	main.player.set_physics_process(false)
	main.player.visible = false


## akademideki kuklaya gerçek saldırı tuşuyla vur: ilk görevin sayacı
func _vur(SB) -> void:
	if SB.ak_xf == null:
		print("S2T HATA akademi yok")
		return
	var d: Node3D = null
	var ao: Vector3 = Vector3(C.x, 0, C.z) + SB.ak_xf.origin
	for e in get_tree().get_nodes_in_group("fighters"):
		if e is TrainingDummy and e.global_position.distance_to(ao) < 22.0:
			d = e
	if d == null:
		print("S2T HATA akademide kukla yok")
		return
	var fl: Dictionary = Progress.p()["flags"]
	var s0 = Progress.p().get("story", 0)
	Progress.p()["story"] = 1
	var n0 := int(fl.get("dummy_hits", 0))
	await _birak(d.global_position + Vector3(0, 0.3, 1.3), 0.8)
	cam.global_position = d.global_position + Vector3(3.4, 1.9, 3.6)
	cam.look_at(d.global_position + Vector3.UP)
	cam.make_current()
	for k in 5:
		if "model" in main.player and main.player.model:
			main.player.model.rotation.y = 0.0
		main.player.combat.attack()
		await _w(0.5)
		if k == 1:
			_save("kukla")
	print("S2T kukla vuruş sayacı %d -> %d" % [n0, int(fl.get("dummy_hits", 0))])
	Progress.p()["story"] = s0
	main.player.set_physics_process(false)
	main.player.visible = false


func _ic() -> void:
	var I = Interiors.inst
	for it in Interact.items:
		if String(it.get("room", "")) == "home_player" and Vector2(it["pos"].x - C.x, it["pos"].z - C.z).length() < 1100.0:
			main.player.global_position = it["pos"]
			I.enter(it)
			break
	await _w(4.0)
	print("S2I iç: ", I.inside, " noktalar ", Interact.items.filter(func(i): return i.get("interior", false)).map(func(i): return [i.get("kind", i.get("type", "")), ((i["pos"] as Vector3) - I.origin).snapped(Vector3.ONE * 0.1)]))
	var k := 0
	for q in [[Vector3(0.3, 1.9, -2.1), Vector3(-0.6, 1.1, -9)], [Vector3(-4.6, 2.5, -10.6), Vector3(2.4, 0.6, -2.5)], [Vector3(4.9, 2.2, -5.6), Vector3(-4.5, 0.8, -6)]]:
		cam.global_position = I.origin + q[0]
		cam.look_at(I.origin + q[1])
		cam.make_current()
		await _w(1.0)
		_save("ic_%d" % k)
		k += 1
	I.exit()
	await _w(3.0)
	print("S2I çıkış ", main.player.global_position - C)


func _yik(SB) -> void:
	var m := Vector3(60, 0, 130)
	for e in SB.binalar:   # köprülü bir semt: köprünün inişi de görülsün
		if e["nm"] != "s2_kazekage" and (e["kop"] as Array).size() >= 2:
			m = (e["xf"] as Transform3D).origin
			m.y = 0.0
			break
	WorldAssault._add_ruin("suna", C + m + Vector3(0, 6, 0), 150.0, "deneme")
	main.player.global_position = C + m + Vector3(0, 40, 0)
	await _w(14.0)
	var VR = LazyFx.g("VillageRuin")
	for id in VR._z:
		var st = VR._z[id]
		var n := {"ev": 0, "yeni": 0, "yikik": 0, "korunan": 0, "carpisma": 0, "kopru": 0}
		for g in st["groups"]:
			n["kopru"] += int(g.has("yere") and g["hidden"])
			if g["house"]:
				n["ev"] += 1
				n["yeni"] += int(g.has("k2"))
				n["yikik"] += int(g["hidden"])
				n["korunan"] += int(g["prot"])
				n["carpisma"] += int((g["shapes"] as Array).size() > 0)
		print("S2R yıkım ", n, " meşgul ", st.get("busy"))
	await _shot("y_genis", m + Vector3(-100, 45, 150), m)
	await _shot("y_sokak", m + Vector3(0, 9, 60), m)
	await _shot("y_yan", m + Vector3(60, 18, 10), m)


## kodla yapılmış (Blender'dan çıkmamış) her çizim: hedef 0
func _tara() -> void:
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
		var p: Vector3 = g.global_transform * g.get_aabb().get_center() - C
		if Vector2(p.x, p.z).length() > 1250.0 or p.y > 400 or p.y < -60:
			continue
		var bl := "world_bl" in me.resource_path or "assets/" in me.resource_path
		var t: Node = g
		var chain := []
		var script := ""
		while t != null and t != get_tree().root:
			if t.has_meta("s2"):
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
