extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(62.0).timeout.connect(func(): get_tree().quit())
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
	var Z = LazyFx.g("KageZincir")
	var F = LazyFx.g("Friends")
	var WR = LazyFx.g("WorldRelations")
	pl.respawn(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 1, 25))
	await _w(3.0)
	var kk: Array = WorldPeople.all().values().filter(func(p): return String(p["village"]) == "kumo" and WorldPeople.alive(p) and int(p["rank"]) >= 2 and String(p.get("kage", "")) == "")
	for tur in 1:
		kk[tur]["level"] = 320
		if tur == 0:
			pass
			print("KAN zayif oyuncu cagrilir mi ", Z._dengi(kk[0]))
			if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
			for u in ["taijutsu", "ninjutsu", "chakra", "dayaniklilik", "kenjutsu"]:
				Game.profile["mastery"][u] = 400.0
		print("KAN guc ", Combat.power_of(pl), " cagrilir ", Z._dengi(kk[tur]))
		var k0: String = Kage.kage_name("konoha")
		WR.change("konoha", "kumo", -200)
		Z._basla("konoha", "suikast", 0.0, {"x": "kumo", "kim": String(kk[tur]["id"])})
		Z.tur()
		var e = Z._sahne.get("konoha")
		print("KAN suikastci ", e != null, " ", e.display_name if e != null else "-", " ev ", Progress.home(), " sakin ", Missions.quiet())
		if e == null:
			continue
		var h0: float = pl.hp
		await _w(1.2)
		print("KAN dovus mesafe %.1f" % e.global_position.distance_to(pl.global_position), " can ", int(h0), ">", int(pl.hp), " durum ", e.state)
		await _cek("suikast_%d" % tur)
		pl.max_hp = 9000.0
		pl.hp = 9000.0
		if tur == 0:
			for z in 40:
				if not is_instance_valid(e) or e.is_dead(): break
				e.take_hit({"dmg": e.max_hp * 30.0, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy", "true": true, "sure": true})
				pl.hp = 9000.0
				await _w(0.4)
			print("KAN vuruldu oldu ", e.is_dead() if is_instance_valid(e) else true)
		else:
			pl.respawn(pl.global_position + Vector3(4000, 0, 0))   # oyuncu köyü bırakıp gitti
			await _w(1.0)
		Z.tur()
		print("KAN sonuc surec ", Z.D()["surec"].get("konoha", "-"), " kage ", k0, " > ", Kage.kage_name("konoha"), " savas ", WR.at_war("konoha", "kumo"), " suikastci sag ", WorldPeople.alive(kk[tur]))
	# kaçan dost: kapıda konuş
	for b in [100, 5]:
		var id: String = F.add_person("Dost %d" % b, {"gender": "m"}, 1, "patrol", "konoha", pl.global_position, "x")
		var f: Dictionary = F.all()[id]
		Aging.set_years(f, 24.0)
		f["bond"] = b
		f["love"] = b
		LazyFx.g("Kacis").basla(id)
		var o: Array = LazyFx.g("Kacis").konusma(id)
		o[0]["cb"].call()
		print("KAN kacan ", Lang.t(String(o[0]["label"])), " | ", Lang.t(Hud.last_dialog))
		Hud.last_options[0]["cb"].call()
		print("KAN cevap ", Lang.t(Hud.last_dialog), " | hala gidiyor ", f.has("kacacak"))
		Hud.close_dialog()
	get_tree().quit()
