extends Node
## Eskort yolu hedefe varmadan biterse (takılınca atlanan noktalar) eskort durmamalı: yol yeniden kurulur, hedefte biter
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	var pl = main.player
	var q = Missions._q_escort(Progress.home(), "C")
	q["rank"] = "C"; q["village"] = Progress.home(); q["type"] = "quest"; q["giver"] = "Görev Masası"
	Missions.accept(q)
	await get_tree().create_timer(1.0).timeout
	# eskort adımına kadar ilerle
	for i in 6:
		if Missions._cur().get("kind") == "escort":
			break
		Missions._next_step()
		await get_tree().create_timer(0.5).timeout
	var s = Missions._cur()
	print("EE kind=", s.get("kind"))
	var npc = Missions.npcs.get(s.get("npc_id", ""))
	if npc == null:
		print("EE npc yok")
		get_tree().quit()
		return
	var dest: Vector3 = Missions._w(s["to"])
	# yol hedefe varmadan tükendi (takılıp atlanan noktalar)
	npc.path = [npc.global_position]
	npc.path_i = 1
	await get_tree().create_timer(0.5).timeout
	var d1 = Vector2(npc.global_position.x - dest.x, npc.global_position.z - dest.z).length()
	print("EE yarim yol: kind=%s yeni yol=%d nokta, hedefe %.0f m" % [Missions._cur().get("kind"), npc.path.size(), d1])
	npc.global_position = dest + Vector3(3, 0, 0)
	npc.path = [dest]
	npc.path_i = 1
	await get_tree().create_timer(0.5).timeout
	print("EE hedefte: kind=%s" % Missions._cur().get("kind"))
	get_tree().quit()
