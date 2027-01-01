extends RefCounted
## Jinchūriki'nin iki hâli (on canavar; oyuncu ve düşman aynı): 1. hâl kaynayan chakra örtüsü + tek tek uzayan kuyruklar (1-4),
## 2. hâl koyu beden + canavarın kafatası / kemikleri + bütün kuyruklar. Parçalar Blender'dan (plan/blender/pelerin/pelerin.py).
## CloakLook.apply çağırır; durum sözlüğü (nodes / hid / tint) aynı olduğundan sökme de orada.
const YOL := "res://assets/fx_bl/pel/"
## [öz, kenar, koyu beden]
const RENK := {
	"shukaku": [Color(1.0, 0.86, 0.5), Color(0.80, 0.55, 0.22), Color(0.70, 0.58, 0.40)],
	"matatabi": [Color(0.72, 0.94, 1.0), Color(0.05, 0.34, 1.0), Color(0.010, 0.030, 0.10)],
	"isobu": [Color(1.0, 0.72, 0.78), Color(0.80, 0.09, 0.22), Color(0.075, 0.010, 0.022)],
	"son_goku": [Color(1.0, 0.86, 0.38), Color(1.0, 0.24, 0.02), Color(0.085, 0.018, 0.006)],
	"kokuo": [Color(1.0, 0.97, 0.90), Color(0.98, 0.55, 0.40), Color(0.11, 0.055, 0.045)],
	"saiken": [Color(0.90, 0.97, 1.0), Color(0.30, 0.58, 0.95), Color(0.035, 0.060, 0.10)],
	"chomei": [Color(0.88, 1.0, 0.70), Color(0.22, 0.86, 0.22), Color(0.012, 0.055, 0.020)],
	"gyuki": [Color(1.0, 0.72, 0.95), Color(0.56, 0.10, 0.62), Color(0.045, 0.010, 0.055)],
	"kurama": [Color(1.0, 0.74, 0.34), Color(1.0, 0.13, 0.015), Color(0.075, 0.010, 0.006)],
	"jubi": [Color(1.0, 0.78, 0.74), Color(0.72, 0.04, 0.10), Color(0.045, 0.012, 0.018)],
}
const YERLER := ["UpperChest", "Chest", "Spine", "Hips", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand",
	"LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot"]
const BAS := 1.12   # kafatası oyuncunun başını örtecek boyda


static func var_mi(bid: String) -> bool:
	return RENK.has(bid)


