extends Node
## Oyuncu gerçek tuşla yürür / koşar; diz ve gövde eğimi GİDİŞ yönüne göre ölçülür (+ = doğru), yandan görüntü alınır
var main: Node
var cam: Camera3D
func _ready() -> void:
	await get_tree().process_frame
	Menus.clear()
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var p = main.player
	cam = Camera3D.new()
	main.add_child(cam)
	Hud.show_game_hud(false)
	for k in 20:   # oyun oyuncunun evinde başlar: dışarı çık
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		Interiors.inst.exit()
		await get_tree().create_timer(0.5).timeout
	print("YONDURUM icerisi=", Interiors.inst.inside if Interiors.inst else "")
	if not Game.test_alani():   # tam dünya: hata düzeltmeleri + ekranlar (Konoha'nın içinde)
		var kv: Dictionary = Game.village("konoha")
		p.respawn(Missions.open_ground(Game.from_map(Vector2(float(kv["x"]), float(kv["y"]) - 120.0)), 60.0) + Vector3.UP * 0.4)
		await get_tree().create_timer(4.0).timeout
		Hud.close_dialog()
		print("YONDURUM konum=", p.global_position, " zemin=", Game.ground_height(p.global_position.x, p.global_position.z))
		await _hatalar(p)
		await _ekranlar(p)
		get_tree().quit()
		return
	for mod in ["walk", "run", "ninja"]:
		p.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
		await get_tree().create_timer(1.5).timeout
		Hud.close_dialog()
		if mod == "walk":
			_bas("walk")
		if mod == "ninja":
			Input.action_press("dash")
		Input.action_press("forward")
		await get_tree().create_timer(1.2).timeout
		var bek := 0.0
		while Vector2(p.velocity.x, p.velocity.z).length() < 1.0 and bek < 25.0:   # dünya hâlâ kuruluyorsa hareket edene dek bekle
			await get_tree().create_timer(0.5).timeout
			bek += 0.5
			if Hud.dialog_open():
				Hud.close_dialog()
		print("YONDURUM %s bekleme=%.1f v=%s yer=%s konum=%s durdu=%s/%s pencere=%s tus=%s islem=%s" % [mod, bek, p.velocity, p.grounded, p.global_position, Game.paused, get_tree().paused, Hud.dialog_open(), Input.is_action_pressed("forward"), p.is_physics_processing()])
		if bek >= 25.0:
			get_viewport().get_texture().get_image().save_png("../_tmp/yon_shot/durum_%s.png" % mod)
		var sk: Skeleton3D = p.model.skel
		var diz := 0.0
		var egim := 0.0
		var bak := 0.0
		var hiz := 0.0
		var n := 0
		var klip := {}
		for f in 40:
			await RenderingServer.frame_post_draw
			var v: Vector3 = p.velocity
			v.y = 0.0
			if v.length() < 0.3:
				await get_tree().process_frame
				continue
			var d := v.normalized()
			var g = func(b: String) -> Vector3: return (sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b))).origin
			egim += ((g.call("Neck") - g.call("Hips")) as Vector3).normalized().dot(d)
			for s in ["Left", "Right"]:
				diz += ((g.call(s + "LowerLeg") - (g.call(s + "UpperLeg") + g.call(s + "Foot")) * 0.5) as Vector3).dot(d) * 0.5
			var yan: Vector3 = g.call("LeftUpperLeg") - g.call("RightUpperLeg")
			bak += yan.cross(Vector3.UP).normalized().dot(d)
			hiz += v.length()
			klip[p.model.current] = int(klip.get(p.model.current, 0)) + 1
			n += 1
			cam.current = true
			var o: Vector3 = p.global_position + Vector3(0, 0.95, 0)
			cam.global_position = o + d.cross(Vector3.UP) * 3.2 + d * 0.4
			cam.look_at(o + d * 0.4, Vector3.UP)
			if f in [10, 16, 22, 28]:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("../_tmp/yon_shot/%s_%d.png" % [mod, f])
			await get_tree().process_frame
		var c := maxf(n, 1)
		print("YONTEST %s kare=%d hiz=%.1f klip=%s bakis=%.2f egim=%.2f diz=%.3f" % [mod, n, hiz / c, klip, bak / c, egim / c, diz / c])
		Input.action_release("forward")
		Input.action_release("dash")
		if mod == "walk":
			_bas("walk")
	get_tree().quit()


