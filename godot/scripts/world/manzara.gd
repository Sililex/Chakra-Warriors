extends Node3D
## Bütün olarak tasarlanmış doğa bölgeleri (2026-12-19, kullanıcı: "haritanın her yerini bu vadi gibi yapacaksın").
## Bölge dosyası plan/blender/vadi_oyun.py çıktısı: data/world/manzara/<ad>.bin (yükseklik float32 n*n + zemin maskesi RGBA8:
## orman, toprak, tarla, ot) + <ad>.json (yol, su, yerleşim). Yükseklik Game.patches'e girer (betik + C++), ekran kartına katmanlı
## dokuyla gider (shaders/world_height.gdshaderinc man_*). Bölgenin içinde rastgele bitki / yol kenarı eşyası üretilmez.

const DIR := "res://data/world/manzara/"
const ADLAR := ["konoha_kapi"]
const KATMAN := 8
const HUCRE := 96.0
const TB := preload("res://scripts/world/tree_break.gd")
const AGAC := ["flora_", "tree_", "pine_", "willow_", "bush_", "gc_", "rice_", "reed_"]
const KUCUK := ["flora_granit", "gc_", "rice_", "reed_", "bush_", "flora_shrub"]
const MDIR := ["nature", "flora", "konoha", "common", "rural", "konoha2", "common2", "landmarks"]

static var bolge: Array = []      # {ad, x0, z0, boyut, n, res, j}
static var tex_h: Texture2DArray
static var tex_m: Texture2DArray


## Game.load_world: bölgeler yükseklik yamalarının SONUNA (hepsinin üstüne) eklenir, yollar bölgenin kendi yoluna bağlanır
static func kur(g) -> void:
	bolge.clear()
	if OS.get_environment("NO_MAN") != "":
		return
	var hi: Array[Image] = []
	var mi: Array[Image] = []
	for ad in ADLAR:
		if not FileAccess.file_exists(DIR + ad + ".bin"):
			continue
		var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + ad + ".json"))
		var n := int(j["n"])
		var by := FileAccess.get_file_as_bytes(DIR + ad + ".bin")
		var hb := by.slice(0, n * n * 4)
		var mb := by.slice(n * n * 4)
		bolge.append({"ad": ad, "x0": float(j["x0"]), "z0": float(j["z0"]), "boyut": float(j["boyut"]), "n": n, "res": float(j["res"]), "j": j, "mask": mb})
		hi.append(Image.create_from_data(n, n, false, Image.FORMAT_RF, hb))
		mi.append(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, mb))
		g.patches.append({"id": "man_" + ad, "x0": float(j["x0"]), "z0": float(j["z0"]), "size": float(j["boyut"]), "n": n, "res": float(j["res"]), "fade": 0.5,
			"data": hb.to_float32_array(), "tex": null})
		_yollar(g, j)
	if bolge.is_empty():
		return
	tex_h = Texture2DArray.new()
	tex_h.create_from_images(hi)
	tex_m = Texture2DArray.new()
	tex_m.create_from_images(mi)


static func malzeme(mat: ShaderMaterial) -> void:
	if bolge.is_empty():
		return
	var r := []
	for k in KATMAN:
		r.append(Vector4(bolge[k]["x0"], bolge[k]["z0"], bolge[k]["boyut"], bolge[k]["res"]) if k < bolge.size() else Vector4.ZERO)
	mat.set_shader_parameter("man_h", tex_h)
	mat.set_shader_parameter("man_m", tex_m)
	mat.set_shader_parameter("man_rect", r)


## dünya noktası bir bölgenin içinde mi (pay > 0: kenardan içeri, < 0: dışarı taşar)
static func icinde(x: float, z: float, pay := 0.0) -> bool:
	for b in bolge:
		if x >= b["x0"] + pay and z >= b["z0"] + pay and x <= b["x0"] + b["boyut"] - pay and z <= b["z0"] + b["boyut"] - pay:
			return true
	return false


