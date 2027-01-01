extends Node
## 2026-12-30: takım + örgüt üyesi olan arkadaş sığınakta tek mi; takımı dağıtıp sığınağa girince ekran açılıyor mu; Konoha klan mahallelerinde sakin var mı; eğitmen yerinde mi
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _say(nm: String) -> int:
	var n := 0
	for v in get_tree().get_nodes_in_group("talkers") + get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and (str(v.get("display_override")) + "|" + str(v.get("display_name"))).contains(nm):
			n += 1
	return n
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	for _i in 60:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	pl.set("god", true)
	Game.profile["level"] = 200
	if OS.get_environment("KLAN") != "":
		var CS = LazyFx.g("ClanScene")
		main.world.env.time_of_day = 0.45
		for c in ["nara"]:
			var d: Vector3 = CS.district("konoha", c)
			pl.global_position = d + Vector3(0, 1.5, 0)
			var t0 := Time.get_ticks_msec()
			for _k in 16:
				await _w(0.5)
				if ClanWorld.residents("konoha").filter(func(r): return r.clan == c).size() >= 2: break
			var rs: Array = ClanWorld.residents("konoha").filter(func(r): return r.clan == c)
			print("SO klan %s sakin=%d %.1f sn uzaklik=%s yok_olmus=%s nufus=%d kapi=%d" % [c, rs.size(), (Time.get_ticks_msec() - t0) / 1000.0, rs.map(func(r): return int(r.global_position.distance_to(pl.global_position))), WorldPeople.clan_extinct(c, "konoha"), LazyFx.g("ClanFolk").members("konoha", c).size(), LazyFx.g("ClanFolk").clan_doors("konoha", c).size()])
		var VL = get_tree().root.find_children("*", "VillageLife", true, false)
		if VL.is_empty(): VL = get_tree().root.find_children("VillageLife*", "", true, false)
		if not VL.is_empty():
			print("SO egitmen yeri ", VL[0].sites.get("konoha", []).filter(func(s): return String(s["type"]) == "trainer"))
		for it in Interact.items:
			if String(it.get("kind", "")) == "trainer" and String(it.get("village", "")) == "konoha":
				pl.global_position = it["pos"] + Vector3(3, 1, 0)
				for saat in [0.45, 0.9]:
					main.world.env.time_of_day = saat
					await _w(5.0)
					var y := []
					for v in get_tree().get_nodes_in_group("talkers"):
						if v.global_position.distance_to(it["pos"]) < 12.0: y.append([v.get("display_override"), v.get("role"), snappedf(v.global_position.distance_to(it["pos"]), 0.1)])
					if not VL.is_empty():
						for k in VL[0].active_sites:
							if String(VL[0].active_sites[k]["site"]["type"]) == "trainer": print("SO egitmen acik ", VL[0].active_sites[k]["nodes"].map(func(n): return [is_instance_valid(n), n.global_position if is_instance_valid(n) else null, n.visible if is_instance_valid(n) else null, n.display_override if is_instance_valid(n) else ""]), " sira=", VL[0].queue.size())
					print("SO egitmen saat=%.2f %s cevre=%s" % [saat, it["pos"], y])
		get_tree().quit()
		return
	# Rikudō Sennin yalnız On Kuyruk; Omote Renge hedefsizken bedelsiz; 3 tomoe düşman Susanoo açamaz
	var M = LazyFx.g("Modes")
	Game.profile["jubi_jinchuriki"] = false
	var r0 = M.rikudo_ok("rikudo_sennin_modo")
	Game.profile["jubi_jinchuriki"] = true
	print("SO rikudo tasiyici degil=%s tasiyici=%s" % [r0, M.rikudo_ok("rikudo_sennin_modo")])
	Game.profile["jubi_jinchuriki"] = false
	Game.profile["learned"].append("omote_renge")
	Game.profile["slots"][0] = "omote_renge"
	pl.chakra = pl.max_chakra
	var st0: float = pl.stamina
	pl.combat._slot_at(0)
	await _w(0.6)
	print("SO renge hedefsiz: sayac=%s dayaniklilik %.0f -> %.0f" % [Game.profile.get("jcast", {}).get("omote_renge", 0), st0, pl.stamina])
	for gz in [{"kind": 1, "lvl": 3}, {"kind": 4, "lvl": 3}]:
		var e := Enemy.new()
		e.setup(Enemy.archetype("genin_rival", 0))
		main.add_child(e)
		e.global_position = pl.global_position + Vector3(12, 0.5, 0)
		e.set_meta("eyes", gz)
		LazyFx.g("EnemyArts")._susanoo(e)
		print("SO susanoo goz=%d acildi=%s" % [gz["kind"], e.has_meta("ea_susanoo") or e.get_node_or_null("Susanoo") != null])
		e.queue_free()
	for _i in 30:
		if WorldPeople.data().get("init", false): break
		await _w(0.5)
	Orgs._defect_apply()
	await _w(0.5)
	Hud.close_dialog()
	var PO = LazyFx.g("PlayerOrg")
	PO._create("yohei", "")
	Hud.close_dialog()
	for p in PO.candidates().slice(0, 3):
		Game.profile["level"] = 400
		PO._invite(String(p["id"]))
		Hud.close_dialog()
	var F = LazyFx.g("Friends")
	var ms: Array = PO.members()
	print("SO uye ", ms.map(func(p): return p["name"]))
	var fs: Dictionary = F.all()
	for i in mini(2, ms.size()):
		var p: Dictionary = ms[i]
		var lk: Dictionary = WorldPeople.look_of(p)
		fs["tt%d" % i] = {"name": String(p["name"]), "wid": String(p["id"]) if i == 0 else "", "rogue": true, "rank": 2, "bond": 80, "village": "konoha", "look": F._ser(lk), "status": "", "title": "Kaçak ninja", "clan": "", "party": true, "site": "hideout_%d" % i, "met": 0, "power": 1.0}
	var hp: Vector3 = Orgs.hideout_pos()
	pl.respawn(Vector3(hp.x, Game.ground_height(hp.x, hp.z) + 1.0, hp.z + 6.0))
	await _w(8.0)
	Hud.close_dialog()
	print("SO takim=", F.party_ids(), " dugum=", get_tree().get_nodes_in_group("fighters").filter(func(f): return f.get_meta("teammate", false)).size())
	for i in mini(2, ms.size()):
		print("SO sahnede ", ms[i]["name"], " = ", _say(String(ms[i]["name"])))
	for tur in 2:
		if tur == 0:
			for i in 2: F.set_party("tt%d" % i, false)
		var dr = Orgs._hideout_node.get_meta("lair_door")
		var t0 := Time.get_ticks_msec()
		Interiors.inst.enter(dr)
		if tur == 1:
			await _w(3.0)
			for i in 2: print("SO icerde takimdayken ", ms[i]["name"], " = ", _say(String(ms[i]["name"])), " oda=", Interiors.inst.npcs.filter(func(v): return is_instance_valid(v) and str(v.display_override).contains(String(ms[i]["name"]))).size())
		for _k in 60:
			await _w(0.25)
			if not Interiors.inst.busy: break
		print("SO giris %d: ic=%s mesgul=%s karanlik=%.2f %.1f sn duraklama=%s dialog=%s" % [tur, Interiors.inst.inside, Interiors.inst.busy, Interiors.inst.fade.color.a, (Time.get_ticks_msec() - t0) / 1000.0, get_tree().paused, Hud.dialog_open()])
		await _w(2.5)
		print("SO sonra dialog=%s karanlik=%.2f oyuncu=%s" % [Hud.dialog_open(), Interiors.inst.fade.color.a, pl.global_position])
		Hud.close_dialog()
		await Interiors.inst.exit()
		for i in 2: F.set_party("tt%d" % i, true)
		await _w(1.0)
	print("SO BITTI")
	get_tree().quit()
