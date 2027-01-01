extends Node
## 2026-12-30 listesi: KISIM=ihanet (köyünde hocana saldır, köy ninjaları katılıyor mu), yikim (Chibaku / Chō Shinra / Tengai / Bijūdama evleri yıkıyor mu),
## ez (dev canavarla köyde yürüme), takas (Amenotejikara). Satırlar "L30".
var main: Node
var pl
const VB := preload("res://scripts/world/village_blast.gd")
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _pj():
	for n in get_tree().root.find_children("*", "", true, false):
		if n is PathJutsu: return n
	return null
func _kok() -> Node:
	return LazyFx.g("VillageRuin")._root_of("konoha")
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/liste30/%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "age": "adult", "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.45
	pl = Game.player
	pl.max_hp = 200000.0; pl.hp = 200000.0
	print("L30 HAZIR ev %s" % str(VB.sayim(_kok())))
	match OS.get_environment("KISIM"):
		"ihanet": await _ihanet()
		"yikim": await _yikim()
		"ez": await _ez()
		"takas": await _takas()
		"haber": await _haber()
		"beden": await _beden()
		"doku": await _doku()
		"ucan": await _ucan()
		"kaya": await _kaya()
		"yuz": await _yuz()
		"tarih": await _tarih()
		"canavar": await _canavar()
		"goz":
			_goz()
			await _ekran()
	print("L30 BITTI")
	get_tree().quit()
func _ninjalar(r: float) -> Array:
	return get_tree().get_nodes_in_group("talkers").filter(func(v): return is_instance_valid(v) and not v.is_queued_for_deletion() and v.visible and (v is Villager or v is ClanResident) and LazyFx.g("Friends").is_ninja(v) and v.global_position.distance_to(pl.global_position) < r)
func _ihanet() -> void:
	var c: Vector3 = LazyFx.g("VillageFall").center("konoha")
	pl.global_position = Missions.open_ground(c + Vector3(30, 0, 60), 20.0) + Vector3.UP
	await _w(6.0)
	var ns := _ninjalar(60.0)
	print("L30 cevrede ninja %d: %s" % [ns.size(), str(ns.map(func(v): return String(v.display)))])
	if ns.is_empty(): return
	pl.global_position = ns[0].global_position + Vector3(3, 1, 0)
	await _w(0.5)
	LazyFx.g("Crime").on_struck(ns[0])
	for k in 14:
		await _w(1.5)
		for e in get_tree().get_nodes_in_group("fighters"):   # hocayı öldür
			if k == 1 and e is Enemy and not e.dead and e.global_position.distance_to(pl.global_position) < 15.0:
				e.take_hit({"dmg": 99999.0, "kind": "heavy", "attacker": pl})
				break
		if k == 4 and not Orgs.is_rogue(): Orgs._defect_apply()
		var iz := _ninjalar(60.0)
		var sal := get_tree().get_nodes_in_group("fighters").filter(func(e): return e is Enemy and not e.dead and e.target == pl and e.global_position.distance_to(pl.global_position) < 90.0)
		print("L30 %4.1f sn kacak=%s kan=%s baskin=%s dalga=%s | saldiran %d | izleyen %s" % [k * 1.5, Orgs.is_rogue(), Orgs.blood_on(), not Orgs._raid.is_empty(), Orgs._raid.get("wave"), sal.size(),
			str(iz.map(func(v): return "%s/%s avci=%s dost=%s %dm" % [String(v.display), v.get("role"), Orgs._hunter(v), Orgs._spared(v), int(v.global_position.distance_to(pl.global_position))]))])
