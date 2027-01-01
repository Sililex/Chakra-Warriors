extends Node
## Şantiyede yükselen bina: modelin üçgenleri boya göre katlara ayrılır (iş parçacığında), ustalar çalıştıkça alttan üste kat kat görünür.
## Eskiden model yerden uzatılıyordu: yassı bina ayağa kalkıyor gibi duruyordu (2026-12-26). Modelin çocuğu olarak eklenir.

const KAT := 16
var y0 := 0.0
var boy := 10.0
var _sira: Array = []     # sıradaki parçalar
var _is := {}
var _kat: Array = []      # [düğüm, kat]
var _oran := 0.0


static func kur(model: Node3D, taban: float, h: float, p: float) -> Node:
	var k = load("res://scripts/world/katlar.gd").new()
	k.y0 = taban
	k.boy = maxf(1.0, h)
	k._oran = p
	var l: Array = model.find_children("*", "MeshInstance3D", true, false)
	if model is MeshInstance3D:
		l.append(model)
	for mi in l:
		if mi.mesh != null:
			k._sira.append([mi, mi.mesh])
			mi.visible = true
			mi.mesh = null   # katları hazır olana dek yalnız iskele görünür
	model.add_child(k)
	return k


func oran(p: float) -> void:
	_oran = p
	for e in _kat:
		if is_instance_valid(e[0]):
			e[0].visible = p >= 1.0 or float(e[1]) < p * KAT


func _process(_dt: float) -> void:
	if not _is.is_empty():
		if not WorkerThreadPool.is_task_completed(_is["task"]):
			return
		WorkerThreadPool.wait_for_task_completion(_is["task"])
		_koy(_is)
		_is = {}
	if _sira.is_empty():
		set_process(false)
		return
	var e: Array = _sira.pop_back()
	var mi = e[0]
	if not is_instance_valid(mi) or not mi.is_inside_tree():
		return
	var m: Mesh = e[1]
	var l: Array = []
	var mats: Array = []
	for s in m.get_surface_count():
		var ucgen: bool = not m is ArrayMesh or (m as ArrayMesh).surface_get_primitive_type(s) == Mesh.PRIMITIVE_TRIANGLES
		l.append(m.surface_get_arrays(s) if ucgen else null)
		var o = mi.get_surface_override_material(s) if s < mi.get_surface_override_material_count() else null
		mats.append(o if o != null else m.surface_get_material(s))
	_is = {"mi": mi, "arrs": l, "mats": mats, "gt": mi.global_transform, "y0": y0, "boy": boy, "out": []}
	_is["task"] = WorkerThreadPool.add_task(_ayir.bind(_is))


func _exit_tree() -> void:
	if not _is.is_empty():
		WorkerThreadPool.wait_for_task_completion(_is["task"])
		_is = {}


func _koy(jb: Dictionary) -> void:
	var mi = jb["mi"]
	if not is_instance_valid(mi):
		return
	for k in KAT:
		var am := ArrayMesh.new()
		for e in jb["out"]:
			if int(e[0]) == k:
				am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, e[2])
				am.surface_set_material(am.get_surface_count() - 1, jb["mats"][e[1]])
		if am.get_surface_count() == 0:
			continue
		var n := MeshInstance3D.new()
		n.mesh = am
		n.layers = mi.layers
		n.material_override = mi.material_override
		var by = mi.get_instance_shader_parameter("boya")
		mi.add_child(n)
		if by != null:
			n.set_instance_shader_parameter("boya", by)
		_kat.append([n, k])
	oran(_oran)


static func _ayir(jb: Dictionary) -> void:
	var gt: Transform3D = jb["gt"]
	var out: Array = []
	for s in (jb["arrs"] as Array).size():
		var arr = jb["arrs"][s]
		if arr == null:
			continue
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix := PackedInt32Array()
		if arr[Mesh.ARRAY_INDEX] != null:
			ix = arr[Mesh.ARRAY_INDEX]
		if ix.is_empty():
			ix.resize(vs.size())
			for i in vs.size():
				ix[i] = i
		var kova: Array = []
		for k in KAT:
			kova.append(PackedInt32Array())
		for t in ix.size() / 3:
			var o: Vector3 = gt * ((vs[ix[t * 3]] + vs[ix[t * 3 + 1]] + vs[ix[t * 3 + 2]]) / 3.0)
			var k := clampi(int((o.y - float(jb["y0"])) / float(jb["boy"]) * KAT), 0, KAT - 1)
			for j in 3:
				kova[k].append(ix[t * 3 + j])
		for k in KAT:
			var kx: PackedInt32Array = kova[k]
			if kx.is_empty():
				continue
			var yer := {}
			var al := PackedInt32Array()
			for i in kx.size():
				var v := kx[i]
				if not yer.has(v):
					yer[v] = al.size()
					al.append(v)
				kx[i] = yer[v]
			var y := []
			y.resize(Mesh.ARRAY_MAX)
			for a in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
				if arr[a] == null:
					continue
				var kay = arr[a]
				var ad: int = kay.size() / vs.size()
				if ad < 1:
					continue
				var hed = kay.slice(0, 0)
				hed.resize(al.size() * ad)
				for i in al.size():
					for j in ad:
						hed[i * ad + j] = kay[al[i] * ad + j]
				y[a] = hed
			y[Mesh.ARRAY_INDEX] = kx
			out.append([k, s, y])
	jb["out"] = out
