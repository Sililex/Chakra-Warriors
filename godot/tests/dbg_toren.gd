extends Node
## Törenler (cutscene): genin (takım sınavı akışıyla), chunin, jonin, kage, rogue, pardon. TUR=genin,chunin..  KEZ=kaç kez
## Yayın sürümünde silinmiş nesneye çağrı = çökme; burada satır numaralı SCRIPT ERROR olarak görünür.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/toren_%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var kv := OS.get_environment("KV") if OS.get_environment("KV") != "" else "konoha"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": kv, "hair_style": "diken", "hair": Color(0.2, 0.15, 0.12)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(0.5)
	print("TR hazır")
	for tur in OS.get_environment("TUR").split(","):
		for kez in (int(OS.get_environment("KEZ")) if OS.get_environment("KEZ") != "" else 1):
			await _tor(tur, kez)
	print("TR BITTI")
	Game.delete_slot(96)
	get_tree().quit()

func _tor(tur: String, kez: int) -> void:
	var pl = Game.player
	print("TR %s %d başlıyor" % [tur, kez])
	if tur == "genin" and OS.get_environment("KISA") == "1":
		# sınavın sonu: takım arkadaşları gerçek kodla doğar, sınav biter, tören aynı karede başlar
		Exams.flags()["academy_passed"] = true
		Game.profile["rank"] = 0
		var ekip: Array = Exams.spawn_teammates(pl.global_position, 2, 6)
		await _w(3.0)
		Exams.cur = "bell"
		Exams.data = {"sensei": null, "team": ekip, "t": 60.0, "scroll": pl.global_position, "grab": 0.0, "bound": null, "bound_at": -1.0, "together": 0.0, "got": true}
		print("TR sınav: ekip ", ekip.size())
		Exams.cur = "bell_twist"   # sınav döngüsü araya girmesin: bitiş aşağıda elle çağrılır
		if OS.get_environment("ENGEL") == "1":   # antrenman alanı gibi: kütük, kukla, ağaç -> tören yakındaki açık yere taşınır, ekran kararır
			for i in 10:
				var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bx := BoxShape3D.new()
				bx.size = Vector3(1.2, 6.0, 1.2); cs.shape = bx; sb.add_child(cs)
				get_tree().current_scene.add_child(sb)
				sb.global_position = pl.global_position + Vector3(cos(TAU * i / 10.0), 0.3, sin(TAU * i / 10.0)) * 3.5
			await _w(0.3)
			print("TR alan puanı %.2f (1.2 üstü: ekran kararır)" % Missions.site_score(pl.global_position, 7.0))
		for m in ekip:
			m.tree_exiting.connect(func(): print("TR SİLİNİYOR kare %d ölü %s durum %s can %.0f" % [Engine.get_process_frames(), m.dead, m.state, m.hp]))
		if OS.get_environment("IZ") == "1":
			var sor := func(ad): print("TR İZ %s: %s" % [ad, ekip.map(func(m): return m.is_queued_for_deletion() if is_instance_valid(m) else null)])
			sor.call("baş")
			for m in ekip: Exams.nodes.erase(m)
			Exams._clear_nodes(); sor.call("sınav temizliği")
			Progress.add_xp(200); sor.call("xp")
			Progress.add_ryo(200); sor.call("ryo")
			Progress.set_story(4); sor.call("hikâye")
			Hud.close_dialog(); sor.call("pencere")
			for m in ekip: m.lose_target(60.0)
			sor.call("hedef bırak")
			var hh = Missions.ceremony_site(pl.global_position, 7.0, 140.0); sor.call("yer arama")
			return
		Exams._bell_end()
		print("TR kare %d devredilen %d, silinmek üzere %s" % [Engine.get_process_frames(), Ceremony.cur.args.get("ekip", []).size() if is_instance_valid(Ceremony.cur) else -1, ekip.map(func(m): return m.is_queued_for_deletion())])
	elif tur == "genin":
		Exams.flags()["academy_passed"] = true
		Game.profile["rank"] = 0
		var at: Vector3 = Exams.find_point(["training"])
		pl.global_position = at + Vector3(4, 0, 4)
		pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z) + 0.3
		Interiors.inst._prev[pl.get_instance_id()] = pl.global_position
		Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
		await _w(2.5)
		print("TR alana uzaklık %.0f" % pl.global_position.distance_to(at))
		Exams.bell_start()
		await _w(0.6)
		if not Hud.last_options.is_empty() and Hud.last_options[0].has("cb"): (Hud.last_options[0]["cb"] as Callable).call()
		Hud.close_dialog()
		print("TR sınav: ", Exams.cur, " takım ", Exams.data.get("team", []).size())
		Exams.data["bound_at"] = float(Exams.data.get("t", 150.0)) - 4.0
		for i in 9:
			pl.hp = pl.max_hp
			await _w(1.0)
		if Exams.data.get("bound") != null: Exams.data["freed"] = true
		Exams.data["got"] = true
		Exams._bell_end()
	else:
		var g := func(): print("TR rütbe anı"); Progress.promote({"chunin": 2, "jonin": 3, "kage": 6}.get(tur, 1))
		if tur in ["rogue", "pardon"]: g = func(): print("TR rütbe anı"); Game.player.rebuild_model()
		Ceremony.start(tur, {"vid": Progress.home(), "grant": g, "done": func(): Hud.dialog("Sonuç", "Tören bitti", [])})
	await _w(0.5)
	if OS.get_environment("CALKA") == "1": _calka()
	var t := 0.0; var n := 0
	while is_instance_valid(Ceremony.cur) and t < 70.0:
		await _w(0.5); t += 0.5
		if int(t * 2) % 8 == 0 and n < 6: n += 1; await _foto("%s%d_%d" % [tur, kez, n])
	print("TR %s %d tören %.0f sn, süren %s, pencere %s, rütbe %s" % [tur, kez, t, is_instance_valid(Ceremony.cur), Hud.dialog_open(), Game.profile["rank"]])
	await _w(1.5); Hud.close_dialog(); await _w(16.0 if tur == OS.get_environment("TUR").split(",")[-1] else 1.0)   # dağılma anı (14 sn) da görülsün
	print("TR %s %d sonrası tamam, oyuncu serbest %s" % [tur, kez, not pl.get("scene_hold")])

## Dolu köydeki gibi bellek hareketi: silinenlerin yeri hemen yeniden kullanılır
func _calka() -> void:
	var tut: Array = []
	for i in 60:
		for k in 150:
			tut.append(Node3D.new() if k % 3 == 0 else (MeshInstance3D.new() if k % 3 == 1 else BoneAttachment3D.new()))
			tut.append({"a": "x".repeat(40 + k * 8), "b": [k, i, Vector3.ONE], "c": PackedFloat32Array(range(k * 4))})
		if i % 5 == 4:
			for q in Exams.spawn_teammates(Game.player.global_position + Vector3(30, 0, 30), 1, 6): q.queue_free()
			Exams.nodes.clear()
		await get_tree().create_timer(0.2).timeout
	for o in tut:
		if o is Node: o.free()
