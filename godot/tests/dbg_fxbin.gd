extends Node
## data/fx_*.bin okuyucusu: köşe köşe okuma (eski) ile toplu okuma (yeni) aynı ağı mı veriyor, ne kadar hızlı?
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
var main: Node


func _eski(id: String) -> Dictionary:
	var f := FileAccess.open("res://data/fx_%s.bin" % id, FileAccess.READ)
	f.get_buffer(4)
	var ms := {}
	for _i in f.get_32():
		var ad := f.get_buffer(f.get_16()).get_string_from_utf8()
		var nv := f.get_32()
		var ni := f.get_32()
		var P := f.get_buffer(nv * 12).to_float32_array()
		var N := f.get_buffer(nv * 12).to_float32_array()
		var C := f.get_buffer(nv * 16).to_float32_array()
		var U := f.get_buffer(nv * 8).to_float32_array()
		var I := f.get_buffer(ni * 4).to_int32_array()
		var pv := PackedVector3Array()
		var nn := PackedVector3Array()
		var cv := PackedColorArray()
		var uv := PackedVector2Array()
		pv.resize(nv); nn.resize(nv); cv.resize(nv); uv.resize(nv)
		for k in nv:
			pv[k] = Vector3(P[k * 3], P[k * 3 + 1], P[k * 3 + 2])
			nn[k] = Vector3(N[k * 3], N[k * 3 + 1], N[k * 3 + 2])
			cv[k] = Color(C[k * 4], C[k * 4 + 1], C[k * 4 + 2], C[k * 4 + 3])
			uv[k] = Vector2(U[k * 2], U[k * 2 + 1])
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = pv
		arr[Mesh.ARRAY_NORMAL] = nn
		arr[Mesh.ARRAY_COLOR] = cv
		arr[Mesh.ARRAY_TEX_UV] = uv
		arr[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		ms[ad] = am
	return ms


func _ready() -> void:
	await get_tree().process_frame
	var n := 0
	var fark := 0
	var te := 0
	var ty := 0
	for fn in DirAccess.get_files_at("res://data"):
		if not (fn.begins_with("fx_") and fn.ends_with(".bin")):
			continue
		var id := fn.trim_prefix("fx_").trim_suffix(".bin")
		O._v.erase(id)
		var t0 := Time.get_ticks_usec()
		var y: Dictionary = O.yukle(id).get("m", {})
		var t1 := Time.get_ticks_usec()
		var e := _eski(id)
		var t2 := Time.get_ticks_usec()
		ty += t1 - t0
		te += t2 - t1
		n += 1
		var ayni: bool = y.size() == e.size()
		for k in e:
			if not y.has(k):
				ayni = false
				continue
			var a: Array = (e[k] as ArrayMesh).surface_get_arrays(0)
			var b: Array = (y[k] as ArrayMesh).surface_get_arrays(0)
			for s in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_INDEX]:
				if a[s] != b[s]:
					ayni = false
		if not ayni:
			fark += 1
			print("FXBIN FARKLI ", id)
		if t1 - t0 > 25000:
			print("FXBIN yavas %s yeni %.0f ms eski %.0f ms" % [id, (t1 - t0) / 1000.0, (t2 - t1) / 1000.0])
	print("FXBIN dosya %d, farkli %d | yeni toplam %.0f ms (doku dahil), eski toplam %.0f ms (dokusuz)" % [n, fark, ty / 1000.0, te / 1000.0])
	get_tree().quit()
