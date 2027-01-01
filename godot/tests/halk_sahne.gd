extends Node3D
## Köy halkının hareketleri: boş sahnede, oyunun gölgelendiricisiyle. Satır = [köy, hareketler]; her resimde zaman ilerler.
const K = preload("res://scripts/world/kalabalik.gd")
const SAHNE := {
	"koy0": [["konoha", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy1": [["suna", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy2": [["kiri", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy3": [["kumo", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy4": [["iwa", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy5": [["ame", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy6": [["yu", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy7": [["nami", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy8": [["taki", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy9": [["kusa", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy10": [["oto", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy11": [["shimo", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy12": [["tani", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy13": [["tetsu", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"koy14": [["uzushio", ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
	"is1": [["suna", ["kukla", "yelpaze", "yika", "pisir"]], ["kumo", ["agirlik", "kazma", "onar"]], ["nami", ["testere", "ip"]]],
	"is2": [["iwa", ["kazma", "ip"]], ["ame", ["anahtar", "kurek"]], ["oto", ["davul", "cal"]], ["tetsu", ["kata", "isin", "yika"]]],
	"is3": [["yu", ["kurek", "yelpaze"]], ["shimo", ["kurek", "isin"]], ["kusa", ["savur", "kazma"]], ["uzushio", ["ip", "isin"]], ["konoha", ["yaz"]]],
	"yuk1": [["suna", [29, 30, 31]], ["kiri", [29, 30, 31]], ["iwa", [29, 30, 31]]],
	"yuk2": [["oto", [29, 31]], ["shimo", [29, 31]], ["yu", [29, 30]], ["kumo", [29, 30]], ["ame", [29]]],
}
var mat: Array = []
var saat := 3.0


func _kisi(vid: String, t: int, h: int, x: float, z: float) -> void:
	var ad: String = K.TIPLER.keys()[t]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/kalabalik.gdshader")
	m.set_shader_parameter("yuz", load(K.YOL + "yuz.png"))
	var e := PackedVector3Array()
	for k in ["kalca", "boyun", "omuz_l", "dirsek_l", "omuz_r", "dirsek_r", "bacak_l", "diz_l", "bacak_r", "diz_r"]:
		var q: Array = K.eklemler(vid)[ad][k]
		e.append(Vector3(q[0], q[1], q[2]))
	m.set_shader_parameter("eklem", e)
	m.set_shader_parameter("uzak", 200.0)
	for r in K.renkleri(vid):
		var o := PackedColorArray()
		for c in r[1]:
			o.append(Color(c))
		m.set_shader_parameter(r[0], o)
	mat.append(m)
	var s: Node = (load(K.dosya(vid, ad)) as PackedScene).instantiate()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	for n in s.find_children("*_a", "MeshInstance3D", true, false):
		mm.mesh = n.mesh
	s.free()
	mm.instance_count = 1
	mm.set_instance_transform(0, Transform3D(Basis(Vector3.UP, 0.55), Vector3(x, 0, z)))
	mm.set_instance_custom_data(0, Color(float(h + K.KOD * ((t * 7 + h) % 50)), 0.0, 0.0, 0.2))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = m
	mi.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(100, 20, 100))
	add_child(mi)


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.62, 0.68, 0.72)
	add_child(env)
	var g := DirectionalLight3D.new()
	g.rotation_degrees = Vector3(-48, 25, 0)
	g.light_energy = 1.2
	g.shadow_enabled = true
	add_child(g)
	var y := MeshInstance3D.new()
	y.mesh = PlaneMesh.new()
	y.mesh.size = Vector2(60, 60)
	add_child(y)
	var cam := Camera3D.new()
	cam.fov = 30
	add_child(cam)
	cam.make_current()
	for ad in SAHNE:
		var L := []
		for r in SAHNE[ad]:
			for h in r[1]:
				if h is String and h.length() == 2 and h.begins_with("t"):      # köyün sekiz tipi yürürken
					L.append([r[0], int(h.substr(1)), 1])
					continue
				var hh: int = K.IS_HAR[h] if h is String else h
				var t: int = K.IS_TIP[h][L.size() % K.IS_TIP[h].size()] if h is String else [1, 0, 4][h - 29]
				L.append([r[0], t, hh])
		var eski := get_children().filter(func(n): return n is MultiMeshInstance3D)
		for n in eski:
			n.queue_free()
		mat.clear()
		for i in L.size():
			_kisi(L[i][0], L[i][1], L[i][2], (i - (L.size() - 1) * 0.5) * 1.35, 0.0)
		cam.position = Vector3(0, 2.4, 9.5 + L.size() * 0.75)
		cam.look_at(Vector3(0, 0.95, 0))
		for f in 3:
			for q in 5:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.save_png("D:/Naruto 3D Game/_tmp/kalabalik/hs_%s_%d.png" % [ad, f])
			saat += 0.63
	print("HS BITTI")
	get_tree().quit()


func _process(_dt: float) -> void:
	for m in mat:
		m.set_shader_parameter("saat", saat)
