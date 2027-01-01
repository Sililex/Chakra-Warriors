extends Node
## Genin takım görevi uçtan uca: hoca teklifi → buluşma → yol → iş paylaşımı → bitiş (KOY = köy)
var main: Node
var T0 := 0

func so(s) -> void:
	print("SO [%d] %s" % [(Time.get_ticks_msec() - T0) / 1000, s])


func _ready() -> void:
	var koy := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "konoha"
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": koy, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	T0 = Time.get_ticks_msec()
	Hud.close_dialog()
	await get_tree().create_timer(6.0).timeout
	for i in 5:
		if Interiors.inst.inside != "":
			await Interiors.inst.exit()
		await get_tree().create_timer(1.5).timeout
	so("iceride '%s' yer %s" % [Interiors.inst.inside, Game.player.global_position])
	var pl = Game.player
	var pr = Game.profile
	pr["rank"] = 1
	pr["flags"]["academy_passed"] = true
	Missions.abandon() if Missions.has_method("abandon") and not Missions.active().is_empty() else null
	await get_tree().create_timer(3.0).timeout
	var G = main.get_node("Actors/GeninSquad")
	var sq: Dictionary = G.data()
	so("takim %s hoca %s aktif gorev %s" % [sq.get("mates", []).map(func(x): return x["name"]), sq.get("sensei", {}).get("name", ""), Missions.active().get("title", "yok")])
	# teklif
	G.request_mission()
	await get_tree().create_timer(1.0).timeout
	so("teklif penceresi " + str(Hud.dialog_open()))
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/takim_teklif.png")
	Hud.close_dialog()
	# toplama görevi seç
	var m := {}
	for r in 40:
		for sp in LazyFx.g("MissionGen").specs(koy, ["D"], 3):
			var c = Missions._from_spec(koy, sp)
			if not c.is_empty() and c.get("steps", []).any(func(s): return s.get("kind", "") == "collect" and String(s.get("work", "")) in ["", "item", "herb", "weed", "clue"] and int(s.get("n", 0)) >= 2):
				m = c
				break
		if not m.is_empty():
			break
	so("gorev %s adimlar %s" % [m.get("title", "YOK"), m.get("steps", []).map(func(s): return "%s/%s/%s" % [s.get("kind", ""), s.get("work", ""), s.get("n", "")])])
	if m.is_empty():
		get_tree().quit()
		return
	G.agree(m)
	var at := Vector3(sq["meet"][0], sq["meet"][1], sq["meet"][2])
	so("bulusma %s oyuncu %s uzak %.0f" % [at, pl.global_position, at.distance_to(pl.global_position)])
	pl.respawn(at + Vector3(4, 0.5, 0))
	var bas := Time.get_ticks_msec()
	while Missions.active().is_empty() and Time.get_ticks_msec() - bas < 40000:
		await get_tree().create_timer(1.0).timeout
	so("gorev basladi %s uyeler %s" % [Missions.active().get("title", "HAYIR"), uye(G)])
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/takim_bulusma.png")
	Hud.close_dialog()
	bas = Time.get_ticks_msec()
	var son := ""
	var foto := 0
	var sayac := 0
	while not Missions.active().is_empty() and Time.get_ticks_msec() - bas < 230000:
		await get_tree().create_timer(1.0).timeout
		sayac += 1
		if Hud.dialog_open():
			Hud.close_dialog()
		pl.hp = pl.max_hp
		if Missions.active().is_empty():
			break
		var s: Dictionary = Missions._cur()
		var ad := "%s/%s" % [s.get("kind", ""), s.get("work", "")]
		if Missions.has_marker and Vector2(Missions.target_marker.x - pl.global_position.x, Missions.target_marker.z - pl.global_position.z).length() > 14.0 and not G.crew.busy():
			pl.respawn(Missions.open_ground(Missions.target_marker + Vector3(5, 0, 3), 12.0) + Vector3.UP * 0.3)
		if ad != son or sayac % 8 == 0:
			son = ad
			so("%s n %s/%s ekip %s/%s benim %s bekliyor %s uyeler %s" % [ad, Missions.st.get("n", 0), s.get("n", ""), G.crew.done, G.crew.share, G.crew.mine, G.waiting, uye(G)])
		if s.get("kind", "") == "talk":   # teslim / konuşma: kişiyle konuş, ilk cevabı seç
			var kisi = Missions.talk_target_near(pl.global_position, 25.0)
			if kisi != null:
				if s.get("choices", []).is_empty():
					Missions._after_talk(kisi, s)
				else:
					Missions.on_quest_talk(kisi)
					await get_tree().create_timer(0.5).timeout
					Hud.close_dialog()
					Missions._after_talk(kisi, s)
				so("konusuldu " + kisi.display)
				await get_tree().create_timer(3.0).timeout
				continue
		if G.crew.busy() and G.crew.done > 0 and foto == 0:
			foto = 1
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/takim_is.png")
		if G.crew.started and G.crew.finished() and G.crew.left() > 0 and sayac % 2 == 0:   # benim payım
			for g in G.crew.targets():
				if g["work"] == "" and g["node"] is Pickup:
					var es = g["node"].item
					g["node"].queue_free()
					Missions.on_pickup(es)
				elif g.has("it"):
					Interact.items.erase(g["it"])
					Missions.work_done(g["it"])
				break
	so("bitti %s takim gorev sayisi %s on_mission %s" % [Missions.active().is_empty(), sq.get("missions", 0), sq.get("on_mission", false)])
	await get_tree().create_timer(4.0).timeout
	so("sonra uyeler %s ayrilan %d" % [uye(G), G.leaving.size()])
	get_tree().quit()


func uye(G) -> Array:
	return G.members.map(func(x): return "%s:%s" % [x["key"], "yok" if x["node"] == null or not is_instance_valid(x["node"]) else "%.0fm" % x["node"].global_position.distance_to(Game.player.global_position)])
