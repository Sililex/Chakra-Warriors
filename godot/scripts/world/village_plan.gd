extends RefCounted
## KÖY PLANI (2026-12-16, kullanıcı: "köy planlamaları iğrenç", "random atmışsın itemleri"): evler eski ev kayıtlarına, sokak
## eşyası yol kenarına rastgele konuyordu. Artık her köy gerçek bir şehir planıyla kurulur:
##   meydan (merkez) -> ana caddeler (köy kapılarına, var olan yolların köye girdiği açılarda) -> halka sokaklar (eşit aralık)
##   -> dışta ara caddeler. Evler sokağa bakan parsellerde, sokak boyunca sıra hâlinde; aynı mahallede aynı tip ev kümelenir.
##   Sokak eşyası kuralla: fener cadde boyunca aralıklı (karşılıklı), bank meydan çevresinde merkeze dönük, saksı meydan
##   köşelerinde ve kapı girişlerinde, tabela kavşaklarda, tezgâhlar pazar caddesinde iki yanda sıra, köyün simge parçası
##   meydanın ortasında / kapılarda. Sokak ve meydan zemine köyün kendi taş / toprak dokusuyla döşenir.
## Önemli binalar (Kage, akademi, hastane, dükkân kapıları) oyunun kapı noktalarında kalır; plan onların çevresinden dolaşır.

const STREET_TEX := {
	"suna": "wind_sandstone_pave", "kiri": "water_wet_stone", "kumo": "earth_stone_step", "iwa": "earth_stone_step",
	"ame": "rain_wet_concrete", "kusa": "fire_path", "taki": "fire_path", "oto": "fire_gravel", "yu": "hot_travertine",
	"shimo": "frost_snow_packed", "tani": "wind_clay_cracked", "nami": "fire_path", "tetsu": "frost_snow_packed",
	"uzushio": "fire_cobble",
}
const CELL := 32.0

var VB
var root: Node3D
var vid := ""
var c := Vector2.ZERO
var r := 250.0
var kit: Dictionary
var taken: Array   # [xz, yarıçap] önemli yapılar (çağıran doldurur)
var rng := RandomNumberGenerator.new()
var streets: Array = []   # {pts, hw, kind}
var sgrid := {}           # hücre -> [[a, b, hw]]
var obbs: Array = []      # [merkez, u, yarı en, yarı derinlik]
var ogrid := {}
var gates: Array = []     # açı (radyan, c'den sin/cos ile)
var plaza_r := 30.0
var market := -1          # pazar caddesinin streets sırası
var edge_ph := [0.0, 0.0, 0.0]
var axis := 0.0   # ızgaranın yönü (ana kapıya bakar)
var stats := {"ev": 0, "fener": 0, "bank": 0, "saksı": 0, "tabela": 0, "tezgâh": 0, "simge": 0, "çevre": 0}


func run(vb, root_: Node3D, vid_: String, c_: Vector2, r_: float, kit_: Dictionary, taken_: Array) -> Dictionary:
	VB = vb
	root = root_
	vid = vid_
	c = c_
	r = r_
	kit = kit_
	taken = taken_
	rng.seed = hash(vid + "_plan")
	# yapılaşmış alan: köy bölgesinin yarıçapı (1100 m'ye varıyor) değil, önemli binaların yayıldığı alan + bir mahalle
	var far := 0.0
	for t in taken:
		far = maxf(far, (t[0] as Vector2).distance_to(c) + float(t[1]))
	r = clampf(far + 50.0, 150.0, minf(420.0, r_ * 0.6))
	plaza_r = clampf(r * 0.1, 18.0, 34.0)
	# merkezde önemli bina varsa (Suna Kazekage, Kumo Raikage...) meydan onun önüne, ana yola bakan yanına kurulur
	for t in taken:
		if (t[0] as Vector2).distance_to(c) < float(t[1]) + plaza_r * 0.5:
			var tow := Vector2(0, 1)
			var best := 1e9
			for k in 16:
				var a := TAU * k / 16.0
				var q := (t[0] as Vector2) + Vector2(sin(a), cos(a)) * (float(t[1]) + 30.0)
				var rd := Game.road_dist(q.x, q.y)
				if rd < best:
					best = rd
					tow = Vector2(sin(a), cos(a))
			c = (t[0] as Vector2) + tow * (float(t[1]) + plaza_r + 3.0)
			break
	edge_ph = [rng.randf() * TAU, rng.randf() * TAU, rng.randf() * TAU]
	_find_gates()
	_lay_streets()
	_paint()
	_plaza()
	_market_row()
	_houses()
	_street_props()
	_perimeter()
	return stats


