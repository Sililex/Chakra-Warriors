extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/sm_%s.png" % n)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	Game.profile["rank"] = 6
	Game.profile["level"] = 400
	var WR = LazyFx.g("WorldRelations")
	var KS = LazyFx.g("KageSummit")
	(WR.D()["war"] as Dictionary).clear()
	for k in 6:
		KS.D()["cur"] = {}
		KS.D()["next"] = 0.0
		KS.D()["rot"] = k
		KS._call()
		if String(KS.cur().get("host", "")) == "konoha":
			break
	Hud.close_dialog()
	var c: Dictionary = KS.cur()
	c["items"] = [{"t": "hesap", "a": "kiri", "b": "suna", "by": "kiri", "ne": "casus"}]
	for v in c["arr"]:
		c["arr"][v] = Aging.clock() - 1.0
	print("SM önerilebilir=", KS.motions(c).map(func(m): return KS.title(m)))
	print("SM sınav ev sahibi önce=", ChuninExam.current_host())
	var dr: Dictionary = {}
	for it in Interact.items:
		if String(it.get("kind", "")) == "enter" and String(it.get("room", "")) in ["hokage", "kage"]:
			dr = it
	main.player.respawn(dr["pos"])
	await _w(1.0)
	Interiors.inst.enter(dr)
	await _w(4.0)
	KS.enter_room("konoha")
	await _w(6.0)
	main.player.max_hp = 90000.0
	main.player.hp = 90000.0
	Game.profile["cheats"] = {"god": true}
	KS.open_meeting(Interiors.inst.room)
	var t := 0.0
	var bt := -1.0
	var foto := 0
	while t < 75.0 and (not KS.live.is_empty() or t < 1.0):
		await _w(0.5)
		t += 0.5
		if KS.live.get("baskin", false):
			if bt < 0.0:
				bt = 0.0
				print("SM BASKIN t=%.0f" % t)
			bt += 0.5
			main.player.hp = main.player.max_hp
			var sat := []
			for e in get_tree().get_nodes_in_group("enemies") + get_tree().current_scene.get_children():
				if e is Enemy and (e.has_meta("summit_raid") or e.has_meta("kage_of")) and not e.get_instance_id() in sat.map(func(x): return x[0]):
					sat.append([e.get_instance_id(), "%s%s can %.0f/%.0f %s hedef=%s y=%.1f" % ["BASKINCI " if e.has_meta("summit_raid") else "KAGE ", e.display_name, e.hp, e.max_hp, e.state, e.target.display_name if e.target != null and is_instance_valid(e.target) and "display_name" in e.target else str(e.target), e.global_position.y - main.player.global_position.y]])
			if int(bt * 2) % 6 == 1:
				print("SM b%.0f oyuncu can %.0f | " % [bt, main.player.hp], " | ".join(sat.map(func(x): return x[1])))
			if foto < 4 and bt > 1.0 + foto * 3.0:
				foto += 1
				await _shot("kagedovus%d" % foto)
			continue
		if Hud.dialog_open() and not Hud.last_options.is_empty():
			var ls: Array = Hud.last_options.map(func(o): return String(o["label"]))
			print("SM diyalog: ", Hud.last_dialog.replace("\n", " ").substr(0, 150), " | ", ls)
			Hud.last_options[ls.size() - 1 if "motion" in Hud.last_dialog or "madde" in Hud.last_dialog else 0]["cb"].call()
	print("SM bitti t=%.0f suren baskin %.0f canli=%s son=%s" % [t, bt, not KS.live.is_empty(), Hud.last_dialog.replace("\n", " ").substr(0, 160)])
	await _shot("kageson")
	get_tree().quit()
