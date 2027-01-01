extends Node
## Görev adımlarının yerleri: KV köylerinde her rütbeden pano üret, her adım noktasını denetle (su, bina içi, köy binası, dik yamaç, deniz). Sonra birkaç görevi kabul edip konuşulacak kişiyi ölç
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
	var top := [0, 0, 0, 0]
	var tur := {}
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		Game.profile["village"] = vid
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
		await _w(8.0)
		var gorev := []
		for rk in [0, 2, 4]:
			Game.profile["rank"] = rk
			for k in 2:
				gorev.append_array(Missions.board_missions(vid, true))
		for m in gorev:
			top[0] += 1
			for s in m["steps"]:
				if not s.has("at"):
					continue
				top[1] += 1
				var p: Vector3 = Missions._w(s["at"])
				var k := _kotu(p, String(m["title"]) + String(s["text"]))
				if k != "":
					top[2] += 1
					tur[k] = int(tur.get(k, 0)) + 1
					print("GOREV HATA %s | %s | %s | %s | %s (%d m)" % [vid, k, m["title"], s["kind"], String(s["text"]).left(50), int(Vector2(p.x - c.x, p.z - c.z).length())])
		# kabul: konuşma kişisi gerçekten ayakta ve ulaşılır mı
		var den := 0
		for m in gorev:
			var ti: int = -1
			for j in m["steps"].size():
				if m["steps"][j]["kind"] == "talk" and m["steps"][j].has("at"):
					ti = j
					break
			if ti < 0 or den >= 5:
				continue
			if Missions._w(m["steps"][ti]["at"]).distance_to(c) > float(v["r"]) * 1.2:
				continue
			den += 1
			Missions.accept(m)
			await _w(0.4)
			var s2: Dictionary = Missions._cur()
			if String(s2.get("kind", "")) == "talk":
				var npc = Missions.npcs.get(String(s2.get("npc", {}).get("id", "")))
				if npc == null:
					print("KISI HATA %s YOK %s" % [vid, m["title"]])
					top[3] += 1
				else:
					pl.global_position = npc.global_position + Vector3(1.4, 0.2, 0)
					await _w(0.6)
					var ka := _kapali(npc.global_position)
					var b2 := _kotu(npc.global_position, "")
					var tt = Missions.talk_target_near(pl.global_position, 4.5)
					if ka >= 7 or b2 != "" or tt == null:
						top[3] += 1
						print("KISI HATA %s kapalı %d %s konuş %s | %s" % [vid, ka, b2, tt != null, m["title"]])
			Missions.abandon()
			await _w(0.2)
		print("GOREV_KOY %s görev %d kişi denemesi %d" % [vid, gorev.size(), den])
	print("GOREV_TOPLAM görev %d adım %d hatalı yer %d hatalı kişi %d %s" % [top[0], top[1], top[2], top[3], tur])
	print("PAR bitti")
	get_tree().quit()


func _kotu(p: Vector3, yazi: String) -> String:
	var h := Game.ground_height(p.x, p.z)
	if h < 0.2:
		return "DENIZ/SU"
	var sp: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, h + 70, p.z), Vector3(p.x, h - 1, p.z), 1)
	q.exclude = [main.player.get_rid()]
	var r := sp.intersect_ray(q)
	if not r.is_empty() and float(r["position"].y) > h + 2.2:
		var q2 := PhysicsRayQueryParameters3D.create(Vector3(p.x, h + 1.0, p.z), Vector3(p.x, h + 60, p.z), 1)
		q2.hit_from_inside = true
		print("ICERDE ", r["collider"].get_path(), " ", p.x, ",", p.z, " yukari ", snappedf(float(r["position"].y) - h, 0.1), " dolu ", load("res://scripts/world/parsel.gd").dolu(p.x, p.z))
		return "BINA ICI"
	var eg := 0.0
	for o in [Vector2(3, 0), Vector2(0, 3)]:
		eg = maxf(eg, absf(Game.terrain_height(p.x + o.x, p.z + o.y) - Game.terrain_height(p.x - o.x, p.z - o.y)) / 6.0)
	if eg > 0.9:
		return "DIK"
	return ""
