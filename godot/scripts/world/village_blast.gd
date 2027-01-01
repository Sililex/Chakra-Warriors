extends RefCounted
## Köyün örnekli ev olmayan binaları da (Kage kulesi, akademi, hastane, dükkân, sur...) dev darbeyle yıkılır.
## Bina = üst üste / yan yana çarpışma şekilleri kümesi, darbe yerinden fizik sorgusuyla bulunur; görüntüsü birleşik köy
## karolarından MeshCut ile çıkarılır. strip() örnekli evlerin uzak kabuğunu ve üstündeki süsleri de aynı yolla kaldırır.

const MC = preload("res://scripts/world/mesh_cut.gd")
const MmSleep = preload("res://scripts/world/mm_sleep.gd")
const SAN = preload("res://scripts/world/santiye.gd")
const COKUS = preload("res://scripts/world/cokus.gd")
const CELL := 64.0
## Zemini tutan / iki yeri bağlayan parçalar bina değildir, yıkılmaz: altları boş, yok olunca köyde delik kalıyordu
const ALTYAPI := ["stair", "merdiven", "basamak", "kopru", "bridge", "ramp", "gecit", "iskele", "konoha_set_", "_set_", "wall_slope", "cliff",
	"terrace", "quay", "jetty", "pier_walk", "walkway", "am_set", "yamac", "kanyon", "selale", "s2_kaya"]   # set duvarı, rıhtım, kaya


static func altyapi(nm: String) -> bool:
	if "_esya_" in nm:   # duvara dayalı merdiven: binasıyla birlikte iner
		return false
	for w in ALTYAPI:
		if w in nm:
			return not LazyFx.g("VillageRuin")._has_ruin(nm)
	return false


static var _idx := {}      # köy kökü kimliği -> {ref, mesh: {hücre: [[düğüm, kutu]]}, mm: {hücre: [...]}, cs: {hücre: [[şekil, iz]]}, occ, n}
static var _q: Array = []  # sırada çökecek binalar [küme, darbe yeri]
static var _down: Array = []
static var _cs_used := {}  # çarpışma şekli kimliği -> true (yıkık / sırada)
static var _seq := 0


static func _index(root: Node) -> Dictionary:
	var k := root.get_instance_id()
	if _idx.has(k):
		return _idx[k]
	for o in _idx.keys():
		if _idx[o]["ref"].get_ref() == null:
			_idx.erase(o)
	warm(root, 1 << 40)   # hazırlık yarımsa kaldığı yerden bitirilir (baştan kurmak Suna'da ilk vuruşu 0,6 sn tutuyordu)
	return _idx[k]


static func _index_one(n: Node, e: Dictionary) -> void:
	if n is OccluderInstance3D:
		e["occ"].append(weakref(n))
		return
	if not n is GeometryInstance3D or n is GPUParticles3D or n is CPUParticles3D:
		return
	var d := "mm" if n is MultiMeshInstance3D else "mesh"
	if d == "mm" and (n.multimesh == null or n.multimesh.mesh == null):
		return
	if n is MeshInstance3D and (n.skin != null or n.mesh == null):
		return   # insan / hayvan modeli
	var ab: AABB = n.global_transform * n.get_aabb()
	if ab.size.x > 3000.0 or ab.size.z > 3000.0:
		return
	var it := [weakref(n), ab]
	for gx in range(floori(ab.position.x / CELL), floori(ab.end.x / CELL) + 1):
		for gz in range(floori(ab.position.z / CELL), floori(ab.end.z / CELL) + 1):
			var gk := Vector2i(gx, gz)
			if not e[d].has(gk):
				e[d][gk] = []
			e[d][gk].append(it)


## Yıkılabilecek çarpışma parçaları (2026-12-23): fizik sorgusu üçgen ağının her üçgenini ayrı sonuç sayıyor, 4096 sınırı büyük
## duvarlarla doluyor, vurulan ev listeye girmiyordu (Konoha / Suna'da vuruşların çoğu) ve sorgu tek karede 20 ms sürüyordu.
static func _index_cs(cs: Node, e: Dictionary) -> void:
	if not cs is CollisionShape3D or cs.shape == null or not (cs.get_parent() as StaticBody3D).collision_layer & 1:
		return
	var f := _foot(cs)
	if cs.has_meta("altyapi"):
		if not f.is_empty():
			_izgara(e["koru"], f, [weakref(cs), f])
		return
	# yar / Hokage yüzleri kalır; adı belli bina (yıkık modeli olan) ne kadar yüksek olursa olsun yıkılır (2026-12-23: Ame ve Suna
	# kuleleri 35 m'den yüksek diye uçurum sayılıp hiç yıkılmıyordu)
	if f.is_empty() or (not cs.has_meta("yapi") and (float(f[8]) > 155.0 or float(f[7]) > 75.0 or (cs.shape is ConcavePolygonShape3D and float(f[8]) > 35.0))):
		return
	_izgara(e["cs"], f, [weakref(cs), f])


