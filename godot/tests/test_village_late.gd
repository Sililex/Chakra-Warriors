extends Node
## Köy geç kurulursa: (1) beklemeden inen oyuncu ve takımı köy bitince kayadan çıkarılır, (2) ilerleyen kurulum 90 sn'yi aşsa da
## beklenir, ölü kurulum 90 sn'de bırakılır, (3) haritadan ışınlanma kaya içine düşmez, (4) baştan kurulum
var main: Node
var bad := 0
func ok(c: bool, s: String) -> void:
	bad += int(not c)
	print("VL ", "GEÇTİ " if c else "KALDI ", s)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var vs = main.world.find_child("VillageStream", true, false)
	get_tree().create_timer(150.0, true, false, true).timeout.connect(func():   # hata olursa oyun açık kalmasın
		print("VL KALDI süre doldu")
		get_tree().quit())
	# (1)
	for q in [Vector2(-13826, -18184), Vector2(-14059, -18267)]:
		vs.unload("iwa")
		await get_tree().create_timer(0.5).timeout
		var p := Vector3(q.x, Game.ground_height(q.x, q.y) + 0.5, q.y)
		main.player.respawn(p)
		var mates: Array = Exams.spawn_teammates(p, 2, 10)
		ChuninExam.team = mates
		vs.request("iwa")
		var early: bool = vs.built["iwa"]["done"]
		while not vs.built["iwa"]["done"]:
			main.player.global_position = p   # düşme oynatmasın: tam o noktada dursun
			mates[0].global_position = p + Vector3(4, 0, 0)   # tam yan ölçümün önünde: kayayı gizlememeli
			mates[1].global_position = p + Vector3(0, 0, 4)
			await get_tree().process_frame
		ok(not early and Missions.sealed_in_rock(p), "ön koşul: nokta köy kurulunca kaya içinde")
		for i in 6:
			await get_tree().physics_frame
		var now: Vector3 = main.player.global_position
		ok(not Missions.sealed_in_rock(now) and now.distance_to(p) > 2.0, "oyuncu dışarıda, %.0f m öteye alındı" % now.distance_to(p))
		for e in mates:
			ok(is_instance_valid(e) and not Missions.sealed_in_rock(e.global_position), "takım arkadaşı dışarıda")
		ChuninExam.team = []
		Exams._clear_nodes()
	# (3) uzaktaki köy: bitince hemen silinmez (yer seçimi dağı görür), süre dolunca silinir
	main.player.respawn(Vector3(0, Game.ground_height(0, 0) + 1.0, 0))
	vs.unload("iwa")
	await get_tree().process_frame
	await main._wait_village("iwa")
	var rock := Vector3(-13747, Game.ground_height(-13747, -18638), -18638)
	vs._t = 0.0
	await get_tree().create_timer(2.5).timeout
	ok(vs.built.has("iwa") and Missions.sealed_in_rock(rock), "uzaktaki oyuncu beklerken köy duruyor, dağ görülüyor")
	ok(not Missions.sealed_in_rock(Missions.open_ground(rock, 30.0)), "seçilen yer kaya dışında")
	vs.hold_until = 0
	await get_tree().create_timer(2.5).timeout
	ok(not vs.built.has("iwa"), "süre dolunca uzak köy siliniyor")
	for q in [Vector2(-13826, 18184), Vector2(-14059, 18267)]:
		main.player.respawn(Vector3(0, Game.ground_height(0, 0) + 1.0, 0))
		vs.unload("iwa")
		await get_tree().process_frame
		await main.travel_to_map(q.x, q.y, "Deneme")
		await get_tree().create_timer(0.5).timeout
		ok(not Missions.sealed_in_rock(main.player.global_position) and vs.built.get("iwa", {}).get("done", false), "haritadan ışınlanma %s" % main.player.global_position.round())
	# (2) sahte köy, vazgeçme süresi 8 sn'ye kısaltılmış: 4 sn'de bir parça gelir, 16. saniyede biter; sonra hiç ilerlemeyen
	ok(main.village_stall_ms == 90000, "oyundaki vazgeçme süresi 90 sn")
	main.village_stall_ms = 8000
	for dead in [false, true]:
		vs.unload("kumo")
		var n := Node3D.new()
		vs.add_child(n)
		var rec := {"node": n, "inter": [], "before": 0, "done": false}
		vs.built["kumo"] = rec
		if not dead:
			for i in range(1, 5):
				get_tree().create_timer(i * 4.0, true, false, true).timeout.connect(func():
					n.add_child(Node3D.new())
					if i == 4:
						rec["done"] = true)
		var t := Time.get_ticks_msec()
		await main._wait_village("kumo")
		var s := (Time.get_ticks_msec() - t) / 1000.0
		ok((s > 15.0 and rec["done"]) if not dead else (s > 7.5 and s < 12.0), "%s kurulum %.0f sn beklendi" % ["ölü" if dead else "yavaş", s])
		ok(main.player.is_physics_processing() and main.loading == null and not BuildSites.boost, "bekleme sonrası oyun serbest")
	main.village_stall_ms = 90000
	# (4) önbellek yokken baştan kurulum
	vs.unload("iwa")
	await get_tree().process_frame
	OS.set_environment("NO_BAKE", "1")
	var t4 := Time.get_ticks_msec()
	await main._wait_village("iwa")
	ok(vs.built["iwa"]["done"], "baştan kurulum bitene dek beklendi, %.1f sn" % ((Time.get_ticks_msec() - t4) / 1000.0))
	print("VL SONUÇ kalan ", bad)
	get_tree().quit()
