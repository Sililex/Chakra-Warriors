extends RefCounted
## Oyuncunun kendi kıyafeti (2026-12-31): kayıt klasörü/mods/outfits/<ad>/ içinde outfit.json + m.glb ve / ya da f.glb.
## Yalnız model ve json okunur, betik çalıştırılmaz. Köşe rengi oyunun kıyafetleri gibi: doku varsa köşe rengine pişirilir.
static var KOK := "user://mods/outfits"
const MeshArr = preload("res://scripts/core/mesh_arr.gd")
const EN_COK_KOSE := 200000
const EN_COK_BAYT := 60 * 1024 * 1024
const YOK := {"slot": "set", "name": "Kayıp mod kıyafeti", "price": 0, "rank": 0, "sex": "", "desc": "Bu kıyafetin mod klasörü bulunamadı; yerine temel kıyafet görünür."}
static var SETS := {}
static var hatalar := []
static var _okundu := false
static var _mesh := {}


static func benim(sid) -> bool:
	return sid != null and String(sid).begins_with("mod_")


static func tara(zorla := false) -> void:
	if _okundu and not zorla:
		return
	_okundu = true
	SETS.clear()
	_mesh.clear()
	hatalar.clear()
	for ad in DirAccess.get_directories_at(KOK):
		if ad.begins_with("_"):
			continue
		var k := KOK.path_join(ad)
		var j = JSON.parse_string(FileAccess.get_file_as_string(k.path_join("outfit.json"))) if FileAccess.file_exists(k.path_join("outfit.json")) else null
		if not j is Dictionary:
			hatalar.append("%s: outfit.json missing or not valid JSON" % ad)
			continue
		var cins := ""
		for g in ["m", "f"]:
			if FileAccess.file_exists(k.path_join(g + ".glb")):
				cins += g
		if cins == "":
			hatalar.append("%s: m.glb / f.glb missing" % ad)
			continue
		var fiyat = j.get("price", 500)
		SETS["mod_" + ad.to_lower().validate_filename().replace(" ", "_")] = {"slot": "set", "name": String(str(j.get("name", ad))).left(40), "desc": String(str(j.get("description", ""))).left(400),
			"price": clampi(int(fiyat) if fiyat is float or fiyat is int else 500, 0, 1000000), "rank": 0, "sex": "" if cins == "mf" else cins, "_yol": k,
			"_ayak": not j.get("shoes", true) is bool or bool(j.get("shoes", true)), "_omuz": j.get("bare_shoulders", false) is bool and bool(j.get("bare_shoulders", false))}


static func item(id: String) -> Dictionary:
	tara()
	return SETS.get(id, YOK)


static func raf(cins: String) -> Array:
	tara()
	return SETS.keys().filter(func(i): return String(SETS[i]["sex"]) in ["", cins])


## Oyunun kıyafet biçimine çevrilmiş model; olmuyorsa null (çağıran temel kıyafeti kurar)
static func model(sid: String, cins: String, skin: Skin, skel: Skeleton3D) -> ArrayMesh:
	tara()
	var ak := sid + "|" + cins
	if _mesh.has(ak):
		return _mesh[ak]
	_mesh[ak] = null
	if not SETS.has(sid):
		return null
	var yol: String = String(SETS[sid]["_yol"]).path_join(cins + ".glb")
	if not FileAccess.file_exists(yol):
		return null
	var s := [""]
	var am := _cevir(yol, skin, skel, s)
	if am == null:
		hatalar.append("%s: %s" % [yol.trim_prefix(KOK + "/"), s[0]])
		push_warning("KIYAFET MOD %s" % hatalar[-1])
		Hud.msg(LazyFx.g("Lang").t("Mod kıyafeti yüklenemedi: %s") % String(hatalar[-1]), Color(1.0, 0.55, 0.4), 9.0)
		return null
	am.set_meta("skin0", Color(0.9, 0.72, 0.58))
	am.set_meta("dg", [])
	am.set_meta("n_eff", 1.4586 if cins == "m" else 1.3038)
	am.set_meta("bare_sh2", SETS[sid]["_omuz"])
	if SETS[sid]["_ayak"]:
		am.set_meta("foot_y", 0.133 if cins == "m" else 0.11)
		am.set_meta("ayakkabi", true)
	else:
		am.set_meta("foot_y", -99.0)
	_mesh[ak] = am
	return am


