extends "res://scripts/combat/suna_garasu.gd"
## 4-10 kuyruklu Chakra ve Bağ modlarının ORTAK iskeleti (oyuncu + düşman): kuyruk çizgileri, bedene oturan parçalar, vuruş evreleri,
## yerde kalan izler. Her modun kendi görünüşü ve vuruşu kendi betiğindedir (enko, hakujo, shabon, rinpun, gyuma, kinen, shinju).
## Kuyruk ve baş örgüleri onaylı Blender tasarımından gelir (assets/fx_bl/kmod; _tmp/mod/aktar.py).

const NP := 12
const SINIF := {"son_goku": "Enko", "kokuo": "Hakujo", "saiken": "Shabon", "chomei": "Rinpun", "gyuki": "Gyuma", "kurama": "Kinen", "jubi": "Shinju"}
static var _parca_on := {}     # giysi anahtarı -> [[örgü, boya adı]...]
var T_VUR := 0.26             # bırakınca vuruşa kadar
var T_TUT := 0.5              # vuruş pozunda kalış
var yol := PackedVector3Array()   # dinlenme çizgileri (dibe göre, +Z ön)
var kp: Array = []            # her kuyruğun şimdiki 12 noktası (tablo uzayı)
var kmat: Array = []          # kuyruk boyaları
var pmat := {}                # ad -> boya (katı parçalar)
var isikcik: OmniLight3D
var kosma := 0.0
var kurban = null             # vuruşun hedefi


func _init() -> void:
	np4 = NP


static func kurm(model, durum: Dictionary, tier: int, bid: String) -> void:
	var g = LazyFx.g(BARY_SINIF.get(bid, SINIF.get(bid, "")) if tier == 3 else SINIF[bid]).new()
	g.set_meta("garasu", true)   # ortak tuş / düşman kodu bununla bulur
	g.m = model
	g.kademe = tier
	g.st = durum
	var n: Node = model.get_parent()
	while n != null and not n.is_in_group("fighters"):
		n = n.get_parent()
	g.who = n as Node3D
	model.add_child(g)
	(durum["nodes"] as Array).append(g)
	if tier == 3:
		g.bary_yap(bid)
	else:
		g._yap()


## Kombosu olan modlar: 4-10 bu dosyadan, 1-3 kendi betiklerinden
static func kombolu(b: String) -> bool:
	return SINIF.has(b) or b in ["shukaku", "matatabi", "isobu"]


static func orgu(ad: String) -> ArrayMesh:
	return load("res://assets/fx_bl/kmod/%s.res" % ad)


static func boya(ad: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/%s.gdshader" % ad)
	return s


func parca(tur: int, kuy := false) -> ShaderMaterial:
	var s := boya("kmod_parca")
	s.set_shader_parameter("tur", tur)
	s.set_shader_parameter("kuy", kuy)
	if kuy:
		kmat.append(s)
	else:
		pmat[str(tur)] = s
	return s


# ------------------------------------------------------------------ kurulum
func _ortu(tur: int, kumas: Vector3, kenar: Vector3, kenar_g: float, ic: Color, dis: Color, goz: Color, hale_guc := 0.32) -> Array:
	var CL = LazyFx.g("CloakLook")
	var nodes: Array = st["nodes"]
	beden = boya("kmod_beden")
	for q in [["tur", tur], ["kumas", kumas], ["kenar", kenar], ["kenar_g", kenar_g], ["head_cut", CL._rest(m, "Neck").origin.y + 0.05], ["bel", CL._rest(m, "Hips").origin.y], ["boyun", CL._rest(m, "Neck").origin.y]]:
		beden.set_shader_parameter(q[0], q[1])
	sik = beden.duplicate()
	sik.set_shader_parameter("ort", 0.97)
	var derili: Array = []
	for c in m.skel.get_children():
		if c is MeshInstance3D and c.skin != null and c.visible and c.mesh is ArrayMesh and c != m.get("face_mi") and not nodes.has(c) and not String(c.name).to_lower().contains("hair"):
			derili.append(c)
	for c in derili:
		var cm := MeshInstance3D.new()
		cm.mesh = CL._rest_mesh(c.mesh)
		m.skel.add_child(cm)
		cm.skin = c.skin
		cm.skeleton = cm.get_path_to(m.skel)
		cm.material_override = sik if String(c.name).begins_with("RigidMerge") or c == m.get("body_mesh") else beden
		cm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodes.append(cm)
	_dip_olc(derili)
	dip.y = 0.05
	_hale(derili, ic, dis, goz, goz)
	hale[0].set_shader_parameter("guc", hale_guc)
	var sb: ShaderMaterial = beden.duplicate()
	sb.set_shader_parameter("sac", 1.0)
	sb.set_shader_parameter("head_cut", 99.0)
	sb.set_shader_parameter("grow", 0.003)
	CL._tint_hair(m, st, sb)
	pmat["sac"] = sb
	pmat["beden"] = beden
	pmat["sik"] = sik
	isikcik = OmniLight3D.new()
	isikcik.light_color = ic
	isikcik.omni_range = 4.0
	isikcik.position = Vector3(0, 1.0, 0.7)
	add_child(isikcik)
	return derili


## Kuyruk örgüleri: [örgü adı, boya]
func _kuyruklar(ler: Array) -> void:
	yol = orgu(ler[0][0]).get_meta("yol")
	NT = yol.size() / NP
	for k in NT:
		kp.append(yol.slice(k * NP, (k + 1) * NP))
		ham4.append(PackedVector3Array())
	for q in ler:
		var mi := MeshInstance3D.new()
		mi.mesh = orgu(q[0])
		mi.material_override = q[1]
		mi.custom_aabb = AABB(Vector3(-4, -3, -7), Vector3(8, 8, 11))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)


func _basa(ad: String, mat: Material, in_ := 0.0) -> void:
	LazyFx.g("CloakLook")._on(m, st["nodes"], "Head", orgu(ad), Transform3D(Basis.IDENTITY, m._head_center() - Vector3(0, in_, 0)), mat)


func _kemige(kemik: String, ad: String, xf: Transform3D, mat: Material) -> MeshInstance3D:
	return LazyFx.g("CloakLook")._on(m, st["nodes"], kemik, orgu(ad), xf, mat)


