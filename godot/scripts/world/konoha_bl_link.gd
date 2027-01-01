extends RefCounted
const VL = preload("res://scripts/world/village_life.gd")
## Yeni (Blender) Konoha'yı oyuna bağlar (2026-12-16). Eski Konoha kurucusunun oyun noktaları (kapı / iç mekân, dükkân, görev
## masası, hoca, NPC doğuş ve yaşam noktaları, yatırım arsaları) eski köyün önbellek kaydından okunur, eski köyün GÖRÜNÜŞÜ
## hiç kurulmaz. Her nokta yeni köyde aynı işi gören binanın kapısına taşınır (rol eşlemesi); rolü olmayanlar en yakın rollü
## noktaya göre kaydırılır, o da yoksa köy merkezine göre ölçeklenip yeni zemine oturtulur.

const HOMES := ["k3_ev_a", "k3_ev_b", "k3_ev_c", "k3_kule_a", "k3_kule_b", "k3_kule_c", "k3_blok_a", "k3_blok_b"]
## rol anahtarı -> yeni bina adları (ilk bulunan kullanılır)
const ROLE := {
	"academy": ["konoha_academy"], "hokage": ["konoha_hokage_tower"], "kage": ["konoha_hokage_tower"],
	"hospital": ["konoha_hospital"], "home_player": ["k3_oyuncu_ev"],
	"ramen": ["konoha_ramen"], "bbq": ["konoha_bbq"], "yakiniku": ["konoha_bbq"], "teahouse": ["konoha_teahouse"], "tea": ["konoha_teahouse"],
	"tailor": ["konoha_tailor"], "weapon": ["konoha_weapon_shop"], "pharmacy": ["konoha_pharmacy"], "shop_items": ["konoha_pharmacy"],
	"inn": ["konoha_inn", "konoha_hotel"], "gamble": ["konoha_gamble"], "scroll": ["konoha_scrolls"],
	"contract": ["konoha_contract_hall"], "library": ["konoha_library"], "archive": ["konoha_archive"],
	"mission_board": ["konoha_mission_board", "konoha_mission_office"], "mission": ["konoha_mission_office"],
	"bounty": ["konoha_bounty_board"], "anbu": ["konoha_anbu_hq"], "secret_hq": ["konoha_anbu_hq"], "police": ["konoha_uchiha_police"],
	"graveyard": ["konoha_graveyard"], "chunin": ["konoha_exam_arena"], "exam": ["konoha_exam_arena"], "stadium": ["konoha_exam_arena"],
	"training": ["k2_talim_saha"], "trainer": ["k2_talim_saha"], "invest": ["konoha_invest_plot"],
	"dojo": ["konoha_dojo"], "hyuga": ["konoha_hyuga_compound"], "florist": ["konoha_florist"], "flower": ["konoha_florist"],
	"bookshop": ["konoha_bookshop"], "dango": ["konoha_dango_shop"], "forge": ["konoha_forge"], "smith": ["konoha_forge"],
	"fish": ["konoha_fish_market"], "orphan": ["konoha_orphan_shelter"], "naka_shrine": ["konoha_naka_shrine"],
	"memorial": ["konoha_memorial_stone"], "gate": ["konoha_gate_guard_booth"], "caravan": ["konoha_caravan_stop"],
	"farm": ["konoha_farmhouse"], "hotel": ["konoha_hotel"],
}
const ROLE_ORDER := ["home_player", "academy", "hokage", "kage", "hospital", "secret_hq", "anbu", "police", "naka_shrine", "ramen",
	"bbq", "yakiniku", "teahouse", "tea", "tailor", "weapon", "pharmacy", "shop_items", "hotel", "inn", "gamble", "scroll", "contract",
	"library", "archive", "mission_board", "mission", "bounty", "graveyard", "chunin", "exam", "stadium", "trainer", "training",
	"invest", "dojo", "hyuga", "florist", "flower", "bookshop", "dango", "forge", "smith", "fish", "orphan", "memorial", "caravan", "farm"]

