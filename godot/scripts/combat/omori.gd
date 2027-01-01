extends RefCounted
## Omori (根性 yazılı bacak ağırlıkları; kanon: Rock Lee — refs/lee_weights). Bej levhalar incikte taşınır: takılıyken
## yavaşlatır, çıkarılınca beden birden hafifler. Levhalar yere düşünce küçük bir çukur açar ve orada kalır.
## Geri takmak için yanlarına dönülür; bir süre sonra yerdekiler kaybolur, o zaman yedekler takılabilir.
## Oyuncu: ninja aletleri satıcısından alınır, Tab > Envanter'den her kıyafetin üstüne takılır, [P] ile çıkarılır / takılır. Düşman: ağırlıklı tozluk giyen ninja sıkışınca aynı işlemi yapar.

const S = preload("res://scripts/combat/samehada_anim.gd")
static var KEYED:
	get: return LazyFx.g("KeyedCombos")   # gerekince: açılış derlemesini uzatmasın

const MESH_ARR := preload("res://scripts/core/mesh_arr.gd")
const WORN_SPEED := 0.75     # giyiliyken hız (Progress._weights_tick ile aynı)
const FREE_SPEED := 1.3      # çıkarılınca hız
const POSE_LEN := 0.8
const DROP_AT := 0.38
const DROP_LIFE := 90.0
const REACH := 5.0
const NPC_HP := 0.7          # düşman canı bu oranın altına inince çıkarır
const NPC_RANGE := 14.0

static var _c := {}
static var _drops := {}      # kişi kimliği -> [düğümler]

