extends Node
## 2026-12-27 akşam listesi: Akatsuki istihbaratı, ilhaklı köyün ayrılması, evliyken randevu, altıncı zirve koltuğu,
## Kage geliştirmelerinin yeri, eski kayıttaki yapıların taşınması, sinmeden sessiz suikast olmaması. BOL=mantik|zirve|harita
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/ak_%s.png" % ad)
func _bekle() -> void:
	for i in 60:
		await _w(0.25)
		if not Interiors.inst.busy: break
	await _w(0.8)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var bol := OS.get_environment("BOL")
	var kv := {"mantik": "konoha", "zirve": "shimo", "harita": "kumo"}.get(bol, "konoha") as String
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": kv, "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle()
	Game.profile["rank"] = 6
	print("AK kage ", Kage.is_kage(), " koy ", Progress.home())
	await call("_" + (bol if bol != "" else "mantik"))
	print("AK BITTI")
	get_tree().quit()


func _harita() -> void:
	await _w(8.0)
	Menus.region_map(main)
	await _w(6.0)
	await _foto("harita_yakin")
	var mv: Control = null
	for n in get_tree().root.find_children("*", "Control", true, false):
		if n.get_script() != null and String(n.get_script().resource_path).ends_with("map_view.gd"): mv = n
	print("AK harita ", mv)
	if mv:
		var O: Vector3 = Game.kumo_bl.O
		mv.ayarla(Vector2(O.x, O.z), 1.4)
		await _w(5.0)
		await _foto("harita_kumo")
		mv.ayarla(Vector2(O.x, O.z), 6.0)
		await _w(5.0)
		await _foto("harita_uzak")


func _mantik() -> void:
	var KO = LazyFx.g("KageOrders")
	var WR = LazyFx.g("WorldRelations")
	Kage.st()
	Kage._ensure_squads()
	# --- ilhak
	WR.annex("kusa", "konoha")
	print("AK ilhak ", WR.annexed("kusa"), " savas ", WR.at_war("konoha", "kusa"), " secenek ", KO.war_options("konoha").filter(func(o): return String(o["label"]).contains("Kusa")).map(func(o): return o["label"]))
	KO.declare("konoha", "kusa", true)
	print("AK savas sonrasi ilhak='", WR.annexed("kusa"), "' savas ", WR.at_war("konoha", "kusa"))
	WR.annex("taki", "konoha")
	WR.change("konoha", "taki", -200)
	print("AK iliski cokunce ilhak='", WR.annexed("taki"), "' iliski ", WR.rel("konoha", "taki"))
	Hud.close_dialog()
	# --- Akatsuki
	KO.aka_menu("konoha")
	print("AK orgut yokken: ", WorldAkatsuki.exists())
	Hud.close_dialog()
	var ps: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q) and String(q["village"]) != "konoha" and int(q["rank"]) >= 2 and String(q.get("kage", "")) == "")
	ps.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	var sl := []
	for i in 10:
		sl.append(String(ps[i]["id"]) if i < 6 else "")
	var d: Dictionary = WorldAkatsuki.D()
	d["leader"] = sl[0]
	d["slots"] = sl
	d["assign"] = {"1": "shukaku", "2": "kurama"}
	KO.aka_menu("konoha")
	await _w(0.5)
	await _foto("aka_menu")
	Hud.close_dialog()
	var say := {}
	for i in 40:
		var js: Array = KO.aka_joninler("konoha")
		if js.is_empty():
			var np: Dictionary = WorldPeople.new_person("konoha", 3)
			np["loyalty"] = 20 + (i % 5) * 15
			js = [np]
		var p: Dictionary = js[0]
		KO._aka_yolla_jonin(String(p["id"]))
		var kayip: bool = p.get("missing", false)
		KO.D()["casus"][0]["bit"] = 0.0
		KO._aka_t = 0.0
		KO.tick(0.1)
		var son := "oldu" if not WorldPeople.alive(p) else ("kacti" if WorldPeople.is_rogue(p) else "dondu")
		if not kayip or p.get("missing", false): son += "-HATA"
		say[son] = int(say.get(son, 0)) + 1
		if i == 1: print("AK rapor: ", (Kage.st()["log"] as Array).slice(-2) if Kage.st().get("log") is Array else "")
		Hud.close_dialog()
	print("AK jonin sonuc ", say, " kademe ", KO.aka_kademe(), " uye ", WorldAkatsuki.members().size())
	print("AK metin\n", KO.aka_rapor_metni())
	for i in 12:
		var sq: Dictionary = Kage.st()["squads"][0]
		sq["status"] = "hazır"
		KO._aka_yolla_takim(0)
		Kage._finish_job(sq)
		Hud.close_dialog()
		print("AK takim ", sq["status"], " uye ", (sq["members"] as Array).size(), " guc ", sq["power"], " is ", sq["job"])
		if (sq["members"] as Array).size() < 2: break
	var hn: Dictionary = WorldPeople.new_person("konoha", 3)
	hn["level"] = 150
	WorldAkatsuki.D().erase("rec_t")
	KO._aka_don(hn)
	Hud.close_dialog()
	print("AK ihanet kacak=", WorldPeople.is_rogue(hn), " yuzuk ", WorldAkatsuki.slot_of(String(hn["id"])))
	# --- evliyken randevu
	var fid: String = Friends.add_person("Aki", {"gender": "f", "hair_style": "uzun"}, 2, "ninja", "konoha", main.player.global_position + Vector3(2, 0, 0))
	var f: Dictionary = Friends.all()[fid]
	f["romance"] = "eş"
	f["love"] = 90
	f["bond"] = 90
	f["age"] = 25
	Game.profile["spouse"] = fid
	print("AK es secenek ", Friends._date_opt(fid)["label"], " kiminle ", Friends.with_player(fid))
	var ev: Array = Interact.items.filter(func(it): return String(it.get("room", "")) == "home_player")
	if not ev.is_empty():
		main.player.respawn(ev[0]["pos"])
		await _w(1.0)
		Interiors.inst.enter(ev[0])
		await _bekle()
		print("AK icerde ", Interiors.inst.inside)
		Friends.begin_activity(fid, "date")
		await _w(6.0)
		print("AK randevu: icerde='", Interiors.inst.inside, "' kiminle ", Friends.with_player(fid), " evde ", HomeLife.spouse_home())
		await _foto("randevu")
	# --- sinmeden suikast yok
	var AW = LazyFx.g("Awareness")
	print("AK suikast hedefi (ayakta) ", AW.td_target, " sin ", main.player.lay_low)
	# --- Kage geliştirmeleri + eski yapı
	var k: Dictionary = Kage.st()
	for u in ["akademi", "hastane", "savunma", "pazar", "istihbarat"]: k["upg"][u] = 2
	var KI = LazyFx.g("KageInvest")
	KI.D("konoha")["ryokan"] = {"state": "hazir", "left": 0, "x": 0.0, "n": 0.0, "yaw": 0.0}
	KI.D("konoha")["dojo"] = {"state": "hazir", "left": 0, "x": 60.0, "n": -40.0, "yaw": 0.0}
	Kage.decorate()
	await _w(14.0)
	print("AK yatirim ", KI.D("konoha"), " kurulu ", KI.built.keys())
	if is_instance_valid(Kage._decor):
		var i := 0
		for m in Kage._decor.get_children():
			print("AK dekor ", m.name, " ", m.global_position, " zemin ", Game.ground_height(m.global_position.x, m.global_position.z), " yol ", Game.road_dist(m.global_position.x, m.global_position.z))
		for m in Kage._decor.get_children():
			if i >= 14: break
			if i % 4 == 0:
				var cam := Camera3D.new()
				main.add_child(cam)
				cam.global_position = m.global_position + Vector3(14, 12, 18)
				cam.look_at(m.global_position + Vector3(0, 3, 0))
				cam.current = true
				await _w(1.0)
				await _foto("dekor_%d" % (i / 4))
				cam.queue_free()
			i += 1


