extends Node
## 2026-12-31 oyuncu bildirimleri: tüccar bir kez öder, araya giren görev eskisini silmez, usta sınavı takılmaz, Mangekyō kayıttan döner
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _gozler() -> Array:
	return ["sag_goz", "sol_goz"].map(func(s): return [LazyFx.g("Gear").equipped(Game.profile, s).get("id", ""), LazyFx.g("Gear").equipped(Game.profile, s).get("ms_style", "")])
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uchiha", "village": "konoha", "element": "katon", "hair": Color(0.15, 0.13, 0.15), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "hair_style": "diken", "age": "adult", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	main.player.respawn(Game.TEST_BAHCE)
	await _w(8.0)
	Hud.close_dialog()
	Game.profile["level"] = 80
	Missions._cleanup()
	Game.profile["active_mission"] = {}
	var pl = main.player
	# 1) tüccar
	var we = null
	for n in get_tree().root.find_children("*", "", true, false):
		if n.get_script() and String(n.get_script().resource_path).ends_with("world_encounters.gd"): we = n
	print("SO karsilasma=%s" % we)
	if we:
		we.cur = {"kind": "merchant", "nodes": [], "t": 0.0, "center": pl.global_position}
		we._start_merchant(pl.global_position + Vector3(4, 0, 0))
		for b in we.cur["foes"]:
			b.dead = true
		var tc = we.cur["npc"]
		var r0 := int(Game.profile["ryo"])
		var ry := []
		for i in 4:
			tc.on_talk.call(tc)
			await _w(0.3)
			Hud.close_dialog()
			ry.append(int(Game.profile["ryo"]) - r0)
		print("SO tuccar odeme adimlari=%s (hepsi ayni olmali)" % [ry])
	# 2) usta sınavı + araya giren görev
	var LP = LegendPaths
	var pid: String = "yildirim" if LP.PATHS.has("yildirim") else String(LP.PATHS.keys()[0])
	LP.st_of(pid)["s"] = LP.TRIAL
	LP.st_of(pid)["q"] = "trial"
	Missions.accept(LP._quest(pid, "trial", ""))
	await _w(0.5)
	var ad := String(Missions.active()["title"])
	var m2 := Game.to_map(pl.global_position)
	Missions.accept({"title": "Baskin", "rank": "D", "village": "konoha", "steps": [{"kind": "goto", "at": [m2.x + 900, m2.y], "text": "x"}]})
	await _w(0.5)
	print("SO usta=%s sinav='%s' araya giren='%s' bekleyen=%d elde=%s" % [pid, ad, Missions.active()["title"], Game.profile["bekleyen_gorev"].size(), LP._sinav_elde(pid)])
	Missions.complete()
	for i in 12:
		await _w(0.5)
		Hud.close_dialog()
		if not Missions.active().is_empty(): break
	print("SO geri gelen='%s' durum=%d bekleyen=%s" % [Missions.active().get("title", "YOK"), LP.state(pid), Game.profile.has("bekleyen_gorev")])
	Missions.abandon()
	await _w(0.3)
	print("SO birakinca elde=%s durum=%d" % [LP._sinav_elde(pid), LP.state(pid)])
	LP.interact({"path": pid})
	await _w(0.3)
	print("SO usta konusunca durum=%d q='%s'" % [LP.state(pid), LP.st_of(pid).get("q", "")])
	Hud.close_dialog()
	# 3) Mangekyō kayıt gidiş dönüş
	for s in ["sag_goz", "sol_goz"]:
		LazyFx.g("Gear").equipped(Game.profile, s)["lvl"] = 3
	print("SO goz once=%s" % [_gozler()])
	pl.combat.modes.eyes.on_close_kill("Dost")
	await _w(3.0)
	Game._flush_saves()
	var g1 := _gozler()
	var ok: bool = Game.load_game(96)
	print("SO goz uyaninca=%s | yalniz otomatik kayitla yuklenince=%s ok=%s" % [g1, _gozler(), ok])
	LazyFx.g("Gear").ensure(Game.profile)
	LazyFx.g("Gear").apply_look(Game.profile)
	print("SO goz oyuna girerken=%s sahip=%s look=%s" % [_gozler(), Progress.has_eye("mangekyo"), Game.profile["look"].get("eye_r")])
	print("SO yer adi en=%s" % [Lang.inst != null])
	get_tree().quit()
