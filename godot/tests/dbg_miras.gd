extends Node
## Miras: ev döşeme + dükkân sahibi olma uçtan uca. KOY=konoha DIL=en BOLUM=ev,dukkan
var main: Node
var kotu := 0

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/miras/%s_%s.jpg" % [KOY, ad], 0.88)

func _de(ad: String, ok: bool, ek = "") -> void:
	if not ok: kotu += 1
	print("MR %s  %s %s" % ["OK" if ok else "KÖTÜ", ad, str(ek).substr(0, 260)])

func _fare(p0: Vector2, dug := 0) -> void:
	var p: Vector2 = get_viewport().get_final_transform() * p0   # olay pencere noktasında verilir
	var m := InputEventMouseMotion.new()
	m.position = p; m.global_position = p
	Input.parse_input_event(m)
	if dug > 0:
		await _w(0.12)
		for b in [true, false]:
			var e := InputEventMouseButton.new()
			e.button_index = dug; e.pressed = b; e.position = p; e.global_position = p
			Input.parse_input_event(e)
			await _w(0.05)

var KOY := "konoha"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	if OS.has_environment("KOY"): KOY = OS.get_environment("KOY")
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL")
		LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	main.creator_state = {"slot": 96, "name": "Kenji", "gender": "m", "clan": "none", "element": "katon", "village": KOY, "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	Game.profile["ryo"] = 200000
	Game.profile["rank"] = 3
	Missions._rep(KOY, 60)
	var bol := OS.get_environment("BOLUM") if OS.has_environment("BOLUM") else "ev,dukkan"
	if "ev" in bol.split(","): await _ev()
	if "dukkan" in bol.split(","): await _dukkan()
	print("MR BITTI kötü=%d" % kotu)
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()

func _ev() -> void:
	var EE = LazyFx.g("EvEsya")
	if Interiors.inst.inside != "home_player":
		for it in Interact.items:
			if String(it.get("room", "")) == "home_player" and String(it.get("home_of", KOY)) == KOY:
				await Interiors.inst.enter(it); break
	await _w(1.0)
	_de("evdeyim", Interiors.inst.inside == "home_player", Interiors.inst.inside)
	EE.ac()
	await _w(0.6)
	var N = EE._inst
	_de("düzenleme açıldı", is_instance_valid(N) and is_instance_valid(N.panel))
	print("MR oda sınırı ", N.sinir, " kamera ", N.cam.fov)
	await _foto("doseme_bos")
	var ryo0 := int(Game.profile["ryo"])
	var W: Rect2 = N.sinir
	# duvar diplerine sırayla: hangi noktalar uygun, kaç eşya konabildi
	var hed := []
	for d in [W.end.y - 0.45]:
		for x in range(int(W.position.x * 10) + 9, int(W.end.x * 10) - 8, 9): hed.append([x * 0.1, d, PI])
	for d10 in range(int(W.end.y * 10) - 16, 14, -9):
		hed.append([W.end.x - 0.45, d10 * 0.1, -PI * 0.5]); hed.append([W.position.x + 0.45, d10 * 0.1, PI * 0.5])
	for d10 in range(int(W.end.y * 10) - 18, 26, -10):
		hed.append([W.end.x - 1.6, d10 * 0.1, 0.0]); hed.append([W.position.x + 1.6, d10 * 0.1, 0.0])
	var sira := ["kaidan", "kitaplik", "byobu_mavi", "saksi", "andon", "tomar", "koltuk", "sandik", "askı", "col_masa", "halter", "kup"]
	var konan := 0
	for s in sira:
		var i := 0
		for k in EE.KAT.size():
			if String(EE.KAT[k]["id"]) == s: i = k
		EE._sec = i; N._yaz(); N._al()
		await get_tree().process_frame
		var ok := false
		for h in hed:
			var e3: Vector3 = Interiors.inst.L(h[0], 0.05, h[1])
			N.tas_e["r"] = h[2]
			N.fare = N.cam.unproject_position(e3)
			await get_tree().process_frame
			await get_tree().process_frame
			if N.uygun:
				await _fare(N.cam.unproject_position(e3), MOUSE_BUTTON_LEFT)
				ok = not is_instance_valid(N.tas)
				if ok: break
		if ok: konan += 1
		else:
			print("MR yer bulunamadı ", s, " ", N._engel() if is_instance_valid(N.tas) else "")
			N._vazgec()
	_de("eşyalar kondu", konan >= 6, "%d / %d, harcanan %d, huzur %d" % [konan, sira.size(), ryo0 - int(Game.profile["ryo"]), EE.huzur()])
	# yasak yerler
	EE._sec = 0; N._al()
	for y in [[0.0, 0.8, "kapı"], [0.0, W.end.y * 0.5 + 0.5, "sofra"], [W.position.x, 4.0, "duvar"]]:
		N.fare = N.cam.unproject_position(Interiors.inst.L(y[0], 0.05, y[1]))
		await get_tree().process_frame; await get_tree().process_frame
		_de("yasak: " + y[2], not N.uygun, N._engel())
	await _foto("doseme_kirmizi")
	await _fare(N.fare, MOUSE_BUTTON_RIGHT)
	_de("sağ tık vazgeçirir", not is_instance_valid(N.tas))
	# taşı ve sat
	var e0: Dictionary = EE.D()[0]
	await _fare(N.cam.unproject_position(Interiors.inst.L(float(e0["x"]), 0.05, float(e0["d"]))), MOUSE_BUTTON_LEFT)
	_de("tıklayınca ele gelir", is_instance_valid(N.tas) and N.tas_e == e0)
	await _foto("doseme_tasi")
	var n0: int = EE.D().size()
	N._sat()
	_de("satılır", EE.D().size() == n0 - 1)
	N._kapat()
	await _w(0.6)
	_de("kamera geri döndü", Game.player.cam.current and not Game.ui_open)
	Hud.close_dialog()
	Game.player.global_position = Interiors.inst.L(0.0, 0.1, 3.2)
	Game.player.yaw = 0.0
	await _w(0.6)
	await _foto("ev_ici")
	Game.player.yaw += 120.0
	await _w(0.5)
	await _foto("ev_ici2")
	var y = EE.uyandi()
	_de("dinç kalkma", Buffs.has("dinc"), y)
	# çıkıp gir: eşyalar yerinde
	await Interiors.inst.exit(); await _w(0.5)
	for it in Interact.items:
		if String(it.get("room", "")) == "home_player" and String(it.get("home_of", KOY)) == KOY:
			await Interiors.inst.enter(it); break
	await _w(0.6)
	var c: int = Interiors.inst.room.get_children().filter(func(q): return q.has_meta("ev_esya")).size()
	_de("girince eşyalar yerinde", c == EE.D().size(), "%d / %d" % [c, EE.D().size()])

func _dukkan() -> void:
	var K = LazyFx.g("Mulk")
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(0.5)
	for tur in K.TUR:
		var kp := {}
		for it in Interact.items:
			if String(it.get("room", "")) == tur and String(it.get("kind", "")) == "enter" and String(LazyFx.g("VillageFall").vid_at(it["pos"], 1.1)) == KOY: kp = it; break
		if kp.is_empty(): _de("kapı " + tur, false); continue
		await Interiors.inst.enter(kp)
		await _w(0.4)
		var p: Array = Interiors.inst.items.filter(func(q): return String(q.get("kind", "")) == "mulk")
		var pano = Interiors.inst.room.get_node_or_null("MulkPano")
		_de("ilan panosu " + tur, p.size() == 1 and pano != null, p[0]["label"] if p.size() else "")
		if pano:
			Game.player.global_position = pano.global_position + pano.global_basis.z.normalized() * 1.9 + Vector3.UP * 0.1
			var v: Vector3 = pano.global_position - Game.player.global_position
			Game.player.yaw = rad_to_deg(atan2(-v.x, -v.z))
			await _w(0.5)
			await _foto("pano_" + tur)
		if tur == "teahouse":
			K.pano(p[0]); await _w(0.4); await _foto("ilan"); Hud.close_dialog()
			var r0 := int(Game.profile["ryo"])
			_de("satın alındı", K.al(KOY, tur), "%d Ryō" % (r0 - int(Game.profile["ryo"])))
		await Interiors.inst.exit(); await _w(0.3)
	var k: String = K.anahtar(KOY, "teahouse")
	var r: Dictionary = K.hepsi()[k]
	_de("kapı yeri", K.kapi(r) != Vector3.INF, K.kapi(r))
	for i in 3: K.gun(k)
	r["dert"] = {}
	_de("kasa doluyor", int(r["kasa"]) > 0, r["defter"])
	for rol in ["yon", "kor"]:
		var a: Array = K.adaylar(KOY, rol)
		print("MR adaylar ", rol, " ", a.map(func(q): return [q["ad"], q["guc"], q["ucret"], q["not"]]))
		if a.is_empty(): _de("aday " + rol, false); continue
		K.ise_al(k, rol, a[0])
		_de("işe alındı " + rol, String(r[rol]) != "" and LazyFx.g("Friends").all().has(r[rol]))
	var once := int(Game.profile["ryo"])
	K.gun(k); r["dert"] = {}
	_de("işletmeci parayı yollar", int(Game.profile["ryo"]) > once and int(r["kasa"]) == 0, int(Game.profile["ryo"]) - once)
	LazyFx.g("MulkPanel")._sahip(k); await _w(0.5); await _foto("defter"); Hud.close_dialog()
	LazyFx.g("MulkPanel")._aday(k, r, ["kor", "Koruma", ""]); await _w(0.5); await _foto("adaylar"); Hud.close_dialog()
	LazyFx.g("MulkPanel").liste(); await _w(0.5); await _foto("liste"); Hud.close_dialog()
	# gündüz elemanlar kapıda
	Game.world.env.time_of_day = 0.4
	Game.player.global_position = K.kapi(r) + Vector3(0, 0.3, 7.0)
	var t := 0.0
	var F = LazyFx.g("Friends").inst()
	while t < 14.0 and not (F.present.has(r["yon"]) and F.present.has(r["kor"])): await _w(0.5); t += 0.5
	_de("elemanlar kapıda", F.present.has(r["yon"]) and F.present.has(r["kor"]), "%.0f sn" % t)
	await _w(1.0)
	var kv: Vector3 = K.kapi(r) - Game.player.global_position
	Game.player.yaw = rad_to_deg(atan2(-kv.x, -kv.z))
	await _w(0.6); await _foto("elemanlar")
	# haraççılar
	Game.profile["active_mission"] = {}
	r["dert"] = {"lv": 14, "n": 2}
	Game.player.global_position = K.kapi(r) + Vector3(0, 0.3, 16.0)
	t = 0.0
	while t < 6.0 and K._sahne.is_empty(): await _w(0.3); t += 0.3
	_de("haraççılar kapıda", not K._sahne.is_empty(), "sessiz=%s" % Missions.quiet())
	if K._sahne.is_empty(): return
	await _w(0.8); await _foto("haracci")
	Game.player.global_position = K._sahne["q"] + Vector3(0, 0.3, 4.5)
	await _w(1.2)
	_de("konuşma açıldı", Hud.dialog_open(), Hud.last_dialog)
	await _foto("harac_konusma")
	if not Hud.last_options.is_empty():
		var o: Dictionary = Hud.last_options[0]
		Hud.close_dialog(); o["cb"].call()
	await _w(1.0)
	_de("kavga başladı", String(K._sahne.get("asama", "")) == "kavga" and K._diri().any(func(e): return e.is_physics_processing()))
	for e in K._sahne["foes"]:
		if is_instance_valid(e): e.die({"attacker": Game.player, "dmg": 9999.0})
	await _w(1.2)
	_de("dert bitti", (r["dert"] as Dictionary).is_empty() and K._sahne.is_empty(), r["defter"][0])
	await _foto("temiz")
	# takvim: gerçek gün geçince kendiliğinden hesap
	var tp := int(r["toplam"])
	Game.profile["clock"] = Aging.clock() + K.GUN
	await _w(1.2)
	_de("gün geçince hesap", int(r["toplam"]) != tp, r["defter"][0])
	var ry := int(Game.profile["ryo"])
	K.sat(k)
	_de("satış", K.hepsi().is_empty() and int(Game.profile["ryo"]) > ry and not LazyFx.g("Friends").all().values().any(func(f): return f.has("dukkan")))
