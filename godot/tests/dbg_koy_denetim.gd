extends Node
## Köylerin toplu denetimi (kullanıcı 2026-12-23 "bu tarz kontrolleri yap baba"): her köyde
##  - etkileşim noktası duvarın içinde mi, yerden kopuk mu, köyün yürünen ana alanından ulaşılıyor mu (1 m'lik ızgarada yayılma)
##  - havada duran model var mı (altında zemin / çarpışma yok, çevresinde tutunduğu bir şey yok)
## KV=konoha,suna,...  R=260   çıktı: DENETIM satırları + _tmp/denetim/<köy>.json
var main: Node
var pl
var sp: PhysicsDirectSpaceState3D
var kap := PhysicsShapeQueryParameters3D.new()
var top := PhysicsShapeQueryParameters3D.new()

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _isin(a: Vector3, b: Vector3) -> Dictionary:
	return sp.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1, [pl.get_rid()]))

func _bos(p: Vector3) -> bool:
	kap.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.05)
	return sp.intersect_shape(kap, 1).is_empty()

## x, z'de y civarındaki basılacak yer (yoksa NAN); su yüzü de basılır
func _yer(x: float, y: float, z: float) -> float:
	var o := _isin(Vector3(x, y + 1.35, z), Vector3(x, y - 3.2, z))
	var s := Game.water_level(x, z)
	var g := NAN
	if not o.is_empty():
		g = (o["position"] as Vector3).y
	else:
		var t := Game.terrain_height(x, z)
		if t < y + 1.35 and t > y - 3.2:
			g = t
	if s > -90.0 and s < y + 1.35 and s > y - 3.2 and (is_nan(g) or s > g):
		g = s
	return g

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/denetim")
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	for k in 12:
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.0)
	pl = Game.player
	pl.set_physics_process(false)
	sp = pl.get_world_3d().direct_space_state
	var c0 := CapsuleShape3D.new()
	c0.radius = 0.3
	c0.height = 1.45
	kap.shape = c0
	kap.collision_mask = 1
	kap.exclude = [pl.get_rid()]
	var R := float(OS.get_environment("R")) if OS.get_environment("R") != "" else 260.0
	for vid in OS.get_environment("KV").split(",", false):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 1.0
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for k in 50:
			await _w(1.0)
			if vid == "konoha" and k > 4 or vid == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
				break
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(6.0)
		sp = pl.get_world_3d().direct_space_state
		var t0 := Time.get_ticks_msec()
		var rap := {"koy": vid, "nokta": [], "havada": []}
		await _noktalar(vid, c, R, rap)
		await _havada(vid, c, R, rap)
		var f := FileAccess.open("D:/Naruto 3D Game/_tmp/denetim/%s.json" % vid, FileAccess.WRITE)
		f.store_string(JSON.stringify(rap))
		f.close()
		print("DENETIM %s süre %.1f sn" % [vid, (Time.get_ticks_msec() - t0) / 1000.0])
	print("DENETIM BITTI")
	get_tree().quit()

func _noktalar(vid: String, c: Vector3, R: float, rap: Dictionary) -> void:
	var L := []
	for it in Interact.items:
		var p = it.get("pos")
		if p is Vector3 and not it.get("interior", false) and Vector2(p.x - c.x, p.z - c.z).length() < R:
			L.append(it)
	var N := int(R) * 2 + 1
	var alan := PackedInt32Array()
	alan.resize(N * N)
	var yuk := PackedFloat32Array()
	yuk.resize(N * N)
	var boy := {}
	var kim := []
	var no := 0
	var is_n := 0
	for it in L:
		var p: Vector3 = it["pos"]
		var ic := not _bos(Vector3(p.x, p.y + 0.15, p.z))
		var g := _yer(p.x, p.y, p.z)
		var bas := -1
		var en := 1e9
		for dx in range(-3, 4):   # 3 m içindeki ilk boş hücre
			for dz in range(-3, 4):
				var i := int(roundf(p.x - c.x)) + dx + int(R)
				var j := int(roundf(p.z - c.z)) + dz + int(R)
				if i < 0 or j < 0 or i >= N or j >= N:
					continue
				var d := Vector2(dx, dz).length()
				if d > 3.2 or d >= en:
					continue
				var wx := c.x + i - int(R)
				var wz := c.z + j - int(R)
				var y := _yer(wx, p.y, wz)
				if is_nan(y) or absf(y - p.y) > 2.2 or not _bos(Vector3(wx, y, wz)):
					continue
				en = d
				bas = j * N + i
				if alan[bas] == 0:
					yuk[bas] = y
		var a := 0
		if bas >= 0:
			if alan[bas] == 0:
				no += 1
				alan[bas] = no
				var kuy := PackedInt32Array([bas])
				var h := 0
				while h < kuy.size():
					var q := kuy[h]
					h += 1
					is_n += 1
					if is_n % 6000 == 0:
						await get_tree().physics_frame
					var qi := q % N
					var qj := q / N
					var qy := yuk[q]
					for yn in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
						var i2: int = qi + yn.x
						var j2: int = qj + yn.y
						if i2 < 0 or j2 < 0 or i2 >= N or j2 >= N or alan[j2 * N + i2] != 0:
							continue
						var wx2 := c.x + i2 - int(R)
						var wz2 := c.z + j2 - int(R)
						var y2 := _yer(wx2, qy, wz2)
						if is_nan(y2) or y2 - qy > 0.95 or not _bos(Vector3(wx2, y2 + 0.05, wz2)):
							continue
						alan[j2 * N + i2] = no
						yuk[j2 * N + i2] = y2
						kuy.append(j2 * N + i2)
				boy[no] = kuy.size()
			a = alan[bas]
		kim.append([it, a, ic, g])
	var ana := 0
	for k in boy:
		if ana == 0 or boy[k] > boy[ana]:
			ana = k
	var ku := 0
	for e in kim:
		var it: Dictionary = e[0]
		var p: Vector3 = it["pos"]
		var s := []
		if e[2]:
			s.append("duvarda")
		if is_nan(e[3]):
			s.append("altı boş")
		elif absf(float(e[3]) - p.y) > 1.4:
			s.append("yerden %.1f m" % (p.y - float(e[3])))
		if e[1] == 0:
			s.append("çevresi kapalı")
		elif e[1] != ana:
			s.append("ulaşılmıyor (%d m2'lik ada)" % boy[e[1]])
		if not s.is_empty():
			ku += 1
			var ad := "%s/%s/%s" % [it.get("kind", ""), it.get("room", ""), it.get("label", "")]
			rap["nokta"].append([ad, p.x, p.y, p.z, s])
			print("DENETIM %s NOKTA %s @ (%.1f, %.1f, %.1f): %s" % [vid, ad.left(60), p.x, p.y, p.z, ", ".join(s)])
	print("DENETIM %s: %d nokta, kusurlu %d, yürünen ana alan %d m2" % [vid, L.size(), ku, boy.get(ana, 0)])