static func _sm(ad: String, bid: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/pelerin_%s.gdshader" % ad)
	var r: Array = RENK[bid]
	s.set_shader_parameter("oz", r[0])
	s.set_shader_parameter("kenar", r[1])
	if ad in ["beden", "kuyruk"]:
		s.set_shader_parameter("koyu", r[2])
	return s


## g: malzemenin açılışı; bek sonra, sur içinde 0 -> 1 (yeni gelen parçalar), yoksa hemen yerinde
static func _ac(n: Node, s: ShaderMaterial, yeni: bool, bek: float, sur: float) -> void:
	if not yeni or not n.is_inside_tree():
		s.set_shader_parameter("gel", 1.0)
		return
	s.set_shader_parameter("gel", 0.0)
	var tw := n.create_tween()
	tw.tween_interval(maxf(0.01, bek))
	tw.tween_method(func(v: float): s.set_shader_parameter("gel", v), 0.0, 1.0, sur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## Kuyrukların yelpazesi: ortadakiler yukarı, kenardakiler yana; çokken iki sıra
static func _yon(i: int, n: int) -> Basis:
	var u := 0.0 if n == 1 else float(i) / float(n - 1) * 2.0 - 1.0
	var acik := minf(1.45, 0.22 + 0.17 * n)
	var kalk := 0.62 + (0.30 if n > 4 and i % 2 == 0 else 0.0) + 0.28 * cos(u * PI * 0.5)
	return Basis(Vector3.UP, PI + u * acik) * Basis(Vector3.RIGHT, -kalk)


## onc: [canavar, seviye] bir önceki hâl (açılış yalnız yeni gelen parçalara)
static func kur(m: CharacterModel, st: Dictionary, bid: String, lvl: int, onc: Array) -> void:
	var CL = LazyFx.g("CloakLook")
	var nodes: Array = st["nodes"]
	var iki := lvl >= 5
	var eski: int = int(onc[1]) if onc.size() == 2 and String(onc[0]) == bid else 0
	var yeni_hal := (iki and eski < 5) or (not iki and eski == 0)
	var kum := bid == "shukaku"
	var h := "o2" if iki else "o1"
	var orta: Vector3 = CL._rest(m, "Hips").origin + Vector3(0, 0.05, 0)
	if iki:   # kafatası ve koyu beden kişiyi tamamen örter: giysi, yüz ve saç altta kalır
		CL._strip_outfit(m, st)
		_bas_gizle(m, st)
	if iki or not kum:
		var sm := _sm("beden" if iki else "ortu", bid)
		sm.set_shader_parameter("orta", orta)
		if iki:
			sm.set_shader_parameter("kum", 1.0 if kum else 0.0)
			if not kum:
				var hale := _sm("ortu", bid)
				hale.set_shader_parameter("sis", 0.034)
				hale.set_shader_parameter("yog", 0.0)
				hale.set_shader_parameter("hale", 1.0)
				hale.set_shader_parameter("hiz", 1.35)
				hale.set_shader_parameter("orta", orta)
				sm.next_pass = hale
		else:
			sm.set_shader_parameter("sis", 0.030 + 0.006 * lvl)   # bedenden ayrı duran bol örtü; alttaki kişi görünür kalır
			sm.set_shader_parameter("yog", 0.10 + 0.08 * lvl)
			sm.set_shader_parameter("hiz", 0.85 + 0.14 * lvl)
		var kay: Array = []
		for c in m.skel.get_children():
			if c is MeshInstance3D and c.skin != null and c.visible and c.mesh != null and not c.has_meta("mod_kat") and not c.is_queued_for_deletion():
				kay.append(c)
		for c: MeshInstance3D in kay:
			var k := MeshInstance3D.new()
			k.mesh = CL._rest_mesh(c.mesh)
			k.set_meta("mod_kat", true)
			m.skel.add_child(k)
			k.skin = c.skin
			k.skeleton = k.get_path_to(m.skel)
			k.material_override = sm
			k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if iki else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # 2. hâlde giysi gizli: gölge koyu bedenden
			nodes.append(k)
		if not iki:
			var sac: ShaderMaterial = sm.duplicate()
			sac.set_shader_parameter("sis", 0.008)
			sac.set_shader_parameter("yog", 0.10 + 0.07 * lvl)
			sac.set_shader_parameter("gel", 1.0)
			sac.set_shader_parameter("orta", Vector3.ZERO)
			sac.set_shader_parameter("gel", 9.0)   # saç telinde dinlenme konumu yok: yayılma hesabı atlanır
			CL._tint_hair(m, st, sac)
			_yuz(m, nodes, bid, lvl, yeni_hal)
		if not kay.is_empty():
			_ac(nodes[0], sm, yeni_hal, 0.0, 0.9)
			if sm.next_pass != null:
				_ac(nodes[0], sm.next_pass, yeni_hal, 0.35, 0.9)
		st["mat"] = sm
	# başa ve kemiklere oturan parçalar
	var i := 0
	for y: String in YERLER:
		_parca(m, nodes, bid, h, y, y, 1.0, yeni_hal, 0.25 + 0.04 * i, iki)
		i += 1
	_parca(m, nodes, bid, h, "Head", "Head", BAS, yeni_hal, 0.3, iki)
	_parca(m, nodes, bid, h, "kafa", "Head", BAS, yeni_hal, 0.55, iki)
	_parca(m, nodes, bid, h, "goz", "Head", BAS, yeni_hal, 1.05, iki)
	if bid == "chomei":   # yedi "kuyruk" = altı kanat + bir kuyruk: 1. hâlde kuyruktan sonra her kademede bir çift kanat
		for k in 6:
			if not iki and k % 3 >= lvl - 1:
				continue
			var ad := "kanat%s%d" % ["L" if k < 3 else "R", k % 3]
			var mi := _parca(m, nodes, bid, h, ad, "Hips", 1.0, yeni_hal or k % 3 >= eski - 1, 0.5 + 0.1 * (k % 3), iki)
			if mi != null:
				mi.material_override.set_shader_parameter("kanat", 1.0)
				mi.material_override.set_shader_parameter("faz", 1.1 * (k % 3))
	# kuyruklar: 1. hâlde kademe kadar, 2. hâlde hepsi; yalnız yeni gelenler uzar
	var top: int = 1 if bid == "chomei" else BeastCloak.beast_tails(bid)
	var n: int = top if iki else mini(lvl, top)
	var once_n: int = top if eski >= 5 else mini(eski, top)
	var yol := YOL + "%s_%s_kuyruk.res" % [h, bid]
	if ResourceLoader.exists(yol):
		var kor: Mesh = load(yol)
		var boy: float = kor.get_aabb().end.z
		var kmk := YOL + "%s_%s_kuyrukkemik.res" % [h, bid]
		var olc: float = lerpf(1.0, 0.80, clampf((n - 1) / 8.0, 0.0, 1.0))
		for k in n:
			var xf := Transform3D(_yon(k, n).scaled(Vector3.ONE * olc), CL._rest(m, "Hips").origin + Vector3(0, 0.0, -0.09))
			var tm := _sm("kuyruk", bid)
			tm.set_shader_parameter("boy", boy)
			tm.set_shader_parameter("faz", k * 1.7)
			tm.set_shader_parameter("dolu", 0.9 if iki else 0.0)
			tm.set_shader_parameter("kum", 1.0 if kum else 0.0)
			var mi: MeshInstance3D = CL._on(m, nodes, "Hips", kor, xf, tm)
			mi.custom_aabb = AABB(Vector3(-2, -2, -2), Vector3(4, 4, 4))
			var y := k >= once_n
			var bek := 0.35 + 0.16 * (k - once_n)
			_ac(mi, tm, y, bek, 0.55)
			if iki and ResourceLoader.exists(kmk):
				var bm := _sm("kati", bid)
				bm.set_shader_parameter("boy", boy)
				bm.set_shader_parameter("faz", k * 1.7)
				var bi: MeshInstance3D = CL._on(m, nodes, "Hips", load(kmk), xf, bm)
				_ac(bi, bm, yeni_hal, 1.0 + 0.1 * k, 0.6)
	st["pel"] = [bid, lvl]
	if yeni_hal:
		ac(m, "o%d_ac_%s" % [2 if iki else 1, bid])


## Hâlin açılış hareketi: 1. hâl karnını tutup kollarını açar, 2. hâl yere kapanıp kükreyerek doğrulur. Vuruş / mühür sürerken oynamaz
static func ac(m: CharacterModel, ad: String) -> void:
	var ov = m.get("overlay")
	if ov == null or ov.key_t >= 0.0 or ov.weights.get("cast", 0.0) > 0.3:
		return
	var ha: Dictionary = preload("res://scripts/combat/temel_bm.gd").measured("tai_mod_" + ad)
	if ha.is_empty():
		return
	ov.play_keys(ha, 1.0)
	var tw := m.create_tween()
	tw.tween_interval(float(ha["len"]) + 0.02)
	tw.tween_callback(func():
		if is_same(ov.key_anim, ha):
			ov.stop_keys())


# ------------------------------------------------------------------ duruş / yürüyüş kayıtları (oyuncu ve düşman aynı)
## Düz vuruş tarzı: her canavarın iki hâli ayrı kombo
static func tarz(bid: String, lvl: int) -> String:
	return "style_mod_o%d_%s" % [2 if lvl >= 5 else 1, bid]


## Dövüş dışı sakin bekleyiş kaydı ("" = yok): açık modun tarzından
static func sakin(st: String) -> String:
	if st.begins_with("style_mod_o1_") or st.begins_with("style_mod_o2_"):
		return "bek_%ss_%s" % [st.substr(10, 2), st.substr(13)]
	for q in ["style_kuy_", "style_bar_", "style_jin_"]:
		if st.begins_with(q):
			return "bek_cms_" + st.trim_prefix(q)
	if st.begins_with("style_juin_") or st.begins_with("style_kapi_"):
		return "bek_cms_" + st.trim_prefix("style_")
	return "bek_cms_mod" if st.begins_with("style_mod_") else ""


static var _hiz := {}
## Pelerinliyken yürüme (y) / koşma (k) döngüsü: [kayıt, tempo]; canavarın kendi adımı, tempo gerçek hıza uyar
static func yuru(fs: String, hiz: float) -> Array:
	var a := fs.trim_prefix("bek_").trim_prefix("mod_")   # "o2s_kurama" ya da "o2_kurama"
	if not (a.begins_with("o1") or a.begins_with("o2")):
		return []
	if a.begins_with("o1") and hiz > 4.5:
		return []   # 1. hâl insan biçimli: oyunun kendi koşusu / ninja koşusu (2027-01-01 oyuncu: "dönüşünce koşular bozuk": dik gövde 19 m/sn'de yerinde zıplıyordu)
	if _hiz.is_empty():
		_hiz = JSON.parse_string(FileAccess.get_file_as_string("res://data/anim/pelerin_hiz.json"))
	var ad := "%s%s_%s" % [a.left(2), "k" if hiz > 4.5 else "y", a.substr(a.find("_") + 1)]
	var v := float(_hiz.get(ad, 0.0))
	return ["bek_" + ad, 1.0 if v <= 0.01 else clampf(hiz / v, 0.6, 2.2)]


static func _parca(m: CharacterModel, nodes: Array, bid: String, h: String, ad: String, kemik: String, olc: float, yeni: bool, bek: float, iki: bool) -> MeshInstance3D:
	var y := YOL + "%s_%s_%s.res" % [h, bid, ad]
	if not ResourceLoader.exists(y) or m.skel.find_bone(kemik) < 0:
		return null
	var cak: bool = ad.begins_with("kanat") or (not iki and bid != "shukaku")   # chakra parçası mı, katı mı
	var s := _sm("kuyruk" if cak else "kati", bid)
	var CL = LazyFx.g("CloakLook")
	var mi: MeshInstance3D = CL._on(m, nodes, kemik, load(y), Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * olc), CL._rest(m, kemik).origin), s)
	_ac(mi, s, yeni, bek, 0.5)
	return mi


