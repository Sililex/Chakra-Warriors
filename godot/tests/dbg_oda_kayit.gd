extends Node
## Kodla kurulan odaların kaydı: her kapının odası bir kez kurulur, parçaları _tmp/oda/<ad>.bin (+ .json) olur; Blender (plan/blender/oda/oda.py) okur.
## FOTO=1: aynı odaların oyundaki görüntüsü -> _tmp/oda/foto_<etiket>_<ad>.jpg (ETIKET). SADECE=ad parçaları (virgüllü) süzer.
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	for i in 300:
		await get_tree().process_frame
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	Hud.close_dialog()
	var I: Node = Interiors.inst
	var L := []
	var gor := {}
	for it in Interact.items:
		if String(it.get("kind", "")) != "enter" or not it.has("room"):
			continue
		I.door = it
		var v: String = I._door_vid()
		var a := "%s|%s|%d" % [v, it["room"], int(it.get("seed", 0))]
		if not gor.has(a):
			gor[a] = true
			L.append(it)
	for v in Progress.HOME_VILLAGES.keys():   # bina içinden geçilen odalar: konsey, zirve; hücre
		for r in ["kage", "konsey", "zirve", "hospital", "tailor", "weapon_shop", "pharmacy", "teahouse", "inn", "secret_hq", "gamble", "prison_cell"]:
			if not gor.has("%s|%s|0" % [v, r]):
				gor["%s|%s|0" % [v, r]] = true
				L.append({"room": r, "vid": v, "pos": Game.player.global_position, "out": Game.player.global_position, "ek": true})
	for r in ["rogue_hideout", "akatsuki_cave", "snake_lab", "hozuki_keep", "summit", "naka_shrine"]:
		var var_mi := false
		for g in gor:
			var_mi = var_mi or String(g).split("|")[1] == r
		if not var_mi:
			L.append({"room": r, "vid": "", "pos": Game.player.global_position, "out": Game.player.global_position, "ek": true})
	print("ODA kapı ", L.size())
	var sz := OS.get_environment("SADECE").split(",", false)
	I._no_people = true
	for it in L:
		var kind := String(it["room"])
		I.door = it
		var op: Vector3 = it.get("out", it["pos"])
		I.origin = Vector3(op.x, Game.terrain_height(op.x, op.z) + I.ALT, op.z)
		var ad: String = I.oda_ad(kind)
		if not sz.is_empty() and not Array(sz).any(func(q): return ad.contains(q)):
			continue
		MB.kayit = true
		var t0 := Time.get_ticks_usec()
		I._no_people = true
		I._build(kind, int(it.get("seed", 0)))
		var ms := (Time.get_ticks_usec() - t0) / 1000.0
		MB.kayit = false
		var bl: bool = I._bl_room_ad(kind) != ""
		print("ODA %s %s köşe %d parça %d ışık %d kurulum %.0f ms imza %s%s" % [ad, "MODELLİ" if bl else "KOD", I.mb.verts.size(), I.mb.parca.size(), I.glow_mb.verts.size(), ms, I.oda_imza(), " ek" if it.get("ek", false) else ""])
		if not bl and OS.get_environment("FOTO") == "":
			_yaz(ad, I)
		if OS.get_environment("FOTO") != "":
			await _foto(ad, I)
		await get_tree().process_frame
	print("ODA BITTI")
	get_tree().quit()


func _yaz(ad: String, I: Node) -> void:
	var y := ProjectSettings.globalize_path("res://").path_join("../_tmp/oda/" + ad)
	var f := FileAccess.open(y + ".bin", FileAccess.WRITE)
	var h := {"imza": I.oda_imza(), "origin": [I.origin.x, I.origin.y, I.origin.z], "mb": [I.mb.verts.size(), I.mb.idx.size()], "isik": [I.glow_mb.verts.size(), I.glow_mb.idx.size()], "parca": []}
	for m in [I.mb, I.glow_mb]:
		var v := PackedVector3Array()
		v.resize(m.verts.size())
		for i in v.size():
			v[i] = m.verts[i] - I.origin
		f.store_buffer(v.to_byte_array())
		f.store_buffer(m.normals.to_byte_array())
		f.store_buffer(m.colors.to_byte_array())
		f.store_buffer(m.uvs.to_byte_array())
		f.store_buffer(m.idx.to_byte_array())
	f.close()
	for p in I.mb.parca:
		var q: Array = p.duplicate()
		q[12] -= I.origin.x
		q[13] -= I.origin.y
		q[14] -= I.origin.z
		h["parca"].append(q)
	var g := FileAccess.open(y + ".json", FileAccess.WRITE)
	g.store_string(JSON.stringify(h))
	g.close()


func _foto(ad: String, I: Node) -> void:
	I.inside = String(I.door["room"])
	I._teleport(I.origin + Vector3(0, 0.05, -2.4), 0.0)
	for i in 40:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/oda/foto_%s_%s.jpg" % [OS.get_environment("ETIKET"), ad]), 0.88)
