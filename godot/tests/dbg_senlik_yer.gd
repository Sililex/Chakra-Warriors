extends Node
## Köy başına şenlik / müsabaka alanı ölçümü: R yarıçapında düz, üstü açık, susuz daire; sonuç data/world/senlik_yer.json
var main: Node
const R := 12.6

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

## dairenin eğim / engel puanı (INF: olmaz)
func _puan(q: Vector2, uz: PhysicsDirectSpaceState3D, enk: float) -> float:
	var lo := 1e9
	var hi := -1e9
	var ic := []
	for h in [[0.0, 1], [3.2, 6], [6.4, 10], [9.6, 14], [R, 18]]:
		for i in int(h[1]):
			var a := TAU * i / float(h[1])
			var p := q + Vector2(cos(a), sin(a)) * float(h[0])
			var y := Game.ground_height(p.x, p.y)
			lo = minf(lo, y)
			hi = maxf(hi, y)
			if hi - lo > enk or Game.water_level(p.x, p.y, Game.terrain_height(p.x, p.y)) > Game.terrain_height(p.x, p.y) - 0.05:
				return INF
			ic.append(Vector3(p.x, y, p.y))
	for p in ic:
		if not Missions._og_ok(p, uz):
			return INF
	var sk := CylinderShape3D.new()
	sk.radius = R
	sk.height = 6.0
	var s := PhysicsShapeQueryParameters3D.new()
	s.shape = sk
	s.collision_mask = 1
	s.transform = Transform3D(Basis.IDENTITY, Vector3(q.x, hi + 3.5, q.y))
	for c in uz.intersect_shape(s, 6):
		if not (c["collider"] is CharacterBody3D):
			return INF
	return hi - lo

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(6.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var pl = main.player
	var yol := "res://data/world/senlik_yer.json"
	var son: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(yol))
	for vid in OS.get_environment("V").split(",", false):
		var v: Dictionary = Game.village(vid)
		var m := Vector2(v["x"], v["y"])
		var o: Vector3 = Game.from_map(m)
		pl.respawn(o + Vector3.UP * 3.0)
		if vid != "konoha":
			var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(vid)
			var t0 := Time.get_ticks_msec()
			while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
				await _w(0.5)
		await _w(4.0)
		var uz := get_viewport().world_3d.direct_space_state
		var adaylar := []
		var rm := float(v.get("r", 200))
		var t1 := Time.get_ticks_msec()
		for enk in [1.0, 1.8, 2.6]:
			var r := 0.0
			while r < rm * 1.25 and adaylar.size() < 5:
				var n := 1 if r == 0.0 else int(TAU * r / 6.0)
				for i in n:
					var a := TAU * i / n
					var q := Vector2(o.x, o.z) + Vector2(cos(a), sin(a)) * r
					var yakin := false
					for e in adaylar:
						if (e[0] as Vector2).distance_to(q) < 25.0:
							yakin = true
					if yakin:
						continue
					var p := _puan(q, uz, enk)
					if p < INF:
						adaylar.append([q, p, r])
				r += 5.0
				if int(r) % 25 == 0:
					await get_tree().physics_frame
			if not adaylar.is_empty():
				break
		print("YER ", vid, " r ", rm, " sure ", Time.get_ticks_msec() - t1, " ", adaylar.map(func(e): return [snappedf(e[0].x, 0.1), snappedf(e[0].y, 0.1), snappedf(e[1], 0.01), e[2]]))
		if adaylar.is_empty():
			continue
		var s0: Vector2 = adaylar[0][0]
		var d := Vector2(o.x, o.z) - s0
		var yaw := atan2(d.x, d.y) if d.length() > 6.0 else 0.0
		son[vid] = [snappedf(s0.x, 0.01), snappedf(Game.ground_height(s0.x, s0.y), 0.01), snappedf(s0.y, 0.01), snappedf(yaw, 0.001)]
		var f := FileAccess.open(yol, FileAccess.WRITE)
		f.store_string(JSON.stringify(son, "", false).replace("],", "],\n") + "\n")
		f.close()
		var cam := Camera3D.new()
		add_child(cam)
		cam.fov = 60.0
		var y0: float = son[vid][1]
		pl.respawn(Vector3(s0.x, y0 + 1.0, s0.y))
		cam.global_position = Vector3(s0.x + 6, y0 + 42.0, s0.y + 30.0)
		cam.look_at(Vector3(s0.x, y0, s0.y))
		cam.current = true
		Game.world.env.time_of_day = 0.45
		await _w(5.0)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(1280, 720)
		im.save_jpg("res://../_tmp/senlik/yer_%s.jpg" % vid, 0.86)
		cam.queue_free()
	print("YER BITTI")
	get_tree().quit()
