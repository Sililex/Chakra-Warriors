class_name KanFx
extends Node
## Kan (2027-01-01, Blender: plan/blender/kan/kan.py). Sıçrama: kare başına bir sıvı ağı, 60 kare/sn; leke: ıslak yüzeyli yer / duvar izi, zamanla koyulaşır.

const MeshArr = preload("res://scripts/core/mesh_arr.gd")
const D := "res://assets/fx_bl/kan/"
const KARE := 46
const LEKE_EN := 160      # aynı anda en çok leke: en eskisi yeniden kullanılır
const SICRA_EN := 20      # aynı anda en çok sıçrama
const SH := """
shader_type spatial;
render_mode cull_back, shadows_disabled, specular_schlick_ggx;
instance uniform float yer = -9999.0;   // zeminin altına geçen damla çizilmez
varying float wy;
void vertex() {
	wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}
void fragment() {
	if (wy < yer) {
		discard;
	}
	float ince = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	ALBEDO = mix(vec3(0.20, 0.004, 0.008), vec3(0.50, 0.014, 0.018), ince);   // kalın orta koyu, ışık geçen ince kenar canlı
	ROUGHNESS = 0.14;
	SPECULAR = 0.6;
	EMISSION = vec3(0.05, 0.001, 0.002) * ince;
}
"""
static var _kare := {}     # tür -> 46 ağ
static var _mat: ShaderMaterial
static var _dok := {}
static var _orm: ImageTexture
var _canli: Array = []     # [düğüm, kareler, t]
var _bos: Array = []
var _leke: Array = []
var _t0 := 0
var _n := 0
var _sn := 0.0
var _say := 0
var _izler: Array = []     # [kişi, kalan süre, sonraki damla]


## Ağlar, dokular, boya: açılışta hazırlanır (ilk vuruşta donmasın)
static func hazirla() -> void:
	if _mat != null:
		return
	_mat = ShaderMaterial.new()
	var s := Shader.new()
	s.code = Game.sh(SH)
	_mat.shader = s
	for tur in ["kesik", "darbe", "hafif"]:
		var L := []
		L.resize(KARE)
		var k: Node = (load(D + "kan_%s.glb" % tur) as PackedScene).instantiate()
		for m in k.find_children("*", "MeshInstance3D", true, false):
			L[int(String(m.name).substr(1, 2))] = (m as MeshInstance3D).mesh
		k.free()
		_kare[tur] = L
	for a in ["gol0", "gol1", "darbe0", "darbe1", "iz0", "iz1", "damla0", "duvar0", "duvar1"]:
		_dok[a] = [load(D + "leke_%s.png" % a), load(D + "leke_%s_n.png" % a)]
	var im := Image.create(8, 8, true, Image.FORMAT_RGBA8)
	im.fill(Color(1.0, 0.16, 0.0, 1.0))   # örtme yok, ıslak parlak, metal değil
	im.generate_mipmaps()
	_orm = ImageTexture.create_from_image(im)
	kesit(1.0).free()   # ilk kopmada yükleme takılması olmasın


static func _zemin(p: Vector3, ust: float) -> Dictionary:
	var gy: float = Game.ground_height(p.x, p.z)
	var sp := FX.get_viewport().get_world_3d().direct_space_state
	var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, ust, p.z), Vector3(p.x, gy - 1.0, p.z), 1))
	if not h.is_empty() and h["position"].y >= gy:
		return {"p": h["position"], "n": h["normal"]}
	return {"p": Vector3(p.x, gy, p.z), "n": Vector3.UP}