## Giysinin gerçek yüzeyine oturan parçalar (plaka, lif, tutam, kök): iş parçacığında kurulur, aynı giyside önbellekten gelir
func _yuzeye(derili: Array) -> void:
	if derili.is_empty():
		return
	var CL = LazyFx.g("CloakLook")
	var ana = derili[0]
	for src in derili:
		if src.skin.get_bind_count() > ana.skin.get_bind_count():
			ana = src
	var bag := {}
	for b in ana.skin.get_bind_count():
		bag[_bag_ad(ana, b)] = b
	var zkey := "%s/" % get_script().resource_path
	var yuz: Array = []
	for src in derili:
		zkey += "%d/" % src.mesh.get_instance_id()
	if _parca_on.has(zkey):
		_derile4(ana, _parca_on[zkey])
		return
	for src in derili:
		var cev := PackedInt32Array()   # bu parçanın kemik sırası -> ana derinin sırası
		var bol := PackedInt32Array()   # bölge: 1 göğüs 2 bel 3 üst kol 4 ön kol 5 baldır 6 uyluk 0 öbür
		for b in src.skin.get_bind_count():
			var bn := _bag_ad(src, b)
			cev.append(int(bag.get(bn, bag.get("Hips", 0))))
			bol.append(1 if bn in ["UpperChest", "Chest"] or bn.ends_with("Shoulder") else 2 if bn in ["Spine", "Hips"] else 3 if bn.ends_with("UpperArm") else 4 if bn.ends_with("LowerArm") else 5 if bn.ends_with("LowerLeg") else 6 if bn.ends_with("UpperLeg") else 0)
		for si in src.mesh.get_surface_count():
			var ar: Array = src.mesh.surface_get_arrays(si)
			if ar[Mesh.ARRAY_BONES] != null and ar[Mesh.ARRAY_NORMAL] != null:
				yuz.append([ar[Mesh.ARRAY_VERTEX], ar[Mesh.ARRAY_NORMAL], ar[Mesh.ARRAY_BONES], ar[Mesh.ARRAY_WEIGHTS], cev, bol])
	var yer := {}
	for bn in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightLowerLeg", "RightFoot", "LeftLowerLeg", "LeftFoot"]:
		yer[bn] = CL._rest(m, bn).origin
	var ben: WeakRef = weakref(self)
	var as_: WeakRef = weakref(ana)
	var sc: GDScript = get_script()
	WorkerThreadPool.add_task(func():
		var Y := Yuzey.new()
		Y.kur(yuz)
		var son: Array = sc._parca_is(Y, yer)
		(func():
			var L: Array = []
			for q in son:
				var am := _orgu4(q[0])
				if am != null:
					L.append([am, q[1]])
			if _parca_on.size() > 40:
				_parca_on.clear()
			_parca_on[zkey] = L
			var g = ben.get_ref()
			if as_.get_ref() != null and g != null and not g.is_queued_for_deletion():
				g._derile4(as_.get_ref(), L)).call_deferred())


func _bag_ad(src: MeshInstance3D, b: int) -> String:
	var bn := String(src.skin.get_bind_name(b))
	return m.skel.get_bone_name(src.skin.get_bind_bone(b)) if bn == "" and src.skin.get_bind_bone(b) >= 0 else bn


func _derile4(src: MeshInstance3D, L: Array) -> void:
	for q in L:
		var mi := MeshInstance3D.new()
		mi.mesh = q[0]
		m.skel.add_child(mi)
		mi.skin = src.skin
		mi.skeleton = mi.get_path_to(m.skel)
		mi.material_override = pmat[q[1]]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(st["nodes"] as Array).append(mi)


static func _parca_is(_Y, _yer: Dictionary) -> Array:   # modun kendi betiği doldurur: [[D, boya adı]...]
	return []


# ------------------------------------------------------------------ örgü araçları (iş parçacığında)
static func yeni() -> Array:
	return [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array(), PackedFloat32Array(), PackedInt32Array()]


static func _orgu4(D: Array) -> ArrayMesh:
	if (D[0] as PackedVector3Array).is_empty():
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = D[0]
	a[Mesh.ARRAY_NORMAL] = D[1]
	a[Mesh.ARRAY_COLOR] = D[2]
	if not (D[3] as PackedInt32Array).is_empty():
		a[Mesh.ARRAY_BONES] = D[3]
		a[Mesh.ARRAY_WEIGHTS] = D[4]
	a[Mesh.ARRAY_INDEX] = D[5]
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return am


## Izgara: G satır satır noktalar, K renkler, B her satırın kemikleri (Yuzey sırası; -1: derisiz)
static func izgara(D: Array, Y, G: Array, K: Array, B: PackedInt32Array, kapali: bool) -> void:
	var n := G.size()
	var w: int = (G[0] as PackedVector3Array).size()
	var o: int = (D[0] as PackedVector3Array).size()
	for i in n:
		var g: PackedVector3Array = G[i]
		var g0: PackedVector3Array = G[maxi(i - 1, 0)]
		var g1: PackedVector3Array = G[mini(i + 1, n - 1)]
		for j in w:
			var j0 := (j + w - 1) % w if kapali else maxi(j - 1, 0)
			var j1 := (j + 1) % w if kapali else mini(j + 1, w - 1)
			var nr := (g[j1] - g[j0]).cross(g1[j] - g0[j])
			D[0].append(g[j])
			D[1].append(nr.normalized() if nr.length_squared() > 1e-14 else Vector3.UP)
			D[2].append(K[i][j])
			if Y != null:
				var b := B[i] * 4
				for x in 4:
					D[3].append(Y.B[b + x])
					D[4].append(Y.W[b + x])
	for i in n - 1:
		for j in (w if kapali else w - 1):
			var a := o + i * w + j
			var b := o + i * w + (j + 1) % w
			for k in [a, a + w, b, b, a + w, b + w]:
				D[5].append(k)


## Yüzeye oturan plaka: p üstünde, n dışa, asagi uzunluk yönü; kenarı ışıklı (K.g), sırtı kabarık
static func plak(D: Array, Y, p: Vector3, n: Vector3, asagi: Vector3, boy: float, en: float, kalk: float, ton: float, isi_: float, siv := 2.4) -> void:
	n = n.normalized()
	var s0: float = Y.isin(p, n, 0.26)
	if s0 < 0.0:
		return
	var o := p + n * s0
	var kb: int = Y.yakin(o)
	if kb < 0:
		return
	var a := (asagi - n * asagi.dot(n)).normalized()
	var e := n.cross(a)
	var G: Array = []
	var K: Array = []
	var B := PackedInt32Array()
	for i in 8:
		var u := i / 7.0 * 2.0 - 1.0
		var g := 1.0 - pow(maxf(0.0, u), siv) * 0.97 - pow(maxf(0.0, -u), 4.0) * 0.35
		var r := PackedVector3Array()
		var c := PackedColorArray()
		for j in 7:
			var w := j / 6.0 * 2.0 - 1.0
			var y := o + a * (u * boy) + e * (w * en * g)
			var h: float = Y.isin(y - n * 0.05, n, 0.10)
			h = clampf(h - 0.05, -0.03, 0.03) if h >= 0.0 else -0.012
			var kn := maxf(absf(w), absf(u))
			r.append(y + n * (h * 0.75 + 0.008 + (0.013 + kalk * (u + 1.0) / 2.0) * (1.0 - pow(kn, 6.0) * 0.85) + 0.006 * (1.0 - w * w)))
			c.append(Color(u * 0.5 + 0.5, isi_ * maxf(0.0, (kn - 0.72) / 0.28), ton))
		G.append(r)
		K.append(c)
		B.append(kb)
	izgara(D, Y, G, K, B, false)


