extends Node
## Dik kumulda 10 kare/sn (arka plan) → geri dönüş: beden zemine göre nerede, görüntü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/liste30"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "suna", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	for _i in 60:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var v = Game.village("suna")
	var c: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var ad := []
	for k in 3000:
		var a := randf() * TAU
		var r := randf_range(float(v["r"]) + 150.0, float(v["r"]) + 1500.0)
		var q := c + Vector3(cos(a) * r, 0, sin(a) * r)
		var n: Vector3 = Game.terrain_normal(q.x, q.z)
		if n.y > 0.68 and n.y < 0.84: ad.append([q, n])
	print("SO dik nokta ", ad.size())
	for i in mini(3, ad.size()):
		var q: Vector3 = ad[i][0]
		var n: Vector3 = ad[i][1]
		q.y = Game.terrain_height(q.x, q.z) + 0.5
		pl.respawn(q)
		await _w(2.5)
		pl.yaw = rad_to_deg(atan2(-n.x, -n.z)) + [0.0, 90.0, 180.0][i]
		Engine.max_fps = 10
		Input.action_press("forward")
		await _w(2.0)
		Input.action_release("forward")
		for poz in ["dur", "sin"]:
			if poz == "sin": pl.lay_low = true
			await _w(1.0)
			var g: float = Game.terrain_height(pl.global_position.x, pl.global_position.z)
			var sp: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pl.global_position + Vector3.UP * 20, pl.global_position + Vector3.DOWN * 20, 1, [pl.get_rid()])
			var h = pl.get_world_3d().direct_space_state.intersect_ray(sp)
			print("SO %d %s ayak-arazi=%.2f carpisma-arazi=%s model=%s don=%s duvar=%s poz=%s" % [i, poz, pl.global_position.y - g, snappedf(h["position"].y - g, 0.01) if not h.is_empty() else "yok", pl.model.position.snappedf(0.01), pl.model.rotation_degrees.snappedf(1), pl.get("wall_n"), pl.model.get("cur")])
			Engine.max_fps = 60
			await _w(0.3)
			await main.shot("km_%d_%s" % [i, poz])
		pl.lay_low = false
	print("SO BITTI")
	get_tree().quit()