func sicra(pos: Vector3, yon: Vector3, guc: float) -> void:
	hazirla()
	var d := Vector3(yon.x, 0, yon.z)
	d = d.normalized() if d.length() > 0.05 else Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU)
	var z := _zemin(pos + d * 0.5, pos.y + 0.3)
	var zy: float = (z["p"] as Vector3).y
	var olc := 0.72 + 0.45 * guc
	var yakin: bool = FX.seen(pos, 3.0)
	if yakin and _canli.size() < SICRA_EN:
		var m: MeshInstance3D = _bos.pop_back() if not _bos.is_empty() else null
		if not is_instance_valid(m):
			m = MeshInstance3D.new()
			m.material_override = _mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(m)
		var K: Array = _kare["hafif" if guc < 0.45 else ("kesik" if randf() < 0.5 else "darbe")]
		m.global_transform = Transform3D(Basis.looking_at(d).scaled(Vector3(olc * (1.0 if randf() < 0.5 else 0.85), olc, olc)), pos)
		m.mesh = K[0]
		m.set_instance_shader_parameter("yer", zy)
		m.visible = true
		_canli.append([m, K, 0.0])
	var now := Time.get_ticks_msec()
	if now - _t0 > 1000:
		_t0 = now
		_n = 0
	if _n > 24 or pos.y - zy > 14.0:   # kalabalık savaş / havada yüksekte
		return
	var sure := clampf(sqrt(maxf(0.1, pos.y - zy) * 2.0 / 11.0), 0.2, 1.4)
	var ss := get_tree()
	# fışkırma yönünde uzayan iz + altında darbe lekesi
	_n += 2
	var p1 := pos + d * (0.9 * olc + 0.3)
	ss.create_timer(sure + 0.05, false).timeout.connect(func(): yere("iz%d" % (randi() % 2), p1, (1.0 + 0.9 * guc) * randf_range(0.85, 1.15), d, pos.y + 0.3))
	var p2 := pos + d * 0.3
	ss.create_timer(sure, false).timeout.connect(func(): yere("darbe%d" % (randi() % 2) if guc > 0.45 else "damla0", p2, (0.45 + 0.75 * guc) * randf_range(0.85, 1.15), d.rotated(Vector3.UP, randf() * TAU), pos.y + 0.3))
	# arkada duvar varsa kan duvara çarpar ve aşağı süzülür
	if guc > 0.3:
		var h := FX.get_viewport().get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pos, pos + d * 2.4 + Vector3.UP * 0.15, 1))
		if not h.is_empty() and absf((h["normal"] as Vector3).y) < 0.35:
			_n += 1
			var hp: Vector3 = h["position"]
			var hn: Vector3 = h["normal"]
			ss.create_timer(0.03 + pos.distance_to(hp) * 0.12, false).timeout.connect(func():
				var b := Basis(Vector3.UP.cross(hn).normalized(), hn, Vector3.ZERO)
				b.z = b.x.cross(b.y)
				_koy("duvar%d" % (randi() % 2), hp, b, 0.9 + 0.8 * guc, 100.0, 0.55))


## Leke: ad, yer, boy (m), baktığı yön
func yere(ad: String, p: Vector3, boy: float, yon: Vector3, ust: float, sure := 100.0) -> Decal:
	var z := _zemin(p, ust)
	var n: Vector3 = z["n"]
	var f := yon - n * yon.dot(n)
	if f.length() < 0.05:
		f = Vector3.FORWARD - n * Vector3.FORWARD.dot(n)
	f = f.normalized()
	return _koy(ad, z["p"], Basis(n.cross(-f).normalized(), n, -f), boy, sure)


func _koy(ad: String, p: Vector3, b: Basis, boy: float, sure: float, bas := 0.55) -> Decal:
	hazirla()
	var m: Decal = null
	while _leke.size() >= LEKE_EN and m == null:
		var e = _leke.pop_front()
		if is_instance_valid(e) and not e.is_queued_for_deletion():
			m = e
			var eski = m.get_meta("tw", null)
			if eski is Tween and eski.is_valid():
				eski.kill()
	if m == null:
		m = Decal.new()
		m.cull_mask = 1 | 2   # 2: köy zemini ve yapılar
		m.upper_fade = 0.3
		m.lower_fade = 0.3
		m.normal_fade = 0.65   # içinde duranın bacağı boyanmasın
		m.distance_fade_enabled = true
		m.distance_fade_begin = 70.0
		m.distance_fade_length = 20.0
		add_child(m)
	m.texture_albedo = _dok[ad][0]
	m.texture_normal = _dok[ad][1]
	m.texture_orm = _orm
	m.size = Vector3(boy, 0.5, boy)
	m.modulate = Color(0.72, 0.5, 0.34, 1)
	m.global_transform = Transform3D(b.orthonormalized(), p)
	_leke.append(m)
	# yayılır, sonra kurur (koyulaşır), sonunda silinir
	m.scale = Vector3(bas, 1.0, bas)
	var tw := m.create_tween()
	m.set_meta("tw", tw)
	tw.tween_property(m, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	if sure > 0.0:
		tw.tween_property(m, "modulate", Color(0.36, 0.24, 0.16, 1), sure * 0.6)
		tw.tween_interval(sure * 0.4)
		tw.tween_property(m, "modulate:a", 0.0, 3.0)
		tw.tween_callback(_sil.bind(m))
	return m


func _sil(m: Decal) -> void:
	_leke.erase(m)
	m.queue_free()


## Cesedin altında yavaşça büyüyen göl; ceset kalkınca söner
func gol(kim: Node3D, r: float) -> void:
	var m := yere("gol%d" % (randi() % 2), kim.global_position, r * 2.0, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU), kim.global_position.y + 0.6, 0.0)
	(m.get_meta("tw") as Tween).kill()
	m.scale = Vector3(0.15, 1, 0.15)
	var tw := m.create_tween()
	m.set_meta("tw", tw)
	tw.tween_property(m, "scale", Vector3.ONE, 7.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "modulate", Color(0.36, 0.24, 0.16, 1), 60.0)
	kim.tree_exiting.connect(func():
		if is_instance_valid(m) and m.is_inside_tree() and m.get_meta("tw") == tw:   # başka lekeye dönmediyse
			tw.kill()
			var t2 := m.create_tween()
			m.set_meta("tw", t2)
			t2.tween_interval(8.0)
			t2.tween_property(m, "modulate:a", 0.0, 3.0)
			t2.tween_callback(_sil.bind(m)))