# ---------------------------------------------------------------- yardımcılar
## köyün düzensiz dış çizgisi (daire değil): açıya göre yarıçap
func _edge(a: float) -> float:
	return r * (0.86 + 0.08 * sin(2.0 * a + edge_ph[0]) + 0.05 * sin(3.0 * a + edge_ph[1]) + 0.03 * sin(5.0 * a + edge_ph[2]))


func _inside(p: Vector2, margin := 0.0) -> bool:
	var d := p - c
	return d.length() + margin < _edge(atan2(d.x, d.y))


func _pt(a: float, d: float) -> Vector2:
	return c + Vector2(sin(a), cos(a)) * d


func _cells(a: Vector2, b: Vector2, grow: float) -> Array:
	var out := []
	var lo := Vector2(minf(a.x, b.x), minf(a.y, b.y)) - Vector2.ONE * grow
	var hi := Vector2(maxf(a.x, b.x), maxf(a.y, b.y)) + Vector2.ONE * grow
	for cx in range(floori(lo.x / CELL), floori(hi.x / CELL) + 1):
		for cz in range(floori(lo.y / CELL), floori(hi.y / CELL) + 1):
			out.append(Vector2i(cx, cz))
	return out


func _add_street(pts: PackedVector2Array, hw: float, kind: String) -> int:
	streets.append({"pts": pts, "hw": hw, "kind": kind})
	for i in pts.size() - 1:
		for k in _cells(pts[i], pts[i + 1], hw + 2.0):
			if not sgrid.has(k):
				sgrid[k] = []
			sgrid[k].append([pts[i], pts[i + 1], hw, kind == "cadde"])
	return streets.size() - 1


## yalnız ana sokaklara (köyün kendi sokakları / ana cadde) kenar uzaklığı
func _main_gap(p: Vector2) -> float:
	var best := 1e9
	for s in sgrid.get(Vector2i(floori(p.x / CELL), floori(p.y / CELL)), []):
		if s[3]:
			best = minf(best, Geometry2D.get_closest_point_to_segment(p, s[0], s[1]).distance_to(p) - float(s[2]))
	return best


## en yakın sokağın kenarına uzaklık (negatif: sokağın içinde)
func _street_gap(p: Vector2) -> float:
	var best := 1e9
	for s in sgrid.get(Vector2i(floori(p.x / CELL), floori(p.y / CELL)), []):
		var q := Geometry2D.get_closest_point_to_segment(p, s[0], s[1])
		best = minf(best, q.distance_to(p) - float(s[2]))
	return best


func _taken_hit(p: Vector2, rad: float) -> bool:
	for t in taken:
		if p.distance_to(t[0]) < rad + float(t[1]):
			return true
	return false


func _obb_corners(o: Array) -> Array:
	var u: Vector2 = o[1]
	var v := Vector2(-u.y, u.x)
	var m: Vector2 = o[0]
	return [m + u * o[2] + v * o[3], m - u * o[2] + v * o[3], m - u * o[2] - v * o[3], m + u * o[2] - v * o[3]]


func _obb_hit(a: Array, b: Array) -> bool:
	var ca := _obb_corners(a)
	var cb := _obb_corners(b)
	for ax in [a[1], Vector2(-a[1].y, a[1].x), b[1], Vector2(-b[1].y, b[1].x)]:
		var amin := 1e9
		var amax := -1e9
		var bmin := 1e9
		var bmax := -1e9
		for p in ca:
			var d: float = (p as Vector2).dot(ax)
			amin = minf(amin, d)
			amax = maxf(amax, d)
		for p in cb:
			var d2: float = (p as Vector2).dot(ax)
			bmin = minf(bmin, d2)
			bmax = maxf(bmax, d2)
		if amax < bmin or bmax < amin:
			return false
	return true


