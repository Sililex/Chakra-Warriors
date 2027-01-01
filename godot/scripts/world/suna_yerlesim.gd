extends "res://scripts/world/suna_bl.gd"
## Sunagakure YERLEŞİMİ: hangi bina / köprü / tezgâh / eşya nereye, hangi yöne, hangi boyayla. Model, çarpışma, çizim, oyun
## noktası, tel ve gece işleri kurucuda (suna_bl.gd): yerleşim yöntemi değişince yalnız bu dosya değişir.
## Plan: plan/sehir_suna.py -> data/world/sehir/suna.json (binalar, işlevli yapılar, köprüler, tezgâhlar, ağaçlar); burada yalnız uygulanır.
## Kurucudan kullanılanlar: yollar / yol() sokak, _dene() yer uygun mu, _bina() koy, _esya() eşya, _kopru() iki kuleyi bağla, _isaret() yer ayır.
## semtler: her birinin kendi yapı türü, boyası, aralığı (x doğu, z güney)
const MAH := [["carsi", Vector2(0, 70)], ["carsi", Vector2(20, 190)], ["carsi", Vector2(-120, -20)], ["carsi", Vector2(120, -70)], ["kule", Vector2(-260, -150)], ["kule", Vector2(270, -200)], ["zanaat", Vector2(290, 90)], ["eski", Vector2(-230, 130)], ["eski", Vector2(130, 330)], ["eski", Vector2(-60, -260)], ["kubbe", Vector2(-60, 470)], ["kule", Vector2(-420, 330)], ["bahce", Vector2(-470, 40)], ["kubbe", Vector2(480, -50)], ["zanaat", Vector2(420, 330)], ["kule", Vector2(60, -470)], ["kubbe", Vector2(-400, -400)], ["bahce", Vector2(380, -450)], ["eski", Vector2(-700, -150)], ["kubbe", Vector2(-690, 260)], ["zanaat", Vector2(-560, 590)], ["bahce", Vector2(-200, 740)], ["kule", Vector2(160, 780)], ["kubbe", Vector2(520, 620)], ["eski", Vector2(730, 230)], ["kule", Vector2(740, -180)], ["bahce", Vector2(640, -560)], ["eski", Vector2(150, -760)], ["zanaat", Vector2(-200, -720)], ["kubbe", Vector2(-640, -520)], ["kum", Vector2(-860, -40)], ["kum", Vector2(-560, -720)], ["kum", Vector2(330, -860)], ["kum", Vector2(860, -420)], ["kum", Vector2(840, 420)], ["kum", Vector2(360, 860)], ["kum", Vector2(-420, 820)], ["kum", Vector2(-820, 480)]]
const MAH_BOYA := {"carsi": [0, 1, 2, 3, 5, 7], "kule": [0, 0, 7, 5, 3], "zanaat": [1, 1, 0, 6, 5], "eski": [2, 2, 0, 5, 1], "kubbe": [3, 3, 0, 7, 4], "bahce": [0, 3, 2, 7, 4], "kum": [2, 0, 5, 1]}


static func mahalle(x: float, z: float) -> String:
	var p := Vector2(x + 26.0 * sin(z / 47.0), z + 26.0 * sin(x / 53.0))
	var en := 1e12
	var ad := "eski"
	for m in MAH:
		var d: float = p.distance_squared_to(m[1])
		if d < en:
			en = d
			ad = m[0]
	return ad


## sıva / bez rengi: evden eve değişir, komşu evler aynı boyaya düşmesin diye yer numarasından
func boya(x: float, z: float) -> Color:
	var h := absi(hash(Vector2i(roundi(x * 7.0), roundi(z * 7.0))))
	var l: Array = MAH_BOYA[mahalle(x, z)]
	return Color(float(l[h % l.size()]), [0, 0, 0, 0, 1, 1, 2, 3, 4, 5][(h / 15) % 10], 0, 1)


var plan := {}
var _oda_alinan := {}


func _plan_al() -> Dictionary:
	if plan.is_empty():
		plan = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/suna.json"))
	return plan