func _yikim() -> void:
	Orgs._defect_apply()
	pl.set_physics_process(false)
	var c: Vector3 = LazyFx.g("VillageFall").center("konoha")
	var fxa = LazyFx.g("DojutsuFXA")
	var pj = _pj()
	print("L30 pj %s" % str(pj))
	var n0: Vector2i = VB.sayim(_kok())
	var yer := [["chibaku", Vector3(60, 0, 120)], ["cho", Vector3(-150, 0, 120)], ["tengai", Vector3(150, 0, -40)], ["bijudama", Vector3(-160, 0, -120)]]
	for y in yer:
		pl.global_position = Missions.open_ground(c + y[1], 25.0) + Vector3.UP
		pl.velocity = Vector3.ZERO
		await _w(3.0)
		pl.set_meta("tendo_until", 0.0)
		match y[0]:
			"chibaku": fxa.chibaku_tensei(pj, pl, null)
			"cho": fxa._shinra(pj, pl, pl.global_position + Vector3.UP, 42.0, 2.0)
			"tengai": pj.p_tengai_shinsei(pl, null)
			"bijudama": TailedBeasts.fire_ball(pl, pl.global_position + Vector3.UP * 30.0, Vector3(0.6, -0.5, 0.2), 7.0, Color(0.8, 0.3, 0.9), 200.0, 85.0, "shukaku")
		await _w(13.0 if y[0] in ["chibaku", "tengai"] else 6.0)
		await _cek("yik_" + y[0])
		var n1: Vector2i = VB.sayim(_kok())
		print("L30 %s: once %s sonra %s | cubuk %s" % [y[0], str(n0), str(n1), str(LazyFx.g("VillageFall").yikim_cubugu())])
		n0 = n1
func _ez() -> void:
	TailedBeasts.make_jinchuriki("shukaku", true)
	var c: Vector3 = LazyFx.g("VillageFall").center("konoha")
	pl.global_position = Missions.open_ground(c + Vector3(0, 0, 60), 20.0) + Vector3.UP
	await _w(3.0)
	var cl = pl.combat.modes.cloak
	cl.set_level(6)
	await _w(1.0)
	print("L30 dev %s cam_giant %s" % [is_instance_valid(cl.rig), pl.cam_giant])
	for yaw in [0.0, 90.0, 200.0]:
		pl.yaw = yaw
		var once: Vector3 = pl.global_position
		var n0: Vector2i = VB.sayim(_kok())
		Input.action_press("forward")
		var takili := 0
		var son := once
		for k in 14:
			for q in 8:   # Güç 1 karakter canavarı tutamıyor: ölçümde kontrol kaybı kapalı
				cl.rampage_t = 0.0; pl.input_locked = 0.0; pl.chakra = pl.max_chakra
				await _w(0.05)
			if pl.global_position.distance_to(son) < 1.0: takili += 1
			son = pl.global_position
		var yv: Vector3 = pl.cam_forward(); yv.y = 0; yv = yv.normalized()
		var yk := []
		for m in [0, 1, 2, 3, 4, 6, 8, 12]: yk.append(snappedf(Game.terrain_height(son.x + yv.x * m, son.z + yv.z * m), 0.1))
		var ca := []
		for i in pl.get_slide_collision_count(): ca.append([pl.get_slide_collision(i).get_collider(), pl.get_slide_collision(i).get_normal().snappedf(0.1)])
		print("L30 onu %s hiz %s konum %s arazi %s carpan %s kilit %s eylem %s gecer %s" % [yv.snappedf(0.01), pl.velocity.snappedf(0.1), son, yk, ca, pl.input_locked, pl.combat.action, cl.gecer(son, yv * 5.0)])
		Input.action_release("forward")
		await _cek("ez_%d" % int(yaw))
		print("L30 ez yon %d: yol %.0f m, takili %d/14, ev %s -> %s, ayak-zemin %.1f" % [int(yaw), once.distance_to(son), takili, str(n0), str(VB.sayim(_kok())), son.y - Game.ground_height(son.x, son.z)])
func _takas() -> void:
	pl.global_position = Missions.open_ground(LazyFx.g("VillageFall").center("konoha") + Vector3(30, 0, 60), 20.0) + Vector3.UP
	await _w(3.0)
	var pj = _pj()
	var a := Enemy.archetype("rogue", 0); a["respawn"] = false
	var e := Enemy.new(); e.setup(a); get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 12.0
	await _w(0.6)
	var p0: Vector3 = pl.global_position; var e0: Vector3 = e.global_position
	LazyFx.g("DojutsuFXA").amenotejikara(pj, pl, e)
	await _w(0.15)
	print("L30 takas dusman: oyuncu->eski dusman yeri %.1f m, dusman->eski oyuncu yeri %.1f m" % [pl.global_position.distance_to(e0), e.global_position.distance_to(p0)])
	e.queue_free()
	await _w(0.5)
	print("L30 takas bos: hedef %s" % str(LazyFx.g("DojutsuFXA")._takas_hedefi(pl, 40.0)))
