extends Node
## Kaplumbağa Ada: iskeleden tepeye, sonra iki yan yola oyuncu gerçekten yürür (yol: _tmp/ada/yol.json). Takılma, düşme ve kot farkı yazılır.
var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _yuru(ad: String, yol: Array) -> void:
	var pl = main.player
	pl.respawn(Vector3(yol[0][0], maxf(yol[0][2], 1.0) + 1.5, yol[0][1]))
	await _w(1.5)
	print("ADA %s başla yer %s beklenen kot %.1f yerde %s" % [ad, pl.global_position.round(), yol[0][2], pl.grounded])
	var i := 1
	var t := 0.0
	var en := 0.0
	Input.action_press("forward")
	while i < yol.size() and t < 6.0:
		var d: Vector3 = (Vector3(yol[i][0], 0, yol[i][1]) - pl.global_position) * Vector3(1, 0, 1)
		if d.length() < 1.0:
			var f: float = pl.global_position.y - float(yol[i][2])
			en = maxf(en, absf(f))
			if absf(f) > 1.5:
				print("ADA %s nokta %d kot farkı %.1f yer %s" % [ad, i, f, pl.global_position.round()])
			i += 1
			t = 0.0
			continue
		pl.yaw = rad_to_deg(atan2(-d.x, -d.z))
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("forward")
	if i < yol.size():   # neye takıldı: önünde ve çevresinde ne var
		var y0: Vector3 = pl.global_position
		var yn := (Vector3(yol[i][0], 0, yol[i][1]) - y0) * Vector3(1, 0, 1)
		yn = yn.normalized()
		var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
		for h in [0.1, 0.3, 0.6, 1.0, 1.5]:
			var q := PhysicsRayQueryParameters3D.create(y0 + Vector3.UP * h, y0 + Vector3.UP * h + yn * 3.0)
			q.exclude = [pl.get_rid()]
			var r := sp.intersect_ray(q)
			print("ADA engel boy %.1f: %s" % [h, "yok" if r.is_empty() else "%.2f m, %s, normal %s" % [y0.distance_to(r["position"]), str((r["collider"] as Node).get_path()).right(90), (r["normal"] as Vector3).snapped(Vector3.ONE * 0.01)]])
		for d in [0.5, 1.0, 1.5, 2.0, 3.0, 4.0]:
			var g := PhysicsRayQueryParameters3D.create(y0 + yn * d + Vector3.UP * 4.0, y0 + yn * d - Vector3.UP * 4.0)
			g.exclude = [pl.get_rid()]
			var r2 := sp.intersect_ray(g)
			print("ADA zemin %.1f m ileride: %s" % [d, "yok" if r2.is_empty() else "%.2f %s" % [r2["position"].y, str((r2["collider"] as Node).get_path()).right(60)]])
		print("ADA oyuncu yer %s hedef %s hız %s kilit %s" % [y0, yol[i], pl.velocity, pl.input_locked])
	print("ADA %s %s: %d / %d nokta, en büyük kot farkı %.1f, son yer %s FPS %d" % [ad, "VARDI" if i >= yol.size() else "TAKILDI", i, yol.size(), en, pl.global_position.round(), Engine.get_frames_per_second()])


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
	var yollar: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("D:/Naruto 3D Game/_tmp/ada/yol.json"))
	main.player.respawn(Vector3(yollar["tepe"][0][0], 3.0, yollar["tepe"][0][1]))
	await _w(14.0)
	for ad in yollar:
		await _yuru(ad, yollar[ad])
	print("ADA bitti")
	get_tree().quit()