## işlevli binanın planda ayrılmış yeri (aynı türden ikinci kapı ikinci yeri alır); plan dışı oda en yakın cepheye
func ayar_talim() -> String:   # talim sahasının modeli
	return ""


func _on_adlar() -> Array:
	var ad := {ev_ad: true, kage_ad: true, "s2_tel": true, "s2_direk_cati": true, "s2_kopru": true, "s2_kopru_ayak": true, "s2_korkuluk": true, "s2_kanyon": true}
	var pl := _plan_al()
	if ayar_talim() != "":
		ad[ayar_talim()] = true
	for k in ["yapi", "esya", "kaya"]:
		for e in pl.get(k, []):
			ad[String(e[0])] = true
	for k in pl["oda"]:
		ad[String(pl["oda"][k][0])] = true
	var out: Array = ad.keys().map(func(n): return "" if String(n).begins_with("sk_") else _yol_bul(n))
	var so := {}
	for k in ["esya", "asma", "ip"]:
		for e in (pl.get("sokak", {}) as Dictionary).get(k, []):
			so[String(e[0])] = true
			if k == "ip" and String(e[7]) != "":
				so[String(e[7])] = true
	for n in so:
		var p := SOKAK + vid + "/" + String(n) + ".glb"
		if ResourceLoader.exists(p):
			out.append(p)
	var F = load("res://scripts/world/flora_bl.gd")
	var ag := {}
	for e in pl.get("agac", []) + pl.get("dam", []):
		ag[String(e[0])] = true
	for n in ag:
		if not F._cache.has(n):
			out.append(F._path(n))
	return out


func _slot(nm: String, p: Vector2) -> Array:
	var o: Dictionary = _plan_al()["oda"]
	for k in o:
		if o[k][0] == nm and not _oda_alinan.has(k):
			_oda_alinan[k] = true
			return [float(o[k][1]), float(o[k][2]), float(o[k][3])]
	return _slot_ara(nm, p)


## işlevli bina için eski yerine en yakın sokak cephesi
func _slot_ara(nm: String, p: Vector2) -> Array:
	var aday: Array = []
	for y in yollar:
		if String(y[2]) == "road" and (y[0] as PackedVector2Array).size() < 3:
			continue
		var ps: PackedVector2Array = y[0]
		for k in ps.size() - 1:
			var L := ps[k].distance_to(ps[k + 1])
			var t := 0.0
			while t < L:
				var q := ps[k].lerp(ps[k + 1], t / L)
				var d := q.distance_to(p)
				if d < 320.0:
					aday.append([d, q, (ps[k + 1] - ps[k]) / L, float(y[1])])
				t += 5.0
	aday.sort_custom(func(a, b): return a[0] < b[0])
	for a in aday:
		for sd in [-1.0, 1.0]:
			var n: Vector2 = (a[2] as Vector2).orthogonal() * sd
			var o: Vector2 = a[1] + n * (float(a[3]) + float(O2.FP[nm][3]) + 1.5)
			var yaw := atan2(-n.x, -n.y)
			if _dene(nm, o.x, o.y, yaw, 0.8, -0.2):
				return [o.x, o.y, yaw]
	return []


## binalar + köprüler: planın sırasıyla
func _kopruler() -> void:
	var yer := {}
	var atla := 0
	for e in _plan_al()["yapi"]:
		if not await _nefes():
			return
		var nm: String = e[0]
		var x := float(e[1])
		var z := float(e[2])
		if nm.begins_with("s2_kaya"):   # şehrin içindeki rüzgâr oyması kaya sivriliği
			var s := float(e[4])
			_koy(nm, Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3.ONE * s), Vector3(x, gy(x, z), z)))
			_isaret(_rect(x, z, 0.0, [-12.0 * s, 12.0 * s, 12.0 * s, 12.0 * s]), "bina")
			continue
		var r := _rect(x, z, float(e[3]), O2.FP[nm], -0.15)
		if not _bos(r, ["nokta"]) or not _duz(r, gy(x, z)):
			atla += 1
			continue
		yer["%.2f|%.2f" % [x, z]] = _bina(nm, x, z, float(e[3]), r)
	for e in binalar:
		if e["nm"] == "s2_kazekage":
			yer["0.00|-66.00"] = e
	for b in plan["baglar"]:
		if not await _nefes():
			return
		var k1 := "%.2f|%.2f" % [float(b[0]), float(b[1])]
		var k2 := "%.2f|%.2f" % [float(b[2]), float(b[3])]
		if yer.has(k1) and yer.has(k2):
			_kopru(yer[k1], yer[k2])
	sayim["atlanan"] = atla