## Yüzeyde yürüyen şerit (kas lifi, kök, mühür çizgisi). kes: 0 yassı şerit, 1 boğumlu kök
static func serit(D: Array, Y, i0: int, d: Vector3, uz: float, gen: float, ton: float, kes: int, sap := 0.0, tohum := 0.0) -> void:
	var p: Vector3 = Y.V[i0]
	var n: Vector3 = Y.N[i0]
	d = (d - n * d.dot(n)).normalized()
	var L := PackedVector3Array()
	var NN := PackedVector3Array()
	var B := PackedInt32Array()
	var ad := 0.016
	var dn := 0.0
	var k0 := i0
	for q in int(uz / ad):
		L.append(p)
		NN.append(n)
		B.append(k0)
		if sap > 0.0:
			dn = dn * 0.8 + sin(q * 0.9 + tohum * 7.0) * sap
			d = d.rotated(n, dn)
		var y := p + d * ad
		var k: int = Y.yakin(y)
		if k < 0:
			break
		var n2: Vector3 = Y.N[k]
		if n2.dot(n) < 0.1:
			break
		y -= n * clampf((y - (Y.V[k] as Vector3)).dot(n2), -0.012, 0.012)
		n = (n * 0.6 + n2 * 0.4).normalized()
		d = (d - n * d.dot(n)).normalized()
		p = y
		k0 = k
	var s := L.size()
	if s < 5:
		return
	for _t in 2:
		for i in range(1, s - 1):
			L[i] = (L[i - 1] + L[i] * 2.0 + L[i + 1]) / 4.0
	var G: Array = []
	var K: Array = []
	for i in s:
		var t := i / float(s - 1)
		var T := (L[mini(i + 1, s - 1)] - L[maxi(i - 1, 0)]).normalized()
		var e := NN[i].cross(T).normalized()
		var r := PackedVector3Array()
		var c := PackedColorArray()
		if kes == 0:
			var g := gen * pow(sin(PI * (0.04 + 0.92 * t)), 0.5)
			for j in 5:
				var w := j / 2.0 - 1.0
				r.append(L[i] + e * w * g + NN[i] * ((1.0 - w * w) * g * 0.80 + 0.003))
				c.append(Color(t, 0.16 if absf(w) > 0.9 else 0.0, ton * (1.0 - 0.75 * w * w)))
		else:
			var g := gen * (1.0 - 0.65 * t) * minf(1.0, (1.0 - t) * 8.0 + 0.05) * (1.0 + 0.22 * maxf(0.0, sin(t * 19.0 + tohum)))
			for j in 7:
				var a := j * TAU / 7.0
				var y := sin(a * 3.0 + t * 5.0 + tohum)
				r.append(L[i] + NN[i] * gen * 0.35 + (e * cos(a) + NN[i] * sin(a)) * g * (1.0 + 0.16 * y))
				c.append(Color(t, clampf(-y - 0.8, 0.0, 0.2) * 3.0, clampf(0.60 + 0.30 * y, 0.0, 1.0)))
		G.append(r)
		K.append(c)
	izgara(D, Y, G, K, B, kes == 1)


## Tutam / alev dili: yüzeyden çıkan, kıvrılan sivri tel
static func tutam(D: Array, Y, i: int, d: Vector3, kiv: Vector3, uz: float, gen: float, isi_: float, rast: float, nb: int, nw: int, yas: float) -> void:
	var n: Vector3 = Y.N[i]
	d = d.normalized()
	var e := d.cross(kiv + Vector3(0.0001, 0, 0)).normalized()
	var h := e.cross(d)
	var G: Array = []
	var K: Array = []
	var B := PackedInt32Array()
	for j in nb + 1:
		var t := j / float(nb)
		var o: Vector3 = (Y.V[i] as Vector3) - n * 0.004 + d * uz * t + kiv * uz * t * t + e * sin(t * 5.0 + rast * TAU) * uz * 0.12 * t
		var g := gen * pow(sin(PI * clampf(0.20 + 0.80 * t, 0.0, 1.0)), 0.8) * (1.0 - pow(t, 5.0)) + 0.0004
		var r := PackedVector3Array()
		var c := PackedColorArray()
		for w in nw:
			var a := w * TAU / nw
			r.append(o + e * cos(a) * g + h * sin(a) * g * yas)
			c.append(Color(t, isi_, rast))
		G.append(r)
		K.append(c)
		B.append(i)
	izgara(D, Y, G, K, B, true)


## Serbest boynuz / diken (kemiği i noktasından)
static func diken(D: Array, Y, i: int, p: Vector3, d: Vector3, kiv: Vector3, uz: float, gen: float, ton: float) -> void:
	d = d.normalized()
	var e := d.cross(Vector3(0.3, 0.2, 0.9)).normalized()
	var h := e.cross(d)
	var G: Array = []
	var K: Array = []
	var B := PackedInt32Array()
	for j in 7:
		var t := j / 6.0
		var r := PackedVector3Array()
		var c := PackedColorArray()
		for w in 7:
			var a := w * TAU / 7.0
			r.append(p + d * uz * t + kiv * uz * t * t + (e * cos(a) + h * sin(a)) * (gen * pow(1.0 - t, 0.7) + 0.0004))
			c.append(Color(t, 0, ton))
		G.append(r)
		K.append(c)
		B.append(i)
	izgara(D, Y, G, K, B, true)