## parsel boş mu: başka yapı, sokak, önemli bina, köy sınırı, dik yamaç, su
func _lot_ok(o: Array, street_clear: float) -> bool:
	var m: Vector2 = o[0]
	var rad := Vector2(o[2], o[3]).length()
	if not _inside(m, rad) or m.distance_to(c) - rad < plaza_r + 2.0:
		return false
	if _taken_hit(m, rad * 0.8):
		return false
	var cs := _obb_corners(o)
	cs.append(m)
	var hmin := 1e9
	var hmax := -1e9
	for p in cs:
		if _street_gap(p) < street_clear:
			return false
		var hh := Game.terrain_height(p.x, p.y)
		hmin = minf(hmin, hh)
		hmax = maxf(hmax, hh)
	if hmax - hmin > 3.5 or hmin < 0.6:   # dik yamaç / deniz kıyısı
		return false
	for k in _cells(m, m, rad):
		for j in ogrid.get(k, []):
			if _obb_hit(o, obbs[j]):
				return false
	return true


func _mark(o: Array) -> void:
	obbs.append(o)
	var j := obbs.size() - 1
	var rad := Vector2(o[2], o[3]).length()
	for k in _cells(o[0], o[0], rad):
		if not ogrid.has(k):
			ogrid[k] = []
		ogrid[k].append(j)


func _dims(nm: String) -> Vector2:
	VB._prep(nm)
	var bb: AABB = VB._aabb.get(nm, AABB(Vector3(-4, 0, -4), Vector3(8, 6, 8)))
	return Vector2(maxf(bb.size.x, 1.0), maxf(bb.size.z, 1.0))


## yapıyı (ön yüzü 'face' yönüne bakan) m merkezine koy; boşsa yerleştirir
func _put(nm: String, m: Vector2, face: Vector2, clear: float, batch := true) -> bool:
	if not VB.has_model(nm):
		return false
	var dm := _dims(nm)
	var u := Vector2(face.y, -face.x)   # genişlik ekseni (ön yüze dik)
	var o := [m, u.normalized(), dm.x * 0.5 + 0.4, dm.y * 0.5 + 0.4]
	if not _lot_ok(o, clear):
		return false
	if VB._place(root, null, nm, m.x, m.y, atan2(face.x, face.y), true, batch) == null:
		return false
	_mark(o)
	return true


# ---------------------------------------------------------------- 1) kapılar: var olan yolların köy sınırını kestiği açılar
func _find_gates() -> void:
	var n := 96
	var dd: Array = []
	for i in n:
		var a := TAU * i / n
		var p := _pt(a, _edge(a) * 1.05)
		dd.append(Game.road_dist(p.x, p.y))
	var cands: Array = []
	for i in n:
		var d0: float = dd[i]
		if d0 < 14.0 and d0 <= dd[(i + n - 1) % n] and d0 < dd[(i + 1) % n]:
			cands.append([d0, TAU * i / n])
	cands.sort_custom(func(x, y): return x[0] < y[0])
	for cd in cands:
		var a: float = cd[1]
		var near := false
		for g in gates:
			if absf(angle_difference(g, a)) < 0.9:
				near = true
		if not near and gates.size() < 5:
			gates.append(a)
	# en az 4 kapı (yol gelmeyen yönlere eşit aralıkla tamamlanır), küçük köyde en az 3
	var want := 4 if r > 200.0 else 3
	var a0 := rng.randf() * TAU if gates.is_empty() else float(gates[0])
	var k := 0
	while gates.size() < want and k < 16:
		var cand := a0 + TAU * float(k) / float(want)
		var ok := true
		for g in gates:
			if absf(angle_difference(g, cand)) < TAU / float(want) * 0.6:
				ok = false
		if ok:
			gates.append(cand)
		k += 1
	gates.sort()