## Suna takımının dışındaki ortak model: yeri boşsa çarpışmasıyla konur
func _ortak_esya(nm: String, x: float, z: float, yaw: float) -> bool:
	var ky: String = load("res://scripts/world/parsel.gd").yol_bul(nm)
	if ky == "":
		return false
	var VB = load("res://scripts/world/villages_bl.gd")
	VB._prep(ky)
	var bb: AABB = VB._aabb.get(ky, AABB(Vector3(-0.5, 0, -0.5), Vector3.ONE))
	var r := _rect(x, z, yaw, [bb.position.x, bb.end.x, -bb.position.z, bb.end.z], -0.05)
	if not _bos(r, ["kopru"]):
		return false
	_isaret(r, "esya")
	var n: Node3D = VB._inst(ky)
	root.add_child(n)
	n.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(x, gy(x, z), z))
	VB._collide(root, ky, n.global_transform)
	Lights.model(ky.get_slice(":", 1), n.global_transform, _isik)   # taş fener, asılı fener: gece ışık verir
	for g in n.find_children("*", "GeometryInstance3D", true, false):
		(g as GeometryInstance3D).visibility_range_end = 160.0
		(g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if bb.size.y < 1.6 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return true


func _tezgahlar() -> void:
	var n := 0
	for e in _plan_al()["esya"]:
		if not await _nefes():
			return
		var nm: String = e[0]
		if nm == "s2_mezarlik":
			_koy(nm, Transform3D(Basis(Vector3.UP, float(e[3])), Vector3(float(e[1]), gy(float(e[1]), float(e[2])), float(e[2]))))
			_isaret(_rect(float(e[1]), float(e[2]), float(e[3]), [-13.3, 13.3, 9.3, 9.7]), "bina")
			continue
		var yaw := float(e[3])
		if not O2.DUVAR.has(nm) and not O2.AVLU.has(nm):   # ortak eşya (bank, kuyu, satış arabası...): ölçü modelin kendisinden
			if _ortak_esya(nm, float(e[1]), float(e[2]), yaw):
				n += 1
			continue
		var b: Array = O2.DUVAR[nm] if O2.DUVAR.has(nm) else O2.AVLU[nm]
		if _esya(nm, b, float(e[1]), float(e[2]), yaw, 99.0):
			n += 1
			if nm in ["s2_esya_tezgah", "s2_esya_baharat"]:
				tezgahlar.append(Vector2(float(e[1]), float(e[2])) + Vector2(sin(yaw), cos(yaw)) * (float(b[2]) + 0.8))
	sayim["plan_esya"] = n


func _sokak_ustu() -> void:
	plan = _plan_al()
	await _sokak(true)
	var ng := 0
	var ns := 0
	for y in yollar:
		if not await _nefes():
			return
		var cv := Curve2D.new()
		for p in (y[0] as PackedVector2Array):
			if p.length() < 900.0:
				cv.add_point(p)
		if cv.point_count < 2:
			continue
		var s := rng.randf_range(12.0, 30.0)
		while s < cv.get_baked_length() - 6.0:
			var q := cv.sample_baked(s)
			var t := (cv.sample_baked(s + 1.0) - q).normalized()
			var nn := t.orthogonal()
			var yy := gy(q.x, q.y)
			if String(y[2]) == "lane" and q.length() < 420.0:
				var yaw := atan2(-nn.y, nn.x)
				var a := _rect(q.x + nn.x * 4.8, q.y + nn.y * 4.8, yaw, [-0.35, 0.35, 2.6, 2.6])
				var b := _rect(q.x - nn.x * 4.8, q.y - nn.y * 4.8, yaw, [-0.35, 0.35, 2.6, 2.6])
				if _bos(a) and _bos(b) and _yolsuz(a, 0.9) and _yolsuz(b, 0.9) and not _ic(q, ["kopru", "nokta"], 4.0):
					_isaret(a, "esya")
					_isaret(b, "esya")
					_koy("s2_golge_yol", Transform3D(Basis(Vector3.UP, yaw), Vector3(q.x, yy, q.y)), Color(0, [0, 0, 1, 2][rng.randi() % 4], 0, 1))
					ng += 1
			elif float(y[1]) > 6.0:
				for sd in [-1.0, 1.0]:
					var o: Vector2 = q + nn * sd * (float(y[1]) + 0.2)
					var r := _rect(o.x, o.y, 0.0, [-0.5, 0.5, 0.5, 0.5])
					if _bos(r):
						_isaret(r, "esya")
						_koy("s2_sancak_yol", Transform3D(Basis(Vector3.UP, atan2(t.x, t.y)), Vector3(o.x, gy(o.x, o.y), o.y)))
						ns += 1
			s += rng.randf_range(26.0, 44.0)
	sayim["golgelik"] = ng
	sayim["sancak"] = ns


func _esyalar() -> bool:
	var dn: Array = O2.DUVAR.keys()
	var an: Array = O2.AVLU.keys()
	for e in binalar.duplicate():
		if not await _nefes():
			return false
		var nm: String = e["nm"]
		if nm in ["s2_arena", "s2_talim", "s2_gozcu", "s2_kazekage"]:
			continue
		var f: Array = O2.FP[nm]
		var xf: Transform3D = e["xf"]
		var yaw := xf.basis.get_euler().y
		var hak := rng.randi_range(0, 2)
		for t in 9:
			if hak <= 0:
				break
			var en: String = dn[rng.randi() % dn.size()]
			var b: Array = O2.DUVAR[en]
			var w := (float(b[1]) - float(b[0])) * 0.5
			var sd := -1.0 if rng.randf() < 0.5 else 1.0
			var l: Vector3
			var yy := yaw
			if t % 3 != 2:
				l = Vector3(sd * rng.randf_range(1.7 + w, maxf(1.8 + w, float(f[1]) - w)), 0, float(f[3]) + 0.12)
			else:
				l = Vector3(float(f[1]) + 0.2 if sd > 0 else float(f[0]) - 0.2, 0, -rng.randf_range(1.5, maxf(1.6, float(f[2]) - 2.0)))
				yy = yaw + sd * PI * 0.5
			var g := xf * l
			if _esya(en, b, g.x, g.z, yy, 0.7):
				hak -= 1
		if false:   # avlular plandan
			for t in 6:
				var an1: String = an[rng.randi() % an.size()]
				var sd := -1.0 if rng.randf() < 0.5 else 1.0
				var g := xf * (Vector3(sd * (float(f[1]) + rng.randf_range(2.5, 4.5)), 0, -rng.randf_range(0.0, float(f[2]))) if t % 2 == 0 else Vector3(rng.randf_range(float(f[0]), float(f[1])), 0, -float(f[2]) - rng.randf_range(2.0, 4.0)))
				if _esya(an1, O2.AVLU[an1], g.x, g.z, rng.randf() * TAU, -0.2):
					break
	return true


func _agaclar() -> void:
	var F = load("res://scripts/world/flora_bl.gd")
	var n := 0
	for e in _plan_al()["agac"]:
		if not await _nefes():
			return
		var nm: String = e[0]
		var x := float(e[1])
		var z := float(e[2])
		var buyuk := nm.contains("palm")
		var r := _rect(x, z, 0.0, [-0.8, 0.8, 0.8, 0.8] if buyuk else [-0.3, 0.3, 0.3, 0.3])
		if not _bos(r):
			continue
		var ms: Array = F.meshes(nm)
		if ms.is_empty():
			continue
		var xf := Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3.ONE * float(e[4])), Vector3(x, gy(x, z) - 0.05, z))
		_ekle("agac_" + nm, false, ms[0], xf, Color(0, 0, 0, 1))
		if buyuk:
			_isaret(r, "esya")
			_ekle("agac_" + nm, true, ms[1], xf, Color(0, 0, 0, 1))
			var cy := CylinderShape3D.new()
			cy.radius = 0.28
			cy.height = 5.0
			_sekil(cy, Transform3D(Basis.IDENTITY, xf.origin + Vector3.UP * 2.5), xf.origin)
		elif not nm.contains("shrub") and not nm.contains("bambu") and not nm.begins_with("gc_") and not nm.begins_with("reed"):
			_govde(xf.origin, ms[0], float(e[4]))   # gövdeli ağaç: çarpışır + Ctrl iniş noktası
		n += 1
	sayim["agac"] = n