## köyde birden çok kopyası olan dükkânlar: her kopya girilebilir
const DUP_ROLES := ["tailor", "weapon", "pharmacy", "shop_items", "ramen", "bbq", "yakiniku", "teahouse", "tea", "dango", "florist",
	"flower", "bookshop", "inn", "hotel", "gamble", "scroll", "forge", "smith", "fish"]

static var KB = null
static var _bld := {}        # ad -> [[dünya kapı noktası (Vector3), yön], ...]
static var _home_used := {}
static var _old_anchor: Array = []   # [eski konum, yeni konum] (rollü noktalar)


static func build(parent: Node3D, v: Dictionary) -> void:
	KB = Game.konoha_bl
	var t0 := Time.get_ticks_msec()
	var data := _old_data()
	var holder := Node3D.new()
	holder.name = "Konoha"
	parent.add_child(holder)
	KB.name = "KonohaBL_kurucu"
	holder.add_child(KB)
	KB.main = holder.get_tree().current_scene
	var root: Node3D = await KB.build_ingame(holder, KB.O)
	_index()
	if data.is_empty():
		push_warning("Yeni Konoha: eski köy kaydı yok, oyun noktaları kurulamadı")
	else:
		_apply(data)
	sozlesme_kapi()
	var df: Vector2 = KB.DF   # Ölüm Ormanı kulesinin kapısı (doğu yüzü, merdivenin başı)
	Interact.items.append({"pos": KB.O + Vector3(df.x + 47.5, KB.h(df.x, df.y) + 3.0, df.y), "radius": 8.0, "kind": "fod_tower", "label": "[F] Merkez Kule", "_koy": "konoha"})
	var isik := []   # modellerin fenerleri ve yanan pencereleri (lights.gd)
	for e in KB.isiklar:
		Lights.model(e[0], e[1], isik)
	Lights.kaydet("v:konoha", isik)
	load("res://scripts/world/koy_uyku.gd").tak(root)   # süs animasyonları yalnız yakında oynar, uzaktaki köy gizlenir
	# Konoha'nın yeni alanında eski dünya bitkisi / çimeni çıkmasın
	var half: float = KB.SZ * 0.5
	var step := 120.0
	var x := -half
	while x <= half:
		var z := -half
		while z <= half:
			Roadside._add_clear(KB.O.x + x, -(KB.O.z + z), step * 0.75)
			z += step
		x += step
	print("Yeni Konoha oyunda: ", Time.get_ticks_msec() - t0, " ms, yapı ", KB.placed_all.size())


## eski köyün önbellek kaydı (yalnız .dat: görünüş yüklenmez)
static func _old_data() -> Dictionary:
	var VB = LazyFx.g("VillageBake")
	for p in [VB._any_path("konoha", "dat"), "res://data/bake/konoha_%s.dat" % VB.key()]:
		if FileAccess.file_exists(p):
			var f := FileAccess.open(p, FileAccess.READ)
			var d = f.get_var() if f else null
			if d is Dictionary:
				return d
	# yedek: klasördeki en yeni konoha_*.dat (sürüm anahtarı değişmiş olabilir)
	var dir: String = VB._dir()
	var best := ""
	var bt := 0
	if DirAccess.dir_exists_absolute(dir):
		for fn in DirAccess.get_files_at(dir):
			if fn.begins_with("konoha_") and not fn.begins_with("konoha_city_") and fn.ends_with(".dat"):
				var mt := FileAccess.get_modified_time(dir.path_join(fn))
				if mt > bt:
					bt = mt
					best = dir.path_join(fn)
	for p2 in [best, "res://data/konoha_points.dat"]:
		if p2 != "" and FileAccess.file_exists(p2):
			var f2 := FileAccess.open(p2, FileAccess.READ)
			var d2 = f2.get_var() if f2 else null
			if d2 is Dictionary:
				return d2
	return {}


