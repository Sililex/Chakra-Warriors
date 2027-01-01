extends "res://scripts/world/suna_yerlesim.gd"
## PLANLI KÖY (Kirigakure ile başladı, 2026-12-19): data/world/sehir/<köy>.json planını (plan/sehir_<köy>.py) ve <köy>_olcu.json
## ölçülerini okur, plan/blender/<köy>2 modelleriyle kurar. Köye özgü her şey AYAR'da; kapı / nokta / kişi işleri suna_bl.gd'den.
const AYAR := {
	"kiri": {"dizin": "res://assets/world_bl/kiri2/", "ev": "ki_alcak_b", "pano": Vector3(16, 0, -36), "sivalar": [0, 0, 1, 6, 0, 1, 5],
		"talim": "ki_talim", "gozcu": "ki_kule_b", "arena": "ki_arena", "siluet": ["ki_mizukage"]},
	"iwa": {"dizin": "res://assets/world_bl/iwa2/", "ev": "iw_ev", "pano": Vector3(14, 0, 14), "sivalar": [0, 0, 1, 6, 0, 1, 5],
		"talim": "iw_talim", "gozcu": "iw_kule_d", "arena": "iw_arena", "siluet": ["iw_tsuchikage"], "kaya_renk": Color(1.16, 1.02, 0.83)},
	"ame": {"dizin": "res://assets/world_bl/ame2/", "ev": "am_ev_b", "pano": Vector3(14, 0, -18), "sivalar": [0, 0, 1, 6, 0, 1, 4],
		"talim": "am_talim", "gozcu": "am_kule_c", "arena": "am_arena", "siluet": ["am_lider"]},
	"kusa": {"dizin": "res://assets/world_bl/kusa2/", "ev": "ks_ev_a", "pano": Vector3(13, 0, -58), "sivalar": [0, 0, 1, 0, 3, 4],
		"talim": "ks_talim", "gozcu": "ks_gozcu", "arena": "ks_arena", "siluet": ["ks_salon"]},
	"oto": {"dizin": "res://assets/world_bl/oto2/", "ev": "ot_ev_a", "pano": Vector3(22, 0, 0), "sivalar": [0, 0, 1, 6],
		"talim": "ot_talim", "gozcu": "ot_ev_c", "arena": "ot_arena", "siluet": ["ot_salon"]},
	"yu": {"dizin": "res://assets/world_bl/yu2/", "ev": "yu_ev_c", "pano": Vector3(-20, 0, 78), "sivalar": [0, 0, 1, 3, 0, 5],
		"talim": "yu_talim", "gozcu": "yu_kule", "arena": "yu_arena", "siluet": ["yu_salon"]},
	"shimo": {"dizin": "res://assets/world_bl/shimo2/", "ev": "sm_ev_a", "pano": Vector3(24, 0, -128), "sivalar": [0, 0, 6],
		"talim": "sm_talim", "gozcu": "sm_kule", "arena": "sm_arena", "siluet": ["sm_salon"]},
	"taki": {"dizin": "res://assets/world_bl/taki2/", "ev": "tk_ev_a", "pano": Vector3(18, 0, -278), "sivalar": [0, 0, 1, 0],
		"talim": "tk_talim", "gozcu": "tk_kule", "arena": "tk_arena", "siluet": ["tk_salon", "tk_agac"]},
	"nami": {"dizin": "res://assets/world_bl/nami2/", "ev": "nm_ev_b", "pano": Vector3(26, 0, 30), "sivalar": [0, 0, 1, 3],
		"talim": "nm_talim", "gozcu": "nm_kule", "arena": "nm_arena", "siluet": ["nm_salon"]},
	"tani": {"dizin": "res://assets/world_bl/tani2/", "ev": "tn_ev_b", "pano": Vector3(132, 0, -44), "sivalar": [0, 0, 1, 6],
		"talim": "tn_talim", "gozcu": "tn_kule", "arena": "tn_arena", "siluet": ["tn_salon"]},
	"uzushio": {"dizin": "res://assets/world_bl/uzushio2/", "ev": "uz_ev_b", "pano": Vector3(22, 0, 18), "sivalar": [0, 0, 6],
		"talim": "uz_talim", "gozcu": "uz_y1_kule", "arena": "uz_arena", "siluet": ["uz_y1_salon"]},
	"tetsu": {"dizin": "res://assets/world_bl/tetsu2/", "ev": "tt_ev_a", "pano": Vector3(26, 0, -100), "sivalar": [0, 0, 6],
		"talim": "tt_talim", "gozcu": "tt_kule", "arena": "tt_arena", "siluet": ["tt_salon", "tt_kurt"]},
}
const UZUN := ["rock_needle_karst_a", "rock_needle_karst_b", "rock_needle_karst_c", "ki_mizukage", "ki_arena", "iw_tsuchikage", "iw_arena", "am_lider", "am_arena", "ks_salon", "ks_arena", "ot_salon", "ot_arena", "ot_kule", "yu_salon", "yu_arena", "yu_kapi", "sm_salon", "sm_arena", "sm_buz", "ks_mantar", "ot_dag_a", "ot_dag_b", "tk_salon", "tk_arena", "tk_agac", "nm_salon", "nm_arena", "nm_buyuk_kopru", "nami_lighthouse",
	"tn_salon", "tn_arena", "uz_y1_salon", "uz_arena", "tt_salon", "tt_arena", "tt_kurt", "tt_kapi", "tt_sur",
	"mushroom_giant_a", "mushroom_giant_b", "mushroom_giant_c"]

