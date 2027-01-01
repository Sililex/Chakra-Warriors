extends Node
## Dükkân / oda işleri: KV köylerinin her kapısından gir, içerideki her noktaya F bas, pencere gerçekten açılıyor mu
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
			pl.global_position = it["pos"]
			await _w(0.3)
			Interiors.inst.enter(it)
			while Interiors.inst.busy:
				await get_tree().process_frame
			await _w(0.4)
			for it2 in Interact.items.duplicate():
				if not it2.get("interior", false) or (it2["pos"] as Vector3).distance_to(pl.global_position) > 60.0:
					continue
				var tur := String(it2.get("kind", ""))
				if tur in ["exit", "leave", "sleep", "bed"]:
					continue
				pl.global_position = it2["pos"]
				await _w(0.25)
				Progress.interact(it2)
				await _w(0.7)
				var ac: bool = Hud.dialog_open() or Game.ui_open or Game.paused or (tur == "gamble" and is_instance_valid(LazyFx.g("Gamble").cur))
				var yazi := ""
				for l in get_tree().root.find_children("*", "Label", true, false):
					if l.is_visible_in_tree() and l.text.length() > 3 and Hud.dialog_layer.is_ancestor_of(l):
						yazi = l.text.left(40)
						break
				print("DUKKAN %s %s %s/%s %s %s" % ["tamam" if ac else "ACILMADI", vid, oda, tur, String(it2.get("label", "")).left(40), yazi.replace("\n", " ")])
				if Game.paused:
					main.resume()
				Hud.close_dialog()
				await _w(0.3)
				if Interiors.inst.inside == "":
					break
			if Interiors.inst.inside != "":
				Interiors.inst.exit()
				while Interiors.inst.busy:
					await get_tree().process_frame
	print("PAR bitti")
	get_tree().quit()

func q_su(_p: Vector3) -> bool:
	return false
