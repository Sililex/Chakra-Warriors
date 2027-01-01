extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "oto", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	get_tree().create_timer(100.0).timeout.connect(func(): get_tree().quit())
	await main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var VB = load("res://scripts/world/village_blast.gd")
	var vc: Dictionary = Game.village("oto")
	var o: Vector3 = Game.from_map(Vector2(float(vc["x"]), float(vc["y"])))
	var root = LazyFx.g("VillageRuin")._root_of("oto")
	print("KAN koy koku ", root != null)
	# binaların yerleri
	var yer := []
	for cs in root.find_children("*", "CollisionShape3D", true, false):
		if cs.has_meta("bina"):
			var q: Vector3 = cs.get_meta("bina")
			if not yer.any(func(u): return u.distance_to(q) < 8.0):
				yer.append(q)
	print("KAN bina ", yer.size())
	yer.sort_custom(func(a, b): return a.distance_to(o) < b.distance_to(o))
	var n := 0
	for q in yer.slice(3, 40):
		var yakin: int = yer.filter(func(u): return u.distance_to(q) < 18.0).size()
		if yakin < 2: continue
		var at: Vector3 = q + Vector3(11, 0, 0)
		at.y = Game.ground_height(at.x, at.z) + 0.3
		pl.respawn(at)
		pl.facing = atan2(-(q.x - at.x), -(q.z - at.z))
		pl.yaw = rad_to_deg(pl.facing)
		await _w(1.5)
		for id in ["futon_toppa", "fuuton_daitoppa"]:
			var a0: int = VB._down.size() + VB._q.size()
			Jutsu.execute(pl, id, null)
			await _w(1.5)
			print("KAN ", id, " yikilan bina ", VB._down.size() + VB._q.size() - a0, " (menzilde ", yakin, ")")
		var a1: int = VB._down.size() + VB._q.size()
		Combat.hit_zone(pl, pl.global_position, pl.face_dir(), 20.0, 28.0, 4.0, {"dmg": 20.0, "kind": "heavy", "element": "fuuton", "tier": 3})
		await _w(1.0)
		print("KAN eski hesapla ayni esinti ", VB._down.size() + VB._q.size() - a1)
		n += 1
		if n >= 2: break
	get_tree().quit()
