extends Node
## Işıyan her fener çevresini aydınlatıyor mu (kullanıcı 2026-12-24 "şu ışıkları da kontrol et, çoğu yanmıyor herhalde"): yüklü sahnedeki ışıyan
## (sıcak renkli) yüzeyler taranır, 4,5 m yakınında kayıtlı gece ışığı olmayanlar model model sayılır. YER=ad:x,z;... (dünya)
var main: Node
var ekran := {}
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

var _yz := {}   # örgü -> [[yüzey noktaları (yerel)], ad]
func _isikli(mesh: Mesh, ust: Material, mi: Node) -> Array:
	var an := "%d|%d" % [mesh.get_instance_id(), ust.get_instance_id() if ust else 0]
	if _yz.has(an):
		return _yz[an]
	var o := []
	for si in mesh.get_surface_count():
		var m: Material = ust
		if m == null and mi is MeshInstance3D:
			m = (mi as MeshInstance3D).get_surface_override_material(si)
		if m == null:
			m = mesh.surface_get_material(si)
		var ad := ""
		if m is BaseMaterial3D and (m as BaseMaterial3D).emission_enabled:
			var b := m as BaseMaterial3D
			var c := b.emission * b.emission_energy_multiplier
			if c.r > 0.35 and c.r >= c.b and b.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				ad = String(b.resource_name)
		elif m is ShaderMaterial and (m as ShaderMaterial).shader != null and "fener" in (m as ShaderMaterial).shader.resource_path:
			ad = "fener.gdshader"
		if ad == "" and not (m is ShaderMaterial and (m as ShaderMaterial).shader != null and "fener" in (m as ShaderMaterial).shader.resource_path):
			continue
		var vs: PackedVector3Array = mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		var ps := []
		for v in vs:   # 2 m'lik öbeklerin ortası
			var yeni := true
			for p in ps:
				if (p as Vector3).distance_squared_to(v) < 4.0:
					yeni = false
					break
			if yeni:
				ps.append(v)
			if ps.size() > 60:
				break
		o.append([ad, ps])
	_yz[an] = o
	return o

func _var(p: Vector3) -> bool:
	var h := Lights._hc(p)
	for x in range(h.x - 1, h.x + 2):
		for y in range(h.y - 1, h.y + 2):
			for e in Lights._hucre.get(Vector2i(x, y), []):
				if (e[0] as Vector3).distance_squared_to(p) < 20.0:
					return true
	return false

func _tara(yer: String) -> void:
	var eks := {}
	var top := 0
	var ag := [get_tree().root]
	var n0 := 0
	while not ag.is_empty():
		var n: Node = ag.pop_back()
		n0 += 1
		if n0 % 4000 == 0:
			await get_tree().process_frame
			ag = ag.filter(func(q): return is_instance_valid(q))
		if not is_instance_valid(n) or n is CanvasLayer or n is SubViewport:
			continue
		if n is Node3D and not (n as Node3D).visible:
			continue
		ag.append_array(n.get_children())
		if not (n is MeshInstance3D or n is MultiMeshInstance3D) or n is GPUParticles3D:
			continue
		var xs := []
		var mesh: Mesh = null
		if n is MeshInstance3D:
			mesh = n.mesh
			xs = [n.global_transform]
		elif n.multimesh != null:
			mesh = n.multimesh.mesh
			for i in mini(n.multimesh.instance_count, 200):
				xs.append(n.global_transform * n.multimesh.get_instance_transform(i))
		if mesh == null:
			continue
		var L := _isikli(mesh, n.material_override, n)
		if L.is_empty():
			continue
		for xf in xs:
			for q in L:
				for p in q[1]:
					top += 1
					var g: Vector3 = xf * (p as Vector3)
					if not _var(g):
						var ad := mesh.resource_path.get_file() if mesh.resource_path != "" else ""
						var ust: Node = n
						var yol := ""
						for k in 4:
							if ust != null:
								yol = String(ust.name).left(26) + "/" + yol
								ust = ust.get_parent()
						var an := "%s %s | %s" % [ad, q[0], yol]
						if not eks.has(an):
							eks[an] = [0, g]
						eks[an][0] += 1
	var ks := eks.keys()
	ks.sort_custom(func(a, b): return eks[a][0] > eks[b][0])
	print("TARA == %s: ışıyan nokta %d, ışıksız tür %d" % [yer, top, ks.size()])
	for k in ks.slice(0, 26):
		print("TARA   %d x %s @ %s" % [eks[k][0], k, str((eks[k][1] as Vector3).snapped(Vector3.ONE * 0.1))])

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	for k in 12:   # başlangıç evinden çık: içerideyken dünya oyuncuyla yüklenmez, tarama hep aynı yeri sayar
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.0)
	print("TARA içeride: '%s'" % (Interiors.inst.inside if Interiors.inst else ""))
	Game.world.env.time_of_day = 0.95
	for y in OS.get_environment("YER").split(";"):
		var k := y.split(":")
		var c := k[1].split(",")
		var x := float(c[0])
		var z := float(c[1])
		main.player.set_physics_process(false)
		main.player.global_position = Vector3(x, Game.terrain_height(x, z) + 1.0, z)
		await _w(9.0)
		var SB = load("res://scripts/world/suna_bl.gd")
		for i in 45:   # köy modeli kurulana kadar
			if not Game.village(k[0]) or k[0] == "konoha" or k[0] == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built or SB.son != null and is_instance_valid(SB.son) and SB.son.vid == k[0]:
				break
			await _w(1.0)
		await _w(4.0)
		await _tara(k[0])
	print("TARA BITTI")
	get_tree().quit()