## 1. hâl: chakra yüzü de sarar (yalnız ten yüzeyi; kaş, göz, ağız altından seçilir)
static func _yuz(m: CharacterModel, nodes: Array, bid: String, lvl: int, yeni: bool) -> void:
	var fmi = m.get("face_mi")
	if not (fmi is MeshInstance3D) or not is_instance_valid(fmi) or fmi.mesh == null:
		return
	var s := _sm("yuz", bid)
	s.set_shader_parameter("yog", 0.62 + 0.05 * lvl)
	var em = m.get("eye_mat")
	var a = em.get_shader_parameter("eye_c_r") if em is ShaderMaterial else null
	var b = em.get_shader_parameter("eye_c_l") if em is ShaderMaterial else null
	if not (a is Vector3) or not (b is Vector3):
		return
	s.set_shader_parameter("goz_r", a)
	s.set_shader_parameter("goz_l", b)
	var CL = LazyFx.g("CloakLook")
	var ten = m.get("face_skin_mat")
	var k := MeshInstance3D.new()
	k.mesh = fmi.mesh
	k.set_meta("mod_kat", true)
	k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for si in k.mesh.get_surface_count():
		k.set_surface_override_material(si, s if fmi.get_active_material(si) == ten else CL._skip_mat())
	fmi.add_child(k)
	if fmi.skin != null:
		k.skin = fmi.skin
		k.skeleton = k.get_path_to(fmi.get_node(fmi.skeleton))
	nodes.append(k)
	_ac(k, s, yeni, 0.35, 0.7)


