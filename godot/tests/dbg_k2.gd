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
	var ev: Vector2 = Game.konoha_bl._ev_yer
	var E := Vector3(ev.x, 8.0, ev.y)
	print("K2 oyuncu evi ", ev)
	for it in Interact.items:
		if String(it.get("room", "")) == "home_player" and String(it.get("vid", it.get("home_of", ""))) == "konoha":
			print("K2 ev kapısı uzaklık ", (it["pos"] as Vector3) - (Game.konoha_bl.O + Vector3(ev.x, 6.0, ev.y)))
	print("K2 denetim ", load("res://scripts/world/konoha_bl_link.gd").denetle())
	var tc: Vector2 = Game.konoha_bl.talim_c
	var nd := 0
	for d in get_tree().get_nodes_in_group("fighters") + get_tree().current_scene.get_children():
		if d is TrainingDummy:
			var lp: Vector3 = d.global_position - Game.konoha_bl.O
			if absf(lp.x) < 900 and nd < 24:
				nd += 1
				print("K2 kukla ", d.get_class(), " ", d.get_script().resource_path.get_file(), " ", lp, " avluda ", absf(lp.x - tc.x) < 17.6 and absf(lp.z - tc.y) < 11.6)
	var T := Vector3(tc.x, 6.0, tc.y)
	var KB = Game.konoha_bl
	var ac := func(z: float, y: float, dx := 0.0) -> Vector3: return Vector3(KB.ana_x(z) + dx, y, z)
	var V := {"plan": [Vector3(0, 900, 60), Vector3(0, 0, 59)], "plan_yakin": [Vector3(-200, 260, 420), Vector3(-200, 0, 419)],
		"foto": [ac.call(560.0, 34.0, 34.0), Vector3(-20, 20, -500)], "foto2": [Vector3(250, 36, 330), Vector3(60, 14, -500)],
		"cadde": [ac.call(640.0, 10.0), ac.call(520.0, 9.0)], "cadde2": [ac.call(300.0, 8.2), ac.call(180.0, 10.0)],
		"yay": [Vector3(-260, 9.5, KB.yay_z(8, -260.0)), Vector3(-200, 9.0, KB.yay_z(8, -200.0))],
		"yay2": [Vector3(170, 9.5, KB.yay_z(5, 170.0)), Vector3(110, 9.0, KB.yay_z(5, 110.0))],
		"avlu": [T + Vector3(10, 8, 24), T + Vector3(0, 0, -2)], "ev": [E + Vector3(10, 5, 22), E + Vector3(0, 2, -2)],
		"mahalle": [Vector3(-300, 44, 420), Vector3(-200, 6, 250)], "mahalle2": [Vector3(-420, 40, 60), Vector3(-300, 6, 220)],
		"nehir": [Vector3(250, 45, 260), Vector3(330, 4, 60)], "setler": [Vector3(-60, 60, -60), Vector3(20, 35, -420)], "kus": [Vector3(0, 190, 620), Vector3(0, 0, 0)],
		"kapi": [Vector3(26, 9, 815), Vector3(0, 24, 740)], "kapi_ic": [Vector3(-12, 16, 640), Vector3(4, 22, 740)], "surdis": [Vector3(190, 60, 850), Vector3(-40, 14, 720)],
		"surust": [Vector3(-260, 62, 640), Vector3(-560, 20, 420)], "nehirk": [Vector3(395, 20, 730), Vector3(415, 12, 622)],
		"m_carsi": [Vector3(6, 12, 640), Vector3(0, 6, 540)], "m_klan": [Vector3(-520, 34, 330), Vector3(-600, 4, 240)], "m_eski": [Vector3(-110, 30, 390), Vector3(-190, 4, 310)],
		"m_bahce": [Vector3(-560, 34, 110), Vector3(-640, 4, 20)], "m_zanaat": [Vector3(-360, 34, 530), Vector3(-440, 4, 450)], "m_kule": [Vector3(-320, 40, 320), Vector3(-410, 8, 240)]}
	var want := OS.get_environment("K2V")
	for k in V:
		if want == "" or k in want.split(","):
			await _shot(k, V[k][0], V[k][1])
	await _kukla_dene(tc)
	if OS.get_environment("K2I") != "":
		await _tel_dene()
		await _ic()
	if OS.get_environment("K2R") != "":
		var z = WorldAssault._add_ruin("konoha", Game.konoha_bl.O + Vector3(-20, 6, 150), 150.0, "deneme")
		if OS.get_environment("K2R") == "2":
			z["total"] = true
		print("K2 yıkım ", z)
		await _w(9.0)
		var VR = LazyFx.g("VillageRuin")
		for id in VR._z:
			var st = VR._z[id]
			var n := 0
			var hid := 0
			var k2 := 0
			var pr := 0
			var shp := 0
			for g in st["groups"]:
				if g["house"]:
					n += 1
					k2 += int(g.has("k2"))
					hid += int(g["hidden"])
					pr += int(g["prot"])
					shp += int((g["shapes"] as Array).size() > 0)
			print("K2 yıkım grupları: ev %d yeni %d yıkık %d korunan %d çarpışmalı %d meşgul %s" % [n, k2, hid, pr, shp, st.get("busy")])
		await _shot("y_genis", V["mahalle"][0], V["mahalle"][1])
		await _shot("y_cati", V["foto"][0], V["foto"][1])
		await _shot("y_sokak", V["cadde2"][0], V["cadde2"][1])
		await _shot("y_yakin", Vector3(0, 15, 215), Vector3(-25, 8, 150))
	print("K2 bitti")
	get_tree().quit()


