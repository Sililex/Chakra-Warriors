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
	# --- kare hızı: köy içinde dört yöne (2560x1440)
	Hud.root.visible = true
	pl.global_position = Missions.open_ground(Game.from_map(Vector2(float(Game.village("konoha")["x"]), float(Game.village("konoha")["y"]))), 8.0)
	await _w(8.0)
	for y in 4:
		pl.set("cam_yaw", y * PI / 2.0)
		await _w(1.0)
		var n0 := Engine.get_process_frames()
		var t0 := Time.get_ticks_usec()
		var enk := 0.0
		while Time.get_ticks_usec() - t0 < 5000000:
			await get_tree().process_frame
			enk = maxf(enk, get_process_delta_time())
		print("L29 FPS yön %d: %.1f, en uzun kare %.0f ms" % [y, (Engine.get_process_frames() - n0) / ((Time.get_ticks_usec() - t0) / 1e6), enk * 1000.0])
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
