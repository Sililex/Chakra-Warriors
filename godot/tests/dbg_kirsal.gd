extends "res://tests/dbg_gesya.gd"
## Kamplar, kale, karakol, kırsal yerler + görev hareketleri
func _hepsi() -> void:
	var W: Node = MissionWork.I()
	var p = main.player
	var b: Vector3 = p.global_position + Vector3(60, 0, 0)
	var n := 0
	for k in ["bandit", "fort", "outpost"]:
		var o: Vector3 = b + Vector3(n * 60, 0, 0)
		o.y = Game.ground_height(o.x, o.z)
		n += 1
		var t := Time.get_ticks_msec()
		var r: Node3D = Missions._camp(o, k)
		print("SO %s %d ms parca %d kati %d" % [k, Time.get_ticks_msec() - t, r.find_children("*", "GeometryInstance3D", true, false).size(), r.find_children("*", "CollisionShape3D", true, false).size()])
		await cek(o, 34.0, "k_" + k, 0.45, 0.5)
	n = 0
	for k in ["hamlet", "shrine", "inn", "onsen", "ruin", "checkpoint", "tower", "monument"]:
		var o: Vector3 = b + Vector3((n % 4) * 62, 0, 70 + (n / 4) * 62)
		o.y = Game.ground_height(o.x, o.z)
		n += 1
		var r: Node3D = Missions._build_site(k, o)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var og: Vector3 = Missions.open_ground(o)
		print("SO %s kati %d bekleme yeri kayma %.1f" % [k, r.find_children("*", "CollisionShape3D", true, false).size(), og.distance_to(o)])
		var m: Node3D = r.get_child(0)
		var y := (o - m.global_position)
		await cek(m.global_position + Vector3.UP * 2.0, 26.0 if k != "hamlet" else 38.0, "r_" + k, atan2(y.x, y.z) + 0.4, 0.45)
	print("SO BITTI")
	get_tree().quit()
