extends Node
## Kuyruklu canavarların inleri yeni haritada (liste 48): her inin zemini, suyu, en yakın köy; canavar doğuyor mu, zemine basıyor mu; görüntü.
## Gerçek dünya. SADECE=kurama,... FOTO=0 -> yalnız ölçüm. Çıktı "BI ...", _tmp/tokumu/bi_<ad>.jpg
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	Hud.show_game_hud(false)
	Game.profile["level"] = 150
	var pl = Game.player
	var TB = TailedBeasts
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 55
	cam.far = 6000
	var liste: Array = Array(OS.get_environment("SADECE").split(",")) if OS.has_environment("SADECE") else TB.LAIRS.keys()
	for id in liste:
		var l: Vector2 = TB.LAIRS[id]
		var p: Vector3 = Game.from_map(l)
		var g := Game.ground_height(p.x, p.z)
		var yak := ["", 1e9]
		for v in Game.world_info.get("villages", []):
			var gv: Dictionary = Game.village(String(v["id"]))
			if gv.has("x"):
				var dd := l.distance_to(Vector2(gv["x"], gv["y"]))
				if dd < float(yak[1]): yak = [v["id"], dd]
		var hs := []
		var su := 0
		for k in 24:
			var a := TAU * k / 24.0
			for r in [40.0, 120.0]:
				var q := p + Vector3(cos(a) * r, 0, sin(a) * r)
				hs.append(Game.ground_height(q.x, q.z) - g)
				if Game.islak(q.x, q.z): su += 1
		print("BI %s harita %s zemin %.1f su %s, çevrede ıslak %d/48, yükselti farkı %.1f..%.1f, en yakın köy %s %.0f m, durum %s" % [id, l, g, Game.islak(p.x, p.z), su, hs.min(), hs.max(), yak[0], yak[1], TB.beast_state(id)])
		if OS.get_environment("FOTO") == "0": continue
		TB.beasts()[id]["state"] = "wild"
		var uz := p + Vector3(150, 0, 60)
		uz.y = Game.ground_height(uz.x, uz.z) + 1.0
		pl.global_position = uz
		pl.set_meta("god", true)
		var t := 0.0
		while not (TB.spawned.has(id) and is_instance_valid(TB.spawned[id])) and t < 12.0: await _w(0.5); t += 0.5
		await _w(7.0)
		var b = TB.spawned.get(id)
		if b == null or not is_instance_valid(b):
			print("BI %s DOĞMADI durum %s oyuncu %s ine %.0f durdu %s oda %s sakin %s tut %s" % [id, TB.beast_state(id), pl.global_position.round(), Game.to_map(pl.global_position).distance_to(l), get_tree().paused, Interiors.inst.inside, Missions.quiet(), TB._lair_hold]); continue
		var bp: Vector3 = b.global_position
		print("BI %s doğdu %.1f sn, ine uzaklık %.0f, ayak-zemin %.1f, su üstünde %s, saldırgan %s, can %.0f" % [id, t, Vector2(bp.x - p.x, bp.z - p.z).length(), bp.y - Game.ground_height(bp.x, bp.z), Game.islak(bp.x, bp.z), b.aggro, b.hp])
		pl.global_position = uz
		pl.hp = pl.max_hp
		var kp := bp + Vector3(110, 0, 70)
		kp.y = maxf(Game.ground_height(kp.x, kp.z) + 14.0, bp.y + 22.0)
		cam.global_position = kp
		cam.look_at(bp + Vector3(0, 18, 0))
		cam.current = true
		await _w(1.2)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(1280, 720)
		im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/bi_%s.jpg" % id), 0.86)
		pl.cam.current = true
	print("BI BITTI")
	get_tree().quit()
func _process(_d: float) -> void:
	if is_instance_valid(Game.player): Game.player.hp = Game.player.max_hp   # canavar fotodan once yere sermesin