const SOKAK := "res://assets/world_bl/sokak/"
var sokak_xf: Array = []     # sokak takımının tezgâhları: [ad, yer] (başında kalabalıktan satıcı durur)
var sokak_fener: PackedVector3Array = []
var sokak_yok: PackedVector2Array = []   # kurulamayan parçaların yeri: orada kimse çalışmaz


# ------------------------------------------------------------------ yaşayan sokak (plan/sokak.py): tezgâh, köşe, afiş, kablo, kaldırım
static var _sokak_olcu := {}


static func sokak_olcu(nm: String) -> Dictionary:
	if _sokak_olcu.is_empty():
		_sokak_olcu = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/sokak_olcu.json"))
	return _sokak_olcu.get(nm, {})


func _sokak_parca(nm: String, x: float, z: float, yaw: float) -> bool:
	var o := sokak_olcu(nm)
	if o.is_empty():
		return false
	var fp: Array = o["fp"]
	var y := gy(x, z)
	var B := Basis(Vector3.UP, yaw)
	if o["yer"] == "yol":      # kaldırım, ızgara, çit: zeminin eğimine yatar, yer kaplamaz
		var w := float(fp[1])
		var y0 := gy(x - cos(yaw) * w, z + sin(yaw) * w)
		var y1 := gy(x + cos(yaw) * w, z - sin(yaw) * w)
		if absf(y1 - y0) > w * 1.2 or _ic(Vector2(x, z), ["bina"], -0.3):
			return false
		_koy(nm, Transform3D(B * Basis(Vector3.BACK, atan2(y1 - y0, 2.0 * w)), Vector3(x, (y0 + y1) * 0.5, z)))
		return true
	var on := Vector2(sin(yaw), cos(yaw))
	if o["yer"] == "duvar" and not _ic(Vector2(x, z) - on * 0.8, ["bina"], 0.9):
		return false      # yaslandığı bina kurulmamış
	var r := _rect(x, z, yaw, fp, -0.05)
	if not _bos(r, ["kopru", "bina"]) or not _duz(r, y, 0.45):
		return false
	_isaret(r, "esya")
	var xf := Transform3D(B, Vector3(x, y, z))
	_koy(nm, xf)
	_sokak_isik(o, xf)
	if o["yer"] == "tezgah":
		sokak_xf.append([nm, Transform3D(B, Vector3(C.x + x, y, C.z + z))])
	return true


