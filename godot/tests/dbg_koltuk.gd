extends Node
## Kage koltuğunda oturuş: bütün makamlar, önden-yandan + yandan (TEST_ALANI=1). ESKI=1 -> ayak uydurması açık (eski hâl)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": OS.get_environment("CINS") if OS.has_environment("CINS") else "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	var MIS := OS.has_environment("MIS")   # misafir: koltukta köyün kendi lideri
	pr["rank"] = 2 if MIS else 6
	var pl = Game.player
	pl.rebuild_model()
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 42
	Hud.show_game_hud(false)
	var liste := (OS.get_environment("KOY") if OS.has_environment("KOY") else "konoha,suna,kiri,kumo,iwa,ame,kusa,taki,oto,yu,shimo,tani").split(",")
	var kareler: Array = []
	var yer: Vector3 = pl.global_position
	for v in liste:
		if not MIS: pr["village"] = v
		Interiors.inst.enter({"pos": yer, "out": yer, "room": "hokage" if v == "konoha" else "kage", "kind": "enter", "vid": v})
		var t := 0.0
		while (Interiors.inst.inside == "" or Interiors.inst.busy) and t < 12.0: await _w(0.3); t += 0.3
		await _w(1.0)
		Hud.close_dialog()
		var II = Interiors.inst
		if II.office_seat == Vector3.INF: print("KO makam yok ", v); await II.exit(); continue
		var s: Vector3 = II.office_seat
		if II.office_yer > 0.0:
			var say := {}
			for mi in II.room.find_children("*", "MeshInstance3D", true, false):
				if mi.mesh == null: continue
				for si in mi.mesh.get_surface_count():
					for vx in (mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
						var w: Vector3 = mi.global_transform * vx - s
						if Vector2(w.x, w.z).length() < 0.42 and w.y > -0.3 and w.y < 0.3:
							var an := "%s y=%.2f" % [mi.name, snappedf(w.y, 0.05)]
							say[an] = int(say.get(an, 0)) + 1
			print("KO minder ", v, " ", say, " oda y ", s.y - II.origin.y)
		if MIS:
			await _w(2.5)
		else:
			LazyFx.g("KageOffice").desk_sit(false)
			await _w(2.2)
		var sk: Skeleton3D = pl.model.skel
		var k := func(b: String) -> Vector3: return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b))).origin - s
		print("KO %s kalça %s diz %s ayak %s baş %s" % [v, k.call("Hips"), k.call("LeftLowerLeg"), k.call("LeftFoot"), k.call("Head")])
		for a in [Vector3(1.7, 1.75, 2.6), Vector3(2.3, 1.0, 0.25), Vector3.ZERO]:
			if a == Vector3.ZERO:
				if MIS: continue
				pl.cam.current = true   # oyuncunun gerçek kamerası
			else:
				cam.global_position = s + a
				cam.look_at(s + Vector3(0, 0.72, 0))
				cam.current = true
			await _w(0.35)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.resize(768, 432)
			kareler.append(im)
		if not MIS: LazyFx.g("KageOffice").stand()
		pl.cam.current = true
		await _w(0.4)
		print("KO kalktı ayak uydurma ", pl.model.overlay.foot_ik, " model ", pl.model.position)
		await II.exit()
		await _w(0.6)
	var sut := 4 if MIS else 6
	var sat := ceili(kareler.size() / float(sut))
	var W := Image.create(768 * sut, 432 * maxi(sat, 1), false, Image.FORMAT_RGB8)
	for i in kareler.size():
		var im: Image = kareler[i]
		im.convert(Image.FORMAT_RGB8)
		W.blit_rect(im, Rect2i(0, 0, 768, 432), Vector2i(768 * (i % sut), 432 * (i / sut)))
	W.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/koltuk_%s.jpg" % (OS.get_environment("ET") if OS.has_environment("ET") else "x"), 0.88)
	print("KO BITTI")
	get_tree().quit()