## İzin eğik duruşunu da kapsayan yarı ölçüler (x, z)
static func _yari(f: Array) -> Vector2:
	if f[6]:
		return Vector2(float(f[4]), float(f[4]))
	var c := absf(float(f[2]))
	var s := absf(float(f[3]))
	return Vector2(float(f[4]) * c + float(f[5]) * s, float(f[4]) * s + float(f[5]) * c)


static func _izgara(tbl: Dictionary, f: Array, it: Array) -> void:
	var h := _yari(f)
	for gx in range(floori((float(f[0]) - h.x) / CELL), floori((float(f[0]) + h.x) / CELL) + 1):
		for gz in range(floori((float(f[1]) - h.y) / CELL), floori((float(f[1]) + h.y) / CELL) + 1):
			var gk := Vector2i(gx, gz)
			if not tbl.has(gk):
				tbl[gk] = []
			tbl[gk].append(it)


## Dizin ilk patlamada tek karede ~150 ms sürüyordu: kaçak oyuncu köye girince karelere yayılarak önceden hazırlanır
static var _warm := {}   # {ref, e, st}
static func warm(root: Node, butce := 1500) -> void:
	if root == null or _idx.has(root.get_instance_id()):
		_warm = {}
		return
	if _warm.is_empty() or _warm["ref"].get_ref() != root:
		_warm = {"ref": weakref(root), "st": [root], "e": {"ref": weakref(root), "mesh": {}, "mm": {}, "cs": {}, "koru": {}, "occ": [], "n": 0}}
	var t0 := Time.get_ticks_usec()
	var st: Array = _warm["st"]
	while not st.is_empty():
		var n = st.pop_back()
		if is_instance_valid(n) and n.is_inside_tree():
			if n is VisualInstance3D:
				_index_one(n, _warm["e"])
			elif n is CollisionShape3D:
				_index_cs(n, _warm["e"])
			if n is StaticBody3D or not n is CollisionObject3D:
				st.append_array(n.get_children())
		if Time.get_ticks_usec() - t0 > butce:
			return
	_idx[root.get_instance_id()] = _warm["e"]
	_warm = {}


static func _near(tbl: Dictionary, f: Array) -> Array:
	var r := float(f[7]) + 3.0
	var out: Array = []
	var seen := {}
	for gx in range(floori((float(f[0]) - r) / CELL), floori((float(f[0]) + r) / CELL) + 1):
		for gz in range(floori((float(f[1]) - r) / CELL), floori((float(f[1]) + r) / CELL) + 1):
			for it in tbl.get(Vector2i(gx, gz), []):
				var ab: AABB
				if it[1] is AABB:
					ab = it[1]
				else:
					var yh := _yari(it[1])
					ab = AABB(Vector3(float(it[1][0]) - yh.x, 0.0, float(it[1][1]) - yh.y), Vector3(yh.x, 0.0, yh.y) * 2.0)
				if ab.position.x > float(f[0]) + r or ab.end.x < float(f[0]) - r or ab.position.z > float(f[1]) + r or ab.end.z < float(f[1]) - r:
					continue
				var id: int = it[0].get_instance_id()
				if not seen.has(id):
					seen[id] = true
					out.append(it)
	return out


## Taban izlerinin içindeki her görüntüyü kaldır: karo üçgenleri, ayrı süs düğümleri, örnekli süsler. Geri alma kaydı döner.
static func strip(root: Node, feet: Array, skip_mm: Dictionary) -> Dictionary:
	_seq += 1
	var u := {"id": _seq, "root": weakref(root), "cut": [], "hid": [], "inst": []}
	var ix := _index(root)
	for f0 in feet:
		var f: Array = (f0 as Array).duplicate()
		if f.size() == 11:
			f.append(18.0)   # mesh_cut.gd'deki varsayılan çatı payı
		if f.size() == 12:
			f.append(Game.terrain_height(float(f[0]), float(f[1])))
		var koru: Array = _near(ix["koru"], f).map(func(q): return q[1])
		for it in _near(ix["mesh"], f):
			var n = it[0].get_ref()
			if n == null or not is_instance_valid(n):
				continue
			var ab: AABB = it[1]
			var c := ab.get_center()
			var foot2 := float(f[7]) * 2.0 + 2.0
			if n is MeshInstance3D and n.mesh is ArrayMesh and maxf(ab.size.x, ab.size.z) > 6.0:
				if ab.end.y > float(f[9]) + 0.6:
					MC.cut(n, _seq, f, koru)
					u["cut"].append(it[0])
			elif n.visible and c.y > float(f[9]) + 0.6 and maxf(ab.size.x, ab.size.z) < foot2 and MC.in_foot(f, c.x, c.z, float(f[10])) and not MC.korunur(koru, c):
				n.visible = false
				u["hid"].append(it[0])
		for it in _near(ix["mm"], f):
			var mn = it[0].get_ref()
			if mn == null or not is_instance_valid(mn) or mn.multimesh == null or skip_mm.has(mn.multimesh):
				continue
			var mm: MultiMesh = mn.multimesh
			if mm.transform_format != MultiMesh.TRANSFORM_3D or mm.mesh == null:
				continue
			MmSleep.wake(mm, true)
			var xs: Array = _xforms(mm)
			var gt: Transform3D = mn.global_transform
			for i in mini(xs.size(), mm.instance_count):
				var xf: Transform3D = xs[i]
				var o: Vector3 = gt * xf.origin
				if o.y > float(f[9]) - 1.0 and o.y < float(f[9]) + float(f[8]) + 12.0 and MC.in_foot(f, o.x, o.z, 0.6) and not MC.korunur(koru, o):
					u["inst"].append([mm, i, xf])
					mm.set_instance_transform(i, Transform3D(xf.basis.scaled(Vector3.ONE * 0.001), xf.origin))
	if not feet.is_empty():
		if int(ix["n"]) == 0:   # yıkık binaların gizleyici kutuları arkasındaki her şeyi yok eder
			for wr in ix["occ"]:
				if wr.get_ref() != null:
					wr.get_ref().set_meta("occ_off", true)
					wr.get_ref().visible = false
		ix["n"] = int(ix["n"]) + 1
	return u