static var sonlar := {}
var ayar := {}
var nokta_yer := {}
var tezgah_xf: Array = []
var _kaya_mat := {}
var _kose_mat := {}


static func var_mi_koy(v: String) -> bool:
	return AYAR.has(v) and FileAccess.file_exists("res://data/world/sehir/%s.json" % v)


static var _yer_c := {}
static func plan_yer(v: String) -> Dictionary:
	if not _yer_c.has(v):
		_yer_c[v] = (JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % v)) as Dictionary).get("yer", {})
	return _yer_c[v]


func kur(v: String) -> RefCounted:
	vid = v
	ayar = AYAR[v]
	dizin = ayar["dizin"]
	ev_ad = ayar["ev"]
	uzun = UZUN
	pano = ayar["pano"]
	var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s_olcu.json" % v))
	O2 = {"FP": o["FP"], "YUK": o["YUK"], "TEL": {}, "KOPRU": {}, "DUVAR": {}, "AVLU": {}}
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % v))
	kage_ad = plan["kage"][0]
	kage_x = float(plan["kage"][1])
	kage_z = float(plan["kage"][2])
	kage_yon = float(plan["kage"][3])
	ODA = {}
	for k in plan["oda"]:
		ODA[k] = plan["oda"][k][0]
	return self


func ayar_talim() -> String:
	return String(ayar.get("talim", ""))


func boya(x: float, z: float) -> Color:
	var l: Array = ayar["sivalar"]
	return Color(0, float(l[absi(hash(Vector2i(roundi(x * 7.0), roundi(z * 7.0)))) % l.size()]), 0, 1)


func _slot(nm: String, p: Vector2) -> Array:
	var o: Dictionary = plan["oda"]
	if o.has(oda_simdi) and not _oda_alinan.has(oda_simdi):
		_oda_alinan[oda_simdi] = true
		return [float(o[oda_simdi][1]), float(o[oda_simdi][2]), float(o[oda_simdi][3])]
	return _slot_ara(nm, p)


# ------------------------------------------------------------------ modeller: köyün kendi klasörü, köy kiti, doğa
func _yol_bul(nm: String) -> String:
	for d in [dizin, "res://assets/world_bl/villages/%s/" % vid, "res://assets/world_bl/nature/", "res://assets/world_bl/flora/", "res://assets/world_bl/common/", "res://assets/world_bl/konoha/", "res://assets/world_bl/rural/"]:
		if ResourceLoader.exists(d + nm + ".glb"):
			return d + nm + ".glb"
	return ""


## kit / doğa modelleri birkaç düğümden oluşur: malzeme başına tek yüzeyde toplanır, "_lod1" düğümleri uzak görünüş olur
func _model(nm: String) -> Dictionary:
	if _m.has(nm):
		return _m[nm]
	if nm.begins_with("sk_"):
		return _sokak_model(nm)
	var p := _yol_bul(nm)
	if p.begins_with(dizin) or p == "":
		return super._model(nm)
	var h := _mb_ac(nm, p)
	for mi in h["mi"]:
		_mb_ekle(h, mi)
	for t in 2:
		_mb_bitir(h, t)
	return _mb_son(h)


## Modelin birleştirilmesi adım adım (kurulum aralarda bir kare bekleyebilsin): aç, düğüm düğüm ekle, bitir, sakla
func _mb_ac(nm: String, p: String) -> Dictionary:
	var n: Node3D = (load(p) as PackedScene).instantiate()
	var mi: Array = n.find_children("*", "MeshInstance3D", true, false)
	return {"nm": nm, "n": n, "mi": mi, "lod": mi.any(func(m): return String(m.name).contains("_lod1")), "yuz": [{}, {}],
		"d": {"y": null, "u": null, "sh": [], "hep": []}}


