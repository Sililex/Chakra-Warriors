extends Node
## 2026-12-29 akşam oyuncu listesi: yılan ini çıkışı, dağılmış kargo, Kumo sızması, cesetten kalp, yakınların yeri, genin takımı, jutsu penceresi. Çıktı "L29 ..."
var main: Node
var pl

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bak(ok: bool, ne: String) -> void:
	print("L29 %s %s" % ["TAMAM" if ok else "HATA ", ne])

func _process(_d: float) -> void:
	if pl != null and is_instance_valid(pl) and pl.hp > 0.0: pl.hp = pl.max_hp

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, int(1600.0 * im.get_height() / im.get_width()))
	im.save_jpg("D:/Naruto 3D Game/_tmp/liste_1229b/t_%s.jpg" % ad, 0.88)

func _bekle(f: Callable, sn: float) -> bool:
	var t := 0.0
	while t < sn:
		if f.call(): return true
		await _w(0.2); t += 0.2
	return f.call()

func _git(p: Vector3) -> void:
	pl.respawn(Vector3(p.x, Game.ground_height(p.x, p.z) + 0.3, p.z))
	await _w(2.0)

func _ready() -> void:
	await get_tree().process_frame
	main._menu_sessiz(true)
	var kulak: AudioListener3D = main._menu_kulak
	_bak(kulak != null and kulak.is_current() and kulak.global_position.y > 5000.0, "menüde dünya sesi duyulmuyor")
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.3, 0.3, 0.35), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(3.0)
	while main.loading != null: await _w(0.3)
	pl = Game.player
	Game.profile["rank"] = 5
	var II = Interiors.inst
	await _bekle(func(): return not II.busy, 20.0)
	await _w(1.5)
	Hud.close_dialog()
	if II.inside != "":
		II.exit()
		await _bekle(func(): return II.inside == "" and not II.busy, 15.0)
	_bak(II.inside == "", "evden çıkıldı")
	await _w(1.0)
	_bak(not kulak.is_current(), "oyunda dinleyici yine karakterde")
	# --- yaralı yakınlar hastanede
	var F = LazyFx.g("Friends")
	var KD = LazyFx.g("KinDrama")
	var ids := []
	for id in F.all():
		var f: Dictionary = F.all()[id]
		if ids.size() < 2 and KD.is_family(id) and String(f.get("status", "")) == "": ids.append(id)
	for id in F.all():
		var f: Dictionary = F.all()[id]
		if ids.size() < 3 and not id in ids and not KD.is_family(id) and String(f.get("status", "")) == "":
			f["bond"] = 60
			f["village"] = Progress.home()
			ids.append(id)
	for id in ids: F.injure(id, "Deneme")
	print("L29 BILGI yaralı: ", ids, " yatan: ", KD.yatanlar())
	var hk: Array = Interact.items.filter(func(it): return String(it.get("room", "")) == "hospital" and String(it.get("vid", "konoha")) == "konoha")
	if not hk.is_empty():
		await _git(hk[0]["pos"])
		II.enter(hk[0])
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(3.0)
		var yatan: Array = II.npcs.filter(func(n): return is_instance_valid(n) and n.get_meta("bedside", false))
		_bak(yatan.size() == ids.size(), "yatakta yatan yakın %d / %d, ayrılan yatak %s" % [yatan.size(), ids.size(), str(II.ward_beds)])
		var hc := Camera3D.new()
		add_child(hc)
		Hud.root.visible = false
		if not II.ward_beds.is_empty():
			var yb: Vector3 = II.ward_beds[0]
			hc.global_position = II.L(yb.x + 1.9, 2.0, yb.y - 0.3)
			hc.look_at(II.L(yb.x, 0.6, yb.y + 1.5))
			hc.make_current()
			await _w(1.0)
			await _foto("yatak")
		if not yatan.is_empty():
			var o: Array = KD.opts(String(ids[-1]), yatan[-1])
			_bak(o.size() == 1, "yakın dostun başucunda otur seçeneği")
			if o.size() == 1:
				var yn: Vector3 = yatan[-1].get_meta("ward").yatak
				pl.global_position = II.L(yn.x + 1.6, 0.05, yn.y - 1.0)
				await _w(0.3)
				o[0]["cb"].call()
				await _w(4.5)
				hc.make_current()
				hc.global_position = II.L(yn.x + 2.3, 1.7, yn.y - 1.6)
				hc.look_at(II.L(yn.x, 0.7, yn.y))
				await _w(0.4)
				await _foto("basucu")
				await _bekle(func(): return not KD.yatanlar().is_empty() and not yatan[-1].get_meta("ward").ward_busy, 25.0)
				_bak(float(F.all()[ids[-1]].get("visited_inj", 0)) > 0.0, "ziyaret sayıldı")
		hc.queue_free()
		Hud.root.visible = true
		II.exit()
		await _bekle(func(): return II.inside == "" and not II.busy, 12.0)
		await _w(1.0)
	# --- mühür çalışması
	var C = load("res://scripts/core/jutsu_calisma.gd")
	var jid := "katon_gokakyu" if Data.jutsu.has("katon_gokakyu") else ""
	for k in (Data.jutsu if jid == "" else {}):
		if jid == "" and (Data.jutsu[k].get("seals", []) as Array).size() >= 3: jid = k
	pl.max_chakra = maxf(pl.max_chakra, 500.0)
	pl.chakra = pl.max_chakra
	var ms: Control = load("res://scripts/ui/muhur_calisma.gd").ac(jid)
	await _w(0.3)
	var tus := func(kod: int):
		var e := InputEventKey.new()
		e.physical_keycode = kod
		e.keycode = kod
		e.pressed = true
		ms._input(e)
	tus.call(KEY_SPACE)
	_bak(ms.faz == "hazir", "boşluk denemeyi başlatmıyor")
	tus.call(KEY_ENTER)
	_bak(ms.faz in ["muhur", "denge"], "Enter başlatıyor (%s) %s" % [ms.faz, ms.yazi])
	while ms.faz == "muhur": ms._bas(String(ms.sira[ms.idx]))
	var sn := 0.0
	var ust := 0.0
	var alt := 1.0
	while is_instance_valid(ms) and ms.faz == "denge" and sn < 14.0:   # insan gibi: ibre bandın altındaysa bas
		var bk := InputEventKey.new()
		bk.physical_keycode = KEY_SPACE
		bk.pressed = (ms.ibre > ms.bant) if String(ms.j.get("element", "")) == "katon" else (ms.ibre < ms.bant)
		Input.parse_input_event(bk)
		await get_tree().process_frame
		sn += get_process_delta_time()
		if is_instance_valid(ms):
			ust = maxf(ust, ms.ibre)
			alt = minf(alt, ms.ibre)
	var brk := InputEventKey.new()
	brk.physical_keycode = KEY_SPACE
	brk.pressed = false
	Input.parse_input_event(brk)
	_bak(sn < 14.0, "denge bitti %.1f sn, ibre %.2f..%.2f, tekrar %d / %d" % [sn, alt, ust, C.yapilan(jid), C.gerekli(jid)])
	if is_instance_valid(ms) and ms.is_inside_tree(): ms.kapat()
	await _w(2.0)
	# --- haber ayarı
	Game.settings["news_near"] = true
	_bak(not Hud._haber_gelsin("Haber: Uzak Biri chūnin oldu."), "uzak haber elendi")
	_bak(Hud._haber_gelsin("Haber: %s chūnin oldu." % F.all()[ids[0]]["name"]), "yakının haberi geldi")
	Game.settings["news_near"] = false
	# --- kaçak bandı
	Game.profile["look"]["band"] = Game.profile["look"].get("band", Color(0.2, 0.3, 0.6))
	Orgs.flags()["band_cizik"] = false
	Orgs.flags()["rogue_from"] = "konoha"
	Orgs.flags()["rogue"] = true
	await _git(Missions.open_ground(pl.global_position + Vector3(0, 0, 30), 6.0))
	for f in get_tree().get_nodes_in_group("fighters"):
		if f is Enemy: f.queue_free()
	await _w(0.6)
	Orgs.band_ciz()
	await _bekle(func(): return Orgs.flags()["band_cizik"], 25.0)
	_bak(Orgs.flags()["band_cizik"], "bant sahneyle çizildi")
	await _w(2.0)
	_bak(not is_instance_valid(Ceremony.cur), "sahne vedasız bitti")
	print("L29 BITTI")
	get_tree().quit()


## Durağan görüntüde ardışık kareler arasındaki ortalama fark [ortalama, en büyük]
func _titre() -> Array:
	var on: Image = null
	var L := []
	for i in 40:
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(96, 54, Image.INTERPOLATE_BILINEAR)
		im.convert(Image.FORMAT_RGB8)
		if on != null:
			var d := 0.0
			var A := on.get_data()
			var B := im.get_data()
			for k in range(0, A.size(), 3): d += absf(A[k] - B[k])
			L.append(d / (A.size() / 3.0) / 255.0)
		on = im
	var t := 0.0
	for x in L: t += x
	return [t / L.size(), L.max()]