func _haber() -> void:
	var HA = LazyFx.g("HaberAgi")
	var bids := TailedBeasts.LAIRS.keys().filter(func(b): return not TailedBeasts.host_of(b).is_empty() and not TailedBeasts.host_of(b).get("rogue", false))
	for b in bids: print("L30 tasiyici %s %s koy=%s yer=%s bilinen=%s" % [b, TailedBeasts.host_of(b)["name"], TailedBeasts.host_of(b)["village"], HA.yer(b, TailedBeasts.host_of(b)).get("ad"), not HA.bilinen(b).is_empty()])
	WorldNews.headline("Sunagakure'de deneme olayı")
	WorldNews.headline("Konohagakure'de yerel olay")
	Hud.news("DENEME", "Kirigakure uzaktaki olay", Color.WHITE)
	print("L30 kuyruk %s | son %s" % [str(HA.D()["kuyruk"].map(func(x): return [x["m"], int(x["t"] - Aging.clock())])), str(WorldNews.recent())])
	for x in HA.D()["kuyruk"]: x["t"] = 0.0
	await _w(20.0)
	print("L30 20 sn sonra kuyruk %d son %s" % [HA.D()["kuyruk"].size(), str(WorldNews.recent())])
	var bid := ""
	for b in bids:
		for k in 40:
			HA.D()["gez"].erase(b)
			if not HA.yer(b, TailedBeasts.host_of(b))["koy"]: break
		if not HA.yer(b, TailedBeasts.host_of(b))["koy"]: bid = b; break
	if bid != "":
		HA.ogren(bid)
		HA.izle(bid)
		for k in 6:
			await _w(1.5)
			var m: Vector3 = Missions.target_marker
			var y: Dictionary = HA.yer(bid, TailedBeasts.host_of(bid))
			var npc = TailedBeasts.host_npcs.get(bid)
			print("L30 iz %d: ok gercege %d m, adim %s, npc %s" % [k, int(Vector2(m.x - y["x"], m.z - y["z"]).length()), str(HA.D()["iz"].get("jin:" + bid, {}).get("n")), ("%d m" % int(npc.global_position.distance_to(pl.global_position))) if is_instance_valid(npc) else "yok"])
			pl.global_position = Vector3(m.x, Game.ground_height(m.x, m.z) + 1.0, m.z)
			await _w(4.0)
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/liste30/haber.jpg", 0.85)
	print("L30 soru: %s" % HA.sor_secenek(null, "x")["label"])
	Orgs.flags()
	HA.dosya_ac("konoha", "Deneme Kisi", 70, "Bir köy ninjasını öldürdün", pl.global_position, 0.8)
	print("L30 dosya %s" % str(HA.D()["dosya"]))
	HA.D()["dosya"][0]["t"] = 0.0
	await _w(2.0)
	HA.D()["dosya"][0]["t"] = 0.0
	await _w(2.0)
	print("L30 dosya sonrasi %d, aranma %d, kacak %s, soylenti %s" % [HA.D()["dosya"].size(), LazyFx.g("Crime").heat(), Orgs.is_rogue(), str(HA.D()["soylenti"])])
func _dusman(ad: String, lv := 60) -> Enemy:
	var a := Enemy.archetype("rogue", 0); a["respawn"] = false; a["name"] = ad
	LazyFx.g("Stats").npc_ninja(a, lv)
	var e := Enemy.new(); e.setup(a); get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + Vector3(2, 0, 0)
	return e
