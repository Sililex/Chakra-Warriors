extends Node
## Dövüş temposu (liste 52): tarzların vuruş süreleri + oyuncu gerçek tuşla kombo + iki düşman kendi arasında. TEST_ALANI=1, EK="--fixed-fps 60"
## film: _tmp/tempo/film_<ET>/k####.jpg (ET boşsa film yok)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, false).timeout
func _tus(ad: String, bas: bool) -> void:
	var e := InputEventAction.new()
	e.action = ad
	e.pressed = bas
	Input.parse_input_event(e)
	if bas: Input.action_press(ad)
	else: Input.action_release(ad)
## Bahçedeki öbür ninjalar rakibe karışmasın (ölçümü bozuyordu)
func _yalniz(pl, e) -> void:
	for n in main.find_children("*", "CharacterBody3D", true, false):
		if n != pl and n != e and n.has_method("take_hit") and not n.is_queued_for_deletion():
			print("TE uzaklaştırıldı ", n)
			n.queue_free()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.get_environment("ESKI") != "":
		load("res://scripts/combat/temel_bm.gd").tempo = false
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.35, 0.2, 0.1), "face": 0}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	Hud.visible = false
	var K = load("res://scripts/combat/keyed_combos.gd")
	var T = load("res://scripts/combat/tai_styles.gd")
	T._load()
	var top := {}
	var ids: Array = T._d.keys() + ["style_temel", "style_uchiha", "style_yilan", "style_kapi"]
	for id in ids:
		var sp: float = K.speed(id)
		for s in K.steps(id):
			var tm: String = T.temel(id) if T.temel(id) != "" else id
			var a: Array = top.get_or_add(tm, [0, 0.0, 0.0, 0.0, 9.0])
			a[0] += 1
			a[1] += float(s["hit"]) / sp
			a[2] += float(s.get("chain", s["len"])) / sp
			a[3] += float(s["len"]) / sp
			a[4] = minf(a[4], float(s["hit"]) / sp)
	for tm in top:
		var a: Array = top[tm]
		print("TE tarz %s: vuruş %.3f (en az %.3f), sıradaki vuruş %.3f, boy %.3f" % [tm, a[1] / a[0], a[4], a[2] / a[0], a[3] / a[0]])
	var sl := []
	for id in K.TABLE:
		var sp: float = K.speed(id)
		var st: Array = K.steps(id)
		if st.is_empty(): continue
		var h := 0.0
		var c := 0.0
		for s in st:
			h += float(s["hit"]) / sp
			c += float(s.get("chain", s["len"])) / sp
		sl.append([c / st.size(), h / st.size(), id])
	sl.sort()
	print("TE stil (sıradaki vuruş / vuruş): ", ", ".join(sl.filter(func(x): return String(x[2]).begins_with("style_")).map(func(x): return "%s %.2f/%.2f" % [String(x[2]).trim_prefix("style_"), x[0], x[1]])))
	sl = sl.filter(func(x): return not String(x[2]).begins_with("style_"))
	print("TE silah (sıradaki vuruş / vuruş): ", ", ".join(sl.map(func(x): return "%s %.2f/%.2f" % [x[2], x[0], x[1]])))
	var pl = Game.player
	Game.profile["level"] = 20
	if OS.get_environment("ESKI") != "":
		load("res://scripts/combat/temel_bm.gd")._cache.clear()
		load("res://scripts/combat/keyed_combos.gd")._tmp_c.clear()
		load("res://scripts/combat/tai_styles.gd")._steps.clear()
		load("res://scripts/combat/storm_moves.gd")._cache.clear()
	pl.max_chakra = 500.0
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var ar = Enemy.archetype("rogue", 0)
	ar.merge({"hp": 99999.0, "level": 20, "guard": 0.0, "sub": 0.0, "jutsu": [], "tools": false}, true)
	ar["respawn"] = false
	var e = Enemy.new()
	e.setup(ar)
	main.add_child(e)
	var C = pl.combat
	var g: Vector3 = pl.global_position
	e.global_position = g + pl.face_dir() * 1.5
	await _w(0.8)
	var et := OS.get_environment("ET")
	var kls := ProjectSettings.globalize_path("res://").path_join("../_tmp/tempo/film_%s" % et)
	var cam := Camera3D.new()
	cam.fov = 38.0
	main.add_child(cam)
	if et != "": DirAccess.make_dir_recursive_absolute(kls)
	var n := 0
	for tarz in (Array(OS.get_environment("LISTE").split(",")) if OS.get_environment("LISTE") != "" else ["temel", "juken", "akimichi", "kapi", "chidori", "uchiha", "yilan", "goken"] if et == "" else [OS.get_environment("TARZ") if OS.get_environment("TARZ") != "" else "temel"]):
		C.dbg_wid = "style_" + tarz
		if not load("res://scripts/combat/keyed_combos.gd").has(C.dbg_wid): continue
		C.action = ""
		C.combo_reset = 0.0
		C.branch = ""
		e.stun_meter = 0.0
		e.velocity = Vector3.ZERO
		e.state = "idle"
		pl.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z)
		pl.velocity = Vector3.ZERO
		e.global_position = pl.global_position + pl.face_dir() * 1.5
		C.lock_target = e
		var t0 := Game.now()
		var vur := []
		var yab := {}
		var ay := []
		var hp: float = e.hp
		var bas := 0.0
		var adim := 0
		var son := -1
		var k := 0
		var uz := 0.0
		var iz := -1.0
		while Game.now() - t0 < 5.0:
			if Hud.dialog_open(): Hud.close_dialog()
			e.attack_cd = 99.0
			e.ranged_cd = 99.0
			if String(e.state) in ["idle", "chase", "circle", "strafe", "guard", "patrol", "wander", "retreat"]:   # yerinde duran rakip
				e.state = "idle"
				e.velocity = Vector3(0, e.velocity.y, 0)
			bas -= get_process_delta_time()
			if bas <= 0.0:
				bas = 0.16
				C.attack()   # düzenli basan oyuncu
			var kim: int = C.step + 100 * C.bstep if C.action == "attack" else -1
			if kim != son and kim >= 0: adim += 1
			son = kim
			_yalniz(pl, e)
			var vuran = e.get_meta("heard")[0] if e.has_meta("heard") else null
			if e.hp < hp - 0.5 and vuran != pl:
				yab[str(vuran)] = int(yab.get(str(vuran), 0)) + 1
			elif e.hp < hp - 0.5:
				vur.append([Game.now() - t0, hp - e.hp])
				ay.append("%.2f a%d%s %.0f h%.1f %s" % [Game.now() - t0, C.step, C.branch, hp - e.hp, e.velocity.length(), e.state])
			hp = e.hp
			uz = maxf(uz, pl.global_position.distance_to(e.global_position))
			if OS.get_environment("LISTE") != "" and Game.now() - t0 < 2.6 and Game.now() - iz > 0.1:
				iz = Game.now()
				print("TE iz %s %.2f a%d%s t%.2f hit%s vurdu%s ara %.2f düşman %s v%.1f" % [tarz, Game.now() - t0, C.step, C.branch, C.t, str(C._combo(C.step).get("hit")).left(5), C.did_hit, pl.global_position.distance_to(e.global_position), e.state, pl.velocity.length()])
			k += 1
			if et != "" and k % 3 == 0:
				var on: Vector3 = (e.global_position - pl.global_position).normalized()
				var orta: Vector3 = (e.global_position + pl.global_position) * 0.5
				cam.global_position = orta + Vector3(on.z, 0, -on.x).normalized() * 4.2 + Vector3.UP * 1.4
				cam.look_at(orta + Vector3.UP * 0.9)
				cam.current = true
				await RenderingServer.frame_post_draw
				var im: Image = get_viewport().get_texture().get_image()
				im.resize(960, 540, Image.INTERPOLATE_BILINEAR)
				im.save_jpg(kls.path_join("k%04d.jpg" % n), 0.88)
				n += 1
			await get_tree().process_frame
		var ar2 := []
		for i in range(1, vur.size()): ar2.append(vur[i][0] - vur[i - 1][0])
		ar2.sort()
		var tz := 0.0
		for v in vur: tz += v[1]
		if not yab.is_empty(): print("TE YABANCI vuruş ", tarz, " ", yab)
		print("TE oyuncu %s: 5 sn'de %d adım, %d isabet, aralık ortanca %.2f, toplam hasar %.0f, en uzak %.1f m | %s" % [tarz, adim, vur.size(), ar2[ar2.size() / 2] if not ar2.is_empty() else -1.0, tz, uz, "; ".join(ay)])
		await _w(0.8)
	e.queue_free()
	await _w(0.2)
	ar = Enemy.archetype("rogue", 3)
	ar["respawn"] = false
	e = Enemy.new()
	e.setup(ar)
	main.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 1.6
	pl.hp = pl.max_hp
	if "dbg_wid" in pl.combat: pl.combat.dbg_wid = ""
	# düşmanın temposu: oyuncu durur, düşman vurur
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	e.global_position = pl.global_position + pl.face_dir() * 1.8
	e.target = pl
	var t1 := Game.now()
	var ph: float = pl.hp
	var dv := []
	while Game.now() - t1 < 12.0:
		_yalniz(pl, e)
		if pl.hp < ph - 1.0:
			dv.append([Game.now() - t1, ph - pl.hp])
		ph = pl.hp
		await get_tree().process_frame
	print("TE düşman 12 sn'de %d isabet: %s" % [dv.size(), str(dv.map(func(x): return "%.2f:%.0f" % [x[0], x[1]]))])
	print("TE film ", n)
	print("TE BITTI")
	get_tree().quit()