## Kol ve baldırda sıra sıra plaka yerleri: f(yan, bölge, dip, eksen)
static func uzuvlar(yer: Dictionary) -> Array:
	var R: Array = []
	for sd in ["Right", "Left"]:
		var y := signf((yer[sd + "UpperArm"] as Vector3).x)
		R.append([y, yer[sd + "UpperArm"], yer[sd + "LowerArm"] - yer[sd + "UpperArm"], yer[sd + "LowerArm"], yer[sd + "Hand"] - yer[sd + "LowerArm"], yer[sd + "LowerLeg"], yer[sd + "Foot"] - yer[sd + "LowerLeg"]])
	return R


## Giysinin dış yüzeyi: göz göz (1,8 cm) örneklenmiş köşeler; en yakın köşe, dıştan ışın, rastgele nokta
class Yuzey extends RefCounted:
	const HC := 0.018
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var B := PackedInt32Array()
	var W := PackedFloat32Array()
	var bolge := PackedInt32Array()
	var goz := {}
	var r := RandomNumberGenerator.new()

	func kur(yuz: Array) -> void:
		r.seed = 7
		for y in yuz:
			var vv: PackedVector3Array = y[0]
			var nn: PackedVector3Array = y[1]
			var bb: PackedInt32Array = y[2]
			var ww: PackedFloat32Array = y[3]
			var pr: int = bb.size() / vv.size()
			for i in vv.size():
				var k := Vector3i((vv[i] / HC).floor())
				if goz.has(k):
					continue
				goz[k] = V.size()
				V.append(vv[i])
				N.append(nn[i].normalized())
				var en := 0
				var top := 0.0
				for x in 4:
					if ww[i * pr + x] > ww[i * pr + en]:
						en = x
					top += ww[i * pr + x]
				for x in 4:
					B.append(y[4][bb[i * pr + x]])
					W.append(ww[i * pr + x] / maxf(top, 0.0001))
				bolge.append(y[5][bb[i * pr + en]])

	## Öteki bacağın yüzeyi mi: bacaklar yakın durunca bir bacağa sarılan halka ötekine de bağlanıyor, bacak açılınca aradan siyah çizgi
	## geriliyordu (2026-12-30)
	func oteki(i: int, p: Vector3) -> bool:
		return bolge[i] in [0, 5, 6] and absf(p.x) > 0.015 and V[i].x * p.x < 0.0

	## uzuv: noktanın ait olduğu uzvun ekseni (halka noktası iki bacağın ortasını geçse de kendi bacağına bağlanır)
	func yakin(p: Vector3, uzuv := Vector3.INF) -> int:
		var ek := p if uzuv == Vector3.INF else uzuv
		var o := Vector3i((p / HC).floor())
		var en := -1
		var ed := 0.0012
		for x in range(-1, 2):
			for y in range(-1, 2):
				for z in range(-1, 2):
					var i = goz.get(o + Vector3i(x, y, z))
					if i != null and not oteki(i, ek):
						var d := V[i].distance_squared_to(p)
						if d < ed:
							ed = d
							en = i
		return en

	func isin(p: Vector3, d: Vector3, azami: float) -> float:   # p'den d yönünde EN DIŞTAKİ yüzey (yok: -1)
		var t := azami
		while t > 0.0:
			var i = goz.get(Vector3i(((p + d * t) / HC).floor()))
			if i != null and N[i].dot(d) > -0.1 and not oteki(i, p):
				return maxf(0.0, (V[i] - p).dot(d))
			t -= 0.009
		return -1.0

	func dista(i: int) -> bool:   # üstünde başka kat yok
		for t in [0.030, 0.045, 0.060]:
			if goz.has(Vector3i(((V[i] + N[i] * t) / HC).floor())):
				return false
		return true

	## kac tane, aralarında en az ara; sart(i) -> bool
	func sec(kac: int, ara: float, sart: Callable) -> PackedInt32Array:
		var R := PackedInt32Array()
		var dolu := {}
		var h := maxf(ara, 0.01)
		for _d in kac * 40:
			if R.size() >= kac:
				break
			var i := r.randi() % V.size()
			if not sart.call(i):
				continue
			var k := Vector3i((V[i] / h).floor())
			var bos := true
			for x in range(-1, 2):
				for y in range(-1, 2):
					for z in range(-1, 2):
						var j = dolu.get(k + Vector3i(x, y, z))
						if j != null and V[j].distance_squared_to(V[i]) < ara * ara:
							bos = false
			if not bos or not dista(i):
				continue
			dolu[k] = i
			R.append(i)
		return R


