extends Node
## Hazır kıyafet dosyasında boya bölgesi (köşe alfası) dökümü. Çalıştır: el_tasi.gd gibi, dünya kurulmaz
var main: Node


func _ready() -> void:
	for sid in Gear.START_SETS:
		var p := "res://data/el_bl/t9_%s_%s.res" % [sid, Gear.item(sid)["sex"]]
		var m = load("res://scripts/core/mesh_arr.gd").load_lean(p)
		var a: Array = m.get_meta("_arr")[0]
		var n := {}
		for c in a[Mesh.ARRAY_COLOR]:
			var k := snappedf(c.a, 0.01)
			n[k] = int(n.get(k, 0)) + 1
		var b: PackedColorArray = m.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
		var n2 := {}
		for c in b:
			var k := snappedf(c.a, 0.01)
			n2[k] = int(n2.get(k, 0)) + 1
		print("ALFA ", sid, " dosya ", n, " çizilen ", n2, " boya kaynağı ", CharacterModel.SetEl._pal_ud(m, m.get_meta("skin0")))
	get_tree().quit()
