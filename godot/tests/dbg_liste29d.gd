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
	# --- dükkân: mühür penceresi açılıp kapanınca görüntü titriyor mu
	var dk: Array = Interact.items.filter(func(it): return String(it.get("room", "")) in ["weapon_shop", "scrolls", "pharmacy"] and String(it.get("vid", "konoha")) == "konoha")
	if not dk.is_empty():
		await _git(dk[0]["pos"])
		II.enter(dk[0])
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(2.5)
		var once := await _titre()
		for i in 2:
			var ms: Control = load("res://scripts/ui/muhur_calisma.gd").ac("katon_gokakyu" if Data.jutsu.has("katon_gokakyu") else Data.jutsu.keys().filter(func(k): return not (Data.jutsu[k].get("seals", []) as Array).is_empty())[0])
			await _w(1.0)
			ms.kapat()
			await _w(0.1)
			var sonra := await _titre()
			_bak(sonra[0] < once[0] * 3.0 + 0.01, "dükkân '%s' kare farkı önce %.4f, pencere kapanınca %.4f (en büyük %.4f)" % [II.inside, once[0], sonra[0], sonra[1]])
		await _foto("dukkan")
		II.exit()
		await _bekle(func(): return II.inside == "" and not II.busy, 12.0)
	# --- köyde serbest canavar
	var v: Dictionary = Game.village("konoha")
	var mer: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var TB = TailedBeasts
	var bp: Vector3 = Missions.open_ground(pl.global_position + Vector3(50, 0, 0), 30.0)
	TB._spawn_freed("kokuo", bp, {"name": "Deneme"})
	await _w(6.0)
	var b = TB.spawned.get("kokuo")
	_bak(b != null and is_instance_valid(b) and b.home.distance_to(mer) > float(v["r"]) * 1.3, "canavarın döneceği yer köyün dışında")
	var kork := 0
	for k in get_tree().get_nodes_in_group("kalabalik"):
		for i in k.korku.size():
			if k.korku[i] > k.saat: kork += 1
	_bak(kork > 0, "kaçışan köylü %d" % kork)
	_bak(b != null and b.has_meta("defended") and b.get_meta("defended").size() > 0, "savunmaya gelen ninja %d" % (b.get_meta("defended").size() if b != null and b.has_meta("defended") else 0))
	await _foto("canavar")
	if b != null and is_instance_valid(b): b.queue_free()
	# --- Otogakure arenası
	var vo: Dictionary = Game.village("oto")
	var a: Vector3 = Game.from_map(Vector2(float(vo["x"]) + 250.0, float(vo["y"]) - 225.0))
	await _git(a + Vector3(-95, 0, 60))
	await _w(9.0)
	var hs := []
	for i in 24: hs.append(Game.terrain_height(a.x + cos(TAU * i / 24.0) * 50.0, a.z + sin(TAU * i / 24.0) * 50.0))
	_bak(hs.max() - hs.min() < 0.3, "arena çevresi yükseklik farkı %.2f m" % (hs.max() - hs.min()))
	var cam := Camera3D.new()
	add_child(cam)
	cam.far = 4000.0
	Hud.root.visible = false
	for k in [["oto_a", Vector3(-110, 30, 70)], ["oto_b", Vector3(95, 14, -85)]]:
		cam.global_position = a + k[1]
		cam.global_position.y = Game.terrain_height(cam.global_position.x, cam.global_position.z) + k[1].y
		cam.look_at(Vector3(a.x, Game.terrain_height(a.x, a.z) + 6.0, a.z))
		cam.make_current()
		await _w(1.5)
		await _foto(k[0])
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