const CRATER_SH := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
instance uniform float fade_k = 1.0;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float a = atan(q.y, q.x);
	float r = length(q) + 0.07 * sin(a * 7.0) + 0.04 * sin(a * 17.0 + 1.3);
	float pit = 1.0 - hd_sm(0.58, 0.68, r);
	float rim = hd_sm(0.56, 0.68, r) * (1.0 - smoothstep(0.72, 0.9, r));
	float crack = hd_sm(0.93, 1.0, abs(sin(a * 5.0 + 0.6))) * smoothstep(0.5, 0.65, r) * (1.0 - smoothstep(0.8, 0.98, r));
	ALBEDO = mix(vec3(0.42, 0.35, 0.27), vec3(0.11, 0.09, 0.07), max(pit, crack));
	ALPHA = clamp(pit * 0.85 + rim * 0.45 + crack * 0.8, 0.0, 1.0) * fade_k;
	if (ALPHA < 0.01) discard;
}
"""


static func _is_player(who: Node3D) -> bool:
	return who is Player


## Oyuncu: ağırlık alınmış ve ayağa takılmış mı (yerde olsa da)
static func takili(pr: Dictionary) -> bool:
	return bool(pr.get("omori_takili", false)) and int((pr.get("inventory", {}) as Dictionary).get("omori", 0)) > 0


## Envanterden tak / çıkar: kıyafetten bağımsız
static func kusan(on: bool) -> void:
	var pl = Game.player
	Game.profile["omori_takili"] = on
	Game.profile["omori_off"] = false
	if is_instance_valid(pl):
		_clear_drops(pl)
		pl.rebuild_model()
	Sfx.play("cloth")


## Eski kayıt: ağırlık kıyafetin içindeydi. O kıyafete sahip olana ağırlık bir kez verilir; üstündeyse takılı gelir
static func eski_kayit(pr: Dictionary) -> void:
	if pr.get("omori_ayri", false):
		return
	pr["omori_ayri"] = true
	var G = LazyFx.g("Gear")
	for g in pr.get("gear", []):
		if g is Dictionary and bool(G.item(String(g.get("id", ""))).get("agirlik", false)):
			if not pr.get("inventory") is Dictionary:
				pr["inventory"] = {}
			pr["inventory"]["omori"] = 1
			var gs: Dictionary = G.equipped(pr, "set")
			pr["omori_takili"] = not gs.is_empty() and bool(G.item(String(gs["id"])).get("agirlik", false))
			return


## Kişi ağırlık kuşanıyor mu (çıkarmış olsa da)
static func has_set(who: Node3D) -> bool:
	if _is_player(who):
		return takili(Game.profile)
	var lk = who.get("look")
	if not (lk is Dictionary):
		return false
	return lk.get("leg_warmers") is Color or bool(LazyFx.g("Gear").item(str(lk.get("set_id", ""))).get("agirlik", false))   # elle modellenmiş Gōken: tozluk kıyafetin içinde


static func is_off(who: Node3D) -> bool:
	if _is_player(who):
		return bool(Game.profile.get("omori_off", false))
	return bool(who.get_meta("omori_off", false))


static func _set_off(who: Node3D, on: bool) -> void:
	if _is_player(who):
		Game.profile["omori_off"] = on
	else:
		who.set_meta("omori_off", on)


## İki adımlı eğilme: eller inciğe iner, levhalar çözülür, doğrulur
static func _pose() -> Dictionary:
	var arms = {"RightUpperArm": Vector3(-0.32, -0.8, 0.5), "RightLowerArm": Vector3(0.06, -0.86, 0.5),
		"LeftUpperArm": Vector3(0.32, -0.8, 0.5), "LeftLowerArm": Vector3(-0.06, -0.86, 0.5)}
	# çömelme: dizler öne, eller inciğe iner
	var sq = {"RightUpperLeg": Vector3(-0.2, -0.3, 0.93), "RightLowerLeg": Vector3(-0.05, -0.93, -0.36), "RightFoot": Vector3(-0.05, -0.3, 0.95),
		"LeftUpperLeg": Vector3(0.2, -0.3, 0.93), "LeftLowerLeg": Vector3(0.05, -0.93, -0.36), "LeftFoot": Vector3(0.05, -0.3, 0.95)}
	var rest = {"RightUpperArm": Vector3(-0.15, -0.97, 0.1), "RightLowerArm": Vector3(-0.05, -0.95, 0.25),
		"LeftUpperArm": Vector3(0.15, -0.97, 0.1), "LeftLowerArm": Vector3(0.05, -0.95, 0.25)}
	var d = Vector3(0, -1, 0.2)
	var w = S.LEG_WIDE
	return {"len": POSE_LEN, "hit": DROP_AT, "two": false, "keys": [
		S._k(0.0, 0.3, 0, 4, d, rest, w),
		S._k(0.26, 0.86, 0, 64, d, arms, sq),
		S._k(0.46, 0.88, 0, 66, d, arms, sq),
		S._k(POSE_LEN, 0.3, 0, 4, d, rest, w),
	]}


static func _play_pose(who: Node3D) -> void:
	var m = who.get("model")
	if m == null or not (m is CharacterModel) or m.overlay == null:
		return
	m.overlay.play_keys(_pose(), 1.0)
	who.get_tree().create_timer(POSE_LEN).timeout.connect(func():
		if is_instance_valid(m) and m.overlay != null:
			m.overlay.stop_keys())


static func _root() -> Node:
	var ml = Engine.get_main_loop()
	return (ml as SceneTree).current_scene if ml is SceneTree else null


const MODEL := "res://assets/gear_bl/omori.glb"   # plan/blender/agirlik/omori.py: x = baldır çevresi, y = yükseklik, z = dışa
const MODEL_R := 0.06        # düz modelin çevresi bu yarıçapa göre: x = ±π·R arkada birleşir
static var _parca: Array = []   # [[köşeler, normaller, renkler, dizin], ...] levha + kayış


static func _parcalar() -> Array:
	if _parca.is_empty():
		var ps := load(MODEL) as PackedScene
		if ps == null:
			return []
		var r := ps.instantiate()
		var o: Array = []
		for n in r.find_children("*", "MeshInstance3D", true, false):
			var a: Array = MESH_ARR.get_arrays(n.mesh, 0)
			o.append([a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_COLOR], a[Mesh.ARRAY_INDEX]])
		r.free()
		_parca = o
	return _parca


static func _ag(vs: PackedVector3Array, ns: PackedVector3Array, cs: PackedColorArray, ix: PackedInt32Array, m: ArrayMesh = null) -> ArrayMesh:
	var a: Array = []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = vs
	a[Mesh.ARRAY_NORMAL] = ns
	a[Mesh.ARRAY_COLOR] = cs
	a[Mesh.ARRAY_INDEX] = ix
	if m == null:
		m = ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(m.get_surface_count() - 1, LazyFx.g("Props").toon())
	return m


## Düz hâli (dükkân resmi, yere düşen levha). yatik: yerel XZ yüzeyi, +Y yüz
static func duz_model(yatik := false) -> ArrayMesh:
	var k := "mesh:yatik" if yatik else "mesh:duz"
	if not _c.has(k):
		var m: ArrayMesh = null
		var bs := Basis(Vector3.RIGHT, -PI * 0.5) if yatik else Basis.IDENTITY
		for q in _parcalar():
			var vs := PackedVector3Array()
			var ns := PackedVector3Array()
			for i in q[0].size():
				vs.append(bs * q[0][i])
				ns.append(bs * q[1][i])
			m = _ag(vs, ns, q[2], q[3], m)
		_c[k] = m
	return _c[k]


## Ayağa takar: levha giyilen kıyafetin baldırdaki yüzeyi ölçülerek sarılır, incik kemiğine bağlanır
static func tak(m) -> void:
	if m.body_mesh == null or m.body_mesh.mesh == null or _parcalar().is_empty():
		return
	const BIN := 32
	const SAT := 12
	var ten: PackedVector3Array = m._body_vs()
	var hepsi: PackedVector3Array = m._wear_vs()
	var dugum: Array = []
	for side in ["Left", "Right"]:
		var kn: Vector3 = m._bp(side + "LowerLeg")
		var an: Vector3 = m._bp(side + "Foot")
		var on := signf(m._bp(side + "Toes").z - an.z)
		if on == 0.0:
			on = 1.0
		var boy := kn.y - an.y
		if boy < 0.05:
			continue
		var k := clampf(boy / 0.40, 0.55, 1.15)
		var cy := an.y + boy * 0.53
		var alt := cy - 0.115 * k
		var ust := cy + 0.115 * k
		# baldırın orta çizgisi: her satırda tenin kesit ortası
		var orta: Array = []
		for r in SAT:
			var y := lerpf(alt, ust, (r + 0.5) / SAT)
			var eks := an.lerp(kn, (y - an.y) / boy)
			var mn := Vector2(INF, INF)
			var mx := Vector2(-INF, -INF)
			for v in ten:
				if absf(v.y - y) < 0.022 and signf(v.x) == signf(kn.x) and Vector2(v.x - eks.x, v.z - eks.z).length() < 0.12:
					mn = mn.min(Vector2(v.x, v.z))
					mx = mx.max(Vector2(v.x, v.z))
			orta.append((mn + mx) * 0.5 if mn.x < INF else Vector2(eks.x, eks.z))
		var olc := func(vs: PackedVector3Array, tavan: float) -> PackedFloat32Array:
			var t := PackedFloat32Array()
			t.resize(BIN * SAT)
			for v in vs:
				if v.y < alt - 0.012 or v.y > ust + 0.012 or signf(v.x) != signf(kn.x):
					continue
				var r := clampi(int((v.y - alt) / (ust - alt) * SAT), 0, SAT - 1)
				var h: Vector2 = Vector2(v.x, v.z) - orta[r]
				var u := h.length()
				if u > tavan or u < 0.01:
					continue
				var b := int(round(fposmod(atan2(h.x * on, h.y * on), TAU) / TAU * BIN)) % BIN
				t[r * BIN + b] = maxf(t[r * BIN + b], u)
			return t
		var rt: PackedFloat32Array = olc.call(ten, 0.11)
		var enb := 0.0
		for x in rt:
			enb = maxf(enb, x)
		if enb <= 0.0:
			continue
		var rk: PackedFloat32Array = olc.call(hepsi, enb + 0.035)   # bol cübbe eteği sayılmaz: levha bacakta kalır
		# levha serttir: komşularının en dışına göre durur, sonra yumuşatılır
		var gen := PackedFloat32Array()
		gen.resize(BIN * SAT)
		for r in SAT:
			for b in BIN:
				var e := 0.0
				for dr in [-1, 0, 1]:
					for db in [-2, -1, 0, 1, 2]:
						e = maxf(e, rk[clampi(r + dr, 0, SAT - 1) * BIN + posmod(b + db, BIN)])
				gen[r * BIN + b] = e if e > 0.0 else enb
		var R := PackedFloat32Array()
		R.resize(BIN * SAT)
		for r in SAT:
			for b in BIN:
				var t := 0.0
				for dr in [-2, -1, 0, 1, 2]:
					for db in [-2, -1, 0, 1, 2]:
						t += gen[clampi(r + dr, 0, SAT - 1) * BIN + posmod(b + db, BIN)]
				R[r * BIN + b] = t / 25.0
		var ag: ArrayMesh = null
		for q in _parcalar():
			var vs := PackedVector3Array()
			var ns := PackedVector3Array()
			for i in q[0].size():
				var v: Vector3 = q[0][i]
				var n: Vector3 = q[1][i]
				var y := cy + v.y * k
				var a := v.x / MODEL_R
				var fr := clampf((y - alt) / (ust - alt) * SAT - 0.5, 0.0, SAT - 1.0)
				var fb := fposmod(a, TAU) / TAU * BIN
				var r0 := int(fr)
				var r1 := mini(r0 + 1, SAT - 1)
				var b0 := int(fb) % BIN
				var b1 := (b0 + 1) % BIN
				var u := lerpf(lerpf(R[r0 * BIN + b0], R[r0 * BIN + b1], fb - floorf(fb)), lerpf(R[r1 * BIN + b0], R[r1 * BIN + b1], fb - floorf(fb)), fr - r0)
				var c: Vector2 = (orta[r0] as Vector2).lerp(orta[r1], fr - r0)
				var dis := Vector3(sin(a) * on, 0, cos(a) * on)
				var yan := Vector3(cos(a) * on, 0, -sin(a) * on)
				vs.append(Vector3(c.x, y, c.y) + dis * (u + 0.002 + v.z * maxf(k, 0.8)))
				ns.append((yan * n.x + Vector3.UP * n.y + dis * n.z).normalized())
			ag = _ag(vs, ns, q[2], q[3], ag)
		var mi: MeshInstance3D = m._mesh_on(side + "LowerLeg", ag, Transform3D.IDENTITY)
		mi.visible = not bool(m.look.get("omori_off", false))
		dugum.append(mi)
	m.set_meta("omori_n", dugum)


static func _goster(who: Node3D, on: bool) -> void:
	var m = who.get("model")
	if m == null or not is_instance_valid(m) or not m.has_meta("omori_n"):
		return
	for n in m.get_meta("omori_n"):
		if is_instance_valid(n):
			n.visible = on


static func _crater_mat() -> ShaderMaterial:
	if not _c.has("mat:crater"):
		var s = Shader.new()
		s.code = Game.sh(CRATER_SH)
		var m = ShaderMaterial.new()
		m.shader = s
		_c["mat:crater"] = m
	return _c["mat:crater"]


static func _clear_drops(who: Node3D) -> void:
	var id = who.get_instance_id()
	for n in _drops.get(id, []):
		if is_instance_valid(n):
			n.queue_free()
	_drops.erase(id)


static func _land(p: Vector3, who: Node3D, loud: float) -> Node3D:
	var root = _root()
	if root == null:
		return null
	if not _c.has("mesh:quad"):
		var q = QuadMesh.new()
		q.size = Vector2(1, 1)
		q.orientation = PlaneMesh.FACE_Y
		_c["mesh:quad"] = q
	var mi = MeshInstance3D.new()
	mi.mesh = _c["mesh:quad"]
	mi.material_override = _crater_mat()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	mi.global_position = p + Vector3.UP * 0.018
	mi.rotation.y = randf() * TAU
	mi.scale = Vector3.ONE * 0.58
	root.get_tree().create_timer(DROP_LIFE).timeout.connect(mi.queue_free)
	Sfx.play("boom", p, 0.62, loud)
	Dangle.blast(p, 2.5, 2.0, 0.2)
	if is_instance_valid(who):
		KEYED._shake(who, 0.22)
	return mi


static func _drop_one(who: Node3D, bone: String, sx: float, idx: int) -> void:
	var m = who.get("model")
	var root = _root()
	if root == null or m == null or not (m is CharacterModel) or m.skel == null:
		return
	var b = m.skel.find_bone(bone)
	var from: Vector3 = who.global_position + Vector3.UP * 0.3
	if b >= 0:
		from = m.skel.global_transform * m.skel.get_bone_global_pose(b).origin + Vector3.UP * 0.12
	var f: Vector3 = who.face_dir() if who.has_method("face_dir") else Vector3.FORWARD
	var side = Vector3.UP.cross(f).normalized()
	var ground = who.global_position + side * sx * 0.3 + f * 0.18
	ground.y = who.global_position.y + 0.04
	var mi = MeshInstance3D.new()
	mi.mesh = duz_model(true)
	root.add_child(mi)
	mi.global_position = from
	mi.rotation = Vector3(PI * 0.5, randf_range(-0.3, 0.3), 0)
	var id = who.get_instance_id()
	if not _drops.has(id):
		_drops[id] = []
	_drops[id].append(mi)
	mi.add_to_group("omori_drop")
	var tw = mi.create_tween().set_parallel(true)
	tw.tween_property(mi, "global_position", ground, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(mi, "rotation", Vector3(0.0, randf() * TAU, 0.05 * sx), 0.2)
	tw.chain().tween_callback(func():
		var cr = _land(ground, who, 0.8 if idx == 0 else 0.6)
		if cr != null and _drops.has(id):
			_drops[id].append(cr))
	var tree = who.get_tree()
	tree.create_timer(DROP_LIFE).timeout.connect(func():
		if is_instance_valid(mi):
			mi.queue_free())


## Çıkar: eğilir, levhalar düşer, beden hafifler
static func release(who: Node3D) -> void:
	if not has_set(who) or is_off(who):
		return
	_set_off(who, true)
	_clear_drops(who)
	_play_pose(who)
	if _is_player(who):
		who.input_locked = maxf(float(who.input_locked), POSE_LEN)
	var tree = who.get_tree()
	tree.create_timer(DROP_AT).timeout.connect(func():
		if not is_instance_valid(who):
			return
		_goster(who, false)
		_drop_one(who, "LeftFoot", 1.0, 0)
		_drop_one(who, "RightFoot", -1.0, 1)
		if _is_player(who):
			Hud.msg("Omori çıktı: beden hafifledi", Color(0.75, 1.0, 0.65), 2.5)
		else:
			var a = who.get("arch")
			if a is Dictionary:
				a["speed"] = float(a.get("speed", 8.5)) / WORN_SPEED * FREE_SPEED)


## Geri tak: yerdeki levhaların yanında (ya da kaybolmuşlarsa yedekle)
static func wear(who: Node3D) -> void:
	var live: Array = (_drops.get(who.get_instance_id(), []) as Array).filter(func(n): return is_instance_valid(n) and n.is_in_group("omori_drop"))
	for n in live:
		if (n as Node3D).global_position.distance_to(who.global_position) > REACH:
			if _is_player(who):
				Hud.msg("Ağırlıklar uzakta kaldı", Color(1, 0.8, 0.5), 2.0)
			return
	_set_off(who, false)
	_clear_drops(who)
	_play_pose(who)
	who.get_tree().create_timer(DROP_AT).timeout.connect(func():
		if is_instance_valid(who) and not is_off(who):
			_goster(who, true))
	if _is_player(who):
		who.input_locked = maxf(float(who.input_locked), POSE_LEN)
		Hud.msg("Omori takıldı", Color(0.9, 0.85, 0.7), 2.0)


## Oyuncu tuşu
static func toggle(p: Node3D) -> void:
	if not has_set(p):
		Hud.msg("Ayağında ağırlık yok. Ninja aletleri satıcısında bulunur, Tab > Envanter'den takılır.", Color(1, 0.8, 0.5), 3.5)
		return
	if is_off(p):
		wear(p)
	else:
		release(p)


## Düşman: ağırlıklı doğar (yavaş); sıkışınca çıkarır
static func npc_ready(e: Node3D) -> void:
	if not has_set(e):
		return
	e.arch = (e.arch as Dictionary).duplicate()
	e.arch["speed"] = float(e.arch.get("speed", 8.5)) * WORN_SPEED
	e.set_meta("omori_npc", true)


static func npc_tick(e: Node3D) -> void:
	if not e.has_meta("omori_npc") or is_off(e):
		return
	var t = e.get("target")
	if t == null or not is_instance_valid(t) or float(e.hp) > float(e.max_hp) * NPC_HP:
		return
	if e.global_position.distance_to(t.global_position) < NPC_RANGE and String(e.state) != "attack":
		release(e)
