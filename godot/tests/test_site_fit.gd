extends Node
## Sonradan konan yapıların yeri (görev mekânı, kamp, kale, sığınak, barınak, cephe, halk kampı, pano): eski tek nokta araması ile
## yeni ayak izi denetimi aynı noktalarda karşılaştırılır; hakem features.json / pois.json'u kendisi okur.
## SF satırları, son satır SF SONUC. BOARDS=iwa,suna: panosu denetlenecek köyler; görüntüler _tmp/fit/*.png
var main: Node
var F: Array
var fails := 0


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ck(n: String, ok: bool, d := "") -> void:
	if not ok:
		fails += 1
	print("SF %s %s %s" % ["TAMAM" if ok else "HATA", n, d])


func _pts(at: Vector3, r: Rect2) -> Array:
	var out := []
	for i in 9:
		for j in 9:
			out.append(Vector3(at.x + r.position.x + r.size.x * i / 8.0, 0, at.z + r.position.y + r.size.y * j / 8.0))
	return out


## kusurlar: kaya, yer (mezra / han...), su, eğim (> 5.5 m), yol
func _judge(at: Vector3, r: Rect2) -> Array:
	var bad := {}
	var lo := INF
	var hi := -INF
	var near := F.filter(func(f): return Vector2(float(f["x"]) - at.x, -float(f["y"]) - at.z).length() < 160.0)
	for p in _pts(at, r):
		var h: float = Game.terrain_height(p.x, p.z)
		lo = minf(lo, h)
		hi = maxf(hi, h)
		if Game.water_level(p.x, p.z, h) > h:
			bad["su"] = 1
		if Game.road_edge_dist(p.x, p.z) < 0.0:
			bad["yol"] = 1
		for f in near:
			if float(f["r"]) > 0.0 and not String(f["t"]) in ["bridge", "paddy"] and Vector2(float(f["x"]) - p.x, -float(f["y"]) - p.z).length() < float(f["r"]):
				bad["kaya"] = 1
		for q in Game.pois:
			if Vector2(float(q["x"]) - p.x, -float(q["y"]) - p.z).length() < 8.0:
				bad["yer"] = 1
	if hi - lo > 5.5:
		bad["egim"] = 1
	return bad.keys()


func _shot(cam: Camera3D, at: Vector3, n: String, d := 34.0) -> void:
	for k in 2:
		var a := 0.6 + k * 2.4
		cam.global_position = at + Vector3(sin(a) * d, d * 0.55, cos(a) * d)
		var hit = get_viewport().world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 9, 0), cam.global_position, 1))
		if not hit.is_empty():   # arada kaya / bina varsa kamera onun önüne
			cam.global_position = (hit["position"] as Vector3).lerp(at + Vector3(0, 9, 0), 0.08)
		cam.global_position.y = maxf(cam.global_position.y, Game.ground_height(cam.global_position.x, cam.global_position.z) + 4.0)
		cam.look_at(at + Vector3(0, 2, 0))
		cam.current = true
		await _w(0.6)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../_tmp/fit/%s_%d.png" % [n, k]))


