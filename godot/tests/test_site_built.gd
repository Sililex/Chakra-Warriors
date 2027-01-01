extends "res://tests/test_site_fit.gd"
## Karakol (kaya sütununun tam içinden istenir) ve savaş cephesi gerçekten kurulur: ayak izinde kendi parçası dışında katı var mı. SF satırları
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/fit"))
	F = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/features.json"))
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "doton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	for k in 240:
		await _w(0.5)
		if Interiors.inst != null and Interiors.inst.inside != "" and not Interiors.inst.busy and k > 6:
			break
	Hud.close_dialog()
	Interiors.inst.exit()
	await _w(2.0)
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	Hud.show_game_hud(false)
	var cam := Camera3D.new()
	cam.far = 4000.0
	main.add_child(cam)
	var pl = main.player
	pl.max_hp = 999999.0
	pl.hp = 999999.0
	var rocks := F.filter(func(f): return String(f["t"]) == "pillar" and float(f["r"]) > 12.0 and Missions._poi_outside(Vector2(float(f["x"]), float(f["y"]))))
	for i in 3:
		var f: Dictionary = rocks[(i + 1) * rocks.size() / 5]
		var at := Game.from_map(Vector2(float(f["x"]), float(f["y"])))
		pl.respawn(at + Vector3(0, 2, 90))
		await _w(5.0)
		var wk = MissionWork.I()
		wk.sites.clear()
		var d: Dictionary = wk.site("checkpoint", at)
		await _w(0.5)
		var p: Vector3 = d["root"].global_position
		var ov := _over(p, Vector3(12, 3, 10), d["root"])
		_ck("karakol %d" % i, ov.is_empty() and _judge(p, Rect2(-6, -5, 12, 10)).is_empty(), "kayma=%.0f %s" % [Vector2(p.x - at.x, p.z - at.z).length(), ov])
		await _shot(cam, p, "karakol_%d" % i, 22.0)
		cam.current = false
		d["root"].queue_free()
	var WF = LazyFx.g("WarFront")
	var war: Dictionary = WorldRelations.D()["war"]
	for fr in ["tani", "taki", "kusa"]:
		war.clear()
		war[WorldRelations.key("iwa", "suna")] = {"since": Aging.clock(), "turns": 0, "dead": {"iwa": 0, "suna": 0}, "front": fr, "intel": ""}
		var k := WorldRelations.key("iwa", "suna")
		var c: Vector3 = WF.center_of(k)
		pl.respawn(c + Vector3(0, 2, 0))
		for j in 30:
			await _w(0.5)
			if not WF.cur.is_empty() and j > 9:
				break
		if WF.cur.is_empty():
			_ck("cephe " + fr, false, "açılmadı")
			continue
		var cc: Vector3 = WF.cur["c"]
		for sg in [1.0, -1.0]:
			var q: Vector3 = cc + (WF.cur["axis"] as Vector3) * WF.CAMP_GAP * sg
			q.y = Game.ground_height(q.x, q.z)
			var ov := _over(q, Vector3(15, 3, 15), WF.cur["root"])
			_ck("cephe %s %d" % [fr, sg], ov.is_empty(), "%s %s" % [q, ov])
		await _shot(cam, cc, "cephe_" + fr, 75.0)
		cam.current = false
		war.clear()
		pl.respawn(c + Vector3(3000, 0, 0))
		await _w(3.0)
	print("SF SONUC hata=%d" % fails)
	get_tree().quit()