func _mb_ekle(h: Dictionary, mi: MeshInstance3D) -> void:
	var nm: String = h["nm"]
	var lod: bool = h["lod"]
	var yuz: Array = h["yuz"]
	var ad := String(mi.name)
	if mi.mesh == null or ad.contains("_col_") or ad.ends_with("only"):
		return
	var xf := _ust(mi, h["n"])
	for si in mi.mesh.get_surface_count():
		if mi.mesh.surface_get_primitive_type(si) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var mat: Material = mi.get_surface_override_material(si)
		if mat == null:
			mat = mi.mesh.surface_get_material(si)
		if vid != "kiri" and nm.contains("karst") and mat != null and not String(mat.resource_name).contains("rock"):
			continue   # büyütülünce yaprakları dev levha oluyor; kayanın ağaçları plandan (gerçek ağaç)
		if nm.contains("karst") and ayar.has("kaya_renk") and mat is BaseMaterial3D:
			if not _kaya_mat.has(mat):
				var m2: BaseMaterial3D = mat.duplicate()
				m2.albedo_color *= ayar["kaya_renk"]
				_kaya_mat[mat] = m2
			mat = _kaya_mat[mat]
		elif nm.contains("karst") and ayar.has("kaya_renk") and _kaya_mat.is_empty():
			_kaya_mat[mat] = mat
			print("KAYA malzemesi: ", mat.get_class() if mat else "yok")
		if mat is StandardMaterial3D and not mat.vertex_color_use_as_albedo and mat.albedo_texture == null and mi.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR:   # rengi köşelerinde taşıyan parça (kaya çamı) beyaz çıkıyordu
			if not _kose_mat.has(mat):
				_kose_mat[mat] = mat.duplicate()
				_kose_mat[mat].vertex_color_use_as_albedo = true
			mat = _kose_mat[mat]
		var a: Array = mi.mesh.surface_get_arrays(si).duplicate()
		a[Mesh.ARRAY_BONES] = null
		a[Mesh.ARRAY_WEIGHTS] = null
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		for t in 2:
			if lod and ((t == 0) == ad.contains("_lod1")) and not ad.contains("pine"):
				continue
			var k := "%d|%s" % [mat.get_rid().get_id() if mat else 0, a[Mesh.ARRAY_COLOR] != null]
			if not yuz[t].has(k):
				yuz[t][k] = [SurfaceTool.new(), mat]
			(yuz[t][k][0] as SurfaceTool).append_from(am, 0, xf)


func _mb_bitir(h: Dictionary, t: int) -> void:
	if t == 1 and not h["lod"]:
		return
	var yuz: Array = h["yuz"]
	var me := ArrayMesh.new()
	for k in yuz[t]:
		(yuz[t][k][0] as SurfaceTool).commit(me)
		me.surface_set_material(me.get_surface_count() - 1, yuz[t][k][1])
	h["d"]["u" if t == 1 else "y"] = me


func _mb_son(h: Dictionary) -> Dictionary:
	var n: Node3D = h["n"]
	for cs in n.find_children("*", "CollisionShape3D", true, false):
		h["d"]["sh"].append([cs.shape, _ust(cs, n)])
	n.free()
	_m[h["nm"]] = h["d"]
	return h["d"]


## planın kit modelleri yerleşimden önce kareler boyunca birleştirilir (oyuncu evi, han, lokanta tek karede 160 ms takıyordu)
func _on_bekle() -> bool:
	if not await super._on_bekle():
		return false
	var ad := {kage_ad: true, String(ayar.get("talim", "")): true}
	for k in plan["oda"]:
		ad[String(plan["oda"][k][0])] = true
	for k in ["yapi", "kaya", "esya"]:
		for e in plan.get(k, []):
			ad[String(e[0])] = true
	for nm in ad:
		var p := _yol_bul(nm)
		if _m.has(nm) or p == "" or p.begins_with(dizin) or nm.begins_with("sk_"):
			continue
		var h := _mb_ac(nm, p)
		for mi in h["mi"]:
			_mb_ekle(h, mi)
			if not await _nefes():
				h["n"].free()
				return false
		for t in 2:
			_mb_bitir(h, t)
			if not await _nefes():
				h["n"].free()
				return false
		_mb_son(h)
	return true