## Örnek dönüşümleri bir kez okunur (ekran kartından geri okuma pahalı)
static func _xforms(mm: MultiMesh) -> Array:
	if mm.has_meta("vb_xf"):
		return mm.get_meta("vb_xf")
	var out: Array = []
	var buf := mm.buffer
	var st := 12 + (4 if mm.use_colors else 0) + (4 if mm.use_custom_data else 0)
	for i in mm.instance_count:
		var o := i * st
		out.append(Transform3D(Vector3(buf[o], buf[o + 4], buf[o + 8]), Vector3(buf[o + 1], buf[o + 5], buf[o + 9]),
			Vector3(buf[o + 2], buf[o + 6], buf[o + 10]), Vector3(buf[o + 3], buf[o + 7], buf[o + 11])))
	mm.set_meta("vb_xf", out)
	return out


static func unstrip(u: Dictionary) -> void:
	for wr in u["cut"]:
		var n = wr.get_ref()
		if n != null and is_instance_valid(n):
			MC.uncut(n, u["id"])
	for wr in u["hid"]:
		if wr.get_ref() != null:
			wr.get_ref().visible = true
	for e in u["inst"]:
		if is_instance_valid(e[0]) and int(e[1]) < e[0].instance_count:
			e[0].set_instance_transform(e[1], e[2])
	var root = u["root"].get_ref()
	if root == null or not _idx.has(root.get_instance_id()):
		return
	var ix: Dictionary = _idx[root.get_instance_id()]
	ix["n"] = maxi(0, int(ix["n"]) - 1)
	if int(ix["n"]) == 0:
		for wr in ix["occ"]:
			if wr.get_ref() != null:
				wr.get_ref().remove_meta("occ_off")
				wr.get_ref().visible = true


## Köyün en üst düğümü (Konoha, Koy_<ad>, Story_<ad>_...)
static func root_of(n: Node) -> Node:
	while n != null and n.get_parent() != null:
		var nm := String(n.name)
		if nm == "Konoha" or nm.begins_with("Koy_") or nm.begins_with("Story_"):
			return n
		n = n.get_parent()
	return null


static func _foot(cs: CollisionShape3D) -> Array:
	var sh = cs.shape
	var gt: Transform3D = cs.global_transform
	var sc := gt.basis.get_scale()
	var o := gt.origin
	if sh is BoxShape3D and gt.basis.y.normalized().y > 0.9:
		var yaw := gt.basis.get_euler().y
		var hx: float = sh.size.x * sc.x * 0.5
		var hz: float = sh.size.z * sc.z * 0.5
		return [o.x, o.z, cos(yaw), sin(yaw), hx, hz, false, sqrt(hx * hx + hz * hz), sh.size.y * sc.y, o.y - sh.size.y * sc.y * 0.5, 1.0]
	if sh is CylinderShape3D:
		var r: float = sh.radius * maxf(sc.x, sc.z)
		return [o.x, o.z, 1.0, 0.0, r, r, true, r, sh.height * sc.y, o.y - sh.height * sc.y * 0.5, 1.0]
	if not (sh is BoxShape3D or sh is ConvexPolygonShape3D or sh is ConcavePolygonShape3D):
		return []
	var ab: AABB = LazyFx.g("VillageRuin")._cs_box(cs)
	var kt = LazyFx.g("VillageRuin")._kutu.get(sh.get_instance_id())
	if kt is AABB and gt.basis.y.normalized().y > 0.99:   # eğik duran evin izi kendi yönünde: çevreleyen kutu yandaki merdiveni / evi de kapsıyordu
		var c1: Vector3 = gt * (kt as AABB).get_center()
		var y1 := gt.basis.get_euler().y
		var h1: Vector3 = (kt as AABB).size * sc * 0.5
		return [c1.x, c1.z, cos(y1), sin(y1), h1.x, h1.z, false, Vector2(h1.x, h1.z).length(), h1.y * 2.0, c1.y - h1.y, 0.6]
	var c := ab.get_center()
	return [c.x, c.z, 1.0, 0.0, ab.size.x * 0.5, ab.size.z * 0.5, false, Vector2(ab.size.x, ab.size.z).length() * 0.5, ab.size.y, ab.position.y, 0.6]


