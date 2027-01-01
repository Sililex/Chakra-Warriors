extends Node
## Eskort yol aramasının süresi: gezilen hücre, toplam ms ve tek çağrıların maliyeti (Iwa, uzun dolanma örneği)
var main: Node


func _us(n: int, f: Callable) -> float:
	var t := Time.get_ticks_usec()
	for i in n:
		f.call(i)
	return float(Time.get_ticks_usec() - t) / n


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "iwa", "element": "doton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
	var v: Dictionary = Game.village("iwa")
	var c := Vector2(float(v["x"]), float(v["y"]))
	var g := Game.from_map(c + Vector2(0, float(v["r"]) * 0.5))
	main.player.respawn(Vector3(g.x, Game.ground_height(g.x, g.z) + 1.0, g.z))
	await get_tree().create_timer(12.0).timeout
	for k in [0, 1, 3, 11]:
		seed(1000 + k)
		var q: Dictionary = Missions._q_escort("iwa", "C")
		var a: Vector3 = Missions._w(q["steps"][0]["at"])
		var b: Vector3 = Missions.open_ground(Missions._w(q["steps"][1]["to"]), 120.0)
		var r = Missions.WalkRoute.find(a, b)
		var t := Time.get_ticks_usec()
		while not r.step(4000):
			pass
		print("WR %d kus=%.0f ms=%.0f gezilen=%d bakilan=%d yigin=%d varildi=%s nokta=%d cep=%d/%d son_uzaklik=%.0f" % [k, a.distance_to(b), (Time.get_ticks_usec() - t) / 1000.0, r._closed.size(), r._free.size(), r._heap.size(), r.reached, r.path.size(), r._pocket, r._bq.size(), r.path[-1].distance_to(b)])
		print("WR us: zemin=%.1f su=%.1f acik=%.1f isin8m=%.1f" % [
			_us(400, func(i): Game.ground_height(a.x + i * 3.1, a.z + i * 1.7)),
			_us(400, func(i): Game.water_level(a.x + i * 3.1, a.z + i * 1.7, 100.0)),
			_us(400, func(i): Missions._og_ok(a + Vector3(i * 3.1, 0, i * 1.7), Missions.WalkRoute._space())),
			_us(400, func(i): Missions.WalkRoute.clear(a + Vector3(i * 3.1, 0, i * 1.7), a + Vector3(i * 3.1 + 8, 0, i * 1.7)))])
	print("WR BITTI")
	get_tree().quit()