# ------------------------------------------------------------------ BARYON (kademe 3)
## Kıyafet görünür kalır; sırttan canavarın kendi enerjisinden pelerin açılır (biçimler Blender: _tmp/mod/bary.py). Pelerin ömür mumudur:
## süre azaldıkça uçlarından yanıp tükenir. Basılı tutma vuruşu modun kendi betiğinden gelir; düz vuruş kombosu Baryon'a özel.
const BARY_SINIF := {"shukaku": "BarySuna", "matatabi": "BaryAlev", "isobu": "BaryKabuk"}
## desen, öz, orta, kenar, saydamlık öz / kenar, ışık, düz vuruş kuyruk hareketleri
const BARY := {
	"shukaku": [1, Vector3(0.30, 0.10, 0.015), Vector3(1.0, 0.42, 0.06), Vector3(1.0, 0.90, 0.55), 0.86, 0.92, Color(1.0, 0.62, 0.20), [["kamci", 1], ["cekic", 1], ["kamci", 1], ["yukari", 1], ["supur", 1], ["cekic", 1]]],
	"matatabi": [2, Vector3(0.004, 0.03, 0.30), Vector3(0.02, 0.28, 1.0), Vector3(0.72, 0.95, 1.0), 0.72, 0.88, Color(0.25, 0.55, 1.0), [["kamci", 1], ["kamci", 1], ["kapan", 2], ["yukari", 1], ["supur", 2], ["kapan", 2], ["burgu", 2]]],
	"isobu": [3, Vector3(0.002, 0.06, 0.08), Vector3(0.01, 0.42, 0.40), Vector3(0.62, 1.0, 0.88), 0.66, 0.88, Color(0.25, 0.95, 0.82), [["sap", 1], ["kamci", 2], ["kapan", 2], ["cekic", 1], ["supur", 3], ["cekic", 3]]],
	"son_goku": [4, Vector3(1.0, 0.30, 0.02), Vector3(1.0, 0.06, 0.003), Vector3(1.0, 0.50, 0.06), 1.0, 1.0, Color(1.0, 0.36, 0.08), [["cekic", 1], ["yukari", 2], ["cekic", 2], ["kapan", 4], ["sap", 2], ["cekic", 4]]],
	"kokuo": [5, Vector3(1.0, 0.22, 0.08), Vector3(1.0, 0.62, 0.48), Vector3(1.0, 0.97, 0.94), 0.62, 0.50, Color(1.0, 0.80, 0.70), [["sap", 2], ["sap", 3], ["kamci", 2], ["burgu", 3], ["supur", 5], ["burgu", 5]]],
	"saiken": [6, Vector3(0.10, 0.02, 0.30), Vector3(0.52, 0.30, 1.0), Vector3(0.80, 1.0, 0.98), 0.52, 0.84, Color(0.70, 0.50, 1.0), [["kamci", 2], ["kapan", 2], ["kamci", 3], ["yukari", 2], ["kapan", 6], ["supur", 6]]],
	"chomei": [7, Vector3(0.002, 0.10, 0.05), Vector3(0.05, 0.65, 0.25), Vector3(1.0, 0.92, 0.40), 0.52, 0.92, Color(0.55, 1.0, 0.45), [["kapan", 2], ["sap", 1], ["kapan", 4], ["yukari", 3], ["supur", 6], ["kapan", 6], ["burgu", 7]]],
	"gyuki": [8, Vector3(0.012, 0.002, 0.006), Vector3(0.32, 0.008, 0.03), Vector3(1.0, 0.25, 0.22), 0.94, 0.96, Color(1.0, 0.22, 0.24), [["kamci", 2], ["sap", 3], ["kapan", 4], ["cekic", 3], ["kamci", 4], ["supur", 8], ["cekic", 8]]],
	"kurama": [9, Vector3(0.50, 0.003, 0.004), Vector3(1.0, 0.035, 0.03), Vector3(1.0, 0.70, 0.55), 0.90, 0.88, Color(1.0, 0.22, 0.14), [["kamci", 1], ["sap", 2], ["kamci", 3], ["yukari", 2], ["kapan", 4], ["sap", 5], ["supur", 9], ["burgu", 9]]],
	"jubi": [10, Vector3(0.015, 0.004, 0.03), Vector3(0.42, 0.16, 0.85), Vector3(0.98, 0.93, 1.0), 0.92, 0.94, Color(0.72, 0.52, 1.0), [["sap", 2], ["kapan", 4], ["cekic", 3], ["kamci", 5], ["yukari", 5], ["kapan", 10], ["burgu", 10]]]}
const BARY_AD := {"son_goku": "son", "kokuo": "gobi", "saiken": "rokubi", "chomei": "nanabi", "gyuki": "hachibi", "kurama": "kyubi"}
var bary := ""
var bk := 1.0                # bedenin boyuna göre
var kok_kemik := "Hips"
var b_ac := 0.0              # açılış
var b_omr := 1.0
var b_mat: Array = []


func bary_mi() -> bool:
	return bary != ""


func _bary_boya(kuy: bool) -> ShaderMaterial:   # önce derinlik, sonra renk
	var on := _bary_kat("bary_on", kuy)
	var s := _bary_kat("bary", kuy)
	on.render_priority = 1
	s.render_priority = 2
	on.next_pass = s
	return on


func _bary_kat(ad: String, kuy: bool) -> ShaderMaterial:
	var d: Array = BARY[bary]
	var s := boya(ad)
	for q in [["kuy", kuy], ["desen", d[0]], ["oz", d[1]], ["orta", d[2]], ["kenar", d[3]], ["a0", d[4]], ["a1", d[5]], ["guc", 1.15], ["ac", 0.0]]:
		s.set_shader_parameter(q[0], q[1])
	b_mat.append(s)
	if kuy:
		kmat.append(s)
	else:
		pmat["bary%d" % pmat.size()] = s
	return s


func _bary_tas(kuy: bool, tur := 0) -> ShaderMaterial:
	var s := boya("bary_tas")
	s.set_shader_parameter("kuy", kuy)
	s.set_shader_parameter("tur", tur)
	b_mat.append(s)
	if kuy:
		kmat.append(s)
	else:
		pmat["tas%d" % pmat.size()] = s
	return s


