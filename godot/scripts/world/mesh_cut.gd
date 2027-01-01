extends RefCounted
## Birleşik köy mesh'lerinden (uzak ev kabuğu, köy karoları) yıkılan binanın üçgenlerini çıkarır; bina onarılınca geri koyar.
## Üçgen taraması iş parçacığında, aynı anda tek iş; ana iş parçacığı yalnız köşe dizilerini okur ve yeni mesh'i takar.
## Taban izi (foot): [x, z, cos, sin, yarı en, yarı boy, yuvarlak mı, yarıçap, yükseklik, taban y, pay]

const CACHE := 14
static var _t := {}        # mesh düğümü kimliği -> {ref, orig, aabb, feet, dirty}
static var _arrs := {}     # mesh düğümü kimliği -> yüzey dizileri (son kullanılanlar)
static var _job := {}      # süren iş
static var bekle := 0      # çöken bina kendi parçasını karodan alana dek kesim bekler (cokus.gd)


static func orig(mi: MeshInstance3D) -> Mesh:
	var e = _t.get(mi.get_instance_id())
	return e["orig"] if e != null else mi.mesh


static func cut(mi: MeshInstance3D, id: int, foot: Array, koru: Array = []) -> void:
	var k := mi.get_instance_id()
	var e = _t.get(k)
	if e == null:
		if not mi.mesh is ArrayMesh or (mi.mesh as ArrayMesh).get_surface_count() == 0:
			return
		e = {"ref": weakref(mi), "orig": mi.mesh, "feet": {}, "koru": {}, "dirty": false}
		_t[k] = e
	if not e["feet"].has(id):
		e["feet"][id] = []
	e["feet"][id].append(foot)
	if not koru.is_empty():
		if not e["koru"].has(id):
			e["koru"][id] = []
		e["koru"][id].append_array(koru)
	e["dirty"] = true


static func uncut(mi: MeshInstance3D, id: int) -> void:
	var e = _t.get(mi.get_instance_id())
	if e != null and e["feet"].erase(id):
		e["koru"].erase(id)
		e["dirty"] = true


static func idle() -> bool:
	if not _job.is_empty():
		return false
	for k in _t:
		if _t[k]["dirty"]:
			return false
	return true


static func tick() -> void:
	if not _job.is_empty():
		if not WorkerThreadPool.is_task_completed(_job["task"]):
			return
		WorkerThreadPool.wait_for_task_completion(_job["task"])
		var jb := _job
		_job = {}
		var je = _t.get(jb["k"])
		var jm = je["ref"].get_ref() if je != null else null
		if jm != null and is_instance_valid(jm) and not je["feet"].is_empty():
			_put(jm, je, jb)
		return   # takma ve yeni işi başlatma ayrı karelerde
	if bekle > 0:
		return
	var pp: Vector3 = Game.player.global_position if Game.player != null else Vector3.ZERO
	var best = null
	var bd := 1e18
	for k in _t.keys():
		var e: Dictionary = _t[k]
		var mi = e["ref"].get_ref()
		if mi == null or not is_instance_valid(mi):
			_t.erase(k)
			_arrs.erase(k)
			continue
		if not e["dirty"]:
			continue
		if not mi.is_inside_tree():
			continue
		if e["feet"].is_empty():   # binaların hepsi onarıldı: özgün mesh
			mi.mesh = e["orig"]
			mi.custom_aabb = AABB()
			_t.erase(k)
			_arrs.erase(k)
			continue
		var d: float = (mi.global_transform * (e["orig"] as Mesh).get_aabb()).get_center().distance_squared_to(pp)
		if d < bd:
			bd = d
			best = k
	if best == null:
		return
	var b: Dictionary = _t[best]
	b["dirty"] = false
	var node: MeshInstance3D = b["ref"].get_ref()
	var om: ArrayMesh = b["orig"]
	if not _arrs.has(best):
		while _arrs.size() >= CACHE:
			_arrs.erase(_arrs.keys()[0])
		var l: Array = []
		for s in om.get_surface_count():
			l.append(om.surface_get_arrays(s))
		_arrs[best] = l
	var feet: Array = []
	for id in b["feet"]:
		feet.append_array(b["feet"][id])
	var koru: Array = []
	for id in b["koru"]:
		koru.append_array(b["koru"][id])
	var job := {"k": best, "arrs": _arrs[best], "feet": feet.duplicate(true), "koru": koru.duplicate(true), "xf": node.global_transform, "out": []}
	_job = job
	job["task"] = WorkerThreadPool.add_task(_scan.bind(job))