static func _ust(n: Node3D, kok: Node) -> Transform3D:
	var xf := n.transform
	var q: Node = n.get_parent()
	while q != kok and q is Node3D:
		xf = (q as Node3D).transform * xf
		q = q.get_parent()
	return xf


func _iz(nm: String) -> Array:   # [x0, x1, öne, arkaya]
	var d := _model(nm)
	if d["y"] == null:
		return []
	var b: AABB = (d["y"] as Mesh).get_aabb()
	return [b.position.x, b.end.x, b.end.z, -b.position.z]


# ------------------------------------------------------------------ yerleşim
# kulenin seyir katı (modelden ölçüldü, m): "Köyü seyret" noktası ve nöbet durağı bu kata iner; eskiden hep 41,3 m'deydi, alçak kulelerde ulaşılmıyordu
const GOZCU_KAT := {"yu_kule": 10.2, "sm_kule": 8.7, "ks_gozcu": 11.7, "tk_kule": 10.7, "nm_kule": 8.2, "tn_kule": 10.2, "tt_kule": 9.0, "uz_y1_kule": 15.2, "ot_ev_c": 12.6, "am_kule_c": 28.2,
	"iw_kule_d": 29.2, "ki_kule_b": 34.2}
func _buyukler(v: Dictionary) -> void:
	var BVS = LazyFx.g("BuildVillageStory")
	var s: Dictionary = BVS._sites(v)
	s["exam"] = BVS.exam_ground(v)
	for k in s:
		var p := Vector2(s[k].x - float(v["x"]), -(s[k].y - float(v["y"])))
		nokta_yer[k] = p
		if OS.get_environment("S2D") != "":
			print("KOY_YER %s %s %.0f %.0f" % [vid, k, p.x, p.y])
	if nokta_yer.has("stadium") and O2["FP"].has(ayar.get("arena", "")):
		var p0: Vector2 = nokta_yer["stadium"]
		_bina(ayar["arena"], p0.x, p0.y, atan2(p0.x, p0.y) + PI, _rect(p0.x, p0.y, 0.0, O2["FP"][ayar["arena"]], 2.0), false)
	if nokta_yer.has("training") and _yol_bul(ayar["talim"]) != "":
		var p2: Vector2 = nokta_yer["training"]
		var f := _iz(ayar["talim"])
		_isaret(_rect(p2.x, p2.y, 0.0, [f[0], f[1], f[3], f[2]], 1.0), "bina")
		talim_xf = Transform3D(Basis.IDENTITY, Vector3(p2.x, gy(p2.x, p2.y), p2.y))
		_koy(ayar["talim"], talim_xf)
		var tm: Vector3 = C * Vector3(1, 0, 1) + talim_xf.origin
		for i in 3:   # saha döşemesinin içinden çim çıkmaz (üç şerit ≈ yuvarlak taban)
			var en: float = [17.0, 13.5, 8.0][i]
			load("res://scripts/world/road_map.gd").add_lane(Vector2(tm.x, tm.z - [8.0, 13.5, 17.5][i]), Vector2(tm.x, tm.z + [8.0, 13.5, 17.5][i]), en)
		if not Interact.items.any(func(it): return String(it.get("kind", "")) == "training" and it.get("pos") is Vector3 and (it["pos"] as Vector3).distance_to(tm) < 40.0):
			# Nami, Uzushio, Tetsu: köy hikâye kurucusu bu köylerde çalışmaz, hoca noktası burada doğar (kuklaları _noktalar kurar)
			Interact.add({"pos": tm + Vector3(0, 0.1, 12.0), "radius": 6.0, "kind": "training", "label": "[F] Antrenman yap (chakra kontrolü)", "vid": vid, "_koy": vid})
		if vid == "yu":
			_talim_havuz(C * Vector3(1, 0, 1) + talim_xf * Vector3(0, 0.44, -11.2), 9.9, 5.3)
	for k in ["lookout", "exam"]:
		if k == "exam" and not BVS.exam_alan(vid).is_empty():
			continue   # elle sınav bölgesinin kendi kulesi var
		if nokta_yer.has(k):
			var p3: Vector2 = nokta_yer[k]
			_bina(ayar["gozcu"], p3.x, p3.y, 0.0, _rect(p3.x, p3.y, 0.0, O2["FP"][ayar["gozcu"]], 1.0))
			if k == "lookout" and GOZCU_KAT.has(ayar["gozcu"]):
				gozcu_kat = binalar[-1]["xf"] * Vector3(0, GOZCU_KAT[ayar["gozcu"]] + 0.3, -float(O2["FP"][ayar["gozcu"]][2]) * 0.5)


