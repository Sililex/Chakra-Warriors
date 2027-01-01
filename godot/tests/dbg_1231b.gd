extends Node
## 2026-12-31 oyuncu bildirimleri: aile gözleri, takım buluşması, odadan ışınlanma, sığınak düzeni, köprü tabliyesi + araba, görünmezlik
const KOP := [Vector2(4055.37, -34687.54), Vector2(12651.72, -24281.21), Vector2(-11393.74, -13348.32), Vector2(-11449.44, -17023.3)]
var main: Node
var cam: Camera3D
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("SO %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _cek(ad: String, k: Vector3, h: Vector3) -> void:
	cam.global_position = k
	cam.look_at(h)
	cam.make_current()
	await _w(1.2)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/liste30/b_%s.jpg" % ad, 0.88)
	main.player.cam.make_current()
func _gorunur() -> String:
	var m = main.player.model
	var n := 0
	for x in m.find_children("*", "MeshInstance3D", true, false):
		if x.is_visible_in_tree() and x.mesh != null: n += 1
	return "%s ag=%d kamera=%.1f" % [m.is_visible_in_tree(), n, main.player.cam_cur_dist]
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uchiha", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var pl = Game.player
	pl.set("god", true)
	var B := OS.get_environment("BOLUM")
	if B == "aile": await _aile()
	elif B == "sig": await _sig(pl)
	elif B == "kopru": await _kopru(pl)
	elif B == "kukla": await _kukla(pl)
	print("SO BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
func _aile() -> void:
	# kader: her klanla 60 aile
	for kl in ["uchiha", "hyuga", "chinoike"]:
		var acik := 0; var top := 0; var gucler := []
		for k in 40:
			Game.profile["clan"] = kl
			Game.profile["friends"] = {}
			for a in ["kin_made", "kin_ids", "yas_kur"]: Game.profile.erase(a)
			Game.profile["kin_fate"] = {"ev": "ikisi", "sib": [{"f": false, "elder": true}], "care": ""}
			Kin.ensure()
			for f in Friends.all().values():
				if not f.has("kin"): continue
				top += 1
				if int(f["eye"][0]) > 0: acik += 1
				if f["kin"] in ["baba", "anne"]: gucler.append(int(f["pupil_lv"]))
		print("SO goz %s %d/%d acik, ebeveyn gucu %d-%d" % [kl, acik, top, gucler.min(), gucler.max()])
	Game.profile["clan"] = "uchiha"
	# eski kayıt: göz kurulmamış, ebeveyn Güçsüz
	for f in Friends.all().values():
		f["clan"] = "uchiha"; f["eye"] = [0, 0]; f.erase("goz_kur")
		if f.get("kin", "") in ["baba", "anne"]: f.erase("pupil_lv")
	Kin._goz_t = 0.0
	Kin.tick(0.1)
	_ok("eski_kayit", Friends.all().values().all(func(f): return f.get("goz_kur", false) and (not f.get("kin", "") in ["baba", "anne"] or f.has("pupil_lv"))))
	var b := Kin.id_of("baba")
	Game.profile["level"] = 10
	var a1 := int(Friends.arch(Friends.all()[b])["level"])
	Game.profile["level"] = 200
	var a2 := int(Friends.arch(Friends.all()[b])["level"])
	_ok("baba_oyuncuya_gore_degil", absi(a1 - a2) <= 1, "%d / %d" % [a1, a2])
	var an: Dictionary = Friends.all()[Kin.id_of("anne")]
	var iz := []
	an["eye"] = [0, 0]
	for k in 12:
		Kin.goz_ilerle(an, "yas", "Deneme")
		iz.append(an["eye"].duplicate())
	_ok("yasla_ilerler", int(an["eye"][0]) == 4, str(iz))
	print("SO gunluk ", an["log"])
	# gerçek ölüm akışı
	for f in Friends.all().values(): f["eye"] = [0, 0]
	KinDrama.died_far(b, "Görevde öldü")
	Kin._goz_t = 0.0
	Kin.tick(0.1)
	print("SO baba olunce ", Friends.all().values().filter(func(f): return f.has("kin")).map(func(f): return [f["kin"], f["eye"], f["status"]]))
	# dünya kaydıyla eş
	var p: Dictionary = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q))[0]
	var t := {"wid": p["id"], "eye": [1, 3], "status": ""}
	p["eye"] = [4, 3]
	WorldDay.goz_esle(t)
	_ok("tanidik_gozu_es", int(t["eye"][0]) == 4)
	# damdan gelen oyuncu, takım buluşması
	GeninSquad.ensure_formed()
	var sq: Dictionary = GeninSquad.data()
	var pl = Game.player
	var at: Vector3 = Exams.find_point(["training"])
	print("SO bulusma ", at.round(), " zemin ", snappedf(Game.ground_height(at.x, at.z), 0.1))
	var m: Dictionary = Missions._from_spec("konoha", LazyFx.g("MissionGen").specs("konoha", ["D"], 1)[0])
	sq["pending"] = m
	sq["meet"] = [at.x, at.y, at.z]
	Game.profile.erase("waypoint")
	pl.global_position = at + Vector3(60, 5, 0)
	await _w(1.2)
	_ok("isaret_geri_geldi", Game.profile.get("waypoint") is Array)
	for k in 12:
		pl.global_position = at + Vector3(6, 26, 0)
		pl.velocity = Vector3.ZERO
		await _w(0.1)
	_ok("damdan_bulusma", not sq.has("meet") and not Missions.active().is_empty() and not Game.profile.get("waypoint") is Array)
	Hud.close_dialog()
