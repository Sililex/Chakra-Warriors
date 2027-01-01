extends Node
## 2026-12-26: kaçakken köy yıkım çubuğu, dostça düelloda ölüm, köylerin akademisi, dostun idmanla gelişmesi
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("DORT %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/dort_yik/%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/dort_yik"))
	await get_tree().process_frame
	var kis := OS.get_environment("KISIM")
	var koy := "kumo" if kis == "x" else "konoha" if kis in ["konoha", "say_konoha", "perf", "kayit", "kur_konoha"] else "kusa"
	if kis.begins_with("kur_"): koy = kis.substr(4)
	var hedef := koy
	if not Progress.HOME_VILLAGES.has(koy): koy = "konoha"
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "tenro" if koy == "kusa" else "none", "ironman": koy == "kusa", "element": "katon", "village": koy, "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(1.0)
	Hud.close_dialog()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.45
	var pl = Game.player
	print("DORT HAZIR %s ironman %s hikaye %s: %s" % [Progress.home(), Game.profile.get("ironman"), Progress.story(), Progress.objective_text()])
	if kis == "kusa":
		_koyler(pl)
		await _duello(pl)
		_idman()
	if kis == "tur":
		pl.set_physics_process(false)
		for v in ["suna", "kiri"]:
			pl.global_position = LazyFx.g("VillageFall").center(v) + Vector3(0, 60, 0)
			for i in 200:
				await _w(0.3)
				if LazyFx.g("VillageRuin")._root_of(v) != null: break
			await _w(1.0)
			print("DORT ==== " + v)
			_say(v)
	elif kis == "kayit": await _kayit(pl)
	elif kis.begins_with("kur"): await _kurma(hedef, pl)
	elif kis == "tara": await _tara(pl)
	elif kis.begins_with("say"): _say(koy)
	elif kis == "perf": await _perf(koy, pl)
	else: await _yik(koy, pl)
	print("DORT BITTI")
	get_tree().quit()
func _koyler(pl) -> void:
	for v in Game.world_info["villages"]:
		var c := Vector2(v["x"], v["y"])
		var s := {}
		for it in Interact.items:
			var k: String = String(it.get("alias", it.get("kind", "")))
			if it.get("interior", false) or Game.to_map(it["pos"]).distance_to(c) > float(v["r"]) * 1.6:
				continue
			for ad in ["academy", "training", "trainer", "mission_board", "hospital"]:
				if String(it.get("kind", "")) == ad or String(it.get("alias", "")) == ad or String(it.get("room", "")) == ad:
					s[ad] = int(s.get(ad, 0)) + 1
		var basla: bool = Progress.HOME_VILLAGES.has(v["id"])
		if basla or not s.is_empty():
			print("DORT %s koy %s baslangic %s %s" % ["GECTI" if not basla or (s.has("academy") and s.has("training")) else "KALDI", v["id"], basla, s])
	print("DORT oyuncunun akademiye uzakligi %d m" % int(pl.global_position.distance_to(Exams.find_point(["academy"]))))
func _duello(pl) -> void:
	var a := Enemy.archetype("rogue", 0)
	a["respawn"] = false
	for tur in 3:
		pl.hp = pl.max_hp
		pl.remove_meta("bout_t")
		var e := Enemy.new()
		e.setup(a.duplicate(true))
		add_child(e)
		e.global_position = pl.global_position + Vector3(14, 0.5, 0)
		e.set_meta("faction", "duel")
		e.target = pl
		if tur != 2:
			ClanTrait.duello(e)
		await _w(0.3)
		if tur == 0:
			pl.take_hit({"dmg": 99999.0, "attacker": e, "kind": "heavy", "sure": true})
		elif tur == 1:
			pl.take_hit({"dmg": 99999.0, "kind": "heavy", "sure": true})   # sahibi yazılmamış teknik
		else:
			e.remove_meta("faction")
			pl.remove_meta("bout_t")
			pl.take_hit({"dmg": 99999.0, "attacker": e, "kind": "heavy", "sure": true})   # gerçek düşman yine öldürür
		var hp: float = pl.hp
		_ok(["duello_rakip", "duello_sahipsiz", "gercek_dusman_oldurur"][tur], hp >= 1.0 if tur < 2 else hp < 1.0 or is_instance_valid(DeathScene.cur), "can %.1f / %.1f" % [hp, pl.max_hp])
		if is_instance_valid(e): e.queue_free()
		if tur < 2: await _w(0.3)
	# sahte ölümü geri al: Ironman kaydı silinmeden
	if is_instance_valid(DeathScene.cur): DeathScene.cur.queue_free()
	pl.remove_meta("dying")
	pl.hp = pl.max_hp
	pl.input_locked = 0.0
	get_tree().paused = false
