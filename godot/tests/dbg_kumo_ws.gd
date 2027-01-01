extends Node
## Kumo duvar merdivenleri (2026-12-21): her merdiven dışarıdan iki görüntü + oyuncu alt sahanlıktan tepeye yürür mü
## (kumo_geo.json ws: land -> top; yürüme a0 -> a1 yayı boyunca, her adımda merdiven yönüne). _tmp/vadi/kumo_ws/
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.42
	for i in 10:   # yeni oyun evin içinde başlar: önce dışarı
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	await main.fast_travel("kumo")
	await _w(8.0)
	var KB = Game.kumo_bl
	var O: Vector3 = KB.O
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/kumo_plan.json"))
	var G: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/kumo_geo.json"))
	var N := {}
	for n in P["needles"]:
		N[n["id"]] = n
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/vadi/kumo_ws"))
	var pl = main.player
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 62.0
	get_tree().current_scene.add_child(cam)
	for i in P["ws"].size():
		var w: Dictionary = P["ws"][i]
		var g: Dictionary = G["ws"][i]
		var n: Dictionary = N[w["n"]]
		var c := O + Vector3(float(n["x"]), 0, float(n["z"]))
		var am := (float(w["a0"]) + float(w["a1"])) / 2.0
		var ym := O.y + (float(w["y0"]) + float(w["y1"])) / 2.0
		var r := float(n["r"])
		# görüntü: dışarıdan iki uzaklık
		pl.global_position = O + Vector3(g["land"][0], g["land"][1] + 0.5, g["land"][2])
		await _w(2.0)
		for j in (0 if OS.get_environment("KOPRU") == "1" else 2):
			var dd: float = [r + 40.0, r + 16.0][j]
			var dh: float = [6.0, 14.0][j]
			cam.global_position = c + Vector3(cos(am), 0, sin(am)) * dd + Vector3.UP * (ym - c.y + dh)
			cam.look_at(c + Vector3(cos(am), 0, sin(am)) * r + Vector3.UP * (ym - c.y))
			cam.make_current()
			Hud.visible = false
			await _w(1.0)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/kumo_ws/%s_%d.png" % [w["n"], j])
		cam.clear_current()
		Hud.visible = true
		# yürüme: alt sahanlıktan başla, her 0.25 sn yayın teğetine dön (dir yönü), en çok 60 sn
		pl.global_position = O + Vector3(g["land"][0], g["land"][1] + 1.2, g["land"][2])
		var lp: Vector3 = pl.global_position
		var dis := Vector3(lp.x - c.x, 0, lp.z - c.z).normalized()
		var kd := dis
		for L in G["links"]:   # bu sahanlığa gelen köprünün yönü
			var e0 := O + Vector3(L["p0"][0], L["p0"][1], L["p0"][2])
			var e1 := O + Vector3(L["p1"][0], L["p1"][1], L["p1"][2])
			var l0 := O + Vector3(g["land"][0], g["land"][1], g["land"][2])
			if e0.distance_to(l0) < 1.0:
				kd = Vector3(e1.x - e0.x, 0, e1.z - e0.z).normalized()
			elif e1.distance_to(l0) < 1.0:
				kd = Vector3(e0.x - e1.x, 0, e0.z - e1.z).normalized()
		var spq := get_viewport().get_world_3d().direct_space_state
		var olc := ""
		for d_ in [3.0, 1.0, 0.3, -0.3, -1.0, -2.0]:
			var q_: Vector3 = lp + kd * d_
			if d_ == -2.0:
				q_ = lp - dis * 1.6
			var rq_ := PhysicsRayQueryParameters3D.create(q_ + Vector3.UP * 3.0, q_ - Vector3.UP * 6.0)
			var h_ := spq.intersect_ray(rq_)
			olc += " %+.1f:%s" % [d_, ("%.2f %s" % [(h_["position"] as Vector3).y - lp.y, String((h_["collider"] as Node).name).substr(0, 18)]) if not h_.is_empty() else "yok"]
		print("KUMOWS   zemin (köprü + / sahanlık -) y0'a göre:", olc)
		var l0 := O + Vector3(g["land"][0], g["land"][1], g["land"][2])
		pl.global_position = l0 + kd * 6.0 + Vector3.UP * 1.0   # köprü üstünden gel: köprü -> sahanlık -> merdiven
		pl.velocity = Vector3.ZERO
		await _w(0.8)
		Input.action_press("forward")
		var tk := 0.0
		for hedef in [l0 - kd * 0.8, l0 - dis * 1.7]:
			while tk < 8.0 and Vector2(pl.global_position.x - hedef.x, pl.global_position.z - hedef.z).length() > 0.6:
				var dd := Vector3(hedef.x - pl.global_position.x, 0, hedef.z - pl.global_position.z).normalized()
				pl.yaw = rad_to_deg(atan2(-dd.x, -dd.z))
				await _w(0.1)
				tk += 0.1
		Input.action_release("forward")
		print("KUMOWS   kopru->sahanlik %s %.1f sn y=%.1f" % ["OK" if tk < 8.0 else "GECEMEDI", tk, pl.global_position.y - O.y])
		if OS.get_environment("KOPRU") == "1":
			var sq := get_viewport().get_world_3d().direct_space_state
			var pp: Vector3 = pl.global_position
			var fw := Vector3(-sin(deg_to_rad(pl.yaw)), 0, -cos(deg_to_rad(pl.yaw)))
			var s2 := "KUMOWS   bitis l0farki=%s ileri=%s" % [str((pp - l0).snapped(Vector3.ONE * 0.01)), str(fw.snapped(Vector3.ONE * 0.01))]
			for hh in [0.05, 0.3, 0.6, 1.0, 1.5, 1.9]:
				var rq := PhysicsRayQueryParameters3D.create(pp + Vector3.UP * hh, pp + Vector3.UP * hh + fw * 1.2)
				rq.exclude = [pl.get_rid()]
				var hh_ := sq.intersect_ray(rq)
				s2 += " | h%.2f:%s" % [hh, ("%.2f %s n=%s" % [(hh_["position"] as Vector3).distance_to(pp + Vector3.UP * hh), String((hh_["collider"] as Node).name).substr(0, 14), str((hh_["normal"] as Vector3).snapped(Vector3.ONE * 0.1))]) if not hh_.is_empty() else "-"]
			for d2 in [0.0, 0.4, 0.8, 1.2]:
				var qq: Vector3 = pp + fw * d2
				var rq2 := PhysicsRayQueryParameters3D.create(qq + Vector3.UP * 2.5, qq - Vector3.UP * 4.0)
				rq2.exclude = [pl.get_rid()]
				var h2 := sq.intersect_ray(rq2)
				s2 += " | z%.1f:%s" % [d2, ("%.2f %s" % [(h2["position"] as Vector3).y - pp.y, String((h2["collider"] as Node).name).substr(0, 14)]) if not h2.is_empty() else "-"]
			Input.action_press("forward")
			await _w(0.3)
			for ci in pl.get_slide_collision_count():
				var kc: KinematicCollision3D = pl.get_slide_collision(ci)
				s2 += " || carp %s n=%s rel=%s" % [String((kc.get_collider() as Node).name).substr(0, 14), str(kc.get_normal().snapped(Vector3.ONE * 0.01)), str((kc.get_position() - pl.global_position).snapped(Vector3.ONE * 0.01))]
			Input.action_release("forward")
			s2 += " yaricap=%s" % str((pl.get_child(0) as CollisionShape3D).shape.get("radius") if pl.get_child(0) is CollisionShape3D else "?")
			print(s2)
			continue
		var RS := Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length()
		var top := O + Vector3(g["top"][0], g["top"][1], g["top"][2])
		var dr := float(w["dir"])
		var best := 1e9
		var t := 0.0
		var stuck := 0.0
		var last: Vector3 = pl.global_position
		var ok := false
		Input.action_press("forward")
		while t < 60.0:
			var p: Vector3 = pl.global_position
			var a := atan2(p.z - c.z, p.x - c.x)
			var ic := Vector3(c.x - p.x, 0, c.z - p.z).normalized()
			var spc := get_viewport().get_world_3d().direct_space_state
			var rq0 := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.3, p + Vector3.UP * 1.3 + ic * 8.0)
			rq0.exclude = [pl.get_rid()]
			var h0 := spc.intersect_ray(rq0)
			var dw := 8.0 if h0.is_empty() else (h0["position"] as Vector3).distance_to(p + Vector3.UP * 1.3)
			var tg := (Vector3(-sin(a), 0, cos(a)) * dr + ic * clampf((dw - 1.5) * 0.7, -0.8, 0.8)).normalized()   # kaya duvarını 1.5 m'de izle
			if p.y > O.y + float(w["y1"]) - 0.8:   # tepe hizasına geldi: merkeze doğru gir
				tg = Vector3(c.x - p.x, 0, c.z - p.z).normalized()
			pl.yaw = rad_to_deg(atan2(-tg.x, -tg.z))
			await _w(0.25)
			t += 0.25
			best = minf(best, pl.global_position.distance_to(top))
			if pl.global_position.y > O.y + float(w["y1"]) - 0.5 and Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length() < r * 0.8:
				ok = true
				break
			if pl.global_position.distance_to(last) < 0.3:
				stuck += 0.25
				if stuck > 2.5:
					var sp := get_viewport().get_world_3d().direct_space_state
					for hh in [0.15, 0.4, 0.9, 1.6]:
						var q0: Vector3 = pl.global_position + Vector3.UP * hh
						var rq := PhysicsRayQueryParameters3D.create(q0, q0 + tg * 1.5)
						rq.exclude = [pl.get_rid()]
						var hit := sp.intersect_ray(rq)
						if not hit.is_empty():
							var co: Object = hit["collider"]
							var nm := String(co.name) if co is Node else str(co)
							var par := String((co as Node).get_parent().name) if co is Node and (co as Node).get_parent() else ""
							print("KUMOWS   engel h=%.2f uzak=%.2f %s / %s normal=%s" % [hh, (hit["position"] as Vector3).distance_to(q0), nm, par, str((hit["normal"] as Vector3).snapped(Vector3.ONE * 0.01))])
					print("KUMOWS   yerde=%s hiz=%s tg=%s" % [pl.is_on_floor(), str(pl.velocity.snapped(Vector3.ONE * 0.01)), str(tg.snapped(Vector3.ONE * 0.01))])
					break
			else:
				stuck = 0.0
			last = pl.global_position
		Input.action_release("forward")
		var q: Vector3 = pl.global_position
		print("KUMOWS %s %s yuk=%.1f/%.1f..%.1f sure=%.1f tepe_uzak=%.1f konum=%s" % ["OK " if ok else "TAKILDI", w["n"], q.y - O.y, float(w["y0"]), float(w["y1"]), t, best, str((q - O).snapped(Vector3.ONE * 0.1))])
		if not ok:
			cam.global_position = q + Vector3(cos(atan2(q.z - c.z, q.x - c.x)), 0, sin(atan2(q.z - c.z, q.x - c.x))) * 9.0 + Vector3.UP * 4.0
			cam.look_at(q + Vector3.UP)
			cam.make_current()
			await _w(1.0)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/kumo_ws/%s_takildi.png" % w["n"])
			cam.clear_current()
	print("KUMOWS_BITTI")
	get_tree().quit()