## tel üstünde durma: gerçek oyuncu gövdesi telin ortasının 3 m üstünden bırakılır
func _tel_dene() -> void:
	var KB = Game.konoha_bl
	var n := 0
	for mmi in KB._body_root.find_children("K2Y_k2_tel_*", "MultiMeshInstance3D", true, false):
		var xf: Transform3D = mmi.global_transform * mmi.multimesh.get_instance_transform(1)
		var sag: float = mmi.multimesh.get_instance_custom_data(1).r
		var mid: Vector3 = xf * Vector3(0.5, 0, 0) - Vector3(0, sag, 0)
		main.player.global_position = mid + Vector3.UP * 2.0
		main.player.velocity = Vector3.ZERO
		main.player.set_physics_process(true)
		main.player.visible = true
		await _w(2.0)
		print("K2 tel: ayak - tel yüksekliği %.2f  yerden %.1f  yerde mi %s" % [main.player.global_position.y - mid.y, main.player.global_position.y - Game.ground_height(mid.x, mid.z), main.player.is_on_floor()])
		if n == 0:
			cam.global_position = mid + Vector3(5, 1.5, 5)
			cam.look_at(mid + Vector3.UP)
			cam.make_current()
			await _w(1.0)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_tel_ust.png")
		n += 1
		if n >= 3:
			break
	main.player.set_physics_process(false)
	main.player.visible = false


func _ic() -> void:
	for it in Interact.items:
		if String(it.get("room", "")) == "home_player" and String(it.get("vid", it.get("home_of", ""))) == "konoha":
			Interiors.inst.enter(it)
			break
	await _w(4.0)
	var I = Interiors.inst
	print("K2 iç: ", I.inside, " noktalar ", Interact.items.filter(func(i): return i.get("interior", false)).map(func(i): return [i.get("kind", i.get("type", "")), (i["pos"] as Vector3) - I.origin]))
	var k := 0
	for q in [[Vector3(0.3, 1.9, -2.1), Vector3(-0.6, 1.1, -9)], [Vector3(-4.6, 2.5, -10.6), Vector3(2.4, 0.6, -2.5)], [Vector3(4.9, 2.2, -5.6), Vector3(-4.5, 0.8, -6)]]:
		cam.global_position = I.origin + q[0]
		cam.look_at(I.origin + q[1])
		cam.make_current()
		await _w(1.0)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_ic_%d.png" % k)
		k += 1
	I.exit()
	await _w(3.0)


## avludaki kuklaya gerçek saldırı düğmesi yoluyla vur: ilk görevin sayacı artıyor mu
func _kukla_dene(tc: Vector2) -> void:
	var pl = main.player
	var d: Node3D = null
	for e in get_tree().get_nodes_in_group("fighters"):
		if e.get_script() and String(e.get_script().resource_path).ends_with("/dummy.gd"):
			var lp: Vector3 = e.global_position - Game.konoha_bl.O
			if absf(lp.x - tc.x) < 17.6 and absf(lp.z - tc.y) < 11.6:
				d = e
				break
	if d == null:
		print("K2 HATA avluda kukla yok")
		return
	var fl: Dictionary = Progress.p()["flags"]
	var st0 = Progress.p().get("story", 0)
	Progress.p()["story"] = 1
	var n0 := int(fl.get("dummy_hits", 0))
	pl.global_position = d.global_position + Vector3(0, 0.3, 1.3)
	pl.velocity = Vector3.ZERO
	pl.visible = true
	pl.set_physics_process(true)
	cam.global_position = d.global_position + Vector3(2.6, 1.9, 2.6)
	cam.look_at(d.global_position + Vector3(0, 1.1, 0.4))
	cam.make_current()
	await _w(1.5)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_kukla.png")
	for i in 8:
		if "model" in pl and pl.model:
			pl.model.rotation.y = 0.0
		pl.combat.attack()
		await _w(0.18)
		if i == 2:
			get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_kukla_vur.png")
		await _w(0.35)
	print("K2 kukla vuruşu: sayaç %d -> %d, can %s" % [n0, int(fl.get("dummy_hits", 0)), d.hp])
	Progress.p()["story"] = st0
	pl.set_physics_process(false)
	pl.visible = false
