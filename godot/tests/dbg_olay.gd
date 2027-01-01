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
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	var F = LazyFx.g("Friends")
	var me = F.inst()
	var L := {"gender": "m"}
	var yakin: String = F.add_person("Yakin Kisi", L, 1, "patrol", "konoha", pl.global_position, "x")
	var uzak: String = F.add_person("Uzak Kisi", L, 1, "patrol", "konoha", pl.global_position, "x")
	var takim: String = F.add_person("Takim Kisi", L, 0, "spar", "konoha", pl.global_position, "x")
	F.all()[takim]["squad_key"] = "m0"
	var v := Villager.new()
	v.set_meta("friend_id", yakin)
	main.add_child(v)
	v.global_position = pl.global_position + Vector3(0, 0, -3)
	for id in F.all().keys():
		if not id in [yakin, uzak, takim]: F.all().erase(id)
	await _w(0.3)
	print("KAN yaninda: yakin ", F.yaninda(yakin), " uzak ", F.yaninda(uzak))
	Combat.quiet = true
	var say := {}
	var genc := {"id": "g", "name": "Genc", "rank": 0, "ninja": true, "bond": 30, "loyalty": 60, "born_t": 0.0, "family": [], "look": {}}
	for durum in ["bekar jonin", "12 yas genin takimda", "evli 30", "evli 60", "yeni dogum", "anne"]:
		F.all()[uzak].merge({"rank": 2, "family": [], "olay_t": 0.0, "squad_key": "", "kin": "", "grief": false}, true)
		var f: Dictionary = F.all()[uzak]
		Aging.set_years(f, 30.0)
		var es := {"rel": "Karısı", "name": "Es", "alive": true}
		match durum:
			"12 yas genin takimda":
				Aging.set_years(f, 12.5); f["rank"] = 0; f["squad_key"] = "m0"
			"evli 30": f["family"] = [es]
			"evli 60":
				f["family"] = [es]; Aging.set_years(f, 60.0)
			"yeni dogum": f["family"] = [es, {"rel": "Oğlu", "name": "B", "alive": true, "born": Time.get_unix_time_from_system()}]
			"anne": f["kin"] = "anne"
		say = {}
		for k in 4000:
			var o = LazyFx.g("YasamOlay").sec(LazyFx.g("YasamOlay").dost(), LazyFx.g("YasamOlay").dost_kosul(uzak))
			var ad := String(o.get("ad", "sakin"))
			say[ad] = int(say.get(ad, 0)) + 1
		print("KAN ", durum, " ", say)
	for k in 400:   # gerçek akış hatasız mı
		var f2: Dictionary = F.all()[uzak]
		f2["status"] = ""; f2["rogue"] = false; f2["away"] = 0.0; f2["olay_t"] = 0.0; f2["grief"] = false; f2["rank"] = 1
		f2["family"] = [es_(k), {"rel": "Babası", "name": "Baba", "alive": true}]
		f2.erase("injury")
		me._life_event()
	var W = WorldPeople
	print("KAN dunya kisi ", W.all().size())
	for q in W.all().values().slice(0, 400):
		for k in 6: W._life(q)
	print("KAN dunya bitti, kacak ", W.all().values().filter(func(q): return W.is_rogue(q)).size())
	get_tree().quit()
func es_(k: int) -> Dictionary:
	return {"rel": "Karısı" if k % 2 == 0 else "Kız kardeşi", "name": "Es", "alive": true}