func _over(at: Vector3, size: Vector3, own: Node) -> Array:
	var q := PhysicsShapeQueryParameters3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	q.shape = bs
	q.transform = Transform3D(Basis.IDENTITY, at + Vector3(0, size.y * 0.5 + 1.6, 0))
	q.collision_mask = 1
	var out := []
	for h in main.world.get_world_3d().direct_space_state.intersect_shape(q, 32):
		var c = h["collider"]
		if c is CharacterBody3D or (own != null and (own == c or own.is_ancestor_of(c))):
			continue
		out.append(String(c.name))
	return out


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/fit"))
	F = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/features.json"))
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "doton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	for k in 240:
		await _w(0.5)
		if Interiors.inst != null and Interiors.inst.inside != "" and not Interiors.inst.busy and k > 6:
			break
	Hud.close_dialog()
	Interiors.inst.exit()
	await _w(2.0)
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	Hud.show_game_hud(false)
	seed(7)
	var SF = load("res://scripts/world/site_fit.gd")
	_ck("veri hazir", SF.ready())
	# 1) aynı noktalarda eski / yeni
	var kinds := {"mezra": Rect2(-16, -11, 32, 29), "kale": Rect2(-17, -17, 34, 34), "siginak": Rect2(-14, -24, 28, 28), "han": Rect2(-5, -8, 10, 11)}
	var tot := {}
	var worst := 0.0
	var sum := 0.0
	var n := 0
	for v in Game.world_info["villages"]:
		for i in 6:
			var s: Array = Missions._spot(String(v["id"]), 250.0, 1500.0)
			var base := Game.from_map(Vector2(s[0], s[1]))
			for k in kinds:
				var a := Missions.open_ground(base, 30.0)
				var t0 := Time.get_ticks_usec()
				var b: Vector3 = SF.place(base, kinds[k])
				var ms := (Time.get_ticks_usec() - t0) / 1000.0
				worst = maxf(worst, ms)
				sum += ms
				n += 1
				for w in [["eski", a], ["yeni", b]]:
					for bad in _judge(w[1], kinds[k]):
						var key := "%s %s %s" % [k, w[0], bad]
						tot[key] = int(tot.get(key, 0)) + 1
						if w[0] == "yeni" and bad != "egim":
							print("SFX ", v["id"], " ", k, " ", bad, " ", b)
			await get_tree().process_frame
	for k in tot:
		print("SF SAYI %s = %d" % [k, tot[k]])
	print("SF SURE ort=%.1f ms en_uzun=%.1f ms n=%d" % [sum / n, worst, n])
	for k in tot:
		if String(k).contains(" yeni ") and not String(k).ends_with("egim"):
			_ck(k, false, str(tot[k]))
	# 1b) kamp / in / kale / barınak / cephe / halk kampı: oyunun kendi seçicileri, her köyde
	var tm := {}
	var chk := func(name: String, at: Vector3, r: Rect2, t0: int) -> void:
		tm[name] = maxf(float(tm.get(name, 0.0)), (Time.get_ticks_usec() - t0) / 1000.0)
		var bad := _judge(at, r)
		tot[name + " n"] = int(tot.get(name + " n", 0)) + 1
		if not bad.is_empty():
			_ck(name, false, "%s %s" % [at, bad])
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		for i in 3:
			var s: Array = Missions._spot(vid, 250.0, 1500.0)
			var base := Game.from_map(Vector2(s[0], s[1]))
			for kd in ["fort", "outpost", "cave", "lab", "bandit"]:
				var h: float = {"fort": 17.0, "outpost": 16.0, "cave": 13.0, "lab": 13.0}.get(kd, 16.0)
				var t0 := Time.get_ticks_usec()
				chk.call("in " + kd, Missions._lair_site(base, kd), Rect2(-h, -h, h * 2, h * 2), t0)
			var st := {"at": s.duplicate()}
			var t1 := Time.get_ticks_usec()
			var c: Vector3 = Missions._camp_site(st, base)
			chk.call("gizlilik kampi", c, Rect2(-16, -16, 32, 32), t1)
			_ck("kamp sabit " + vid, Missions._camp_site(st, c) == c) if i == 0 else null
			await get_tree().process_frame
		var t2 := Time.get_ticks_usec()
		chk.call("halk kampi", LazyFx.g("VillageCamp").camp_pos(vid), Rect2(-12, -12, 24, 24), t2)
	var OP = LazyFx.g("OrphanPath")
	for i in 8:
		OP.D().erase("shelter")
		var t0 := Time.get_ticks_usec()
		var sp: Vector3 = OP.shelter_pos()
		chk.call("barinak", sp, Rect2(-5, -5, 10, 10), t0)
		if i == 0:
			_ck("barinak sabit", sp.distance_to(OP.shelter_pos()) < 0.1)
	OP.D().erase("shelter")
	var WF = LazyFx.g("WarFront")
	var war: Dictionary = WorldRelations.D()["war"]
	var war0 := war.duplicate(true)
	var great: Array = WorldRelations.GREAT
	for a in great.size():
		for b in range(a + 1, great.size()):
			for v in Game.world_info["villages"]:
				if String(v["id"]) in [great[a], great[b]]:
					continue
				var k: String = WorldRelations.key(great[a], great[b])
				war[k] = {"since": Aging.clock(), "turns": 0, "dead": {great[a]: 0, great[b]: 0}, "front": String(v["id"]), "intel": ""}
				var t0 := Time.get_ticks_usec()
				var c: Vector3 = WF.center_of(k)
				var ax: Vector3 = WF._axis(k.split("|")[0], c)
				for sg in [1.0, -1.0]:
					chk.call("cephe", c + ax * WF.CAMP_GAP * sg, Rect2(-9, -9, 18, 18), t0)
				war.erase(k)
		await get_tree().process_frame
	war.clear()
	war.merge(war0)
	WF._centers.clear()
	for k in tm:
		print("SF KAMP %s n=%d en_uzun=%.0f ms" % [k, tot[k + " n"], tm[k]])
	if OS.get_environment("DATA") == "1":
		print("SF SONUC hata=%d" % fails)
		get_tree().quit()
		return
	# 2) kaya sütununun tam içi: görev mekânı akışı, eski kayıt sığınağı, örgüt üssü
	var cam := Camera3D.new()
	cam.far = 4000.0
	main.add_child(cam)
	var rocks := F.filter(func(f): return String(f["t"]) == "pillar" and float(f["r"]) > 12.0 and Missions._poi_outside(Vector2(float(f["x"]), float(f["y"]))))
	var pl = main.player
	for i in 3:
		var f: Dictionary = rocks[(i + 1) * rocks.size() / 5]
		var kind: String = ["hamlet", "inn", "ruin"][i]
		var at := [float(f["x"]), float(f["y"])]
		var m := {"id": "sf%d" % i, "title": "Test", "brief": "Test", "giver": "Test", "rank": "D", "village": "konoha", "type": "quest", "local": true, "site": {"kind": kind, "at": at.duplicate()},
			"steps": [{"kind": "goto", "at": [at[0] + 5.0, at[1]], "r": 6.0, "name": "Yer", "text": "Git."}, {"kind": "goto", "at": [at[0] + 900.0, at[1]], "r": 6.0, "name": "Uzak", "text": "Git."}]}
		pl.respawn(Game.from_map(Vector2(at[0], at[1] - 90.0)) + Vector3(0, 2, 0))
		await _w(5.0)
		Missions.accept(m)
		await _w(4.0)
		var am: Dictionary = Missions.active()
		if am.is_empty() or not am.has("site"):
			_ck("gorev " + kind, false, "görev açılmadı")
			continue
		var p: Vector3 = Missions._w(am["site"]["at"])
		var st: Array = am["steps"][0]["at"]
		var d := Vector2(float(am["site"]["at"][0]) - at[0], float(am["site"]["at"][1]) - at[1])
		_ck("gorev " + kind, d.length() > 5.0 and absf(float(st[0]) - at[0] - 5.0 - d.x) < 0.1 and float(am["steps"][1]["at"][0]) == at[0] + 900.0, "kayma=%.0f kusur=%s" % [d.length(), _judge(p, SF.SITE_RECT.get(kind, Rect2(-8, -8, 16, 16)))])
		var rc: Rect2 = SF.SITE_RECT.get(kind, Rect2(-8, -8, 16, 16))
		var mid := Vector3(rc.get_center().x, 0, rc.get_center().y)
		var ov := _over(p + mid, Vector3(rc.size.x, 3, rc.size.y), Missions.site_node)
		_ck("katilar " + kind, ov.is_empty(), str(ov))
		await _shot(cam, p, "gorev_" + kind)
		cam.current = false
		Missions.abandon()
		await _w(1.0)
	var rk: Dictionary = rocks[rocks.size() / 2]
	var fl: Dictionary = Orgs.flags()
	fl["hideout"] = [float(rk["x"]), float(rk["y"]) - 10.0]
	var h0: Vector3 = Orgs.hideout_pos()
	_ck("eski kayit siginagi kayadan cikti", not _judge(h0, Rect2(-14, -24, 28, 28)).has("kaya") and h0 == Orgs.hideout_pos(), str(h0))
	var fr: Vector3 = SF.place(Game.from_map(Vector2(float(rk["x"]), float(rk["y"]) + 200.0)), Rect2(-14, -24, 28, 28))
	var fm: Vector2 = Game.to_map(fr)
	fl["hideout"] = [fm.x, fm.y]
	_ck("saglam eski siginak yerinde", Game.to_map(Orgs.hideout_pos()).distance_to(fm) < 0.1)
	fl.erase("hideout")
	# 3) panolar
	for vid in OS.get_environment("BOARDS").split(",", false):
		var v: Dictionary = Game.village(vid)
		var vs = Game.world.find_child("VillageStream", true, false)
		pl.respawn(Game.from_map(Vector2(float(v["x"]), float(v["y"]))) + Vector3(0, 3, 0))
		var bi := {}
		for k in 240:
			await _w(0.5)
			for it in Interact.items:
				if String(it.get("kind", "")) == "bounty_board" and Game.to_map(it["pos"]).distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v["r"]):
					bi = it
			if not bi.is_empty():
				break
		if bi.is_empty():
			_ck("pano " + vid, false, "kurulmadı")
			continue
		await _w(4.0)
		var bp: Vector3 = bi["pos"]
		var ov2 := _over(bp, Vector3(3.0, 1.0, 1.2), null)
		_ck("pano " + vid, ov2.is_empty() and Game.road_edge_dist(bp.x, bp.z) > 0.0, "%s %s" % [bp, ov2])
		await _shot(cam, bp, "pano_" + vid, 12.0)
		cam.current = false
		# köy yatırımları: hepsi 3. kademe (iki ek yapı) ile; gövde kurulmadan önce arsada katı var mı
		var KI = LazyFx.g("KageInvest")
		var nb := 0
		var nx := 0
		var par = KI._village_node(vid)
		for pid in KI.P:
			var t0 := Time.get_ticks_usec()
			var sp: Dictionary = KI.find_spot(vid, pid)
			var ms := (Time.get_ticks_usec() - t0) / 1000.0
			if sp.is_empty():
				print("SF YOK yatirim ", vid, " ", pid, " arsa yok")
				continue
			var pw: Dictionary = KI.P[pid]
			var wp := Game.from_map(Vector2(float(v["x"]) + float(sp["x"]), float(v["y"]) + float(sp["n"])))
			wp.y = Game.ground_height(wp.x, wp.z)
			var sq: float = minf(float(pw["w"]), float(pw["d"])) * 0.7
			var o3 := _over(wp, Vector3(sq, 4, sq), null)
			KI.D(vid)[pid] = {"state": "hazir", "left": 0, "x": sp["x"], "n": sp["n"], "yaw": sp["yaw"], "lv": 3}
			KI._spawn(vid, pid, par)
			await _w(0.4)
			var ax: Dictionary = KI.D(vid)[pid].get("ax", {})
			nx += ax.values().count(true)
			nb += 1
			_ck("yatirim %s %s" % [vid, pid], o3.is_empty() and ax.size() == 2, "%s ek=%s %.0f ms" % [o3, ax, ms])
			if nb == 1:
				await _shot(cam, wp, "yatirim_" + vid, 30.0)
				cam.current = false
		print("SF YATIRIM %s kurulan=%d ek=%d" % [vid, nb, nx])
		Game.profile["invest"].erase(vid)
		KI.refresh(vid)
	print("SF SONUC hata=%d" % fails)
	get_tree().quit()