static func _long_foot(cs: CollisionShape3D, f: Array) -> Array:
	var o: Array = f.duplicate()
	if cs.shape is ConvexPolygonShape3D:
		var pts: Array = []
		for q in (cs.shape as ConvexPolygonShape3D).points:
			var w: Vector3 = cs.global_transform * q
			pts.append(Vector2(w.x, w.z))
		var ax := Vector2.RIGHT
		for a in pts:
			for b in pts:
				if (b - a).length() > ax.length():
					ax = b - a
		ax = ax.normalized()
		var lo := Vector2.INF
		var hi := -Vector2.INF
		for a in pts:
			var v := Vector2(a.dot(ax), a.dot(ax.orthogonal()))
			lo = lo.min(v)
			hi = hi.max(v)
		var c: Vector2 = ax * (lo.x + hi.x) * 0.5 + ax.orthogonal() * (lo.y + hi.y) * 0.5
		var he := (hi - lo) * 0.5
		o = [c.x, c.y, ax.x, -ax.y, he.x, he.y, false, he.length(), f[8], f[9], 1.2]
	o[8] = float(o[8]) + 6.0   # tabliyenin altındaki kiriş de iner
	o[9] = float(o[9]) - 5.5
	o.append(0.5)   # üst pay
	return o


## Darbe çevresindeki binaları çökme sırasına koy
## Köyün evleri: anahtar (binanın yeri) -> true. Adı belli binalar (kendi modeli olan); sur, köprü, duvar, teras, tezgâh sayılmaz.
static func _anahtar(yapi: Array) -> Variant:
	if yapi.size() > 3 and yapi[3] is Vector3 and not "_sur_" in String(yapi[0]) and not "_kopru" in String(yapi[0]):
		return Vector3i((yapi[3] as Vector3).round())
	return null


static func _binalar(root: Node) -> Dictionary:
	if root == null:   # köy henüz kurulmadı
		return {}
	var e := _index(root)
	if not e.has("binalar"):
		var out := {}
		for hucre in e["cs"].values():
			for it in hucre:
				var cs = it[0].get_ref()
				var k = _anahtar(cs.get_meta("yapi", [])) if cs != null else null
				if k != null:
					out[k] = true
		e["binalar"] = out
	return e["binalar"]


## [yıkık ev, toplam ev]
static func sayim(root: Node) -> Vector2i:
	var gor := {}
	for g in _down:
		if g["root"].get_ref() == root:
			var k = _anahtar(g.get("yapi", []))
			if k != null:
				gor[k] = true
	return Vector2i(gor.size(), _binalar(root).size())


## Bu oturumda düşen köyler: vid -> köy kökü (weakref). Yıkık evleri yerinde kalır, onarılmaz. Eskiden düşüş anında bütün evler geri
## konup köy baştan taranıyordu: Konoha'da 21 sn hazırlık ve kalıcı 2-4 FPS (ölçüldü 2026-12-26). Kayıt yüklenince village_ruin.gd kurar.
static var tam := {}
static var _tq: Array = []   # düşen köyün çökmeyi bekleyen binaları, uzaktan yakına sıralı
const TAM_YAKIN := 160.0      # bundan uzaktaki bina tozsuz, doğrudan yıkık hâline geçer


static func tam_mi(vid: String, root: Node) -> bool:
	return tam.has(vid) and tam[vid].get_ref() == root


## Yeniden kurulan köy: yıkıntı bölgesi dışından içine daralır (WorldAssault.ruin_r), dışında kalan ev ayağa kalkar. Bütün köyü baştan
## tarayıp her eve iskele kuran eski yol Konoha'yı kilitliyordu (2026-12-26). İskele yalnız oyuncuya en yakın birkaç evde.
const KUR_BANT := 45.0
const KUR_SANTIYE := 6
static var _kur := {}     # vid -> kalkacak binalar, merkeze yakından uzağa (sondan alınır)
static var _kur_t := 0.0


static func _bolge(vid: String) -> Dictionary:
	for z in WorldAssault.ruins():
		if String(z["vid"]) == vid and z.get("total", false):
			return z
	return {}


