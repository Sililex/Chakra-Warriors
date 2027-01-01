extends Node
## Yer denetimi (2026-12-31): hiçbir görev / olay / sığınak / tören yeri ağacın, kayanın, evin içinde olmasın
var main: Node
var PR = load("res://scripts/world/parsel.gd")
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ne(x: float, z: float) -> String:
	if not PR.engel(x, z, 0.3): return ""
	var en := ""; var bd := 1e9
	for e in PR._eng.get(Vector2i(floori(x / 16.0), floori(z / 16.0)), []):
		var d := Vector2(e[1] - x, e[2] - z).length()
		if d < bd: bd = d; en = "%s(%.0fm)" % [PR.info["ad"][e[5]], d]
	return en
func _say(ad: String, l: Array) -> void:   # l: harita noktaları
	var k := {}; var n := 0; var su := 0
	for q in l:
		var s := _ne(float(q[0]), -float(q[1]))
		if s != "":
			n += 1
			var t := s.get_slice("(", 0)
			k[t] = int(k.get(t, 0)) + 1
	print("SO %-22s %d/%d icinde %s" % [ad, n, l.size(), k if n else ""])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var T := {}
	for p in Game.pois:
		var t := String(p.get("t", "?"))
		if not T.has(t): T[t] = []
		T[t].append([p["x"], p["y"]])
	for t in T: _say("poi " + t, T[t])
	_say("landmark", Game.world_info.get("landmarks", []).map(func(l): return [l["x"], l["y"]]))
	var LP: Dictionary = LazyFx.g("LegendPaths").PATHS if "PATHS" in LazyFx.g("LegendPaths") else {}
	print("SO yol sayisi ", LP.size())
	var yl := []
	for id in LP:
		var v = LP[id].get("pos", LP[id].get("at", null))
		if v is Array: yl.append(v)
		elif v is Vector2: yl.append([v.x, v.y])
	_say("ozel yol yeri", yl)
	for vid in Game.KURULU:
		var a := []; var b := []; var c := []; var g := []
		var t0 := Time.get_ticks_msec()
		for i in 25: a.append(Missions._spot(vid, 40.0, 500.0))
		for i in 10: b.append(Missions._inside(vid))
		for i in 10: c.append(Missions._near_spot(a[i], 20.0, 90.0))
		var t1 := Time.get_ticks_msec()
		for i in 10:
			var q: Vector3 = Missions.open_ground(Missions._w([a[i][0] + 15.0, a[i][1]]), 12.0)
			g.append([q.x, -q.z])
		var t2 := Time.get_ticks_msec()
		_say(vid + " dis", a); _say(vid + " ic", b); _say(vid + " yakin", c); _say(vid + " acik", g)
		var h: Vector2 = Orgs._hideout_yer(vid)
		var sg := []
		var cc := Game.village(vid)
		var gz := Vector3(h.x, 0, -h.y - 10.0)
		var fz := Vector3(float(cc["x"]) - gz.x, 0, -float(cc["y"]) - gz.z).normalized(); var fx := Vector3(fz.z, 0, -fz.x)
		for i in 5:
			for j in 5:
				var q := gz + fz * (1.0 + i * 4.5) + fx * (-14.0 + j * 7.0)
				sg.append([q.x, -q.z])
		_say(vid + " siginak avlusu", sg)
		print("SO %s sure sec %d ms, acik %d ms, siginak %d ms" % [vid, t1 - t0, t2 - t1, Time.get_ticks_msec() - t2])
		await get_tree().process_frame
	print("SO BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
