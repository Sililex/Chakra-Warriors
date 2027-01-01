extends Node
## CW-ATLAS 01 değerlendirmesi (2026-12-14): önerilen odak noktalarında gerçek yüzeyler (yukarıdan aşağı tüm çarpışma katmanları),
## yol mesafesi (çalışma anı Game.roads), en yakın kaya sütunu (Kumo). Yalnız ölçüm; hiçbir şey değiştirmez. Çıktı "ATL ..."
var main: Node
const KV = preload("res://scripts/world/kumo_b/village.gd")

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _surfaces(p: Vector3) -> Array:
	var sp = get_viewport().world_3d.direct_space_state
	var out := []
	var from := Vector3(p.x, p.y + 400.0, p.z)
	var ex := []
	for k in 8:
		var q := PhysicsRayQueryParameters3D.create(from, Vector3(p.x, p.y - 60.0, p.z))
		q.exclude = ex
		var h = sp.intersect_ray(q)
		if h.is_empty():
			break
		out.append(snappedf(h.position.y, 0.1))
		ex.append(h.rid)
	return out

func _road_d(mx: float, my: float) -> float:
	var best := 1e9
	for rd in Game.roads:
		var pts: PackedVector2Array = rd["pts"]
		for i in pts.size() - 1:
			var a := pts[i]; var b := pts[i + 1]
			var ab := b - a
			var t := clampf((Vector2(mx, my) - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
			best = minf(best, (a + ab * t).distance_to(Vector2(mx, my)))
	return best

func _probe(vid: String, tag: String, pts: Dictionary) -> void:
	var v = Game.village(vid)
	var base = float(v["base"])
	for k in pts:
		var lp: Vector2 = pts[k]
		var mx = float(v["x"]) + lp.x; var my = float(v["y"]) + lp.y
		var g = Vector3(mx, Game.terrain_height(mx, -my), -my)
		var s = _surfaces(g)
		var rel = s.map(func(y): return snappedf(y - base, 0.1))
		print("ATL %s %s yerel=(%d,%d) arazi=%.1f yuzeyler(taban+)=%s yol=%.1f" % [tag, k, lp.x, lp.y, g.y - base, str(rel), _road_d(mx, my)])

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 97, "name": "Test", "gender": "m", "clan": "none", "village": "kumo", "element": "raiton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.3, 0.4, 0.6), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.7, 0.55, 0.42), "age": "adult"}
	await main._start_new_game()
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	var v = Game.village("kumo")
	var c = Game.from_map(Vector2(v["x"], v["y"]))
	main.player.respawn(c + Vector3(-250, 60, 80))
	await _w(14.0)
	print("ATL kumo pillars=%d bridges=%d" % [KV.last_pillars.size(), KV.last_bridges.size()])
	var kp := {"A": Vector2(-460, -282), "B": Vector2(-278, -115), "C": Vector2(-190, -30), "D": Vector2(-320, 505), "E": Vector2(520, 45)}
	for k in kp:
		var best := []
		for pl in KV.last_pillars:
			var d = Vector2(pl[0], pl[1]).distance_to(kp[k])
			best.append([d, pl])
		best.sort_custom(func(a, b): return a[0] < b[0])
		for j in mini(3, best.size()):
			var pl = best[j][1]
			print("ATL kumo %s yakin_kaya d=%.0f merkez=(%d,%d) tepe_r=%.0f h=%.0f" % [k, best[j][0], pl[0], pl[1], pl[2], pl[3]])
	for bb in KV.last_bridges:
		print("ATL kumo kopru a=%s b=%s" % [str(bb[0]), str(bb[1])])
	_probe("kumo", "kumo", kp)
	# Konoha
	var vk = Game.village("konoha")
	var ck = Game.from_map(Vector2(vk["x"], vk["y"]))
	main.player.respawn(ck + Vector3(0, 30, -200))
	await _w(16.0)
	_probe("konoha", "konoha", {"A": Vector2(-125, -1120), "B": Vector2(-225, -395), "C": Vector2(190, 155), "D": Vector2(280, 755), "E": Vector2(-375, 350),
		"ramen": Vector2(70, -30), "kule": Vector2(0, 600), "hastane": Vector2(545, 230), "park": Vector2(-520, -250)})
	# Konoha odaklarına en yakın canlı mekânlar
	for k in {"B": Vector2(-225, -395), "C": Vector2(190, 155), "D": Vector2(280, 755), "E": Vector2(-375, 350)}:
		pass
	get_tree().quit()
