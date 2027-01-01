extends Node
## köylerin ham arazi yüksekliği (yamasız): plan/arazi.py bunun üstüne kurar. Çıktı: _tmp/sehir/taban_<köy>.bin (500x500, 4 m)
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	var eski: Array = Game.patches
	Game.patches = []
	for vd in ["kusa", "oto", "yu", "shimo", "taki", "tani", "nami", "uzushio", "tetsu"]:
		var v: Dictionary = Game.village(vd)
		var d := PackedFloat32Array()
		d.resize(250000)
		for iz in 500:
			for ix in 500:
				d[iz * 500 + ix] = Game.terrain_height_gd(float(v["x"]) + (ix - 249.5) * 4.0, -float(v["y"]) + (iz - 249.5) * 4.0)
		var f := FileAccess.open("res://../_tmp/sehir/taban_%s.bin" % vd, FileAccess.WRITE)
		f.store_buffer(d.to_byte_array())
		f.close()
		print("TABAN ", vd)
	Game.patches = eski
	print("VADI bitti")
	get_tree().quit()
