extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _process(_d: float) -> void:
	if hizli: Engine.time_scale = 4.0
var hizli := false
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(80.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.45
	Game.profile["age"] = 24
	Game.profile["level"] = 200
	pl.max_hp = 9000.0
	pl.hp = 9000.0
	Lang.apply("en")
	var B = TailedBeasts.BijuBag
	var C = LazyFx.g("Capture")
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	var c0: Vector3 = LazyFx.g("VillageFall").flag_pos("konoha")
	if OS.get_environment("PARCA") == "takim":
		# 1) takım arkadaşı küçük haritada: oyuncu 60 m uzaklaşır
		pl.respawn(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 1, 25))
		await _w(2.0)
		var ids: Array = Friends.all().keys().filter(func(k): return not Friends.all()[k].get("child", false) and String(Friends.all()[k].get("status", "")) == "")
		for id in ids.slice(0, 2): Friends.set_party(id, true)
		await _w(2.0)
		var yer: Array = Friends.takim_yerleri()
		Friends.inst().process_mode = Node.PROCESS_MODE_DISABLED
		for n in Friends.inst().members:
			if is_instance_valid(n["node"]):
				n["node"].process_mode = Node.PROCESS_MODE_DISABLED
				n["node"].set_physics_process(false)
				n["node"].global_position = pl.global_position + Vector3(260.0 if n == Friends.inst().members[0] else -240.0, 0, 200)
		await _w(0.3)
		print("KAN takim ", Friends.takim_yerleri().map(func(x): return [x[1], int(x[0].distance_to(pl.global_position))]))
		await _cek("takim_uzak")
		for id in ids.slice(0, 2): Friends.set_party(id, false)
	if OS.get_environment("PARCA") == "su":
		# 2) keyif gerçek akışta: suyun üstünde dur (oyunun kendi sayacı)
		TailedBeasts.make_jinchuriki("isobu", true)
		B.kayit("isobu")["trust"] = 30.0
		B.kayit("isobu")["keyif"] = 0.55
		B.kayit("isobu")["dilek_t"] = Aging.clock() + 99999.0
		var su := Vector3.INF
		for rr in range(200, 4000, 60):
			for a in 24:
				var q: Vector3 = c0 + Vector3(cos(a * TAU / 24.0), 0, sin(a * TAU / 24.0)) * rr
				if Game.islak(q.x, q.z):
					su = q
					break
			if su != Vector3.INF: break
		pl.respawn(Vector3(su.x, Game.ground_height(su.x, su.z) + 6.0, su.z))
		await _w(3.0)
		print("KAN suda ", pl.on_water, " yuzuyor ", pl.swimming, " keyif ", B.keyif("isobu"))
		for z in 6:
			for k in 5:
				hizli = true
				pl.chakra = pl.max_chakra
				await get_tree().create_timer(4.0).timeout
			print("KAN keyif %.2f guven %.2f bedel %.2f suda " % [B.keyif("isobu"), B.deger("isobu"), B.bedel("isobu")], pl.on_water or pl.swimming)
		hizli = false
		await _cek("keyif_su")
	if OS.get_environment("PARCA") == "yikim":
		# 3) Shukaku bina yıkımı gerçek yıkımla
		TailedBeasts.make_jinchuriki("shukaku", true)
		TailedBeasts.set_active("shukaku")
		B.kayit("shukaku")["dilek_t"] = Aging.clock() + 99999.0
		B.kayit("shukaku")["don"] = {}
		pl.respawn(c0 + Vector3(0, 1, 25))
		await _w(2.0)
		var g0: float = B.deger("shukaku")
		var VB = LazyFx.g("VillageBlast")
		for a in 10:
			WorldDamage._atk = pl
			VB.hit(c0 + Vector3(cos(a * 0.63), 0.1, sin(a * 0.63)) * 130.0, 25.0, WorldDamage)
			await _w(0.4)
		await _w(2.0)
		print("KAN yikim sonrasi guven ", g0, " > ", B.deger("shukaku"), " keyif ", B.keyif("shukaku"), " yikik ", VB._down.size())
	if OS.get_environment("PARCA") == "hapis":
		var M = LazyFx.g("Mastery")
		for u in ["taijutsu", "dayaniklilik"]: Game.profile["mastery"][u] = 90.0
		Orgs.flags()["rogue"] = true
		C.begin("konoha")
		await _w(0.5)
		C._to_prison()
		await _w(3.0)
		var n := 0
		while C.D().get("in", false) and n < 8:
			n += 1
			pl.hp = pl.max_hp
			C.escape_try()
			print("KAN zorla ", n, " birikim ", C.D().get("zb_parmaklik", 0), " bitkinlik ", C.D().get("fails", 0))
			await _w(0.3)
		await _w(3.0)
		print("KAN kacti ", not C.D().get("in", false), " oda '", Interiors.inst.inside, "' yerden %.1f" % (pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z)), " koyden ", int(pl.global_position.distance_to(c0)))
		await _cek("kacis_disari")
	if OS.get_environment("PARCA") == "suikast":
		var Z = LazyFx.g("KageZincir")
		print("KAN kage ", Z.kage_gucu("konoha"), " muhafiz ", Z.muhafiz("konoha").map(func(q): return int(q["level"])), " savunma ", int(Z.savunma("konoha")))
		var kk: Array = WorldPeople.all().values().filter(func(q): return String(q["village"]) == "kumo" and WorldPeople.alive(q) and int(q["rank"]) >= 2 and String(q.get("kage", "")) == "")
		var i := 0
		for o in [[0.8, 1.0], [0.93, 1.0], [1.1, 1.0], [1.3, 0.5], [1.3, 1.0]]:
			var w: Dictionary = kk[i % kk.size()]; i += 1
			w["level"] = int(Z.savunma("konoha") * o[0] / Z.PUSU)
			var k0: String = Kage.kage_name("konoha")
			var m0: Array = Z.muhafiz("konoha")
			var oran: float = Z.suikast_orani("konoha", w, o[1])
			Z._suikast_sonucu("konoha", "kumo", w, false, o[1])
			print("KAN guc ", w["level"], " can ", o[1], " oran %.2f" % oran, " suikastci sag ", WorldPeople.alive(w), " muhafiz oldu ", m0.any(func(q): return not WorldPeople.alive(q)), " kage degisti ", k0 != Kage.kage_name("konoha"))
		for v in Kage.GREAT: print("KAN ", v, " kage ", int(Z.kage_gucu(v)), " savunma ", int(Z.savunma(v)))
	if OS.get_environment("PARCA") == "akin":
		Kage.start_raid("kumo")
		await _w(3.0)
		print("KAN akinci ", Kage.raid["nodes"].map(func(q): return int(q.level)), " savunma ", int(LazyFx.g("KageZincir").savunma("konoha")))
		var it: int = LazyFx.g("WorldRelations").rel("konoha", "kumo")
		Kage.raid["t"] = 601.0
		Kage._raid_watch(0.1)
		await _w(0.5)
		await _cek("akin_son")
		print("KAN bitti ", Kage.raid.is_empty(), " iliski ", it, " > ", LazyFx.g("WorldRelations").rel("konoha", "kumo"))
		print("KAN gunluk ", Hud.get("log_lines") if Hud.get("log_lines") != null else "-")
	get_tree().quit()