func _zirve() -> void:
	var KS = LazyFx.g("KageSummit")
	Game.profile["village_city"] = {"shimo": {"t": 1.0, "by": "player"}}
	print("AK altinci ", KS.sixth(), " uyeler ", KS.members())
	for host in ["konoha", "tetsu"]:
		while Interiors.inst.busy: await _w(0.3)
		if Interiors.inst.inside != "":
			Interiors.inst.exit()
			await _bekle()
		KS.D()["cur"] = {}
		KS._topla(host, KS.agenda(host))
		KS.cur()["arr"] = {}
		await _w(0.5)
		Hud.close_dialog()
		var it: Dictionary = Interact.items.filter(func(x): return String(x.get("vid", "")) == "shimo" and String(x.get("room", "")).ends_with("kage"))[0]
		main.player.respawn(it["pos"])
		await _w(0.5)
		if host == "tetsu":
			Interiors.inst.enter({"kind": "enter", "room": "summit", "vid": "tetsu", "pos": it["pos"], "out": it["pos"]})
		else:
			Interiors.inst.enter(it)
			await _bekle()
			Interiors.inst.switch_room("zirve", host)
		await _bekle()
		await _w(2.0)
		var k: Array = Interact.items.filter(func(x): return String(x["kind"]) == "summit_seat")
		print("AK zirve ", host, " icerde ", Interiors.inst.inside, " oturan ", KS.seated().map(func(s): return s["vid"]), " koltuk noktasi ", k.map(func(x): return x["pos"]), " ek model ", get_tree().root.find_children("sancak_shimo*", "", true, false).map(func(n): return n.is_visible_in_tree()))
		if k.is_empty(): continue
		var yan: Vector3 = (k[0]["pos"] - Interiors.inst.origin) * Vector3(1, 0, 1)
		yan = Vector3(1, 0, 0) if absf(yan.x) < 1.0 else Vector3(-0.42, 0, -0.9)
		main.player.global_position = k[0]["pos"] + yan * 1.2 + Vector3(0, 0.1, 0)
		Interiors.inst._prev.clear()
		Interiors.inst._safe.clear()
		for q in 16:
			await _w(0.05)
			var L2: Vector3 = main.player.global_position - Interiors.inst.origin
			if q < 6 or q == 15: print("AK iz ", L2, " kol ", main.player.get_slide_collision_count(), " ", main.player.get_slide_collision(0).get_collider() if main.player.get_slide_collision_count() else null, " mesgul ", Interiors.inst.busy, " kilit ", main.player.input_locked)
		var n: Dictionary = Interact.nearest(main.player.global_position)
		print("AK yakin ", n.get("kind"), " ", n.get("label"))
		Progress.interact(n)
		await _w(5.0)
		print("AK oturdu canli=", KS.meeting_live(), " poz ", main.player.global_position, " koltuga ", main.player.global_position.distance_to(k[0]["pos"]))
		var pp: Vector3 = main.player.global_position
		var o: Vector3 = Interiors.inst.origin
		var orta := pp
		orta = o + Vector3(0, 0, 0)
		print("AK oda merkezi ", o)
		for c in get_tree().root.find_children("*", "CanvasLayer", true, false): c.visible = false
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.fov = 75
		var ileri: Vector3 = Vector3(-sin(main.player.model.global_rotation.y), 0, -cos(main.player.model.global_rotation.y))
		for a in 2:
			var y: Vector3 = -main.player.model.global_basis.z if a == 0 else main.player.model.global_basis.z
			cam.global_position = pp + y * 5.5 + Vector3.UP * 3.2
			cam.look_at(pp + Vector3.UP * 0.8)
			cam.current = true
			await _w(0.8)
			await _foto("alti_%s_%d" % [host, a])
		for v in Interiors.inst.npcs:
			if is_instance_valid(v) and v.has_meta("summit_kage") or (is_instance_valid(v) and "spec" in v and v.spec.has("summit_kage")): print("AK kisi ", v.name)
		for sk in get_tree().root.find_children("*", "Skeleton3D", true, false):
			if not sk.is_visible_in_tree() or absf(sk.global_position.y - pp.y) > 6.0 or sk.global_position.distance_to(pp) > 16.0: continue
			var h: int = sk.find_bone("pelvis") if sk.find_bone("pelvis") >= 0 else sk.find_bone("Hips")
			var hp: Vector3 = sk.global_transform * sk.get_bone_global_pose(maxi(h, 0)).origin
			var own: Node = sk
			while own != null and not own.has_method("face_dir") and own.get("display_override") == null: own = own.get_parent()
			print("AK iskelet ", own.get("display_override") if own else "", " kok ", own.global_position - o if own else Vector3.ZERO, " kalca ", hp - o, " olcek ", sk.global_basis.get_scale().x)
		for v in ["konoha", "kiri", "kumo", "iwa", "suna", "shimo"]:
			var ss: Array = Interiors.summit_seat(host, v)
			print("AK koltuk ", v, " ", sin(ss[2]) * ss[1], " ", ss[0] + cos(ss[2]) * ss[1])
		cam.global_position = pp + (Vector3(0, 0, 0)) + main.player.model.global_basis.z * -5.0 + Vector3.UP * 5.2
		cam.rotation_degrees = Vector3(-90, 0, 0)
		cam.fov = 95
		await _w(0.6)
		await _foto("ust_%s" % host)
		cam.queue_free()
		for c in get_tree().root.find_children("*", "CanvasLayer", true, false): c.visible = true
		KS.live = {}
		KS._close()
		KS._kalk()
		Hud.close_dialog()
		await _w(1.0)
		Interiors.inst.exit()
		await _bekle()
		print("AK cikis icerde='", Interiors.inst.inside, "' mesgul ", Interiors.inst.busy)


func _suikast() -> void:
	var AW = load("res://scripts/combat/awareness.gd")
	var pl = main.player
	for sin_ in [false, true]:
		var e: Enemy = Missions._spawn("rogue", pl.global_position + Vector3(4, 0, 0), 1, 1.0)[0]
		await _w(0.6)
		var son := ""
		for i in 20:
			e.set_meta("aw", 0.0)
			e.target = null
			e.velocity = Vector3.ZERO
			pl.lay_low = sin_
			pl.global_position = e.global_position - (e.face_dir() as Vector3) * 1.4
			await get_tree().physics_frame
			AW.scan(pl)
			son = str(AW.td_target)
			if i == 19:
				var ev := InputEventAction.new()
				ev.action = "interact"
				ev.pressed = true
				main._route(ev)
		await _w(1.2)
		print("AK suikast sin=", sin_, " hedef=", son, " dusman oldu=", not is_instance_valid(e) or e.is_dead(), " can=", (e.hp / e.max_hp) if is_instance_valid(e) else -1.0)
		Hud.close_dialog()
		if is_instance_valid(e): e.queue_free()
		await _w(0.5)
