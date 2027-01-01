extends RefCounted
## Yeniden yapılan sırt / bel eşyaları. Burada kaydı olan tür eski modelin ve hazır modelin yerine geçer.
## Blender modeli olan tür (assets/back_bl/<tür>.glb, yapımı plan/blender/sirt) önceliklidir; yoksa kodla kurulan eski hâli.
const PARTS := [preload("res://scripts/actors/back_v2_a.gd"), preload("res://scripts/actors/back_v2_b.gd"), preload("res://scripts/actors/back_v2_c.gd")]
const MeshArr = preload("res://scripts/core/mesh_arr.gd")

const BL_DIR := "res://assets/back_bl/"
const BL_PAY := 1.6            # köşe renginin mavisi = giysi payı / BL_PAY (sirt_kit.GMAX)
static var _bl_kay := {}       # tür -> {"ag": {ad: ağ}, "xf": {ad: dönüşüm}, "zn": {ad: zincir}} ({} = model yok)
static var _bl_hazir := {}     # tür|cinsiyet|renk|giysi payı -> [gövde ağı, bel ağı, [[kemik, sallanan paket], ...]]
static var _bl_mat: ShaderMaterial = null


static func has(kind) -> bool:
	if kind == null:
		return false
	if not _bl_kaynak(String(kind)).is_empty():
		return true
	for p in PARTS:
		if String(kind) in p.KINDS:
			return true
	return false


static func build(m, kind, bc: Color, ch: Vector3, hip: Vector3, toon: Material) -> bool:
	if kind == null:
		return false
	if _bl_build(m, String(kind), bc):
		return true
	for p in PARTS:
		if String(kind) in p.KINDS:
			return p.build(m, String(kind), bc, ch, hip, toon)
	return false


# ------------------------------------------------------------------ Blender modelleri
## Düğümler: gogus / bel (ortak eşya, yer_m | yer_f ile yerleşir), gogus_m | _f, bel_m | _f (bedene özel kayışlar, model uzayı),
## sark_<n>[_m | _f] göğüse, sarkbel_<n>.. kalçaya bağlı sallanan parça; zinciri <ad>_p0, _p1.. boş düğümleri.
## Köşe rengi: r = oyuncunun rengini alır, g = temas gölgesi, b = giysi payı; UV2 = giysi kalınlaşınca kayma yönü.
static func _bl_kaynak(kind: String) -> Dictionary:
	if _bl_kay.has(kind):
		return _bl_kay[kind]
	var out := {}
	var p := BL_DIR + kind + ".glb"
	if kind != "" and ResourceLoader.exists(p):
		var ps := load(p) as PackedScene
		if ps != null:
			var root := ps.instantiate()
			var ag := {}
			var xf := {}
			var zn := {}
			for n in root.find_children("*", "Node3D", true, false):
				var ad := String(n.name)
				if n is MeshInstance3D:
					ag[ad] = n.mesh
				else:
					xf[ad] = (n as Node3D).transform
			for ad in ag:
				if not String(ad).begins_with("sark"):
					continue
				var pts := PackedVector3Array()
				while xf.has("%s_p%d" % [ad, pts.size()]):
					pts.append((xf["%s_p%d" % [ad, pts.size()]] as Transform3D).origin)
				if pts.size() >= 2:
					zn[ad] = pts
			root.free()
			if not ag.is_empty():
				out = {"ag": ag, "xf": xf, "zn": zn}
	_bl_kay[kind] = out
	return out


static func _bl_malzeme() -> ShaderMaterial:
	if _bl_mat == null:   # boyalı doku atlasta: duvar sıvası dokusu ve gürültü yok
		_bl_mat = LazyFx.g("Props").toon().duplicate()
		_bl_mat.set_shader_parameter("tex", load(BL_DIR + "sirt_atlas.png"))
		_bl_mat.set_shader_parameter("detail_tex_amt", 0.0)
		_bl_mat.set_shader_parameter("detail_noise", 0.0)
	return _bl_mat