static func _put(mi: MeshInstance3D, e: Dictionary, jb: Dictionary) -> void:
	var om: ArrayMesh = e["orig"]
	var nm := ArrayMesh.new()
	for s in om.get_surface_count():
		var arr: Array = (jb["arrs"][s] as Array).duplicate()
		var pt := om.surface_get_primitive_type(s)
		if pt == Mesh.PRIMITIVE_TRIANGLES:
			arr[Mesh.ARRAY_INDEX] = jb["out"][s]
		nm.add_surface_from_arrays(pt, arr)
		nm.surface_set_material(s, om.surface_get_material(s))
	mi.mesh = nm
	mi.custom_aabb = om.get_aabb()   # görünürlük mesafesi özgün kutunun ortasından ölçülmeye devam etsin


static func in_foot(f: Array, x: float, z: float, m: float) -> bool:
	var dx := x - float(f[0])
	var dz := z - float(f[1])
	if f[6]:
		var r := float(f[4]) + m
		return dx * dx + dz * dz <= r * r
	return absf(dx * float(f[2]) - dz * float(f[3])) <= float(f[4]) + m and absf(dx * float(f[3]) + dz * float(f[2])) <= float(f[5]) + m


## Yol / avlu yüzeyi: zemin yüksekliğinde yatık üçgen. Bina gövdesi yerin altına indiği için dibindeki yol da sökülüyor, altından
## çimen çıkıyordu (2026-12-26). f[12]: binanın yerindeki zemin yüksekliği.
static func zemin(f: Array, a: Vector3, b: Vector3, c: Vector3) -> bool:
	if f.size() < 13:
		return false
	var g := float(f[12])
	if maxf(a.y, maxf(b.y, c.y)) > g + 0.9 or minf(a.y, minf(b.y, c.y)) < g - 2.5:
		return false
	var n := (b - a).cross(c - a)
	return absf(n.y) > n.length() * 0.85


## Üçgenin her köşesi binanın çevresinde mi: yanındaki dağın / yarın dev üçgenleri binayla birlikte sökülmesin (Kumo kayası)
static func _own(f: Array, p: Vector3) -> bool:
	return p.y < float(f[9]) + float(f[8]) + 24.0 and in_foot(f, p.x, p.z, float(f[10]) + 3.0 + float(f[7]) * 0.15)


## Merdiven, korkuluk, köprü, set duvarı: yanındaki bina yıkılınca onunla sökülmez (altındaki boşluk açığa çıkıyordu, 2026-12-26)
static func korunur(l: Array, p: Vector3) -> bool:
	for f in l:
		if p.y > float(f[9]) - 0.6 and p.y < float(f[9]) + float(f[8]) + 0.5 and in_foot(f, p.x, p.z, 0.2):
			return true
	return false


static func _scan(job: Dictionary) -> void:
	var grid := {}
	for f in job["feet"]:
		var br := float(f[7]) + float(f[10]) + 0.1
		for gx in range(floori((float(f[0]) - br) / 8.0), floori((float(f[0]) + br) / 8.0) + 1):
			for gz in range(floori((float(f[1]) - br) / 8.0), floori((float(f[1]) + br) / 8.0) + 1):
				var gk := Vector2i(gx, gz)
				if not grid.has(gk):
					grid[gk] = []
				grid[gk].append(f)
	var gt: Transform3D = job["xf"]
	var ident := gt.is_equal_approx(Transform3D.IDENTITY)
	for arr in job["arrs"]:
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix := PackedInt32Array()
		if arr[Mesh.ARRAY_INDEX] != null:
			ix = arr[Mesh.ARRAY_INDEX]
		var has := ix.size() > 0
		var cnt: int = (ix.size() if has else vs.size()) / 3
		var keep := PackedInt32Array()
		for t in cnt:
			var i0: int = ix[t * 3] if has else t * 3
			var i1: int = ix[t * 3 + 1] if has else t * 3 + 1
			var i2: int = ix[t * 3 + 2] if has else t * 3 + 2
			var c: Vector3 = (vs[i0] + vs[i1] + vs[i2]) / 3.0
			if not ident:
				c = gt * c
			var lst = grid.get(Vector2i(floori(c.x / 8.0), floori(c.z / 8.0)))
			var kill := false
			if lst != null:
				for f in lst:
					if c.y > float(f[9]) + 0.3 and c.y < float(f[9]) + float(f[8]) + (float(f[11]) if f.size() > 11 else 18.0) and in_foot(f, c.x, c.z, float(f[10])) \
							and _own(f, gt * vs[i0]) and _own(f, gt * vs[i1]) and _own(f, gt * vs[i2]):
						kill = not korunur(job["koru"], c) and not zemin(f, gt * vs[i0], gt * vs[i1], gt * vs[i2])
						break
			if not kill:
				keep.append(i0)
				keep.append(i1)
				keep.append(i2)
		if keep.is_empty():
			keep = PackedInt32Array([0, 0, 0])   # boş yüzey olmasın: düğüm yakın parçaların görünme eşi olarak kalır
		job["out"].append(keep)

