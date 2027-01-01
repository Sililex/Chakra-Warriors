extends Node
## İnce yol dizini eski kaba taramayla aynı cevabı veriyor mu (her köy çevresi + kır), ve hızı
var main: Node

func _kaba_at(m: Vector2) -> float:
	var best := 0.0
	for e in Game._road_grid.get(Vector2i(floori(m.x / 256.0), floori(m.y / 256.0)), []):
		var rl: Dictionary = Game.roads[e[0]]
		var q := Geometry2D.get_closest_point_to_segment(m, rl["pts"][e[1]], rl["pts"][e[1] + 1])
		var half: float = Game.ROAD_HALF.get(rl["kind"], 5.0)
		best = maxf(best, 1.0 - smoothstep(half * 0.7, half + 3.0, q.distance_to(m)))
	return best

func _kaba_uz(m: Vector2) -> float:
	var best := 1e9
	for e in Game._road_grid.get(Vector2i(floori(m.x / 256.0), floori(m.y / 256.0)), []):
		var pts: PackedVector2Array = Game.roads[e[0]]["pts"]
		best = minf(best, Geometry2D.get_closest_point_to_segment(m, pts[e[1]], pts[e[1] + 1]).distance_to(m))
	return best

func _ready() -> void:
	await get_tree().process_frame
	for v in Game.world_info["villages"]:
		var c := Vector2(v["x"], v["y"])
		var fark := 0
		var fark2 := 0
		var P: Array = []
		for i in 500:
			P.append(c + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * float(v["r"]) * 1.6)
		var t0 := Time.get_ticks_usec()
		var A := P.map(func(q): return _kaba_at(q))
		var t1 := Time.get_ticks_usec()
		var B := P.map(func(q): return Game.road_at(q.x, -q.y))
		var t2 := Time.get_ticks_usec()
		var C := P.map(func(q): return Game.road_at(q.x, -q.y))
		var t3 := Time.get_ticks_usec()
		for i in P.size():
			if absf(A[i] - B[i]) > 0.0001 or absf(A[i] - C[i]) > 0.0001:
				fark += 1
			if absf(_kaba_uz(P[i]) - Game.road_dist(P[i].x, -P[i].y)) > 0.001:
				fark2 += 1
		var yk := {}
		for e in Game.road_segments_near(c, 750.0):
			if Game.roads[e.x]["kind"] == "road":
				yk[e] = true
		var an := Game.road_segments_near(c, 750.0, true)
		print("YOLESIT %-10s fark %d / %d  kaba %.1f us  ilk %.1f us  ikinci %.1f us | ana yol %d = %d" % [v["id"], fark, fark2, (t1 - t0) / 500.0, (t2 - t1) / 500.0, (t3 - t2) / 500.0, yk.size(), an.size()])
	print("YOLESIT bitti")
	get_tree().quit()