func _sig(pl) -> void:
	cam = Camera3D.new(); cam.fov = 66.0; cam.far = 4000.0; main.add_child(cam)
	main.world.env.time_of_day = 0.42
	Orgs.flags()["rogue"] = true
	Orgs.flags()["rogue_from"] = "konoha"
	Game.profile["level"] = 90
	var ms: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q)).slice(0, 5)
	LazyFx.g("PlayerOrg")._create("kekkei", "", "Deneme")
	for p in ms:
		p["porg"] = true
		if not String(p["id"]) in LazyFx.g("PlayerOrg").D()["members"]: LazyFx.g("PlayerOrg").D()["members"].append(String(p["id"]))
	LazyFx.g("PlayerOrg").D()["yapi"] = ["kule", "ambar", "talim", "sifa"]
	Hud.close_dialog()
	# yılan ininden sığınağa
	var p0: Vector3 = pl.global_position
	await Interiors.inst.enter({"pos": p0, "out": p0, "room": "snake_lab", "kind": "enter", "path": "yilan"})
	await _w(1.0)
	print("SO in cikislari ", Interiors.inst.items.filter(func(i): return i["kind"] == "exit").size(), " gorunur ", _gorunur())
	var o: Vector3 = Interiors.inst.origin
	for c in [["merdiven1", Vector2(-22.6, 33.0)], ["merdiven2", Vector2(0.4, 63.0)]]:
		var q: Vector3 = Interiors.inst.L(c[1].x, 0, c[1].y - 4.0)
		var od: Vector3 = Interiors.inst.L(-20.0 if c[0] == "merdiven1" else 3.0, 2.4, (31.0 if c[0] == "merdiven1" else 70.0) - 4.0)
		await _cek(c[0], od, q + Vector3.UP * 2.0)
	pl.global_position = Interiors.inst.L(0.8, 0.1, 60.0)
	Interiors.inst._prev.clear()
	Interiors.inst._safe.clear()
	await _w(0.4)
	print("SO yer ", pl.global_position - Interiors.inst.origin, " cikislar ", Interiors.inst.items.filter(func(i): return i["kind"] == "exit").map(func(i): return i["pos"] - Interiors.inst.origin), " zemin ", Interiors.inst.inside)
	print("SO derin yazi ", Interact.nearest(pl.global_position).get("label", "-"))
	if OS.get_environment("KISA") != "":
		Progress.interact(Interact.nearest(pl.global_position))
		await _w(2.0)
		_ok("merdivenle_cikis", Interiors.inst.inside == "")
		return
	main.isinlan(Orgs.hideout_spawn(), 6.0)
	await _w(3.0)
	_ok("inden_siginaga", Interiors.inst.inside == "" and Vector2(pl.global_position.x - Orgs.hideout_pos().x, pl.global_position.z - Orgs.hideout_pos().z).length() < 40.0)
	Orgs._ensure_hideout()
	await _w(6.0)
	Hud.close_dialog()
	var n: Node3D = Orgs._hideout_node
	var g := n.global_position; var fz := n.global_transform.basis.z.normalized(); var fx := n.global_transform.basis.x.normalized()
	Hud.visible = false
	for v in [["avlu_on", fz * 32.0 + Vector3.UP * 11.0], ["avlu_sag", fz * 22.0 + fx * 20.0 + Vector3.UP * 8.0], ["avlu_sol", fz * 24.0 - fx * 20.0 + Vector3.UP * 8.0], ["ates", fz * 14.0 + fx * 2.0 + Vector3.UP * 3.0]]:
		await _cek(v[0], g + v[1], g + fz * (9.0 if v[0] != "ates" else 8.0))
	Hud.visible = true
	pl.global_position = g + fz * 3.0 + Vector3.UP * 0.5
	await _w(0.5)
	for tur in 3:
		Progress.interact(Interact.items.filter(func(i): return String(i.get("room", "")) == "rogue_hideout")[0])
		await _w(0.5)
		while Interiors.inst.busy: await _w(0.1)
		await _w(1.0)
		var a := _gorunur()
		if tur == 0:
			Hud.close_dialog()
			var I = Interiors.inst
			for yer in [[-3.1, 21.7, "kazan banki"], [2.0, 25.0, "kazan arkasi"], [-2.0, 19.8, "kazan onu"]]:
				pl.global_position = I.L(yer[0], 0.1, yer[1])
				pl.yaw = rad_to_deg(atan2(-(I.L(0, 0, 23.0).x - pl.global_position.x), -(I.L(0, 0, 23.0).z - pl.global_position.z))) if yer[2] != "masa" else 180.0
				await _w(0.8)
				print("SO %s: %s" % [yer[2], Interact.nearest(pl.global_position).get("label", "-")])
			Hud.visible = false
			await _cek("ic_ates", I.L(6.5, 4.2, 14.5), I.L(-1.0, 0.8, 23.0))
			Hud.visible = true
		await Interiors.inst.exit()
		await _w(0.6)
		print("SO tur %d iceride %s | disarida %s" % [tur, a, _gorunur()])