func _beden() -> void:
	pl.global_position = Missions.open_ground(LazyFx.g("VillageFall").center("konoha") + Vector3(30, 0, 60), 20.0) + Vector3.UP
	await _w(2.0)
	var B = LazyFx.g("Bayilma"); var L = LazyFx.g("Limbs"); var K = LazyFx.g("Kidnap")
	for tur in [["yumruk", {"dmg": 5.0, "melee": true, "attacker": pl}], ["katon", {"dmg": 50.0, "element": "katon", "attacker": pl}], ["ezici", {"dmg": 1e6, "melee": true, "attacker": pl}]]:
		var e0 := _dusman("Deneme")
		var n := 0
		for i in 400: if B.olur_mu(e0, tur[1]): n += 1
		print("L30 bayilma %s: %d/400" % [tur[0], n]); e0.queue_free()
	var e := _dusman("Bayilan Kisi")
	Eyes.give_enemy_eyes(e, 1, 3)
	for i in 60:
		if B.olur_mu(e, {"dmg": 5.0, "melee": true, "attacker": pl}): break
	var once := int(Game.profile.get("kills", 0))
	for i in 40:   # bayilana dek yeni kisi
		e.hp = 1.0; e.die({"dmg": 5.0, "melee": true, "attacker": pl})
		if e.has_meta("bayin"): break
		e = _dusman("Bayilan Kisi"); Eyes.give_enemy_eyes(e, 1, 3)
	print("L30 bayin=%s dead=%s grup=%s" % [e.has_meta("bayin"), e.dead, e.is_in_group("catchables")])
	await _w(1.5)
	B.sor(e)
	await _w(0.6)
	await _cek("bayin")
	Hud.close_dialog() if Hud.has_method("close_dialog") else null
	K.baygin(e)
	await _w(0.5)
	print("L30 rehine %s" % str(K.D()["carry"]).left(300))
	var r: Dictionary = K.D()["carry"]; K.D()["carry"] = {}
	r["since"] = 0.0; K.D()["held"].append(r)
	print("L30 fidye %d goz sansi %.2f" % [K._price(r), K._goz_sans()])
	K._captive(0)
	await _w(0.6)
	await _cek("rehine")
	K._gozler(r)
	print("L30 goz sonrasi %s" % str(r.get("goz")))
	Game.profile["mastery"]["iryo"] = 80.0
	K._deney(r, false); K._deney(r, true)
	print("L30 deney sonrasi esir %d" % K.D()["held"].size())
	var m0: float = pl.max_hp
	for o in L.ORGANS: L.organ_yarala(pl, o)
	print("L30 organ: can %.0f -> %.0f, hiz %.2f, muhur %.2f, secenek %s" % [m0, pl.max_hp, L.speed_mul(pl), L.seal_mul(pl, 5), str(L.hospital_options("konoha").map(func(x): return x["label"]))])
	L._organ_iyi("heart", 0)
	print("L30 ameliyat sonrasi can %.0f" % pl.max_hp)
	var e2 := _dusman("Organ"); var h0: float = e2.max_hp
	L.organ_yarala(e2, "heart"); print("L30 npc kalp %.0f -> %.0f" % [h0, e2.max_hp])
	var M = LazyFx.g("MealInvite")
	for z in ["hafif", "gercek", "zor"]:
		Game.settings["hayatta_kalma"] = z
		Game.profile["ate_t"] = Aging.clock() - 3000.0; Game.profile["uyku_t"] = Aging.clock() - 4000.0
		M._uyari = 0; M._durum()
		print("L30 aclik %s: %.2f yorgun %.2f topar %.2f hiz %.2f" % [z, M.aclik(), M.yorgun(), M.topar, M.hiz])
	Game.settings["hayatta_kalma"] = "hafif"; M._durum()
	var goz := WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and int(p.get("eye", [0, 0])[0]) in [1, 2])
	print("L30 gozlu kisi %d" % goz.size())
	for p in goz:
		for i in 30: WorldPeople._goz_calindi(p)
		break
	var h := WorldPeople.all().values().filter(func(p): return p.has("calinti"))
	print("L30 hirsiz %s" % str(h.map(func(p): return [p["name"], p["eye"], p["calinti"]])).left(300))
func _mb(k: int) -> float:
	return RenderingServer.get_rendering_info(k) / 1048576.0
func _doku() -> void:
	pl.global_position = Missions.open_ground(LazyFx.g("VillageFall").center("konoha") + Vector3(30, 0, 60), 20.0) + Vector3.UP
	await _w(12.0)
	var d = get_tree().root.find_child("DokuKis", true, false)
	print("L30 doku toplam %.0f doku %.0f tampon %.0f | kucultulen %s kazanc %.0f MB kare %d" % [_mb(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED), _mb(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), _mb(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED), str(d._bitti.size()) if d else "-", d.kazanc if d else 0.0, Engine.get_frames_per_second()])
	await _cek("doku_" + ("acik" if d else "kapali"))