static func _cevir(yol: String, skin: Skin, skel: Skeleton3D, hata: Array) -> ArrayMesh:
	var f := FileAccess.open(yol, FileAccess.READ)
	if f == null or f.get_length() > EN_COK_BAYT:
		hata[0] = "file cannot be read or is larger than 60 MB"
		return null
	f.close()
	var g := GLTFDocument.new()
	var st := GLTFState.new()
	if g.append_from_file(ProjectSettings.globalize_path(yol), st) != OK:
		hata[0] = "not a valid GLB file"
		return null
	var n := g.generate_scene(st)
	if n == null:
		hata[0] = "the file has no scene"
		return null
	var bi := {}
	for i in skin.get_bind_count():
		var bn := String(skin.get_bind_name(i))
		bi[bn if bn != "" else String(skel.get_bone_name(skin.get_bind_bone(i)))] = i
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var C := PackedColorArray()
	var B := PackedInt32Array()
	var W := PackedFloat32Array()
	var X := PackedInt32Array()
	for q in n.find_children("*", "MeshInstance3D", true, false):
		var mi := q as MeshInstance3D
		var sk := mi.get_node_or_null(mi.skeleton) as Skeleton3D
		if mi.mesh == null or mi.skin == null or sk == null:
			hata[0] = "object '%s' is not bound to the armature" % mi.name
			n.free()
			return null
		# dosyadaki kemik -> oyunun kemiği (yoksa en yakın bilinen üst kemik) + dinlenme duruşu
		var es := PackedInt32Array()
		var tr: Array[Transform3D] = []
		for i in mi.skin.get_bind_count():
			var b := sk.find_bone(mi.skin.get_bind_name(i)) if String(mi.skin.get_bind_name(i)) != "" else mi.skin.get_bind_bone(i)
			tr.append(sk.get_bone_global_rest(b) * mi.skin.get_bind_pose(i) if b >= 0 else Transform3D.IDENTITY)
			while b >= 0 and not bi.has(sk.get_bone_name(b)):
				b = sk.get_bone_parent(b)
			es.append(int(bi[sk.get_bone_name(b)]) if b >= 0 else -1)
		for si in mi.mesh.get_surface_count():
			if (mi.mesh as ArrayMesh).surface_get_primitive_type(si) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var a := mi.mesh.surface_get_arrays(si)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			if V.size() + v.size() > EN_COK_KOSE:
				hata[0] = "more than %d vertices" % EN_COK_KOSE
				n.free()
				return null
			if a[Mesh.ARRAY_BONES] == null or a[Mesh.ARRAY_WEIGHTS] == null:
				hata[0] = "object '%s' has no bone weights" % mi.name
				n.free()
				return null
			var no: PackedVector3Array = a[Mesh.ARRAY_NORMAL] if a[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
			var vc: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
			var bo: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var we: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			var ma := mi.get_active_material(si) as BaseMaterial3D
			var ana := (ma.albedo_color if ma != null else Color.WHITE).srgb_to_linear()
			var im: Image = null
			if ma != null and ma.albedo_texture != null and uv.size() == v.size():
				im = ma.albedo_texture.get_image()
				if im != null and im.is_compressed():
					im.decompress()
			var ad := bo.size() / v.size()
			var t0 := V.size()
			for i in v.size():
				var dort := []
				for k in ad:
					var w := we[i * ad + k]
					if w > 0.0 and bo[i * ad + k] < es.size() and es[bo[i * ad + k]] >= 0:
						dort.append([w, bo[i * ad + k]])
				if dort.is_empty():
					hata[0] = "object '%s' has vertices without a known bone" % mi.name
					n.free()
					return null
				if dort.size() > 4:
					dort.sort_custom(func(x, y): return x[0] > y[0])
					dort.resize(4)
				var top := 0.0
				for e in dort:
					top += e[0]
				var p := Vector3.ZERO
				var nn := Vector3.ZERO
				for k in 4:
					var var_mi := k < dort.size()
					B.append(es[dort[k][1]] if var_mi else 0)
					W.append(dort[k][0] / top if var_mi else 0.0)
					if var_mi:
						p += (tr[dort[k][1]] * v[i]) * (dort[k][0] / top)
						if no.size() == v.size():
							nn += (tr[dort[k][1]].basis * no[i]) * (dort[k][0] / top)
				if not p.is_finite():
					hata[0] = "broken vertex position"
					n.free()
					return null
				V.append(p)
				N.append(nn.normalized() if nn.length() > 0.0001 else Vector3.UP)
				var c := ana
				if vc.size() == v.size():
					c = Color(c.r * vc[i].r, c.g * vc[i].g, c.b * vc[i].b)
				if im != null:
					var o := im.get_pixel(posmod(int(floor(uv[i].x * im.get_width())), im.get_width()), posmod(int(floor(uv[i].y * im.get_height())), im.get_height())).srgb_to_linear()
					c = Color(c.r * o.r, c.g * o.g, c.b * o.b)
				c = c.linear_to_srgb()
				C.append(Color(clampf(c.r, 0.0, 1.0), clampf(c.g, 0.0, 1.0), clampf(c.b, 0.0, 1.0), 1.0))
			if a[Mesh.ARRAY_INDEX] != null:
				for x in (a[Mesh.ARRAY_INDEX] as PackedInt32Array):
					X.append(t0 + x)
			else:
				for x in v.size():
					X.append(t0 + x)
	n.free()
	if V.is_empty() or X.is_empty():
		hata[0] = "no mesh found"
		return null
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = V
	ar[Mesh.ARRAY_NORMAL] = N
	ar[Mesh.ARRAY_COLOR] = C
	ar[Mesh.ARRAY_BONES] = B
	ar[Mesh.ARRAY_WEIGHTS] = W
	ar[Mesh.ARRAY_INDEX] = X
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	MeshArr.ilistir(am, 0, ar)
	return am


const OKU := """HOW TO ADD YOUR OWN OUTFIT

1. Open _template/m.glb (male) or _template/f.glb (female) in Blender: File > Import > glTF 2.0.
   It holds the game's skeleton and one sample outfit in the right size and pose.
2. Model your outfit on that skeleton. Do not move, rename or delete bones. Bind every object to the
   armature and give it weights (Data Transfer from the sample outfit is the quick way).
3. Colours: use vertex colours, a material colour or an image texture. A texture is turned into vertex
   colours, so fine drawings need enough vertices. The game adds its own shading.
4. Delete the sample outfit. Export > glTF 2.0, format GLB, +Y up, skinning on. Name it m.glb or f.glb.
5. Make a new folder here, for example my_outfit, and put in it: m.glb and / or f.glb, and outfit.json:

{
 "name": "My Outfit",
 "description": "Shown in the shop.",
 "price": 500,
 "shoes": true,
 "bare_shoulders": false
}

   shoes: true if your model has its own shoes. bare_shoulders: true if the shoulders are uncovered.
6. In the game: Settings > General > Add your own outfit. It rereads this folder and lists any problem.
   The outfit is then always on the shelf of every clothing shop.

Limits: 200000 vertices, 60 MB per file. Folders starting with _ are ignored.
To share an outfit, send its folder; the other player puts it in the same place.
If you delete a folder, characters wearing that outfit get a basic one. Saves are not harmed.
"""


## Klasörü, şablonları ve kısa anlatımı hazırlar; klasörün tam yolunu döner ("" = yazılamadı)
static func hazirla() -> String:
	var s := KOK.path_join("_template")
	DirAccess.make_dir_recursive_absolute(s)
	for g in ["m", "f"]:
		var h := s.path_join(g + ".glb")
		if not FileAccess.file_exists(h):
			var b := FileAccess.get_file_as_bytes("res://data/kiyafet_sablon_%s.bin" % g)
			var f := FileAccess.open(h, FileAccess.WRITE)
			if f == null or b.is_empty():
				return ""
			f.store_buffer(b.decompress_dynamic(EN_COK_BAYT, FileAccess.COMPRESSION_GZIP))
			f.close()
	var o := FileAccess.open(KOK.path_join("README.txt"), FileAccess.WRITE)
	if o == null:
		return ""
	o.store_string(OKU)
	o.close()
	tara(true)
	return ProjectSettings.globalize_path(KOK)