## yeni binaların kapı noktaları (bina önü: yerel z = 0 cephesi, +z dışarı)
static func _index() -> void:
	_bld.clear()
	_home_used.clear()
	for e in KB.placed_all:
		var nm := String(e[0])
		var lx: float = e[1]
		var lz: float = e[2]
		var yaw: float = e[3]
		var fp: Array = KB.FP.get(nm, [-4.0, 4.0, 8.0])
		var cx := 0.0 if nm.left(3) in ["k2_", "k3_"] else (float(fp[0]) + float(fp[1])) * 0.5   # yeni evlerde başlangıç noktası kapının önü
		var front := Vector2(cx, 1.6).rotated(-yaw)
		var p := Vector2(lx, lz) + front
		var wp := Vector3(KB.O.x + p.x, 0.0, KB.O.z + p.y)
		wp.y = Game.terrain_height(wp.x, wp.z) + 0.4
		if not _bld.has(nm):
			_bld[nm] = []
		_bld[nm].append([wp, yaw, Vector2(lx, lz)])


## Berber: terziye en yakın, sahibi olmayan ev berber dükkânıdır
static func _berber() -> void:
	var t: Array = _bld.get("konoha_tailor", [])
	if t.is_empty():
		return
	var bd := 1e18
	var sec: Array = []
	for nm in KB.HOMES:   # yeni Konoha'nın kendi evleri (buradaki HOMES eski evlerin adları: hiçbiri yok)
		for i in _bld.get(nm, []).size():
			var k := "%s#%d" % [nm, i]
			if _home_used.has(k):
				continue
			var e: Array = _bld[nm][i]
			var d := Vector2(e[0].x, e[0].z).distance_to(Vector2(t[0][0].x, t[0][0].z))
			if d < bd and d > 6.0:
				bd = d
				sec = [k, e]
	if sec.is_empty():
		return
	_home_used[sec[0]] = true
	var p: Vector3 = sec[1][0]
	_used.append(p)
	Interact.items.append({"pos": p, "radius": 3.0, "kind": "enter", "label": "[F] Gir: Berber (saç, yüz boyası)", "room": "berber", "alias": "berber", "vid": "konoha", "out": p, "_koy": "konoha"})
	LazyFx.g("Berber").tabela(KB, "konoha", p, sec[1][1])


## Sözleşme Ustası'nın kapısı köy kaydında değil (sözleşme diyarlarıyla gelir): köy de kapı da hangisi sonra kurulursa salonun
## kapısına oturur. Eskiden taşınmıyordu, kodla kurulan kutu bina çarşı sokağının ortasında duruyordu (2026-12-30)
static func sozlesme_kapi() -> void:
	if _bld.is_empty():
		return
	for it in Interact.items:
		if String(it.get("room", "")) == "contract_hall" and String(it.get("vid", "")) == "konoha":
			var np = _new_of("contract", it["pos"])
			if np != null:
				_set_pos(it, it["pos"], np)


static func _role_of(it: Dictionary) -> String:
	var txt := ("%s %s %s %s" % [it.get("room", ""), it.get("alias", ""), it.get("kind", ""), it.get("type", "")]).to_lower()
	for r in ROLE_ORDER:
		if txt.contains(r):
			return r
	if txt.contains("home"):
		return "home"
	return ""


static func _new_of(role: String, old: Vector3) -> Variant:
	if role == "home":
		var best = null
		var bd := 1e18
		var oc := _scaled(old)
		for nm in HOMES:
			for i in _bld.get(nm, []).size():
				var k := "%s#%d" % [nm, i]
				if _home_used.has(k):
					continue
				var p: Vector3 = _bld[nm][i][0]
				var d := Vector2(p.x, p.z).distance_squared_to(Vector2(oc.x, oc.z))
				if d < bd:
					bd = d
					best = [k, p]
		if best == null:
			return null
		_home_used[best[0]] = true
		return best[1]
	for nm in ROLE.get(role, []):
		var l: Array = _bld.get(nm, [])
		if l.is_empty():
			continue
		# aynı türden birden çok (yatırım arsası, kunai hedefi): eski konuma ölçekli en yakını
		var oc2 := _scaled(old)
		var best2: Vector3 = l[0][0]
		for e in l:
			if Vector2(e[0].x, e[0].z).distance_to(Vector2(oc2.x, oc2.z)) < Vector2(best2.x, best2.z).distance_to(Vector2(oc2.x, oc2.z)):
				best2 = e[0]
		return best2
	return null


