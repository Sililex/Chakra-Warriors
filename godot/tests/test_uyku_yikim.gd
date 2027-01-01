extends Node
## Uyuyan ev grubu: uzaktan yıkılınca uyanıp yıkık kalır mı, gidip dönünce de öyle mi, dokunulmayan evler sağlam mı
var main


func _hidden(rec: Dictionary) -> Array:   # [gizli, sağlam, uyuyan]
	var o := [0, 0, 0]
	for e in rec["mm"]:
		if e[0].instance_count == 0:
			o[2] += 1
		elif e[0].get_instance_transform(e[1]).basis.get_scale().x < 0.01:
			o[0] += 1
		else:
			o[1] += 1
	return o


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	for w in 40:
		await get_tree().create_timer(0.5).timeout
		if Interiors.inst.inside != "" and not Interiors.inst.busy and w > 6:
			break
	Hud.close_dialog()
	Interiors.inst.exit()
	await get_tree().create_timer(2.0).timeout
	var v = Game.village("konoha")
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	var cam := Camera3D.new()
	cam.far = 8000.0
	add_child(cam)
	cam.make_current()
	WorldDamage._drain()
	var recs: Array = []
	for k in WorldDamage.hgrid:
		for r in WorldDamage.hgrid[k]:
			if (r["mm"] as Array).size() >= 2 and Vector2(r["pos"].x - c.x, r["pos"].z - c.z).length() < 700.0:
				recs.append(r)
	print("UY ev kaydi ", recs.size())
	var rec: Dictionary = recs[recs.size() / 2]
	var p: Vector3 = rec["pos"]
	# 1) kamera uzakta: grup uyur
	var uzak := p + Vector3(2500, 300, 0)
	cam.look_at_from_position(uzak, p)
	await get_tree().create_timer(3.0).timeout
	print("UY uzakta [gizli, saglam, uyuyan] ", _hidden(rec))
	# 2) uzaktayken yık
	Game.player.respawn(p + Vector3(60, 3, 0))
	await get_tree().create_timer(1.0).timeout
	print("UY darbe oncesi ", _hidden(rec))
	WorldDamage.impact(p + Vector3(0, 3, 0), 6.0, {"dmg": 200.0, "kind": "heavy", "element": ""})
	await get_tree().create_timer(5.0).timeout
	print("UY yikilinca ", _hidden(rec), " durum ", rec.get("state", ""))
	# 3) yaklaş, uzaklaş, yaklaş
	for i in 2:
		cam.look_at_from_position(p + Vector3(45, 28, 45), p)
		await get_tree().create_timer(2.5).timeout
		var bad := 0
		var uy := 0
		for r in recs:
			if r["pos"].distance_to(p) < 70.0 and String(r.get("state", "")) == "":
				var h := _hidden(r)
				bad += h[0]
				uy += h[2]
		print("UY yakin %d: ev " % i, _hidden(rec), " | komsularda gizli %d uyuyan %d" % [bad, uy])
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../_tmp/uy_%d.jpg" % i), 0.92)
		cam.look_at_from_position(uzak, p)
		await get_tree().create_timer(3.0).timeout
	# 4) onarım
	WorldDamage._restore_house(rec)
	cam.look_at_from_position(p + Vector3(45, 28, 45), p)
	await get_tree().create_timer(2.5).timeout
	print("UY onarim ", _hidden(rec))
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../_tmp/uy_2.jpg"), 0.92)
	print("UY bellek %.0f MB" % (RenderingServer.get_rendering_info(5) / 1048576.0))
	# 5) bütün köy yıkılır
	cam.look_at_from_position(uzak, p)
	VillageFall.destroy("konoha", "")
	await get_tree().create_timer(25.0).timeout
	for i in 2:
		cam.look_at_from_position(p + Vector3(45, 28, 45), p)
		await get_tree().create_timer(2.0).timeout
		var t := [0, 0, 0]
		for r in recs:
			var h := _hidden(r)
			for j in 3:
				t[j] += h[j]
		print("UY koy yikik [gizli, saglam, uyuyan] ", t)
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../_tmp/uy_koy%d.jpg" % i), 0.92)
		cam.look_at_from_position(uzak, p)
		await get_tree().create_timer(2.5).timeout
	get_tree().quit()
