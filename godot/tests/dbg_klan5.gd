extends Node
## Beş küçük köy klanı: TEST_ALANI=1 bahçesinde her teknik; KLAN=kosetsu, IDS=yalnız bunlar (virgüllü). Kareler _tmp/klan5/<id>_<n>.png
var main: Node
var _atildi := ""
const ZAMAN := {"hayatta_kusawana": [0.7, 1.75, 2.6], "hayatta_kehaidachi": [0.4, 1.0, 2.4], "hayatta_yasochiryo": [0.35, 1.2, 3.6], "shimogoromo": [0.5, 1.4, 2.4], "fubuki": [0.7, 1.6, 2.8], "rikka": [0.4, 0.8, 1.9], "shimogiri": [0.5, 1.4, 2.6], "itetsuchi": [0.3, 0.8, 1.8], "dokubaku": [0.3, 0.55, 0.9], "dokuwana": [0.7, 1.7, 2.2], "doku_bunshin": [0.4, 1.0, 2.0], "dokuame": [0.9, 1.8, 2.8], "hitomoshi_imori": [0.75, 1.4, 2.7], "dokuiki": [0.25, 0.6, 1.1], "netto": [0.25, 0.5, 0.85], "yumuchi": [0.14, 0.24, 0.52], "yugiri": [0.5, 1.3, 2.2], "iyashi_no_yu": [0.5, 1.4, 2.6], "yugaki": [0.4, 1.0, 1.9], "toji": [0.25, 0.6, 1.0], "funki": [0.2, 0.5, 0.95], "yukemuri": [0.3, 0.9, 1.6], "yudeppo": [0.2, 0.45, 0.7], "yu_no_hana": [0.6, 1.4, 2.8], "kagi_ito": [0.12, 0.4, 1.4], "shibari_ito": [0.4, 1.5, 2.2], "tsunawatari": [0.12, 0.3, 0.7], "bakusen": [0.6, 1.5, 1.75], "kazeutsushi": [0.15, 0.5, 1.2], "tanikaze": [0.12, 0.28, 0.5], "kemuridama": [0.3, 0.9, 1.9], "kazaori": [0.35, 0.9, 1.9], "hayategiri": [0.15, 0.32, 0.6], "taniami": [0.3, 0.6, 1.6], "dakyo": [0.16, 0.26, 0.5], "shinsho": [0.18, 0.3, 0.5], "zankyo": [0.2, 0.5, 0.95], "kyokyaku": [0.16, 0.26, 0.42], "onsa_dori": [0.3, 0.6, 0.95], "onatsu": [0.28, 0.45, 1.2], "genpeki": [0.4, 1.0, 1.8], "jikyo": [0.4, 0.9, 1.8], "kyoon_kaiho": [0.4, 0.85, 1.3]}

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var kl := OS.get_environment("KLAN")
	var vid := String((Data.clans[kl]["villages"] as Array)[0])
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": kl, "element": "suiton", "village": vid, "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.world.env.time_of_day = 0.45
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	Game.profile["level"] = 95
	Game.profile["mastery"] = Game.profile.get("mastery", {})
	for k in ["ninjutsu", "chakra", "taijutsu"]:
		Game.profile["mastery"][k] = 200.0
	var ids := []
	for id in Data.jutsu:
		if Data.jutsu[id] is Dictionary and String(Data.jutsu[id].get("clan", "")) == kl:
			ids.append(id)
	ids.sort_custom(func(a, b): return int(Data.jutsu[a]["level"]) < int(Data.jutsu[b]["level"]))
	if OS.get_environment("IDS") != "":
		ids = Array(OS.get_environment("IDS").split(","))
	print("KLAN5 ", kl, " teknik ", ids.size(), " yapay zeka seti ", ClanWorld.clan_jutsu(kl, 90, 20).size())
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.current = true
	Hud.show_game_hud(false)
	Combat.quiet = true
	Cheats.weather = "açık"
	Jutsu.jutsu_cast.connect(func(_c, q): _atildi = String(q))
	for id in ids:
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		Hud.close_dialog()
		pl.global_position = Game.TEST_BAHCE + Vector3(0, 0.1, 0)
		var p0: Vector3 = pl.global_position
		var uzak := 3.0 if String(Data.jutsu[id]["shape"]) in ["melee", "shield", "touch"] else 9.0
		var ar: Dictionary = Enemy.archetype("rogue", 0)
		ar.merge({"hp": 999999.0, "level": 60, "guard": 0.0, "sub": 0.0, "jutsu": [], "tools": false, "respawn": false}, true)
		if String(id) in ["hibiki_onatsu", "amadoku_dokubaku", "yuzen_funki", "kazetsuna_tanikaze"]:
			uzak = 4.5
		if String(Data.jutsu[id]["shape"]) in ["bind"]:
			uzak = 4.0
		var d := Enemy.new()
		d.setup(ar)
		get_tree().current_scene.add_child(d)
		d.global_position = p0 + Vector3(0, 0, -uzak)
		d.max_hp = 1e6
		d.hp = 1e6
		d.set_physics_process(false)
		await _w(0.25)
		pl.max_chakra = 900.0
		pl.chakra = 900.0
		pl.stamina = pl.max_stamina
		pl.combat.action = ""
		pl.combat.lock_target = d
		var hp0: float = d.hp
		var etki := {}
		if id == "amadoku_dokubaku":
			load("res://scripts/combat/fx/doku_fx.gd").add(d, 13.0)
		if kl == "yuzen" or id == "hayatta_yasochiryo":
			pl.hp = pl.max_hp * 0.3
		var can0: float = pl.hp
		_atildi = ""
		var r = pl.combat.begin_cast(id)
		var kisa := String(id).trim_prefix(kl + "_")
		var zs: Array = ZAMAN.get(kisa, [0.12, 0.45, 1.0])
		var tb := 0
		while _atildi != id and tb < 240:
			await get_tree().process_frame
			tb += 1
		var t0 := Time.get_ticks_msec()
		for i in zs.size():
			while (Time.get_ticks_msec() - t0) / 1000.0 < zs[i]:
				await get_tree().process_frame
				if String(id) in ["hayatta_kusawana", "amadoku_dokuwana", "kazetsuna_shibari_ito", "kazetsuna_bakusen"] and Time.get_ticks_msec() - t0 > 1400 and not d.has_meta("yurudu"):
					d.set_meta("yurudu", true)
					var q0 = get_tree().get_first_node_in_group("klan_alan")
					if q0 != null: d.global_position = q0.global_position
				if String(id) == "kazetsuna_kagi_ito" and Time.get_ticks_msec() - t0 > 450:
					d.global_position += Vector3(0, 0, -6.0 * get_process_delta_time())
				for s in d.statuses:
					etki[s] = true
			var yakin: bool = uzak < 4.0
			var mid := p0 + Vector3(0, 1.1, -uzak * 0.55)
			cam.global_position = mid + ([Vector3(4.6, 1.6, 2.6), Vector3(-4.2, 1.4, -1.0), Vector3(3.2, 2.6, 4.2)][i] if yakin else [Vector3(6.2, 1.9, 2.6), Vector3(-6.0, 2.6, 2.4), Vector3(2.0, 5.4, 8.0)][i])
			cam.look_at(mid)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.resize(1280, 720)
			im.save_jpg("res://../_tmp/klan5/%s_%d.jpg" % [id, i], 0.85)
		print("KLAN5 %s basladi=%s atildi=%s hasar=%.0f etki=%s kalkan=%s gizli=%.1f can=%+.0f yer=%.1f uzaklik=%.1f" % [id, str(r), str(_atildi == id), hp0 - d.hp, str(etki.keys()), str((pl.get_meta("shields", {}) as Dictionary).keys()), Combat.stealth_of(pl), pl.hp - can0, pl.global_position.distance_to(p0), pl.global_position.distance_to(d.global_position)])
		for a in get_tree().get_nodes_in_group("klan_alan"):
			a.guc = 0.0
		for f in get_tree().get_nodes_in_group("fighters"):
			if f is ShadowClone:
				f.queue_free()
		d.queue_free()
		await _w(0.35)
	print("KLAN5 bitti")
	get_tree().quit()