static func _bas_gizle(m: CharacterModel, st: Dictionary) -> void:
	var hid: Array = st.get("hid", [])
	var gor: Array = [m.get("face_mi")]
	var yig: Array = [m]
	while not yig.is_empty():
		var n: Node = yig.pop_back()
		yig.append_array(n.get_children())
		if n is MeshInstance3D and n.visible and (n.material_override in m.hair_mats or String(n.name).to_lower().contains("hair")):
			gor.append(n)
	for g in gor:
		if g is MeshInstance3D and is_instance_valid(g) and g.visible:
			g.visible = false
			hid.append(g)
	st["hid"] = hid


# ------------------------------------------------------------------ açılış patlaması (her kuyrukta büyür)
## Kıvılcım: gidiş yönüne uzanan, başı parlak kuyruğu sönen ince damla


static func patla(c: Node3D, bid: String, r: float, buyuk: bool) -> void:
	if not is_instance_valid(c) or not c.is_inside_tree() or not RENK.has(bid):
		return
	var kok := Node3D.new()
	c.get_tree().current_scene.add_child(kok)
	kok.global_position = c.global_position + Vector3.UP * 0.06
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/pelerin_patla.gdshader")
	s.set_shader_parameter("oz", RENK[bid][0])
	s.set_shader_parameter("kenar", RENK[bid][1])
	var yer := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2.ONE * r * 2.0
	yer.mesh = pm
	yer.material_override = s
	yer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kok.add_child(yer)
	var gs: World3D = c.get_world_3d()
	if gs != null:   # eğimde yere yatsın
		var q := PhysicsRayQueryParameters3D.create(kok.global_position + Vector3.UP, kok.global_position + Vector3.DOWN * 3.0, 1)
		var v := gs.direct_space_state.intersect_ray(q)
		if not v.is_empty() and (v["normal"] as Vector3).y > 0.5:
			yer.global_basis = Basis(Quaternion(Vector3.UP, v["normal"]))
	var kv := CPUParticles3D.new()   # yükselen chakra kıvılcımları: ince uzun damlalar
	var bm := QuadMesh.new()
	bm.size = Vector2(0.05, 0.34)
	kv.mesh = bm
	var km := ShaderMaterial.new()
	km.shader = load("res://shaders/pelerin_damla.gdshader")
	kv.material_override = km
	kv.one_shot = true
	kv.particle_flag_align_y = true
	kv.explosiveness = 0.85
	kv.amount = 60 if buyuk else 30
	kv.lifetime = 1.0
	kv.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	kv.emission_sphere_radius = 0.7
	kv.direction = Vector3.UP
	kv.spread = 38.0
	kv.initial_velocity_min = 3.0
	kv.initial_velocity_max = 9.0 if buyuk else 6.0
	kv.gravity = Vector3(0, -3.0, 0)
	kv.scale_amount_min = 0.5
	kv.scale_amount_max = 1.3
	var gr := Gradient.new()
	gr.set_color(0, RENK[bid][0])
	gr.set_color(1, Color(RENK[bid][1], 0.0))
	kv.color_ramp = gr
	kok.add_child(kv)
	kv.emitting = true
	var isik := OmniLight3D.new()
	isik.light_color = RENK[bid][1]
	isik.omni_range = r * 1.3
	isik.light_energy = 0.0
	isik.position.y = 1.2
	kok.add_child(isik)
	var tw := kok.create_tween().set_parallel()
	tw.tween_method(func(x: float): s.set_shader_parameter("t", x), 0.0, 1.0, 1.7 if buyuk else 1.2)
	tw.tween_property(isik, "light_energy", 5.0 if buyuk else 3.0, 0.08)
	tw.tween_property(isik, "light_energy", 0.0, 0.8).set_delay(0.1)
	tw.chain().tween_callback(kok.queue_free)