## eski köy merkezine göre konumu yeni köyün surunun içine ölçekle (rolü olmayan noktalar için)
static func _scaled(old: Vector3) -> Vector3:
	var oc := Vector2(Game.konoha_old_c.x, -Game.konoha_old_c.y)
	var nc := Vector2(KB.O.x + KB.WALL_C.x, KB.O.z + KB.WALL_C.y)
	var rel := Vector2(old.x, old.z) - oc
	var k: float = (KB.WALL_R - 60.0) / 1500.0
	var p := nc + rel * k
	return Vector3(p.x, Game.terrain_height(p.x, p.y) + 0.4, p.y)


static var _yard_old := Vector3.INF   # eski akademi avlusunun ortası
static var _used: Array = []          # verilmiş noktalar (Vector3): iki nokta üst üste binmesin
static var _kaydi := 0


## eski avludaki konumu yeni talim avlusuna sığdırır (44 x 48 m -> 34 x 22 m); avlu dışı nokta: INF
static func _yard(old: Vector3) -> Vector3:
	if _yard_old == Vector3.INF or KB.talim_c == Vector2.INF:
		return Vector3.INF
	var r := old - _yard_old
	if absf(r.x) > 23.0 or absf(r.z) > 27.0:
		return Vector3.INF
	var p := Vector3(KB.O.x + KB.talim_c.x + r.x * 0.78, 0.0, KB.O.z + KB.talim_c.y + r.z * 0.4)
	p.y = Game.terrain_height(p.x, p.z) + 0.4
	return p


## Nokta bina / eşya içine düştüyse ya da başka noktanın üstündeyse en yakın boş yere (0.8 m'lik halkalar, en çok 40 m)
static func _bosalt(p: Vector3, ara := 1.3) -> Vector3:
	var r := 0.0
	while r < 40.0:
		var n := 1 if r == 0.0 else maxi(8, int(r * 4.0))
		for i in n:
			var a := TAU * i / n
			var q := p + Vector3(cos(a) * r, 0, sin(a) * r)
			if not KB.yer_bos(q.x - KB.O.x, q.z - KB.O.z) or absf(Game.terrain_height(q.x, q.z) + 0.4 - p.y) > 3.0:
				continue
			var ok := true
			for u in _used:
				if absf(u.x - q.x) < ara and absf(u.z - q.z) < ara:
					ok = false
					break
			if ok:
				q.y = Game.terrain_height(q.x, q.z) + 0.4
				_used.append(q)
				if r > 0.0:
					_kaydi += 1
				return q
		r += 0.8
	_used.append(p)
	return p


## alanın içindeki öbür noktalar (atış hedefleri, öğrenci yerleri): avludaysa avluya, değilse alanın kendisiyle birlikte kayar
static func _derin(v, old: Vector3, np: Vector3):
	if v is Vector3:
		var y := _yard(v)
		var q: Vector3 = y if y != Vector3.INF and _yard(old) != Vector3.INF else np + (v - old) * Vector3(1, 0, 1)
		q.y = Game.terrain_height(q.x, q.z) + clampf(v.y - old.y, 0.0, 6.0)
		return q
	if v is Array:
		var o: Array = []
		for e in v:
			o.append(_derin(e, old, np))
		return o
	if v is Dictionary:
		var d := {}
		for k in v:
			d[k] = _derin(v[k], old, np)
		return d
	return v


static func _move(old: Vector3) -> Vector3:
	var yd := _yard(old)
	if yd != Vector3.INF:
		return yd
	# en yakın rollü noktaya göre (60 m içinde) kaydır; yoksa ölçekle
	var best = null
	var bd := 60.0
	for a in _old_anchor:
		var d := (a[0] as Vector3).distance_to(old)
		if d < bd:
			bd = d
			best = a
	var p: Vector3
	if best != null:
		p = (best[1] as Vector3) + (old - (best[0] as Vector3)) * Vector3(1, 0, 1)
	else:
		p = _scaled(old)
	p.y = Game.terrain_height(p.x, p.z) + 0.4
	return p


