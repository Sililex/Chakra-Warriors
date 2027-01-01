extends Node
## Toplu oyun içi deneme (2026-12-22 gece): v2 klasörlerindeki her tekniği (oyuncu → hedef kukla) atar; günlüğe "V2 BASLA <id>" / "V2 SON <id>"
## yazar (hata hangi teknikte çıktı, günlükten okunur) ve iki kare görüntü alır: _tmp/v2test/<el>/<id>_a.png (0.5 sn) ve _b.png (1.4 sn).
## Argüman: --el=katon|doton|raiton|suiton|futon  (--bas=N --say=M ile dilim)
var main: Node


func _arg(ad: String, vars: String) -> String:
	for a in OS.get_cmdline_user_args():
		if String(a).begins_with("--" + ad + "="):
			return String(a).split("=", true, 1)[1]
	return vars


func _kare(yol: String) -> void:
	var img := get_viewport().get_texture().get_image()
	img.resize(800, 450, Image.INTERPOLATE_BILINEAR)
	img.save_png(yol)


func _ready() -> void:
	await get_tree().process_frame
	var el := _arg("el", "katon")
	var bas := int(_arg("bas", "0"))
	var say := int(_arg("say", "999"))
	var dizin := "res://scripts/combat/fx/%s_v2/" % el
	var ids: Array = []
	for f in DirAccess.get_files_at(dizin):
		if f.ends_with(".gd"):
			var id := f.get_basename()
			if Data.jutsu.has(id):
				ids.append(id)
	ids.sort()
	ids = ids.slice(bas, bas + say)
	var cikti := ProjectSettings.globalize_path("res://").path_join("../_tmp/v2test/" + el)
	DirAccess.make_dir_recursive_absolute(cikti)
	print("V2 LISTE %s %d" % [el, ids.size()])
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	var pl = main.player
	Game.profile["level"] = 60
	pl.apply_profile_stats()
	await get_tree().create_timer(6.0).timeout
	for k in 20:   # yeni oyun evin içinde başlar: dışarı çık, köyün dışında açık yere geç
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		main._leave_interior()
		await get_tree().create_timer(0.5).timeout
	var v = Game.village("konoha")
	var merkez: Vector3 = Missions.open_ground(Game.from_map(Vector2(float(v["x"]), float(v["y"]))) + Vector3(-160, 0, -160), 40.0)
	merkez.y = Game.ground_height(merkez.x, merkez.z) + 0.5
	pl.global_position = merkez
	pl.velocity = Vector3.ZERO
	await get_tree().create_timer(4.0).timeout
	var i := 0
	for id in ids:
		# her teknik temiz bir yerde: oyuncu her seferinde yana kayar (duvar / alan birikmesin)
		var yer: Vector3 = Missions.open_ground(merkez + Vector3((i % 6) * 22.0, 0, (i / 6) * 22.0), 4.0)
		if Interiors.inst and Interiors.inst.inside != "":
			main._leave_interior()
			await get_tree().create_timer(0.3).timeout
		yer.y = Game.ground_height(yer.x, yer.z) + 0.3
		pl.global_position = yer
		pl.velocity = Vector3.ZERO
		pl.max_chakra = 99999.0
		pl.chakra = 99999.0
		pl.hp = pl.max_hp
		var en = Enemy.new()
		var a = Enemy.archetype("genin_rival", 0)
		a["jutsu"] = []
		a["hp"] = 999999.0
		en.setup(a)
		get_tree().current_scene.add_child(en)
		en.global_position = Missions.open_ground(yer + pl.face_dir() * 9.0, 3.0)
		en.set_physics_process(false)
		en.set_process(false)
		pl.combat.lock_target = en
		pl.combat.face_to(en)
		await get_tree().create_timer(0.6).timeout
		print("V2 BASLA %s ic=%s yer=%s" % [id, Interiors.inst.inside if Interiors.inst else "-", pl.global_position.snapped(Vector3.ONE)])
		Jutsu.execute(pl, id, en)
		await get_tree().create_timer(0.5).timeout
		_kare("%s/%s_a.png" % [cikti, id])
		await get_tree().create_timer(0.9).timeout
		_kare("%s/%s_b.png" % [cikti, id])
		await get_tree().create_timer(1.4).timeout
		print("V2 SON %s hp=%.0f" % [id, en.hp])
		if is_instance_valid(en):
			en.queue_free()
		i += 1
	print("V2 BITTI %s" % el)
	get_tree().quit()
