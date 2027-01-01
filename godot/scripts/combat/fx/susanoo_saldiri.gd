extends RefCounted
## SUSANOO SİLAH SALDIRILARI (2026-12-22, kullanıcı: "her silahı için ayrı animasyon, kılıçla vurursa yeri yarma; düz vuruşlara ve sağ
## tuşlara animasyon ve efekt yap özel silaha göre").
## · Sol tık: silahın ailesinin AĞIR kombosu (oyunun ölçülmüş gövde mekaniği, WeaponBM) Susanoo'nun gerçek bedeninde oynar; her vuruşta
##   silahın GERÇEK ucunu izleyen kesik izi, silaha göre yer darbesi; kombonun son vuruşu silaha özel bitiriş (kılıç yer yarar...).
## · Sağ tık: silahın kendi tekniği (her biri ayrı: yarık + hilal dalga, dönen çift kesik, matkap saplama, Uchiha Gaeshi, ...).
## Efektlerin hepsi bu dosyada, sıfırdan (ortak efekt yok): anime tarzı katı renk bantları + koyu kontur, saydamlık yalnız kesme.
## Oyuncu ve düşman aynı yoldan (Susanoo.swipe / special).

const WeaponBM = preload("res://scripts/combat/weapon_bm.gd")

# ------------------------------------------------------------------ süreç düğümü (kare kare çalışan efektler)
class Surec extends Node:
	var fn: Callable
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		if not fn.call(dt, t):
			queue_free()


static func _kos(sn: Node, fn: Callable) -> Surec:
	var s := Surec.new()
	s.fn = fn
	sn.get_tree().current_scene.add_child(s)
	return s


