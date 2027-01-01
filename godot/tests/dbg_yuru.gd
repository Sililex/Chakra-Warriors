extends Node
## Sokakta yürüme: KV köylerinin her sokağında oyuncu boyunda kapsül yürütür; yolu kesen katı, basamak ve suya düşen yeri yazar
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _kapali(p: Vector3) -> int:
	var sp: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var n := 0
	for i in 8:
		var a := TAU * i / 8.0
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.UP * 0.9 + Vector3(sin(a), 0, cos(a)) * 1.3, 1)
		q.exclude = [main.player.get_rid()]
		if not sp.intersect_ray(q).is_empty():
			n += 1
	return n

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	var kap := CapsuleShape3D.new()
	kap.radius = 0.4
	kap.height = 1.5
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for k in 80:
			await _w(1.0)
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(10.0)
		var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
		var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % vid))
		var n := 0
		var kat := {}
		var bas := 0
		var su := 0
		var ornek := []
		for y in P["yol"]:
			var pts: Array = y[0]
			var onc := NAN
			for i in pts.size():
				var x := c.x + float(pts[i][0])
				var z := c.z + float(pts[i][1])
				if Vector2(x - c.x, z - c.z).length() > float(v["r"]) * 0.97:
					onc = NAN
					continue
				var h := Game.ground_height(x, z)
				var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, h + 2.2, z), Vector3(x, h - 3.0, z), 1))
				if not r.is_empty():
					h = r["position"].y
				n += 1
				if h < -0.4:
					su += 1
				if not is_nan(onc) and absf(h - onc) > 1.1 and i > 0 and Vector2(float(pts[i][0]) - float(pts[i - 1][0]), float(pts[i][1]) - float(pts[i - 1][1])).length() < 4.5:
					bas += 1
					if ornek.size() < 6:
						ornek.append("basamak %.0f,%.0f %.1f" % [x - c.x, z - c.z, h - onc])
				onc = h
				# merkezde kapalıysa iki yana da bak: sokağın tümü kapalı mı
				var kapali := 0
				var kim := ""
				var d := Vector2.ZERO
				if i + 1 < pts.size():
					d = Vector2(float(pts[i + 1][0]) - float(pts[i][0]), float(pts[i + 1][1]) - float(pts[i][1])).normalized()
				for yan in [0.0, 1.4, -1.4]:
					var q := PhysicsShapeQueryParameters3D.new()
					q.shape = kap
					q.collision_mask = 1
					q.exclude = [pl.get_rid()]
					q.transform = Transform3D(Basis.IDENTITY, Vector3(x - d.y * yan, h + 1.45, z + d.x * yan))
					var hit := sp.intersect_shape(q, 2)
					if not hit.is_empty():
						kapali += 1
						kim = String(hit[0]["collider"].name)
				if kapali == 3:
					kat[kim] = int(kat.get(kim, 0)) + 1
					if ornek.size() < 12:
						ornek.append("kapalı %.0f,%.0f %s" % [x - c.x, z - c.z, kim])
		print("YURU %s nokta %d kapalı %s basamak %d suda %d | %s" % [vid, n, kat, bas, su, ornek])
	print("PAR bitti")
	get_tree().quit()
