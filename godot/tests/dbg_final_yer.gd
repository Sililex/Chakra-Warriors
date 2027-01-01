extends Node
## Chūnin finali (Konoha): saha ortası, seyirci tribünde mi, rakip sahada mı; alandakilere "Kendini tanıt" (çökme denetimi). Görüntü: _tmp/sinav/final_*.jpg
var main: Node


func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("D:/Naruto 3D Game/_tmp/sinav/final_%s.jpg" % ad, 0.88)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	main.world.env.time_of_day = 0.45
	Game.profile["level"] = 40
	Game.profile["rank"] = 1
	var E = ChuninExam
	E.host = "konoha"
	Game.profile["active_mission"] = {"exam": "chunin", "title": "Chūnin Sınavı", "rank": "C"}
	var sp: Vector3 = E.stadium_pos()
	print("FINAL orta ", sp.round(), " köke göre ", (sp - Game.konoha_bl.O).round())
	E.st = {"written": 7, "forest_days": 2.0, "prelim_wins": 2, "final_wins": 0, "jutsu": {}, "kawarimi": 0, "hp_lost": 0.0, "invasion": false, "mates_alive": 2, "w_ok": true}
	var fl: Array = E._field()
	var al := []
	for t in fl:
		if t is Dictionary and t.has("people"):
			al.append_array(t["people"])
	print("FINAL aday kaydı ", fl.size(), " ", typeof(fl[0]) if not fl.is_empty() else -1)
	var fr := []
	for q in fl:
		fr.append(q[0])
	print("FINAL örnek aday ", fr[0].keys() if not fr.is_empty() else "yok")
	E.st["finalists"] = fr.slice(0, 3)
	main.player.respawn(sp + Vector3(0, 0.5, 60))
	E.stage = 4
	await get_tree().create_timer(2.5).timeout
	print("FINAL dışarıda aşama ", E.stage, " (4 olmalı)")
	main.player.respawn(sp + Vector3(0, 0.5, 20))
	await get_tree().create_timer(2.5).timeout
	print("FINAL sahada aşama ", E.stage, " (5 olmalı)")
	Hud.close_dialog()
	# tribün kesiti: ortadan dışarı doğru, 5 yönde çarpışma yüksekliği
	for ac in [0.0, 0.7, 1.6, 2.9, 4.4]:
		var sr := ""
		for ri in range(34, 60):
			var q := sp + Vector3(sin(ac), 0, cos(ac)) * float(ri)
			var hh := get_viewport().world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 17.5, q - Vector3.UP * 3.0, 1))
			sr += " %d:%s" % [ri, "-" if hh.is_empty() else "%.1f" % (hh["position"].y - sp.y)]
		print("FINAL kesit %.1f%s" % [ac, sr])
	var sey: Array = Exams.nodes.filter(func(q): return is_instance_valid(q) and q is Villager)
	var kot := {}
	for q in sey:
		var ry := PhysicsRayQueryParameters3D.create(q.global_position + Vector3.UP * 1.2, q.global_position - Vector3.UP * 3.0, 1)
		var h := get_viewport().world_3d.direct_space_state.intersect_ray(ry)
		var fk: String = "basamak yok" if h.is_empty() else ("tamam" if absf(q.global_position.y - h["position"].y) < 0.35 else "havada/gömülü %.1f" % (q.global_position.y - h["position"].y))
		kot[fk] = int(kot.get(fk, 0)) + 1
	print("FINAL seyirci ", sey.size(), " ", kot)
	await _cek("seyirci")
	E._next_final()
	await get_tree().create_timer(1.5).timeout
	Hud.close_dialog()
	var e = E.st.get("duel")
	if e != null and is_instance_valid(e):
		var d := Vector2(e.global_position.x - sp.x, e.global_position.z - sp.z).length()
		print("FINAL rakip ortadan ", snappedf(d, 0.1), " m, yerden ", snappedf(e.global_position.y - Game.ground_height(e.global_position.x, e.global_position.z), 0.1), " oyuncu ortadan ", snappedf(Vector2(main.player.global_position.x - sp.x, main.player.global_position.z - sp.z).length(), 0.1))
	await _cek("mac")
	var km := Camera3D.new()
	get_tree().current_scene.add_child(km)
	km.fov = 50.0
	km.global_position = sp + Vector3(0, 7.0, -20)
	km.look_at(sp + Vector3(28, 11.5, 30))
	km.make_current()
	Hud.visible = false
	await get_tree().create_timer(0.6).timeout
	await _cek("tribun")
	for q in sey.slice(0, 6):
		if not is_instance_valid(q):
			print("FINAL seyirci silinmiş")
			continue
		var ms: Array = q.find_children("*", "MeshInstance3D", true, false)
		print("FINAL kişi ortadan ", snappedf(Vector2(q.global_position.x - sp.x, q.global_position.z - sp.z).length(), 0.1), " kot ", snappedf(q.global_position.y - sp.y, 0.1), " görünür ", q.is_visible_in_tree(), " model ", q.model != null and q.model.is_visible_in_tree(), " ağ ", ms.size(), " görünen ağ ", ms.filter(func(z): return z.is_visible_in_tree()).size(), " menzil ", ms.map(func(z): return z.visibility_range_end).max() if not ms.is_empty() else -1)
	km.global_position = sp + Vector3(-22, 26, 34)
	km.look_at(sp + Vector3(0, 1, -4))
	await get_tree().create_timer(0.6).timeout
	await _cek("ustten")
	var trb: Array = Exams.nodes.filter(func(q): return is_instance_valid(q) and q.get("kisi") != null)
	km.global_position = sp + Vector3(0, 9.0, 0)
	km.look_at(sp + Vector3(30, 13.0, 0))
	await _cek("yakin")
	for tur in 2:
		for ac in [true, false]:
			for q in trb:
				q.visible = ac
			await get_tree().create_timer(0.8).timeout
			var n0 := Engine.get_frames_drawn()
			var z0 := Time.get_ticks_msec()
			await get_tree().create_timer(2.5).timeout
			print("TRIBUN FPS kalabalık ", "açık " if ac else "kapalı ", snappedf((Engine.get_frames_drawn() - n0) * 1000.0 / (Time.get_ticks_msec() - z0), 0.1), " ekran ", get_viewport().get_visible_rect().size)
	for q in trb:
		q.visible = true
	for q in sey.slice(0, 4):
		var o: Array = LazyFx.g("Friends").options_for(q)
		print("FINAL tanış ", q.role, " ", o.map(func(z): return z.get("label")))
		for z in o:
			if String(z.get("label", "")).begins_with("Kendini"):
				z["cb"].call()
				await get_tree().create_timer(0.7).timeout
				Hud.close_dialog()
	var say := 0
	for q in get_tree().get_nodes_in_group("villagers"):
		if say < 5 and q is Villager and is_instance_valid(q):
			for z in LazyFx.g("Friends").options_for(q):
				if String(z.get("label", "")).begins_with("Kendini"):
					z["cb"].call()
					say += 1
					await get_tree().create_timer(0.5).timeout
					Hud.close_dialog()
					break
	print("FINAL tanışılan ", say, " çökme yok")
	get_tree().quit()