# ---------------------------------------------------------------- 2) sokak ağı: ana kapıya hizalı ızgara (Konoha gibi bloklar)
## blok: iki sıra ev sırt sırta (sokak + parsel + arka bahçe + parsel + sokak); dış çizgide sokak biter, köy organik kenarlı
func _lay_streets() -> void:
	axis = float(gates[0]) if not gates.is_empty() else 0.0
	# köyün kendi sokak ağı (zemine boyalı, köylülerin yürüdüğü yollar) varsa plan onu kullanır: evler o sokaklara dizilir
	var n_old := _old_streets()
	var u := Vector2(sin(axis), cos(axis))      # ana cadde yönü (meydandan ana kapıya)
	var v := Vector2(u.y, -u.x)
	var BU := 62.0 if r > 220.0 else 54.0       # ana cadde boyunca blok boyu
	var BV := 46.0 if r > 220.0 else 42.0       # karşı yönde blok derinliği (iki parsel sırası)
	for dirk in 2:
		var along: Vector2 = u if dirk == 0 else v
		var across: Vector2 = v if dirk == 0 else u
		var B: float = BV if dirk == 0 else BU
		var kmax := int(r / B) + 1
		for k in range(-kmax, kmax + 1):
			var off := k * B
			var main := k == 0
			var run := PackedVector2Array()
			var d := -r * 1.1
			while d <= r * 1.1:
				var p := c + across * off + along * d
				var ok := _inside(p, -2.0) and (main or p.distance_to(c) > plaza_r - 1.0)
				if n_old >= 4:
					# köyün kendi sokakları var: ızgara yalnız aralarını dolduran ara sokak (ana sokağa 16 m'den yaklaşınca biter)
					ok = ok and _main_gap(p) > 16.0
				if ok:
					run.append(p)
				if (not ok or d + 8.0 > r * 1.1) and run.size() >= 3:
					var si := _add_street(run, 4.5 if main and n_old < 4 else 3.0, "cadde" if main and n_old < 4 else "ara")
					if main and dirk == 0 and market < 0 and n_old < 4:
						market = si
					run = PackedVector2Array()
				elif not ok:
					run = PackedVector2Array()
				d += 8.0
	# ana kapı caddeleri: ızgaranın kenarından kapıya (dünya yoluna bağlanır)
	for g in (gates if n_old < 4 else []):
		var a := float(g)
		var e0 := _edge(a) - 6.0
		var pts := PackedVector2Array()
		var d2 := e0 - 30.0
		while d2 <= e0 + 40.0:
			pts.append(_pt(a, d2))
			d2 += 8.0
		_add_street(pts, 4.0, "kapı")


## Game.roads: köy içi sokaklar (kind street, a = köy) + köyden geçen yollar; harita koordinatı (x, -z)
func _old_streets() -> int:
	var n0 := streets.size()
	var best_len := 0.0
	for rd in Game.roads:
		var kind := String(rd.get("kind", ""))
		if kind == "path":
			continue
		if kind == "street" and String(rd.get("a", "")) != vid:
			continue
		var src: PackedVector2Array = rd["pts"]
		var dense := PackedVector2Array()
		for i in src.size() - 1:
			var a := Vector2(src[i].x, -src[i].y)
			var b := Vector2(src[i + 1].x, -src[i + 1].y)
			var nseg := maxi(1, int(a.distance_to(b) / 8.0))
			for k in nseg:
				dense.append(a.lerp(b, float(k) / nseg))
		if src.size() > 0:
			dense.append(Vector2(src[src.size() - 1].x, -src[src.size() - 1].y))
		var run := PackedVector2Array()
		for i in dense.size():
			var ok := _inside(dense[i], -2.0)
			if ok:
				run.append(dense[i])
			if (not ok or i == dense.size() - 1) and run.size() >= 3:
				var si := _add_street(run, 7.2 if kind == "road" else 8.0, "cadde")   # boyalı şeridin görünen yarı genişliği (Game.road_edge_dist)
				streets[si]["paint"] = false   # zaten boyalı
				var ln := run.size() * 8.0
				var near := 1e9
				for q in run:
					near = minf(near, q.distance_to(c))
				if near < plaza_r + 30.0 and ln > best_len:
					best_len = ln
					market = si
				run = PackedVector2Array()
			elif not ok:
				run = PackedVector2Array()
	return streets.size() - n0