# ------------------------------------------------------------------ malzeme
static var _sh: Shader
static func _mat(glow := 1.0) -> ShaderMaterial:
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform float cut = 1.0;
uniform float tail = 0.0;
uniform float dis = 0.0;
uniform float glow = 1.0;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((cut) - (UV.x))); hd_k *= (hd_ken((UV.x) - (tail))); }
	float n = fract(sin(dot(floor(UV * vec2(19.0, 4.0)), vec2(12.9898, 78.233))) * 43758.5453);
	{ hd_k *= (hd_ken((n) - (dis))); }
	ALBEDO = COLOR.rgb * glow;
	if (hd_k < 0.5) { discard; }
}
""")
	var m := ShaderMaterial.new()
	m.shader = _sh
	m.set_shader_parameter("glow", glow)
	return m


static func _mi(sn: Node, glow := 1.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.material_override = _mat(glow)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sn.get_tree().current_scene.add_child(mi)
	return mi


static func _renk(sn: Node) -> Array:
	var c: Color = sn.color()
	return [c.darkened(0.72), c, c.lerp(Color.WHITE, 0.5), Color(1, 1, 1)]


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, u0: float, u1: float, v0: float, v1: float) -> void:
	st.set_color(col)
	for q in [[a, u0, v0], [b, u0, v1], [c, u1, v1], [a, u0, v0], [c, u1, v1], [d, u1, v0]]:
		st.set_uv(Vector2(q[1], q[2]))
		st.add_vertex(q[0])


## Şerit: A[i] iç kenar, B[i] dış kenar, U[i] boy oranı; bantlar [[v0, v1, renk]] (v > 1 dışa taşar: kontur)
static func _serit(st: SurfaceTool, A: Array, B: Array, U: Array, bands: Array) -> void:
	for bd in bands:
		for i in A.size() - 1:
			var p0: Vector3 = A[i].lerp(B[i], bd[0])
			var p1: Vector3 = A[i].lerp(B[i], bd[1])
			var q0: Vector3 = A[i + 1].lerp(B[i + 1], bd[0])
			var q1: Vector3 = A[i + 1].lerp(B[i + 1], bd[1])
			_quad(st, p0, p1, q1, q0, bd[2], U[i], U[i + 1], bd[0], bd[1])


static func _yer(p: Vector3) -> float:
	return Game.jutsu_floor_at(p).y


static func _sars(a: float) -> void:
	if Game.world:
		Game.world.env.add_shake(a)


# ------------------------------------------------------------------ silahın gerçek ağzı (iz bunu izler)
static func _agiz(sn: Node, sol := false) -> Array:
	var bw: Array = sn.body.weapons
	for w in bw:
		if sol != (String(w.get("side", "Right")) == "Left"):
			continue
		var n = w.get("node")
		if n is MeshInstance3D and n.mesh != null and is_instance_valid(n):
			var bb: AABB = n.mesh.get_aabb()
			if bb.size.z >= maxf(bb.size.x, bb.size.y) * 0.6:
				return [n, Vector3(0, 0, bb.position.z + bb.size.z * 0.38), Vector3(0, bb.position.y + bb.size.y * 0.5, bb.end.z)]
			var r := maxf(bb.size.x, bb.size.y) * 0.5   # disk (Fūma): merkezden kenara
			return [n, Vector3.ZERO, Vector3(r, 0, 0)]
	return []


static func _uc(sn: Node, sol := false) -> Array:
	var a := _agiz(sn, sol)
	if a.is_empty():
		var s := "Left" if sol else "Right"
		var hb: Vector3 = sn.bone_at(s + "Hand")
		var la: Vector3 = sn.bone_at(s + "LowerArm")
		return [hb, hb + (hb - la).normalized() * sn.h() * 0.12]
	var n: Node3D = a[0]
	return [n.to_global(a[1]), n.to_global(a[2])]


# ================================================================== EFEKTLER (hepsi bu dosyada)
## Kesik izi: silahın ağzını kare kare izleyen hilal. İç kenar uca doğru incelir, uç beyaz, dışta koyu kontur.
static func iz(sn: Node, t0: float, dur: float, sol := false, genis := 1.0, omur := 0.2) -> void:
	var R := _renk(sn)
	var mi := _mi(sn, 1.15)
	var S := {"o": []}
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(sn) or not is_instance_valid(mi):
			if is_instance_valid(mi):
				mi.queue_free()
			return false
		var o: Array = S["o"]
		if t >= t0 and t <= t0 + dur:
			var u := _uc(sn, sol)
			o.append([t, u[0], u[1]])
		while o.size() > 0 and t - float(o[0][0]) > omur:
			o.pop_front()
		if o.size() < 2:
			mi.mesh = null
			return t < t0 + dur + omur
		var A := []
		var B := []
		var U := []
		for k in o.size():
			var e: float = clampf((t - float(o[k][0])) / omur, 0.0, 1.0)
			var b: Vector3 = o[k][2]
			var a: Vector3 = o[k][1]
			A.append(a.lerp(b, lerpf(1.0 - 0.62 * genis, 0.9, e)))
			B.append(b)
			U.append(1.0 - e)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_serit(st, A, B, U, [[0.0, 0.55, R[1]], [0.55, 0.84, R[2]], [0.84, 1.0, R[3]], [1.0, 1.06, R[0]]])
		mi.mesh = st.commit()
		return true)


## Yer yarığı: from'dan dir yönünde L boyu, çentikli kara yarık + içinde chakra ışığı + iki yanda kalkık toprak levhalar. Büyüyerek açılır.
static func yarik(sn: Node, from: Vector3, dir: Vector3, L: float, W: float, buyu := 0.4, kalis := 20.0) -> void:
	dir.y = 0
	dir = dir.normalized()
	var yan := Vector3(-dir.z, 0, dir.x)
	var R := _renk(sn)
	var n := clampi(int(L / maxf(0.6, W * 0.8)), 6, 40)
	var C := []
	var Wd := []
	var rng := RandomNumberGenerator.new()
	rng.seed = int(from.x * 13.0 + from.z * 7.0)
	for i in n + 1:
		var f := float(i) / n
		var q := from + dir * L * f + yan * rng.randf_range(-0.22, 0.22) * W * (0.0 if i == 0 else 1.0)
		q.y = _yer(q) + 0.04
		C.append(q)
		Wd.append(W * (0.25 + 0.75 * sin(PI * minf(1.0, f * 1.15)) ) * rng.randf_range(0.75, 1.15))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ta := Color(0.29, 0.22, 0.16)
	var tb := Color(0.16, 0.12, 0.09)
	for s: float in [-1.0, 1.0]:
		var A := []
		var B := []
		var Am := []
		var U := []
		for i in C.size():
			A.append(C[i])
			B.append(C[i] + yan * s * Wd[i] * 0.5)
			Am.append(C[i] + yan * s * Wd[i] * 0.5 + Vector3.UP * 0.02)
			U.append(float(i) / n)
		_serit(st, A, B, U, [[0.0, 0.3, R[3]], [0.3, 0.55, R[1]], [0.55, 1.0, Color(0.04, 0.03, 0.05)], [1.0, 1.12, R[0]]])
		for i in C.size() - 1:   # kalkık toprak levhaları: yarığın kenarından dışa yatık
			if rng.randf() < 0.25:
				continue
			var e0: Vector3 = C[i] + yan * s * Wd[i] * 0.56
			var e1: Vector3 = C[i + 1] + yan * s * Wd[i + 1] * 0.56
			var hgt := W * rng.randf_range(0.22, 0.5)
			var out := yan * s * hgt * 0.55
			var tip := e0.lerp(e1, rng.randf_range(0.3, 0.7)) + Vector3.UP * hgt + out   # kırık toprak dişi: sivri, dışa yatık
			var u0 := float(i) / n
			var u1 := float(i + 1) / n
			var back := yan * s * W * 0.3 - Vector3.UP * 0.05
			_quad(st, e0, tip, tip, e1, ta, u0, u1, 0.0, 1.0)
			_quad(st, e0 + back, tip, tip, e0, tb, u0, u1, 0.0, 1.0)
			_quad(st, e1, tip, tip, e1 + back, tb, u0, u1, 0.0, 1.0)
	var mi := _mi(sn, 1.0)
	mi.mesh = st.commit()
	var m: ShaderMaterial = mi.material_override
	m.set_shader_parameter("cut", 0.0)
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		m.set_shader_parameter("cut", clampf(t / maxf(0.01, buyu), 0.0, 1.0) * 1.001)
		if t > kalis:
			m.set_shader_parameter("dis", (t - kalis) / 1.5)
		if t > kalis + 1.5:
			mi.queue_free()
			return false
		return true)


## Şok halkası: yerde genişleyen halka (önde beyaz, ortada renk, arkada koyu) + üstünde fırlayan toprak dişleri
static func sok(sn: Node, pos: Vector3, R0: float, dur := 0.45, toprak := true) -> void:
	var R := _renk(sn)
	var mi := _mi(sn, 1.1)
	var y := _yer(pos) + 0.08
	var c := Vector3(pos.x, y, pos.z)
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		var k := t / dur
		if k >= 1.0:
			mi.queue_free()
			return false
		var r := R0 * (0.15 + 0.85 * (1.0 - pow(1.0 - k, 3.0)))
		var w := R0 * 0.16 * (1.0 - k * 0.8)
		var seg := 40
		var A := []
		var B := []
		var U := []
		for i in seg + 1:
			var a := TAU * i / seg
			var d := Vector3(sin(a), 0, cos(a))
			A.append(c + d * maxf(0.0, r - w))
			B.append(c + d * r)
			U.append(float(i) / seg)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_serit(st, A, B, U, [[-0.08, 0.0, R[0]], [0.0, 0.6, R[1]], [0.6, 0.86, R[2]], [0.86, 1.0, R[3]]])
		if toprak:   # toprak dişleri: halkanın önünde kalkıp düşen üçgen levhalar
			var hh := R0 * 0.14 * sin(PI * minf(1.0, k * 1.3))
			for i in seg / 2:
				var a := TAU * (i + 0.5) / (seg / 2.0)
				var d := Vector3(sin(a), 0, cos(a))
				var t2 := Vector3(d.z, 0, -d.x) * R0 * 0.05
				var b := c + d * r
				var tip := b + Vector3.UP * hh * (0.6 + 0.4 * sin(i * 2.7)) + d * hh * 0.4
				_quad(st, b - t2, tip, tip, b + t2, Color(0.36, 0.29, 0.22), 0.5, 0.5, 0.0, 1.0)
		mi.mesh = st.commit()
		(mi.material_override as ShaderMaterial).set_shader_parameter("dis", maxf(0.0, (k - 0.7) / 0.3))
		return true)


## Taş parçaları: yerden fırlayan köşeli parçalar (iki tonlu), yerçekimiyle düşüp gömülür
static var _tas_mesh: ArrayMesh
static func tas(sn: Node, pos: Vector3, n: int, hiz: float, boy: float) -> void:
	if _tas_mesh == null:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var v := [Vector3(0, 1, 0), Vector3(0.9, 0.1, 0.3), Vector3(-0.2, 0.2, 1), Vector3(-0.9, 0, -0.2), Vector3(0.2, 0.1, -0.95), Vector3(0.1, -0.8, 0.1)]
		var f := [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
		for tri in f:
			var nrm: Vector3 = (v[tri[1]] - v[tri[0]]).cross(v[tri[2]] - v[tri[0]]).normalized()
			st.set_color(Color(0.42, 0.35, 0.27) if nrm.y > 0.2 else Color(0.25, 0.2, 0.15))
			for k in tri:
				st.set_uv(Vector2(0.5, 0.5))
				st.add_vertex(v[k])
		_tas_mesh = st.commit()
	var y := _yer(pos)
	var P := []
	for i in n:
		var mi := MeshInstance3D.new()
		mi.mesh = _tas_mesh
		mi.material_override = _mat(1.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sn.get_tree().current_scene.add_child(mi)
		var a := randf() * TAU
		var d := Vector3(sin(a), 0, cos(a))
		mi.global_position = Vector3(pos.x, y, pos.z) + d * randf() * boy * 2.0
		mi.scale = Vector3.ONE * boy * randf_range(0.35, 1.0)
		P.append([mi, d * hiz * randf_range(0.3, 1.0) + Vector3.UP * hiz * randf_range(0.7, 1.4), Vector3(randf(), randf(), randf()).normalized(), randf_range(4, 12)])
	_kos(sn, func(dt: float, t: float) -> bool:
		var any := false
		for p in P:
			if not is_instance_valid(p[0]):
				continue
			var mi: MeshInstance3D = p[0]
			any = true
			if t > 6.0:
				mi.queue_free()
				continue
			var v: Vector3 = p[1]
			v.y -= 24.0 * dt
			var q := mi.global_position + v * dt
			var g := _yer(q)
			if q.y < g:
				q.y = g
				v = Vector3(v.x * 0.3, absf(v.y) * 0.15, v.z * 0.3)
			p[1] = v
			mi.global_position = q
			mi.rotate(p[2], p[3] * dt * v.length() * 0.08)
			if t > 4.5:
				mi.scale *= 0.94
		return any)


## Hız çizgileri: yöne paralel ince uzun beyaz / renkli kesik çizgiler, öne kayıp incelir
static func cizgi(sn: Node, pos: Vector3, dir: Vector3, n: int, L: float, yay: float) -> void:
	var R := _renk(sn)
	var mi := _mi(sn, 1.2)
	var yan := dir.cross(Vector3.UP).normalized()
	if yan.length() < 0.1:
		yan = Vector3.RIGHT
	var up := yan.cross(dir).normalized()
	var D := []
	for i in n:
		D.append([yan * randf_range(-1, 1) * yay + up * randf_range(-1, 1) * yay * 0.6, randf_range(0.5, 1.0), randf() * 0.15])
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		if t > 0.45:
			mi.queue_free()
			return false
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for d in D:
			var k: float = clampf((t - float(d[2])) / 0.3, 0.0, 1.0)
			if k <= 0.0 or k >= 1.0:
				continue
			var a: Vector3 = pos + d[0] + dir * L * (k * 0.8)
			var b: Vector3 = a + dir * L * float(d[1]) * (1.0 - k)
			var w: Vector3 = up * yay * 0.05 * (1.0 - k)
			_quad(st, a - w, a + w, b + w * 0.2, b - w * 0.2, R[3] if int(d[1] * 10.0) % 3 else R[2], 0.5, 0.5, 0.0, 1.0)
		mi.mesh = st.commit()
		return true)


## Hilal dalga: dikey duran yay biçimli chakra kesiği, yerde ilerler (kılıç yarmasının dalgası)
static func hilal(sn: Node, owner_f: Node3D, from: Vector3, dir: Vector3, dist: float, boy: float, dur: float, info: Dictionary) -> void:
	dir.y = 0
	dir = dir.normalized()
	var yan := Vector3(-dir.z, 0, dir.x)
	var R := _renk(sn)
	var mi := _mi(sn, 1.2)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var A := []
	var B := []
	var U := []
	for i in 21:   # yan yönde yay: ortası önde, uçları geride ve aşağıda
		var f := float(i) / 20.0 * 2.0 - 1.0
		var p := yan * f * boy * 0.5 + Vector3.UP * boy * (1.0 - f * f) * 0.5 - dir * boy * 0.25 * f * f
		A.append(p - dir * boy * 0.2 * (1.0 - absf(f)))
		B.append(p)
		U.append(float(i) / 20.0)
	_serit(st, A, B, U, [[0.0, 0.5, R[1]], [0.5, 0.82, R[2]], [0.82, 1.0, R[3]], [1.0, 1.08, R[0]]])
	mi.mesh = st.commit()
	var hit := []
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		var k := t / dur
		if k >= 1.0 or not is_instance_valid(owner_f):
			mi.queue_free()
			return false
		var q := from + dir * dist * k
		q.y = _yer(q)
		mi.global_transform = Transform3D(Basis.IDENTITY, q)
		(mi.material_override as ShaderMaterial).set_shader_parameter("dis", maxf(0.0, (k - 0.75) / 0.25))
		hit.append_array(Combat.hit_sphere(owner_f, q + Vector3.UP * boy * 0.3, boy * 0.45, info, hit))
		return true)


## Uçan silah / ok: mesh'i yolda uçurur, yol boyunca vurur (her hedefe bir kez); dön = gidip geri döner (Fūma)
static func ucur(sn: Node, owner_f: Node3D, mesh: Mesh, mat: Material, from: Vector3, dir: Vector3, dist: float, dur: float, r: float,
		info: Dictionary, don := false, cevir := 0.0, olcek := 1.0, son := Callable()) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sn.get_tree().current_scene.add_child(mi)
	var hit := []
	var bas := Basis.looking_at(dir, Vector3.UP) if absf(dir.y) < 0.98 else Basis.IDENTITY
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		var k := t / dur
		if k >= 1.0 or not is_instance_valid(owner_f):
			mi.queue_free()
			if son.is_valid():
				son.call(from + dir * (0.0 if don else dist))
			return false
		var f := sin(PI * k) if don else k
		var q := from + dir * dist * f
		if don and k > 0.5:   # dönüşte sahibinin eline
			q = q.lerp(sn.bone_at("RightHand"), (k - 0.5) * 2.0 * (k - 0.5) * 2.0)
			if k > 0.55 and hit.size() > 0 and hit[0] != null:
				hit.clear()   # dönüş yolunda yeniden vurabilir
				hit.append(null)
		var b := bas
		if cevir != 0.0:
			b = Basis(Vector3.UP, t * cevir) * Basis(Vector3.RIGHT, PI * 0.5)
		mi.global_transform = Transform3D(b.scaled(Vector3.ONE * olcek), q)
		hit.append_array(Combat.hit_sphere(owner_f, q, r, info, hit))
		return true)


static var _ok_mesh := {}
## Susanoo oku: uzun şaft + alev dili uç + kuyrukta üç yaprak; bantlı (renk / açık / beyaz çekirdek)
static func ok_mesh(sn: Node, L: float) -> ArrayMesh:
	var R := _renk(sn)
	var key := "%s_%.1f" % [R[1].to_html(), L]
	if _ok_mesh.has(key):
		return _ok_mesh[key]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := L * 0.018
	for rot: float in [0.0, PI * 0.5]:   # iki dik levha: şaft + uç + tüy
		var x := Vector3(cos(rot), sin(rot), 0)
		_quad(st, x * -w + Vector3(0, 0, L * 0.1), x * w + Vector3(0, 0, L * 0.1), x * w + Vector3(0, 0, -L * 0.75), x * -w + Vector3(0, 0, -L * 0.75), R[2], 0.5, 0.5, 0, 1)
		_quad(st, x * -w * 0.35 + Vector3(0, 0, L * 0.1), x * w * 0.35 + Vector3(0, 0, L * 0.1), x * w * 0.35 + Vector3(0, 0, -L * 0.75), x * -w * 0.35 + Vector3(0, 0, -L * 0.75), R[3], 0.5, 0.5, 0, 1)
		# uç: alev dili biçimli geniş baş (ön -Z)
		var hp := [Vector3(0, 0, -L * 0.7), x * w * 5.0 + Vector3(0, 0, -L * 0.82), x * w * 1.5 + Vector3(0, 0, -L * 1.05), Vector3(0, 0, -L * 1.2)]
		for s: float in [-1.0, 1.0]:
			var a: Vector3 = hp[0]
			var b: Vector3 = Vector3(hp[1].x * s, hp[1].y * s, hp[1].z)
			var c: Vector3 = Vector3(hp[2].x * s, hp[2].y * s, hp[2].z)
			var d: Vector3 = hp[3]
			_quad(st, a, b, c, d, R[1], 0.5, 0.5, 0, 1)
			_quad(st, a.lerp(d, 0.2), b * 0.55 + a.lerp(d, 0.2) * 0.45, c * 0.55 + d * 0.45, d, R[3], 0.5, 0.5, 0, 1)
			# kuyruk tüyü
			var f0 := Vector3(0, 0, L * 0.05)
			_quad(st, f0, f0 + x * s * w * 4.0 + Vector3(0, 0, L * 0.12), f0 + x * s * w * 3.0 + Vector3(0, 0, L * 0.02), f0 + Vector3(0, 0, -L * 0.1), R[1], 0.5, 0.5, 0, 1)
	var m := st.commit()
	_ok_mesh[key] = m
	return m


# ================================================================== SALDIRILAR
## Silahın oyun modelinin ailesi: Susanoo'nun silahı oyundaki karşılığının ağır komboyu oynar
static func _adimlar(sn: Node, wp: String) -> Array:
	var wm: Array = Susanoo.W_MODEL.get(wp, ["", ""])
	if wm[0] == "" or sn.body == null or sn.body.overlay == null:
		return []
	var fam: String = WeaponBM.family(wm[0])
	if fam == "":
		fam = "ken" if wp == "fuma" else ""
	if fam == "":
		return []
	return WeaponBM.combo(fam, "orta", wm[0])   # dev beden: dik duruşlu orta kombo (ağır duruşun çöküşü belden gömülü bedeni yere yatırıyordu)


static func _bilgi(sn: Node, carp: float, ek := {}) -> Dictionary:
	var d := {"dmg": [0.0, 16.0, 16.0, 20.0, 26.0, 32.0][sn.tier] * sn.tier * carp * LazyFx.g("Stats").melee_mult(Game.profile), "knock": 12.0 + sn.tier * 4.0, "launch": 4.0, "kind": "heavy"}
	d.merge(ek, true)
	return d


static func _zaman(sn: Node, t: float, fn: Callable) -> void:
	sn.get_tree().create_timer(maxf(0.0, t)).timeout.connect(func():
		if is_instance_valid(sn):
			fn.call())


## Adımı Susanoo bedeninde oynat; [süre, vuruş anı] döner
static func _oyna(sn: Node, st: Dictionary, hiz: float) -> Array:
	var spd: float = hiz / (1.0 + sn.tier * 0.06)
	sn.body.overlay.play_keys(st, spd)
	var L := float(st.get("len", 0.7)) / spd
	sn.act_t = maxf(sn.act_t, L)
	sn.swing_t = -1.0
	return [L, L * float(st.get("hit", 0.5))]


# ---------------------------------------------------------------- sol tık
static func sol(sn: Node, owner_f: Node3D, dir: Vector3) -> void:
	var wp := String(sn.cfg.get("weapon", "kilic"))
	var H: float = Susanoo.TIER_HEIGHT[sn.tier]
	dir.y = 0
	dir = dir.normalized()
	var now := Time.get_ticks_msec()
	if now - int(sn.get_meta("sl_t", 0)) > 1600:
		sn.set_meta("sl_i", 0)
	var i := int(sn.get_meta("sl_i", 0))
	sn.set_meta("sl_t", now)
	sn.set_meta("sl_i", i + 1)
	var steps := _adimlar(sn, wp) if sn.tier >= 3 else []
	var gp := owner_f.global_position
	if steps.is_empty():
		_sol_ozel(sn, owner_f, dir, wp, i)
		return
	var n := steps.size()
	var son := i % n == n - 1
	var tm := _oyna(sn, steps[i % n], 1.0)
	var L: float = tm[0]
	var ht: float = tm[1]
	iz(sn, ht - L * 0.22, L * 0.34, false, 1.0 if wp != "kubikiri" else 1.3)
	if wp in ["cift_kilic", "pence"]:
		iz(sn, ht - L * 0.22, L * 0.34, true)
	var reach := maxf(3.0, H * (1.05 if wp in ["mizrak", "kusanagi", "tirpan", "asa"] else 0.85))
	var aci := 22.0 if wp in ["mizrak", "kusanagi"] else (85.0 if wp in ["tirpan", "kubikiri", "fuma"] else 65.0)
	var carp := 1.6 if son else 1.0
	_zaman(sn, ht, func():
		if not is_instance_valid(owner_f):
			return
		var gq := owner_f.global_position
		var info := _bilgi(sn, carp, {"dir": dir})
		if wp == "tirpan":
			info["knock"] = -8.0   # orak içeri çeker
		if wp == "gunbai":
			info["knock"] = 30.0
		Combat.hit_zone(owner_f, gq, dir, reach, aci, H * 1.1, info)
		var tip: Vector3 = _uc(sn)[1]
		var yerde := tip.y - _yer(tip) < H * 0.25
		match wp:
			"cekic", "kanabo", "kubikiri":
				var q := gq + dir * reach * 0.6
				sok(sn, q, H * (0.35 if not son else 0.6))
				tas(sn, q, 6 if not son else 14, 6.0 + H * 0.3, H * 0.025)
				if son:
					for k in 5:
						yarik(sn, q, dir.rotated(Vector3.UP, TAU * k / 5.0 + 0.3), H * 0.45, H * 0.07, 0.25)
				_sars(0.25 + (0.4 if son else 0.0))
			"mizrak", "kusanagi":
				cizgi(sn, gq + Vector3.UP * H * 0.45, dir, 10 if son else 6, reach, H * 0.08)
				if son:
					yarik(sn, gq + dir * H * 0.25, dir, reach, H * 0.05, 0.2)
			"gunbai":
				cizgi(sn, gq + Vector3.UP * H * 0.35, dir, 14, reach * 1.2, H * 0.25)
			"asa":
				sok(sn, gq + dir * reach * 0.7, H * (0.3 if not son else 0.55), 0.4, false)
			_:
				if son or yerde:   # kılıç / orak / pençe: son vuruşta önde yarık
					yarik(sn, gq + dir * H * 0.2, dir, reach * (1.1 if son else 0.6), H * (0.09 if son else 0.05), 0.25)
					if son:
						tas(sn, gq + dir * reach * 0.6, 8, 5.0 + H * 0.25, H * 0.02)
						_sars(0.35)
		Sfx.play("boom" if son else "whoosh", gq + dir * reach * 0.5, 0.6, 0.7 if son else 0.9))
	Sfx.play("whoosh", gp + Vector3.UP * H * 0.4, 0.5, 0.75)


## Silahsız / ilk iki kademe / yay / kalkan: kendi hareketleri
static func _sol_ozel(sn: Node, owner_f: Node3D, dir: Vector3, wp: String, i: int) -> void:
	var H: float = Susanoo.TIER_HEIGHT[sn.tier]
	var gp := owner_f.global_position
	if sn.tier >= 3 and wp == "yay":   # hızlı ok: sol kol öne, sağ el kirişten çekip bırakır
		var f := dir
		sn.pose({"arms": Susanoo.arm(false, f) + Susanoo.arm(true, (f.cross(Vector3.UP) * -0.4 - f * 0.2 + Vector3.UP * 0.05).normalized(), -f)}, 0.45)
		_zaman(sn, 0.22, func():
			if not is_instance_valid(owner_f):
				return
			var from: Vector3 = sn.bone_at("LeftHand") + dir * H * 0.05
			ucur(sn, owner_f, ok_mesh(sn, H * 0.4), _mat(1.2), from, dir, 30.0 + H * 1.5, 0.35, 1.0 + H * 0.04, _bilgi(sn, 0.9, {"dir": dir}))
			cizgi(sn, from, dir, 6, H * 0.6, H * 0.03)
			Sfx.play("whoosh", from, 0.5, 1.1))
		return
	if sn.tier >= 3 and wp == "kalkan":   # kalkan darbesi: önündekini iter
		sn.body.play("block", 0.05, 1.3, true)
		_zaman(sn, 0.2, func():
			if not is_instance_valid(owner_f):
				return
			Combat.hit_zone(owner_f, gp, dir, H * 0.7, 70.0, H * 1.1, _bilgi(sn, 0.8, {"dir": dir, "knock": 26.0}))
			sok(sn, gp + dir * H * 0.4, H * 0.3, 0.35, false)
			_sars(0.2))
		return
	# yumruk / pençe (iskelet, kaburga, silahsız): kol savrulur, el yere yakınsa toprak
	sn.body.play(["slash_a", "slash_b", "hook"][i % 3] if sn.tier >= 3 else "hook", 0.05, 1.3, true)
	sn.swing_t = 0.0
	iz(sn, 0.08, 0.3, false, 0.6)
	var reach := maxf(3.0, H * 0.75)
	_zaman(sn, 0.3 if sn.tier >= 3 else 0.18, func():
		if not is_instance_valid(owner_f):
			return
		var gq := owner_f.global_position
		Combat.hit_zone(owner_f, gq, dir, reach, 75.0, H * 1.1, _bilgi(sn, 1.0, {"dir": dir}))
		var q := gq + dir * reach * 0.6
		sok(sn, q, maxf(2.0, H * 0.3), 0.35)
		tas(sn, q, 5, 5.0 + H * 0.3, maxf(0.15, H * 0.02))
		_sars(0.2 + sn.tier * 0.08)
		Sfx.play("whoosh", q, 0.6, 0.8))


# ---------------------------------------------------------------- sağ tık: silahın kendi tekniği
static func sag(sn: Node, owner_f: Node3D, dir: Vector3) -> void:
	var wp := String(sn.cfg.get("weapon", "kilic"))
	var H: float = Susanoo.TIER_HEIGHT[sn.tier]
	dir.y = 0
	dir = dir.normalized()
	var gp := owner_f.global_position
	var steps := _adimlar(sn, wp)
	var bitir: Dictionary = steps[steps.size() - 1] if steps.size() > 0 else {}
	var T: int = sn.tier
	match wp:
		"kilic":   # Daichi Wari: büyük yukarıdan yarma, yer boydan boya yarılır, yarık boyunca hilal dalga koşar
			var tm := _oyna(sn, bitir, 0.75)
			iz(sn, tm[1] - tm[0] * 0.3, tm[0] * 0.4, false, 1.2, 0.3)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var L := 24.0 + H * 1.3
				var info := _bilgi(sn, 2.2, {"dir": dir, "knock": 18.0, "launch": 8.0})
				yarik(sn, gq + dir * H * 0.15, dir, L, H * 0.14, 0.45, 25.0)
				hilal(sn, owner_f, gq + dir * H * 0.2, dir, L, H * 0.55, 0.5, info)
				for k in 6:
					_zaman(sn, k * 0.07, func():
						tas(sn, gq + dir * (H * 0.3 + L * k / 6.0), 5, 6.0 + H * 0.25, H * 0.025))
				_sars(0.9)
				Sfx.play("boom", gq + dir * L * 0.3, 0.9, 0.55))
		"cift_kilic":   # Sōtō Kaiten: iki kılıçla iki tam tur, çevresindeki her şeyi biçer
			for k in 2:
				_zaman(sn, k * 0.42, func():
					if steps.size() > 1:
						_oyna(sn, steps[1 + k % (steps.size() - 1)], 1.3)
					iz(sn, 0.0, 0.35, false, 1.0, 0.25)
					iz(sn, 0.0, 0.35, true, 1.0, 0.25)
					_zaman(sn, 0.2, func():
						if not is_instance_valid(owner_f):
							return
						var gq := owner_f.global_position
						Combat.hit_zone(owner_f, gq, dir, H * 1.1, 180.0, H * 1.1, _bilgi(sn, 1.2, {"dir": dir, "knock": 14.0}))
						sok(sn, gq, H * 1.0, 0.35, false)
						_sars(0.3)
						Sfx.play("whoosh", gq, 0.7, 0.8)))
		"mizrak":   # Rasen Tsuki: matkap saplama — önde dönen sarmal, yerde ince oluk, uzun delici hat
			var tm := _oyna(sn, steps[0] if steps.size() > 0 else bitir, 0.9)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var L := 16.0 + H * 1.2
				_sarmal(sn, gq + Vector3.UP * H * 0.42 + dir * H * 0.5, dir, L, H * 0.09)
				cizgi(sn, gq + Vector3.UP * H * 0.42, dir, 14, L, H * 0.12)
				yarik(sn, gq + dir * H * 0.3, dir, L, H * 0.04, 0.2)
				Combat.hit_zone(owner_f, gq, dir, L + H * 0.5, 12.0, H * 1.1, _bilgi(sn, 2.4, {"dir": dir, "knock": 22.0, "launch": 6.0}))
				_sars(0.5)
				Sfx.play("boom", gq + dir * L * 0.4, 0.8, 0.8))
		"gunbai":   # Uchiha Gaeshi: yelpazeyle karşıla (kalkan), sonra önündekileri rüzgârla savur
			sn.body.play("block", 0.05, 1.0, true)
			sn.act_t = maxf(sn.act_t, 0.9)
			Buffs.add("susanoo_shield", 2.2, {"armor": 0.1})
			_zaman(sn, 0.5, func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				if steps.size() > 0:
					_oyna(sn, bitir, 1.4)
				iz(sn, 0.0, 0.25, false, 1.4, 0.25)
				cizgi(sn, gq + Vector3.UP * H * 0.3, dir, 24, 18.0 + H, H * 0.45)
				for k in 5:
					var d2 := dir.rotated(Vector3.UP, deg_to_rad(-40.0 + k * 20.0))
					sok(sn, gq + d2 * H * 0.6, H * 0.25, 0.4)
				Combat.hit_zone(owner_f, gq, dir, 16.0 + H, 50.0, H * 1.1, _bilgi(sn, 1.0, {"dir": dir, "knock": 34.0, "launch": 5.0}))
				_sars(0.4)
				Sfx.play("boom", gq, 0.8, 0.9))
		"tirpan":   # Ōgama Gari: tam tur biçme, herkesi içeri çeker, yerde daire kesik
			var tm := _oyna(sn, bitir, 0.85)
			iz(sn, tm[1] - tm[0] * 0.3, tm[0] * 0.5, false, 1.2, 0.35)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var R := 12.0 + H * 0.9
				Combat.hit_zone(owner_f, gq, dir, R, 180.0, H * 1.1, _bilgi(sn, 1.5, {"dir": dir, "knock": -12.0}))
				for k in 8:
					var a := TAU * k / 8.0
					var d2 := Vector3(sin(a), 0, cos(a))
					yarik(sn, gq + d2 * R * 0.85, d2.cross(Vector3.UP), R * 0.7, H * 0.04, 0.3)
				sok(sn, gq, R, 0.4, false)
				_sars(0.5)
				Sfx.play("whoosh", gq, 0.9, 0.6))
		"cekic":   # Chi Wari: tepeden ezme — krater, yıldız biçimli yarıklar, büyük şok, taş yağmuru
			var tm := _oyna(sn, bitir, 0.7)
			iz(sn, tm[1] - tm[0] * 0.3, tm[0] * 0.35, false, 1.0, 0.25)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var q := gq + dir * H * 0.55
				Combat.hit_sphere(owner_f, q, 6.0 + H * 0.6, _bilgi(sn, 2.6, {"dir": dir, "knock": 14.0, "launch": 10.0, "hitstop": 0.12}))
				for k in 7:
					yarik(sn, q, dir.rotated(Vector3.UP, TAU * k / 7.0), H * 0.7, H * 0.1, 0.3, 25.0)
				sok(sn, q, H * 1.0, 0.55)
				tas(sn, q, 22, 8.0 + H * 0.35, H * 0.03)
				_sars(1.0)
				Sfx.play("boom", q, 1.0, 0.5))
		"kanabo":   # Sanren Tsuchi: üç adım ileri, üç ezme; her biri öne daha uzağa iner
			for k in 3:
				_zaman(sn, k * 0.5, func():
					var tm: Array = _oyna(sn, steps[k % steps.size()], 1.1) if steps.size() > 0 else [0.5, 0.3]
					iz(sn, tm[1] - 0.2, 0.3, false, 1.0, 0.2)
					_zaman(sn, tm[1], func():
						if not is_instance_valid(owner_f):
							return
						var gq := owner_f.global_position
						var q := gq + dir * H * (0.4 + 0.3 * k)
						Combat.hit_sphere(owner_f, q, 4.0 + H * 0.35, _bilgi(sn, 1.3, {"dir": dir, "knock": 10.0, "launch": 7.0}))
						sok(sn, q, H * 0.45)
						yarik(sn, q, dir, H * 0.5, H * 0.07, 0.2)
						tas(sn, q, 8, 6.0 + H * 0.3, H * 0.025)
						_sars(0.45)
						Sfx.play("boom", q, 0.7, 0.7)))
		"asa":   # Shakujō Hibiki: asayı yere vurur, halkalar çınlar, üç dalga dışa iter
			var tm := _oyna(sn, bitir, 0.9)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				for k in 3:
					_zaman(sn, k * 0.22, func():
						if not is_instance_valid(owner_f):
							return
						sok(sn, gq, H * (0.6 + 0.35 * k), 0.5, false)
						Combat.hit_sphere(owner_f, gq, H * (0.6 + 0.35 * k), _bilgi(sn, 0.7, {"knock": 24.0, "launch": 3.0}))
						Sfx.play("boom", gq, 0.5, 1.4 - k * 0.15))
				_sars(0.4))
		"fuma":   # Kaze Guruma: dev shuriken dönerek uçar, yolundakini biçer, geri döner
			var tm := _oyna(sn, bitir, 1.0)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var ag := _agiz(sn)
				if ag.is_empty():
					return
				var wn: MeshInstance3D = ag[0]
				var dist := 30.0 + H * 1.6
				var dur := 1.3
				sn.hide_weapons(dur)
				var sc: float = wn.global_transform.basis.get_scale().x
				ucur(sn, owner_f, wn.mesh, wn.material_override, sn.bone_at("RightHand"), dir, dist, dur, H * 0.25, _bilgi(sn, 1.8, {"dir": dir, "knock": 12.0}), true, 22.0, sc)
				yarik(sn, gq + dir * H * 0.3, dir, dist, H * 0.035, dur * 0.5, 15.0)
				Sfx.play("whoosh", gq, 0.9, 0.7))
		"kubikiri":   # Kubi Kiri: çok geniş yatay biçme, önündeki herkesi havaya atar
			var tm := _oyna(sn, bitir, 0.8)
			iz(sn, tm[1] - tm[0] * 0.3, tm[0] * 0.45, false, 1.5, 0.35)
			_zaman(sn, tm[1], func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				Combat.hit_zone(owner_f, gq, dir, 10.0 + H * 1.0, 85.0, H * 1.1, _bilgi(sn, 2.6, {"dir": dir, "knock": 20.0, "launch": 9.0, "hitstop": 0.1}))
				for k in 5:
					var d2 := dir.rotated(Vector3.UP, deg_to_rad(-60.0 + k * 30.0))
					yarik(sn, gq + d2 * H * 0.35, d2, H * 0.6, H * 0.05, 0.2)
				_sars(0.6)
				Sfx.play("boom", gq, 0.8, 0.65))
		"pence":   # Tsume Sanretsu: üç sıçrayan tırmık; her biri yerde dört paralel oluk açar
			for k in 3:
				_zaman(sn, k * 0.3, func():
					var tm: Array = _oyna(sn, steps[k % steps.size()], 1.5) if steps.size() > 0 else [0.4, 0.2]
					iz(sn, tm[1] - 0.15, 0.25, k % 2 == 1, 0.8, 0.2)
					_zaman(sn, tm[1], func():
						if not is_instance_valid(owner_f):
							return
						var gq := owner_f.global_position
						var yan := Vector3(-dir.z, 0, dir.x)
						var d2 := dir.rotated(Vector3.UP, 0.25 * (1 if k % 2 else -1))
						for c in 4:
							yarik(sn, gq + dir * H * 0.25 + yan * (c - 1.5) * H * 0.07, d2, H * 0.8, H * 0.025, 0.15)
						Combat.hit_zone(owner_f, gq, dir, 7.0 + H * 0.9, 55.0, H * 1.1, _bilgi(sn, 1.0, {"dir": dir, "knock": 6.0}))
						Sfx.play("whoosh", gq, 0.6, 1.2)))
		"kusanagi":   # Nobiru Kusanagi: kılıç bir anda uzayıp ileri saplanır, sonra geri toplanır
			var tm := _oyna(sn, steps[0] if steps.size() > 0 else bitir, 1.0)
			_zaman(sn, tm[1] - 0.05, func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var ag := _agiz(sn)
				var L := 46.0 + H * 2.0
				if not ag.is_empty():
					var wn: MeshInstance3D = ag[0]
					var s0 := wn.scale
					var boy: float = maxf(0.5, (ag[2] as Vector3).z) * wn.global_transform.basis.get_scale().z
					var tw := wn.create_tween()
					tw.tween_property(wn, "scale", Vector3(s0.x, s0.y, s0.z * L / boy), 0.1)
					tw.tween_interval(0.35)
					tw.tween_property(wn, "scale", s0, 0.2)
					sn.act_t = maxf(sn.act_t, 0.7)
				cizgi(sn, gq + Vector3.UP * H * 0.45, dir, 12, L, H * 0.05)
				Combat.hit_zone(owner_f, gq, dir, L, 7.0, H * 1.1, _bilgi(sn, 1.9, {"dir": dir, "knock": 8.0}))
				Sfx.play("whoosh", gq, 0.8, 1.3))
		"yay":   # Susanoo Ya: yay tam gerilir, dev ok yolundakini deler, düştüğü yerde patlar ve yarık açar
			var f := dir
			sn.pose({"arms": Susanoo.arm(false, f) + Susanoo.arm(true, (f.cross(Vector3.UP) * -0.5 - f * 0.4 + Vector3.UP * 0.1).normalized(), -f)}, 1.0)
			_zaman(sn, 0.6, func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var from: Vector3 = sn.bone_at("LeftHand")
				var dist := 40.0 + H * 2.0
				var info := _bilgi(sn, 2.8, {"dir": dir, "knock": 14.0, "launch": 5.0})
				ucur(sn, owner_f, ok_mesh(sn, H * 0.9), _mat(1.25), from, dir, dist, 0.4, 1.4 + H * 0.06, info, false, 0.0, 1.0, func(end: Vector3):
					if not is_instance_valid(sn):
						return
					sok(sn, end, H * 0.5)
					tas(sn, end, 12, 7.0 + H * 0.3, H * 0.025)
					yarik(sn, end - dir * H * 0.3, dir, H * 0.8, H * 0.08, 0.2)
					if is_instance_valid(owner_f):
						Combat.hit_sphere(owner_f, end, 4.0 + H * 0.3, info)
					_sars(0.5))
				cizgi(sn, from, dir, 16, H * 1.5, H * 0.06)
				Sfx.play("boom", from, 0.8, 1.0))
		"kalkan":   # Yata no Kagami: ayna her şeyi karşılar, çevresine itici dalga
			sn.body.play("block", 0.05, 0.9, true)
			sn.act_t = maxf(sn.act_t, 1.2)
			Buffs.add("susanoo_shield", 3.0, {"armor": 0.05})
			_zaman(sn, 0.25, func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				sok(sn, gq, H * 0.9, 0.6, false)
				Combat.hit_sphere(owner_f, gq, H * 0.9, _bilgi(sn, 0.6, {"knock": 22.0}))
				Sfx.play("boom", gq, 0.6, 1.2))
		_:   # silahsız: Susanoo yumruğu yere iner
			sn.body.play("slash_c", 0.05, 0.9, true)
			sn.swing_t = 0.0
			iz(sn, 0.1, 0.35, false, 0.7)
			_zaman(sn, 0.35, func():
				if not is_instance_valid(owner_f):
					return
				var gq := owner_f.global_position
				var q := gq + dir * H * 0.5
				Combat.hit_sphere(owner_f, q, 4.0 + H * 0.45, _bilgi(sn, 2.0, {"dir": dir, "launch": 8.0}))
				sok(sn, q, H * 0.6)
				for k in 4:
					yarik(sn, q, dir.rotated(Vector3.UP, TAU * k / 4.0 + 0.4), H * 0.4, H * 0.06, 0.25)
				tas(sn, q, 12, 6.0 + H * 0.3, H * 0.025)
				_sars(0.6)
				Sfx.play("boom", q, 0.8, 0.7))


## Matkap sarmalı (mızrak): saplama yönünde dönerek ilerleyen iki sarmal şerit
static func _sarmal(sn: Node, from: Vector3, dir: Vector3, L: float, r: float) -> void:
	var R := _renk(sn)
	var mi := _mi(sn, 1.2)
	var yan := dir.cross(Vector3.UP).normalized()
	var up := yan.cross(dir).normalized()
	_kos(sn, func(_dt: float, t: float) -> bool:
		if not is_instance_valid(mi):
			return false
		var k := t / 0.45
		if k >= 1.0:
			mi.queue_free()
			return false
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for s in 2:
			var A := []
			var B := []
			var U := []
			for i in 41:
				var f := float(i) / 40.0
				if f > k * 1.4:
					break
				var a := f * TAU * 5.0 + t * 30.0 + s * PI
				var rr := r * (1.0 - f * 0.7)
				var c := from + dir * L * f
				var o := (yan * cos(a) + up * sin(a)) * rr
				A.append(c + o * 0.55)
				B.append(c + o)
				U.append(f)
			if A.size() > 1:
				_serit(st, A, B, U, [[0.0, 0.5, R[1]], [0.5, 1.0, R[3]], [1.0, 1.15, R[0]]])
		mi.mesh = st.commit()
		(mi.material_override as ShaderMaterial).set_shader_parameter("dis", maxf(0.0, (k - 0.7) / 0.3))
		return true)