func _ucan() -> void:
	var P = load("res://scripts/world/parsel.gd")
	var K = Game.konoha_bl
	var kotu := []
	var say := 0
	var kutu := {}
	for i in P.info["kare"].size():
		var b: Dictionary = P.info["kare"][i]
		var cx: float = float(P.info["x0"]) + (float(b["k"][0]) + 0.5) * float(P.info["boyut"])
		var cz: float = float(P.info["z0"]) + (float(b["k"][1]) + 0.5) * float(P.info["boyut"])
		if absf(cx + 500.0) > 2600.0 or absf(cz - 0.0) > 2600.0: continue
		var y: PackedFloat32Array = P.veri(i)["e"]
		for e in int(b["buyuk"]):
			var o := e * 7
			say += 1
			var f: float = y[o + 2] - Game.terrain_height(y[o + 1], y[o + 3])
			if absf(f) > 3.0:
				kotu.append([f, y[o + 1], y[o + 2], y[o + 3], P.info["ad"][int(y[o])]])
				var kk := Vector2i(floori((y[o + 1] + 500.0) / 200.0), floori((y[o + 3] - 280.0) / 200.0))
				kutu[kk] = int(kutu.get(kk, 0)) + 1
		await get_tree().process_frame
	kotu.sort_custom(func(a, b): return a[0] > b[0])
	print("L30 agac %d, 3 m ustu fark %d" % [say, kotu.size()])
	for q in kotu.slice(0, 12): print("L30  ", q)
	for q in kotu.slice(-6): print("L30  ", q)
	print("L30 kutu(yerel 200 m) ", kutu)
	# kayanin arkasinda kesit: yerel x sabit, z kuzeye
	for lx in [-1100.0, -700.0, -300.0, 300.0, 700.0, 1100.0]:
		var t := "L30 kesit x=%d:" % lx
		for lz in range(-640, -1300, -40):
			var wx: float = lx - 500.0
			var wz: float = lz + 280.0
			t += " %d:%.0f/%.0f" % [lz, Game.terrain_height(wx, wz), P.yuk(wx, wz)]
		print(t)
	for k in [[-560.0, -930.0, -900.0], [300.0, -900.0, -1300.0], [-1350.0, -940.0, -1300.0]]:
		pl.global_position = Vector3(k[0], Game.terrain_height(k[0], k[1]) + 1.0, k[1])
		await _w(6.0)
		await _cek("ucan_%d" % int(k[0]))
func _kaya() -> void:
	var K = Game.konoha_bl
	var yer := Array(OS.get_environment("XLER").split(",")).map(func(q): return float(q))
	Input.action_press("forward")
	for lx in yer:
		var w := Vector3(lx - 500.0, 0, K.CLIFF_Z + 280.0 + 24.0 + K._cliff_off(lx))
		w.y = Game.ground_height(w.x, w.z) + 1.0
		pl.global_position = w; pl.velocity = Vector3.ZERO; pl.cam_giant = false
		pl._leave_wall()
		var y0: float = w.y
		var en := y0
		var iz := []
		var son := ""
		for t in 64:
			pl.yaw = 0.0
			pl.chakra = pl.max_chakra
			await _w(0.25)
			var y: float = pl.global_position.y
			en = maxf(en, y)
			iz.append("%.0f%s" % [y, "D" if pl.wall_n != Vector3.ZERO else "y" if pl.grounded else "h"])
			if y > K.O.y + K.K4 - 3.0 and pl.grounded: son = "TEPE %.1f sn" % ((t + 1) * 0.25); break
		print("L30 kaya x=%d y0 %.0f en %.0f K4 %.0f %s z=%.0f | %s" % [lx, y0, en, K.O.y + K.K4, son, pl.global_position.z - 280.0 - K.CLIFF_Z, " ".join(iz)])
		if son == "": await _cek("kaya_%d" % int(lx))
	Input.action_release("forward")