# ---------------------------------------------------------------- 3) zemin döşemesi (sokak şeritleri + meydan)
func _paint() -> void:
	var tn: String = STREET_TEX.get(vid, "fire_path")
	var tex = load("res://assets/world_bl/ground/%s.png" % tn)
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = tex
	mat.uv1_scale = Vector3(1, 1, 1)
	mat.roughness = 1.0
	mat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tile := 6.0
	for s in streets:
		if not s.get("paint", true):
			continue
		var pts: PackedVector2Array = s["pts"]
		var hw: float = s["hw"]
		var vacc := 0.0
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[i + 1]
			var dir := (b - a).normalized()
			var nrm := Vector2(-dir.y, dir.x)
			if _taken_hit((a + b) * 0.5, 1.0):
				vacc += a.distance_to(b)
				continue   # önemli binanın içinden geçmez
			var q := [a + nrm * hw, a - nrm * hw, b + nrm * hw, b - nrm * hw]
			var y := []
			for p in q:
				y.append(Game.terrain_height(p.x, p.y) + 0.06)
			var v0 := vacc / tile
			vacc += a.distance_to(b)
			var v1 := vacc / tile
			var u1 := hw * 2.0 / tile
			var V := [Vector3(q[0].x, y[0], q[0].y), Vector3(q[1].x, y[1], q[1].y), Vector3(q[2].x, y[2], q[2].y), Vector3(q[3].x, y[3], q[3].y)]
			var U := [Vector2(0, v0), Vector2(u1, v0), Vector2(0, v1), Vector2(u1, v1)]
			for idx in [0, 2, 1, 1, 2, 3]:
				st.set_normal(Vector3.UP)
				st.set_uv(U[idx])
				st.add_vertex(V[idx])
	# meydan: dolu disk
	var seg := 48
	for i in seg:
		var a1 := TAU * i / seg
		var a2 := TAU * (i + 1) / seg
		var P := [c, _pt(a1, plaza_r), _pt(a2, plaza_r)]
		for p in P:
			st.set_normal(Vector3.UP)
			st.set_uv((p as Vector2) / tile)
			st.add_vertex(Vector3(p.x, Game.terrain_height(p.x, p.y) + 0.08, p.y))
	var mi := MeshInstance3D.new()
	mi.name = "KoyPlan_zemin"
	mi.mesh = st.commit()
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 900.0
	root.add_child(mi)


func _first(words: Array) -> String:
	for w in words:
		var nm := vid + "_" + String(w)
		if VB.has_model(nm):
			return nm
	return ""


## köyün kendi eşyası; yoksa ortak parça (küçük köylerde fener / bank / saksı modeli yok)
const COMMON := {"lamp": ["common:stone_toro", "common:street_lamp"], "bench": ["common:bench_red"], "planter": ["common:planter_bonsai"],
	"stall": ["common:vending_cart"], "signpost": [], "well": ["common:well_stone"]}


func _props_like(word: String) -> Array:
	var out: Array = []
	for nm in kit.get("props", []):
		if String(nm).contains(word) and VB.has_model(nm):
			out.append(nm)
	if out.is_empty():
		for nm in COMMON.get(word, []):
			if VB.has_model(nm):
				out.append(nm)
	return out


