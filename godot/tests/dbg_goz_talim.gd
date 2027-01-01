extends Node
## Elçi adayları, göz açıkken ışınlanınca gelişim, Kumolu karakterden Konohalı Senju'ya geçince sabah talimi yeri
var main: Node
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _hazir() -> void:
	await w(3.0)
	while main.loading != null: await w(0.3)
	await w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await w(0.5)
func _olc(ad: String) -> void:
	var p = Game.player
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["respawn"] = false
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = p.global_position + Vector3(6, 0, 0)
	e.max_hp = 1e7; e.hp = 1e7
	p.hp = p.max_hp
	p.chakra = p.max_chakra
	var ey = p.combat.modes.eyes
	Gear.equipped(Game.profile, "sag_goz")["xp"] = 5.0
	Game.profile["flags"]["rinne_xp"] = 5.0
	await w(0.5)
	var x0 := float(Gear.equipped(Game.profile, "sag_goz")["xp"])
	var a0: bool = ey.active
	for i in 8:
		await w(0.5)
		p.hp = p.max_hp
		p.chakra = p.max_chakra
		if is_instance_valid(e): e.global_position = p.global_position + Vector3(6, 0, 0)
	var ne = null if not is_instance_valid(p) else p.combat.modes.eyes
	print("SO goz %s: acik %s -> %s, gelisim 4 sn'de +%.2f, dusman %d, goz %s islem %s ayni %s duraklat %s" % [ad, a0, ne.active, float(Gear.equipped(Game.profile, "sag_goz")["xp"]) - x0, ne._enemies_in(25.0).size(), Gear.equipped(Game.profile, "sag_goz")["id"], ne.is_processing(), ne == ey, Game.paused])
	if is_instance_valid(e): e.queue_free()
	await w(0.3)
func _talim(ad: String) -> void:
	var TA = load("res://scripts/core/takim_antrenman.gd")
	main.world.env.time_of_day = 0.28
	await w(2.5)
	var h: Dictionary = Game.village(Progress.home())
	var i = TA.I()
	var q: Vector3 = i._yer
	print("SO talim %s: koy %s yer %s koye uzak %.0f oyuncuya %.0f isaret %s" % [ad, Progress.home(), q.round(), Game.to_map(q).distance_to(Vector2(h["x"], h["y"])), q.distance_to(Game.player.global_position), Game.profile.get("waypoint")])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	var cs: Dictionary = main.creator_state.duplicate(true)
	cs["village"] = "kumo"; cs["clan"] = "yotsuki"; cs["slot"] = 95
	main.creator_state = cs.duplicate(true)
	main._start_new_game()
	await _hazir()
	# elçi: bütün köylerde aday çıkıyor mu (eskiden yalnız jōnin)
	var KSU = LazyFx.g("KageSummit")
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		print("SO elci %s eski %d yeni %d" % [vid, WorldRelations._people(vid, 2).size(), KSU.elci_adaylari(vid).size()])
	await _talim("kumolu")
	Game.save_game()
	main.to_main_menu()
	await w(3.0)
	cs["village"] = "konoha"; cs["clan"] = "senju"; cs["slot"] = 94
	main.creator_state = cs
	main._start_new_game()
	await _hazir()
	print("SO dogum koye uzak ", Game.to_map(Game.player.global_position).distance_to(Vector2(-500, -280)))
	await _talim("senju")
	var p = Game.player
	for s in ["sag_goz", "sol_goz"]:
		Gear.grant(Game.profile, "goz_sharingan", s, null, null, {"lvl": 1, "origin": "dogustan", "xp": 5.0})
	Gear.apply_look(Game.profile)
	p.rebuild_model()
	await w(0.5)
	if not p.combat.modes.eyes.active: p.combat.modes.eyes.toggle()
	await w(1.5)
	await _olc("once")
	await main.fast_travel("ame")
	await w(2.0)
	await _olc("hizli yolculuk")
	main.travel_to_map(-900.0, 900.0, "Deneme")
	await w(2.0)
	await _olc("isinlanma")
	p = Game.player
	p.combat.modes.eyes.toggle()
	await w(1.0)
	p.combat.modes.eyes.toggle()
	await w(1.5)
	await _olc("kapat ac")
	print("SO bitti")
	get_tree().quit()