static func _bl_build(m, kind: String, bc: Color) -> bool:
	var src := _bl_kaynak(kind)
	if src.is_empty():
		return false
	var g := "f" if str(m.look.get("gender", "m")) == "f" else "m"
	var pay := _giysi_payi(m)
	var key := "%s|%s|%s|%.3f|%.3f" % [kind, g, bc.to_html(), pay.x, pay.y]
	if not _bl_hazir.has(key):
		var par := []
		for x in [["gogus", "yer_"], ["bel", "yer_bel_"]]:
			var dz := []
			var py: float = pay.y if x[0] == "bel" else pay.x
			if src["ag"].has(x[0]):
				_bl_ekle(dz, src["ag"][x[0]], src["xf"].get(x[1] + g, Transform3D.IDENTITY), bc, py)
			if src["ag"].has(x[0] + "_" + g):
				_bl_ekle(dz, src["ag"][x[0] + "_" + g], Transform3D.IDENTITY, bc, py)
			par.append(_bl_ag(dz))
		var sal := []
		for ad in src["zn"]:
			var s := String(ad)
			if s.ends_with("_f" if g == "m" else "_m"):
				continue
			var dz := []
			var kay := _bl_ekle(dz, src["ag"][ad], Transform3D.IDENTITY, bc, pay.y if s.begins_with("sarkbel") else pay.x)
			var pts: PackedVector3Array = src["zn"][ad].duplicate()
			for i in pts.size():
				pts[i] += kay
			var pk := Dangle.build(null, [{"pts": pts, "stiff": 0.24, "stiff_tip": 0.08, "damp": 0.82, "grav": 0.7, "drag": 1.2, "air": 0.3, "follow": 0.5, "col_r": 0.012, "col_from": 1}],
				func(_i, v, _si): return [[0, Dangle.project(pts, v)[0], 1.0]], [dz])
			sal.append(["Hips" if s.begins_with("sarkbel") else "UpperChest", pk])
		_bl_hazir[key] = [par[0], par[1], sal]
	var e: Array = _bl_hazir[key]
	if e[0] != null:
		m._mesh_on("UpperChest", e[0], Transform3D.IDENTITY)
	if e[1] != null:
		m._mesh_on("Hips", e[1], Transform3D.IDENTITY)
	for d in e[2]:   # paket ortak, sallanma durumu kişi başına
		var dn = Dangle.make(d[1], _bl_malzeme())
		if dn != null:
			m._attach(d[0], Transform3D.IDENTITY).get_child(0).add_child(dn)
			m._dangles.append(dn)
	return true


## Giyilen kıyafetin gerçek kalınlığı (x: göğüs-sırt, y: bel): kabuğun ve bedenin dış kesiti açı açı kıyaslanır. Eskiden yalnız yelek /
## dış giysi adına bakılıyordu; kalın yelek eteği, geniş kuşak ve bol ceket kemeri / kayışı yutuyordu (2026-12-23).
static var _pay := {}
static func _giysi_payi(m) -> Vector2:
	var taban: float = PARTS[0]._pad(m)
	var out := Vector2(taban, taban * 0.75)
	if m.body_mesh == null or m.body_mesh.mesh == null or m.skel == null:
		return out
	var kab := []
	var key := str(m.look.get("gender", "m"))
	for c in m.skel.get_children():
		if c is MeshInstance3D and c != m.body_mesh and c.skin != null and c.mesh is ArrayMesh and c.visible:
			kab.append(c.mesh)
			key += "|%d" % (c.mesh as Mesh).get_instance_id()
	if kab.is_empty():
		return out
	if not _pay.has(key):
		var bel: float = m._bp("Hips").y
		var boyun: float = m._bp("Neck").y
		var bant := [Vector2(lerpf(bel, boyun, 0.38), boyun - 0.05), Vector2(bel - 0.03, bel + 0.09)]
		var r := [0.0, 0.0]
		for b in 2:
			var ic := _kesit([m.body_mesh.mesh], bant[b])
			var dis := _kesit(kab, bant[b])
			var f := []
			for i in ic.size():
				if ic[i] > 0.03 and dis[i] > ic[i]:
					f.append(dis[i] - ic[i])
			f.sort()
			if f.size() > 8:
				r[b] = float(f[int(f.size() * 0.8)]) + 0.006
		_pay[key] = Vector2(clampf(r[0], 0.0, 0.08), clampf(r[1], 0.0, 0.09))
	return Vector2(maxf(out.x, _pay[key].x), maxf(out.y, _pay[key].y))


