extends Node
## Şehir kalabalığı: KOY=konoha,suna... her köyde merkeze yakın bir sokakta kişi sayısı, FPS (kalabalık açık / kapalı), yakın + uzak görüntü.
## VUR=1: ilk köyde yumruk / mermi / alan vuruşu, düşen kişi, kaçış ve suç kuralı da denenir.
var main: Node
var cam: Camera3D
var hata: Array = []


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _bak(ok: bool, ne: String) -> void:
	print("KL %s %s" % ["TAMAM" if ok else "HATA ", ne])
	if not ok:
		hata.append(ne)


func _fps(sn: float) -> Array:
	var t0 := Time.get_ticks_usec()
	var son := t0
	var n := 0
	var en := 0
	while Time.get_ticks_usec() - t0 < int(sn * 1e6):
		await get_tree().process_frame
		var t := Time.get_ticks_usec()
		en = maxi(en, t - son)
		son = t
		n += 1
	return [n * 1e6 / float(son - t0), en / 1000.0]


func _foto(ad: String, k: Vector3, h: Vector3) -> void:
	cam.global_position = k
	cam.look_at(h)
	cam.make_current()
	await _w(0.35)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900, Image.INTERPOLATE_BILINEAR)
	im.save_jpg("D:/Naruto 3D Game/_tmp/kalabalik/foto/%s.jpg" % ad, 0.9)


func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/kalabalik/foto")
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.45
	Cheats.weather = "clear"
	await _w(3.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
		await _w(0.5)
	var kl = Combat.kalabalik
	if kl == null:
		print("KL HATA kalabalık düğümü yok")
		get_tree().quit()
		return
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.far = 9000.0
	main.add_child(cam)
	var pl: Player = main.player
	var ilk := true
	for id in OS.get_environment("KOY").split(",", false):
		var v := Game.village(id)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		pl.respawn(Vector3(c.x, Game.ground_height(c.x, c.z) + 1.0, c.z))
		await _w(1.5)
		# merkeze yakın, en çok sokak örneği olan yer
		var en := Vector2(c.x, c.z)
		var eb := -1
		for h in kl._ornek.get(id, {}):
			var L: Array = kl._ornek[id][h]
			var o: Vector2 = L[0][2]
			if o.distance_to(Vector2(c.x, c.z)) < float(v["r"]) * 0.45 and L.size() > eb:
				eb = L.size()
				en = o
		pl.respawn(Vector3(en.x, Game.ground_height(en.x, en.y) + 1.0, en.y))
		var bt := Time.get_ticks_msec()
		while String(kl.koy) != id and Time.get_ticks_msec() - bt < 40000:      # köy kurulana kadar halk doğmaz
			await _w(0.5)
		print("KL %s halk %.1f sn sonra geldi, modeli %s" % [id, (Time.get_ticks_msec() - bt) / 1000.0, kl._model_koy])
		await _w(4.0)
		pl.hp = pl.max_hp
		var ben: Vector3 = pl.global_position
		var say := {}
		var yk := 0
		var gom := 0
		for i in kl.EN:
			var h: int = kl.har[i]
			say[h] = int(say.get(h, 0)) + 1
			if h != 7:
				var p: Vector3 = kl.konum(i)
				if p.distance_to(ben) < 40.0:
					yk += 1
				var zm: float = kl._zemin(pl.get_world_3d().direct_space_state, p.x, p.z)
				if absf(p.y - zm) > 0.45:
					gom += 1
					print("KL YER %s kişi %d (%.1f, %.2f, %.1f) zemin %.2f arazi %.2f hareket %d uzaklık %.0f" % [id, i, p.x, p.y, p.z, zm, Game.ground_height(p.x, p.z), h, p.distance_to(ben)])
		_bak(kl.canli > 25, "%s: canlı %d / hedef %d, 40 m içinde %d, hareketler %s, sokak örneği %d" % [id, kl.canli, kl.hedef, yk, say, kl._yakin.size()])
		_bak(gom < maxi(4, int(kl.canli * 0.05)), "%s: ayağı yerde olmayan %d" % [id, gom])
		pl.cam.make_current()
		await _w(0.3)
		var a: Array = await _fps(2.5)
		kl.visible = false
		var b: Array = await _fps(2.0)
		kl.visible = true
		print("KL %s FPS kalabalıkla %.0f (en uzun %.0f ms), kalabalıksız %.0f (en uzun %.0f ms) | çizim %d" % [id, a[0], a[1], b[0], b[1], int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))])
		# en yakın kişiye yakın plan + sokağın geneli
		var yki := -1
		var yd := 1e9
		for i in kl.EN:
			if kl.har[i] < 3 and kl.konum(i).distance_to(ben) < yd and kl.konum(i).distance_to(ben) > 4.0:
				yd = kl.konum(i).distance_to(ben)
				yki = i
		if yki >= 0:
			var q: Vector3 = kl.konum(yki)
			var on: Vector3 = (kl.yon[yki] as Vector3) * Vector3(1, 0, 1)
			await _foto(id + "_yakin", q + on.normalized() * 3.4 + on.cross(Vector3.UP).normalized() * 1.4 + Vector3.UP * 1.5, q + Vector3.UP * 0.95)
		# en kalabalık iki sokak: kamera yolun üstünde, yol boyunca bakar
		var sec := []
		for i in kl.EN:
			if kl.har[i] < 3 and kl.konum(i).distance_to(ben) < 80.0:
				var y := 0
				for k in kl.EN:
					if kl.har[k] < 3 and kl.konum(k).distance_to(kl.konum(i)) < 18.0:
						y += 1
				sec.append([y, i])
		sec.sort_custom(func(m, n): return m[0] > n[0])
		var son := Vector3.INF
		var no := 0
		for e in sec:
			var q2: Vector3 = kl.konum(e[1])
			if no > 1 or (son != Vector3.INF and q2.distance_to(son) < 30.0):
				continue
			son = q2
			var rd: Dictionary = kl._yollar[id][kl.yolu[e[1]]]
			var a0: Vector2 = kl._nokta(rd, maxf(0.0, kl.u[e[1]] - 14.0), 0.0)
			var b0: Vector2 = kl._nokta(rd, kl.u[e[1]] + 10.0, 0.0)
			if a0.distance_to(b0) < 8.0:
				continue
			await _foto(id + "_sokak%d" % no, Vector3(a0.x, q2.y + 3.2, a0.y), Vector3(b0.x, q2.y + 0.6, b0.y))
			no += 1
		var gor := {}      # köyün kendi işleri: her çeşitten en yakındaki, önden yakın plan
		var sirali := range(kl.EN)
		sirali.sort_custom(func(m, n): return kl.konum(m).distance_to(ben) < kl.konum(n).distance_to(ben))
		for i in sirali:
			var kod: int = kl.har[i] if kl.har[i] >= 14 else (100 + kl.yuk[i] if kl.har[i] < 2 and kl.yuk[i] > 0 else 0)
			if kod == 0 or gor.has(kod) or gor.size() > 5 or kl.konum(i).distance_to(ben) > 90.0:
				continue
			gor[kod] = 1
			var q3: Vector3 = kl.konum(i)
			var o3: Vector3 = ((kl.yon[i] as Vector3) * Vector3(1, 0, 1)).normalized()
			await _foto("%s_is%d" % [id, gor.size()], q3 + o3 * 2.2 + o3.cross(Vector3.UP) * 2.6 + Vector3.UP * 1.7, q3 + Vector3.UP * 0.9 + o3 * 0.4)
		print("KL %s çekilen işler %s" % [id, gor.keys()])
		pl.cam.make_current()
		if ilk and OS.get_environment("VUR") != "":
			await _vurus(kl, pl)
		ilk = false
	print("KL SONUC %s" % ("HEPSİ TAMAM" if hata.is_empty() else "HATALAR: " + "; ".join(hata)))
	get_tree().quit()


