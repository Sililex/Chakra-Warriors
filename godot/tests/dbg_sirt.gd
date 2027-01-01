extends Node
## Sırt / bel eşyaları oyun içinde: altışar kişilik sıra, arkadan + yandan, dururken ve koşarken. ESYA=ad,ad... -> _tmp/sirt/oyun_<sıra>_<açı>.jpg
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	await _w(0.35)
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/sirt/oyun_%s.jpg" % ad, 0.92)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Hud.visible = false
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.46
	var c := Vector3(-500, 0, 905)
	c.y = Game.terrain_height(c.x, c.z)
	main.player.global_position = c + Vector3(0, 1, 40)
	main.player.visible = false
	await _w(8.0)
	var cam := Camera3D.new()
	cam.fov = 38.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	var L: PackedStringArray = OS.get_environment("ESYA").split(",")
	for s in range(0, L.size(), 6):
		var ms := []
		for k in range(s, mini(s + 6, L.size())):
			var kiz := (k % 2) == 1
			var gor := {"gender": "f" if kiz else "m", "hair_style": "diken" if not kiz else "uzun", "hair": Color(0.2 + 0.1 * (k % 4), 0.14, 0.1), "top": [Color(0.2, 0.3, 0.42), Color(0.5, 0.2, 0.2), Color(0.25, 0.36, 0.24)][k % 3],
				"pants": Color(0.16, 0.16, 0.19), "skin": Color(0.95, 0.8, 0.67), "back_item": L[k]}
			if k % 3 == 1:
				gor["vest"] = Color(0.32, 0.4, 0.28)
				gor["vest_style"] = 1
			var m := CharacterModel.new()
			main.add_child(m)
			m.setup(gor)
			m.global_position = c + Vector3((k - s - 2.5) * 1.15, 0, 0)
			m.global_position.y = Game.terrain_height(m.global_position.x, c.z)
			m.play("idle")
			ms.append(m)
		await _w(1.5)
		for a in [["arka", 0.0, "idle"], ["yan", 1.2, "idle"], ["kosu", 0.5, "run"], ["on", 2.7, "idle"]]:
			for m in ms:
				m.rotation.y = a[1]
				m.play(a[2])
			cam.global_position = c + Vector3(0, 1.3, 5.6)
			cam.look_at(c + Vector3(0, 0.92, 0))
			await _w(0.8)
			await _cek("%02d_%s" % [s / 6, a[0]])
		for m in ms:
			m.queue_free()
	print("SIRT BITTI")
	get_tree().quit()
