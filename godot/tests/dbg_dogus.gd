extends Node
## Uyanma / varış noktaları: her köyde hastane, ev doğuşu, hızlı seyahat varışı. Köy KURULMADAN hesaplanan nokta ile kurulduktan sonraki
## nokta karşılaştırılır; ayak altı açık zemin mi, su mu, duvar içi mi, hastane binasına uzaklık. KOY=konoha,kiri...

var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _bak(ad: String, p: Vector3) -> String:
	var sp := get_viewport().get_world_3d().direct_space_state
	var ic := false      # göğüs hizasında katı cisim var mı
	var q := PhysicsShapeQueryParameters3D.new()
	var k := SphereShape3D.new()
	k.radius = 0.35
	q.shape = k
	q.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.0)
	q.exclude = [Game.player.get_rid()]
	ic = not sp.intersect_shape(q, 2).is_empty()
	var acik := 0        # 8 yönde 3 m açık
	for i in 8:
		var d := Vector3(sin(i * TAU / 8.0), 0, cos(i * TAU / 8.0))
		var r := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.2, p + Vector3.UP * 1.2 + d * 3.0)
		r.exclude = [Game.player.get_rid()]
		if sp.intersect_ray(r).is_empty():
			acik += 1
	var g: float = Game.terrain_height(p.x, p.z)
	return "%s yer %s zemin farkı %.1f su %s içeride %s açık yön %d/8" % [ad, p.snapped(Vector3.ONE * 0.1), p.y - g, Game.water_level(p.x, p.z, g) > g + 0.2, ic, acik]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.25), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.45
	await _w(3.0)
	var ic = Interiors.inst
	if ic != null and ic.inside != "":
		ic.abort()
		await _w(0.5)
	Game.player.set_physics_process(false)
	Game.world.env.time_of_day = 0.45
	for vid in OS.get_environment("KOY").split(","):
		var ev0: String = String(Game.profile.get("village", "konoha"))
		Game.profile["village"] = vid
		var a: Vector3 = Progress._hospital_pos()
		Game.player.global_position = a + Vector3.UP
		var t := 0.0
		while t < 45.0:      # köy kurulsun
			await _w(1.0)
			t += 1.0
			Game.player.global_position = a + Vector3.UP
			var var_mi := false
			for it in Interact.items:
				var_mi = var_mi or String(it.get("room", "")) == "hospital" and String(it.get("vid", vid)) == vid and Vector2((it["pos"] as Vector3).x - a.x, (it["pos"] as Vector3).z - a.z).length() < 600.0
			if var_mi and t > 6.0:
				break
		await _w(3.0)
		var b: Vector3 = Progress._hospital_pos()
		print("DG %s ev %s | %s" % [vid, Progress.home(), _bak("uzaktan", a)])
		print("DG %s     | %s | uzaktan fark %.0f m" % [vid, _bak("hastane", b), Vector2(a.x - b.x, a.z - b.z).length()])
		var e: Vector3 = Progress.home_spawn()
		print("DG %s     | %s" % [vid, _bak("ev doğuşu", e)])
		Game.player.global_position = b
		var cam := Camera3D.new()
		add_child(cam)
		cam.global_position = b + Vector3(9, 6, 9)
		cam.look_at(b + Vector3.UP)
		cam.make_current()
		await _w(2.5)
		get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/sinav/dg_%s.jpg" % vid, 0.85)
		cam.queue_free()
		Game.profile["village"] = ev0
	print("DG bitti")
	get_tree().quit()