static func _kur_isle(host: Node) -> void:
	SAN.ek.clear()
	if tam.is_empty() or Game.player == null:
		return
	var tara: bool = absf(host._now - _kur_t) >= 0.25
	var dt: float = clampf(host._now - _kur_t, 0.0, 1.0)
	if tara:
		_kur_t = host._now
	var pp: Vector3 = Game.player.global_position
	for vid in tam.keys():
		var root = tam[vid].get_ref()
		if root == null:
			tam.erase(vid)
			_kur.erase(vid)
			continue
		if VillageFall.down(vid):
			_kur.erase(vid)
			continue
		var z := _bolge(vid)
		if z.is_empty() and not VillageFall.rebuilt(vid):   # başka kayıt yüklendi: köy ayakta olmalı
			tam.erase(vid)
			_kur.erase(vid)
			_tq.clear()
			host.restore_root(root)
			continue
		if not _tq.is_empty():
			if not z.is_empty():
				continue   # yıkıntı daha kuruluyor
			for g in _tq:
				for s in g["shapes"]:
					if is_instance_valid(s):
						_cs_used.erase(s.get_instance_id())
			_tq.clear()
		var m: Vector3 = VillageFall.center(vid)
		if not _kur.has(vid):
			var l0: Array = _down.filter(func(g): return g.get("tam", false) and g["root"].get_ref() == root)
			for g in l0:
				g["uzk"] = Vector2(g["pos"].x - m.x, g["pos"].z - m.z).length()
			l0.sort_custom(func(a, b): return float(a["uzk"]) < float(b["uzk"]))
			_kur[vid] = l0
		var l: Array = _kur[vid]
		if l.is_empty():
			if z.is_empty():
				tam.erase(vid)
				_kur.erase(vid)
			continue
		var rr: float = WorldAssault.ruin_r(z) if not z.is_empty() else -1.0
		var t0 := Time.get_ticks_usec()
		var bekle: Array = []
		var kalkan := {}
		while not l.is_empty() and float(l.back()["uzk"]) > rr and Time.get_ticks_usec() - t0 < 3000 and bekle.size() < 8:
			var g: Dictionary = l.pop_back()
			if SAN.icinde(g, pp, 1.2):
				bekle.append(g)   # üstünde oyuncu var: çekilince kalkar
				continue
			if g.has("san"):
				SAN._disari(g)
				SAN.kapat(g, true, host._now)
			_restore(g)
			kalkan[g["undo"]["id"]] = true
		bekle.reverse()
		l.append_array(bekle)
		if not kalkan.is_empty():
			_down = _down.filter(func(g): return not kalkan.has(g["undo"]["id"]))
		# önümüzdeki sıra: yakındaki birkaç ev iskeleyle, kat kat
		var son: Array = []
		for i in range(l.size() - 1, -1, -1):
			var g: Dictionary = l[i]
			if float(g["uzk"]) < rr - KUR_BANT:
				break
			if g.has("san"):
				SAN.ek.append(g)
				if tara:
					g["ilerleme"] = clampf(maxf(float(g["ilerleme"]) + dt * 0.002, 1.0 - (rr - float(g["uzk"])) / KUR_BANT), 0.03, 0.98)
					SAN._yuksel(g)
			elif tara and not g["yapi"].is_empty() and pp.distance_to(g["pos"]) < 140.0 and rr - float(g["uzk"]) > 6.0:
				son.append(g)
		if tara and not son.is_empty() and SAN.ek.size() < KUR_SANTIYE:
			son.sort_custom(func(a, b): return pp.distance_squared_to(a["pos"]) < pp.distance_squared_to(b["pos"]))
			SAN._basla(son[0], host)
			SAN.ek.append(son[0])


## Köyün ayakta kalan bütün binaları sıraya girer; tick yakından uzağa çökertir
static func hepsini_yik(vid: String, sessiz := false, ic := 1e9) -> void:   # ic: yalnız merkeze bu kadar yakın binalar (yarım kalmış yeniden kurma)
	var root: Node = LazyFx.g("VillageRuin")._root_of(vid)
	if root == null or Game.player == null:
		return
	var gs := {}
	for hucre in _index(root)["cs"].values():
		for it in hucre:
			var cs = it[0].get_ref()
			if cs == null or not cs.is_inside_tree() or cs.disabled or _cs_used.has(cs.get_instance_id()) or not (cs.has_meta("yapi") or cs.has_meta("bina")):
				continue
			if String(cs.get_parent().name).begins_with("Gate_") or String(cs.get_parent().get_parent().name).begins_with("Gate_"):
				continue
			var f: Array = it[1].duplicate()
			var yp: Array = cs.get_meta("yapi", [])
			var k = yp[3] if yp.size() > 3 else cs.get_meta("bina", Vector3(float(f[0]), 0.0, float(f[1])))
			if not gs.has(k):
				gs[k] = {"bridge": false, "feet": [], "shapes": [], "top": -1e9, "alt": 1e9, "yapi": yp, "sahip": cs.get_meta("bina", Vector3.INF) if yp.is_empty() else Vector3.INF}
			var g: Dictionary = gs[k]
			if cs in g["shapes"]:
				continue
			g["feet"].append(f)
			g["shapes"].append(cs)
			g["top"] = maxf(g["top"], float(f[9]) + float(f[8]))
			g["alt"] = minf(g["alt"], float(f[9]))
	var pp: Vector3 = Game.player.global_position
	var mk: Vector3 = VillageFall.center(vid)
	for g in _down:   # dövüşte yıkılmış olanlar da artık köyün yıkıntısı
		if g["root"].get_ref() == root:
			SAN.kapat(g)
			g["tam"] = true
	_kur.erase(vid)
	for g in gs.values():
		var ft: Array = []
		var hep: Array = range(g["feet"].size())
		hep.sort_custom(func(a, b): return float(g["feet"][a][7]) > float(g["feet"][b][7]))
		var sh: Array = []
		for i in hep:
			ft.append(g["feet"][i])
			sh.append(g["shapes"][i])
		g["feet"] = ft
		g["shapes"] = sh
		g["tam"] = true
		if Vector2(float(ft[0][0]) - mk.x, float(ft[0][1]) - mk.z).length() > ic:
			continue
		if float(g["top"]) - float(g["alt"]) < 2.6 or float(ft[0][7]) < 1.8:
			continue
		g.erase("alt")
		g["pos"] = Vector3(float(ft[0][0]), Game.ground_height(float(ft[0][0]), float(ft[0][1])), float(ft[0][1]))
		for s in sh:
			_cs_used[s.get_instance_id()] = true
		g["hazir"] = sessiz   # kayıttan gelen yıkıntı: çökmez, zaten yıkık
		_tq.append(g)
	_tq.sort_custom(func(a, b): return pp.distance_squared_to(a["pos"]) > pp.distance_squared_to(b["pos"]))   # sondan alınır: en yakın önce
	tam[vid] = weakref(root)


