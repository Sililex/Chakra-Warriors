extends Node
## Bütün köylerin kapıları: noktaya git, F'nin bu kapıyı seçtiğini doğrula, gir, içeriyi say, çık, dışarıda sıkışıyor mu bak. KV=köy,köy ; SS=1 her oda türünden görüntü
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _kapali(p: Vector3) -> int:
	var sp: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var n := 0
	for i in 8:
		var a := TAU * i / 8.0
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.UP * 0.9 + Vector3(sin(a), 0, cos(a)) * 1.3, 1)
		q.exclude = [main.player.get_rid()]
		if not sp.intersect_ray(q).is_empty():
			n += 1
	return n

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	var top := [0, 0]
	var odalar := {}
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for b in 80:
			await _w(1.0)
			if vid == "konoha" and b > 12:
				break
			if vid == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
				break
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(10.0)
		var L := Interact.items.filter(func(it): return String(it.get("kind", "")) == "enter" and not it.get("interior", false) and Vector2(it["pos"].x - c.x, it["pos"].z - c.z).length() < float(v["r"]) * 1.1)
		var say := {}
		for it in Interact.items:
			if Vector2(it["pos"].x - c.x, it["pos"].z - c.z).length() < float(v["r"]) * 1.1:
				say[String(it.get("kind", ""))] = int(say.get(String(it.get("kind", "")), 0)) + 1
		print("KAPI_KOY %s kapı %d noktalar %s" % [vid, L.size(), say])
		for it in L:
			var oda := String(it.get("room", "?"))
			var p: Vector3 = it["pos"]
			pl.global_position = p
			await _w(0.4)
			var sec = Interact.nearest(p)
			var h := []
			if not is_same(sec, it) and not it.has("home_of"):
				h.append("F başka nokta: %s/%s" % [sec.get("room", ""), sec.get("kind", "")])
			var dis := _kapali(it.get("out", p))
			Interiors.inst.enter(it)
			var t := Time.get_ticks_msec()
			while Interiors.inst.busy and Time.get_ticks_msec() - t < 20000:
				await get_tree().process_frame
			var gir := Time.get_ticks_msec() - t
			if Interiors.inst.inside == "":
				h.append("GİRİLMEDİ")
			else:
				await _w(0.3)
				var kisi := 0
				for n in get_tree().root.find_children("*", "CharacterBody3D", true, false):
					if n != pl and n.global_position.distance_to(pl.global_position) < 40.0:
						kisi += 1
				var ic := 0
				for i2 in Interact.items:
					if (i2["pos"] as Vector3).distance_to(pl.global_position) < 45.0:
						ic += 1
				h.append("içeride %d kişi %d nokta" % [kisi, ic])
				if not odalar.has(oda) or (oda == "kage" and OS.get_environment("SS") != ""):
					odalar[oda] = 1
					await _w(0.6)
					get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/oda_%s_%s.png" % [oda, vid])
				Interiors.inst.exit()
				t = Time.get_ticks_msec()
				while Interiors.inst.busy and Time.get_ticks_msec() - t < 20000:
					await get_tree().process_frame
				if Interiors.inst.inside != "":
					h.append("ÇIKILMADI")
				await get_tree().physics_frame
				var q: Vector3 = pl.global_position
				var dh := q.y - Game.terrain_height(q.x, q.z)
				if absf(dh) > 3.0:
					h.append("ÇIKIŞ YÜKSEK %.1f" % dh)
				if _kapali(q) >= 6:
					h.append("ÇIKIŞTA SIKIŞIK %d" % _kapali(q))
			if dis >= 6:
				h.append("KAPI ÖNÜ KAPALI %d" % dis)
			if q_su(it.get("out", p)):
				h.append("SUDA")
			var kotu := h.any(func(s): return s == s.to_upper() or s.begins_with("F başka") or s.begins_with("ÇIKI") or s.begins_with("KAPI"))
			top[0] += 1
			top[1] += int(kotu)
			print("KAPI %s %s %s %d ms %s" % ["HATA" if kotu else "tamam", vid, oda, gir, ", ".join(PackedStringArray(h))])
	print("KAPI_TOPLAM %d kapı, %d hatalı" % top)
	print("PAR bitti")
	get_tree().quit()

func q_su(p: Vector3) -> bool:
	return Game.terrain_height(p.x, p.z) < -0.3
