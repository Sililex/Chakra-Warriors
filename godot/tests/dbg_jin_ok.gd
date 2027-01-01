extends Node
## Jinchūriki oku: dövüşürken kendisini gösterir, ölmüş / tutulan kişi listede kalmaz (2026-12-30)
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	while main.loading != null:
		await get_tree().process_frame
	await get_tree().create_timer(2.0).timeout
	if Interiors.inst != null and Interiors.inst.inside != "":
		Interiors.inst.exit()
	var bs: Dictionary = TailedBeasts.beasts()
	var id := "gyuki"
	bs[id] = {"state": "host", "host": {"name": "Raiga Kumo", "village": "konoha", "rogue": false, "level": 120, "gender": "m"}}
	var HA = LazyFx.g("HaberAgi")
	var y: Dictionary = HA.yer(id, bs[id]["host"])
	var tp: Vector3 = Exams.find_point(["training"], "konoha")
	y["koy"] = true; y["x"] = tp.x; y["z"] = tp.z; y["ad"] = "Konoha"
	TailedBeasts._host_npcs()
	await get_tree().create_timer(0.5).timeout
	var vg = TailedBeasts.host_npcs.get(id)
	HA.izle(id)
	print("OK1 kisi=", vg != null, " fark=", HA.hedef(id).distance_to(vg.global_position) if vg else -1.0)
	var e = TailedBeasts.attack_host(vg)
	await get_tree().create_timer(0.3).timeout
	e.global_position += Vector3(120, 5, 60)
	print("OK2 dovusurken ok-kisi fark=", HA.hedef(id).distance_to(e.global_position), " where=", TailedBeasts.where_is(id).distance_to(e.global_position))
	e.free()
	TailedBeasts.host_fights.erase(id)
	print("OK3 listede=", not HA.bilinen(id).is_empty())
	LazyFx.g("Kidnap").D()["held"].append({"beast": id, "name": "Raiga Kumo"})
	print("OK4 kacirilinca listede=", not HA.bilinen(id).is_empty())
	get_tree().quit()