static func hit(pos: Vector3, reach: float, host: Node) -> void:
	var vid: String = LazyFx.g("VillageFall").vid_at(pos, 1.1)
	var root: Node = LazyFx.g("VillageRuin")._root_of(vid) if vid != "" else null
	if root == null:
		return
	var ents: Array = []
	for it in _near(_index(root)["cs"], [pos.x, pos.z, 1.0, 0.0, 0.0, 0.0, false, reach + 22.0]):
		var cs = it[0].get_ref()
		if cs == null or not cs.is_inside_tree() or cs.disabled or cs.has_meta("wd_h") or cs.has_meta("wd_reg") or _cs_used.has(cs.get_instance_id()):
			continue
		var b: Node = cs.get_parent()
		if b == host._body or String(b.name).begins_with("Gate_") or String(b.get_parent().name).begins_with("Gate_"):
			continue
		ents.append([it[1].duplicate(), cs])
	ents.sort_custom(func(a, b): return float(a[0][7]) > float(b[0][7]))
	var boylar := {}   # binanın yeri -> (alt, üst): bütün parçalarının ortak boyu
	for e in ents:
		if e[1].has_meta("bina"):
			var bk: Vector3 = e[1].get_meta("bina")
			var u: Vector2 = boylar.get(bk, Vector2(1e9, -1e9))
			boylar[bk] = Vector2(minf(u.x, float(e[0][9])), maxf(u.y, float(e[0][9]) + float(e[0][8])))
	var gs: Array = []
	for e in ents:
		var f: Array = e[0]
		var home = null
		var yp: Array = e[1].get_meta("yapi", [])
		var sahip: Vector3 = e[1].get_meta("bina") if e[1].has_meta("bina") and yp.is_empty() else Vector3.INF
		var boy: float = float(f[8]) if sahip == Vector3.INF else maxf(float(f[8]), boylar[sahip].y - boylar[sahip].x)
		for g in gs:
			# adı belli iki bina ayrı ayrı yıkılır; iz kutusuna düşme kuralı yalnız adsız parçalar için (2026-12-23: Suna'nın ince
			# kuleleri yandaki büyük binanın parçası sayılıyor, o menzil dışında kalınca kule sağlam kalıyordu)
			# adı belli bina hiçbir zaman adsız parçaya (teras, duvar) katılmaz: o parça menzil dışındaysa ev de sağlam kalıyordu
			if (g["yapi"] == yp) if not yp.is_empty() else ((sahip != Vector3.INF and g["sahip"] == sahip) or MC.in_foot(g["feet"][0], float(f[0]), float(f[1]), 0.8)):
				home = g
				break
		if home != null:
			home["feet"].append(f)
			home["shapes"].append(e[1])
			home["top"] = maxf(home["top"], float(f[9]) + float(f[8]))
			continue
		# kuleler arası köprü ince ama uzun ve havada: kuleler yıkılınca asılı kalmasın
		var br: bool = float(f[8]) < 2.6 and float(f[7]) > 12.0 and not e[1].shape is ConcavePolygonShape3D and float(f[9]) - Game.ground_height(float(f[0]), float(f[1])) > 8.0
		if float(f[7]) < 1.8 or (boy < 2.6 and not br):
			continue
		gs.append({"bridge": br, "feet": [f], "shapes": [e[1]], "top": float(f[9]) + float(f[8]), "yapi": yp, "sahip": sahip})
	var senin: bool = LazyFx.g("VillageFall").yikim_senin(vid, host._atk)
	for g in gs:
		var f: Array = g["feet"][0]
		var ux := pos.x - float(f[0])
		var uz := pos.z - float(f[1])
		var dx := maxf(absf(ux * float(f[2]) - uz * float(f[3])) - float(f[4]), 0.0)
		var dz := maxf(absf(ux * float(f[3]) + uz * float(f[2])) - float(f[5]), 0.0)
		var gy: float = Game.ground_height(float(f[0]), float(f[1]))
		if dx * dx + dz * dz > reach * reach or pos.y > float(g["top"]) + reach or float(g["top"]) - gy < 2.4:
			continue
		g["pos"] = Vector3(float(f[0]), gy, float(f[1]))
		for s in g["shapes"]:
			_cs_used[s.get_instance_id()] = true
		if senin:
			g["senin"] = vid
		if host._atk == Game.player:
			g["oyuncu"] = true
		var yol := ""   # çökerken görünecek kendi modeli önceden istenir (dosya okuması kareyi tutmasın)
		if not (g["yapi"] as Array).is_empty():
			yol = SAN.model_yolu(String(g["yapi"][0]))
			if yol != "":
				ResourceLoader.load_threaded_request(yol)
		_q.append([g, pos, yol, Time.get_ticks_msec()])