func _ad(n: Node) -> String:
	var m: Mesh = (n as MeshInstance3D).mesh if n is MeshInstance3D else (n as MultiMeshInstance3D).multimesh.mesh if (n as MultiMeshInstance3D).multimesh else null
	var a := String(m.resource_path).get_file() if m else ""
	if a == "" and m != null:
		a = String(m.resource_name)
	var u := n
	while u != null and not u.has_meta("kb_nm"):
		u = u.get_parent()
	return "%s|%s" % [String(u.get_meta("kb_nm")) if u else String(n.name), a.left(50)]

func _havada(vid: String, c: Vector3, R: float, rap: Dictionary) -> void:
	var ag := [get_tree().root]
	var n0 := 0
	var top_n := 0
	var say := {}
	var kur := SphereShape3D.new()
	top.shape = kur
	top.collision_mask = 1
	top.exclude = [pl.get_rid()]
	while not ag.is_empty():
		var n: Node = ag.pop_back()
		n0 += 1
		if n0 % 3000 == 0:
			await get_tree().physics_frame
			ag = ag.filter(func(q): return is_instance_valid(q))
		if not is_instance_valid(n) or n is CanvasLayer or n is SubViewport or n is Skeleton3D or n is CharacterBody3D or n is GPUParticles3D or n is Camera3D:
			continue
		if n is Node3D and not (n as Node3D).visible:
			continue
		ag.append_array(n.get_children())
		if not (n is MeshInstance3D or n is MultiMeshInstance3D):
			continue
		var mm: MultiMesh = (n as MultiMeshInstance3D).multimesh if n is MultiMeshInstance3D else null
		var mesh: Mesh = mm.mesh if mm else (n as MeshInstance3D).mesh if n is MeshInstance3D else null
		if mesh == null:
			continue
		var ab := mesh.get_aabb()
		var kx := mm.instance_count if mm else 1
		if mm and mm.visible_instance_count >= 0:
			kx = mini(kx, mm.visible_instance_count)
		for i in kx:
			var t: Transform3D = (n as Node3D).global_transform * mm.get_instance_transform(i) if mm else (n as Node3D).global_transform
			var w := t * ab
			var o := w.get_center()
			if Vector2(o.x - c.x, o.z - c.z).length() > R:
				continue
			var en := maxf(w.size.x, w.size.z)
			if w.size.length() < 0.9 or en > 26.0 or w.size.y < 0.25:
				continue
			top_n += 1
			var alt := w.position.y
			var ye := maxf(Game.terrain_height(o.x, o.z), Game.water_level(o.x, o.z))
			if alt - ye < 0.6 or alt - ye > 60.0:
				continue
			if not _isin(Vector3(o.x, alt + 0.6, o.z), Vector3(o.x, alt - 0.7, o.z)).is_empty():
				continue
			kur.radius = minf(en * 0.5 + 0.35, 6.0)
			var bagli := false
			for yy in [alt + kur.radius * 0.5, o.y, w.end.y]:
				top.transform = Transform3D(Basis.IDENTITY, Vector3(o.x, yy, o.z))
				if not sp.intersect_shape(top, 1).is_empty():
					bagli = true
					break
			if bagli:
				continue
			var ad := _ad(n)
			if not say.has(ad):
				say[ad] = []
			say[ad].append([o.x, alt, o.z, alt - ye])
	var L := say.keys()
	L.sort_custom(func(x, y): return say[x].size() > say[y].size())
	for k in L:
		rap["havada"].append([k, say[k].size(), say[k].slice(0, 6)])
	for k in L.slice(0, 25):
		var e: Array = say[k][0]
		print("DENETIM %s HAVADA %d x %s @ (%.1f, %.1f, %.1f) yerden %.1f m" % [vid, say[k].size(), k, e[0], e[1], e[2], e[3]])
	print("DENETIM %s: %d model bakıldı, havada %d tür" % [vid, top_n, L.size()])