## eski yollar bölgenin içinde silinir; bölgenin ana yoluna uyan yol onun çizgisini izler, girip öbür uçtan çıkan da öyle
static func _yollar(g, j: Dictionary) -> void:
	var ana := PackedVector2Array()
	for p in j["yol"]:
		ana.append(Vector2(p[0], -float(p[1])))
	var x0 := float(j["x0"])
	var y1 := -float(j["z0"])
	var r := Rect2(x0, y1 - float(j["boyut"]), float(j["boyut"]), float(j["boyut"]))
	var yeni: Array = []
	for rd in g.roads:
		var pts: PackedVector2Array = rd["pts"]
		var dok := false
		for i in pts.size():
			if r.has_point(pts[i]) or (i > 0 and (r.has_point((pts[i] + pts[i - 1]) * 0.5) or _keser(r, pts[i - 1], pts[i]))):
				dok = true
				break
		if not dok:
			yeni.append(rd)
			continue
		var parca := PackedVector2Array()
		var ic := false
		var ana_yol: bool = String(rd["kind"]) != "street"
		var bitti := false
		for i in pts.size():
			var disari := not r.has_point(pts[i])
			var gecti: bool = i > 0 and disari and not r.has_point(pts[i - 1]) and _keser(r, pts[i - 1], pts[i])
			if disari and not ic and not gecti:
				parca.append(pts[i])
				continue
			if disari:   # bölgeden çıkış
				if ana_yol and not bitti and parca.size() > 0:
					var a := ana.duplicate()
					if parca[parca.size() - 1].distance_to(a[0]) > parca[parca.size() - 1].distance_to(a[a.size() - 1]):
						a.reverse()
					parca.append_array(a)
					bitti = true
				elif parca.size() > 1:
					yeni.append({"a": rd["a"], "b": rd["b"], "kind": rd["kind"], "pts": parca})
					parca = PackedVector2Array()
				else:
					parca = PackedVector2Array()
				parca.append(pts[i])
				ic = false
			else:
				ic = true
		if parca.size() > 1:
			yeni.append({"a": rd["a"], "b": rd["b"], "kind": rd["kind"], "pts": parca})
	var pt := PackedVector2Array()
	for p in j.get("patika", []):
		pt.append(Vector2(p[0], -float(p[1])))
	if pt.size() > 1:
		yeni.append({"a": j["yol_ab"][0], "b": j["yol_ab"][0], "kind": "path", "pts": pt})
	g.roads.assign(yeni)


static func _keser(r: Rect2, a: Vector2, b: Vector2) -> bool:
	var q := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		if Geometry2D.segment_intersects_segment(a, b, q[i], q[(i + 1) % 4]) != null:
			return true
	return false


# ------------------------------------------------------------------ sahne
static var _yol_c := {}
static func yol_bul(nm: String) -> String:
	if not _yol_c.has(nm):
		_yol_c[nm] = ""
		for d in MDIR:
			if ResourceLoader.exists("res://assets/world_bl/" + d + "/" + nm + ".glb"):
				_yol_c[nm] = d + ":" + nm
				break
		if _yol_c[nm] == "":
			print("MANZARA model yok ", nm)
	return _yol_c[nm]


var kurulu := {}
var _t := 0.0


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.player == null:
		return
	_t = 0.5
	var p: Vector3 = Game.player.global_position
	for b in bolge:
		var c := Vector2(b["x0"] + b["boyut"] * 0.5, b["z0"] + b["boyut"] * 0.5)
		var u := maxf(absf(p.x - c.x), absf(p.z - c.y)) - float(b["boyut"]) * 0.5
		if u < 1900.0 and not kurulu.has(b["ad"]):
			kurulu[b["ad"]] = Node3D.new()
			add_child(kurulu[b["ad"]])
			_bolge_say(kurulu[b["ad"]], b)
		elif u > 2500.0 and kurulu.has(b["ad"]):
			kurulu[b["ad"]].queue_free()
			kurulu.erase(b["ad"])
			Lights.sil("m:" + String(b["ad"]))