static func _tam_isle(host: Node) -> void:
	if tam.is_empty():
		_tq.clear()
	if _tq.is_empty() or Game.player == null:
		return
	var pp: Vector3 = Game.player.global_position
	var t0 := Time.get_ticks_usec()
	while not _tq.is_empty() and Time.get_ticks_usec() - t0 < (12000 if _tq.back()["hazir"] else 4000):
		var yakin: bool = not _tq.back()["hazir"] and pp.distance_to(_tq.back()["pos"]) < TAM_YAKIN
		if yakin and Engine.get_process_frames() % 3 != 0:
			return
		var g: Dictionary = _tq.pop_back()
		g["sessiz"] = not yakin
		_fall(g, host, pp)
		if yakin:
			return


static func tick(host: Node) -> void:
	MC.tick()
	_kur_isle(host)
	SAN.tick(host, _down if tam.is_empty() else _down.filter(func(g): return not g.get("tam", false)), func(g): _restore(g); _down.erase(g))
	if Engine.get_process_frames() % 2 == 0 and Game.player != null:
		if _warm.is_empty():
			if Engine.get_process_frames() % 60 == 0:
				var vid: String = LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.3)
				if vid != "":
					warm(LazyFx.g("VillageRuin")._root_of(vid))
		else:
			warm(_warm["ref"].get_ref())
	_tam_isle(host)
	if _q.is_empty() or Engine.get_process_frames() % 2 != 0:
		return
	var bi := -1
	var bd := 1e18
	for i in _q.size():
		if _q[i][2] != "" and Time.get_ticks_msec() - int(_q[i][3]) < 700 and ResourceLoader.load_threaded_get_status(_q[i][2]) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		var d: float = (_q[i][0]["pos"] as Vector3).distance_squared_to(_q[i][1])
		if d < bd:
			bd = d
			bi = i
	if bi < 0:
		return
	var e: Array = _q.pop_at(bi)
	_fall(e[0], host, e[1], e[2])