func _yakin_kisi(kl, p: Vector3) -> int:
	var en := -1
	var ed := 1e9
	for i in kl.EN:
		if kl.har[i] < 3 and kl.korku[i] <= kl.saat:
			var d: float = kl.konum(i).distance_to(p)
			if d < ed:
				ed = d
				en = i
	return en


func _vurus(kl, pl: Player) -> void:
	var rogue0: bool = Orgs.is_rogue()
	# 1. zayıf yumruk: ölmez, çevre kaçar
	var i := _yakin_kisi(kl, pl.global_position)
	var p: Vector3 = kl.konum(i)
	Combat.hit_sphere(pl, p + Vector3.UP, 0.7, {"dmg": 8.0, "kind": "light"})
	await _w(0.6)
	var kacan := 0
	for k in kl.EN:
		if kl.har[k] == 3:
			kacan += 1
	_bak(kl.har[i] < 4 and kacan > 0, "zayıf vuruş öldürmedi, kaçan %d" % kacan)
	await _foto("vurus_kacis", p + Vector3(8, 4, 8), p + Vector3.UP)
	# 2. mermi: yoldaki kişiyi düşürür
	i = _yakin_kisi(kl, pl.global_position)
	p = kl.konum(i)
	var yan := Vector3(1, 0, 0)
	var kp = kl.mermi(p + Vector3.UP * 1.1 - yan * 3.0, p + Vector3.UP * 1.1 + yan * 3.0, 0.2, {"dmg": 60.0}, pl)
	_bak(kp != null and kl.har[i] == 4, "mermi kişiyi düşürdü (yer %s)" % str(kp))
	await _w(0.25)
	await _foto("vurus_dusus", p + Vector3(3, 1.6, 3), p + Vector3.UP * 0.5)
	await _w(1.0)
	await _foto("vurus_yatan", p + Vector3(2.4, 2.0, 2.4), p + Vector3.UP * 0.1)
	_bak(kl.har[i] == 5, "yerde yatıyor (%d)" % kl.har[i])
	_bak(Orgs.is_rogue() == rogue0, "tek kaza kaçak yapmadı")
	# 3. alan: güçlü vuruş birden çok kişiyi düşürür
	await _w(2.5)
	i = _yakin_kisi(kl, pl.global_position + Vector3(25, 0, 0))
	if i >= 0:
		p = kl.konum(i)
		var o0: int = int(kl.olc.get("olen", 0))
		Combat.hit_sphere(pl, p + Vector3.UP * 0.5, 9.0, {"dmg": 90.0, "kind": "heavy", "element": "katon"})
		_bak(int(kl.olc.get("olen", 0)) > o0, "alan vuruşu %d kişiyi düşürdü" % (int(kl.olc.get("olen", 0)) - o0))
		await _w(1.4)
		await _foto("vurus_alan", p + Vector3(11, 8, 11), p)
	print("KL suç kaydı: aranma %s, kaçak %s" % [Game.profile["flags"].get("crime_heat", 0), Orgs.is_rogue()])