static func _apply(data: Dictionary) -> void:
	_old_anchor.clear()
	_used.clear()
	_kaydi = 0
	_yard_old = Vector3.INF
	for st in data.get("sites", []):
		if st is Dictionary and String(st.get("type", "")) == "academy_yard":
			_yard_old = st["pos"]
	var unmapped := {}
	var inter: Array = data.get("inter", [])
	# 1) rollü noktalar
	var rest: Array = []
	for it0 in inter:
		var it: Dictionary = (it0 as Dictionary).duplicate()
		var old: Vector3 = it.get("pos", Vector3.ZERO)
		var role := _role_of(it)
		var np = _new_of(role, old) if role != "" else null
		if np == null:
			rest.append(it)
			if role != "":
				unmapped[role] = unmapped.get(role, 0) + 1
			continue
		_old_anchor.append([old, np])
		var ust := false   # aynı binanın ikinci noktası ilkinin üstüne binmesin (kapı ilk gelende kalır)
		for u in _used:
			if absf(u.x - np.x) < 1.2 and absf(u.z - np.z) < 1.2:
				ust = true
		if ust:
			np = _bosalt(np, 1.6)
		else:
			_used.append(np)
		_set_pos(it, old, np)
		_tabure(it, np)
		Interact.items.append(it)
		# aynı dükkân modeli köyde birkaç yerde (KB.SHOPS dağılımı): yalnız biri girilebiliyordu (2026-12-21 kullanıcı: "terzi
		# birkaç yerde var, tek birine girilebiliyor") -> her kopyanın kapısı aynı dükkâna açılır
		if role in DUP_ROLES and not ust:
			for nm in ROLE.get(role, []):
				for e in _bld.get(nm, []):
					var q: Vector3 = e[0]
					if absf(q.x - np.x) < 2.0 and absf(q.z - np.z) < 2.0:
						continue
					var c: Dictionary = (it0 as Dictionary).duplicate()
					_set_pos(c, old, q)
					_tabure(c, q)
					_used.append(q)
					Interact.items.append(c)
				if not _bld.get(nm, []).is_empty():
					break   # _new_of da ilk bulunan bina türünü kullanır
	# 2) diğerleri
	for it in rest:
		var old2: Vector3 = it.get("pos", Vector3.ZERO)
		_set_pos(it, old2, _bosalt(_move(old2)))
		Interact.items.append(it)
	_berber()
	# NPC doğuş / köy yaşamı / yatırım arsaları
	var kukla := 0
	for sp in data.get("spawn", []):
		var s2 = sp
		if s2 is Array and String(s2[0]) == "dummy" and _yard(s2[1]) == Vector3.INF:   # talim sahasının kuklaları: dövüş alanının göl tarafında bir sıra
			var kp := _move(s2[1])
			if kukla < KB.TALIM_KUKLA.size() and Vector2(kp.x - KB.O.x, kp.z - KB.O.z).distance_to(KB.TALIM) < 70.0:
				var kk: Vector2 = KB.TALIM + KB.TALIM_KUKLA[kukla]
				kukla += 1
				Spawner.pending.append(["dummy", Vector3(KB.O.x + kk.x, KB.O.y + KB.TALIM_Y + 0.05, KB.O.z + kk.y), false])
				continue
		if s2 is Dictionary and (s2 as Dictionary).has("pos"):
			s2 = (s2 as Dictionary).duplicate()
			s2["pos"] = _move(s2["pos"])
		elif s2 is Array:   # ["dummy", konum] / ["camp", konum, tür, sayı]
			s2 = (s2 as Array).duplicate()
			for i in (s2 as Array).size():
				if s2[i] is Vector3:
					var yp := _yard(s2[i])
					s2[i] = yp if yp != Vector3.INF else _bosalt(_move(s2[i]), 2.5)
		Spawner.pending.append(s2)
	for mx in [14.2, 18.3, 22.4]:   # talim sahasının asılı kütükleri: gerçekten sallanır (modeldekiler kımıldamıyordu)
		Spawner.pending.append(["maruta", Vector3(KB.O.x + KB.TALIM.x + mx, KB.O.y + KB.TALIM_Y + 0.05, KB.O.z + KB.TALIM.y - 17.0)])
	var sites: Array = []
	for st in data.get("sites", []):
		if String((st as Dictionary).get("type", "")) in YERLI:
			continue   # yeri eski köyün bankı / tarlası / tezgâhı / dere kıyısıydı: yenisi aşağıda gerçek eşyanın başında kurulur
		var s3: Dictionary = (st as Dictionary).duplicate()
		if s3.has("pos"):
			var op: Vector3 = s3["pos"]
			var yp := _yard(op)
			var np2: Vector3 = yp if yp != Vector3.INF else _bosalt(_move(op))
			s3 = _derin(s3, op, np2)
			s3["pos"] = np2
			if s3.has("seats"):
				_tabure(s3, np2)
		sites.append(s3)
	sites.append_array(_yerli_alanlar())
	VL.sites["konoha"] = sites
	_catilar()
	var doors: Array = []
	for dd in data.get("doors", []):
		if dd is Dictionary and (dd as Dictionary).has("pos"):
			var d3: Dictionary = (dd as Dictionary).duplicate()
			d3["pos"] = _kapi(_move(d3["pos"]))
			doors.append(d3)
		elif dd is Vector3:
			doors.append(_kapi(_move(dd)))
		elif dd is Array and (dd as Array).size() > 0 and dd[0] is Vector3:
			var d4: Array = (dd as Array).duplicate()
			d4[0] = _kapi(_move(d4[0]))
			doors.append(d4)
		else:
			doors.append(dd)
	VL.doors["konoha"] = doors
	var lots: Array = []
	for lt in data.get("lots", []):
		if lt is Dictionary and (lt as Dictionary).has("pos"):
			var l3: Dictionary = (lt as Dictionary).duplicate()
			l3["pos"] = _move(l3["pos"])
			lots.append(l3)
	CityInfill.lots_by["konoha"] = lots
	if data.get("lots_done", false):
		CityInfill.done["konoha"] = true
	# oyuncu evinin bahçesinde talim kuklası
	var ev: Vector2 = KB._ev_yer
	Spawner.pending.append(["dummy", Vector3(KB.O.x + ev.x - 5.0, KB.K1 + 0.1, KB.O.z + ev.y + 2.6), false])
	denetle()
	print("Yeni Konoha noktaları: ", inter.size(), " nokta, ", _old_anchor.size(), " rollü; eşlenemeyen roller ", unmapped)