## Ağır yaralı yürüdükçe ardında damla bırakır
func iz_birak(kim: Node3D, sn: float) -> void:
	for e in _izler:
		if is_same(e[0], kim):
			e[1] = maxf(e[1], sn)
			return
	if _izler.size() < 8:
		_izler.append([kim, sn, 0.5, kim.global_position])


static var _kesit: Mesh
static var _kesit_m: StandardMaterial3D
## Kopan yerin kesiti (et, yağ, kemik); yarıçap r, dışarı bakan eksen +Y
static func kesit(r: float) -> MeshInstance3D:
	if _kesit == null:
		var k: Node = (load(D + "kesit.glb") as PackedScene).instantiate()
		_kesit = (k.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		k.free()
		_kesit_m = StandardMaterial3D.new()
		_kesit_m.vertex_color_use_as_albedo = true
		_kesit_m.roughness = 0.22
		_kesit_m.metallic_specular = 0.6
		_kesit_m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var n := MeshInstance3D.new()
	n.mesh = _kesit
	n.material_override = _kesit_m
	n.scale = Vector3.ONE * r
	return n


## Kopan yerden kalp atışı gibi kesik kesik fışkırır, sonra damlar. yer: () -> [nokta, yön]
func fiskir(kim: Node3D, yer: Callable) -> void:
	var ko := [kim]
	for i in 5:
		get_tree().create_timer(0.02 + i * 0.42 + i * i * 0.02, false).timeout.connect(func():
			var k = ko[0]
			if is_instance_valid(k) and k.is_inside_tree():
				var q: Array = yer.call()
				if not q.is_empty():
					sicra(q[0], q[1], 1.0 - i * 0.11))
	iz_birak(kim, 25.0)


## Uzuvu (kemik ve altındakiler) kişinin o anki duruşundan ayırır: kendi teni ve kıyafetiyle gerçek parça. Duruş burada alınır, köşe
## hesabı arka plan çekirdeğinde yapılır (ana akışta 25-40 ms takıyordu), parça hazır olunca bir iki kare sonra savrulur
func kopar(m, kemik: String, uc: String, r: float, yon: Vector3) -> void:
	var sk: Skeleton3D = m.skel
	var kok := sk.find_bone(kemik)
	if kok < 0:
		return
	var alt := {kok: true}
	for b in range(sk.get_bone_count()):
		var p := b
		while p >= 0 and not alt.has(p):
			p = sk.get_bone_parent(p)
		if p >= 0:
			alt[b] = true
	var bas: Transform3D = sk.get_bone_global_pose(kok)
	var ucu: Vector3 = bas.origin
	if sk.find_bone(uc) >= 0:   # bilek / ayak bileği: eksen gerçek uzuv boyunca
		ucu = sk.get_bone_global_pose(sk.find_bone(uc)).origin
	var ek := (ucu - bas.origin).normalized() if ucu.distance_to(bas.origin) > 0.01 else Vector3.DOWN
	var cer := Transform3D(Basis(Quaternion(Vector3.UP, ek)) if ek.y > -0.999 else Basis(Vector3.RIGHT, PI), bas.origin)
	var ters := cer.affine_inverse()
	var isler := []
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null or not mi.is_visible_in_tree() or mi.mesh == null or mi.get_node_or_null(mi.skeleton) != sk or mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		var sn: Skin = mi.skin
		var X: Array[Transform3D] = []
		var ic := PackedByteArray()
		var var_mi := false
		for i in sn.get_bind_count():
			var b := sn.get_bind_bone(i)
			if b < 0:
				b = sk.find_bone(sn.get_bind_name(i))
			X.append(ters * sk.get_bone_global_pose(b) * sn.get_bind_pose(i) if b >= 0 else Transform3D.IDENTITY)
			ic.append(1 if alt.has(b) else 0)
			var_mi = var_mi or alt.has(b)
		if not var_mi:
			continue
		var ozel := {}
		for pr in mi.get_property_list():   # kişiye özel renk değerleri
			if String(pr["name"]).begins_with("instance_shader_parameters/"):
				ozel[pr["name"]] = mi.get(pr["name"])
		for s in mi.mesh.get_surface_count():
			isler.append({"a": MeshArr.oku(mi.mesh, s), "X": X, "ic": ic, "mat": mi.get_active_material(s), "ozel": ozel,
				"bic": mi.mesh.surface_get_format(s) & (0x1FF << Mesh.ARRAY_FORMAT_CUSTOM_BASE)})
	var yer: Transform3D = sk.global_transform * cer
	var id := WorkerThreadPool.add_task(func():
		for q in isler:
			q["A"] = _kes(q["a"], q["X"], q["ic"]))
	while not WorkerThreadPool.is_task_completed(id):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(id)
	var out := Node3D.new()
	for q in isler:
		if (q["A"] as Array).is_empty():
			continue
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q["A"], [], {}, q["bic"])
		var y := MeshInstance3D.new()
		y.mesh = am
		y.material_override = q["mat"]
		for k in q["ozel"]:
			y.set(k, q["ozel"][k])
		out.add_child(y)
	if out.get_child_count() == 0:
		out.free()
		return
	var ks := kesit(r)
	ks.rotation.x = PI   # kesik yüz gövdeye bakar
	out.add_child(ks)
	for y in out.get_children():
		y.visibility_range_end = 55.0
	firlat(out, yer, yon)


