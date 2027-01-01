extends Node
## Bütün makamlarda: işi biten sözcü kapıya yürüyor mu, sıradaki kapıdan gelip yerinde duruyor mu (yol, yükseklik, kaybolma yeri).
## KOY=ame,oto ...  Çıktı "KK ...", görüntü _tmp/tokumu/kapi_<ET>.jpg (her köyde 4 kare).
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
	var II: Node = Interiors.inst
	var pr: Dictionary = Game.profile
	pr["rank"] = 6
	pr["level"] = 220
	var pl = Game.player
	pl.rebuild_model()
	Hud.show_game_hud(false)
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 62
	var CP = LazyFx.g("ClanPolitics")
	var CI = LazyFx.g("ClanIssues")
	var yer: Vector3 = pl.global_position
	var kareler: Array = []
	var liste := (OS.get_environment("KOY") if OS.has_environment("KOY") else "konoha,suna,kiri,kumo,iwa,ame,kusa,taki,oto,yu,shimo,tani").split(",")
	for v in liste:
		pr["village"] = v
		Kage.st()["events"] = []
		var cs: Array = CP.clans_of(v)
		for c in cs.slice(0, 4):
			CI.issues(v, c).clear()
			CI.issues(v, c).append({"id": randi(), "t": "sehit", "since": Aging.clock(), "n": 3, "rep": CI._rep_of(v, c)})
		while (Kage.st()["events"] as Array).size() < 4: Kage._gen_event()
		II.enter({"pos": yer, "out": yer, "room": "hokage" if v == "konoha" else "kage", "kind": "enter", "vid": v})
		var t := 0.0
		while (II.inside == "" or II.busy) and t < 15.0: await _w(0.3); t += 0.3
		await _w(1.5)
		Hud.close_dialog()
		var sira: Array = II.items.filter(func(i): return String(i["kind"]) in ["petition", "event_talk"])
		if sira.is_empty():
			print("KK %s: bekleyen yok, klan %d" % [v, cs.size()]); await II.exit(); await _w(0.6); continue
		var it: Dictionary = sira[0]
		var npc = it.get("npc")
		var yr: Vector3 = it.get("orig_pos", it["pos"])
		var kapi: Vector3 = II.office_door
		var s: Vector3 = II.office_seat
		cam.global_position = Vector3(yr.x + 4.5, maxf(yr.y, s.y) + 3.4, yr.z - 5.0)
		cam.look_at(Vector3((yr.x + kapi.x) * 0.5, minf(yr.y, kapi.y + 1.0) + 0.6, lerpf(yr.z, kapi.z, 0.45)))
		cam.current = true
		await _w(0.4)
		if String(it["kind"]) == "petition": CI.audience(it)
		else: LazyFx.g("KageOffice").event_talk(int(it["eid"]), it)
		await _w(0.3)
		Hud.last_options[Hud.last_options.size() - 1]["cb"].call()
		await _w(0.3)
		Hud.close_dialog()
		var once: Array = II.npcs.duplicate()
		var son := Vector3.ZERO
		var ys := [99.0, -99.0]
		var yeni = null
		var yol2 := []
		t = 0.0
		var kare_t := [0.0, 2.0, 7.0, 22.0]
		var ki := 0
		var gitti := -1.0
		while t < 24.0 and not (t > 5.0 and gitti >= 0.0 and yeni != null and is_instance_valid(yeni) and yeni.role == "guard" and ki >= 3):
			if ki < 4 and t >= float(kare_t[ki]):
				ki += 1
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.resize(768, 432)
				kareler.append(im)
			if npc != null and is_instance_valid(npc) and not npc.fading:
				son = npc.global_position
				ys = [minf(ys[0], son.y - II.origin.y), maxf(ys[1], son.y - II.origin.y)]
			elif gitti < 0.0: gitti = t
			if yeni == null:
				for q in II.npcs:
					if is_instance_valid(q) and not q in once: yeni = q; yol2.append([snappedf(t, 0.1), snappedf((q.global_position - yr).length(), 0.1), snappedf(q.global_position.y - II.origin.y, 0.01)])
			elif is_instance_valid(yeni) and yol2.size() < 60:
				yol2.append([snappedf(t, 0.1), snappedf((yeni.global_position - yr).length(), 0.1), snappedf(yeni.global_position.y - II.origin.y, 0.01)])
			await _w(0.5); t += 0.5
		while ki < 4:
			ki += 1
			await RenderingServer.frame_post_draw
			var im2 := get_viewport().get_texture().get_image()
			im2.resize(768, 432)
			kareler.append(im2)
		print("KK %s: yer y %.2f kapı uzaklığı %.1f | çıkan: %.1f sn sonra yok, son yerinin kapıya uzaklığı %.1f, y %.2f..%.2f | giren: %s" % [v, yr.y - II.origin.y, Vector2(yr.x - kapi.x, yr.z - kapi.z).length(), gitti, Vector2(son.x - kapi.x, son.z - kapi.z).length(), ys[0], ys[1], "YOK" if yol2.is_empty() else str(yol2.slice(0, 1) + yol2.slice(yol2.size() / 3, yol2.size() / 3 + 1) + [yol2.back()])])
		pl.cam.current = true
		await II.exit()
		await _w(0.6)
	var sat := ceili(kareler.size() / 4.0)
	var W := Image.create(768 * 4, 432 * maxi(sat, 1), false, Image.FORMAT_RGB8)
	for i in kareler.size():
		var im: Image = kareler[i]
		im.convert(Image.FORMAT_RGB8)
		W.blit_rect(im, Rect2i(0, 0, 768, 432), Vector2i(768 * (i % 4), 432 * (i / 4)))
	W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/kapi_%s.jpg" % (OS.get_environment("ET") if OS.has_environment("ET") else "x")), 0.86)
	print("KK BITTI")
	get_tree().quit()
