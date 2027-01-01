extends Node
## Uzaktaki örnekli köy parçaları (ev duvarı / çatısı / süsü, yakın ağaç kademesi) ekran kartında yer tutmaz.
## DirectX 12'de her tampon en az 64 KB: Konoha'nın çoğu 1-2 örnekli binlerce grubu 0,1 KB veri için ~1 GB tutuyordu (GTX 1050 Ti,
## 4 GB: bellek taşıp 16 FPS). Önbelleğe örnek sayısı 0 olarak yazılır, veri kaynağın "uyku_b" bilgisinde durur; kamera
## görünme mesafesine yaklaşınca yüklenir, uzaklaşınca bırakılır. Yıkım kodu örneğe dokunmadan önce wake(mm, true) çağırır:
## o grup bir daha uyumaz (değişen örnek eski hâline dönmesin).

const MAX_RANGE := 800.0   # daha uzaktan görünen gruplar hep yüklü
const NEAR := 100.0        # görünme mesafesine bu kadar kala yüklenir
const FAR := 190.0         # bu kadar geçince bırakılır
const CELL := 48.0

var _cells: Array = []     # [kutu, mesafe, gruplar, uyanık mı]
var _i := 0
var _cam := Vector3.INF
var _todo: Array = []
var _rev := 0
static var rev := 0        # görünme mesafeleri değişti (görüş ayarı, menü kamerası): hücreler yeniden hesaplanır


static func wake(mm: MultiMesh, pin := false) -> void:
	if mm == null or not mm.has_meta("uyku_b"):
		return
	if mm.instance_count == 0:
		RenderingServer.multimesh_set_physics_interpolated(mm.get_rid(), false)   # durağan
		mm.instance_count = int(mm.get_meta("uyku_n"))
		mm.buffer = mm.get_meta("uyku_b")
	if pin:
		mm.remove_meta("uyku_b")
		mm.remove_meta("uyku_n")


## Örnek sayısı (uyuyan grupta da doğru)
static func count(mm: MultiMesh) -> int:
	return int(mm.get_meta("uyku_n")) if mm.has_meta("uyku_n") else mm.instance_count


## Görünme mesafesi; 0: sınırsız ya da uzak
static func _range(n: MultiMeshInstance3D, vp: Node) -> float:
	var r := n.visibility_range_end + n.visibility_range_end_margin if n.visibility_range_end > 0.0 else INF
	if vp is GeometryInstance3D and vp.visibility_range_begin > 0.0:
		r = minf(r, vp.visibility_range_begin + vp.visibility_range_begin_margin)
	return r if r <= MAX_RANGE else 0.0


## Kayıttan önce: uygun grupları uyut. Dönen liste kayıttan sonra wake(mm, true) ile geri açılır.
static func pack(root: Node) -> Array:
	var use := {}
	var list := root.find_children("*", "MultiMeshInstance3D", true, false)
	for n in list:
		use[n.multimesh] = int(use.get(n.multimesh, 0)) + 1
	var out: Array = []
	for n in list:
		var mm: MultiMesh = n.multimesh
		if mm == null or mm.instance_count == 0 or int(use[mm]) > 1 or mm.transform_format != MultiMesh.TRANSFORM_3D or mm.visible_instance_count >= 0:
			continue
		if _range(n, n.get_node_or_null(n.visibility_parent) if not n.visibility_parent.is_empty() else null) <= 0.0:
			continue
		var ab := mm.get_aabb()
		if ab.size.length() < 0.001:
			continue
		var buf := mm.buffer
		mm.custom_aabb = ab   # uyurken de kutusu belli: yıkım dizini ve mesafe ölçümü bunu okur
		mm.set_meta("uyku_n", mm.instance_count)
		mm.set_meta("uyku_b", buf)
		mm.instance_count = 0
		out.append(mm)
	return out


## Köy sahneye tamamen eklendikten sonra
static func attach(root: Node3D) -> void:
	var s = load("res://scripts/world/mm_sleep.gd").new()
	s.name = "MmUyku"
	if s._build(root):
		root.add_child(s)
	else:
		s.free()


func _build(root: Node3D) -> bool:
	var g := {}
	for n in root.find_children("*", "MultiMeshInstance3D", true, false):
		var mm: MultiMesh = n.multimesh
		if mm == null or not mm.has_meta("uyku_b"):
			continue
		var vp = n.get_node_or_null(n.visibility_parent) if not n.visibility_parent.is_empty() else null
		var r := _range(n, vp)
		if r <= 0.0:
			wake(mm, true)
			continue
		var c: Vector3 = n.global_transform * n.get_aabb().get_center()
		var box := AABB(c, Vector3.ZERO)
		if vp is GeometryInstance3D:   # geçiş uzak kabuğun merkezine göre olur
			box = box.expand(vp.global_transform * vp.get_aabb().get_center())
		var k := Vector3i(floori(c.x / CELL), floori(c.z / CELL), roundi(r))
		if g.has(k):
			g[k][0] = (g[k][0] as AABB).merge(box)
			g[k][2].append(mm)
		else:
			g[k] = [box, r, [mm], false]
	_cells = g.values()
	_rev = rev
	_i = 0
	_todo.clear()
	_cam = Vector3.INF
	for e in _cells:   # mesafe değişiminden önce uyanmış olanlar uyanık sayılır, eksikleri tamamlanır
		if e[2].any(func(m): return m.instance_count > 0):
			e[3] = true
			_todo.append(e)
	return not _cells.is_empty()


func _process(_dt: float) -> void:
	if _rev != rev and not _build(get_parent()):
		queue_free()
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := cam.global_position
	var mv := p.distance_to(_cam) if _cam != Vector3.INF else INF
	_cam = p
	for k in _cells.size() if mv > 12.0 else mini(120, _cells.size()):
		_i = (_i + 1) % _cells.size()
		var e: Array = _cells[_i]
		var ab: AABB = e[0]
		var d := p.distance_to(p.clamp(ab.position, ab.end))
		if e[3]:
			if d > float(e[1]) + FAR:
				e[3] = false
				_todo.push_front(e)   # bırakma acele değil: önce yüklenecekler
		elif d < float(e[1]) + NEAR:
			e[3] = true
			_todo.append(e)
	if _todo.is_empty():
		return
	# ışınlanma / açılış: hepsi bu karede; yürürken kare başına kısa pay
	var lim := 1 << 60 if mv > 60.0 else Time.get_ticks_usec() + 1200
	while not _todo.is_empty() and Time.get_ticks_usec() < lim:
		var e: Array = _todo[-1]
		var done := true
		for mm in e[2]:
			if (mm.instance_count == 0) != e[3] or not mm.has_meta("uyku_b"):
				continue
			if e[3]:
				wake(mm)
			else:
				mm.instance_count = 0
			if Time.get_ticks_usec() >= lim:
				done = false
				break
		if done:
			_todo.pop_back()
