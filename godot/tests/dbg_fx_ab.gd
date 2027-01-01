extends Node
## Efekt görünüş karşılaştırması: aynı jutsu aynı tohum + sabit kare hızıyla (--fixed-fps 60) çekilir; eski ve yeni kodun
## görüntüleri _tmp/fx_ab.py ile yan yana konur. FXAB_OUT = klasör, FXAB_IDS = json liste, FXAB_RANGE = "baş:son", FXAB_DEL=1: hedef 0,5 sn'de silinir
var main: Node
var out := ""
var cfg := {}


## ayar: ortam değişkeni, yoksa _tmp/ab_cfg.json (açık sunucuda ortam değiştirilemez)
func opt(k: String) -> String:
	var e := OS.get_environment(k)
	return e if e != "" else str(cfg.get(k, ""))


func fr(n: int) -> void:
	for _i in n:
		await get_tree().process_frame


func _snap(nm: String) -> void:
	await RenderingServer.frame_post_draw
	var img = get_viewport().get_texture().get_image()
	img.resize(480, 270, Image.INTERPOLATE_BILINEAR)
	img.save_jpg(out.path_join(nm + ".jpg"), 0.9)


func _ready() -> void:
	var cj = JSON.parse_string(FileAccess.get_file_as_string("res://../_tmp/ab_cfg.json")) if FileAccess.file_exists("res://../_tmp/ab_cfg.json") else null
	cfg = cj if cj is Dictionary else {}
	out = opt("FXAB_OUT")
	await get_tree().process_frame
	if not main.get("_ts_warm"):   # sıcak oturumda oyun zaten açık
		main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
		main._start_new_game()
		await get_tree().create_timer(2.0).timeout
	# sıcak oturumda da: önceki test oyuncuyu ev içinde bırakmış olabilir
	for _k in 40:
		if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
			break
		Interiors.inst.exit()
		await get_tree().create_timer(0.5).timeout
	get_tree().set_meta("ts_sicak", true)
	get_tree().paused = false
	DirAccess.make_dir_recursive_absolute(out)
	var pl = main.player
	Game.profile["level"] = 60
	pl.max_chakra = 99999.0
	Hud.show_game_hud(false)
	Combat.quiet = true
	pl.set_process(false)
	var ids: Array = JSON.parse_string(FileAccess.get_file_as_string(opt("FXAB_IDS")))
	var ab = opt("FXAB_RANGE").split(":")
	if ab.size() == 2:
		ids = ids.slice(int(ab[0]), int(ab[1]))
	var del = opt("FXAB_DEL") == "1"
	seed(11)   # yer her koşuda aynı olsun
	var spot = Missions._spot("suna", 600, 900)
	var base = Missions.open_ground(Game.from_map(Vector2(spot[0], spot[1])), 60.0)
	pl.global_position = base + Vector3(0, 1, 0)
	Game.world.env.time_of_day = 0.42
	await fr(300 if main.get("_ts_warm") else 1500)   # soğuk açılışta ışık / sis bölgeye otursun
	var cam = Camera3D.new()
	cam.fov = 55
	main.add_child(cam)
	cam.current = true
	var k = 0
	for id in ids:
		if not Data.jutsu.has(id):
			continue
		var p = base + Vector3((k % 6) * 90.0, 0, int(k / 6) % 4 * 90.0)
		p.y = Game.ground_height(p.x, p.z)
		k += 1
		var a = Enemy.archetype("rogue", 0)
		a["hp"] = 1e9
		a["respawn"] = false
		a["jutsu"] = []
		seed(7)
		var tgt = Enemy.new()
		tgt.setup(a)
		get_tree().current_scene.add_child(tgt)
		tgt.set_meta("yielded", true)   # pes etme konuşması kareyi kapatmasın
		pl.global_position = p
		pl.velocity = Vector3.ZERO
		pl.facing = 0.0
		pl.model.rotation.y = 0.0
		var tp = p + Vector3(0, 0, -9.0)
		tp.y = Game.ground_height(tp.x, tp.z)
		tgt.global_position = tp
		tgt.home = tp
		tgt.set_physics_process(false)
		pl.hp = pl.max_hp
		pl.chakra = 99999.0
		var mid = (p + tp) * 0.5 + Vector3.UP * 1.5
		cam.global_position = mid + Vector3(12.0, 5.0, 4.0)
		cam.look_at(mid, Vector3.UP)
		if opt("FXAB_YAKIN") == "1":   # küçük (elde / bedende) efektler: atanın önünden yakın çekim
			cam.global_position = p + Vector3(1.4, 1.6, -2.6)
			cam.look_at(p + Vector3.UP * 1.1, Vector3.UP)
		if opt("FXAB_KILIT") == "1":   # yere hedefli teknikler nişan noktasına değil hedefe düşsün
			pl.combat.lock_target = tgt
		cam.current = true
		if Game.world and Game.world.env:
			Game.world.env.time_of_day = 0.42   # ışık her karede aynı
		await fr(20)
		var n0 = get_tree().current_scene.get_child_count()
		seed(hash(id))
		Jutsu.execute(pl, id, tgt)
		var at = 0
		for s in [18, 48, 96, 180]:
			if del and at < 30 and s > 30:
				await fr(30 - at)
				at = 30
				if is_instance_valid(tgt):
					tgt.queue_free()
			await fr(s - at)
			at = s
			await _snap("%s__%d" % [id, s])
		await fr(40)
		if is_instance_valid(tgt):
			tgt.queue_free()
		if pl.has_method("end_flight") and pl.get("fly_src") != "":
			pl.end_flight()
		print("AB %d/%d %s artan=%d" % [k, ids.size(), id, get_tree().current_scene.get_child_count() - n0])
	cam.queue_free()
	Hud.show_game_hud(true)
	Combat.quiet = false
	pl.set_process(true)
	print("AB bitti")
	get_tree().quit()
