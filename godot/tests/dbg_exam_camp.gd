extends Node
## Iwa'da kapalı görünen kamp noktası: üstü ve yanları neyle çevrili, yer seçimi ne diyor; kuleye varış ve sınav alanı taraması
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	print("EC başlangıç içeride='", Interiors.inst.inside, "'")
	ChuninExam.host = "iwa"
	await ChuninExam._forest()
	await get_tree().create_timer(3.0).timeout
	print("EC oyuncu ", main.player.global_position.round(), " köy kurulu=", main.world.find_child("VillageStream", true, false).built.get("iwa", {}).get("done"))
	var sp := get_viewport().world_3d.direct_space_state
	for xz in [Vector2(-13884, -18247), Vector2(-13662, -18336), Vector2(-13826, -18141)]:
		var gh: float = Game.ground_height(xz.x, xz.y)
		var o := Vector3(xz.x, gh + 1.0, xz.y)
		print("EC nokta ", o.round(), " uygun=", Missions._og_ok(Vector3(xz.x, gh, xz.y), sp))
		var u := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 900.0, 1))
		print("EC   üst ", "açık" if u.is_empty() else "%.0f m %s" % [u["position"].y - o.y, u["collider"].get_instance_id()])
		for i in 8:
			var d := Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0))
			var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 260.0, 1))
			print("EC   yan %d %s" % [i, "açık" if h.is_empty() else "%.0f m %s normal·yön %.2f" % [h["position"].distance_to(o), h["collider"].get_instance_id(), h["normal"].dot(d)]])
	# alan taraması: yer seçiminin "uygun" dediği noktaların kaçı dağın içinde (üstü kapalı + 8 yan kapalı)
	var c: Vector3 = ChuninExam.forest_center()
	var okn := 0
	var badn := 0
	for x in range(-440, 441, 20):
		for z in range(-440, 441, 20):
			var q := Vector3(c.x + x, 0, c.z + z)
			q.y = Game.ground_height(q.x, q.z)
			if not Missions._og_ok(q, sp):
				continue
			okn += 1
			var n := 0
			var o := q + Vector3.UP
			for i in 8:
				if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0)) * 260.0, 1)).is_empty():
					n += 1
			if n >= 7:
				var up := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 900.0, 1))
				badn += int(not up.is_empty())
				print("EC   uygun ama yan %d/8 üst %s %s" % [n, "açık" if up.is_empty() else "%.0f" % (up["position"].y - o.y), q.round()])
	var trapped := 0
	var least := 99
	for x in range(-440, 441, 10):
		for z in range(-440, 441, 10):
			var q := Vector3(c.x + x, 0, c.z + z)
			q.y = Game.ground_height(q.x, q.z)
			if not Missions._og_ok(q, sp):
				continue
			var free := 0
			for i in 32:
				var d := Vector3(cos(TAU * i / 32.0), 0.0, sin(TAU * i / 32.0))
				var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.5, q + Vector3.UP * 1.5 + d * 900.0, 1))
				if h.is_empty() or h["collider"] is HeightMapShape3D or absf(h["position"].y - Game.ground_height(h["position"].x, h["position"].z)) < 0.3:
					free += 1
			var up := sp.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP, q + Vector3.UP * 900.0, 1))
			if not up.is_empty():
				least = mini(least, free)
				if free == 0:
					trapped += 1
					print("EC   TUZAK ", q.round(), " üst ", up["position"].y - q.y)
	print("EC 10 m tarama: üstü kapalı ve 32 yönde çıkışı olmayan uygun nokta ", trapped, ", üstü kapalılarda en az açık yön ", least)
	print("EC tarama uygun ", okn, " bunlardan üstü ve yanı kapalı ", badn)
	# iki parşömenle kule kapısı
	var inv: Dictionary = Game.profile["inventory"]
	inv["scroll_heaven"] = 1
	inv["scroll_earth"] = 1
	main.player.respawn(ChuninExam._tower_out())
	await get_tree().create_timer(1.0).timeout
	ChuninExam.enter_tower()
	await get_tree().create_timer(4.0).timeout
	print("EC kule sonrası aşama ", ChuninExam.stage, " içeride=", Interiors.inst.inside)
	get_tree().quit()