## Yugakure talim sahası: kazıkların altındaki taş kenarlı sıcak havuz (köy göllerinin suyu, elips; model plan/blender/talim)
func _talim_havuz(o: Vector3, rx: float, rz: float) -> void:
	var M: Node3D = load("res://scripts/world/manzara.gd").new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 28:
		for j in 4:
			var q: Array = []
			for e in [[i, j], [i, j + 1], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i + 1, j]]:
				var a := TAU * float(e[0]) / 28.0
				q.append(Vector3(cos(a) * rx * float(e[1]) / 4.0, 0, sin(a) * rz * float(e[1]) / 4.0))
			for v in q:
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(v.x / rx, v.z / rz) * 0.5 + Vector2(0.5, 0.5))
				st.add_vertex(v)
	var mi := MeshInstance3D.new()
	mi.name = "TalimHavuzu"
	mi.mesh = st.commit()
	var mat: ShaderMaterial = M._su_mat(false)
	mat.set_shader_parameter("surface_displacement", 0.03)
	mi.material_override = mat
	root.add_child(mi)
	mi.global_position = o
	M.free()
	Game.add_water(mi, Vector2(o.x, o.z), Vector2(rx, rz) * 2.0, 0.0, o.y, true)
	Steam.add(o + Vector3(-3.0, 0.3, 0))
	Steam.add(o + Vector3(3.5, 0.3, 0))


func _kopruler() -> void:
	var atla := 0
	for k in plan["oda"]:   # kapısı açılmayan işlevli bina da yerinde durur
		if not _oda_alinan.has(k):
			var o: Array = plan["oda"][k]
			var r0 := _rect(float(o[1]), float(o[2]), float(o[3]), O2["FP"][o[0]], 0.0)
			if _bos(r0):
				_bina(o[0], float(o[1]), float(o[2]), float(o[3]), r0)
	for e in plan["yapi"]:
		if not await _nefes():
			return
		var r := _rect(float(e[1]), float(e[2]), float(e[3]), O2["FP"][e[0]], -0.2)
		var ramp := String(e[0]).ends_with("rampa")
		if not ramp and (not _bos(r, ["nokta"]) or not _duz(r, gy(float(e[1]), float(e[2])))):
			atla += 1
			continue
		_bina(e[0], float(e[1]), float(e[2]), float(e[3]), r, not ramp)
	for e in plan["kaya"]:
		if not await _nefes():
			return
		var s := float(e[4])
		var sy := float(e[5]) if e.size() > 5 else s
		var x := float(e[1])
		var z := float(e[2])
		var yk := gy(x, z)
		if String(e[0]).contains("_dag_"):   # yamaca oturan granit sütun: dibi izinin en alçak yerine iner, tepesi yerinde kalır
			var dip := yk
			for k in 24:
				var rr := (34.0 if k % 2 == 0 else 18.0) * s
				dip = minf(dip, gy(x + sin(k * TAU / 24.0) * rr, z + cos(k * TAU / 24.0) * rr))
			dip = maxf(dip, yk - 110.0)
			sy += (yk - dip) / 78.0
			yk = dip
		_koy(e[0], Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3(s, sy, s)), Vector3(x, yk - (0.1 if String(e[0]).contains("onsen") else 1.5), z)))
		if String(e[0]).contains("onsen"):
			Steam.add(Vector3(C.x + x, gy(x, z) + 1.0, C.z + z))
		_isaret(_rect(x, z, float(e[3]), _kaya_iz(e[0], s)), "bina")
	sayim["atlanan"] = atla
	if not await _nefes():
		return
	_yariklar()


## kaya / dev mantar / dev ağaç: modelin kendi tabanı (mantar ve ağaçta yalnız gövde)
static func _kaya_iz(nm: String, s: float) -> Array:
	var ky: String = load("res://scripts/world/parsel.gd").yol_bul(nm)
	if ky == "":
		return [-9.0 * s, 9.0 * s, 9.0 * s, 9.0 * s]
	var VB = load("res://scripts/world/villages_bl.gd")
	VB._prep(ky)
	var bb: AABB = VB._aabb.get(ky, AABB(Vector3(-9, 0, -9), Vector3(18, 9, 18)))
	var k := s * (0.28 if nm.contains("mantar") or nm.contains("mushroom") or nm.contains("agac") or nm.begins_with("tree_") else 0.9)
	return [bb.position.x * k, bb.end.x * k, -bb.position.z * k, bb.end.z * k]