func bary_yap(bid: String) -> void:
	bary = bid
	kok_kemik = "UpperChest"
	var d: Array = BARY[bid]
	var ad: String = "bary_" + String(BARY_AD.get(bid, bid))
	var CL = LazyFx.g("CloakLook")
	var hc: Vector3 = m._head_center()
	bk = clampf(hc.y / 1.62, 0.55, 1.25)
	KOMBO = d[7]
	iz_renk = d[6]
	var kn: Color = d[6]
	var dr := _ortu(20, d[2], d[3].lerp(d[2], 0.45), 1.0, kn, kn.darkened(0.35), kn, 0.08)
	_isik_guc = 0.65
	isikcik.omni_range = 6.0
	# kök: sırtın yüzeyi, iki kürek kemiğinin arası
	var ku: Vector3 = CL._rest(m, "UpperChest").origin
	var ky := hc.y - 0.201 * bk
	var z := hc.z - 0.10 * bk
	for c in dr:
		for si in c.mesh.get_surface_count():
			for v in (c.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				if absf(v.x - hc.x) < 0.05 and absf(v.y - ky) < 0.025:
					z = minf(z, v.z)
	dip = Vector3(hc.x - ku.x, ky - ku.y, maxf(z, hc.z - 0.24 * bk) + 0.02 - ku.z)
	d_alt = maxf(0.0, ky - CL._rest(m, "Hips").origin.y) / bk
	var L := [[ad + "_kuyruk", _bary_boya(true)]]
	for ek in ["_kanat", "_kaya"]:
		if ResourceLoader.exists("res://assets/fx_bl/kmod/%s%s.res" % [ad, ek]):
			L.append([ad + ek, _bary_tas(true) if ek == "_kaya" else _bary_boya(true)])
	_kuyruklar(L)
	var bs := Basis.IDENTITY.scaled(Vector3.ONE * bk)
	var bm := _bary_boya(false)
	var bas := _bary_boya(false)
	bas.set_shader_parameter("dipsol", 1.0)
	(bas.next_pass as ShaderMaterial).set_shader_parameter("dipsol", 1.0)
	for q in [["_bas", "Head", hc, 0], ["_bas_bant", "Head", hc, 1], ["_omuz", "UpperChest", hc + Vector3(0, -0.080, -0.010) * bk, 0], ["_omuz_kaya", "UpperChest", hc + Vector3(0, -0.080, -0.010) * bk, 1],
			["_cizgi", "UpperChest", hc + Vector3(0, -0.080, -0.010) * bk, 2], ["_halka", "UpperChest", Vector3(hc.x, ky, dip.z + ku.z), 0]]:
		if ResourceLoader.exists("res://assets/fx_bl/kmod/%s%s.res" % [ad, q[0]]):
			_kemige(q[1], ad + q[0], Transform3D(bs, q[2]), (bas if q[0] == "_bas" else bm) if q[3] == 0 else _bary_tas(false, int(q[3]) - 1))
	_bary_ek()
	_kor_kur(kn)


func _bary_ek() -> void:   # modun kendi betiği: yalnız o canavarda olan parça
	pass


## Bedenden kopup yükselen ömür korları
var b_kor: CPUParticles3D
static var _kor_orgu: QuadMesh
func _kor_kur(c: Color) -> void:
	if _kor_orgu == null:
		_kor_orgu = QuadMesh.new()
		_kor_orgu.size = Vector2(0.05, 0.05)
	b_kor = CPUParticles3D.new()
	b_kor.mesh = _kor_orgu
	var km := boya("bary_kor")
	km.set_shader_parameter("renk", Vector3(c.r, c.g, c.b))
	b_kor.material_override = km
	b_kor.amount = 34
	b_kor.lifetime = 1.6
	b_kor.local_coords = false
	b_kor.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	b_kor.emission_box_extents = Vector3(0.55, 0.75, 0.45)
	b_kor.position = Vector3(0, 1.0, 0.25)
	b_kor.direction = Vector3.UP
	b_kor.spread = 25.0
	b_kor.gravity = Vector3(0, 0.9, 0)
	b_kor.initial_velocity_min = 0.3
	b_kor.initial_velocity_max = 1.1
	b_kor.scale_amount_min = 0.35
	b_kor.scale_amount_max = 1.0
	b_kor.color_ramp = Gradient.new()
	b_kor.color_ramp.offsets = PackedFloat32Array([0.0, 0.2, 1.0])
	b_kor.color_ramp.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	b_kor.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(b_kor)


func _bary_kare(dt: float) -> void:
	b_ac = minf(1.0, b_ac + dt / 0.75)
	var tab: Dictionary = Buffs.active if who == Game.player else (who.get("buffs") if who.get("buffs") is Dictionary else {})
	var kay = tab.get("barion", tab.get("biju_mode"))
	if who != Game.player and tab.has("biju_mode") and not who.is_dead():
		who.hp = maxf(1.0, who.hp - who.max_hp * 0.003 * dt)   # bedel düşman için de aynı
	var top: float = LazyFx.g("BijuModes").BARYON_S
	b_omr = lerpf(b_omr, clampf(float(kay["t"]) / minf(top, 60.0), 0.0, 1.0) if kay is Dictionary else 1.0, minf(1.0, dt * 2.0))   # son bir dakikada tükenir
	for x in b_mat:
		x.set_shader_parameter("ac", b_ac)
		x.set_shader_parameter("omr", b_omr)


# ------------------------------------------------------------------ kuyruk pozları
func _boyk() -> float:
	return bk if bary != "" else 1.0 if kademe == 1 else 1.15


func _poz(k: int, i: int, s: float) -> Vector3:   # dinlenme + koşma + salınım
	var h: Vector3 = yol[k * NP + i]
	if bary != "":   # pelerin: geniş ve ağır dalgalanır, koşunca arkaya uzar
		var rz := Vector3(h.x * (0.80 - 0.18 * s), h.y * (0.72 - 0.22 * s) + 0.05 * s, -(absf(h.z) + Vector2(h.x, h.y).length() * 0.62))
		h = h.lerp(rz, kosma * minf(1.0, s * 1.8))
		var v := t * (1.0 + 0.9 * kosma) + k * 1.31
		return h + Vector3(sin(v * 1.5 - 2.8 * s) * 0.085, sin(v * 1.9 + 0.7 - 3.2 * s) * 0.055, sin(v * 1.2 - 2.4 * s) * 0.075) * s * (1.0 + 0.7 * kosma)
	var ar := Vector3(h.x * 0.62, h.y * 0.42 + 0.10 * s, -(absf(h.z) + Vector2(h.x, h.y).length() * 0.78))   # koşarken yelpaze geriye toplanır
	h = h.lerp(ar, kosma * minf(1.0, s * 2.0))
	var w := t + k * 1.7
	return h + Vector3(sin(w * 1.9 - 3.2 * s) * 0.075, sin(w * 2.3 + 0.9 - 3.6 * s) * 0.05, sin(w * 1.6 - 3.0 * s) * 0.05) * s * (1.0 + 0.8 * kosma)


func _yerlestir() -> PackedVector3Array:
	var P := PackedVector3Array()
	if m == null or not is_instance_valid(m) or m.skel == null or ham4.is_empty() or ham4[NT - 1].size() < NP:
		return P
	var hp: Transform3D = m.skel.get_bone_global_pose(m.skel.find_bone(kok_kemik))
	var ms: Transform3D = m.global_transform.affine_inverse() * m.skel.global_transform
	var don: Basis = hp.basis.orthonormalized() * LazyFx.g("CloakLook")._rest(m, kok_kemik).basis.orthonormalized().inverse()
	kalca = ms * (hp.origin + don * dip)
	var mb: Basis = ms.basis.orthonormalized()
	var dn: Basis = mb * don * mb.inverse()
	var uzak := 0.6 if evre in [1, 2, 3] else 1.0
	var U := PackedVector3Array()
	for k in NT:
		var L: PackedVector3Array = ham4[k]
		var o := P.size()
		for i in NP:
			var q := L[i]
			P.append(kalca + (dn * q).lerp(q, smoothstep(0.1, uzak, i / (NP - 1.0))))
		var u := Vector3(-1, 0, 0)
		for i in NP:
			var T := (P[o + mini(i + 1, NP - 1)] - P[o + maxi(i - 1, 0)]).normalized()
			var u2 := u - T * u.dot(T)
			u = u2.normalized() if u2.length_squared() > 0.0001 else T.cross(Vector3(0.1, 0.9, 0.3)).normalized()
			U.append(u)
	for x in kmat:
		x.set_shader_parameter("pts", P)
		x.set_shader_parameter("sirt", U)
	uc = P[P.size() - 1]
	return P


# ------------------------------------------------------------------ her kare
func _process(dt: float) -> void:
	if who == null or not is_instance_valid(who) or m == null or Game.paused:
		return
	t += dt
	et += dt
	if who == Game.player:
		_oyuncu(dt)
	elif evre == 1 and et > 2.5:
		birak()
	if evre in [1, 2] and (who.is_dead() or (who.has_method("has_status") and who.has_status("stun"))):
		birak()
	_islak(dt)
	var v: Vector3 = who.get("velocity") if who.get("velocity") is Vector3 else Vector3.ZERO
	hiz = hiz.lerp(v, minf(1.0, dt * 5.0))
	kosma = clampf(Vector2(hiz.x, hiz.z).length() / 7.0, 0.0, 1.0)
	var carp := false
	match evre:
		1: guc = clampf(et / GER_MAX, 0.0, 1.0)
		2:
			if et >= T_VUR:
				evre = 3
				et = 0.0
				carp = true
		3:
			if et > T_TUT:
				evre = 4
				et = 0.0
		4:
			if et > 0.6:
				evre = 0
	for o in olay.duplicate():
		o[0] -= dt
		if o[0] <= 0.0:
			olay.erase(o)
			o[1].call()
	hedef4 = []
	oran4 = 5.0
	_kare(dt)
	_duz_kare(dt)
	var kk := _boyk()
	var bos := hedef4.is_empty()
	for k in NT:
		var K: PackedVector3Array = kp[k]
		var L := PackedVector3Array()
		var H: PackedVector3Array = PackedVector3Array() if bos else hedef4[k]
		for i in NP:
			var s := i / (NP - 1.0)
			var h := _poz(k, i, s) if bos or H.is_empty() else H[i]
			if bary != "" and not (bos or H.is_empty()):
				h += yol[k * NP] * maxf(0.0, 1.0 - 2.5 * s)   # yaprağın dibi omuzdaki yerinde kalır
			K[i] = K[i].lerp(h, 1.0 - exp(-dt * oran4 * (1.25 - 0.5 * s)))
			L.append(Vector3(-K[i].x, K[i].y, -K[i].z) * kk)   # tablolar +Z = ön; model düğümünde ön -Z
		kp[k] = K
		ham4[k] = L
	if not m.skel.skeleton_updated.is_connected(_yerlestir):
		m.skel.skeleton_updated.connect(_yerlestir)
	_yerlestir()
	if carp:
		_carp()
	var isik_ := (1.0 + 0.5 * guc * float(evre in [1, 2, 3])) * (1.0 - 0.55 * catlak)
	for x in kmat:
		x.set_shader_parameter("isi", isik_)
		x.set_shader_parameter("catlak", catlak)
		x.set_shader_parameter("sis", (1.0 if kademe == 1 else bk if bary != "" else 1.2) * (1.0 - 0.3 * catlak))
	for x in pmat.values():
		x.set_shader_parameter("isi", isik_)
		x.set_shader_parameter("catlak", catlak)
	for x in hale:
		x.set_shader_parameter("isi", isik_)
	if bary != "":
		_bary_kare(dt)
	isikcik.light_energy = isik_ * (_isik_guc + 0.06 * sin(t * 7.0))


var _isik_guc := 0.5
func _kare(_dt: float) -> void:   # modun kendi betiği: vuruş pozları (hedef4, oran4) ve sürekli efektler
	pass


## Zayıflık: modun durumu (ıslak, yanık, mühürlü) gücü kısar; geçince toparlar
var ZAYIF := ["wet", "Lav soğudu!"]
func _islak(dt: float) -> void:
	var su: bool = who.has_method("has_status") and who.has_status(ZAYIF[0])
	var once := catlak
	catlak = clampf(catlak + dt * (3.0 if su else -0.35), 0.0, 1.0)
	if once < 0.5 and catlak >= 0.5:
		_guc_yaz(0.6)
		Combat.popup_text(who.global_position + Vector3.UP * 2.2, ZAYIF[1], Color(0.7, 0.9, 1.0))
	elif once >= 0.5 and catlak < 0.5:
		_guc_yaz(1.0)


# ------------------------------------------------------------------ vuruş ortakları
var olay: Array = []   # [kalan sn, iş]: mod kapanınca kendiliğinden düşer
func sonra(sn: float, f: Callable) -> void:
	olay.append([sn, f])


## Hepsi geride kalkmış, titreyerek bekler
func gerili(yay_: float, acik: float, geri: float) -> void:
	for k in NT:
		var u := (k - (NT - 1) / 2.0) / maxf(1.0, (NT - 1) / 2.0)
		var tt := Vector3(sin(t * 41.0 + k), cos(t * 37.0 + k * 2.0), 0) * 0.012 * guc
		hedef4.append(egri([Vector3.ZERO, Vector3(u * acik * 0.5, 0.18, -0.32), Vector3(u * acik, yay_ * 0.6, -0.55 - geri * 0.3), Vector3(u * acik * 1.15, yay_, -0.45 - geri * 0.5) + tt,
			Vector3(u * acik * 1.1, yay_ * 1.18, -0.05 - geri * 0.5) + tt, Vector3(u * acik, yay_ * 1.05, 0.28 - geri * 0.5) + tt * 1.5]))
	oran4 = 7.0


func vurus(at: Vector3, r: float, d: Dictionary) -> Array:
	return Combat.hit_sphere(who, at, r, {"dmg": hasar, "knock": 6.0, "launch": 2.0, "kind": "heavy", "melee": true, "hitstop": 0.06, "kmod": true, "ninjutsu": true}.merged(d, true))


static func durum(L: Array, ad: String, sn: float) -> void:
	for f in L:
		if is_instance_valid(f) and f.has_method("apply_status"):
			f.apply_status(ad, sn)


static func kor_et(f, sn: float) -> void:   # göz gözü görmez: düşman hedefini kaybeder
	if f.has_method("lose_target"):
		f.lose_target(sn)


func one(uz: float) -> Vector3:   # önünde uz metre, yerde
	return yere(who.global_position + ileri() * uz)


static func orgu_ekle(kim: Node, mesh: Mesh, mat: Material, sinir := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.extra_cull_margin = sinir
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kim.add_child(mi)
	return mi


func _gerdir(tuslar: Array, ses: String, tiz: float) -> bool:
	if evre != 0 or who == null or who.is_dead() or float(who.get("chakra")) < CHAKRA:
		return false
	evre = 1
	et = 0.0
	guc = 0.0
	kurban = null
	m.overlay.play_keys({"len": 60.0, "hit": 99.0, "keys": tuslar}, 1.0)
	Sfx.play(ses, who.global_position, tiz, 0.6)
	return true


func _savur(dmg: float, tuslar: Array, boy: float) -> bool:
	if evre != 1:
		return false
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	who.set("chakra", maxf(0.0, float(who.get("chakra")) - CHAKRA * (1.0 + guc)))
	hasar = dmg * (1.0 + 1.3 * guc) * (0.55 if catlak > 0.5 else 1.0)
	evre = 2
	et = 0.0
	m.overlay.play_keys({"len": boy, "hit": T_VUR, "keys": tuslar}, 1.0)
	return true


func birak() -> void:
	if evre == 1:
		m.overlay.play_keys({"len": 0.3, "hit": 9.0, "keys": [C.t(0.0, 0.5, 0, 6, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.3, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)]}, 1.0)
	super.birak()


func yere(p: Vector3) -> Vector3:
	return Vector3(p.x, Game.ground_height(p.x, p.z), p.z) if absf(p.y - Game.ground_height(p.x, p.z)) < 3.0 else p


func tutulur(f) -> bool:   # dev gövde kaldırılmaz
	return is_instance_valid(f) and not f.is_dead() and Combat.body_height(f) < Combat.GIANT_H


## Bir kerelik saçılma; örgü ve boya çağıranın kendisinden
static func sac(kim: Node3D, at: Vector3, mesh: Mesh, mat: Material, n: int, omur: float, hizlar: Vector2, acilim: float, yer_: Vector3, olcek: Vector2) -> CPUParticles3D:
	var ps := CPUParticles3D.new()
	ps.mesh = mesh
	ps.material_override = mat
	ps.amount = n
	ps.lifetime = omur
	ps.one_shot = true
	ps.explosiveness = 0.97
	ps.local_coords = false
	ps.direction = Vector3.UP
	ps.spread = acilim
	ps.gravity = yer_
	ps.initial_velocity_min = hizlar.x
	ps.initial_velocity_max = hizlar.y
	ps.scale_amount_min = olcek.x
	ps.scale_amount_max = olcek.y
	ps.particle_flag_align_y = true
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kim.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	kim.get_tree().create_timer(omur + 0.6).timeout.connect(ps.queue_free)
	return ps


static func damla_orgu(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 3.2
	s.radial_segments = 10
	s.rings = 6
	return s


# ------------------------------------------------------------------ yerde kalan izler
## Sayaçla değil kendi doğasıyla biten yer (lav soğur, asit seyrelir, toz çöker, kök kırılır). Alt sınıf: _kur, _her, _dokun, _el
class Yer extends Node3D:
	static var hepsi: Array = []
	var sahip: Node3D
	var r := 1.5
	var dmg := 3.0
	var omur := 20.0       # kalan "yakıt"
	var ilk := 20.0
	var t := 0.0
	var ara := 700         # aynı kişiye iki dokunuş arası (ms)
	var _vurdu := {}

	func koy(kim: Node3D, at: Vector3, yari: float, h: float, sure: float) -> void:
		sahip = kim
		r = yari
		dmg = h
		omur = sure
		ilk = sure
		kim.get_parent().add_child(self)
		global_position = at
		_kur()
		hepsi.append(self)
		while hepsi.size() > 14:
			hepsi[0]._bit()

	static func darbe(pos: Vector3, yari: float, info: Dictionary) -> void:
		if hepsi.is_empty() or info.get("kmod", false):
			return
		for d in hepsi.duplicate():
			if is_instance_valid(d) and d.t > 0.2 and Vector2(d.global_position.x - pos.x, d.global_position.z - pos.z).length() < d.r + yari and absf(d.global_position.y - pos.y) < 3.0 + yari:
				d._el(String(info.get("element", "")), float(info.get("dmg", 0.0)), info)

	func _physics_process(dt: float) -> void:
		t += dt
		omur -= dt * _tuketim()
		if omur <= 0.0 or (Game.player and global_position.distance_to(Game.player.global_position) > 220.0):
			_bit()
			return
		_her(dt)
		if t < 0.35 or Engine.get_physics_frames() % 6 != 0:
			return
		var now := Time.get_ticks_msec()
		for f in get_tree().get_nodes_in_group("fighters"):
			if not is_instance_valid(f) or f.is_dead() or now < int(_vurdu.get(f.get_instance_id(), 0)):
				continue
			var v: Vector3 = f.global_position - global_position
			if v.y < -1.0 or v.y > _yukseklik() or Vector2(v.x, v.z).length() > r:
				continue
			_vurdu[f.get_instance_id()] = now + ara
			_dokun(f)

	func dost(f) -> bool:
		return f == sahip or (is_instance_valid(sahip) and not Combat.hostile(sahip, f))

	func yak(f, el: String, ek := {}) -> void:
		var d := {"dmg": dmg, "kind": "light", "knock": 0.0, "element": el, "attacker": sahip if is_instance_valid(sahip) and sahip != f else null, "no_link": true, "saplanir": true, "kmod": true}
		d.merge(ek, true)
		f.take_hit(d)

	static func yagmur() -> bool:
		return Game.world != null and Game.world.env != null and Game.world.env.rain != null and Game.world.env.rain.emitting

	## Arazinin eğimine oturan teker: UV = (açı / tur, uzaklık 0-1)
	func teker(yari: float, mat: Material, kalk := 0.03, na := 40, nr := 8) -> MeshInstance3D:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var o := global_position
		for j in nr + 1:
			for i in na + 1:
				var a := i * TAU / na
				var u := j / float(nr)
				var x := cos(a) * u * yari
				var z := sin(a) * u * yari
				s.set_uv(Vector2(i / float(na), u))
				s.set_normal(Vector3.UP)
				s.add_vertex(Vector3(x, clampf(Game.ground_height(o.x + x, o.z + z) - o.y, -1.0, 1.0) + kalk, z))
		for j in nr:
			for i in na:
				var a := j * (na + 1) + i
				for k in [a, a + 1, a + na + 1, a + 1, a + na + 2, a + na + 1]:
					s.add_index(k)
		var mi := MeshInstance3D.new()
		mi.mesh = s.commit()
		mi.material_override = mat
		mi.extra_cull_margin = 1.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		return mi

	func isik(c: Color, menzil: float) -> OmniLight3D:
		var l := OmniLight3D.new()
		l.light_color = c
		l.omni_range = menzil
		l.position.y = 0.6
		add_child(l)
		return l

	func _tuketim() -> float: return 1.0
	func _yukseklik() -> float: return 0.7
	func _kur() -> void: pass
	func _her(_dt: float) -> void: pass
	func _dokun(_f) -> void: pass
	func _el(_e: String, _h: float, _i: Dictionary) -> void: pass

	func _bit() -> void:
		hepsi.erase(self)
		queue_free()

	func _exit_tree() -> void:
		hepsi.erase(self)
