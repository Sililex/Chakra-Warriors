extends Node
## bölge üreticisi için dış arazi dökümü: KAR = "ad,x0,z0,boyut,adım"
static func run(_m, _t) -> void:
	pass
func _ready() -> void:
	var a := OS.get_environment("KAR").split(",")
	var x0 := float(a[1]); var z0 := float(a[2]); var sz := float(a[3]); var st := float(a[4])
	var n := int(sz / st) + 1
	var d := PackedFloat32Array(); d.resize(n * n)
	for j in n:
		for i in n:
			d[j * n + i] = Game.terrain_height(x0 + i * st, z0 + j * st)
	var f := FileAccess.open("res://../_tmp/vadi/dis_%s.bin" % a[0], FileAccess.WRITE)
	f.store_buffer(d.to_byte_array()); f.close()
	var rl := []
	for r in Game.roads:
		var p := []
		for q in r["pts"]:
			p.append([q.x, q.y])
		rl.append({"a": r["a"], "b": r["b"], "kind": r["kind"], "pts": p})
	f = FileAccess.open("res://../_tmp/vadi/yollar.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(rl)); f.close()
	print("DOKUM ", n, " yama ", Game.patches.size(), " ", Game.patches.map(func(p): return [p["id"], p["x0"], p["z0"], p["size"]]))
	get_tree().quit()