# ---------------------------------------------------------------- 4) meydan: ortada simge, çevrede bank + saksı + fener
func _plaza() -> void:
	var mid := ""
	for w in ["cistern", "water_tank", "well", "treaty_stone", "old_shrine", "fountain"]:
		mid = _first([w])
		if mid != "":
			break
	if mid == "" and VB.has_model("common:well_stone"):
		mid = "common:well_stone"
	if mid == "" and not kit.get("decor", []).is_empty():
		mid = String(kit["decor"][0])
	if mid != "" and not _taken_hit(c, 4.0):
		if VB._place(root, null, mid, c.x, c.y, 0.0, true, false) != null:
			stats["simge"] += 1
	var benches := _props_like("bench")
	var planters := _props_like("planter")
	var lamps := _props_like("lamp")
	var n := int(TAU * plaza_r / 11.0)
	for i in n:
		var a := TAU * (i + 0.5) / n
		var p := _pt(a, plaza_r - 2.2)
		var close := false
		for g in gates:
			if absf(angle_difference(g, a)) * plaza_r < 7.0:
				close = true
		if close or _taken_hit(p, 2.0):
			continue
		var face := (c - p).normalized()
		var pick: Array = benches if i % 3 != 2 else (planters if not planters.is_empty() else lamps)
		if pick.is_empty():
			continue
		if VB._place(root, null, pick[0], p.x, p.y, atan2(face.x, face.y), true, true) != null:
			stats["bank" if pick == benches else "saksı"] += 1
	# kapı girişlerinde iki yanda saksı / fener
	for g in gates:
		for sd in [-1.0, 1.0]:
			var p2: Vector2 = _pt(float(g), _edge(float(g)) + 4.0) + Vector2(cos(float(g)), -sin(float(g))) * float(sd) * 7.0
			var pk: Array = planters if not planters.is_empty() else lamps
			if not pk.is_empty() and not _taken_hit(p2, 2.0):
				if VB._place(root, null, pk[0], p2.x, p2.y, float(g) + PI, true, true) != null:
					stats["saksı"] += 1


# ---------------------------------------------------------------- 5) pazar: ilk ana caddenin iki yanında tezgâh sırası
func _market_row() -> void:
	var stalls := _props_like("stall")
	for nm in kit.get("decor", []):
		if String(nm).contains("stall") and VB.has_model(nm) and not nm in stalls:
			stalls.append(nm)
	if stalls.is_empty() or market < 0:
		return
	var s: Dictionary = streets[market]
	var pts: PackedVector2Array = s["pts"]
	var hw: float = s["hw"]
	var i := 1
	var placed := 0
	while i < pts.size() - 1:
		var dc := pts[i].distance_to(c)
		if dc < plaza_r + 3.0 or dc > plaza_r + 110.0:
			i += 1
			continue
		var dir := (pts[i + 1] - pts[i - 1]).normalized()
		var nrm := Vector2(-dir.y, dir.x)
		for sd in [-1.0, 1.0]:
			var nm: String = stalls[(i / 1 + (0 if sd < 0 else 1)) % stalls.size()]
			var dm := _dims(nm)
			var m: Vector2 = pts[i] + nrm * float(sd) * (hw + 1.0 + dm.y * 0.5)
			if _put(nm, m, -nrm * float(sd), 0.2):
				placed += 1
		i += 1
	stats["tezgâh"] = placed


# ---------------------------------------------------------------- 6) evler: her sokağın iki yanında, sokağa bakan sıra
func _houses() -> void:
	var hl: Array = []
	for nm in kit.get("house", []):
		if VB.has_model(nm):
			hl.append(nm)
	if hl.is_empty():
		return
	# önce ana caddeler, sonra halkalar, sonra ara caddeler (önemli sokak önce dolsun)
	var order: Array = []
	for kind in ["cadde", "ara", "kapı"]:
		for si in streets.size():
			if streets[si]["kind"] == kind:
				order.append(si)
	for si in order:
		var s: Dictionary = streets[si]
		var pts: PackedVector2Array = s["pts"]
		var hw: float = s["hw"]
		# sokak boyunca yay uzunluğu
		var acc := PackedFloat32Array([0.0])
		for i in range(1, pts.size()):
			acc.append(acc[i - 1] + pts[i].distance_to(pts[i - 1]))
		var total: float = acc[acc.size() - 1]
		for sd in [-1.0, 1.0]:
			var t := 4.0
			var blk := -1
			var nm: String = hl[0]
			while t < total - 4.0:
				# mahalle: ~60 m'lik blokta aynı ev tipi (köyde dokusu tutarlı), blok değişince tip değişir
				var b := int(t / 60.0)
				if b != blk:
					blk = b
					nm = hl[absi(hash(Vector3i(si, b, int(sd)))) % hl.size()]
				var dm := _dims(nm)
				var tm := t + dm.x * 0.5
				var pa := _along(pts, acc, tm)
				var p: Vector2 = pa[0]
				var dir: Vector2 = pa[1]
				var nrm: Vector2 = Vector2(-dir.y, dir.x) * float(sd)
				var m: Vector2 = p + nrm * (hw + 1.6 + dm.y * 0.5)
				if _put(nm, m, -nrm, 1.0):
					stats["ev"] += 1
					t += dm.x + rng.randf_range(0.8, 2.0)
				else:
					t += 3.0