func _idman() -> void:
	var F = LazyFx.g("Friends")
	var id: String = F.add_person("Deneme Dost", {"gender": "m"}, 1, "patrol", Progress.home(), Game.player.global_position, "")
	var top := 0
	for i in 30: top += int(F.arch(F.all()[id])["level"])
	for i in 5: F.idman_gelis(id, 0.6)
	var top2 := 0
	for i in 30: top2 += int(F.arch(F.all()[id])["level"])
	_ok("dost_gelisti", top2 > top + 60, "ortalama Guc %.1f -> %.1f" % [top / 30.0, top2 / 30.0])
func _yik(vid: String, pl) -> void:
	var VF = LazyFx.g("VillageFall")
	var VB = load("res://scripts/world/village_blast.gd")
	var root = LazyFx.g("VillageRuin")._root_of(vid)
	var once: bool = OS.get_environment("KISIM").begins_with("kage")   # Kage önce ölür, evler sonra yıkılır
	var c: Vector3 = VF.center(vid)
	pl.set_physics_process(false)
	Orgs.flags()["rogue"] = true
	Orgs.flags()["rogue_from"] = vid
	if once:
		var k0 = Orgs.yikim_kage(vid)
		await _w(1.0)
		await _oldur(k0, pl)
		await _w(1.5)
		_ok("birinci_yol_kage_tek_basina_yetmez", not VF.down(vid) and VF.siege(vid), "Kage oldu %s" % k0.is_dead())
	var yerler: Array = VB._binalar(root).keys()
	yerler.sort_custom(func(x, y): return Vector3(x).distance_to(c) < Vector3(y).distance_to(c))
	var hedef: int = VF.yikim_hedef(yerler.size())
	var en := 0
	var t0 := Time.get_ticks_msec()
	for y in yerler:
		pl.hp = pl.max_hp
		pl.global_position = Vector3(y) + Vector3(0, 45, 38)
		if VF.down(vid) or VF.yikim_tamam(vid): break
		WorldDamage.impact(Vector3(y) + Vector3.UP * 2.0, 24.0, {"dmg": 300.0, "kind": "heavy", "attacker": pl})
		await _w(0.04)
		while VB._q.size() > 15: await _w(0.05)
		en = maxi(en, int(VF.yikim_cubugu().get("yuzde", 0)))
	for i in 20:
		if VF.down(vid) or VF.yikim_tamam(vid): break
		await _w(0.3)
	print("DORT yikim %.0f sn, en yuksek %%%d, ev %d hedef %d, savunan %d, FPS %d" % [(Time.get_ticks_msec() - t0) / 1000.0, en, yerler.size(), hedef, (Orgs._raid.get("nodes", []) as Array).size(), Engine.get_frames_per_second()])
	if once:
		_ok("kage_olmusse_yuzde75te_duser", VF.down(vid))
	else:
		_ok("yuzde75te_kage_yasarken_dusmez", not VF.down(vid) and VF.yikim_tamam(vid), str(VF.yikim_cubugu()))
		# test boyunca mahalleden mahalleye ışınlandım: Kage'yi yerimde dururken yeniden çağırt
		if VF._yik.has("kg") and VF._yik["kg"].get_ref() != null: VF._yik["kg"].get_ref().free()
		pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z) + 1.0
		Orgs._spawned = Orgs._spawned.filter(func(n): return is_instance_valid(n))
		VF._yikim_doldu(vid)
		await _w(0.6)
		await _cek("yol2_kage_" + vid)
		var kg = VF._yik["kg"].get_ref() if VF._yik.has("kg") else null
		_ok("kage_geldi", kg != null and not kg.is_dead(), "%s, %d m" % [kg.display_name if kg != null else "-", int(kg.global_position.distance_to(pl.global_position)) if kg != null else -1])
		if kg != null:
			await _oldur(kg, pl)
			for i in 10:
				if VF.down(vid): break
				await _w(0.3)
		_ok("kage_yenilince_koy_yok_oldu", VF.down(vid))
	t0 = Time.get_ticks_msec()
	while not VB._tq.is_empty() and Time.get_ticks_msec() - t0 < 40000: await _w(0.3)
	var s1: Vector2i = VB.sayim(root)
	_ok("kalanlar_coktu", s1.x >= s1.y - 3, "%s, %.1f sn, FPS %d" % [s1, (Time.get_ticks_msec() - t0) / 1000.0, Engine.get_frames_per_second()])
	await _w(1.0)
	await _cek("yol2_son_" + vid)