static func _bas(nm: String, lst: Array) -> bool:
	for k in lst:
		if nm.begins_with(k):
			return true
	return false


## kurulum dilimi: bütün kurulumların ortak kare payı (BuildSites.frame_busy; yükleme ekranında uzun). false: bölge bu arada silindi
var suren := 0   # kurulmakta olan bölge (yükleme ekranı bitmesini bekler)
func _nefes(kok: Node3D) -> bool:
	if not BuildSites.frame_busy():
		return true
	await get_tree().process_frame
	BuildSites.frame_busy()   # yeni karenin payı başlasın
	return is_instance_valid(kok)


func _bolge_say(kok: Node3D, b: Dictionary) -> void:
	suren += 1
	await _kur_bolge(kok, b)
	suren -= 1


func _kur_bolge(kok: Node3D, b: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	_su(kok, b["j"])
	var FB = load("res://scripts/world/flora_bl.gd")
	var VB = load("res://scripts/world/villages_bl.gd")
	var grup := {}
	var isik := []   # merdiven / köprü / tapınak fenerleri (lights.gd)
	var say := 0
	# yakından uzağa: oyuncunun çevresi önce dolar
	var o: Vector3 = Game.player.global_position if Game.player else Vector3.ZERO
	var sira: Array = (b["j"]["yer"] as Array).map(func(e): return [Vector2(float(e[1]) - o.x, float(e[3]) - o.z).length_squared(), e])
	sira.sort_custom(func(p, q): return p[0] < q[0])
	for s in sira:
		var e: Array = s[1]
		var nm: String = e[0]
		var pos := Vector3(e[1], e[2], e[3])
		var xf := Transform3D(Basis(Vector3.UP, float(e[4])).scaled(Vector3.ONE * float(e[5])), pos)
		var ky := yol_bul(nm)
		if ky == "":
			continue
		if _bas(nm, AGAC):
			var gk := "%s|%d|%d" % [nm, floori(pos.x / HUCRE), floori(pos.z / HUCRE)]
			if not grup.has(gk):
				grup[gk] = [nm, []]
			grup[gk][1].append(xf)
		else:
			VB._prep(ky)
			var n: Node3D = VB._inst(ky)
			kok.add_child(n)
			n.global_transform = xf
			VB._collide(kok, ky, xf)
			Lights.model(nm.get_file(), xf, isik)
		say += 1
		if not await _nefes(kok):
			return
	Lights.kaydet("m:" + String(b["ad"]), isik)
	var c := 0
	for gk in grup:
		var nm: String = grup[gk][0]
		var ms: Array = FB.merge_path("res://assets/world_bl/" + yol_bul(nm).replace(":", "/") + ".glb") if not FB._cache.has(nm) else FB._cache[nm]
		FB._cache[nm] = ms
		if ms.is_empty():
			continue
		_agac(kok, nm, ms, grup[gk][1])
		c += 1
		if not await _nefes(kok):
			return
	print("MANZARA kuruldu ", b["ad"], " yer ", say, " grup ", c, " ", Time.get_ticks_msec() - t0, " ms")


static var _uzak := {}
static func uzak(nm: String) -> Mesh:
	if not _uzak.has(nm):
		var p := "res://assets/world_bl/uzak/" + nm + ".glb"
		_uzak[nm] = null
		if ResourceLoader.exists(p):
			_uzak[nm] = load("res://scripts/world/flora_bl.gd").merge_path(p)[0]
	return _uzak[nm]


## Yaprak döken ağaçlar (ambience.gd): modelin kendi yaprağının rengi; iğne yapraklı / bambu / palmiye / kuru ağaç dökmez
const DOKEN := {"sakura": Color(1.0, 0.74, 0.84), "momiji_big": Color(0.86, 0.27, 0.12), "maple_b": Color(0.86, 0.27, 0.12), "maple_a": Color(0.42, 0.62, 0.22),
	"broadleaf": Color(0.4, 0.6, 0.2), "mese": Color(0.38, 0.56, 0.2), "konoha_giant": Color(0.36, 0.56, 0.2), "giant_forest": Color(0.3, 0.48, 0.2), "konoha_young": Color(0.44, 0.64, 0.24), "willow": Color(0.56, 0.68, 0.28)}
static var yapraklar: Array = []   # [kök, taç yüksekliği, taç yarıçapı, renk, dönüşümler, kaba merkez, kaba yarıçap]
static func yaprak_kaydet(kok: Node3D, nm: String, ms: Array, xfs: Array) -> void:
	for d in DOKEN:
		if d in nm and not "carpet" in nm:
			var ab: AABB = (ms[0] as Mesh).get_aabb()
			var mr := Vector3.ZERO
			for x: Transform3D in xfs:
				mr += x.origin / float(xfs.size())
			var r := 0.0
			for x: Transform3D in xfs:
				r = maxf(r, x.origin.distance_to(mr))
			yapraklar.append([kok, ab.end.y * 0.72, minf(maxf(ab.size.x, ab.size.z) * 0.36, 9.0), DOKEN[d], xfs, mr, r])
			return


static func _coklu(m: Mesh, n: int, buf: PackedFloat32Array) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = n
	mm.buffer = buf
	return mm


## ağaç / bitki hücresi: tam model yakında, seyreltilmiş taç ortada, kesişen kart uzakta; gövde katı
func _agac(kok: Node3D, nm: String, ms: Array, xfs: Array, govdeli := true) -> MultiMeshInstance3D:   # uzak kartın düğümü (yoksa null)
	yaprak_kaydet(kok, nm, ms, xfs)
	var kart: MultiMeshInstance3D = null
	var o: Vector3 = (xfs[0] as Transform3D).origin
	var kucuk := _bas(nm, KUCUK)
	var uz: Mesh = null if kucuk else uzak(nm)
	var kat := [[ms[0], 0.0, 90.0]] if kucuk else [[ms[0], 0.0, 55.0], [ms[1], 55.0, 190.0 if uz else 3000.0]]
	if kucuk:
		kat.append([ms[1], 90.0, 260.0])
	if uz:
		kat.append([uz, 190.0, 3200.0])
	# yerler bir kez yazılır, aynı biçimi çizen katman ve gölge aynı çoklu örneği paylaşır (eskiden hücre başına 5 ayrı kopya)
	var buf := PackedFloat32Array()
	buf.resize(xfs.size() * 12)
	var bi := 0
	for x: Transform3D in xfs:
		var bs := x.basis
		buf[bi] = bs.x.x; buf[bi + 1] = bs.y.x; buf[bi + 2] = bs.z.x; buf[bi + 3] = x.origin.x - o.x
		buf[bi + 4] = bs.x.y; buf[bi + 5] = bs.y.y; buf[bi + 6] = bs.z.y; buf[bi + 7] = x.origin.y - o.y
		buf[bi + 8] = bs.x.z; buf[bi + 9] = bs.y.z; buf[bi + 10] = bs.z.z; buf[bi + 11] = x.origin.z - o.z
		bi += 12
	var mmler := {}
	for k in kat:
		if not mmler.has(k[0]):
			mmler[k[0]] = _coklu(k[0], xfs.size(), buf)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mmler[k[0]]
		# iki katman 8 m üst üste biner, pay (margin) yok: pay yeni doğan düğümde iki tarafı da kısıyor, 43-67 ve 178-202 m'de
		# kurulan ağaç hiçbir katmanda görünmüyordu
		mi.visibility_range_begin = maxf(k[1] - 8.0, 0.0)
		mi.visibility_range_end = k[2]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if kucuk or uz or k[1] > 60.0 or k[1] == 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		kok.add_child(mi)
		mi.global_position = o
		if uz and k[0] == uz:
			kart = mi
	var govde: StaticBody3D = null
	if not kucuk:   # gölge: kesişen karttan (yaprak kartı gölgesi 4 katmanda pahalı)
		if not mmler.has(ms[1]):
			mmler[ms[1]] = _coklu(ms[1], xfs.size(), buf)
		var mm2: MultiMesh = mmler[ms[1]]   # 2026-12-21 kullanıcı "ormanda gölgeler tuhaf": yakın gölge gerçek taçtan (çapraz kart yere karton leke düşürüyordu); uzak gölge aşağıda karttan
		var kati := govdeli and not nm.begins_with("flora_bambu")
		govde = StaticBody3D.new() if kati else null
		if kati:
			govde.add_to_group("agac_govde")   # Ctrl ile ağaçtan ağaca: gövde tepesi (dal çatalı) iniş noktası (branch_leap.gd)
			govde.collision_layer = 1
			govde.position = o if not kok.is_inside_tree() else kok.global_transform.affine_inverse() * o
		var bb: AABB = (ms[0] as Mesh).get_aabb()
		var rg := clampf(bb.size.y * 0.028, 0.18, 1.6)
		for i in (xfs.size() if kati else 0):
			var x: Transform3D = xfs[i]
			x.origin -= o
			var s: float = x.basis.get_scale().x
			var cs := CollisionShape3D.new()
			var cy := CylinderShape3D.new()
			cy.radius = rg * s
			cy.height = bb.size.y * 0.55 * s
			cs.shape = cy
			cs.position = x.origin + Vector3(0, cy.height * 0.5 - 0.5, 0)
			govde.add_child(cs)
			var dl: Array = load("res://scripts/world/flora_bl.gd").dallar(nm)
			if not dl.is_empty():   # dev ağacın dalları: üstünde koşulur, altından chakra ile tutunulur (gövde başına ayrı cisim: dalın dibi ondan bulunur)
				var ab := StaticBody3D.new()
				ab.collision_layer = 1
				ab.add_to_group("dal_govde")
				govde.add_child(ab)
				ab.position = x.origin
				for d in dl:
					var u: Vector3 = x.basis * (d[0] as Vector3)
					var v: Vector3 = x.basis * (d[1] as Vector3)
					var lc := CollisionShape3D.new()
					var kp := CapsuleShape3D.new()
					kp.radius = float(d[2]) * s
					kp.height = u.distance_to(v) + kp.radius * 2.0
					lc.shape = kp
					lc.set_meta("limb", true)
					var yy := (v - u).normalized()
					var xx := yy.cross(Vector3.UP).normalized()
					lc.transform = Transform3D(Basis(xx, yy, xx.cross(yy)), (u + v) * 0.5)
					ab.add_child(lc)
		if kati:
			kok.add_child(govde)   # şekilleri dolduktan sonra: sahnedeki gövdeye tek tek eklenince fizik gövdeyi her seferinde baştan kurar
			govde.global_position = o
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm2
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		g.visibility_range_end = 70.0 if uz else 55.0
		kok.add_child(g)
		g.global_position = o
		if uz:   # 70 m ötesi: gölge karttan (ağır taç 4 gölge katmanında ayrı ayrı çiziliyordu; o uzaklıkta leke biçimi seçilmez)
			var g3 := MultiMeshInstance3D.new()
			g3.multimesh = mmler[uz]
			g3.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			g3.visibility_range_begin = 70.0
			g3.visibility_range_end = 190.0
			kok.add_child(g3)
			g3.global_position = o
	TB.kaydet(kok, nm, ms, xfs, mmler.values(), govde, o, kucuk)   # vurulunca devrilir / yanar
	return kart


## dere şeridi + gölet: su yüzeyi, akıntı yönü köşe renginden; yürünür su kaydı parça parça
func _su(kok: Node3D, j: Dictionary) -> void:
	var s: Array = j.get("su", [])
	if s.size() > 2:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in s.size():
			var p := Vector3(s[i][0], s[i][2], s[i][1])
			var a: Array = s[maxi(i - 1, 0)]
			var c: Array = s[mini(i + 1, s.size() - 1)]
			var d := Vector2(c[0] - a[0], c[1] - a[1]).normalized()
			var g := float(s[i][3])
			var yon := Vector3(-d.y, 0, d.x)
			for w in [-1.0, 1.0]:
				st.set_color(Color(d.x * 0.5 + 0.5, d.y * 0.5 + 0.5, 1.0))
				st.set_normal(Vector3.UP)
				st.add_vertex(p + yon * g * w)
			if i > 0:
				var k := i * 2
				for q in [k - 2, k, k - 1, k - 1, k, k + 1]:   # üst yüz yukarı bakar: tersken su köpüksüz ve ışıksız koyu maviydi (köy ırmağıyla birleştiği yerde renk dikişi)
					st.add_index(q)
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = _su_mat(true)
		kok.add_child(mi)
		for i in range(1, s.size()):
			var a2 := Vector2(s[i - 1][0], s[i - 1][1])
			var b2 := Vector2(s[i][0], s[i][1])
			var d2 := b2 - a2
			Game.add_water(mi, (a2 + b2) * 0.5, Vector2(float(s[i][3]) * 2.0, d2.length() + 1.0), atan2(d2.x, d2.y), (float(s[i][2]) + float(s[i - 1][2])) * 0.5)
	if j.has("gol"):
		var g2: Array = j["gol"]
		var boy := Vector2(float(g2[3]) * 2.0, float(g2[4]) * 2.0)
		var kiyi: Array = g2[5] if g2.size() > 5 else []
		var m2 := MeshInstance3D.new()
		if bool(j.get("oval", false)):
			m2.mesh = _gol_mesh(boy * 0.5, kiyi)
		else:
			var pm := PlaneMesh.new()
			pm.size = boy
			pm.subdivide_width = 24
			pm.subdivide_depth = 24
			m2.mesh = pm
		m2.material_override = _su_mat(false)
		kok.add_child(m2)
		m2.global_position = Vector3(g2[0], float(g2[2]) - 0.03, g2[1])
		Game.add_water(m2, Vector2(g2[0], g2[1]), boy, 0.0, float(g2[2]) - 0.03, true, kiyi)


## Göl yüzeyi: oval, kıyısı gerçek su şekline göre (dikdörtgen yüzeyin köşeleri alçak çayırın üstüne taşıyordu; 2026-12-30)
static func _gol_mesh(r: Vector2, kiyi: Array) -> ArrayMesh:
	var n := 64
	var halka := clampi(int(maxf(r.x, r.y) / 5.0), 4, 24)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	st.set_uv(Vector2(0.5, 0.5))
	st.add_vertex(Vector3.ZERO)
	for h in range(1, halka + 1):
		for q in n:
			var a := TAU * q / n
			var c := cos(a)
			var s := sin(a)
			var l := float(h) / halka / sqrt((c / r.x) * (c / r.x) + (s / r.y) * (s / r.y)) * (float(kiyi[q * kiyi.size() / n]) if not kiyi.is_empty() else 1.0)
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0.5 + c * l / r.x * 0.5, 0.5 + s * l / r.y * 0.5))
			st.add_vertex(Vector3(c * l, 0.0, s * l))
	for q in n:
		var q2 := (q + 1) % n
		for i in [0, 1 + q, 1 + q2]:
			st.add_index(i)
		for h in range(1, halka):
			var a0 := 1 + (h - 1) * n
			for i in [a0 + q, a0 + n + q, a0 + n + q2, a0 + q, a0 + n + q2, a0 + q2]:
				st.add_index(i)
	return st.commit()


func _su_mat(akar: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/water_bl.gdshader")
	m.render_priority = -3   # önce su, sonra alçak sis, sonra saydam efektler
	var W := "res://assets/world_bl/water/"
	m.set_shader_parameter("wave_n", load(W + "water_wave_n.png"))
	m.set_shader_parameter("glint_tex", load(W + "water_glint.png"))
	m.set_shader_parameter("foam_tex", load(W + "water_foam.png"))
	m.set_shader_parameter("flow_tex", load(W + "water_flow.png"))
	m.set_shader_parameter("surface_displacement", 0.25)
	if akar:
		m.set_shader_parameter("flow", Vector2(0, 1.6))
		m.set_shader_parameter("flow_from_color", true)
	return m