## platolu köy (Iwa): yarıkların üstündeki ahşap geçitler, dipteki su, plato kenarından dökülen şelaleler
func _yariklar() -> void:
	for e in plan.get("gecit", []):
		var t := gy(0, 0) if plan["taban"] is String else float(plan["taban"])
		var a := Vector3(float(e[0]), t + float(e[2]), float(e[1]))
		var b := Vector3(float(e[3]), t + float(e[5]), float(e[4]))
		var x := (b - a).normalized()
		var z := x.cross(Vector3.UP).normalized()
		Game.add_tabliye(a + Vector3(C.x, 0, C.z), b + Vector3(C.x, 0, C.z), (float(e[7]) if e.size() > 7 else 2.3) + 0.5)
		_koy(String(e[6]) if e.size() > 6 else "iw_kopru", Transform3D(Basis(x * (a.distance_to(b) / 30.0), z.cross(x), z * ((float(e[7]) * 2.0 + 1.0) / 4.6 if e.size() > 7 else 1.0)), (a + b) * 0.5))
	if not plan.has("su") and plan.get("dere", []).is_empty() and plan.get("gol", []).is_empty():
		return
	var M: Node3D = load("res://scripts/world/manzara.gd").new()
	var kok2 := Node3D.new()
	kok2.name = "KoySu_" + vid
	root.add_child(kok2)
	kok2.global_position = Vector3.ZERO
	var y0 := float(plan["taban"])
	var r := float(plan.get("su_r", 752.0))
	if plan.has("su"):
		M._su(kok2, {"gol": [C.x, C.z, y0 + float(plan["su"]), r, r]})
	for g in plan.get("gol", []):
		M._su(kok2, {"gol": [C.x + float(g[0]), C.z + float(g[1]), y0 + float(g[2]), float(g[3]), float(g[4])]})
	for s in plan.get("dere", []):
		M._su(kok2, {"su": (s as Array).map(func(q): return [C.x + float(q[0]), C.z + float(q[1]), y0 + float(q[2]), float(q[3])])})
	for s in plan.get("selale", []):
		var l := []
		for q in s:
			l.append([C.x + float(q[0]), C.z + float(q[1]), y0 + float(q[2]), float(q[3])])
		M._su(kok2, {"su": l})
	M.free()
	# yamacın kesitine oturan şelale modelleri (Blender: plan/blender/taki_selale.py): [ad, x, z, yön, havuz su yüzü, genişlik]
	for s in plan.get("selale_model", []):
		var p := _yol_bul(String(s[0]))
		if p == "":
			push_warning("şelale modeli yok: " + String(s[0]))
			continue
		var n: Node3D = (load(p) as PackedScene).instantiate()
		kok2.add_child(n)
		n.global_position = Vector3(C.x + float(s[1]), y0 + float(s[4]), C.z + float(s[2]))
		n.rotation.y = float(s[3])
		for gi in n.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for ap in n.find_children("*", "AnimationPlayer", true, false):
			for an in (ap as AnimationPlayer).get_animation_list():
				if String(an).ends_with("_loop"):
					(ap as AnimationPlayer).get_animation(an).loop_mode = Animation.LOOP_LINEAR
					(ap as AnimationPlayer).play(an)
					break
		Waterfalls.ses(kok2, n.global_transform * Vector3(0, 3.0, 2.0), float(s[5]))   # köpük modelin kendisinde; bulanık sis yok


func _tezgahlar() -> void:
	var n := 0
	for e in plan["esya"]:
		if not await _nefes():
			return
		var nm: String = e[0]
		var x := float(e[1])
		var z := float(e[2])
		var yaw := float(e[3])
		if O2["FP"].has(nm):
			var r := _rect(x, z, yaw, O2["FP"][nm], 0.2)
			if _bos(r, ["nokta"]):
				_bina(nm, x, z, yaw, r, false)
			continue
		if nm.begins_with("sk_"):      # yeni fener direkleri: sokak takımıyla aynı yoldan
			_sokak_parca(nm, x, z, yaw)
			continue
		var b := _iz(nm)
		if b.is_empty():
			continue
		if _esya(nm, b, x, z, yaw, 99.0):
			n += 1
			if nm.contains("stall"):
				tezgah_xf.append(Transform3D(Basis(Vector3.UP, yaw), Vector3(C.x + x, gy(x, z), C.z + z)))
	sayim["plan_esya"] = n
	await _sokak(true)


func _sokak_ustu() -> void:
	pass


func _esyalar() -> bool:
	return true


func _teller() -> bool:
	return true


