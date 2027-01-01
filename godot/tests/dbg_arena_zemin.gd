extends Node
## Her köyün arenasının altındaki zemin: modelin oturduğu yüksekliğe göre kenarda en çok boşluk (+ havada) / gömülme (-). Görüntü yok, yalnız ölçer.
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "oto", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.3, 0.3, 0.35), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.3).timeout
	var BVS = LazyFx.g("BuildVillageStory")
	for v in Game.world_info["villages"]:
		var s: Dictionary = BVS._sites(v)
		if not s.has("stadium"):
			continue
		var p: Vector2 = s["stadium"]
		var m := Game.terrain_height(p.x, -p.y)
		var yaz := []
		var enc := 0.0
		var enb := 0.0
		for r in [15.0, 30.0, 42.0, 50.0]:
			for i in 32:
				var d := m - Game.terrain_height(p.x + cos(TAU * i / 32.0) * r, -p.y + sin(TAU * i / 32.0) * r)
				enb = maxf(enb, d)
				enc = minf(enc, d)
				if r == 50.0 and i % 4 == 0:
					yaz.append(snappedf(d, 0.1))
		print("ARENA %s yer (%.0f, %.0f) merkez %.2f  havada %.2f  gomulu %.2f  cevre %s" % [v["id"], p.x - float(v["x"]), -(p.y - float(v["y"])), m, enb, enc, yaz])
	for mi in main.find_children("*rena*", "", true, false).slice(0, 12):
		if mi is Node3D:
			print("DUGUM ", mi.get_path(), " ", mi.global_position)
	print("ARENA BITTI")
	get_tree().quit()
