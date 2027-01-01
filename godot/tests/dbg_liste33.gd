extends Node
## Mangekyō (infaz / dünya kişisi), dar odada dev form, berber bölümleri, örgüt şartları + düello
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _s(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/l33_%s.png" % ad)
func _goz(id: String) -> void:
	for s in ["sag_goz", "sol_goz"]:
		if LazyFx.g("Gear").equipped(Game.profile, s).is_empty():
			LazyFx.g("Gear").grant(Game.profile, id, s)
		var g = LazyFx.g("Gear").equipped(Game.profile, s)
		g["id"] = id
		g["lvl"] = 3
	LazyFx.g("Gear").apply_look(Game.profile)
func _goz_ne() -> String:
	return String(LazyFx.g("Gear").equipped(Game.profile, "sag_goz").get("id", "?"))
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uchiha", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "eye": Color(0.2, 0.3, 0.6), "hair": Color(0.2, 0.12, 0.08), "top": Color(0.2, 0.2, 0.4), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja"}
	main._start_new_game()
	for _i in 80:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	var pl = main.player
	var pr = Game.profile
	pr["ryo"] = 99999
	var KIS := OS.get_environment("KIS")
	if KIS in ["", "goz"]:
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		var F = LazyFx.g("Friends")
		var adaylar: Array = WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and String(p["village"]) == "konoha" and int(p["level"]) < 80 and WorldDay.friend_of(String(p["id"])) == "" and String(p.get("kage", "")) == "")
		for k in 3:
			var p: Dictionary = adaylar[k]
			_goz("goz_sharingan")
			await _w(0.3)
			var on := _goz_ne()
			var id: String = F.add_person(String(p["name"]), WorldPeople.look_of(p), 1, "patrol", "konoha", pl.global_position)
			F.all()[id]["wid"] = String(p["id"])
			F.all()[id]["bond"] = 70
			if k == 2:
				F.all()[id]["bond"] = 20   # yakın değil: uyanmamalı
			else:
				F.keep_peak(F.all()[id])
				F.all()[id]["bond"] = -100
			var e: Enemy = Kage._real_ninja(p, "enemy")
			get_tree().current_scene.add_child(e)
			e.global_position = pl.global_position + Vector3(2, 0, 2)
			await _w(0.4)
			if k == 1:
				LazyFx.g("Bayilma").yere_ser(e)
				e.dead = true
				LazyFx.g("Bayilma").infaz(e)
			else:
				await _w(1.5)
				e.die({"attacker": pl, "dmg": 99999.0, "olumcul": true})
			await _w(0.6)
			print("SO goz ", ["öldürdü (yakın)", "infaz (yakın)", "öldürdü (uzak)"][k], " ", on, " -> ", _goz_ne(), "  kayıt=", F.all()[id].get("status", ""), "  ölü=", e.is_dead())
		print("SO raiden Mangekyō listesinde mi: ", Eyes.ms_tracked("raiden"))
	if KIS in ["", "oda"]:
		_goz("goz_mangekyo")
		Susanoo.config(pr)["mastery"] = 999999.0
		pl.chakra = pl.max_chakra
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		var ey = pl.combat.modes.eyes
		await Interiors.inst.enter({"pos": pl.global_position, "room": "home", "seed": 3, "vid": "konoha"})
		await _w(1.0)
		var b: AABB = Interiors.inst._room_bounds()
		print("SO oda boyu ", b.size, " sığar 2.05=", Interiors.sigar(2.05), " 8=", Interiors.sigar(8.0), " 28=", Interiors.sigar(28.0))
		print("SO kademe tavanı ", Susanoo.max_tier(pr), " dev=", Interiors.inst._dev_formda())
		ey._start_susanoo()
		await _w(1.5)
		print("SO odada susanoo kademe ", ey.susanoo_node.tier if is_instance_valid(ey.susanoo_node) else "yok", " içeride=", Interiors.inst._in_room(pl.global_position, 0.5))
		await _s("oda_susanoo")
		ey._end_susanoo()
		await _w(0.6)
		await Interiors.inst.exit()
		await _w(0.6)
		ey._start_susanoo()
		await _w(1.0)
		var t = ey.susanoo_node.tier if is_instance_valid(ey.susanoo_node) else 0
		await Interiors.inst.enter({"pos": pl.global_position, "room": "home", "seed": 3, "vid": "konoha"})
		print("SO dışarıda kademe ", t, " bu hâlde kapıdan girdi mi: ", Interiors.inst.inside != "")
		ey._end_susanoo()
	if KIS in ["", "berber"]:
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		if true:
			await Interiors.inst.enter({"pos": pl.global_position, "room": "berber", "seed": 3, "vid": "konoha"})
		await _w(1.0)
		var B = LazyFx.g("Berber").I()
		var yuz := str(pr["look"].get("vr"))
		await B.ac({"vid": "konoha"})
		await _w(0.8)
		var ilk := str(pr["look"]["vr"])
		print("SO berber açılınca yüz aynı mı: ", yuz == ilk, "  değişti=", B._degisti())
		for bl in ["Saç", "Göz", "Burun", "Beden", "Renk"]:
			B.bolum = bl
			B._kamera()
			B._liste_kur()
			await _w(0.4)
			await _s("berber_" + {"Saç": "sac", "Göz": "goz", "Burun": "burun", "Beden": "beden", "Renk": "renk"}[bl])
			print("SO berber ", bl, " satır ", B.liste.get_child_count())
		pr["look"]["vr"]["b"] = {"Height": 0.6}
		pr["look"]["skin"] = Color(0.5, 0.36, 0.26)
		B._degis()
		await _w(0.6)
		await _s("berber_degisti")
		print("SO değişti=", B._degisti(), " düğme=", B.tamam.text)
		await B.bitir(false)
		print("SO vazgeçince yüz geri: ", str(pr["look"]["vr"]) == ilk, " cins=", pr["look"]["gender"], " artık=", pr["look"].has("_berber") or pr["look"].has("clan"))
	if KIS in ["", "org"]:
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		var PO = LazyFx.g("PlayerOrg")
		var AL = LazyFx.g("OrgAlim")
		pr["level"] = 100
		pr["porg"] = {"name": "Deneme", "goal": "kariudo", "members": [], "funds": 50000, "un": 0, "t": 0.0}
		for u in [0, 150, 450]:
			pr["porg"]["un"] = u
			print("SO org ün ", u, " itibar ", AL.itibar(), " adaylar ", PO.candidates().map(func(p): return [int(p["level"]), AL.sart(p)["tur"]]))
		pr["porg"]["un"] = 450
		LazyFx.g("OrgPanel").open("ara") if LazyFx.g("OrgPanel").has_method("open") else null
		await _w(0.8)
		await _s("org_ara")
		if Game.ui_open and main.has_method("resume"): main.resume()
		var cs: Array = PO.candidates().filter(func(p): return AL.sart(p)["tur"] == "duello")
		if cs.is_empty():
			print("SO düello adayı yok")
		else:
			var hp: Vector3 = Orgs.hideout_pos()
			pl.global_position = Missions.open_ground(hp + Vector3(12, 0, 12), 20.0)
			await _w(4.0)
			for son in [false, true]:
				var p2: Dictionary = cs[0]
				p2.erase("porg_no")
				Hud.close_dialog()
				pl.hp = pl.max_hp
				AL._kur(p2, false)
				for _i in 70:
					await _w(0.3)
					if is_instance_valid(AL._e): break
				if not is_instance_valid(AL._e):
					print("SO düelloya gelmedi: quiet=", Missions.quiet(), " görev=", Missions.active(), " hold=", pl.get("scene_hold"), " kilit=", pl.input_locked, " bb=", Missions._bb_spawned, " boss=", Hud.boss, " sınav=", ChuninExam.stage, " içeride=", LazyFx.g("OrgSefer")._icerde(), " uzak=", pl.global_position.distance_to(hp), " kayıt=", pr["porg"].get("duello"), " saat=", Aging.clock(), " baskın=", LazyFx.g("OrgHayat")._baskin, " sahnede=", Orgs._on_stage(String(p2["id"])), " ölü=", pl.is_dead(), " can=", pl.hp, " ui=", Game.ui_open, " paused=", Game.paused)
					break
				await _w(1.0)
				if son: await _s("org_duello")
				if son: AL._e.hp = 1.0
				else: pl.hp = pl.max_hp * 0.1
				await _w(1.0)
				print("SO düello ", "kazandı" if son else "kaybetti", ": üye=", PO.members().size(), " ret=", PO.refused(p2), " yaşıyor=", WorldPeople.alive(p2), " oyuncu ölü=", pl.is_dead())
			if PO.members().size() == 1:
				var m: Dictionary = PO.members()[0]
				m.erase("porg_boyun"); m["level"] = 160; m["porg_bag"] = 30
				AL.gun(); AL.gun()
				print("SO güçlü üye 2 gün sonra bağ ", m["porg_bag"], " meydan okudu=", pr["porg"].has("duello"), " huy=", LazyFx.g("OrgHayat").huy(m), " ücret=", LazyFx.g("OrgHayat").ucret())
	if KIS in ["", "aka"]:
		var W = WorldAkatsuki
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		var d: Dictionary = W.D()
		var ks: Array = WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and String(p.get("kage", "")) == "" and int(p["level"]) > 60)
		if not W.exists():
			d["leader"] = String(ks[0]["id"]); d["slots"] = [String(ks[0]["id"]), "", "", "", "", "", "", "", "", ""]
		pr["rogue"] = true
		var sl: Array = d["slots"]
		sl[2] = "player"; sl[3] = String(ks[1]["id"])
		for k in 3:
			var o := String(sl[3])
			WorldPeople.get_p(o)["status"] = "öldü"
			print("SO aka ortak sayılıyor mu ölü: ok=", W._ok(o), " lider ok=", W._ok(String(d["leader"])))
			sl[3] = o
			W._cleanup()
			var bek: float = float(d.get("ortak_t", 0.0)) - Aging.clock()
			for i in 40: W._recruit()
			var hemen := String(sl[3])
			d["ortak_t"] = Aging.clock() - 1.0
			for i in 40: W._recruit()
			print("SO aka ölüm ", k + 1, " bekleme dk ", snappedf(bek / 60.0, 0.1), " hemen gelen='", hemen, "' süre sonunda='", sl[3], "'")
			if String(sl[3]) == "": sl[3] = String(ks[2 + k]["id"])
	if KIS in ["", "aka", "zofuku"]:
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		pr["level"] = 100
		pr["contracts"] = {"kurbağa": {"mastery": 100.0, "signed": true}}
		pr["summon"] = "kurbağa"
		if not pr.has("mastery"): pr["mastery"] = {}
		pr["mastery"]["kuchiyose"] = 100.0
		print("SO sözleşme ", Contracts.active(), " ust ", Contracts.ust(), " dev=", Contracts.tier_ok(2))
		for sayi in [[400.0, 1.0], [30.0, 1.0]]:
			for q in get_tree().get_nodes_in_group("summon"): q.queue_free()
			await _w(0.5)
			pl.max_chakra = 1000.0
			pl.chakra = 1000.0
			var ilkler := _cagrilar()
			LazyFx.g("KuchiFX").zofuku(LazyFx.g("PathJutsu").get_pinst(), pl, null)
			await _w(2.2)
			var y: Array = _cagrilar().filter(func(q): return not q in ilkler)
			if y.is_empty():
				print("SO zofuku çağrı yok"); break
			var a = y[0]
			var c1: float = pl.chakra
			pl.chakra = sayi[0]
			var bas_c: float = pl.chakra
			for i in 4:
				a.hp -= a.max_hp * 0.225
				await _w(0.25)
			var z: Array = _cagrilar().filter(func(q): return not q in ilkler and q != a)
			print("SO zofuku kademe ", a.tier, " can ", a.max_hp, " vuruş ", a.def.get("dmg"), " harcanan ", 1000.0 - c1, " | chakra ", bas_c, " -> ", pl.chakra, " eş ", z.map(func(q): return [q.max_hp, q.def.get("dmg")]))
	print("SO BITTI")
	get_tree().quit()


func _cagrilar() -> Array:
	return get_tree().current_scene.get_children().filter(func(q): return q is Summon and not q.is_queued_for_deletion())
