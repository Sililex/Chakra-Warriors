extends "res://tests/dbg_kukla_koy.gd"
## Kumo avlusu + duvardan geçme + yüksek kayanın içi "dolu" sayılıyor mu
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "kumo", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(6.0).timeout
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await get_tree().create_timer(3.0).timeout
	var pl = Game.player
	var yer: Vector3
	for s in load("res://scripts/world/village_life.gd").sites["kumo"]:
		if String(s.get("type", "")) == "academy_yard":
			yer = s["pos"]
	pl.global_position = yer + Vector3(0, 0.5, 0)
	await get_tree().create_timer(4.0).timeout
	var n := 0
	for d in get_tree().get_nodes_in_group("fighters"):
		if d.get_script() and String(d.get_script().resource_path).ends_with("/dummy.gd") and d.global_position.distance_to(yer) < 40.0:
			n += 1
			print("SO kukla ", d.global_position, " zemin ", Game.ground_height(d.global_position.x, d.global_position.z))
	print("SO kumo avlu ", yer, " oyuncu ", pl.global_position, " yakin kukla ", n)
	var cam := Camera3D.new()
	cam.far = 3000.0
	add_child(cam)
	for k in 2:
		cam.global_position = yer + Vector3(16 if k == 0 else -14, 9, 14)
		cam.look_at(yer + Vector3.UP)
		cam.current = true
		await get_tree().create_timer(1.0).timeout
		get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/kumo_avlu%d.png" % k)
	var ak: Vector3 = Vector3.INF
	var sp = pl.get_world_3d().direct_space_state
	for a in 36:   # en yakın duvar
		var dir := Vector3(cos(a * TAU / 36.0), 0, sin(a * TAU / 36.0))
		var h: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(yer + Vector3.UP * 1.2, yer + Vector3.UP * 1.2 + dir * 60.0, 1))
		if not h.is_empty() and absf(h["normal"].y) < 0.3 and (ak == Vector3.INF or h["position"].distance_to(yer) < ak.distance_to(yer)):
			ak = h["position"]
	print("SO duvar ", ak, " uzak ", ak.distance_to(yer))
	for acik in [false, true]:
		load("res://scripts/core/cheats.gd").set_on("noclip", acik)
		pl.global_position = yer + (ak - yer) * Vector3(1, 0, 1) * 0.5 + Vector3.UP * 0.2
		var dd: Vector3 = ((ak - yer) * Vector3(1, 0, 1)).normalized()
		var t0: Vector3 = pl.global_position
		for i in 60:
			pl.velocity.x = dd.x * 14.0
			pl.velocity.z = dd.z * 14.0
			await get_tree().physics_frame
		print("SO noclip ", acik, " maske ", pl.collision_mask, " yol ", snappedf(Vector2(pl.global_position.x - t0.x, pl.global_position.z - t0.z).length(), 0.1), " duvara ", snappedf(Vector2(ak.x - t0.x, ak.z - t0.z).length(), 0.1), " y ", pl.global_position.y)
	load("res://scripts/core/cheats.gd").set_on("noclip", false)
	print("SO kapaninca ", pl.global_position, " maske ", pl.collision_mask)
	get_tree().quit()


func pl_cam() -> void:
	pass
