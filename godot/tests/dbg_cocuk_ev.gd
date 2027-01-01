extends Node
## hauw 2026-12-27: akademi çağındaki çocuk hiçbir yerde yok; 3. doğumda eş evde yok; ev hep boş.
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _cik() -> void:
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: return
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.3)
func _gir() -> void:
	for it in Interact.items:
		if String(it.get("room", "")) == "home_player" and String(it.get("home_of", Progress.home())) == Progress.home():
			main.player.global_position = it["pos"] + Vector3(0, 0.5, 0)
			await _w(0.4)
			Interiors.inst.enter(it)
			break
	for i in 40:
		await _w(0.25)
		if Interiors.inst.inside != "" and not Interiors.inst.busy: break
	await _w(1.5)
func _ev(et: String) -> void:
	var ad := []
	for n in Interiors.inst.npcs:
		if is_instance_valid(n): ad.append("%s:%s%s" % [n.role, n.display_override if "display_override" in n else "", "" if n.is_visible_in_tree() else "(GIZLI)"])
	print("CE ", et, " oda=", Interiors.inst.inside, " gece=", HomeLife.night(), " es=", HomeLife.spouse_home(), " ev sakini=", is_instance_valid(HomeLife.cur) and is_instance_valid(HomeLife.cur.sp), " kisiler=", ad)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var koy := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "konoha"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": koy, "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	await _cik()
	var pl = main.player
	var pr = Game.profile
	var now := Time.get_unix_time_from_system()
	pr["age"] = 30
	var lk = ClanWorld.clan_look("", "jonin", koy, true, "adult")
	var id = Friends.inst()._make_friend("Hana Mori", "", lk, 90, "Eşin")
	Friends.all()[id]["romance"] = "eş"
	Friends.all()[id]["rank"] = 2
	Friends.all()[id]["job"] = "antrenman"
	pr["spouse"] = id
	pr["children"] = []
	for i in 3:
		var k = {"name": "Mori %s" % ["Aki", "Beni", "Chika"][i], "gender": "f", "clans": [], "born": now - 5000.0 - i * 900.0}
		KidLife.kid_id(k); KidLife.ensure(k)
		pr["children"].append(k)
	Friends.all()[id]["job_until"] = now + 99999.0
	pr["children"] = JSON.parse_string(JSON.stringify(pr["children"]))   # kayıttan yüklenmiş gibi
	var env = Game.world.env
	# 1) gündüz okul: işaretin gösterdiği yere git
	env.time_of_day = 0.4
	print("CE metin gunduz: ", KidLife.stage_text(pr["children"][0]))
	var yp: Vector3 = SchoolVisit.yard()
	print("CE okul isareti ", yp, " evden uzaklik ", yp.distance_to(HomeLife.door_pos()))
	pl.global_position = Vector3(yp.x, Game.ground_height(yp.x, yp.z) + 1.0, yp.z)
	for i in 30:
		await _w(0.5)
		if is_instance_valid(SchoolVisit.cur): break
	await _w(1.5)
	if is_instance_valid(SchoolVisit.cur):
		for n in SchoolVisit.cur.nodes:
			print("CE okulda ", n.display_override, " isarete uzaklik %.0f m, gorunur %s" % [n.global_position.distance_to(yp), n.is_visible_in_tree()])
	else: print("CE OKULDA KIMSE YOK")
	if OS.get_environment("FOTO") != "" and is_instance_valid(SchoolVisit.cur):
		pl.global_position = SchoolVisit.cur.c + Vector3(0, 1, 6)
		await _w(1.5)
		get_viewport().get_texture().get_image().save_png("../_tmp/ce_okul_%s.png" % koy)
	for it in Interact.items:
		if String(it.get("room", "")) == "academy" and String(it.get("vid", koy)) == koy:
			Interiors.inst.enter(it); break
	for i in 40:
		await _w(0.2)
		if Interiors.inst.inside != "" and not Interiors.inst.busy: break
	var sinif := []
	for n in Interiors.inst.npcs:
		if is_instance_valid(n) and n.has_meta("school_kid"): sinif.append([n.display_override, n.global_position - Interiors.inst.origin, SchoolVisit.opts(n).size()])
	print("CE SINIF ", Interiors.inst.inside, " ", sinif)
	if not sinif.is_empty():
		for n in Interiors.inst.npcs:
			if is_instance_valid(n) and n.has_meta("school_kid"):
				SchoolVisit.opts(n)[0]["cb"].call(); break
		Hud.close_dialog()
		print("CE izinli: okulda=", pr["children"].map(func(k): return KidLife.at_school(k)))
	await _cik()
	await _gir()
	_ev("GUNDUZ EV (biri izinli, es iste)")
	env.time_of_day = 0.63
	await _w(11.0)
	_ev("AKSAMUSTU, BEKLEYINCE")
	await _cik()
	# 2) gece ev
	env.time_of_day = 0.85
	print("CE metin gece: ", KidLife.stage_text(pr["children"][0]))
	await _w(1.0)
	await _gir()
	_ev("GECE EV")
	await _cik()
	# 3) gündüz doğum
	env.time_of_day = 0.45
	pr["baby_due"] = now - 1.0
	await _w(4.0)
	print("CE sanci=", pr.get("birth_wait", 0.0))
	if float(pr.get("birth_wait", 0.0)) <= 0.0: pr["baby_due"] = now; pr["birth_wait"] = now
	await _gir()
	_ev("GUNDUZ DOGUM")
	for i in 45:
		await _w(1.0)
		if is_instance_valid(HomeLife.cur) and HomeLife.cur.newborn.is_empty() and not HomeLife.cur.busy: break
	_ev("DOGUM SONRASI")
	print("CE bebek tanisti=", pr["children"][-1].get("met", false), " cocuk sayisi ", pr["children"].size())
	print("CE BITTI")
	get_tree().quit()
