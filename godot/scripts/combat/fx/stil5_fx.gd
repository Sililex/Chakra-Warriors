extends Node3D
## Onaylı beş tekniğin görünüşü (stylized VFX dosyası kart 001, Suiryūdan, Doryūheki, Kangekiha, Hataryū). Oynanış burada YOK.
## at(): sahnede kendi kendine oynar ve biter.
const K := preload("res://scripts/combat/fx/fx_parca.gd")
const A := preload("res://scripts/combat/fx/akanebi_fx.gd")
const CIKIS := 0.45
const RENK := {
	"ates": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3)],
	"su": [Vector3(0.006, 0.040, 0.115), Vector3(0.012, 0.25, 0.42), Vector3(0.12, 0.78, 0.88), Vector3(1.9, 2.4, 2.4)]}
var id := ""
var t := 0.0
var S: Vector3
var H: Vector3
var d: Vector3
var B: Basis
var p := {}
var bir := {}
var yer := Callable()
var omur := 0.0
var o := {}


static func at(k: String, s: Vector3, h: Vector3, sure: float, bas := CIKIS, ek := {}) -> Node3D:
	var n: Node3D = load("res://scripts/combat/fx/stil5_fx.gd").new()
	preload("res://scripts/combat/fx/katon_v2/ortak.gd").sahne().add_child(n)
	n.o = ek
	n.kur(k, s, h, func(x: float, z: float) -> float: return Game.jutsu_floor_at(Vector3(x, s.y + 1.0, z)).y)
	n.t = bas
	n.omur = sure
	return n


func _process(dt: float) -> void:
	if omur <= 0.0:
		return
	ilerle(dt)
	if t >= omur:
		queue_free()


static func sekil(ad: String) -> Mesh:
	return K.mesh("stil5", ad)


