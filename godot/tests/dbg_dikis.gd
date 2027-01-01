extends Node
## Konoha ırmağının surdan çıkıp vadiye girdiği yer: dikiş var mı. SU=0 iken su yüzeyleri gizli de çekilir. Görüntü _tmp/vadi/d_*.jpg
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/vadi/d_%s%s.jpg" % [OS.get_environment("ET"), ad], 0.9)
	print("DK resim ", ad, " FPS ", Engine.get_frames_per_second())

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.3, 0.5)}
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
	Cheats.weather = "clear"
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	var cam := Camera3D.new()
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	for q in [["ust", Vector3(-156, 70, 1000), Vector3(-130, 0, 1060)], ["kiyi", Vector3(-104, 5, 1010), Vector3(-130, 0, 1040)], ["sur", Vector3(-150, 26, 1050), Vector3(-120, 0, 950)], ["sol", Vector3(-300, 40, 1000), Vector3(-260, 0, 1050)]]:
		var p: Vector3 = q[1]
		p.y += Game.terrain_height(p.x, p.z)
		var h: Vector3 = q[2]
		h.y += Game.terrain_height(h.x, h.z)
		pl.global_position = Vector3(p.x, Game.terrain_height(p.x, p.z) + 1.0, p.z)
		cam.global_position = p
		cam.look_at(h)
		await _w(7.0)
		await _cek(q[0])
		if q[0] == "ust":
			var gz := []
			for n in get_tree().root.find_children("*", "MeshInstance3D", true, false):
				var m = (n as MeshInstance3D).material_override
				if n.visible and m is ShaderMaterial and m.shader != null and "water" in m.shader.resource_path:
					var ab: AABB = n.global_transform * (n as MeshInstance3D).get_aabb()
					if ab.grow(60.0).has_point(Vector3(h.x, ab.get_center().y, h.z)):
						print("DK su ", n.get_path(), " y ", ab.position.y, " ", ab.end.y, " ", m.shader.resource_path.get_file())
					n.visible = false
					gz.append(n)
			await _w(0.5)
			await _cek("susuz")
			for n in gz:
				n.visible = true
	for z in range(960, 1090, 6):
		print("DK z %d yatak %.2f su %.2f kıyı40 %.2f" % [z, Game.terrain_height(-500 + 0 + (Game.konoha_bl.river_x(z - 280.0)), z), Game.water_level(-500 + Game.konoha_bl.river_x(z - 280.0), z), Game.terrain_height(-500 + Game.konoha_bl.river_x(z - 280.0) + 40.0, z)])
	for x in range(-1040, 60, 100):
		print("DK sınır x %d: dış %.2f iç %.2f" % [x, Game.terrain_height(x, 1030.5), Game.terrain_height(x, 1034.0)])
	print("DK bitti")
	get_tree().quit()
