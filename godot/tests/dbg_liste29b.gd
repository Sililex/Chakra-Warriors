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
	if OS.get_environment("YALNIZ") != "kumo":
		await _ana(II)
	# --- Kumo sızması
	print("L29 BILGI uzaktayken Kumo makam kapısı: %s" % [LazyFx.g("ClanIssues").office_pos("kumo")])
	Missions.accept(LazyFx.g("AnbuGizli").sizma_gorevi("konoha", "kumo"))
	await _w(1.0)
	Game.world.env.time_of_day = 0.95
	await _git(Missions._w(Missions._cur()["at"]))
	await _bekle(func(): return String(Missions._cur().get("kind", "")) == "points", 12.0)
	_bak(String(Missions._cur().get("kind", "")) == "points", "köy dışı adımı geçti")
	await _git(Game.from_map(Vector2(float(Game.village("kumo")["x"]), float(Game.village("kumo")["y"]))) + Vector3(0, 0, 120))
	var op = null
	for i in 40:   # köy yüklenip kapı yerine oturana dek
		var o2 = LazyFx.g("ClanIssues").office_pos("kumo")
		if o2 != null and op != null and op.distance_to(o2) < 0.5 and i > 8: break
		op = o2
		await _w(1.0)
	await _w(1.5)
	print("L29 BILGI görev hedefi %s, köy ortası %s" % [Missions.target_marker, Game.from_map(Vector2(float(Game.village("kumo")["x"]), float(Game.village("kumo")["y"])))])
	_bak(op != null, "Kumo makam kapısı")
	if op != null:
		await _git(op)
		await _w(2.0)
		op = LazyFx.g("ClanIssues").office_pos("kumo")
		_bak(op != null and Missions.target_marker.distance_to(op) < 4.0, "görev işareti Kage kapısında")
		await _foto("kumo_kapi")
		var kd: Dictionary = Interact.nearest(op)
		print("L29 BILGI Kumo kapısı '%s' oda %s vid %s" % [kd.get("label", "-"), kd.get("room", "-"), kd.get("vid", "-")])
		if kd.is_empty(): get_tree().quit(); return
		II.enter(kd)
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(2.0)
		var ag = LazyFx.g("AnbuGizli").I()
		_bak(ag.evre == 1 and not ag.belge.is_empty(), "içeride '%s', masa %s, evre %d" % [II.inside, II.office_seat, ag.evre])
		await _foto("sizma")
		if not ag.belge.is_empty():
			pl.global_position = ag.belge["pos"] + Vector3(0, 0, 1.4)
			await _w(0.8)
			_bak(String(Interact.nearest(pl.global_position).get("kind", "")) == "gizli", "belgede F yazısı '%s'" % Interact.nearest(pl.global_position).get("label", "-"))
			ag._aldi()
			await _w(2.0)
			_bak(ag.evre == 2, "belge alındı, kaçış evresi %d" % ag.evre)
	print("L29 BITTI")
	get_tree().quit()


