extends Node
## Iwa'da kapalı çıkan doğuş noktası: önbellekten ve baştan kurulmuş köyde üst / yan gövdeler
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var vs = main.world.find_child("VillageStream", true, false)
	for mode in ["önbellek", "baştan"]:
		vs.unload("iwa")
		await get_tree().process_frame
		OS.set_environment("NO_BAKE", "1" if mode == "baştan" else "")
		await main._wait_village("iwa")
		var sp := get_viewport().world_3d.direct_space_state
		for sec in [0, 2]:
			if sec > 0:
				await get_tree().create_timer(sec).timeout
			for xz in [Vector2(-13747, -18638), Vector2(-13826, -18184)]:
				var gh: float = Game.ground_height(xz.x, xz.y)
				var q := Vector3(xz.x, gh, xz.y)
				var o := q + Vector3.UP
				var u := sp.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 60, q + Vector3.UP * 700.0, 1))
				var s := ""
				for i in 8:
					var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0)) * 260.0, 1))
					s += " -" if h.is_empty() else " %s:%.0fm" % [str(h["collider"].get_instance_id()).right(4), h["position"].distance_to(o)]
				print("IN %s +%d sn %s uygun=%s kapalı=%s üst=%s |%s" % [mode, sec, q.round(), Missions._og_ok(q, sp), Missions.sealed_in_rock(q), "açık" if u.is_empty() else "%s %.0f m %s" % [str(u["collider"].get_instance_id()).right(4), u["position"].y - gh, u["collider"].get_path()], s])
	get_tree().quit()