## Kesilen binanın kendi parçası (şantiyede yükselen görüntü): karo mesh'inden yalnız bu binanın üçgenleri, küçük yeni mesh.
## İş parçacığında hazırlanır: ayikla_basla -> ayikla_al (null: sürüyor, false: parça yok)
static func ayikla_basla(mi: MeshInstance3D, id: int) -> Dictionary:
	var k := mi.get_instance_id()
	var e = _t.get(k)
	if e == null or not e["feet"].has(id):
		return {}
	var om: ArrayMesh = e["orig"]
	var l: Array = _arrs.get(k, [])
	if l.is_empty():
		for s in om.get_surface_count():
			l.append(om.surface_get_arrays(s))
		while _arrs.size() >= CACHE:
			_arrs.erase(_arrs.keys()[0])
		_arrs[k] = l
	var mats: Array = []
	for s in om.get_surface_count():
		mats.append(om.surface_get_material(s) if om.surface_get_primitive_type(s) == Mesh.PRIMITIVE_TRIANGLES else null)
	var jb := {"arrs": l, "feet": (e["feet"][id] as Array).duplicate(true), "koru": (e["koru"].get(id, []) as Array).duplicate(true), "xf": mi.global_transform, "mats": mats, "out": []}
	jb["task"] = WorkerThreadPool.add_task(_ayikla.bind(jb))
	return jb


static func ayikla_al(jb: Dictionary):
	if not WorkerThreadPool.is_task_completed(jb["task"]):
		return null
	WorkerThreadPool.wait_for_task_completion(jb["task"])
	var am := ArrayMesh.new()
	for s in (jb["out"] as Array).size():
		if jb["out"][s] != null:
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, jb["out"][s])
			am.surface_set_material(am.get_surface_count() - 1, jb["mats"][s])
	return am if am.get_surface_count() > 0 else false


static func _ayikla(jb: Dictionary) -> void:
	var gt: Transform3D = jb["xf"]
	for s in (jb["arrs"] as Array).size():
		var arr: Array = jb["arrs"][s]
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ix := PackedInt32Array()
		if arr[Mesh.ARRAY_INDEX] != null:
			ix = arr[Mesh.ARRAY_INDEX]
		var has := ix.size() > 0
		var yer := {}
		var al := PackedInt32Array()      # yeni köşe -> eski köşe
		var yeni := PackedInt32Array()
		for t in (ix.size() if has else vs.size()) / 3:
			var q := [ix[t * 3], ix[t * 3 + 1], ix[t * 3 + 2]] if has else [t * 3, t * 3 + 1, t * 3 + 2]
			var a: Vector3 = gt * vs[q[0]]
			var b: Vector3 = gt * vs[q[1]]
			var c: Vector3 = gt * vs[q[2]]
			var o := (a + b + c) / 3.0
			for f in jb["feet"]:
				if o.y > float(f[9]) + 0.3 and o.y < float(f[9]) + float(f[8]) + (float(f[11]) if f.size() > 11 else 18.0) and in_foot(f, o.x, o.z, float(f[10])) \
						and _own(f, a) and _own(f, b) and _own(f, c) and not korunur(jb["koru"], o) and not zemin(f, a, b, c):
					for v in q:
						if not yer.has(v):
							yer[v] = al.size()
							al.append(v)
						yeni.append(yer[v])
					break
		if yeni.is_empty() or jb["mats"][s] == null:
			jb["out"].append(null)
			continue
		var out := []
		out.resize(Mesh.ARRAY_MAX)
		for k in Mesh.ARRAY_MAX:
			if arr[k] == null or k == Mesh.ARRAY_INDEX or k == Mesh.ARRAY_BONES or k == Mesh.ARRAY_WEIGHTS:
				continue
			var kay = arr[k]
			var ad: int = kay.size() / vs.size()
			if ad < 1:
				continue
			var hed = kay.slice(0, 0)
			hed.resize(al.size() * ad)
			for i in al.size():
				for j in ad:
					hed[i * ad + j] = kay[al[i] * ad + j]
			out[k] = hed
		out[Mesh.ARRAY_INDEX] = yeni
		jb["out"].append(out)