func _sokak_isik(o: Dictionary, xf: Transform3D) -> void:
	for q in o.get("isik", []):
		sokak_fener.append(C * Vector3(1, 0, 1) + xf * Vector3(q[0], q[1], q[2]))
	for q in o.get("buhar", []):
		_ekle("sk_buhar", false, _model("sk_buhar")["y"], xf * Transform3D(Basis.IDENTITY, Vector3(q[0], q[1], q[2])), Color(0, 0, 0, 1))


## bekle: kareler boyunca (köy kurucuları); Konoha ve Kumo hemen yerleştirir (sokak_bl.gd)
func _sokak(bekle := false) -> void:
	var so: Dictionary = plan.get("sokak", {})
	if so.is_empty():
		return
	var n := 0
	for e in so["esya"]:
		if bekle and not await _nefes():
			return
		if _sokak_parca(e[0], float(e[1]), float(e[2]), float(e[3])):
			n += 1
		else:
			sokak_yok.append(Vector2(float(e[1]), float(e[2])))
	var na := 0
	for e in so["asma"]:      # duvara asılı: orijin kancada, yükseklik zeminden
		if bekle and not await _nefes():
			return
		var p := Vector2(float(e[1]), float(e[3]))
		var yaw := float(e[4])
		if not _ic(p - Vector2(sin(yaw), cos(yaw)) * 0.8, ["bina"], 0.9):
			continue
		var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(p.x, gy(p.x, p.y) + float(e[2]), p.y))
		_koy(e[0], xf)
		_sokak_isik(_sokak_olcu.get(e[0], {}), xf)
		na += 1
	var ni := 0
	for e in so["ip"]:      # sokağın iki yakasındaki duvarlar arasında kablo; ortasında afiş
		if bekle and not await _nefes():
			return
		var a := Vector3(float(e[1]), gy(float(e[1]), float(e[3])) + float(e[2]), float(e[3]))
		var b := Vector3(float(e[4]), gy(float(e[4]), float(e[6])) + float(e[5]), float(e[6]))
		var d := Vector2(b.x - a.x, b.z - a.z)
		var L := d.length()
		if L < 3.0 or not _ic(Vector2(a.x, a.z) - d / L * 0.7, ["bina"], 0.9) or not _ic(Vector2(b.x, b.z) + d / L * 0.7, ["bina"], 0.9):
			continue
		var sark := L * 0.05
		_koy(e[0], Transform3D(Basis(b - a, Vector3.UP * sark, Vector3(-d.y, 0, d.x) / L), a))
		if String(e[7]) != "":
			_koy(e[7], Transform3D(Basis(Vector3.UP, atan2(-d.y, d.x)), (a + b) * 0.5 - Vector3.UP * sark))
		ni += 1
	sayim["sokak"] = [n, na, ni, sokak_yok.size()]
	print("SOKAK %s: parça %d, asma %d, ip %d, yeri olmayan %d" % [vid, n, na, ni, sokak_yok.size()])


