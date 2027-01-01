extends Node
## Kök laboratuvarı uçtan uca (BOLUM=dis|ic)
var main: Node
var K
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("../_tmp/liste30/lab_%s.jpg" % n, 0.88)
func _cek(n: String, k: Vector3, h: Vector3) -> void:
	var c := Camera3D.new()
	add_child(c)
	c.fov = 65
	c.global_position = k
	c.look_at(h)
	c.make_current()
	await _w(0.5)
	await _shot(n)
	c.queue_free()
	if main.player.get("cam") is Camera3D: main.player.cam.make_current()
func _dur(ad: String) -> void:
	var h: Dictionary = K.hedef()
	print("SO %-22s iz=%s hedef=%s kayit=%s ic=%s can=%d" % [ad, Game.profile.get("track", ""), h.get("name", "-"), Game.profile.get("kok_lab"), Interiors.inst.inside, main.player.hp])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	if OS.has_environment("ING"): LazyFx.g("Lang").apply("en")
	K = LazyFx.g("KokLab")
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null or main.player == null or Game.profile.is_empty(): await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	while Interiors.inst.inside != "" or Interiors.inst.busy:
		if not Interiors.inst.busy: await Interiors.inst.exit()
		await _w(0.3)
	if K._kapi.is_empty():   # bahçe: kapı oyuncunun önünde sayılır
		var o0: Vector3 = main.player.global_position
		K._kapi = {"pos": o0, "radius": 4.5, "kind": "enter", "label": "[F] Laboratuvara gir", "room": "kok_lab", "vid": "", "out": o0 + Vector3(0, 0.2, 1.5)}
		Interact.add(K._kapi)
		K.tik()
	await _w(0.8)
	var pl = main.player
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	for k in Mastery.KEYS: Game.profile["mastery"][k] = 60.0
	Mastery.refresh_level(Game.profile)
	Game.profile["rank"] = 2
	Game.profile["active_mission"] = {}
	pl.apply_profile_stats()
	pl.hp = pl.max_hp
	await _w(2.5)
	Hud.close_dialog()
	_dur("soylenti guc %d" % int(Game.profile["level"]))
	var kp: Vector3 = K.kapi_yeri()
	var e: Array = []
	for q in [Vector2(0, 0), Vector2(-12, 12), Vector2(12, 12), Vector2(0, 24), Vector2(-7, -3), Vector2(7, -3), Vector2(0, -8), Vector2(0, -16)]:
		e.append(snappedf(Game.terrain_height(kp.x + q.x, kp.z - q.y) - kp.y, 0.1))
	print("SO kapi %s arazi farklari %s engel=%s" % [kp.round(), e, load("res://scripts/world/parsel.gd").engel(kp.x, kp.z + 6.0)])
	pl.respawn(K._kapi["out"] + Vector3(0, 0.3, 14))
	await _w(9.0)
	if "dis" in OS.get_environment("BOLUM"):
		await _cek("dis_on", kp + Vector3(-5, 3.0, 17), kp + Vector3(0, 2.4, 0))
		await _cek("dis_yakin", kp + Vector3(2.4, 1.6, 6.5), kp + Vector3(-0.3, 2.2, 0))
		await _cek("dis_yan", kp + Vector3(-26, 9, 8), kp + Vector3(0, 2, -8))
		await _cek("dis_arka", kp + Vector3(18, 12, -36), kp + Vector3(0, 2, -8))
		await _cek("dis_uzak", kp + Vector3(6, 16, 52), kp + Vector3(0, 2, -4))
	# hedefe gelince iz silinmiyor mu
	Missions.set_track("lab")
	pl.respawn(K._kapi["out"] + Vector3(0, 0.2, 0.0))
	await _w(1.0)
	pl.facing = PI
	_dur("kapi onu")
	var it = Interact.nearest(pl.global_position)
	print("SO kapi yazisi: %s  zemin farki %.2f" % [it.get("label", "YOK"), pl.global_position.y - kp.y])
	await _shot("dis_oyuncu")
	Interact.items.erase(K._kapi)
	await _w(2.6)
	print("SO silinen kapi geri geldi: %s" % (Interact.nearest(pl.global_position).get("room", "") == "kok_lab"))
	if "devam" in OS.get_environment("BOLUM"):
		# eski sürümün yarım görevi: üçüncü adımda kalmış
		Game.profile["kok_lab"] = {"kayit": [], "denek": false, "bildi": false, "tamam": false}
		Game.profile["active_mission"] = {"title": "Senju Hücresi", "rank": "A", "kg": "mokuton_nakil", "step": 2, "steps": [{"kind": "goto"}, {"kind": "collect"}, {"kind": "kill"}, {"kind": "points"}, {"kind": "defend"}], "village": "konoha"}
		K._eski_gorev()
		_dur("eski gorev")
		print("SO gorev bos=%s" % Game.profile["active_mission"].is_empty())
		await Interiors.inst.enter(K._kapi)
		await _w(0.5)
		await _devam(pl, Interiors.inst, kp)
		return
	if not "ic" in OS.get_environment("BOLUM"): return _son()
	await Interiors.inst.enter(K._kapi)
	await _w(1.0)
	_dur("iceri")
	await _shot("ic_giris")
	var I = Interiors.inst
	await _cek("ic_salon", I.L(0, 3.0, 16.4), I.L(0, 4.0, 46))
	await _cek("ic_dip", I.L(3.5, 2.6, 37), I.L(-0.5, 4.4, 51))
	await _cek("ic_arsiv", I.L(-15.6, 2.2, 25), I.L(-24, 1.4, 28.5))
	await _cek("ic_ameliyat", I.L(15.6, 2.3, 24.6), I.L(23, 1.3, 28.5))
	await _cek("ic_tup", I.L(4.0, 2.2, 28), I.L(11, 2.2, 34))
	# yürüme: koridordan salona gerçek tuşla
	pl.yaw = 0.0
	Input.action_press("forward")
	await _w(3.5)
	Input.action_release("forward")
	print("SO yuruyus derinlik %.1f y %.2f" % [I.origin.z - pl.global_position.z, pl.global_position.y - I.origin.y])
	for i in 5:
		var q: Array = K.KAYIT[i]
		I._teleport(I.L(q[0] + (0.0 if i != 0 else -1.2), 0.1, q[2] - (1.1 if i != 0 else 0.0)), 0.0)
		await _w(0.5)
		var n = Interact.nearest(pl.global_position)
		print("SO kayit %d yazi=%s no=%s konum=%s" % [i, n.get("label", "YOK"), n.get("no", "-"), (pl.global_position - I.origin).snapped(Vector3.ONE * 0.1)])
		Progress.interact(n)
		await _w(0.4)
		if i == 0: await _shot("kayit_yazi")
		Hud.close_dialog()
		if i == 2:   # yarıda çık, dön
			await I.exit()
			await _w(1.0)
			_dur("yarida cikis")
			await I.enter(K._kapi)
			await _w(0.5)
	await _w(1.5)
	_dur("kayitlar bitti")
	print("SO denek %s" % (K._oda.denek != null))
	await _devam(pl, I, kp)
