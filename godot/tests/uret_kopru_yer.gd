extends Node
## Araç: köylerin yakınında gerçek dere geçişleri -> data/world/gorev_kopru.json {köy: [[harita x, y, yön, tabliye yüksekliği, boy], ...]}
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _w(8.0)
	var N = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/nehirler.json"))
	var out := {}
	var P = load("res://scripts/world/parsel.gd")
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		var c := Vector2(float(v["x"]), float(v["y"]))
		var ad := []
		for ner in N:
			for i in range(1, ner.size() - 1):
				var a := Vector2(ner[i][0], ner[i][1])
				if a.distance_to(c) > 9000.0: continue
				var yon := (Vector2(ner[i + 1][0], ner[i + 1][1]) - Vector2(ner[i - 1][0], ner[i - 1][1])).normalized().orthogonal()
				for u in [0.0, 0.2, 0.4, 0.6, 0.8]:
					var q: Vector2 = a.lerp(Vector2(ner[i + 1][0], ner[i + 1][1]), u)
					if q.distance_to(c) > float(v["r"]) * 1.1 + 30.0: ad.append([q.distance_to(c), q, yon])
		ad.sort_custom(func(x, y): return x[0] < y[0])
		var L := []
		var ned := {}
		var son := Time.get_ticks_msec() + 9000
		for e in ad:
			if L.size() >= 3 or Time.get_ticks_msec() > son: break
			var q: Vector2 = e[1]
			var y: Vector2 = e[2]
			if L.any(func(o): return Vector2(o[0], o[1]).distance_to(q) < 250.0): continue
			var h0 := Game.terrain_height(q.x, -q.y)
			for k in 12:
				if is_finite(h0): break
				await _w(0.1)
				h0 = Game.terrain_height(q.x, -q.y)
			if not is_finite(h0):
				ned["yuksuz"] = int(ned.get("yuksuz", 0)) + 1
				continue
			if Game.road_dist(q.x, -q.y) < 30.0 or Game.in_village_wall(q.x, -q.y) or not Game.tabliyeler(Vector3(q.x, 0, -q.y), 60.0).is_empty():
				ned["yol"] = int(ned.get("yol", 0)) + 1
				continue
			var wl: float = Game.water_level(q.x, -q.y)
			var H := func(k: float) -> float: return Game.terrain_height(q.x + y.x * k, -(q.y + y.y * k)) - wl
			if not is_finite(wl) or float(H.call(0.0)) > -0.3:
				ned["kuru"] = int(ned.get("kuru", 0)) + 1
				continue
			var kk := []
			for s in [-1.0, 1.0]:
				var k := 0.0
				while k < 24.0 and float(H.call(k * s)) < 0.95: k += 0.5
				kk.append(k)
			var boy: float = kk[0] + kk[1]
			if boy < 15.0 or boy > 29.0 or float(H.call(-kk[0] - 4.0)) > 3.4 or float(H.call(kk[1] + 4.0)) > 3.4 or float(H.call(-kk[0] - 4.0)) < 0.6 or float(H.call(kk[1] + 4.0)) < 0.6:
				ned["bicim"] = int(ned.get("bicim", 0)) + 1
				continue
			var m: Vector2 = q + y * (kk[1] - kk[0]) * 0.5
			var temiz := true
			for k in [-boy * 0.5 - 5.0, -boy * 0.5 - 2.0, -boy * 0.25, 0.0, boy * 0.25, boy * 0.5 + 2.0, boy * 0.5 + 5.0]:
				var w: Vector2 = m + y * k
				if P.engel(w.x, -w.y, 2.2): temiz = false
			if not temiz:
				ned["engel"] = int(ned.get("engel", 0)) + 1
				continue
			L.append([snappedf(m.x, 0.1), snappedf(m.y, 0.1), snappedf(atan2(y.y, y.x), 0.001), snappedf(wl + maxf(H.call(-kk[0]), H.call(kk[1])) + 0.04, 0.01), boy])
		out[vid] = L
		print("SO %-8s %s ned=%s" % [vid, L.map(func(o): return "%dm boy %.1f" % [Vector2(o[0], o[1]).distance_to(c), o[4]]), ned])
	var f := FileAccess.open("../_tmp/gorev/gorev_kopru.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out))
	f.close()
	print("SO BITTI")
	get_tree().quit()