func _oldur(e, pl) -> void:
	for i in 40:
		if not is_instance_valid(e) or e.is_dead(): return
		e.hp = minf(e.hp, 2.0)
		e.take_hit({"dmg": 500.0, "attacker": pl, "kind": "heavy", "sure": true, "melee": true, "dir": Vector3.FORWARD})
		await _w(0.15)
	print("DORT Kage hala ayakta, can %.0f" % e.hp)


func _say(vid: String) -> void:
	var VB = load("res://scripts/world/village_blast.gd")
	var root = LazyFx.g("VillageRuin")._root_of(vid)
	var m := {}
	for h in VB._index(root)["cs"].values():
		for it in h:
			var cs = it[0].get_ref()
			if cs == null: continue
			var yp: Array = cs.get_meta("yapi", [])
			var k = VB._anahtar(yp)
			if k == null: continue
			var f: Array = it[1]
			if not m.has(k): m[k] = [1e9, -1e9, 0.0, 0.0, String(yp[0]) if yp.size() > 0 else "-"]
			var u: Array = m[k]
			u[0] = minf(u[0], f[9]); u[1] = maxf(u[1], float(f[9]) + float(f[8])); u[2] = maxf(u[2], float(f[4]) * float(f[5]) * 4.0); u[3] = maxf(u[3], f[7])
	for hs in [[2.6, 8.0], [4.0, 20.0], [4.5, 36.0], [6.0, 60.0]]:
		var al: Array = []
		for k in m:
			var u: Array = m[k]
			if u[1] - u[0] >= hs[0] and u[2] >= hs[1]: al.append(float(u[2]))
		al.sort(); al.reverse()
		var t := 0.0
		for a in al: t += a
		var y := 0.0
		var n := 0
		for a in al:
			y += a; n += 1
			if y > t * 0.5: break
		print("DORT boy>=%.1f taban>=%.0f: %d bina, alanin yarisi en buyuk %d binada" % [hs[0], hs[1], al.size(), n])
	var xz := {}
	for k in m: xz[Vector2i(k.x, k.z)] = true
	print("DORT ev %d, ayri yer (x,z) %d" % [m.size(), xz.size()])
	var ad := {}
	for k in m:
		var u: Array = m[k]
		if not ad.has(u[4]): ad[u[4]] = [0, u[1] - u[0], u[2]]
		ad[u[4]][0] += 1
	var ks: Array = ad.keys()
	ks.sort_custom(func(a, b): return ad[a][0] > ad[b][0])
	for k in ks.slice(0, 45): print("DORT tur %s adet %d boy %.1f taban %.0f" % [k, ad[k][0], ad[k][1], ad[k][2]])

func _tara(pl) -> void:
	var VF = LazyFx.g("VillageFall")
	var VB = load("res://scripts/world/village_blast.gd")
	Orgs.flags()["rogue"] = true
	for vid in ["suna", "kiri", "kumo", "iwa", "ame", "oto", "taki", "yu", "shimo", "tani", "nami", "uzushio", "tetsu"]:
		var c: Vector3 = VF.center(vid)
		pl.global_position = c + Vector3(0, 60, 0)
		pl.set_physics_process(false)
		var t0 := Time.get_ticks_msec()
		var root = null
		while root == null and Time.get_ticks_msec() - t0 < 26000:
			await _w(0.3)
			root = LazyFx.g("VillageRuin")._root_of(vid)
		if root == null:
			print("DORT KALDI %s yuklenmedi" % vid)
			continue
		await _w(1.0)
		var hep: Dictionary = VB._binalar(root)
		var n := 0
		var ks: Array = hep.keys()
		ks.sort_custom(func(a, b): return Vector3(a).distance_to(c) < Vector3(b).distance_to(c))
		for k in ks.slice(0, 4):
			WorldDamage.impact(Vector3(k) + Vector3.UP * 2.0, 10.0, {"dmg": 300.0, "kind": "heavy", "attacker": pl})
			await _w(0.25)
		await _w(0.8)
		_ok("cubuk_" + vid, not VF.yikim_cubugu().is_empty(), "%d ev, hedef %d, cubuk %s, %.1f sn" % [hep.size(), VF.yikim_hedef(hep.size()), VF.yikim_cubugu(), (Time.get_ticks_msec() - t0) / 1000.0])

