extends Node
## Görev yeri dağın içinde mi: köy çevresinde seçicinin "açık" dediği her noktayı arkalı önlü ışınla sına
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	var vid := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "suna"
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": vid, "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.3, 0.2, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.68)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	pl.hp = 1e9
	var v = Game.village(vid)
	var r := float(v["r"])
	var c := Vector2(float(v["x"]), -float(v["y"]))
	await _w(5.0)
	var sp = pl.get_world_3d().direct_space_state
	var PR = load("res://scripts/world/parsel.gd")
	print("KAN koy ", vid, " r ", r, " merkez ", c)
	var say := {"nokta": 0, "secici": 0, "yakin": 0}
	var ic := {}
	var orn := []
	var t0 := Time.get_ticks_msec()
	var k := 0
	var q2 := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.UP, 1)
	q2.hit_back_faces = true
	for yol in 4:   # oyuncu dört yönde dursun: uzaktaki kayaların çarpışması yüklensin
		var yy := c + Vector2.from_angle(TAU * yol / 4.0) * r * 1.15
		pl.global_position = Vector3(yy.x, Game.ground_height(yy.x, yy.y) + 400.0, yy.y)
		pl.set_physics_process(false)
		await _w(4.0)
		for ix in range(-42, 43):
			for iz in range(-42, 43):
				var p := c + Vector2(ix, iz) * (r * 1.7 / 42.0)
				if p.distance_to(yy) > r * 0.8 or p.distance_to(c) > r * 1.7:
					continue
				var gh: float = Game.ground_height(p.x, p.y)
				say["nokta"] += 1
				q2.from = Vector3(p.x, gh + 0.6, p.y)
				q2.to = q2.from + Vector3.UP * 600.0
				var h: Dictionary = sp.intersect_ray(q2)
				var kapali: bool = not h.is_empty() and not (h["collider"] is CharacterBody3D)
				if not kapali:
					continue
				var yan := 0
				for a in 8:
					q2.to = q2.from + Vector3(cos(a * TAU / 8), 0.15, sin(a * TAU / 8)) * 300.0
					var h2: Dictionary = sp.intersect_ray(q2)
					yan += int(not h2.is_empty())
				var veri_ok: bool = not (Game.in_village_wall(p.x, p.y) or PR.dolu(p.x, p.y) or PR.engel(p.x, p.y, 2.0) or Game.islak(p.x, p.y))
				var yakin: bool = Missions._og_ok(Vector3(p.x, gh, p.y), sp)
				if veri_ok:
					say["secici"] += 1
				if yakin:
					say["yakin"] += 1
				if yakin or (veri_ok and p.distance_to(c) > r):
					var ad := String(h["collider"].get_path()).right(70)
					ic[ad] = int(ic.get(ad, 0)) + 1
					if orn.size() < 25:
						orn.append([int(p.x), int(p.y), "d/r %.2f" % (p.distance_to(c) / r), "ust %d" % int(h["position"].y - gh), "yan %d" % yan, "veri" if veri_ok else "", "YAKIN" if yakin else ""])
			if Time.get_ticks_msec() - t0 > 45000:
				break
			await get_tree().process_frame
	print("KAN say ", say)
	print("KAN govde ", ic)
	for o in orn: print("KAN o ", o)
	get_tree().quit()