func _yuz() -> void:
	var K = Game.konoha_bl
	var cam := Camera3D.new(); get_tree().current_scene.add_child(cam); cam.far = 4000.0
	for k in [["sag", 640.0, 1000.0], ["sol", -640.0, -1000.0]]:
		pl.global_position = Vector3(k[1] - 500.0, Game.terrain_height(k[1] - 500.0, K.CLIFF_Z + 280.0 + 300.0) + 1.0, K.CLIFF_Z + 280.0 + 300.0)
		cam.global_position = pl.global_position + Vector3(0, 40, 0); cam.look_at(Vector3(k[2] - 500.0, K.O.y + 90.0, K.CLIFF_Z + 280.0)); cam.current = true
		await _w(7.0); cam.current = true
		await _cek("yuz_" + k[0])
	# Sozo Saisei: kopuk uzuv + organ + zehir -> hepsi biter, omurden 1 yil
	var L = LazyFx.g("Limbs")
	Game.profile["limbs"] = {"r_fore": {"s": "lost", "t": 0.0}}
	L.organ_yarala(pl, "heart"); pl.apply_status("poison", 60.0)
	var o0 := Aging.lifespan()
	LazyFx.g("IryoV2").sozo_saisei(LazyFx.g("PathJutsu").get_pinst(), pl, null)
	await _w(1.0)
	print("L30 sozo yara %s zehir %s omur %.1f -> %.1f can %.0f/%.0f" % [str(Game.profile.get("limbs")), pl.has_status("poison"), o0, Aging.lifespan(), pl.hp, pl.max_hp])
func _tarih() -> void:
	var T = LazyFx.g("Tarih"); var A = LazyFx.g("AtaDefteri")
	var bas: Array = T.veri().filter(T.uygun)
	print("L30 olay %d uygun %d" % [T.veri().size(), bas.size()])
	Game.profile["level"] = 200
	for o in bas:   # her olayin her yolu: gorev kurulur, biter, etki yazilir
		for i in 3:
			T.D()["acik"].clear(); T.D()["bitti"].erase(o["id"])
			T.baslat(o)
			Game.profile["active_mission"] = {}
			T._gorev(o, i, "Test")
			await get_tree().process_frame
			var m: Dictionary = Missions.active()
			if m.is_empty() or (m["steps"] as Array).is_empty(): print("L30 GOREV KURULMADI ", o["id"], i); continue
			var kopya := m.duplicate(true)
			Missions._cleanup(); Game.profile["active_mission"] = {}
			T.bitti(kopya, true)
			if not T.D()["bitti"].has(o["id"]): print("L30 KAPANMADI ", o["id"], i)
		T.D()["bitti"].erase(o["id"]); T.D()["acik"][o["id"]] = 0.0
		T._kendi(o)
	print("L30 biten %d acik %d" % [T.D()["bitti"].size(), T.D()["acik"].size()])
	print("L30 ani ", T.ani("konoha"))
	T.D()["bitti"].erase("uchiha_guven"); T.baslat(T._olay("uchiha_guven"))
	print("L30 secenek ", T.secenek("konoha", "uchiha", "X").map(func(q): return q["label"]))
	T._ac(T._olay("uchiha_guven"), "Uchiha Test")
	await _w(1.0)
	await _cek("tarih")
	Hud.close_dialog()
	var p2 := {"name": "Eski Ren", "clan": "uchiha", "village": "konoha", "level": 220, "rank": 3, "flags": {"kage": "konoha"}}
	A.yaz(p2)
	print("L30 ata liste ", A.liste(-1))
	A.basla(-1, "Eski Ren", "cocuk")
	print("L30 soz ", A.soz("konoha"))
	await _yuz()
	await _canavar()