func _ana(II) -> void:
	# --- jutsu penceresi (oyuncunun 3511x2155 oranı)
	var eski: Vector2i = get_window().size
	get_window().size = Vector2i(2346, 1440)
	Game.profile["clan"] = "namikaze"
	LazyFx.g("Menus").ninja_menu(main, "jutsu", "hiraishin_rasengan")
	await _w(1.0)
	await _foto("jutsu")
	get_window().size = eski
	Hud.close_dialog()
	LazyFx.g("Menus").clear()
	Game.paused = false
	get_tree().paused = false
	await _w(0.4)
	# --- yakınların yeri
	var fs: Dictionary = LazyFx.g("Friends").all()
	var L := []
	for i in 4:
		var id: String = LazyFx.g("Friends")._make_friend("Dost %d" % i, "", {"gender": "m"}, 40, "Dost")
		fs[id]["job"] = "evde"
		L.append(LazyFx.g("Friends").where(id))
	var en := 1e9
	for i in 4:
		for j in i: en = minf(en, L[i].distance_to(L[j]))
	_bak(en > 5.0, "evdeki dört dost ayrı yerde, en yakın ikisi %.0f m" % en)
	var ilk: String = fs.keys()[-1]
	LazyFx.g("Friends").injure(ilk, "test")
	var hq: Vector3 = Exams.find_point(["hospital"], "konoha")
	_bak(LazyFx.g("Friends").where(ilk).distance_to(hq) < 3.0, "yaralı dost hastanede işaretli")
	# --- genin takımı
	PupilSquad.adopt(fs.keys().slice(fs.size() - 3))
	_bak(PupilSquad.active_team(), "takım bağlandı")
	PupilSquad.release()
	_bak(not PupilSquad.active_team(), "takım bırakıldı")
	# --- dağılmış kargo
	var pm: Vector2 = Game.to_map(pl.global_position)
	var yer: Array = Missions._near_spot([pm.x, pm.y - 900.0], 30, 120, true)
	Missions.accept({"title": "Dağılmış Kargo", "rank": "D", "village": "konoha", "giver": "Pano", "brief": "-", "id": "t_kargo", "steps": [{"kind": "collect", "at": yer, "item": "kargo sandığı", "n": 3, "spread": 18, "text": "Topla"}]})
	await _git(Missions._w(yer))
	await _w(3.0)
	var ks: Array = Interact.items.filter(func(it): return String(it.get("qkey", "")) == Missions._key())
	_bak(ks.size() >= 3, "kargo sandığı etkileşimi %d / 3" % ks.size())
	for k in ks:
		await _git(k["pos"] + Vector3(1.0, 0, 0))
		var n: Dictionary = Interact.nearest(pl.global_position)
		_bak(is_same(n, k), "sandıkta F yazısı '%s' uzaklık %.1f" % [n.get("label", "-"), pl.global_position.distance_to(k["pos"])])
	if not ks.is_empty():
		await _foto("kargo")
		var yn: Dictionary = Interact.nearest(pl.global_position)
		if not yn.is_empty(): Progress.interact(yn)
		await _w(5.0)
		var kalan: int = Interact.items.filter(func(it): return String(it.get("qkey", "")) == Missions._key()).size()
		print("L29 BILGI sandık alındıktan sonra etkileşim %d, ilerleme %s" % [kalan, Missions.active().get("prog", Missions.active().get("count", "?"))])
	Missions.abandon()
	await _w(1.0)
	# --- cesetten kalp
	var e := Enemy.new()
	e.setup(Orgs._village_arch("kumo", 1, "jonin"))
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 3.0
	await _w(1.0)
	e.die({"attacker": pl, "dmg": 1.0, "dir": Vector3.FORWARD})
	await _w(2.0)
	_bak(is_instance_valid(e) and e.is_in_group("cesetler"), "ceset kaldı")
	if is_instance_valid(e):
		load("res://scripts/combat/fx/kil_kalp_v2.gd").kakuzu_kalp_calma(PathJutsu.get_pinst(), pl, null)
		await _w(2.0)
		_bak(is_instance_valid(e) and e.has_meta("kalbi_yok"), "cesetten kalp alındı")
	# --- yılan ini
	var kp: Array = Interact.items.filter(func(it): return String(it.get("room", "")) == "snake_lab")
	_bak(not kp.is_empty(), "yılan ini kapısı")
	if not kp.is_empty():
		await _git(kp[0]["out"])
		II.enter(kp[0])
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(1.0)
		var c: Dictionary = Interact.nearest(pl.global_position)
		print("L29 BILGI inde yazı '%s' tür %s" % [c.get("label", "-"), c.get("kind", "-")])
		var ex: Array = (II.items + Interact.items).filter(func(it): return String(it.get("kind", "")) == "exit")
		_bak(not ex.is_empty(), "inde çıkış noktası, uzaklık %.1f" % (pl.global_position.distance_to(ex[0]["pos"]) if not ex.is_empty() else -1.0))
		await _foto("in")
		if not ex.is_empty():
			var kam: Vector3 = ex[0]["pos"]
			pl.global_position = Vector3(kam.x, pl.global_position.y, kam.z)
			await _w(1.0)
			var c2: Dictionary = Interact.nearest(pl.global_position)
			_bak(String(c2.get("kind", "")) == "exit", "çıkışta F yazısı '%s' uzaklık %.1f" % [c2.get("label", "-"), pl.global_position.distance_to(kam)])
			Progress.interact(ex[0])
			await _bekle(func(): return II.inside == "" and not II.busy, 12.0)
			await _w(1.5)
			_bak(II.inside == "" and pl.global_position.distance_to(kp[0]["out"]) < 12.0, "inden çıkıldı, kapıya %.1f m" % pl.global_position.distance_to(kp[0]["out"]))
			await _foto("in_cikis")
