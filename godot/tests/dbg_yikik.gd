extends Node
## Köy yıkımı: KV köylerini yok eder, yıkık görüntü + havada / görünmez kalan çarpışma sayar
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _kapali(p: Vector3) -> int:
	var sp: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var n := 0
	for i in 8:
		var a := TAU * i / 8.0
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + Vector3.UP * 0.9 + Vector3(sin(a), 0, cos(a)) * 1.3, 1)
		q.exclude = [main.player.get_rid()]
		if not sp.intersect_ray(q).is_empty():
			n += 1
	return n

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
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for k in 80:
			await _w(1.0)
			if vid == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
				break
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(8.0)
		VillageFall.destroy(vid, "")
		await _w(14.0)
		cam.make_current()
		var r := float(v["r"])
		for q in [["uzak", Vector3(0.1, 0.4, 0.62) * r, Vector3.ZERO], ["yakin", Vector3(28, 13, 46), Vector3(0, 3, -10)], ["sokak", Vector3(-60, 5, 70), Vector3(-30, 3, 0)]]:
			cam.global_position = c + q[1]
			cam.global_position.y = maxf(cam.global_position.y, Game.terrain_height(cam.global_position.x, cam.global_position.z) + 4.0)
			cam.look_at(c + q[2])
			await _w(2.5)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/yikik_%s_%s.png" % [vid, q[0]])
		var VR = load("res://scripts/world/village_ruin.gd")
		var sag := 0
		var yik := 0
		var root: Node3D = VR._root_of(vid)
		if root != null:
			for mi in root.find_children("S2Y_*", "MultiMeshInstance3D", true, false):
				if mi.multimesh.mesh.has_meta("k2"):
					for i in mi.multimesh.instance_count:
						if mi.multimesh.get_instance_transform(i).basis.get_scale().x > 0.01:
							sag += 1
						else:
							yik += 1
		print("YIKIM %s kök %s ayakta %d yıkılan %d FPS %d" % [vid, root != null, sag, yik, Engine.get_frames_per_second()])
	print("PAR bitti")
	get_tree().quit()
