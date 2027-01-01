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
		if ids.size() < 2 and not id in ids and not KD.is_family(id) and String(f.get("status", "")) == "":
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
		var yatan: Array = II.npcs.filter(func(n): return is_instance_valid(n) and n.has_meta("ward"))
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
		for n in II.npcs:
			if is_instance_valid(n) and n.get("role") == "patient": print("L29 BILGI hasta ", n.global_position - II.origin, " yatıyor ", n.has_meta("bedside"))
		for q in [["ust", Vector3(-3.2, 3.0, 8.6), Vector3(-9.0, 0.5, 15.0)], ["yan", Vector3(-8.6, 2.0, 13.2), Vector3(-10.7, 0.75, 11.9)], ["yuz", Vector3(-4.6, 2.1, 10.7), Vector3(-5.75, 0.8, 9.6)], ["icu", Vector3(-5.0, 5.9, 24.8), Vector3(-7.8, 4.5, 23.0)]]:
			hc.global_position = II.L(q[1].x, q[1].y, q[1].z)
			hc.look_at(II.L(q[2].x, q[2].y, q[2].z))
			hc.make_current()
			await _w(0.7)
			await _foto("h_" + q[0])
	II.exit()
	await _bekle(func(): return II.inside == "" and not II.busy, 12.0)
	Hud.root.visible = true
	var bb: Array = Interact.items.filter(func(it): return String(it.get("room", "")) == "bbq" and String(it.get("vid", "konoha")) == "konoha")
	if not bb.is_empty():
		await _git(bb[0]["pos"])
		II.enter(bb[0])
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(4.0)
		Hud.root.visible = false
		var c2 := Camera3D.new()
		add_child(c2)
		var dm: Array = II.room.find_children("*", "GPUParticles3D", true, false)
		for n in II.npcs:
			if is_instance_valid(n) and n.get("role") == "customer":
				var en := Vector3.INF
				for q in dm:
					if q.global_position.distance_to(n.global_position) < en.distance_to(n.global_position) or en == Vector3.INF: en = q.global_position
				var y: Vector3 = (en - n.global_position) * Vector3(1, 0, 1)
				var on: Vector3 = n.model.skel.global_transform.basis.z * Vector3(1, 0, 1)
				print("L29 BILGI müşteri masaya bakış %.2f (1 = tam masaya, -1 = sırtı dönük), uzaklık %.2f" % [on.normalized().dot(y.normalized()), y.length()])
		_bak(not dm.is_empty(), "ızgara dumanı sayısı %d" % dm.size())
		if not dm.is_empty():
			var o: Vector3 = dm[0].global_position
			for q in [["izgara", Vector3(1.6, 0.5, 1.7)], ["izgara_u", Vector3(-1.2, 1.3, 3.2)]]:
				c2.global_position = o + q[1]
				c2.look_at(o + Vector3(0, 0.35, 0))
				c2.make_current()
				await _w(0.7)
				await _foto("h_" + q[0])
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