func _o(ad: String, sn := 1.5) -> void:
	var f0 := Engine.get_process_frames()
	var t0 := Time.get_ticks_msec()
	await _w(sn)
	var dt := (Time.get_ticks_msec() - t0) / 1000.0
	print("DORT PERF %-22s FPS %.1f  islem %.0f ms  fizik %.0f ms  cizim %d  ucgen %.1fM  dugum %d  bellek %d MB  gpu %d MB" % [ad, (Engine.get_process_frames() - f0) / dt, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6,
		Performance.get_monitor(Performance.OBJECT_NODE_COUNT), OS.get_static_memory_usage() / 1048576, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
func _perf(vid: String, pl) -> void:
	var VF = LazyFx.g("VillageFall")
	var VB = load("res://scripts/world/village_blast.gd")
	var root = LazyFx.g("VillageRuin")._root_of(vid)
	pl.set_physics_process(false)
	var c: Vector3 = VF.center(vid)
	pl.global_position = c + Vector3(0, 50, 60)
	Orgs.flags()["rogue"] = true
	await _w(3.0)
	await _o("once")
	var ks: Array = VB._binalar(root).keys()
	ks.sort_custom(func(a, b): return Vector3(a).distance_to(c) < Vector3(b).distance_to(c))
	for k in ks:
		if VB._down.size() >= 60: break
		WorldDamage.impact(Vector3(k) + Vector3.UP * 2.0, 22.0, {"dmg": 300.0, "kind": "heavy", "attacker": pl})
		await _w(0.1)
	await _w(2.0)
	await _cek("perf_0")
	# birinci yol: Kage + klanlar bitti
	var t0 := Time.get_ticks_usec()
	VF.destroy(vid)
	print("DORT PERF destroy cagrisi %d ms, sirada %d" % [(Time.get_ticks_usec() - t0) / 1000, VB._tq.size()])
	t0 = Time.get_ticks_usec()
	var no := 1
	while not VB._tq.is_empty() and Time.get_ticks_usec() - t0 < 100000000:
		await _o("cokuyor, yikik %d" % VB._down.size(), 4.0)
		if no < 3:
			await _cek("perf_%d" % no)
			no += 1
	print("DORT PERF cokus suresi %.1f sn" % ((Time.get_ticks_usec() - t0) / 1e6))
	await _w(3.0)
	await _o("bitti")
	await _cek("perf_3")
	var s: Vector2i = VB.sayim(root)
	_ok("hepsi_yikik", s.x >= s.y - 5 and VF.down(vid), str(s))
	await _w(6.0)
	_ok("yikik_kaldi", VB.sayim(root).x >= s.x and VB.tam_mi(vid, root), str(VB.sayim(root)))

func _kayit(pl) -> void:   # yıkık köylü kayıt yüklenmiş gibi: yıkım bilgisi var, evler ayakta
	var VF = LazyFx.g("VillageFall")
	var VB = load("res://scripts/world/village_blast.gd")
	pl.set_physics_process(false)
	pl.global_position = VF.center("konoha") + Vector3(0, 50, 60)
	Orgs.flags()["rogue"] = true
	await _w(2.0)
	VF.destroy("konoha", "Deneme Kişi")
	var t0 := Time.get_ticks_msec()
	await _w(1.5)
	while not VB._tq.is_empty() and Time.get_ticks_msec() - t0 < 90000:
		await _o("yikinti kuruluyor %d" % VB._down.size(), 4.0)
	_ok("kayitli_yikik_koy", VB.sayim(VB.tam["konoha"].get_ref()).x > 2800, "%.0f sn" % ((Time.get_ticks_msec() - t0) / 1000.0))
	await _w(3.0)
	await _o("kayitli yikik koy")
	await _cek("kayit_son")
	VF.D()["konoha"]["down"] = false   # başka kayıt: yıkıntı kalkar mı
	WorldAssault.D()["ruins"].clear()
	await _w(4.0)
	_ok("baska_kayitta_koy_ayakta", VB._down.is_empty(), str(VB._down.size()))

func _kurma(vid: String, pl) -> void:
	var VF = LazyFx.g("VillageFall")
	var VB = load("res://scripts/world/village_blast.gd")
	var c: Vector3 = VF.center(vid)
	pl.set_physics_process(false)
	pl.global_position = c + Vector3(0, 45, 60)
	for q in 100:
		if LazyFx.g("VillageRuin")._root_of(vid) != null: break
		await _w(0.3)
	await _w(3.0)
	await _o("once " + vid)
	Orgs.flags()["rogue"] = true
	Orgs.flags()["rogue_from"] = vid
	var k0 = Orgs.yikim_kage(vid)
	await _w(1.0)
	await _oldur(k0, pl)
	await _w(1.0)
	print("DORT Kage oldu, dava %s" % Orgs.feud_on(vid))
	VF.destroy(vid)
	for g in VB._tq: g["hazir"] = true   # testte çöküşü beklemeden
	var t0 := Time.get_ticks_msec()
	while not VB._tq.is_empty() and Time.get_ticks_msec() - t0 < 150000: await _w(0.3)
	var n0: int = VB._down.size()
	await _o("yikik %d" % n0)
	Game.profile["ryo"] = 2000000
	VF.rebuild(vid)
	await _w(1.0)
	_ok("dava_yok_kacak_degil", not Orgs.feud_on(vid) and not Orgs.is_rogue() and Orgs._raid.is_empty() and not Orgs.blood_on(vid))
	# 450 sn'lik işi 45 sn'de oynat
	var z: Dictionary = VB._bolge(vid)
	var enk := 999.0
	var once: int = VB._down.size()
	var cik := 0
	var i := 0
	while not VB._bolge(vid).is_empty() and i < 60:
		z["t"] = float(z["t"]) - 9.0
		VF.rec(vid)["done_at"] = float(VF.rec(vid)["done_at"]) - 9.0
		var f0 := Engine.get_process_frames()
		var ti := Time.get_ticks_msec()
		await _w(1.0)
		var fps := (Engine.get_process_frames() - f0) * 1000.0 / (Time.get_ticks_msec() - ti)
		enk = minf(enk, fps)
		if VB._down.size() > once: cik += 1
		once = VB._down.size()
		if i % 6 == 0: print("DORT kuruluyor: yaricap %d m, yikik %d, iskele %d, FPS %.0f, alarm %s" % [int(WorldAssault.ruin_r(z)), VB._down.size(), VB.SAN.ek.size(), fps, Orgs.blood_on(vid)])
		if i in [20, 38, 45]:
			await _cek("kur_%s_%d" % [vid, i])
		i += 1
	for q in 30:
		if VB._down.is_empty(): break
		await _w(0.5)
	_ok("koy_tamam", VB._down.is_empty() and VB.tam.is_empty(), "yikik kalan %d (basta %d), en dusuk FPS %.0f" % [VB._down.size(), n0, enk])
	var kapali := 0
	for h in VB._index(LazyFx.g("VillageRuin")._root_of(vid))["cs"].values():
		for it in h:
			var cs = it[0].get_ref()
			if cs != null and cs.disabled: kapali += 1
	_ok("duvarlar_kati", kapali == 0, str(kapali))
	await _w(4.0)
	var dus := 0
	for e in get_tree().get_nodes_in_group("fighters"):
		if e is Enemy and not e.is_dead() and Combat.hostile(e, pl) and e.global_position.distance_to(c) < float(Game.village(vid)["r"]): dus += 1
	_ok("koyde_dusman_yok", dus == 0 and not Orgs.blood_on(vid) and Orgs._raid.is_empty(), "dusman %d" % dus)
	# yere in: yemin töreni kendiliğinden başlamalı
	pl.global_position = Vector3(c.x, Game.ground_height(c.x, c.z) + 1.0, c.z)
	pl.set_physics_process(true)
	for q in 24:
		await _w(0.5)
		if is_instance_valid(Ceremony.cur) or Kage.is_kage(): break
	_ok("yemin_toreni", is_instance_valid(Ceremony.cur) or Kage.is_kage(), "yerde %s, sakin %s, kayit %s" % [pl.grounded, Ceremony.calm(), VF.rec(vid)])
	await _w(2.0)
	await _cek("kur_%s_son" % vid)