static func _fall(g: Dictionary, host: Node, darbe := Vector3.ZERO, yol := "") -> void:
	if not is_instance_valid(g["shapes"][0]):
		return
	var root := root_of(g["shapes"][0])
	if root == null:
		return
	var f: Array = g["feet"][0]
	var p: Vector3 = g["pos"]
	var feet: Array = []
	for q in g["feet"]:
		if float(q[7]) >= 1.0:
			q[9] = minf(float(q[9]), p.y + 1.0) if q == f and not g["bridge"] else q[9]
			feet.append(q)
	f[8] = float(g["top"]) - float(f[9])
	if g["bridge"]:
		feet.clear()   # çapraz köprünün kutusu yanındaki kuleye taşar: gerçek yönünde dar iz, üstüne pay yok
		for i in g["shapes"].size():
			feet.append(_long_foot(g["shapes"][i], g["feet"][i]))
	elif float(g["top"]) - p.y > 20.0:   # yüksek yapının arması, pencere bandı gövdeden taşar: havada asılı kalıyordu (Kazekage kulesi)
		var over: Array = f.duplicate()
		over[10] = clampf(minf(float(f[4]), float(f[5])) * 0.3, 1.0, 16.0)
		over[7] = float(f[7]) + float(over[10])
		over[9] = p.y + 12.0
		over[8] = float(g["top"]) - float(over[9])
		feet.append(over)
	g["undo"] = strip(root, feet, {})
	g["root"] = weakref(root)
	g["t"] = host._now
	for s in g["shapes"]:
		if is_instance_valid(s):
			s.set_deferred("disabled", true)
	var w := float(f[4]) * 2.0
	var d := float(f[5]) * 2.0
	g["w"] = w; g["d"] = d; g["h"] = float(g["top"]) - p.y; g["items"] = []
	g["wall"] = Color(0.8, 0.76, 0.68); g["roof"] = Color(0.5, 0.3, 0.24)
	g["basis"] = Basis(Vector3.UP, atan2(float(f[3]), float(f[2])))
	var VR = LazyFx.g("VillageRuin")
	var yp: Array = g.get("yapi", [])
	if not yp.is_empty():   # binanın kendi yıkık modeli
		g["k2"] = yp[0]
		g["basis"] = yp[1]
		if yp[2] != null:
			g["boya"] = yp[2]
		g["pos"] = yp[3]
	if not g["bridge"]:
		VR._rubble(g, host, false)
	var rub = g.get("rubble")
	if rub != null and is_instance_valid(rub) and yp.is_empty():
		var k := Vector3(clampf(w / 26.0, 1.0, 4.0), clampf(float(g["h"]) / 14.0, 1.0, 2.2), clampf(d / 26.0, 1.0, 4.0))
		if w * d > 1500.0:   # dev yapı: tek yassı leke değil, ortaya doğru yükselen enkaz yığınları
			k.y = clampf(float(g["h"]) / 14.0, 2.2, 5.0)
			var rr := RandomNumberGenerator.new()
			rr.seed = int(p.x * 7.0 + p.z * 13.0)
			var n := clampi(int(w * d / 350.0), 5, 24)
			for i in n:
				var q := sqrt((i + 0.5) / n) * 0.95
				var a := i * 2.4
				var s := rr.randf_range(0.75, 1.25)
				var m := MeshInstance3D.new()
				m.mesh = rub.mesh
				m.layers = rub.layers
				rub.add_child(m)
				m.position = Vector3(cos(a) * q * w * 0.45 / k.x, (1.0 - q) * float(g["h"]) * 0.1 / k.y, sin(a) * q * d * 0.45 / k.z)
				m.basis = Basis.from_scale(Vector3(1.0 / k.x, 1.0 / k.y, 1.0 / k.z)) * Basis(Vector3.UP, rr.randf() * TAU) * Basis.from_scale(Vector3(s, s * rr.randf_range(1.4, 2.6), s))
		rub.scale = k
	if g.get("sessiz", false):
		_down.append(g)
		return
	if rub != null and is_instance_valid(rub):
		rub.visible = false   # bina üstüne göçerken tozun içinde ortaya çıkar (cokus.gd)
	var ck = COKUS.new()
	ck.g = g
	ck.host = host
	ck.boy = float(g["h"])
	host.get_tree().current_scene.add_child(ck)
	ck.global_position = g["pos"]
	g["cokus"] = ck
	var ps = null
	if yol != "" and ResourceLoader.load_threaded_get_status(yol) == ResourceLoader.THREAD_LOAD_LOADED:
		ps = ResourceLoader.load_threaded_get(yol)
	if ps is PackedScene:
		var n: Node3D = SAN.govde(g, ps)[0]
		ck.add_child(n)
		n.global_transform = Transform3D(g["basis"], g["pos"])
	else:
		for wr in g["undo"]["cut"]:
			var mi = wr.get_ref()
			if mi != null and is_instance_valid(mi) and mi.visibility_range_begin <= 1.0:
				ck.parca.append(wr)
	ck.basla(darbe)
	_down.append(g)
	if g.get("tam", false):
		return
	SAN.yikildi(g)
	if g.get("oyuncu", false) and TailedBeasts.player_jinchuriki() == "shukaku":   # yıkımı sever
		TailedBeasts.BijuBag.olay("yikim")
		TailedBeasts.BijuBag.keyiflen("shukaku", 20.0)
	if g.has("senin"):
		var s := sayim(root)
		LazyFx.g("VillageFall").bina_yikildi(String(g["senin"]), s.x, s.y)


## Bu kapının binası yıkık mı: {} ya da kaydı
static func yikik(p: Vector3) -> Dictionary:
	return SAN.yikik(_down, p)


static func _restore(g: Dictionary) -> void:
	SAN.kapat(g)
	for k in ["rubble", "rubble_cs", "cokus"]:
		var n = g.get(k)
		if n != null and is_instance_valid(n):
			n.queue_free()
	for s in g["shapes"]:
		if is_instance_valid(s):
			_cs_used.erase(s.get_instance_id())
			s.set_deferred("disabled", false)
	unstrip(g["undo"])


## Oyuncu köyden uzaktayken onarım (yakındayken santiye.gd, gözünün önünde iskeleyle). all_in: yalnız bu kökü hemen onar
static func renew(host: Node, all_in: Node = null) -> void:
	for g in _down.duplicate():
		var root = g["root"].get_ref()
		if root == null or not is_instance_valid(root) or root == all_in or (all_in == null and not g.get("tam", false) and host.may_renew(g["pos"], float(g["t"]))):
			_restore(g)
			_down.erase(g)