func _bas(a: String) -> void:
	for d in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = d
		Input.parse_input_event(e)


func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("HATATEST %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])


func _hatalar(p) -> void:
	var pr: Dictionary = Game.profile
	# 7
	var cf: Dictionary = Susanoo.config(pr)
	for yv in ["sag_goz", "sol_goz"]:   # Susanoo artık gözsüz açılmaz: iki göze de Ebedi Mangekyō
		pr["gear"].append({"uid": 990000 + pr["gear"].size(), "id": "goz_ems", "lvl": 3})
		pr["equip"][yv] = pr["gear"][-1]["uid"]
	cf["mastery"] = Susanoo.step_need(5) - 1.0
	var t0: int = Susanoo.max_tier(pr)
	cf["mastery"] = Susanoo.step_need(5)
	_ok("susanoo", t0 == 4 and Susanoo.max_tier(pr) == 5, "yazan sure=%d" % int(Susanoo.step_need(5)))
	# 4
	var a = Enemy.archetype("rogue", 0)
	var e = Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = p.global_position + Vector3(30, 0, 0)
	e.set_physics_process(false)
	e.team = "enemy"
	e.hp = e.max_hp * 0.1
	e.set_meta("faction", "rogue")
	var kacak: bool = RogueBonds.spareable(e, {"attacker": p})
	e.set_meta("faction", "iwa")
	_ok("pes_penceresi", kacak and not RogueBonds.spareable(e, {"attacker": p}), "yabandaki kacak=%s" % kacak)
	# 6
	for j in ["rikudo_sennin_modo", "rikudo_senjutsu"]:
		if not j in pr["learned"]:
			pr["learned"].append(j)
	pr["jubi_jinchuriki"] = false
	p.chakra = p.max_chakra
	p.combat.begin_cast("rikudo_sennin_modo")
	await get_tree().create_timer(3.0).timeout
	_ok("rikudo_kilit", not Buffs.has("rikudo_sennin") and p.combat.action == "", "sebep=%s" % LazyFx.g("Modes").lock_reason("rikudo_sennin_modo"))
	# 5
	var q: Dictionary = LegendPaths._quest("tip", "store", "byakugo_no_in")
	_ok("byakugo", LegendPaths.quest_path_name("byakugo_no_in") != "" and (q.get("steps", []) as Array).size() == 3, String(q.get("title", "")))
	# 3
	var kd: Dictionary = LazyFx.g("Kidnap").D()
	kd["carry"] = {"name": "Deneme (Kurama jinchūriki)", "vid": ""}
	var tut: bool = LazyFx.g("Kidnap").holds_host("kurama", "Deneme")
	kd["carry"] = {}
	_ok("rehine_kopya", tut and not LazyFx.g("Kidnap").holds_host("kurama", "Deneme"))
	# 8
	var ds = Game.world.get_world_3d().direct_space_state
	var kapali := Vector3.INF
	for i in 1500:
		var c: Vector3 = p.global_position + Vector3(randf_range(-60, 60), 0, randf_range(-60, 60))
		c.y = Game.ground_height(c.x, c.z)
		if not Missions._og_ok(c, ds):
			kapali = c
			break
	if kapali == Vector3.INF:
		_ok("gorev_kisisi", false, "dolu nokta bulunamadi")
	else:
		var n = Missions._make_npc(Missions._npc("deneme", "Deneme"), p.global_position)
		n.global_position = kapali
		Missions.st["unstick_t"] = 0.0
		Missions._unstick_npc(n, {}, p)
		_ok("gorev_kisisi", Missions._og_ok(n.global_position, ds) and n.global_position.distance_to(kapali) > 0.5, "tasinma=%.1f m oyuncuya=%.0f m ic=%s" % [n.global_position.distance_to(kapali), kapali.distance_to(p.global_position), Interiors.inst.inside if Interiors.inst else ""])
		n.queue_free()
	# 1 + 2
	e.set_physics_process(true)
	var b = TailedBeast.new()
	b.setup("matatabi")
	get_tree().current_scene.add_child(b)
	b.global_position = p.global_position + Vector3(0, 0, 45)
	b.global_position.y = Game.ground_height(b.global_position.x, b.global_position.z)
	b.home = b.global_position
	await get_tree().process_frame
	b._start_fight()
	b.set_physics_process(false)
	var ilk: Node3D = b._foe()
	for i in 200:   # govdeye 3-6 m kalana dek yaklastir (uzakta cekilme zaten olmaz)
		if b.body_gap(p.global_position + Vector3.UP) < 6.0:
			break
		b.global_position.z -= 0.5
		b.global_position.y = Game.ground_height(b.global_position.x, b.global_position.z)
		b.force_update_transform()
		await get_tree().process_frame
	var bosluk: float = b.body_gap(p.global_position + Vector3.UP)
	var pos0: Vector3 = b.global_position
	for i in 60:   # 1 sn: oyuncu gövdeye 4 m
		var to: Vector3 = p.global_position - b.global_position
		to.y = 0.0
		b._keep_out(p, to, to.length(), 1.0 / 60.0)
	var cek: float = Vector2(b.global_position.x - pos0.x, b.global_position.z - pos0.z).length()
	print("canavar_kacma burada yalniz bilgi (asil olcum test_canavar_kacma.gd): bosluk=%.1f cekilme=%.1f" % [bosluk, cek])
	e.set_meta("faction", "iwa")
	e.hp = e.max_hp
	e.global_position = b.global_position + Vector3(6, 0, 0)
	b._wf_t = 0.0
	_ok("canavar_hedef", ilk == p and b._foe() == e, "ilk=oyuncu:%s sonra=dibindeki:%s" % [ilk == p, b._foe() == e])
	var once := get_tree().get_nodes_in_group("fighters").size()
	TailedBeasts._def_t = 0.0
	TailedBeasts._village_defends(0.5)
	var sav := 0
	for f in get_tree().get_nodes_in_group("fighters"):
		if f is Enemy and f.target == b and f.team == "player":
			sav += 1
	_ok("koy_savunma", sav > 0, "savunan=%d koy=%s" % [sav, LazyFx.g("VillageFall").vid_at(b.global_position, 1.1)])


func _ekranlar(p) -> void:
	var F = LazyFx.g("Friends")
	var CP = LazyFx.g("ClanPolitics")
	var CT = LazyFx.g("ClanTab")
	for x in [["t1", "Deneme Bir", 2, true, "katon", false], ["t2", "Deneme Iki", 1, false, "suiton", true]]:
		F.all()[x[0]] = {"name": x[1], "ninja": true, "bond": 40, "rank": x[2], "party": x[3], "element": x[4], "medic": x[5], "clan": "", "village": "konoha", "look": {"gender": "m"}, "role": "patrol", "eye": [0, 0]}
	var s1: Dictionary = LazyFx.g("TeamTab").sheet(F.all()["t1"])
	var s2: Dictionary = LazyFx.g("TeamTab").sheet(F.all()["t1"])
	_ok("takim_kalici_jutsu", s1["jutsu"] == s2["jutsu"] and not (s1["jutsu"] as Array).is_empty(), str(s1["jutsu"]))
	_ok("takim_sifaci", LazyFx.g("TeamTab").sheet(F.all()["t2"])["role"] == "med")
	var cs: Array = CP.clans_of("konoha")
	Game.profile["clan"] = cs[0]
	Game.profile["ryo"] = 50000
	Game.profile["rank"] = 2
	var r: Dictionary = CP.rec("konoha", cs[0])
	r["rel"] = 0
	CT.mend("konoha", cs[0])
	var a1 := int(r["rel"])
	CT.incite("konoha", cs[0])
	var t0: int = CP.tie("konoha", cs[0], cs[1])
	CT.present("konoha", cs[0], cs[1])
	_ok("klan_islem", a1 == 10 and int(r["rel"]) == -2 and CP.tie("konoha", cs[0], cs[1]) == t0 + 12 and int(Game.profile["ryo"]) == 43000, "ryo=%d" % int(Game.profile["ryo"]))
	r["rel"] = -40
	for tb in ["team", "clan"]:
		Menus.ninja_menu(main, tb)
		await get_tree().create_timer(0.8).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("../_tmp/yon_shot/ekran_%s.png" % tb)
	Menus.clear()
	var to: Array = CT.targets("konoha", cs[0])
	CT.migrate("konoha", cs[0], to[0])
	_ok("klan_goc", Progress.home() == to[0] and CP.clans_of(to[0]).has(cs[0]) and not CP.clans_of("konoha").has(cs[0]), "%s -> %s" % [cs[0], to[0]])
