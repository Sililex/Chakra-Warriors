extends Node
## Sōen (iki kuyruklu mod): görünüş, gerilme, makas vuruşu, mavi ateş, su; oyuncu + düşman. KISIM=gor|mek, CINS=m|f, TEST_ALANI=1
var main: Node
var cc: Camera3D
var pl
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _tus(a: String, b: bool) -> void:
	var e := InputEventAction.new()
	e.action = a
	e.pressed = b
	Input.parse_input_event(e)
var _k := []
func _process(_d: float) -> void:
	if cc != null and _k.size() == 4 and pl != null:
		var f: Vector3 = pl.face_dir().rotated(Vector3.UP, deg_to_rad(_k[0]))
		cc.global_position = pl.global_position + f * _k[1] + Vector3.UP * _k[2]
		cc.look_at(pl.global_position + Vector3.UP * _k[3])
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	var g0 := OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m"
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": g0, "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1" if g0 == "m" else "f1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "eyes": Color(0.3, 0.2, 0.1), "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	pl.max_chakra = 900.0
	pl.chakra = 900.0
	var BID := OS.get_environment("BID") if OS.get_environment("BID") != "" else "matatabi"
	Game.profile["jinchuriki"] = BID
	var BM = LazyFx.g("BijuModes")
	var t0 := Time.get_ticks_usec()
	BM.start(1)
	print("SO acilis %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	await _w(3.0)
	var S = LazyFx.g("Soen")
	var g = S.bul(pl)
	print("SO kuruldu=%s dip=%s yarik=%s" % [g != null, g.dip if g else null, (S._isli.values() if BID == "matatabi" else []).map(func(q): return [q[1].surface_get_array_len(0) if q[1] else 0, q[2].surface_get_array_len(0) if q[2] else 0])])
	if OS.get_environment("KISIM") == "fps":
		var vp := get_viewport().get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(vp, true)
		_k = [22.0, 3.6, 1.3, 1.0]
		for tur in ["acik", "kapali", "acik2", "kapali2"]:
			if tur.begins_with("kapali"): BM.stop()
			elif tur == "acik2": BM.start(1)
			await _w(2.0)
			var gt := 0.0
			var ct := 0.0
			var n := 0
			var t1 := Time.get_ticks_usec()
			while Time.get_ticks_usec() - t1 < 4000000:
				await get_tree().process_frame
				gt += RenderingServer.viewport_get_measured_render_time_gpu(vp)
				ct += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
				n += 1
			print("SO perf %s ekran karti=%.2f ms islemci=%.2f ms kare/sn=%.0f" % [tur, gt / n, ct / n, n / 4.0])
	elif OS.get_environment("KISIM") == "mek" and BID == "isobu":
		await _mek3(g, S, BM)
	elif OS.get_environment("KISIM") == "mek":
		await _mek(g, S, BM)
	else:
		await _gor(g, g0)
	print("SO BITTI")
	get_tree().quit()
func _gor(g, g0: String) -> void:
	g0 += "_" + String(Game.profile["jinchuriki"]).left(3)
	for q in [["on", 22.0, 3.6, 1.3, 1.0], ["arka", 200.0, 3.6, 1.5, 1.0], ["yuz", 14.0, 1.35, 1.6, 1.5], ["gogus", 20.0, 1.9, 1.3, 1.1]]:
		_k = q.slice(1)
		await _w(0.3)
		await main.shot("so_%s_%s" % [g0, q[0]])
	if OS.get_environment("KISA") != "": return
	_k = [75.0, 5.0, 1.3, 1.0]
	_tus("forward", true)
	await _w(1.6)
	await main.shot("so_%s_kos" % g0)
	_tus("forward", false)
	await _w(1.0)
	_k = [38.0, 6.0, 1.7, 0.8]
	_tus("attack", true)
	await _w(1.5)
	await main.shot("so_%s_ger" % g0)
	_tus("attack", false)
	for i in 60:
		if g.evre == 3: break
		await get_tree().process_frame
	await main.shot("so_%s_vur" % g0)
	await _w(0.9)
	await main.shot("so_%s_ates" % g0)
	main.world.env.time_of_day = 0.95
	print("SO goz ", pl.model.eye_mat.get_shader_parameter("eye_c_r"), " ", pl.model.sclera_mat.get_shader_parameter("eye_c_r") if pl.model.sclera_mat else "-")
	for q in [["gece_on", 22.0, 3.6, 1.3, 1.0], ["gece_yuz", 14.0, 1.35, 1.6, 1.5]]:
		_k = q.slice(1)
		await _w(1.2)
		await main.shot("so_%s_%s" % [g0, q[0]])
func _mek(g, S, BM) -> void:
	var A = S.MaviAtes
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["respawn"] = false
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 1.6
	e.max_hp = 1e6
	e.hp = 1e6
	e.set_physics_process(false)
	e.set_process(false)
	await _w(0.3)
	if OS.get_environment("KISA") == "taze":
		for k in 6:
			e.queue_free()
			await _w(0.2)
			e = Enemy.new()
			var a2 = Enemy.archetype("rogue", 0)
			a2["respawn"] = false
			e.setup(a2)
			main.actors.add_child(e)
			e.global_position = pl.global_position + pl.face_dir() * 1.6
			e.max_hp = 1e6
			e.hp = 1e6
			if k % 2 == 0:
				e.set_physics_process(false)
				e.set_process(false)
			await _w(0.3)
			var hh: float = e.hp
			var ka: float = Combat.absorb(e, 0.0)
			_tus("attack", true)
			await _w(0.5)
			var on := "e%d eylem=%s basili=%.2f yerde=%s chakra=%.0f dusman=%s ates=%d" % [g.evre, pl.combat.action, g._basili, pl.grounded, pl.chakra, Combat.hostile(pl, e), A.hepsi.size()]
			_tus("attack", false)
			var iz := [on]
			for q in 12:
				await _w(0.05)
				if q % 2 == 0: iz.append("e%d %s%s %.0f/%.1f aci=%.0f" % [g.evre, e.state, "(blok)" if e.guarding else "", hh - e.hp, e.global_position.distance_to(pl.global_position), rad_to_deg((-pl.model.global_basis.z).angle_to((e.global_position - pl.global_position) * Vector3(1, 0, 1)))])
			print("SO taze %d donuk=%s melee=%.1f hasar=%.1f %s" % [k, k % 2 == 0, LazyFx.g("Stats").melee_mult(Game.profile), g.hasar, iz])
			await _w(0.9)
		return
	for sure in ([1.5, 0.45, 0.45, 0.45, 0.45] if OS.get_environment("KISA") != "" else [0.45, 1.5]):
		var ck: float = pl.chakra
		var h0: float = e.hp
		e.global_position = pl.global_position + pl.face_dir() * 1.6
		_tus("attack", true)
		await _w(sure)
		var gg: float = g.guc
		_tus("attack", false)
		await _w(0.5)
		print("SO vurus guc=%.2f hasar=%.0f chakra=%.0f ates=%d yanik=%s" % [gg, h0 - e.hp, ck - pl.chakra, A.hepsi.size(), e.has_status("burn")])
		await _w(1.3)
	if OS.get_environment("KISA") != "": return
	print("SO toplandi evre=%d eylem='%s'" % [g.evre, pl.combat.action])
	e.queue_free()
	if A.hepsi.size() > 0:
		var d = A.hepsi[-1]
		var hp0: float = pl.hp
		pl.global_position = d.global_position + d.yerler[8] + Vector3.UP * 0.05
		await _w(1.6)
		print("SO kendi atesine basinca can %.1f -> %.1f yaniyor=%s yakit=%.0f/%.0f" % [hp0, pl.hp, pl.has_status("burn"), d.yakit, d.ilk])
		WorldDamage.impact(d.global_position, 1.0, {"dmg": 10.0, "element": "fuuton"})
		print("SO ruzgar harla=%.1f" % d.harla)
		var n0: int = A.hepsi.size()
		WorldDamage.impact(d.global_position, 1.0, {"dmg": 10.0, "element": "suiton"})
		print("SO su: ates %d -> %d" % [n0, A.hepsi.size()])
	pl.apply_status("wet", 3.0)
	await _w(0.8)
	print("SO islak catlak=%.2f melee=%.2f" % [g.catlak, Buffs.mod("melee")])
	_k = [25.0, 4.2, 1.3, 1.0]
	await _w(0.1)
	await main.shot("so_islak")
	await _w(5.5)
	print("SO kuru catlak=%.2f melee=%.2f" % [g.catlak, Buffs.mod("melee")])
	pl.max_hp = 1e6
	pl.hp = 1e6
	e = Enemy.new()
	e.setup(Enemy.archetype("jinchuriki", 0))
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 2.2
	e.target = pl
	await _w(0.5)
	BM.npc_start(e, "matatabi")
	await _w(0.3)
	var ge = S.bul(e)
	var ev := {}
	var h1: float = pl.hp
	var cek := false
	var ates := 0
	for i in 200:
		await _w(0.05)
		if not is_instance_valid(e) or ge == null or not is_instance_valid(ge): break
		ates = maxi(ates, A.hepsi.size())
		ev[ge.evre] = int(ev.get(ge.evre, 0)) + 1
		if ge.evre == 3 and not cek:
			cek = true
			_k = []
			cc.global_position = e.global_position + (pl.global_position - e.global_position).normalized().cross(Vector3.UP) * 5.0 + Vector3.UP * 1.6
			cc.look_at(e.global_position + Vector3.UP * 0.9)
			await main.shot("so_dusman")
	print("SO dusman kuruldu=%s evreler=%s can kaybi=%.0f ates=%d" % [ge != null, ev, h1 - pl.hp, ates])
	if is_instance_valid(e): e.queue_free()
	BM.stop()
	await _w(0.4)
	print("SO kapandi kalan=%s eylem='%s'" % [S.bul(pl) != null, pl.combat.action])

func _dus(d: float, donuk: bool):
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["respawn"] = false
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * d
	e.max_hp = 1e6
	e.hp = 1e6
	e.set_physics_process(not donuk)
	e.set_process(not donuk)
	return e
func _mek3(g, S, BM) -> void:
	var A = LazyFx.g("Sangoko").Mercan
	var on = _dus(1.8, true)
	var ar = _dus(-1.8, true)
	await _w(0.3)
	for sure in [0.5, 1.5]:
		var ck: float = pl.chakra
		var h0: float = on.hp
		var h1: float = ar.hp
		_tus("attack", true)
		await _w(sure)
		var hp: float = pl.hp
		var c1: float = pl.chakra
		var e0: int = g.evre
		if sure > 1.0:
			pl.take_hit({"dmg": 40.0, "kind": "heavy", "melee": true, "attacker": on, "knock": 8.0})
			print("SO kabuk evre=%d can kaybi=%.1f chakra bedeli=%.1f eylem=%s" % [e0, hp - pl.hp, c1 - pl.chakra, pl.combat.action])
		_tus("attack", false)
		await _w(0.5)
		print("SO bicme guc=%.2f on=%.0f arka=%.0f chakra=%.0f mercan=%d islak=%s" % [g.guc, h0 - on.hp, h1 - ar.hp, ck - pl.chakra, A.hepsi.size(), on.has_status("wet")])
		await _w(1.2)
	if A.hepsi.size() > 0:
		var d = A.hepsi[-1]
		var hp0: float = pl.hp
		pl.global_position = d.global_position + d.yerler[4] + Vector3.UP * 0.05
		var h2: float = on.hp
		var sar := false
		for i in 30:
			on.global_position = d.global_position + d.yerler[9]
			await _w(0.1)
			sar = sar or on.has_status("stun")
		print("SO mercan: rakip hasar=%.1f sardi=%s sahibi=%.1f can=%.0f/%.0f" % [h2 - on.hp, sar, hp0 - pl.hp, d.can if is_instance_valid(d) else 0.0, d.ilk if is_instance_valid(d) else 0.0])
		var n0: int = A.hepsi.size()
		WorldDamage.impact(pl.global_position, 3.0, {"dmg": 500.0, "element": "doton", "saplanir": true})
		print("SO darbe: mercan %d -> %d" % [n0, A.hepsi.size()])
	_tus("attack", true)
	await _w(0.8)
	var hp3: float = pl.hp
	pl.take_hit({"dmg": 20.0, "kind": "light", "element": "raiton", "attacker": on, "knock": 1.0})
	print("SO simsek: can kaybi=%.1f catlak=%.2f evre=%d melee=%.2f" % [hp3 - pl.hp, g.catlak, g.evre, Buffs.mod("melee")])
	_tus("attack", false)
	_k = [25.0, 4.2, 1.3, 1.0]
	await _w(0.2)
	await main.shot("so_catlak")
	on.queue_free()
	ar.queue_free()
	await _w(4.0)
	print("SO toparlandi catlak=%.2f melee=%.2f" % [g.catlak, Buffs.mod("melee")])
	pl.max_hp = 1e6
	pl.hp = 1e6
	var e = Enemy.new()
	e.setup(Enemy.archetype("jinchuriki", 0))
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 2.2
	e.target = pl
	await _w(0.5)
	BM.npc_start(e, "isobu")
	await _w(0.3)
	var ge = S.bul(e)
	var ev := {}
	var h9: float = pl.hp
	var cek := false
	var tuttu := ""
	var nm := 0
	for i in 190:
		await _w(0.05)
		if not is_instance_valid(e) or ge == null or not is_instance_valid(ge): break
		ev[ge.evre] = int(ev.get(ge.evre, 0)) + 1
		nm = maxi(nm, A.hepsi.size())
		if ge.evre == 1 and ge.et > 0.35 and tuttu == "":
			var a0: float = e.hp
			e.take_hit({"dmg": 30.0, "kind": "heavy", "melee": true, "attacker": pl})
			tuttu = "%.1f" % (a0 - e.hp)
		if ge.evre == 3 and not cek:
			cek = true
			_k = []
			cc.global_position = e.global_position + (pl.global_position - e.global_position).normalized().cross(Vector3.UP) * 6.0 + Vector3.UP * 2.0
			cc.look_at(e.global_position + Vector3.UP * 0.9)
			await main.shot("so_dusman3")
	print("SO dusman kuruldu=%s evreler=%s can kaybi=%.0f kabukta yedigi=%s mercan=%d" % [ge != null, ev, h9 - pl.hp, tuttu, nm])
	if is_instance_valid(e): e.queue_free()
	BM.stop()
	await _w(0.4)
	print("SO kapandi kalan=%s meta=%s eylem='%s'" % [S.bul(pl) != null, pl.has_meta("sangoko"), pl.combat.action])
