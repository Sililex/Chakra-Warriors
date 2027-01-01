extends Node
## Bebek bakıcılığı / öğrenci adımı: çocuk evin içine kurulursa yaklaşınca dışarı çıkıyor mu, top ve çocuk duvardan geçiyor mu
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var pl = main.player
	var vid := "konoha"
	var v = Game.village(vid)
	var space = pl.get_world_3d().direct_space_state
	# evlerin içi: açık nokta sayılmayan, üstü kapalı yerler
	var ic := []
	for k in 6000:
		var a := randf() * TAU
		var d := float(v["r"]) * randf_range(0.15, 0.5)
		var q: Vector3 = Game.from_map(Vector2(v["x"] + cos(a) * d, v["y"] + sin(a) * d))
		q.y = Game.ground_height(q.x, q.z)
		var h = space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 40.0, q + Vector3.UP * 2.6, 1))
		if not h.is_empty() and h["position"].y > q.y + 3.0 and not Missions._og_ok(q, space):
			ic.append(q)
		if ic.size() >= 3: break
	print("TARO ev içi nokta %d" % ic.size())
	for i in ic.size():
		var kidn = Missions._npc("cocuk%d" % i, "Akademi Öğrencisi Taro", "kid")
		var mq = Game.to_map(ic[i])
		pl.respawn(Missions.open_ground(ic[i] + Vector3(150, 0, 0)))
		Missions.accept({"title": "Deneme %d" % i, "rank": "A", "village": vid, "brief": "x", "giver": "x", "steps": [
			{"kind": "babysit", "at": [mq.x, mq.y], "npc": kidn, "time": 60.0, "text": "Akademi öğrencilerine göz kulak ol (60 sn)."},
			{"kind": "goto", "at": [mq.x, mq.y], "r": 2.0, "name": "x", "text": "son"}]})
		await _w(0.5)
		Hud.close_dialog()
		var kid = Missions.npcs["cocuk%d" % i]
		kid.global_position = ic[i]   # evler yüklü değilken olan durum
		await _w(0.6)
		print("TARO %d uzakta: içeride %s mod %s" % [i, str(not Missions._og_ok(kid.global_position, space)), kid.mode])
		var yan: Vector3 = Missions.open_ground(ic[i], 25.0)
		pl.respawn(Missions.open_ground(yan + Vector3(5, 0, 0)))
		await _w(1.0)
		var ilk := Missions._og_ok(kid.global_position, space)
		var gecti := 0; var kapali := 0; var n := 0; var vurus := 0
		var onc: Vector3 = kid.global_position
		var bt := 0.0
		while bt < 14.0:
			await _w(0.1); bt += 0.1
			pl.hp = pl.max_hp
			if not is_instance_valid(kid): break
			var yol := PhysicsRayQueryParameters3D.create(onc + Vector3.UP * 0.6, kid.global_position + Vector3.UP * 0.6, 1)
			if onc.distance_to(kid.global_position) > 0.05 and not MissionWork.inst._kid_duvar(yol.from, yol.to).is_empty(): gecti += 1
			onc = kid.global_position
			n += 1
			var up = space.intersect_ray(PhysicsRayQueryParameters3D.create(onc + Vector3.UP * 0.6, onc + Vector3.UP * 40.0, 1))
			if not up.is_empty() and not (up["collider"] is CharacterBody3D): kapali += 1
			var it = MissionWork.inst.kid_play.get("it", {})
			if it.size() > 0 and String(it.get("work", "")) == "ball" and float(MissionWork.inst.kid_play["t"]) > 1.2:
				MissionWork.inst.kid_play["it"] = {}
				vurus += 1
				MissionWork.inst._act_ball(it)
		print("TARO %d %s yaklaşınca açıkta %s | vuruş %d, duvardan geçme %d, üstü kapalı kare %d/%d, mesafe %.1f, kalan %s" % [i, "OK" if ilk and gecti == 0 else "HATA", str(ilk), vurus, gecti, kapali, n, kid.global_position.distance_to(pl.global_position), Hud.get("objective_text") if "objective_text" in Hud else ""])
		pl.cam.current = true
		pl.yaw = rad_to_deg(atan2(-(kid.global_position.x - pl.global_position.x), -(kid.global_position.z - pl.global_position.z)))
		await _w(0.3)
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/mezun/taro_%d.jpg" % i, 0.85)
		Missions.abandon()
		await _w(0.5)
		Hud.close_dialog()
	print("TARO BITTI")
	get_tree().quit()