## eski köyün eşyasına bağlı alan türleri: yeni köyde karşılığı gerçek eşyadan kurulur
const YERLI := ["bench", "farm", "fish", "stall", "clan_home"]


static func _dunya(x: float, z: float) -> Vector3:
	return Vector3(KB.O.x + x, Game.terrain_height(KB.O.x + x, KB.O.z + z), KB.O.z + z)


## Oturanlar yalnız gerçek banklarda, çiftçiler pirinç tarlalarında, balıkçılar nehir iskelesinde, Uchiha'lar kendi semtinde
static func _yerli_alanlar() -> Array:
	var out: Array = []
	var nb := 0
	for e in KB.placed_all:
		var nm := String(e[0])
		var x: float = e[1]
		var z: float = e[2]
		var yaw: float = e[3]
		if nm == "bench_red":
			nb += 1
			if nb % 2 == 0:
				continue   # bankların yarısı boş
			var sol := Vector2(-0.35, 0.02).rotated(-yaw)   # sağ uçta dango tepsisi var
			out.append({"type": "bench", "pos": _dunya(x + sol.x, z + sol.y), "face": yaw + PI, "tek": true})
		elif nm == "konoha_paddy_plot":
			out.append({"type": "farm", "pos": _dunya(x, z - 10.0), "u": Vector3.RIGHT, "v": Vector3.BACK, "w": 26.0, "d": 17.0, "crop": 0})
	for zb in [60.0, 372.0, 520.0]:
		var bx: float = KB.river_x(zb) - 20.6
		out.append({"type": "fish", "pos": _dunya(bx, zb), "face": -PI * 0.5, "water_y": KB.O.y + KB.river_bed(zb) + 1.3})
	var zs := [-250.0, -150.0, -30.0, 64.0, 188.0, 286.0]
	for i in zs.size():
		var pts: Array = []
		for dx in [62.0, 118.0, 174.0]:   # semtin üç uzun sokağı
			for dz in [-34.0, -20.0, -7.0, 8.0, 22.0, 36.0]:
				var zz: float = zs[i] + dz
				if zz > KB.UZ0 + 14.0 and zz < KB.UZ1 - 14.0 and KB.yer_bos(KB.river_x(zz) + dx, zz, 0.6):
					pts.append(_dunya(KB.river_x(zz) + dx, zz))
		out.append({"type": "clan_home", "pos": _dunya(KB.river_x(zs[i]) + 118.0, zs[i]), "clan": "uchiha", "pts": pts, "pay": [i, zs.size()]})
	return out