func _canavar() -> void:
	pl.global_position = Missions.open_ground(LazyFx.g("VillageFall").center("konoha") + Vector3(0, 0, 900), 60.0) + Vector3.UP
	await _w(3.0)
	for sc in [1.0, 4.0]:
		for uz in [4.0, 12.0, 25.0]:
			for q in [["shukaku", "sabaku_kyu"], ["matatabi", "daibyo_sogeki"]]:
				var e := _dusman("Hedef", 60)
				e.max_hp = 1e6; e.hp = 1e6
				e.global_position = pl.global_position + Vector3(0, 0, -uz)
				e.set_physics_process(false); e.set_process(false)
				await _w(0.15)
				var on: Vector3 = pl.global_position + Vector3.UP
				LazyFx.g("BijuuArts").use(pl, q[0], q[1], {"s": sc, "dmg": 100.0, "from": on, "aim": e.global_position + Vector3.UP, "tgt": e})
				await _w(3.0)
				print("L30 %s s=%.0f uzak=%.0f hasar %.0f" % [q[1], sc, uz, 1e6 - e.hp])
				e.queue_free()
				await _w(0.1)

func _goz() -> void:
	var kac := WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and int(p["level"]) >= 25 and int(p.get("eye", [0, 0])[0]) == 0)
	for p in kac.slice(0, 4): WorldPeople.defect(p, "deneme")
	var gozlu := WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and int(p.get("eye", [0, 0])[0]) in [1, 2])
	var once := {}
	for id in WorldPeople.all(): once[id] = str(WorldPeople.all()[id].get("eye"))
	print("L30 gozlu %d kacak %d" % [gozlu.size(), WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and WorldPeople.is_rogue(p)).size()])
	for p in gozlu:
		for i in 30: WorldPeople._goz_calindi(p)
	var n := 0
	for id in once:
		var p: Dictionary = WorldPeople.all().get(id, {})
		if str(p.get("eye")) != once[id]:
			n += 1
			if n <= 5: print("L30 hirsiz %s %s -> %s guc %d" % [p.get("name"), once[id], str(p.get("eye")), int(p.get("level", 0))])
	print("L30 hirsiz sayisi ", n)

func _pence() -> void:
	for don in [false, true]:
		for uz in [4.0, 12.0]:
			for i in 2:
				var e := _dusman("Hedef", 60)
				e.max_hp = 1e6; e.hp = 1e6
				e.global_position = pl.global_position + Vector3(0, 0, -uz)
				if don: e.set_physics_process(false); e.set_process(false)
				await _w(0.15)
				var on: Vector3 = pl.global_position + Vector3.UP
				LazyFx.g("BijuuArts").use(pl, "matatabi", "daibyo_sogeki", {"s": 4.0, "dmg": 100.0, "from": on, "aim": e.global_position + Vector3.UP, "tgt": e})
				await _w(0.14)
				var p0: Vector3 = pl.global_position + Vector3(0, 4.8, -9.6)
				print("L30 pence donuk=%s uzak=%.0f gercek=%.1f kapsul=%s sorgu=%s hasar0 %.0f" % [don, uz, e.global_position.distance_to(pl.global_position), Combat.capsule_hit(p0, e, 14.4), Combat.hurt_query(p0, 14.4).has(e), 1e6 - e.hp])
				await _w(1.0)
				print("L30   sonra hasar %.0f" % (1e6 - e.hp))
				e.queue_free()
				await _w(0.1)

func _ekran() -> void:
	var M = LazyFx.g("Menus")
	Hud.close_dialog()
	Game.profile["learned"] = Data.jutsu.keys().slice(0, 400)
	LazyFx.g("JutsuAra").f["doga"] = 1
	M.ninja_menu(main, "jutsu")
	await _w(1.0); await _cek("jutsu_suz")
	M._set_tab = "general"
	M.settings(func(): pass)
	await _w(1.0); await _cek("ayar")
	LazyFx.g("AtaDefteri").yaz({"name": "Eski Ren", "clan": "uchiha", "village": "konoha", "level": 220, "rank": 3, "flags": {"kage": "konoha"}})
	main.start_creator(96)
	await _w(4.0)
	main.creator_state["ata_bag"] = "cocuk"
	for i in 6:
		M._ctab = "kimlik"
		M.creator(main, main.creator_state, main._update_preview, main._start_new_game.bind(true))
		await _w(0.6)
		var bul := main.get_tree().root.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree() and ("past character" in l.text or "Eski karakter" in l.text or "Which character" in l.text))
		if not bul.is_empty():
			print("L30 yaratma satiri bolum %d: %s" % [i, bul[0].text]); await _cek("yaratma"); break
	await _cek("yaratma")