func _agaclar() -> void:
	await super._agaclar()
	var F = load("res://scripts/world/flora_bl.gd")
	var n := 0
	for e in plan.get("dam", []):   # kule damındaki ağaçlar (kulesi kurulmadıysa yok)
		if not await _nefes():
			return
		var x := float(e[1])
		var z := float(e[2])
		if e.size() < 7 and not _ic(Vector2(x, z), ["bina"]):
			continue
		var ms: Array = F.meshes(e[0])
		if ms.is_empty():
			continue
		var xf := Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3.ONE * float(e[4])), Vector3(x, (gy(float(e[7]), float(e[8])) if e.size() > 8 else gy(x, z)) + float(e[5]) - 0.4, z))   # kaya üstündeki ağaç: kot kayanın dibinden (plan/kaya_agac.py)
		_ekle("agac_dam_" + String(e[0]), false, ms[0], xf, Color(0, 0, 0, 1))
		_ekle("agac_dam_" + String(e[0]), true, ms[1], xf, Color(0, 0, 0, 1))
		n += 1
	sayim["dam"] = n


func _kanyon(_v: Dictionary) -> void:
	pass


func _gece_kur() -> void:
	sonlar[vid] = self
	Lights.kaydet("v:" + vid, _isik, true)
	for p in sokak_fener:      # _noktalar köyün eski fener listesini sildikten sonra
		Lights.add(p)
	_saticilar()


## uzak görünüş (köy akışla kurulmadan önce): Kage binası + çevre kayaları
static func uzak_koy(parent: Node3D, v: Dictionary) -> void:
	var b = load("res://scripts/world/koy_plan_bl.gd").new().kur(String(v["id"]))
	var n := Node3D.new()
	n.name = "SiluetBL_" + String(v["id"])
	parent.add_child(n)
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	n.position = c
	var l: Array = [[b.kage_ad, b.kage_x, b.kage_z, b.kage_yon, 1.0]]
	l.append_array(b.plan["kaya"])
	# aynı kayanın bütün kopyaları tek çizim: köy başına 900-1500 ayrı kaya, kilometrelerce öteden her karede tek tek çiziliyordu
	var grup := {}
	for e in l:
		var d: Dictionary = b._model(e[0])
		var ag: Mesh = d["u"] if d["u"] != null else d["y"]
		if ag == null:
			continue
		if e != l[0] and ag.get_aabb().size.y * float(e[5] if e.size() > 5 else e[4]) < 16.0:
			continue   # 4,6 km'den bir iki piksel: köy başına ~1000 küçük kaya boşuna çiziliyordu
		if not grup.has(ag):
			grup[ag] = []
		(grup[ag] as Array).append(Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3(float(e[4]), float(e[5]) if e.size() > 5 else float(e[4]), float(e[4]))), Vector3(float(e[1]), Game.terrain_height(c.x + float(e[1]), c.z + float(e[2])) - 1.0, float(e[2]))))
	for ag in grup:
		var xs: Array = grup[ag]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = ag
		mm.instance_count = xs.size()
		for i in xs.size():
			mm.set_instance_transform(i, xs[i])
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.visibility_range_begin = 4600.0
		m.visibility_range_end = 11000.0
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(m)