## köyün evleri (klan haneleri ve çatıda koşan ninjalar bu listeyi kullanır): kasabanın evleri + Uchiha semti + oyuncunun evi.
## 2026-12-23: yalnız Uchiha seti (k3) sayılıyordu; kalan 20 klanın 104 kişisi tek kapının önüne yığılıp birbirini itiyordu (16 FPS).
## Nokta, modelin gerçek çatı ortası (ölçü dosyalarındaki TEL listesinin son noktası).
static func _catilar() -> void:
	var k2: Dictionary = load("res://scripts/world/k2_olcu.gd").TEL
	var k3: Dictionary = load("res://scripts/world/k3_olcu.gd").TEL
	var l: Array = []
	for e in KB.placed_all:
		var nm := String(e[0])
		if not k3.has(nm) and not (k2.has(nm) and String(e[5]) in ["K1 ev", "K2 ev"]):
			continue
		var t: Array = (k3 if k3.has(nm) else k2)[nm]
		var q: Array = t[-1]
		var ic := Vector2(float(q[0]), float(q[1])).rotated(-float(e[3]))
		l.append(Vector3(KB.O.x + float(e[1]) + ic.x, KB.O.y + float(e[4]) + float(q[2]) + 0.1, KB.O.z + float(e[2]) + ic.y))
	load("res://scripts/world/builder.gd").roof_points["konoha"] = l


## kapı noktası: en yakın evin gerçek kapısının önü (her eve bir kez)
static var _kapi_used := {}
static func _kapi(p: Vector3) -> Vector3:
	var best := p
	var bd := 1e18
	var bk := ""
	for nm in HOMES:
		var l: Array = _bld.get(nm, [])
		for i in l.size():
			var d := Vector2(l[i][0].x - p.x, l[i][0].z - p.z).length_squared()
			if d < bd and not _kapi_used.has("%s#%d" % [nm, i]):
				bd = d
				best = l[i][0]
				bk = "%s#%d" % [nm, i]
	_kapi_used[bk] = true
	return best