## Arka planda: yalnız kesilen kemiklere bağlı köşeler, duruşa göre yerleşmiş
static func _kes(a: Array, X: Array[Transform3D], ic: PackedByteArray) -> Array:
	if a.is_empty() or a[Mesh.ARRAY_BONES] == null or a[Mesh.ARRAY_NORMAL] == null:
		return []
	var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var B: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var k: int = B.size() / maxi(1, V.size())
	var tut := PackedByteArray()
	tut.resize(V.size())
	var say := 0
	for v in V.size():
		var w := 0.0
		for j in k:
			if ic[B[v * k + j]] == 1:
				w += W[v * k + j]
		if w > 0.5:
			tut[v] = 1
			say += 1
	if say < 12:
		return []
	var I: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(V.size()))
	var yeni := {}
	var J := PackedInt32Array()
	var sira := PackedInt32Array()
	for f in range(0, I.size(), 3):
		if tut[I[f]] + tut[I[f + 1]] + tut[I[f + 2]] < 3:
			continue
		for q in 3:
			var v := I[f + q]
			if not yeni.has(v):
				yeni[v] = sira.size()
				sira.append(v)
			J.append(yeni[v])
	if J.is_empty():
		return []
	var A := []
	A.resize(Mesh.ARRAY_MAX)
	var P2 := PackedVector3Array()
	var N2 := PackedVector3Array()
	for v in sira:
		var p := Vector3.ZERO
		var n := Vector3.ZERO
		for j in k:
			var w := W[v * k + j]
			if w > 0.0:
				var x := X[B[v * k + j]]
				p += x * V[v] * w
				n += x.basis * N[v] * w
		P2.append(p)
		N2.append(n.normalized())
	A[Mesh.ARRAY_VERTEX] = P2
	A[Mesh.ARRAY_NORMAL] = N2
	A[Mesh.ARRAY_INDEX] = J
	for kn in [Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
		if a[kn] == null or a[kn].is_empty():
			continue
		var g: int = a[kn].size() / V.size()
		var d2 = a[kn].duplicate()
		d2.resize(sira.size() * g)
		for v in sira.size():
			for q in g:
				d2[v * g + q] = a[kn][sira[v] * g + q]
		A[kn] = d2
	return A


## Kopan parça savrulur, döner, yere düşer, altında kan birikir; 90 sn sonra kalkar
func firlat(p: Node3D, yer0: Transform3D, yon: Vector3) -> void:
	_yerde.append(p)
	while _yerde.size() > 8:   # en eskisi kalkar
		var eski = _yerde.pop_front()
		if is_instance_valid(eski):
			eski.queue_free()
	add_child(p)
	p.global_transform = yer0
	var h := Vector3(yon.x, 0, yon.z).normalized() * randf_range(2.0, 3.2) + Vector3.UP * randf_range(3.0, 4.2)
	_parcalar.append([p, h, Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized(), randf_range(7.0, 12.0), 0.0])


var _parcalar: Array = []
var _yerde: Array = []
func _parca_isle(dt: float) -> void:
	for i in range(_parcalar.size() - 1, -1, -1):
		var e: Array = _parcalar[i]
		if not is_instance_valid(e[0]):
			_parcalar.remove_at(i)
			continue
		var n: Node3D = e[0]
		e[4] += dt
		e[1].y -= 14.0 * dt
		n.global_position += e[1] * dt
		n.global_rotate(e[2], e[3] * dt)
		var z := _zemin(n.global_position, n.global_position.y + 0.6)
		if (e[1].y < 0.0 and n.global_position.y <= (z["p"] as Vector3).y + 0.07) or e[4] > 6.0:
			_parcalar.remove_at(i)
			var nn: Vector3 = z["n"]
			var ek := n.global_basis.y - nn * n.global_basis.y.dot(nn)
			ek = ek.normalized() if ek.length() > 0.05 else Vector3.RIGHT
			n.global_basis = Basis(ek.cross(nn).normalized(), ek, ek.cross(nn).normalized().cross(ek)).orthonormalized()
			n.global_position = (z["p"] as Vector3) + nn * 0.045
			Sfx.play("hurt", n.global_position, 0.5, 0.3)
			yere("darbe%d" % (randi() % 2), n.global_position, 0.7, ek, n.global_position.y + 0.3)
			var g := yere("gol%d" % (randi() % 2), n.global_position - ek * 0.05, 0.8, ek, n.global_position.y + 0.3)
			g.scale = Vector3(0.2, 1, 0.2)
			var tw := n.create_tween()
			tw.tween_interval(90.0)
			tw.tween_callback(func(): _yerde.erase(n); n.queue_free())


func _process(dt: float) -> void:
	_sn += dt
	if _sn >= 1.0:
		_sn = 0.0
		_say += 1
		LazyFx.g("Yara").kan_tik(Game.player, _say)
	if not _parcalar.is_empty():
		_parca_isle(dt)
	for i in range(_canli.size() - 1, -1, -1):
		var c: Array = _canli[i]
		c[2] += dt
		var k := int(c[2] * 60.0)
		if k >= KARE or not is_instance_valid(c[0]):
			if is_instance_valid(c[0]):
				c[0].visible = false
				_bos.append(c[0])
			_canli.remove_at(i)
		elif c[0].mesh != c[1][k]:
			c[0].mesh = c[1][k]
	for i in range(_izler.size() - 1, -1, -1):
		var z: Array = _izler[i]
		z[1] -= dt
		z[2] -= dt
		if z[1] <= 0.0 or not is_instance_valid(z[0]) or not (z[0] as Node3D).is_inside_tree():
			_izler.remove_at(i)
		elif z[2] <= 0.0:
			z[2] = randf_range(0.3, 0.6)
			var q: Vector3 = (z[0] as Node3D).global_position
			if q.distance_to(z[3]) > 0.7 and _n < 24:
				_n += 1
				var s := q + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
				if s.y - (_zemin(s, s.y + 0.5)["p"] as Vector3).y < 1.5:
					yere("damla0", s, randf_range(0.35, 0.6), q - z[3], s.y + 0.5)
				z[3] = q