# ------------------------------------------------------------------ oyun noktaları: eski köy hiç kurulmaz, kapılar doğrudan plandan
## Kage kapısı, dükkânlar, oyuncu evi, kumarhane, kapı nöbetçileri, meydan halkı. Akademi / hastane / karargâh kapısı
## BuildVillageStory'den gelir; hepsini _kapilar yeni binasına oturtur.
static func temel(v: Dictionary) -> void:
	var vd := String(v["id"])
	var p: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % vd))
	if not p.has("kage"):   # Suna planında Kazekage konutu ayrı yazılmaz: yeri kurucuda (suna_bl.gd kage_x / kage_z / kage_yon)
		p["kage"] = ["s2_kazekage", 0.0, -66.0, 0.0]
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	var yer := func(x: float, z: float) -> Vector3:
		return Vector3(c.x + x, Game.terrain_height(c.x + x, c.z + z) + 0.1, c.z + z)
	var kapi := func(oda: String, et: String, ek: Dictionary, r: float) -> void:
		var e: Array = p["kage"] if oda == "kage" else p["oda"].get(oda, [])
		if e.is_empty():
			return
		var w: Vector3 = yer.call(float(e[1]) + sin(float(e[3])) * 2.0, float(e[2]) + cos(float(e[3])) * 2.0)
		var d := {"pos": w, "radius": r, "kind": "enter", "label": et, "room": oda, "vid": vd, "out": w, "_koy": vd}
		d.merge(ek)
		Interact.add(d)
	var KA: Array = {"suna": ["Kazekage"], "kiri": ["Mizukage"], "kumo": ["Raikage"], "iwa": ["Tsuchikage"], "ame": ["Amekage"], "tetsu": ["Samuray Generali"], "uzushio": ["Harabe Bekçisi"]}.get(vd, ["Köy Lideri"])
	kapi.call("kage", "[F] Gir: %s Ofisi (%s ile görüş, görevler)" % [KA[0], KA[0]], {"alias": "mission_board"}, 6.0)
	for s in BuildSites.SHOPS:
		kapi.call(s[0], s[1], {"alias": s[3]}, 3.0)
	kapi.call("berber", "[F] Gir: Berber (saç, yüz boyası)", {"alias": "berber"}, 3.0)
	kapi.call("home_player", "[F] Evine gir (uyu, kaydet)", {"home_of": vd}, 2.6)
	kapi.call("gamble", LazyFx.g("GambleHouse").label(vd), {"alias": "gamble"}, 3.0)
	if vd == "suna":   # öteki köylerin pazar noktası tezgâhlarıyla gelir (_tezgah_noktalari); Suna'nınki kendi tezgâhının önüne oturur
		Interact.add({"pos": yer.call(0.0, 95.0), "radius": 6.0, "kind": "shop_items", "label": "[F] Suna Pazarı", "vid": vd, "_koy": vd})
	var VL = load("res://scripts/world/village_life.gd")
	var ls: Array = VL.sites.get(vd, [])
	ls = ls.filter(func(s): return not (s is Dictionary and s.has("_plan")))
	for m in p["meydan"]:
		var w2: Vector3 = yer.call(float(m[1]), float(m[2]))
		if m[0] in ["ana", "pazar", "kaze"]:
			ls.append({"type": "crowd", "pos": w2, "_plan": 1})
		ls.append({"type": "pigeons", "pos": w2 + Vector3(float(m[3]) * 0.4, 0, float(m[4]) * 0.3), "_plan": 1})
	for k in ["inn", "teahouse", "tailor"]:
		var e: Array = p["oda"].get(k, [])
		if not e.is_empty():
			ls.append({"type": "sweep", "pos": yer.call(float(e[1]) + sin(float(e[3])) * 3.4 + cos(float(e[3])) * 2.5, float(e[2]) + cos(float(e[3])) * 3.4 - sin(float(e[3])) * 2.5), "face": float(e[3]), "_plan": 1})
	var kg: Array = p["kage"]
	for sx in [-1.0, 1.0]:
		ls.append({"type": "guard", "pos": yer.call(float(kg[1]) + 8.0 * sx * cos(float(kg[3])) + 4.0 * sin(float(kg[3])), float(kg[2]) + 4.0 * cos(float(kg[3])) - 8.0 * sx * sin(float(kg[3]))), "face": PI + float(kg[3]), "_plan": 1})
	for g in v.get("gates", []):
		var a := deg_to_rad(float(g))
		var o := Vector2(sin(a), -cos(a)) * float(v["r"]) * 0.8
		for sx in [-1.0, 1.0]:
			ls.append({"type": "guard", "pos": yer.call(o.x + cos(a) * 8.0 * sx, o.y + sin(a) * 8.0 * sx), "face": atan2(-sin(a), cos(a)), "_plan": 1})
	VL.sites[vd] = ls


func _tezgah_noktalari() -> void:
	pass


## tezgâhların yemeği ve satıcısı: noktalar yerleştikten sonra, tezgâhın gerçek yerinden
func _saticilar() -> void:
	var SF = load("res://scripts/core/street_food.gd")
	var SS = load("res://scripts/world/street_stalls.gd")
	var VL = load("res://scripts/world/village_life.gd")
	_sokak_saticilar(true)
	for i in tezgah_xf.size():
		var F: Transform3D = tezgah_xf[i]
		var w := F * Vector3(0, 0, 2.2)
		if i == 0:
			Interact.add({"pos": w, "radius": 3.0, "kind": "shop_items", "label": "[F] Pazar", "vid": vid, "_koy": vid})
		else:
			var f: String = SF.food_at(vid, i)
			if f == "craft":
				continue
			var inf: Array = SF.info(f)
			Interact.add({"pos": w, "radius": 2.4, "kind": "street_food", "label": "[F] %s (%d Ryō)" % [inf[0], int(inf[2])], "food": f, "vid": vid, "c": F.origin, "_koy": vid})
		SS._vendor_site(vid, F)
		VL.sites[vid][-1]["_plan"] = 1