## Sayım: bina taban izinin içinde kalan nokta, üst üste binen eşya-bina çifti (hedef 0)
static func denetle() -> Dictionary:
	var ic := func(p: Vector3) -> String:
		var x: float = p.x - KB.O.x
		var z: float = p.z - KB.O.z
		for k in KB.pgrid.get(Vector2i(floori(x / 32.0), floori(z / 32.0)), []):
			var pr: Rect2 = KB.placed[k]
			if minf(pr.size.x, pr.size.y) > 2.0 and not KB._acik.has(k) and pr.grow(-0.8).has_point(Vector2(x, z)):
				return str(KB.placed[k])
		return ""
	var out := {"nokta": 0, "nokta_ic": [], "dogus": 0, "dogus_ic": [], "alan": 0, "alan_ic": [], "kapi": 0, "kapi_ic": 0}
	for it in Interact.items:
		var p = it.get("pos")
		if p is Vector3 and not it.get("interior", false) and Vector2(p.x - KB.O.x - KB.WALL_C.x, p.z - KB.O.z - KB.WALL_C.y).length() < KB.WALL_R:
			out["nokta"] += 1
			if ic.call(p) != "":
				out["nokta_ic"].append("%s/%s" % [it.get("room", ""), it.get("type", it.get("kind", ""))])
	for s in Spawner.pending:
		if s is Array and s.size() > 1 and s[1] is Vector3 and Vector2(s[1].x - KB.O.x - KB.WALL_C.x, s[1].z - KB.O.z - KB.WALL_C.y).length() < KB.WALL_R:
			out["dogus"] += 1
			if ic.call(s[1]) != "" and _yard_in(s[1]) == false:
				out["dogus_ic"].append(s)
	for s in VL.sites.get("konoha", []):
		if s is Dictionary and s.has("pos"):
			out["alan"] += 1
			if ic.call(s["pos"]) != "" and not _yard_in(s["pos"]):
				out["alan_ic"].append(s.get("type", ""))
	for d in VL.doors.get("konoha", []):
		var dp = d if d is Vector3 else d.get("pos") if d is Dictionary else d[0] if d is Array else null
		if dp is Vector3:
			out["kapi"] += 1
			out["kapi_ic"] += int(ic.call(dp) != "")
	print("KB DENETİM ", out, " kaydırılan ", _kaydi)
	return out


static func _yard_in(p: Vector3) -> bool:
	var r := Vector2(p.x - KB.O.x, p.z - KB.O.z) - (KB.talim_c as Vector2)
	return absf(r.x) < 17.6 and absf(r.y) < 11.6


## Ramencinin oturakları modelin kendi tabureleri (plan/blender/assets/konoha_ramen.py: 6 tabure, x -5,05 + k, cepheden 1,55 m içeride,
## oturma yüksekliği 0,76). Eski köyün tabure noktaları taşınmıyordu: ramen yiyen oyuncu köyün başka yerine ışınlanıyordu (2026-12-24)
static func _tabure(it: Dictionary, p: Vector3) -> void:
	if not it.has("seats") or _bld.get("konoha_ramen", []).is_empty():
		return
	var e: Array = _bld["konoha_ramen"][0]
	for b in _bld["konoha_ramen"]:
		if Vector2(b[0].x - p.x, b[0].z - p.z).length_squared() < Vector2(e[0].x - p.x, e[0].z - p.z).length_squared():
			e = b
	var yer := func(x: float, z: float) -> Vector3:
		var q: Vector2 = (e[2] as Vector2) + Vector2(x, z).rotated(-float(e[1]))
		return Vector3(KB.O.x + q.x, float(e[0].y) - 0.4 + 0.04, KB.O.z + q.y)
	var s: Array = []
	for i in 6:
		s.append(yer.call(-5.05 + i, -1.55))
	it["seats"] = s
	it["seat_h"] = 0.72
	it["seat_face"] = float(e[1])   # bakış yönü -(sin, cos): cephenin tersi = tezgâh
	if it.has("back"):   # köy yaşamı kaydı: usta tezgâhın arkasında, müşteriler taburede
		it["back"] = yer.call(-2.5, -3.1)
		it["face"] = float(e[1])


static func _set_pos(it: Dictionary, old: Vector3, np: Vector3) -> void:
	it["pos"] = np
	if it.has("out") and it["out"] is Vector3:
		var o: Vector3 = np + ((it["out"] as Vector3) - old) * Vector3(1, 0, 1)
		o.y = np.y
		it["out"] = o
	for k in it.keys():
		if k != "pos" and k != "out" and it[k] is Vector3 and (it[k] as Vector3).distance_to(old) < 40.0:
			it[k] = np + ((it[k] as Vector3) - old)