func _devam(pl, I, kp: Vector3) -> void:
	I._teleport(I.L(0, 0.1, 30), 0.0)
	await _w(2.5)
	await _shot("denek")
	# ölüm: ilerleme durur mu
	pl.hp = 1.0
	pl.take_hit({"dmg": 1e5, "attacker": K._oda.denek, "melee": true, "kind": "heavy", "sure": true})
	await _w(1.0)
	while pl.is_dead() or pl.global_position.distance_to(kp) < 100.0: await _w(0.5)
	await _w(9.0)
	Hud.close_dialog()
	_dur("olumden sonra")
	await _shot("uyandi")
	pl = main.player
	pl.hp = pl.max_hp
	Missions.set_track("lab")
	await _w(0.5)
	print("SO isaret var=%s ad=%s kapiya=%.1f" % [Missions.has_marker, Missions.target_name, Missions.target_marker.distance_to(kp)])
	pl.respawn(K._kapi["out"] + Vector3(0, 0.3, 0))
	await _w(4.0)
	await I.enter(K._kapi)
	I._teleport(I.L(0, 0.1, 30), 0.0)
	await _w(3.0)
	_dur("geri donus")
	var d = K._oda.denek
	print("SO denek yeniden %s can %s guc %s" % [d != null, d.hp if d else 0, d.level if d else 0])
	await _w(6.0)
	print("SO denek dovusuyor mesafe %.1f oyuncu can %d/%d odada=%s" % [d.global_position.distance_to(pl.global_position), pl.hp, pl.max_hp, I._in_room(d.global_position, 0.0)])
	await _shot("denek2")
	d.take_hit({"dmg": 1e6, "attacker": pl, "melee": true, "kind": "heavy", "sure": true})
	await _w(3.0)
	_dur("denek yenildi")
	pl.hp = pl.max_hp
	I._teleport(I.L(0, 0.1, 43.4), 0.0)
	await _w(0.6)
	Progress.interact(Interact.nearest(pl.global_position))
	await _w(5.0)
	await _shot("kap_yazi")
	Hud.close_dialog()
	K._oda._nakle_gir()
	await _w(1.6)
	await _shot("nakil")
	await _w(2.8)
	print("SO dayanma basladi dalga %d ajan %d" % [K._oda.dalga, K._oda.ajan.size()])
	await _shot("ajan")
	await I.exit()   # dayanma sırasında kaç: yalnız nakil baştan
	await _w(1.0)
	_dur("dayanirken cikis")
	print("SO kalan ajan %d" % get_tree().get_nodes_in_group("fighters").filter(func(f): return f is Enemy and String(f.display_name).contains("Root Agent") or f is Enemy and String(f.arch.get("name", "")) == "Kök Ajanı").size())
	await I.enter(K._kapi)
	I._teleport(I.L(0, 0.1, 43.4), 0.0)
	await _w(0.6)
	print("SO kap yerinde %s" % is_instance_valid(K._oda.kap))
	K._oda._nakle_gir()
	await _w(4.0)
	for k in 30:
		pl.hp = pl.max_hp
		if K.bitti(): break
		for a in K._oda.ajan:
			if is_instance_valid(a) and not a.dead:
				a.take_hit({"dmg": 1e6, "attacker": pl, "melee": true, "kind": "heavy", "sure": true})
		await _w(0.8)
	await _w(1.5)
	_dur("bitti")
	print("SO mokuton=%s hucre=%s bekleyen=%s" % [Progress.has_nature("mokuton"), Game.profile["flags"].get("senju_cells"), Game.profile["learned"].filter(func(j): return "mokuton" in j or "moku_" in j)])
	await _shot("bitis")
	Hud.close_dialog()
	await I.exit()
	await _w(1.5)
	print("SO disari ic='%s' engel=%s yerde=%s" % [I.inside, load("res://scripts/world/parsel.gd").engel(pl.global_position.x, pl.global_position.z), pl.grounded])
	_son()
func _son() -> void:
	print("SO BITTI")
	Game.profile = {}
	Game.delete_slot(96)
	get_tree().quit()
