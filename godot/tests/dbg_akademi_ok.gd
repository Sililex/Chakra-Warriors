extends Node
## Akademi oku gerçek binayı mı gösteriyor (KOY=suna,kiri...; ilk köy yeni oyunla, yükleme sırasında her kare sorulur)
var main: Node
var gor := []
var izle := false

func _process(_d: float) -> void:
	if izle and Game.profile.has("village"):
		var r: Dictionary = Missions.story_target_for(0)
		if r.has("pos") and (gor.is_empty() or (gor[-1][0] as Vector3).distance_to(r["pos"]) > 0.5):
			gor.append([r["pos"], String(r["name"]), Time.get_ticks_msec()])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var vid := OS.get_environment("KOY")
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": vid, "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	izle = true
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	var pl = main.player
	var v = Game.village(vid)
	pl.respawn(Progress.home_spawn())
	await get_tree().create_timer(3.0).timeout
	izle = false
	for g in gor:
		print("AKOK %s sorulan t=%d %s %s" % [vid, g[2], g[1], g[0]])
	var kapi = null
	for it in Interact.items:
		if String(it.get("alias", "")) == "academy" and not it.get("interior", false) and Game.to_map(it["pos"]).distance_to(Vector2(v["x"], v["y"])) < 1500.0:
			kapi = it
			print("AKOK %s kapi %s kayit=%s bina=%s" % [vid, it["pos"], it["kind"], str(it.get("bina"))])
	var t: Dictionary = Missions.story_target_for(0)
	if kapi == null:
		print("AKOK HATA %s akademi kapisi yok" % vid)
	else:
		var d: float = (t["pos"] as Vector3).distance_to(kapi["pos"])
		print("AKOK %s %s ok ile kapi arasi %.1f m, dogus %.1f m" % ["OK" if d < 1.0 else "HATA", vid, d, pl.global_position.distance_to(kapi["pos"])])
		var o: Vector3 = kapi["out"] if kapi.get("out") is Vector3 else kapi["pos"]
		var yon: Vector3 = o - kapi["pos"]
		yon.y = 0.0
		Game.world.env.time_of_day = 0.45
		pl.respawn(o + Vector3.UP * 0.5)
		Hud.show_game_hud(false)
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.fov = 60
		cam.current = true
		cam.global_position = kapi["pos"] + yon.normalized() * (float(OS.get_environment("UZAK")) if OS.has_environment("UZAK") else 26.0) + Vector3.UP * 5.0
		cam.look_at(kapi["pos"] + Vector3.UP * 3.0)
		await get_tree().create_timer(3.0).timeout
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/akok_%s.jpg" % vid), 0.9)
	print("AKOK BITTI")
	get_tree().quit()