## Gövdenin (kollar hariç) dış yarıçapı: 24 açı x 6 yükseklik dilimi
static func _kesit(aglar: Array, bant: Vector2) -> PackedFloat32Array:
	var r := PackedFloat32Array()
	r.resize(144)
	for me: Mesh in aglar:
		for s in me.get_surface_count():
			var vs: PackedVector3Array = MeshArr.get_arrays(me, s)[Mesh.ARRAY_VERTEX]
			for i in range(0, vs.size(), 3 if vs.size() > 15000 else 1):
				var v := vs[i]
				if v.y < bant.x or v.y >= bant.y or absf(v.x) > 0.19:
					continue
				var k := int((v.y - bant.x) / (bant.y - bant.x) * 6.0) * 24 + int(fposmod(atan2(v.x, v.z), TAU) / TAU * 23.999)
				r[k] = maxf(r[k], Vector2(v.x, v.z).length())
	return r


## Modeli yerine koyar, giysi kalınlığı kadar dışa kaydırır, oyuncunun rengini işler ve dz dizilerine ekler (malzeme başına tek ağ).
## Dönüş: ortalama kayma (sallanan parçanın zinciri aynı kadar kayar).
static func _bl_ekle(dz: Array, mesh: Mesh, M: Transform3D, bc: Color, pad: float) -> Vector3:
	var a: Array = MeshArr.get_arrays(mesh, 0)   # ekran kartından bir kez okunur, sonra saklanır
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var nr: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var u2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	if dz.is_empty():
		dz.resize(Mesh.ARRAY_MAX)
		dz[Mesh.ARRAY_VERTEX] = PackedVector3Array()
		dz[Mesh.ARRAY_NORMAL] = PackedVector3Array()
		dz[Mesh.ARRAY_COLOR] = PackedColorArray()
		dz[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
		dz[Mesh.ARRAY_INDEX] = PackedInt32Array()
	var ov: PackedVector3Array = dz[Mesh.ARRAY_VERTEX]
	var on: PackedVector3Array = dz[Mesh.ARRAY_NORMAL]
	var oc: PackedColorArray = dz[Mesh.ARRAY_COLOR]
	var oi: PackedInt32Array = dz[Mesh.ARRAY_INDEX]
	var uv: PackedVector2Array = dz[Mesh.ARRAY_TEX_UV]
	var k0 := ov.size()
	var top := Vector3.ZERO
	for i in v.size():
		var x := u2[i].x * 2.0 - 1.0
		var y := u2[i].y * 2.0 - 1.0
		var z := 1.0 - absf(x) - absf(y)
		if z < 0.0:
			var x0 := x
			x = (1.0 - absf(y)) * (1.0 if x >= 0.0 else -1.0)
			y = (1.0 - absf(x0)) * (1.0 if y >= 0.0 else -1.0)
		var kay := Vector3(x, y, -z).normalized() * (pad * c[i].b * BL_PAY)
		top += kay
		ov.append(M * v[i] + kay)
		on.append((M.basis * nr[i]).normalized())
		var r := Color.WHITE.lerp(bc, c[i].r) * c[i].g
		r.a = 1.0
		oc.append(r)
	uv.append_array(a[Mesh.ARRAY_TEX_UV])
	for i in ix.size():
		oi.append(ix[i] + k0)
	dz[Mesh.ARRAY_VERTEX] = ov
	dz[Mesh.ARRAY_NORMAL] = on
	dz[Mesh.ARRAY_COLOR] = oc
	dz[Mesh.ARRAY_TEX_UV] = uv
	dz[Mesh.ARRAY_INDEX] = oi
	return top / maxf(v.size(), 1.0)


static func _bl_ag(dz: Array) -> ArrayMesh:
	if dz.is_empty():
		return null
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dz)
	MeshArr.ilistir(am, 0, dz)   # uzaklık kademesi ekran kartından okumasın
	am.surface_set_material(0, _bl_malzeme())
	return am
