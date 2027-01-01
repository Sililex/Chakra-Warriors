extends Node
## On Kuyruk modelinin oyundaki görünüşü ve hareketleri: _tmp/onk/<ad>.png
var main: Node
var cam: Camera3D
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(960, 540)
	im.save_png("D:/Naruto 3D Game/_tmp/onk/%s.png" % ad)
func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/onk")
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await w(2.0)
	while main.loading != null: await w(0.2)
	var p = Game.player
	p.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await w(1.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	WorldDay.auto = false
	main.world.env.time_of_day = 0.42
	var o: Vector3 = Game.TEST_BAHCE + Vector3(0, 0, -200)
	o.y = Game.ground_height(o.x, o.z)
	var r = load("res://scripts/actors/beast_models.gd").build("jubi", 150.0)
	main.add_child(r)
	r.global_position = o
	cam = Camera3D.new()
	cam.fov = 40
	cam.far = 6000
	main.add_child(cam)
	main.world.env.attach_post(cam)
	cam.current = true
	p.global_position = o + Vector3(0, 1, -130)
	await w(1.0)
	var ap: AnimationPlayer = r.bl_ap
	print("SO hareket ", ap.get_animation_list().size(), " kuyruk ", r.tails.size(), " agiz ", (r.mouth.global_position - o).round(), " bas ", (r.get_meta("head_top").global_position - o).round(), " olcek ", r.scale, " govde ", r.bl_sk.global_basis.get_scale())
	r.set_process(false)
	r.set_physics_process(false)
	var ACI := {"on": Vector3(60, 110, -420), "yan": Vector3(430, 110, -40), "arka": Vector3(-140, 150, 430), "yuz": Vector3(25, 75, -190)}
	for z in [["idle", 1.0, "on"], ["idle", 1.0, "yan"], ["idle", 1.0, "arka"], ["idle", 1.0, "yuz"], ["roar", 1.1, "on"], ["walk", 0.8, "yan"], ["run", 0.4, "yan"], ["swipe_l", 0.6, "on"],
			["slam", 0.6, "on"], ["sk_jubi_bijudama", 2.0, "yan"], ["sk_jubi_gowan", 0.75, "on"], ["tails", 0.6, "on"], ["kneel", 1.9, "on"], ["death", 2.9, "yan"], ["guard", 0.6, "on"]]:
		ap.play(z[0], 0.0)
		ap.seek(z[1], true)
		cam.global_position = o + ACI[z[2]]
		cam.look_at(o + Vector3(0, 72, 0) if z[2] != "yuz" else o + Vector3(0, 55, -40))
		await w(0.35)
		await foto("%s_%s" % [z[0], z[2]])
	print("SO bitti")
	get_tree().quit()