func _kopru(pl) -> void:
	cam = Camera3D.new(); cam.fov = 66.0; cam.far = 4000.0; main.add_child(cam)
	main.world.env.time_of_day = 0.42
	print("SO kopru sayisi ", Game._yaban_kopru.size())
	var C := Vector3(-500, 0, 750)
	var l: Array = Game._yaban_kopru.duplicate()
	l = l.filter(func(k): return k[0].distance_to(C) > 1900.0 and k[0].distance_to(k[1]) > 25.0)
	l.sort_custom(func(a, b): return a[0].distance_to(C) < b[0].distance_to(C))
	var PR = load("res://scripts/world/parsel.gd")
	var sec: Array = [l[0]]
	for q in KOP:
		sec.append(Game._yaban_kopru.filter(func(z): return Vector2(z[0].x - q.x, z[0].z - q.y).length() < 1.0)[0])
	l = sec
	for k in l.size():
		var u: Vector3 = l[k][0]; var v: Vector3 = l[k][1]
		var d := ((v - u) * Vector3(1, 0, 1)).normalized()
		var s := d.cross(Vector3.UP)
		pl.respawn(u - d * 14.0 + Vector3.UP)
		await _w(1.0)
		var t0 := Time.get_ticks_msec()
		while not PR.ben.hazir(200.0) and Time.get_ticks_msec() - t0 < 25000: await _w(0.3)
		await _w(1.0)
		# tabliye çarpışmayla aynı kotta mı
		var sp = pl.get_world_3d().direct_space_state
		var f := []
		for i in 7:
			var q: Vector3 = u.lerp(v, (i + 0.5) / 7.0)
			var h = sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, q.y + 9, q.z), Vector3(q.x, q.y - 9, q.z), 1))
			f.append(snappedf(Game.ground_height(q.x, q.z) - (h["position"].y if not h.is_empty() else -99.0), 0.01))
		print("SO kopru %d %s tabliye - carpisma %s" % [k, u.round(), f])
		if k != 1: continue
		# köprünün 45 m yanından karşıya yürüyen tüccar + araba
		var a: Vector3 = u - d * 32.0 + s * 34.0; var b: Vector3 = v + d * 34.0 + s * 30.0
		a.y = Game.ground_height(a.x, a.z); b.y = Game.ground_height(b.x, b.z)
		var npc := QuestNPC.new()
		npc.display = "Tüccar"
		main.add_child(npc)
		npc.global_position = a
		print("SO duz bedel %.0f uzunluk %.0f" % [Missions._yol_bedel(a, b), a.distance_to(b)])
		npc.path = [a.lerp(b, 0.25), a.lerp(b, 0.5), a.lerp(b, 0.75), b]
		npc.mode = "escort"; npc.speed = 5.6
		MissionWork.I().cart_begin(npc)
		var kop := 0; var islak := 0; var dusuk := 0
		t0 = Time.get_ticks_msec()
		while npc.path_i < npc.path.size() and Time.get_ticks_msec() - t0 < 42000:
			Missions._eskort_kopru(npc)
			pl.global_position = npc.global_position + s * 4.0 + Vector3.UP * 0.3
			pl.velocity = Vector3.ZERO
			if Game.islak(npc.global_position.x, npc.global_position.z): islak += 1
			var ct: Node3D = MissionWork.I().cart_d["cart"]
			if ct.global_position.distance_to((u + v) * 0.5) < 6.0:
				kop += 1
				if kop == 3: await _cek("araba%d" % k, (u + v) * 0.5 + s * 17.0 + Vector3.UP * 6.0, (u + v) * 0.5)
			await _w(0.1)
		_ok("araba_%d" % k, npc.path_i >= npc.path.size() and kop > 0, "sure %.0f sn, kopruda %d, suda %d olcum, kalan %.0f m" % [(Time.get_ticks_msec() - t0) / 1000.0, kop, islak, npc.global_position.distance_to(b)])
		npc.queue_free()