static func mat(ad: String, o := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/stil5/%s.gdshader" % ad)
	for k in o:
		m.set_shader_parameter(k, o[k])
	return m


static func boya(r: String, o := {}) -> ShaderMaterial:
	var c: Array = RENK[r]
	return mat("boya", {"koyu": c[0], "orta": c[1], "acik": c[2], "uc_renk": c[3], "kopuk": 1.0 if r == "su" else 0.0}.merged(o))


func ekle(ad: String, sek: Mesh, m: Material, golge := false) -> MeshInstance3D:
	var i := K.parca(self, sek, m, golge)
	i.visible = false
	p[ad] = i
	return i


func ilk(ad: String, kos: bool) -> bool:
	if kos and not bir.has(ad):
		bir[ad] = true
		return true
	return false


func zemin(x: Vector3) -> Vector3:
	return Vector3(x.x, yer.call(x.x, x.z), x.z)


func kur(k: String, s: Vector3, h: Vector3, y: Callable) -> void:
	id = k
	S = s
	H = h
	yer = y
	d = Vector3(h.x - s.x, 0, h.z - s.z).normalized()
	B = Basis.looking_at(d, Vector3.UP)
	call("kur_" + id)


func ilerle(dt: float) -> void:
	t += dt
	call("oyna_" + id, t, dt)


# --- ATEŞ: Endan. Üç ayrı mermi, çentikleri farklı saat yönünde; isabette bir uzun iki kısa yaprak
func kur_katon_endan() -> void:
	for i in 3:
		var n := ekle("nar%d" % i, sekil("nar"), boya("ates", {"hiz": 1.4, "sik": 5.0, "yirt": 0.80, "kontrast": 1.7}))
		n.basis = B * Basis(Vector3.UP, [0.0, 0.5, -0.45][i])


func oyna_katon_endan(x: float, _dt: float) -> void:
	for i in 3:
		var w := x - CIKIS - i * 0.14
		var ad := "top%d" % i
		var hiz := 24.0
		var agiz := S + Vector3.UP * 1.42 + d * 0.45
		var son: Vector3 = H + Vector3.UP * [1.15, 1.35, 0.95][i] - d * 0.45
		var sure := agiz.distance_to(son) / hiz
		if ilk(ad, w >= 0.0):
			var top := A.top_kur([0.52, 0.44, 0.36][i])
			top.topla = 0.02
			top.isi.light_energy = 0.0
			add_child(top)
			top.global_basis = B * Basis(Vector3.BACK, i * TAU / 3.0)
			p[ad] = top
		if w >= 0.0 and w < sure:
			p[ad].global_position = agiz.lerp(son, w / sure)
		if ilk("v%d" % i, w >= sure):
			p[ad].queue_free()
			p["nar%d" % i].global_position = son
			K.sacil(self, A.mesh("kor"), A.boya("alev", {"tur": 1, "hiz": 2.0, "sik": 3.0}), {"n": 16, "omur": 0.55, "yon": d + Vector3.UP * 0.6, "ac": 60.0, "v0": 2.0, "v1": 7.0, "boy0": 0.10, "boy1": 0.30, "gy": -6.0, "alan": 0.2, "hizala": true}).global_position = son
		var c := w - sure
		var n: MeshInstance3D = p["nar%d" % i]
		n.visible = c >= 0.0 and c < 0.5
		if n.visible:
			var a := 1.0 - pow(1.0 - minf(1.0, c / 0.11), 3.0)
			n.scale = Vector3.ONE * [0.85, 0.70, 0.58][i] * (0.25 + 0.75 * a + 0.2 * c)
			n.set_instance_shader_parameter("acil", 0.2 + 1.1 * a)
			n.set_instance_shader_parameter("isi", 0.55 * (1.0 - minf(1.0, c / 0.10)))
			n.set_instance_shader_parameter("erime", smoothstep(0.12, 0.50, c))


# --- SU: Suiryūdan. Yerden çıkar; baş yolu çizer, gövde aynı yoldan gecikerek geçer
var yol := Curve3D.new()


func kur_suiton_suiryuudan() -> void:
	var a := zemin(S + d * 2.0)
	var y := d.cross(Vector3.UP)
	var u := Vector3.UP
	var N := [a - u * 1.2, a + u * 1.6 - y * 0.5, a + u * 3.7 - y * 1.7 + d * 0.6, a + u * 4.3 + d * 3.0 - y * 0.6, a + u * 3.0 + d * 5.4 + y * 1.3, H + u * 1.5 - d * 1.2]
	for i in N.size():
		var tg: Vector3 = (N[mini(i + 1, N.size() - 1)] - N[maxi(i - 1, 0)]) * 0.20
		yol.add_point(N[i], -tg, tg)
	var su := boya("su", {"bicak": 0.0, "yirt": 0.0, "sik": 6.0, "hiz": 1.2})
	var bas := Node3D.new()
	add_child(bas)
	p["bas"] = bas
	bas.visible = false
	var yp := boya("su", {"yirt": 0.55, "sik": 4.0, "hiz": 2.6})
	for q in [["ejder_bas", su], ["ejder_kas", yp], ["ejder_yele", yp], ["ejder_boynuz", boya("su", {"bicak": 0.0, "yirt": 0.0, "hiz": 0.4})]]:
		var m := K.parca(bas, sekil(q[0]), q[1])
		p[q[0]] = m
	var g := StandardMaterial3D.new()
	g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	g.albedo_color = Color(2.6, 2.7, 2.5)
	K.parca(bas, sekil("ejder_dis"), g)
	var z := g.duplicate()
	z.albedo_color = Color(3.4, 1.9, 0.25)
	K.parca(bas, sekil("ejder_goz"), z)
	bas.scale = Vector3.ONE * 0.62
	ekle("govde", ArrayMesh.new(), boya("su", {"uboy": 99.0, "bicak": 0.0, "yirt": 0.0, "sik": 6.0, "hiz": 1.4})).top_level = true
	ekle("sirt", ArrayMesh.new(), boya("su", {"uboy": 99.0, "bicak": 0.0, "yirt": 0.0, "sik": 3.0, "hiz": 2.0})).top_level = true
	ekle("perde", sekil("perde"), boya("su", {"bicak": 0.0, "yirt": 1.15, "sik": 13.0, "hiz": 0.9, "kontrast": 1.6})).basis = B
	ekle("halka", K.mesh("aotsubaki", "halka"), boya("su", {"bicak": 0.0, "yirt": 1.9, "sik": 30.0, "hiz": 0.9, "kontrast": 1.7}))


func _govde(b0: float, b1: float, ince: float) -> void:
	var n := 56
	var M := 14
	var V := PackedVector3Array()
	var NN := PackedVector3Array()
	var UU := PackedVector2Array()
	var I := PackedInt32Array()
	var V2 := PackedVector3Array()
	var N2 := PackedVector3Array()
	var U2 := PackedVector2Array()
	var I2 := PackedInt32Array()
	for i in n + 1:
		var l := lerpf(b1, b0, i / float(n))
		var c := yol.sample_baked(l, true)
		var f := (yol.sample_baked(l + 0.12, true) - yol.sample_baked(l - 0.12, true)).normalized()
		var s := f.cross(Vector3.UP if absf(f.y) < 0.97 else d).normalized()
		var h := s.cross(f)
		var k := i / float(n)
		var r := 0.50 * pow(1.0 - k, 0.45) * (0.88 + 0.12 * sin(l * 3.0 - t * 9.0)) * ince + 0.01
		for j in M + 1:
			var a := j / float(M) * TAU
			var q := s * cos(a) + h * sin(a)
			V.append(c + q * r)
			NN.append(q)
			UU.append(Vector2(l * 0.25, j / float(M)))
		var yk := (0.30 + 0.34 * absf(sin(l * 2.6))) * pow(1.0 - k, 0.4) * ince
		for j in 2:
			V2.append(c + h * (r * 0.8 + j * yk) - f * j * 0.35)
			N2.append(s)
			U2.append(Vector2(l * 0.4, j))
	for i in n:
		for j in M:
			var a := i * (M + 1) + j
			I.append_array([a, a + 1, a + M + 1, a + 1, a + M + 2, a + M + 1])
		var b := i * 2
		I2.append_array([b, b + 1, b + 2, b + 1, b + 3, b + 2])
	for q in [["govde", V, NN, UU, I], ["sirt", V2, N2, U2, I2]]:
		var ar := []
		ar.resize(Mesh.ARRAY_MAX)
		ar[Mesh.ARRAY_VERTEX] = q[1]
		ar[Mesh.ARRAY_NORMAL] = q[2]
		ar[Mesh.ARRAY_TEX_UV] = q[3]
		ar[Mesh.ARRAY_INDEX] = q[4]
		var me := ArrayMesh.new()
		me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
		p[q[0]].mesh = me
		p[q[0]].visible = true


func _damla(yr: Vector3, n: int, yn: Vector3, v: float) -> void:
	K.sacil(self, K.mesh("aotsubaki", "damla"), boya("su", {"bicak": 0.0, "yirt": 0.0, "hiz": 0.0}), {"n": n, "omur": 0.95, "yon": yn, "ac": 55.0, "v0": v * 0.35, "v1": v, "boy0": 0.10, "boy1": 0.42, "gy": -14.0, "alan": 0.5, "hizala": true}).global_position = yr


func oyna_suiton_suiryuudan(x: float, _dt: float) -> void:
	var kay := zemin(S + d * 2.0)
	var h: MeshInstance3D = p["halka"]
	var L := yol.get_baked_length()
	var w := clampf((x - CIKIS) / 1.05, 0.0, 1.0)
	var bl := L * (0.45 * w + 0.55 * w * w)
	var tem := CIKIS + 1.05
	if x < tem:      # kaynakta yer suyu kabarır
		var k := minf(1.0, x / CIKIS)
		h.visible = true
		h.global_position = kay + Vector3.UP * 0.05
		h.scale = Vector3(1, 0.55, 1) * (0.4 + 1.1 * k)
		h.set_instance_shader_parameter("erime", 0.30 + 0.70 * clampf((x - CIKIS - 0.1) / 0.4, 0.0, 1.0))
	if ilk("cik", x >= CIKIS):
		_damla(kay, 40, Vector3.UP, 8.0)
	var bas: Node3D = p["bas"]
	var c := x - tem
	bas.visible = x >= CIKIS and c < 0.09
	if x >= CIKIS and c < 0.55:
		var f := (yol.sample_baked(bl, true) - yol.sample_baked(maxf(0.0, bl - 0.25), true)).normalized()
		if f.length() > 0.5:
			var ez := clampf(c / 0.09, 0.0, 1.0)
			bas.global_basis = Basis.looking_at(f, Vector3.UP if absf(f.y) < 0.97 else -d) * Basis.from_scale(Vector3(1.0 + 0.5 * ez, 1.0 + 0.5 * ez, 1.0 - 0.6 * ez) * 0.62)
			bas.global_position = yol.sample_baked(bl, true)
		# kuyruk aynı boşluğa akar
		var kuy := maxf(0.0, bl - 8.0) if c < 0.0 else lerpf(maxf(0.0, L - 8.0), L - 0.05, clampf(c / 0.5, 0.0, 1.0))
		_govde(kuy, bl - (0.45 if c < 0.0 else 0.0), 1.0)
	else:
		p["govde"].visible = false
		p["sirt"].visible = false
	if ilk("vur", c >= 0.0):
		_damla(H + Vector3.UP, 60, Vector3.UP + d * 0.4, 11.0)
	var pe: MeshInstance3D = p["perde"]
	pe.visible = c >= 0.0 and c < 1.0
	if pe.visible:
		var a := 1.0 - pow(1.0 - minf(1.0, c / 0.26), 3.0)
		pe.global_position = zemin(H)
		pe.basis = B * Basis.from_scale(Vector3(0.35 + 0.65 * a, (0.3 + 0.7 * a) * (1.0 - 0.35 * smoothstep(0.4, 1.0, c)), 0.35 + 0.65 * a))
		pe.set_instance_shader_parameter("erime", smoothstep(0.22, 1.0, c))
		h.visible = true
		h.global_position = zemin(H) + Vector3.UP * 0.06
		h.scale = Vector3(1, 0.35, 1) * (0.8 + 2.4 * (1.0 - pow(1.0 - c, 3.0)))
		h.set_instance_shader_parameter("erime", 0.30 + 0.70 * smoothstep(0.0, 0.55, c))
	elif c > 0.0:
		h.visible = false


# --- TOPRAK: Doryūheki. Tek ağır blok; darbede yalnız köşe kırılır
func kur_doton_doryuheki() -> void:
	var o := zemin(S + d * 3.4)
	for q in ["duvar", "kose"]:
		var m := ekle(q, sekil(q), mat("kaya"), true)
		m.basis = B
		m.position = o
	var y := ekle("yildiz", sekil("yildiz"), mat("kaya"))
	var pm := PlaneMesh.new()
	pm.size = Vector2(8.5, 2.6)
	var ya := ekle("yarik", pm, K.boya("iwahiraki/yarik", {"cizgi": 1.0}))
	pm.size = Vector2(2.6, 8.5)
	ya.basis = B * Basis(Vector3.UP, PI * 0.5)
	ya.global_position = o + Vector3.UP * 0.07
	y.basis = B * Basis(Vector3.UP, 0.0)


func _tas(yr: Vector3, n: int, yn: Vector3, v: float, b := 0.5) -> void:
	K.sacil(self, sekil("parca"), mat("kaya"), {"n": n, "omur": 1.1, "yon": yn, "ac": 50.0, "v0": v * 0.35, "v1": v, "boy0": b * 0.3, "boy1": b, "gy": -17.0, "alan": 0.5, "egri": [Vector2(0, 1), Vector2(0.85, 1), Vector2(1, 0)]}).global_position = yr


func _toz(yr: Vector3, n: int, yn: Vector3) -> void:
	K.sacil(self, K.mesh("iwahiraki", "toz"), K.boya("iwahiraki/toz"), {"n": n, "omur": 0.8, "yon": yn, "ac": 70.0, "v0": 1.0, "v1": 4.0, "boy0": 0.18, "boy1": 0.55, "gy": 0.5, "fren": 5.0, "alan": 0.6, "egri": [Vector2(0, 0.3), Vector2(0.2, 1), Vector2(1, 0)]}).global_position = yr


func oyna_doton_doryuheki(x: float, _dt: float) -> void:
	var o := zemin(S + d * 3.4)
	var sag := B.x
	p["yarik"].visible = x > 0.12
	p["yarik"].set_instance_shader_parameter("sol", minf(1.0, x / 0.3) * (1.0 - smoothstep(2.6, 3.0, x)))
	p["yarik"].set_instance_shader_parameter("kor", 0.0)
	if ilk("on", x > 0.18):
		for i in 5:
			_tas(zemin(o + sag * (i - 2) * 1.3) + Vector3.UP * 0.1, 4, Vector3.UP, 4.0, 0.25)
	var w := clampf((x - CIKIS) / 0.42, 0.0, 1.0)
	var yk := 1.0 - pow(1.0 - w, 3.0) + 0.07 * sin(w * PI)
	var inis := smoothstep(2.45, 2.95, x)
	for q in ["duvar", "kose"]:
		p[q].visible = x >= CIKIS and (q == "duvar" or x < 1.6)
		p[q].position = o - Vector3.UP * (3.9 * (1.0 - yk) + 3.9 * inis)
	if ilk("kalk", x >= CIKIS + 0.06):
		for i in 5:
			_toz(zemin(o + sag * (i - 2) * 1.4 - d * -0.7) + Vector3.UP * 0.2, 4, Vector3.UP * 0.4 + d)
	if ilk("tepe", x >= CIKIS + 0.36):
		for i in 5:
			_tas(o + sag * (i - 2) * 1.2 + Vector3.UP * 3.0, 4, Vector3.UP, 4.5, 0.26)
	# darbe: karşıdan gelen kaya sağ üst köşeye
	var he := o + sag * 2.7 + Vector3.UP * 2.0 + d * 0.5
	if ilk("tas", x >= 1.25):
		var m := ekle("gelen", sekil("parca"), mat("kaya"), true)
		m.scale = Vector3.ONE * 1.7
	if p.has("gelen"):
		p["gelen"].visible = x < 1.6
		p["gelen"].global_position = (H + Vector3.UP * 1.6 + d * 2.0).lerp(he, clampf((x - 1.25) / 0.35, 0.0, 1.0))
		p["gelen"].rotation = Vector3(x * 9.0, x * 5.0, 0)
	if ilk("kir", x >= 1.6):
		_tas(he, 26, -d + Vector3.UP * 0.7, 8.0, 0.75)
		_toz(he, 9, -d)
	p["yildiz"].visible = x >= 1.6 and x < 2.5
	p["yildiz"].global_position = he - sag * 0.55 - d * 0.42
	p["yildiz"].set_instance_shader_parameter("sicak", 0.0)
	if ilk("in", x >= 2.5):
		for i in 5:
			_toz(zemin(o + sag * (i - 2) * 1.4) + Vector3.UP * 0.2, 4, Vector3.UP)


# --- YILDIRIM: Kangekiha. Yerde yelpaze gibi ilerleyen üç dallı ana kanal; temasta yukarı açılan çatallar
func kur_raiton_kangekiha() -> void:
	for i in 3:
		var m := ekle("k%d" % i, sekil("egrelti"), mat("simsek"))
		m.basis = B * Basis(Vector3.UP, [0.0, 0.30, -0.30][i] * float(o.get("ac", 1.0))) * Basis.from_scale(Vector3(1.0, 1.0, S.distance_to(H) / 9.3 * [1.0, 0.92, 0.95][i]))
		m.global_position = zemin(S + d * 0.7) + Vector3.UP * 0.12
	ekle("ac", sekil("acilim"), mat("simsek")).scale = Vector3.ONE * 0.95
	p["isik"] = K.isik(self, Color(0.35, 0.65, 1.0), 0.0, 9.0)
	p["isik"].global_position = H + Vector3.UP * 1.2


func oyna_raiton_kangekiha(x: float, _dt: float) -> void:
	var w := x - CIKIS
	for i in 3:
		var m: MeshInstance3D = p["k%d" % i]
		var g := w - i * 0.045
		m.visible = x > 0.15 and g < 0.75
		var ac := 0.09 * smoothstep(0.15, CIKIS, x) if g < 0.0 else 0.09 + 0.95 * minf(1.0, g / float(o.get("sure", 0.24)))
		m.set_instance_shader_parameter("acil", ac)
		m.set_instance_shader_parameter("kok", smoothstep(0.22, 0.72, g) * 1.05)
		m.set_instance_shader_parameter("guc", 1.0 + 0.35 * exp(-maxf(0.0, g) * 9.0))
	var c := w - 0.24
	var a: MeshInstance3D = p["ac"]
	a.visible = c >= 0.0 and c < 0.62 and not o.has("temassiz")
	a.global_position = zemin(H) + Vector3.UP * 0.05
	a.set_instance_shader_parameter("acil", minf(1.05, c / 0.12))
	a.set_instance_shader_parameter("kok", smoothstep(0.16, 0.60, c) * 1.05)
	a.set_instance_shader_parameter("guc", 1.45 - 0.6 * minf(1.0, c / 0.3))
	p["isik"].light_energy = 9.0 * exp(-c * 7.0) if c >= 0.0 and not o.has("temassiz") else 0.0


# --- RÜZGÂR: Hataryū. Kökleri farklı yükseklikte beş uzun şerit; hedefte uç aşağı kıvrılır
func kur_futon_hata_ryu() -> void:
	for i in 5:
		ekle("s%d" % i, _serit(i), mat("serit"))


func _serit(i: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 90
	var m := 8
	var L := S.distance_to(H) + 1.2
	var x0: float = [-1.5, -0.75, 0.0, 0.8, 1.55][i]
	var y0: float = [0.55, 1.75, 1.05, 2.25, 0.8][i]
	var W: float = [1.35, 1.05, 1.75, 1.15, 1.45][i]
	for a in n + 1:
		var u := a / float(n)
		var kv := smoothstep(0.76, 1.0, u)
		for b in m + 1:
			var v := b / float(m) - 0.5
			var fz := u * 10.0 + i * 1.7
			var bur: float = 0.55 * sin(fz * 0.7) + [0.5, -0.4, 0.2, -0.6, 0.4][i]
			var w := W * (0.35 + 0.65 * sin(PI * clampf(u * 1.05, 0.0, 1.0)))
			var q := Vector3(x0 * (1.0 + float(o.get("yay", -0.55)) * u) + 0.32 * sin(fz), y0 + 0.36 * cos(fz * 0.9) * (1.0 - kv) + 0.5 * sin(PI * u) - kv * kv * (y0 - 0.2), -0.8 - (L - 0.8) * u + 0.9 * kv * kv)
			q += Vector3(cos(bur), sin(bur), 0) * v * w
			st.set_uv(Vector2(u, v + 0.5))
			st.add_vertex(Basis(B) * q + S)
	for a in n:
		for b in m:
			var k := a * (m + 1) + b
			for z in [k, k + m + 1, k + 1, k + 1, k + m + 1, k + m + 2]:
				st.add_index(z)
	return st.commit()


func oyna_futon_hata_ryu(x: float, _dt: float) -> void:
	for i in 5:
		var g: float = x - CIKIS - [0.05, 0.02, 0.0, 0.07, 0.10][i]
		var m: MeshInstance3D = p["s%d" % i]
		m.visible = x > 0.12 and g < 1.15
		var on := 0.10 * smoothstep(0.12, CIKIS, x) if g < 0.0 else 0.10 + 0.95 * (1.0 - pow(1.0 - minf(1.0, g / 0.42), 1.5))
		m.set_instance_shader_parameter("acil", on)
		m.set_instance_shader_parameter("kok", smoothstep(0.40, 1.15, g) * 1.05)
	if not o.has("temassiz"):
		_ruzgar_toz(x)


func _ruzgar_toz(x: float) -> void:
	if ilk("toz", x >= CIKIS + 0.38):
		K.sacil(self, K.mesh("usuginu", "tuy"), boya("su", {"koyu": Vector3(0.20, 0.13, 0.08), "orta": Vector3(0.45, 0.31, 0.18), "acik": Vector3(0.7, 0.52, 0.33), "uc_renk": Vector3(0.8, 0.65, 0.45), "bicak": 0.0, "yirt": 0.0}), {"n": 34, "omur": 0.8, "yon": d + Vector3.UP * 0.3, "ac": 85.0, "v0": 2.5, "v1": 7.5, "boy0": 0.15, "boy1": 0.5, "gy": -1.0, "fren": 5.0, "alan": 0.5, "hizala": true}).global_position = zemin(H) + Vector3.UP * 0.2


# --- oyundaki tek tek temaslar
func kur_nar() -> void:
	var n := ekle("nar", sekil("nar"), boya("ates", {"hiz": 1.4, "sik": 5.0, "yirt": 0.80, "kontrast": 1.7}))
	n.basis = B * Basis(Vector3.UP, float(o.get("don", 0.0)))
	n.position = S
	p["isik"] = K.isik(self, Color(1.0, 0.52, 0.22), 0.0, 9.0 * float(o.get("boy", 1.0)))
	p["isik"].position = S + Vector3.UP * 0.6
	K.sacil(self, A.mesh("kor"), A.boya("alev", {"tur": 1, "hiz": 2.0, "sik": 3.0}), {"n": 16, "omur": 0.55, "yon": d + Vector3.UP * 0.6, "ac": 60.0, "v0": 2.0, "v1": 7.0, "boy0": 0.10, "boy1": 0.30, "gy": -6.0, "hizala": true}).global_position = S


func oyna_nar(c: float, _dt: float) -> void:
	var n: MeshInstance3D = p["nar"]
	n.visible = c < 0.5
	var a := 1.0 - pow(1.0 - minf(1.0, c / 0.11), 3.0)
	n.scale = Vector3.ONE * float(o.get("boy", 1.0)) * (0.25 + 0.75 * a + 0.2 * c)
	n.set_instance_shader_parameter("acil", 0.2 + 1.1 * a)
	n.set_instance_shader_parameter("isi", 0.55 * (1.0 - minf(1.0, c / 0.10)))
	n.set_instance_shader_parameter("erime", smoothstep(0.12, 0.50, c))
	p["isik"].light_energy = 5.0 * exp(-c * 8.0)


func kur_catal() -> void:
	ekle("ac", sekil("acilim"), mat("simsek")).scale = Vector3.ONE * 0.95
	p["ac"].global_position = S + Vector3.UP * 0.05
	p["ac"].rotation.y = randf() * TAU
	p["isik"] = K.isik(self, Color(0.35, 0.65, 1.0), 9.0, 9.0)
	p["isik"].global_position = S + Vector3.UP * 1.2


func oyna_catal(c: float, _dt: float) -> void:
	var a: MeshInstance3D = p["ac"]
	a.visible = c < 0.62
	a.set_instance_shader_parameter("acil", minf(1.05, c / 0.12))
	a.set_instance_shader_parameter("kok", smoothstep(0.16, 0.60, c) * 1.05)
	a.set_instance_shader_parameter("guc", 1.45 - 0.6 * minf(1.0, c / 0.3))
	p["isik"].light_energy = 9.0 * exp(-c * 7.0)


## Ejder başı (yerel -Z ileri), ölçek 1 = 2.8 m uzunluk
static func ejder_bas(us: Node3D) -> void:
	var su := boya("su", {"bicak": 0.0, "yirt": 0.0, "sik": 6.0, "hiz": 1.2})
	var yp := boya("su", {"yirt": 0.55, "sik": 4.0, "hiz": 2.6})
	for q in [["ejder_bas", su], ["ejder_kas", yp], ["ejder_yele", yp], ["ejder_boynuz", boya("su", {"bicak": 0.0, "yirt": 0.0, "hiz": 0.4})]]:
		K.parca(us, sekil(q[0]), q[1])
	for q in [["ejder_dis", Color(2.6, 2.7, 2.5)], ["ejder_goz", Color(3.4, 1.9, 0.25)]]:
		var g := StandardMaterial3D.new()
		g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		g.albedo_color = q[1]
		K.parca(us, sekil(q[0]), g)


## Düz gövde (0 = boyun, +Z = kuyruk): gölgelendirici başın geçtiği yola büker
static var _gv: ArrayMesh = null
static func ejder_govde(uz: float) -> ArrayMesh:
	if _gv:
		return _gv
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 120
	var M := 36   # 14 kenar yakından köşeli boru gibi duruyordu
	for i in n + 1:
		var k := i / float(n)
		var r := 0.86 * pow(1.0 - k, 0.45) * (0.90 + 0.10 * sin(k * uz * 1.7)) + 0.01
		for j in M + 1:
			var a := j / float(M) * TAU
			st.set_normal(Vector3(cos(a), sin(a), 0))
			st.set_uv(Vector2(9.0 - k * uz * 0.16, j / float(M)))
			st.add_vertex(Vector3(cos(a) * r, sin(a) * r, k * uz))
	for i in n:
		for j in M:
			var a := i * (M + 1) + j
			for q in [a, a + 1, a + M + 1, a + 1, a + M + 2, a + M + 1]:
				st.add_index(q)
	var b := (n + 1) * (M + 1)
	for i in n + 1:
		var k := i / float(n)
		var r := 0.86 * pow(1.0 - k, 0.45)
		for j in 2:
			st.set_normal(Vector3(1, 0, 0))
			st.set_uv(Vector2(9.0 - k * uz * 0.24, j))
			st.add_vertex(Vector3(0, r * 0.75 + j * (0.45 + 0.55 * absf(sin(k * uz * 1.5))) * pow(1.0 - k, 0.4), k * uz + j * 0.5))
	for i in n:
		for q in [0, 1, 2, 1, 3, 2]:
			st.add_index(b + i * 2 + q)
	_gv = st.commit()
	return _gv


## Doryūheki yüzü, 12 x 7 m'lik savunma alanına ölçekli; çarpışma da bu şekilden çıkar
const DUVAR := Vector3(1.72, 2.05, 1.55)


static func duvar(us: Node3D) -> void:
	for q in ["duvar", "kose"]:
		var m := K.parca(us, sekil(q), mat("kaya"), true)
		m.scale = DUVAR
		m.position = Vector3(-0.35 * DUVAR.x, 0.35, 0)


static func duvar_carpisma(wk: float) -> Array:
	var c := []
	for q in ["duvar", "kose"]:
		var P := PackedVector3Array()
		for v in sekil(q).get_faces():
			P.append((v * DUVAR + Vector3(-0.35 * DUVAR.x, 0.35, 0)) * wk)
		var sh := ConvexPolygonShape3D.new()
		var seyrek := {}
		for v in P:
			seyrek[v.snapped(Vector3.ONE * 0.02)] = true
		sh.points = PackedVector3Array(seyrek.keys())
		c.append(sh)
	return c