func _along(pts: PackedVector2Array, acc: PackedFloat32Array, t: float) -> Array:
	var i := acc.bsearch(t) - 1
	i = clampi(i, 0, pts.size() - 2)
	var seg := maxf(0.001, acc[i + 1] - acc[i])
	var f := clampf((t - acc[i]) / seg, 0.0, 1.0)
	return [pts[i].lerp(pts[i + 1], f), (pts[i + 1] - pts[i]).normalized()]


# ---------------------------------------------------------------- 7) sokak eşyası: fener aralıklı, tabela kavşakta
func _street_props() -> void:
	var lamps := _props_like("lamp")
	var signs := _props_like("signpost")
	for s in streets:
		var pts: PackedVector2Array = s["pts"]
		var hw: float = s["hw"]
		var every := 22.0 if s["kind"] == "cadde" else 40.0
		var acc := PackedFloat32Array([0.0])
		for i in range(1, pts.size()):
			acc.append(acc[i - 1] + pts[i].distance_to(pts[i - 1]))
		var total: float = acc[acc.size() - 1]
		var t := every * 0.5
		var side := 1.0
		while t < total and not lamps.is_empty():
			var pa := _along(pts, acc, t)
			var nrm: Vector2 = Vector2(-pa[1].y, pa[1].x) * side
			var p: Vector2 = pa[0] + nrm * (hw + 0.7)
			if not _taken_hit(p, 1.5) and p.distance_to(c) > plaza_r + 1.0:
				if VB._place(root, null, lamps[0], p.x, p.y, atan2(-nrm.x, -nrm.y), true, true) != null:
					stats["fener"] += 1
			t += every
			side = -side
	# kavşaklarda tabela: ana caddenin her ikinci kesişiminde, köşede
	if signs.is_empty():
		return
	var u2 := Vector2(sin(axis), cos(axis))
	var v2 := Vector2(u2.y, -u2.x)
	for k in range(-6, 7, 2):
		if k == 0:
			continue
		var p2: Vector2 = c + u2 * k * (62.0 if r > 220.0 else 54.0) + v2 * 6.5 + u2 * 6.5
		if _inside(p2) and not _taken_hit(p2, 1.5):
			if VB._place(root, null, signs[0], p2.x, p2.y, axis, true, true) != null:
				stats["tabela"] += 1


# ---------------------------------------------------------------- 8) köy çevresi: kitin çevre parçaları düzenli aralıkla, kapılar açık
func _perimeter() -> void:
	var ring: Array = []
	for nm in kit.get("ring", []):
		if VB.has_model(nm):
			ring.append(nm)
	var deco: Array = []
	for nm in kit.get("decor", []):
		if VB.has_model(nm) and not String(nm).contains("stall"):
			deco.append(nm)
	if not ring.is_empty():
		var nm0: String = ring[0]
		var w := maxf(6.0, _dims(nm0).x)
		var n := int(TAU * r * 0.95 / w)
		for i in n:
			var a := TAU * (i + 0.5) / n
			var gate := false
			for g in gates:
				if absf(angle_difference(g, a)) * _edge(a) < 12.0:
					gate = true
			if gate:
				continue
			var p := _pt(a, _edge(a) + 6.0)
			if _taken_hit(p, 3.0) or Game.road_dist(p.x, p.y) < 6.0:
				continue
			if VB._place(root, null, ring[i % ring.size()], p.x, p.y, a + PI, true, true) != null:
				stats["çevre"] += 1
	# simge parçaları: her kapının hemen dışında birer tane (köye giren onu görür)
	for i in gates.size():
		if deco.is_empty():
			break
		var nm2: String = deco[i % deco.size()]
		var a2 := float(gates[i]) + 16.0 / r
		var p2 := _pt(a2, _edge(a2) + 14.0)
		if _put(nm2, p2, (c - p2).normalized(), 1.0, false):
			stats["simge"] += 1