func _kukla(pl) -> void:
	cam = Camera3D.new(); cam.fov = 66.0; main.add_child(cam)
	Game.profile["level"] = 60
	Game.profile["active_mission"] = {"exam": "chunin", "title": "Chūnin", "desc": "", "type": "story", "rank": "B", "count": 1, "progress": 0}
	ChuninExam.st = {"tower": pl.global_position, "field": ChuninExam._field()}
	ChuninExam.stage = 3
	var p0: Vector3 = pl.global_position
	await Interiors.inst.enter({"pos": p0, "out": p0, "room": "chunin_hall", "kind": "enter"})
	await _w(1.0)
	var ar: Vector3 = Interiors.inst.origin + Vector3(0, 0, -Interiors.HALL_D * 0.5)
	ChuninExam.st["arena"] = ar
	ChuninExam.st["opponents"] = [ChuninExam._field()[4][0], ChuninExam._field()[5][0]]
	ChuninExam.st["prelim_i"] = 0
	ChuninExam._next_prelim()
	await _w(1.0)
	Hud.close_dialog()
	print("SO mac basladi ", ChuninExam._duel_live())
	var cikis: Dictionary = Interact.items.filter(func(i): return i.get("interior", false) and i["kind"] == "exit")[0]
	Progress.interact(cikis)
	await _w(1.5)
	_ok("macta_cikilmaz", Interiors.inst.inside == "chunin_hall")
	Jutsu.clan.c_kugutsu_no_jutsu(pl) if Jutsu.get("clan") != null and Jutsu.clan.has_method("c_kugutsu_no_jutsu") else ClanConstruct.spawn(pl, "puppet", 1, Jutsu._jd("kugutsu_no_jutsu"))
	await _w(1.6)
	var ks := get_tree().get_nodes_in_group("clan_construct")
	_ok("kukla_iceride", ks.size() > 0 and absf(ks[0].global_position.y - ar.y) < 3.0 and ks[0].global_position.distance_to(pl.global_position) < 30.0, str(ks.map(func(q): return [snappedf(q.global_position.y - ar.y, 0.1), q.cokuk])))
	if ks.size() > 0:
		await _cek("kukla", ks[0].global_position + Vector3(4.5, 2.2, 4.5), ks[0].global_position + Vector3.UP)
	var e = ChuninExam.st["duel"]
	e.hp = 0.0
	e.die({"src": pl})
	await _w(0.4)
	print("SO rakip oldu ", not is_instance_valid(e) or e.is_dead())
	ChuninExam.stage = 0
	Progress.interact(cikis)
	await _w(2.0)
	_ok("mac_bitince_cikilir", Interiors.inst.inside == "")
