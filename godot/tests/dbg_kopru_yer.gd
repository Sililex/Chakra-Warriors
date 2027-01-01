extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _w(8.0)
	var N = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/nehirler.json"))
	for vid in ["konoha", "kumo", "iwa", "suna", "tani"]:
		var v = Game.village(vid)
		var c := Vector2(float(v["x"]), float(v["y"]))
		var red := {}
		var orn := []
		for ner in N:
			for i in range(1, ner.size() - 1):
				var q := Vector2(ner[i][0], ner[i][1])
				var u := q.distance_to(c)
				if u > 4000.0 or u < float(v["r"]) * 1.1 + 30.0: continue
				var yon := (Vector2(ner[i + 1][0], ner[i + 1][1]) - Vector2(ner[i - 1][0], ner[i - 1][1])).normalized().orthogonal()
				var wl: float = Game.water_level(q.x, -q.y)
				var ned := "uygun"
				if Game.road_dist(q.x, -q.y) < 30.0: ned = "yol"
				elif Game.in_village_wall(q.x, -q.y): ned = "sur"
				elif Game.terrain_height(q.x, -q.y) > wl - 0.4: ned = "kuru"
				var h := []
				for k in range(-24, 25, 3):
					h.append(snappedf(Game.terrain_height(q.x + yon.x * k, -(q.y + yon.y * k)) - wl, 0.1))
				red[ned] = int(red.get(ned, 0)) + 1
				if ned in ["uygun", "kuru"] and orn.size() < 7 and i % 3 == 0: orn.append([int(u), ned, snappedf(wl, 0.1), h])
		print("SO ", vid, " ", red)
		for o in orn: print("SO    ", o)
	get_tree().quit()