## sokak takımı (plan/blender/sokak2): köyün kendi klasörü
func _sokak_model(nm: String) -> Dictionary:
	if _m.has(nm):
		return _m[nm]
	var d0: String = dizin
	dizin = SOKAK + ("ortak/" if nm == "sk_buhar" else vid + "/")
	var ds := super._model(nm)
	dizin = d0
	return ds


func _model(nm: String) -> Dictionary:
	return _sokak_model(nm) if nm.begins_with("sk_") else super._model(nm)


## tezgâhın başındaki kişi satıcıysa pazar (köy merkezine en yakın olan), aşçıysa yemek
func _sokak_saticilar(pazar_koy: bool) -> void:
	var SF = load("res://scripts/core/street_food.gd")
	if not sokak_xf.is_empty():
		sokak_xf.sort_custom(func(a, b): return (a[1].origin - C).length_squared() < (b[1].origin - C).length_squared())
		var pazar := false
		for i in sokak_xf.size():
			var F0: Transform3D = sokak_xf[i][1]
			var ad: String = sokak_xf[i][0]
			var w0 := F0 * Vector3(0, 0, 2.6)
			var isler: Array = _sokak_olcu.get(ad, {}).get("is", [])      # başındaki kişi satıcıysa pazar, aşçıysa yemek
			var ne: String = isler[0][3] if not isler.is_empty() else ""
			if pazar_koy and ne == "sat" and not pazar:
				pazar = true
				Interact.add({"pos": w0, "radius": 2.6, "kind": "shop_items", "label": "[F] Pazar", "vid": vid, "_koy": vid})
			elif ne == "pisir":
				var f0: String = SF.food_at(vid, i)
				if f0 == "craft":
					f0 = SF.food_at(vid, i + 1)
				if f0 != "craft":
					var in0: Array = SF.info(f0)
					Interact.add({"pos": w0, "radius": 2.4, "kind": "street_food", "label": "[F] %s (%d Ryō)" % [in0[0], int(in0[2])], "food": f0, "vid": vid, "c": F0.origin, "_koy": vid})


func _gece_kur() -> void:
	super._gece_kur()
	Lights.kaydet("v:suna", _isik, true)
	for p in sokak_fener:
		Lights.add(p)
	_sokak_saticilar(false)
