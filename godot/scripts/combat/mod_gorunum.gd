extends Node3D
## Chakra / bilge modlarının görünüşü (oyuncu + düşman aynı). Parçalar Blender'dan (plan/blender/mod2), hareketler plan/blender/anim/mod_dovus.py.
## Yaşam: kur(kişi, tür) -> mod sürdükçe izler, model değişirse yeniden kurulur, bitir(kişi) söndürüp siler.
const YOL := "res://assets/fx_bl/mod2/"
const TemelBM = preload("res://scripts/combat/temel_bm.gd")
## tür -> beden deseni, giysi kalkar mı, baş nerede kesilir, parçalar, hacim, arayış topu [sayı, yarıçap, halka, diziliş], ışık
const T := {
	"ten": {"no": 1, "soyun": true, "ac": 0, "par": ["Hips", "LeftLowerArm", "RightLowerArm"], "sac": [Color(0.90, 1.0, 0.98), Color(0.10, 0.80, 0.70), 1.1], "hacim": true, "top": [6, 0.085, 0.95, "yatay"], "isik": Color(0.25, 1.0, 0.85), "goz": Color(0.55, 1.0, 0.95)},
	"rik": {"no": 2, "soyun": true, "ac": 1, "par": ["Hips", "LeftLowerArm", "RightLowerArm", "UpperChest"], "sac": [Color(1.0, 0.95, 0.66), Color(1.0, 0.60, 0.10), 1.1], "hacim": true, "top": [9, 0.075, 0.62, "sirt"], "isik": Color(1.0, 0.70, 0.22)},
	"rsj": {"no": 3, "soyun": true, "ac": 2, "par": ["Hips", "LeftLowerArm", "RightLowerArm", "Head", "UpperChest"], "sac": [Color(0.93, 0.92, 0.90), Color(0.50, 0.50, 0.56), 0.8], "top": [9, 0.105, 0.86, "yay"], "asa": true},
	"yot": {"no": 4, "soyun": false, "ac": 3, "sac": [Color(1.0, 0.72, 0.26), Color(0.80, 0.10, 0.01), 1.15], "par": ["Hips", "LeftLowerArm", "RightLowerArm", "LeftUpperArm", "RightUpperArm"], "hacim": true, "isik": Color(1.0, 0.42, 0.10)},
	"rai": {"no": 5, "soyun": false, "ac": 4, "par": ["UpperChest", "Hips", "LeftLowerArm", "RightLowerArm"], "hacim": true, "isik": Color(0.45, 0.70, 1.0), "k": [Vector3(0.80, 0.93, 1.0), Vector3(0.02, 0.22, 1.0)]},
	"rch": {"no": 5, "soyun": false, "ac": 4, "on": "rai", "par": ["UpperChest", "Hips", "LeftLowerArm", "RightLowerArm"], "sac": [Color(0.95, 0.98, 1.0), Color(0.35, 0.65, 1.0), 1.1], "hacim": true, "yog": 1.7, "hiz": 2.3, "isik": Color(0.55, 0.78, 1.0), "k": [Vector3(1.0, 1.0, 1.0), Vector3(0.08, 0.40, 1.0)]},
	"rgk": {"no": 5, "soyun": false, "ac": 4, "par": ["UpperChest", "Hips"], "hacim": true, "yog": 0.6, "hiz": 1.7, "isik": Color(0.85, 0.80, 1.0), "k": [Vector3(1.0, 0.98, 0.86), Vector3(0.52, 0.40, 1.0)]},
	"iwa": {"no": 6, "soyun": false, "beden": false, "ac": 5, "par": ["UpperChest", "Hips", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg"]},
	"hak": {"no": 7, "soyun": false, "yalniz_ten": true, "ac": 7, "par": ["Head", "Hips"], "ten": Color(0.95, 0.95, 0.92)},
	"gyo": {"no": 8, "soyun": true, "ac": 8, "par": ["UpperChest", "Hips", "LeftLowerArm", "RightLowerArm", "LeftLowerLeg", "RightLowerLeg"], "ten": Color(0.42, 0.50, 0.60), "bulk": {"LeftUpperArm": 1.35, "RightUpperArm": 1.35}},
	"jug": {"no": 9, "soyun": false, "yalniz_ten": true, "ac": 9, "par": ["UpperChest", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand"], "ten": Color(0.60, 0.50, 0.48)},
	"ju1": {"no": 9, "soyun": false, "yalniz_ten": true, "ac": 9, "on": "jug", "par": ["RightUpperArm", "RightLowerArm", "RightHand"], "ten": Color(0.70, 0.58, 0.54)},
	"sen": {"no": 10, "soyun": false, "beden": false, "ac": 6, "par": [], "hacim": true, "k": [Vector3(1.0, 0.86, 0.55), Vector3(1.0, 0.50, 0.12)]},
	"san": {"no": 11, "soyun": false, "ac": 11, "par": [], "hacim": true, "isik": Color(1.0, 0.86, 0.55), "k": [Vector3(1.0, 0.86, 0.46), Vector3(1.0, 0.42, 0.04)]},
	"cho": {"no": 12, "soyun": false, "beden": false, "ac": 10, "par": [], "hacim": true, "isik": Color(0.5, 0.75, 1.0), "k": [Vector3(0.85, 0.96, 1.0), Vector3(0.15, 0.50, 1.0)]},
}

var c: Node3D
var m = null
var tur := ""
var st := {"nodes": []}
var mats: Array = []
var beden: ShaderMaterial = null
var hacim: MeshInstance3D = null
var toplar: Node3D = null
var asa: Node3D = null
var isik: OmniLight3D = null
var _guc := 0.0
var _kabar := 1.0
var _bekle := 0.0
var _bitti := false
var _yel := Vector3.ZERO
var _son := Vector3.ZERO
var _t := 0.0
var renk: Array = []   # boş değilse [öz, kenar]: kişinin kendi chakra rengi (Kelebek Modu)
var _tenler: Array = []
var _yuz: ShaderMaterial = null
var _kare := 0
var komb := ""
var buff := ""
var _imza := 0
var _imza_t := 0.0


## Birlikte açılabilen modlar (Modes.BIRLIKTE) aynı bedende ayrı katmandır; bul = en son açılan
static func hepsi(kim: Node) -> Array:
	var o: Array = []
	if kim != null and is_instance_valid(kim):
		for n in kim.get_children():
			if n.get("komb") is String and n.get("tur") is String and n.has_method("_giysi") and not n.is_queued_for_deletion():   # ada bakılmaz: ikinci katmanın adını motor değiştirir
				o.append(n)
	return o


static func bul(kim: Node):
	var l := hepsi(kim).filter(func(n): return not n._bitti)
	return l.back() if not l.is_empty() else null


## Katmanları temelden yeniden kurar: hepsi ters sırayla sökülür, önce giysiyi kaldıran sonra üstüne binen kurulur
static func yenile(kim: Node) -> void:
	var l := hepsi(kim)
	for i in range(l.size() - 1, -1, -1):
		l[i]._sok()
	l.sort_custom(func(a, b): return bool(T[a.tur]["soyun"]) and not bool(T[b.tur]["soyun"]))
	for n in l:
		if n._bekle <= 0.0:
			n._yap()
	for n in l:
		n._imza = n._imza_al()


## Buff'ı sönmüş modun görünüşünü bitirir (NPC mod değiştirince)
static func ayikla(kim) -> void:
	for n in hepsi(kim):
		if n.buff != "" and not kim.buffs.has(n.buff):
			n._bitti = true
	_tarz_yaz(kim)


static func _tarz_yaz(kim) -> void:
	var k = bul(kim)
	if k != null:
		kim.set_meta("mod_tarz", k.komb)
	elif kim.has_meta("mod_tarz"):
		kim.remove_meta("mod_tarz")


static func tarz(kim) -> String:
	return "style_mod_" + String(kim.get_meta("mod_tarz")) if kim != null and is_instance_valid(kim) and kim.has_meta("mod_tarz") else ""


## Açılış hareketini oynatır, görünüşü patlama anında kurar; o anı (sn) döndürür. komb: düz vuruş tarzı
static func kur(pj, kim: Node3D, tr: String, komb: String, rk: Array = [], bf := "") -> float:
	var sil := hepsi(kim).filter(func(n): return n._bitti or n.tur == tr or String(T[n.tur].get("on", n.tur)) == String(T[tr].get("on", tr)))
	if not sil.is_empty():   # aynı modun eski görünüşü / sönmekte olanlar
		var l := hepsi(kim)
		for i in range(l.size() - 1, -1, -1):
			l[i]._sok()
		for e in sil:
			e.name = "Eski"
			kim.remove_child(e)
			e.queue_free()
		yenile(kim)
	var an := ac(pj, kim, int(T[tr]["ac"]))
	var k = LazyFx.g("ModGorunum").new()
	k.name = "ModGorunum"
	k.c = kim
	k.tur = tr
	k.renk = rk
	k.komb = komb
	k.buff = bf
	k._bekle = an
	k._son = kim.global_position
	kim.add_child(k)
	kim.set_meta("mod_tarz", komb)
	return an


## no: kur() sonrası bul(kişi).get_instance_id(); verilirse yalnız o görünüş kapanır (mod yenilenmiş / başka moda geçilmişse dokunmaz)
static func bitir(kim, no := 0) -> void:
	for k in hepsi(kim):
		if no == 0 or k.get_instance_id() == no:
			k._bitti = true
	if kim != null and is_instance_valid(kim):
		_tarz_yaz(kim)


static func ac(pj, kim: Node3D, n: int) -> float:
	var ha: Dictionary = TemelBM.measured("tai_mod_ac_%d" % n)
	var mm = kim.get("model")
	var ov = mm.get("overlay") if mm != null and is_instance_valid(mm) else null
	if ov != null:
		ov.play_keys(ha, 1.0)
		var ko := [ov]
		pj.after(float(ha["len"]) + 0.02, func():
			var o = VFX.canli(ko)
			if o != null and is_same(o.key_anim, ha):
				o.stop_keys())
	return float(ha["hit"])


func _sok() -> void:
	for q in _tenler:   # ten rengi geri
		if is_instance_valid(q[0]):
			CharacterModel.ten_yaz(q[0], "tint", q[1])
	_tenler.clear()
	if _yuz != null and is_instance_valid(_yuz):
		_yuz.next_pass = null
	_yuz = null
	if m != null and is_instance_valid(m) and m.get("overlay") != null and T.has(tur):
		for b in (T[tur].get("bulk", {}) as Dictionary):
			m.overlay.bulk.erase(b)
	LazyFx.g("CloakLook").clear(st)
	st = {"nodes": []}
	mats.clear()
	beden = null
	for n in [hacim, toplar, asa, isik]:
		if n != null and is_instance_valid(n):
			n.queue_free()
	hacim = null
	toplar = null
	asa = null
	isik = null


## Canavar chakrası örtüsünün (CloakLook) parçaları: mod deseni bunların üstüne kopyalanmaz
func _ortu_parca() -> Array:
	var o: Array = []
	for q in ["biju_look", "jin_look"]:
		if c.has_meta(q):
			o.append_array((c.get_meta(q) as Dictionary).get("nodes", []))
	if c is Player:
		o.append_array((LazyFx.g("BijuModes").look as Dictionary).get("nodes", []))
		if c.combat and c.combat.modes and c.combat.modes.cloak and c.combat.modes.cloak.get("look_st") is Dictionary:
			o.append_array((c.combat.modes.cloak.look_st as Dictionary).get("nodes", []))
	return o


func _giysi() -> Array:
	var o: Array = []
	if m == null or not is_instance_valid(m) or not is_instance_valid(m.skel):
		return o
	var ort := _ortu_parca()
	for n in m.skel.get_children():
		if n is MeshInstance3D and n.skin != null and n.visible and n.mesh != null and n != m.get("face_mi") and not n.has_meta("mod_kat") and not n.is_queued_for_deletion() and not n in ort:
			o.append(n)
	return o


func _imza_al() -> int:
	return hash(_giysi().map(func(n): return n.get_instance_id()))


func _exit_tree() -> void:
	if c != null and is_instance_valid(c) and c.is_queued_for_deletion():
		return
	_sok()


func _yuz_deri() -> ShaderMaterial:
	var s = m.get("face_skin_mat")
	return s if s is ShaderMaterial and s.next_pass == null else null


func _sm(sh: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/%s.gdshader" % sh)
	mats.append(s)
	return s


func _yap() -> void:
	_sok()
	m = c.get("model")
	if m == null or not is_instance_valid(m) or not is_instance_valid(m.skel) or not (m is CharacterModel):
		return
	var CL = LazyFx.g("CloakLook")
	var D: Dictionary = T[tur]
	var no: int = D["no"]
	if D["soyun"]:
		CL._strip_outfit(m, st)
	if D.has("ten") and m.has_method("_skin_ratio"):
		var oran: Color = m._skin_ratio()
		for sm in m.materials:
			if sm is ShaderMaterial and sm.get_shader_parameter("tint") == oran:
				_tenler.append([sm, oran])
	if m.get("overlay") != null:
		for b in (D.get("bulk", {}) as Dictionary):
			m.overlay.bulk[b] = D["bulk"][b]
	beden = _sm("mod_beden")
	var ym = _yuz_deri()
	if ym != null and no in [7, 8, 9, 10]:   # göz çevresi boyası: yüz derisinin üst geçişi
		var y := _sm("mod_yuz")
		y.set_shader_parameter("tur", no)
		for q in ["eye_c_r", "eye_c_l"]:
			y.set_shader_parameter(q, ym.get_shader_parameter(q))
		ym.next_pass = y
		_yuz = ym
	if D.get("yalniz_ten", false):
		beden.set_shader_parameter("grow", 0.0002)
	beden.set_shader_parameter("tur", no)
	for q in [["hip_y", "Hips"], ["chest_y", "UpperChest"], ["neck_y", "Neck"]]:
		beden.set_shader_parameter(q[0], CL._rest(m, q[1]).origin.y)
	beden.set_shader_parameter("omuz_x", absf(CL._rest(m, "LeftUpperArm").origin.x))
	beden.set_shader_parameter("bas_kes", CL._rest(m, "Neck").origin.y + 0.055)
	var kaynak: Array = []
	kaynak = _giysi()
	if not D.get("beden", true):
		kaynak.clear()
	elif D.get("yalniz_ten", false):
		kaynak = kaynak.filter(func(n): return n == m.body_mesh)
	for n: MeshInstance3D in kaynak:
		var k := MeshInstance3D.new()
		k.mesh = CL._rest_mesh(n.mesh)
		k.set_meta("mod_kat", true)
		m.skel.add_child(k)
		k.skin = n.skin
		k.skeleton = k.get_path_to(m.skel)
		k.material_override = beden
		k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(st["nodes"] as Array).append(k)
	if D.has("sac"):
		var sm := _sm("mod_sac")
		sm.set_shader_parameter("oz", D["sac"][0])
		sm.set_shader_parameter("uc", D["sac"][1])
		sm.set_shader_parameter("isi", D["sac"][2])
		CL._tint_hair(m, st, sm)
	if not m.skel.skeleton_updated.is_connected(_poz):
		m.skel.skeleton_updated.connect(_poz)
	var pm := _sm("mod_parca")
	pm.set_shader_parameter("tur", no)
	pm.set_shader_parameter("hiz", D.get("hiz", 1.3))
	_boya(pm)
	for b: String in D["par"]:
		var pt := YOL + "%s_%s.res" % [D.get("on", tur), b]
		if not ResourceLoader.exists(pt) or m.skel.find_bone(b) < 0:
			continue
		var mt: ShaderMaterial = pm
		if b != "Hips":   # yalnız etek / kuyruk düşey sarkar
			mt = pm.duplicate()
			mt.set_shader_parameter("sarkik", 0.0)
			mats.append(mt)
		var mi: MeshInstance3D = CL._on(m, st["nodes"], b, load(pt), Transform3D(Basis.IDENTITY, CL._rest(m, b).origin), mt)
		mi.custom_aabb = AABB(Vector3(-2, -2, -2), Vector3(4, 4, 4))
	if D.has("top"):
		toplar = Node3D.new()
		toplar.top_level = true
		add_child(toplar)
		var tm := ShaderMaterial.new()
		tm.shader = load("res://shaders/mod_top.gdshader")
		if tur == "ten":
			tm.set_shader_parameter("kenar", Vector3(0.10, 0.80, 0.68))
		for i in int(D["top"][0]):
			var t := MeshInstance3D.new()
			t.mesh = load(YOL + "top.res")
			t.material_override = tm
			t.scale = Vector3.ONE * 0.001
			toplar.add_child(t)
	if D.has("asa"):
		asa = MeshInstance3D.new()
		asa.mesh = load(YOL + "rsj_asa.res")
		var am: ShaderMaterial = pm.duplicate()
		am.set_shader_parameter("sarkik", 0.0)
		mats.append(am)
		asa.material_override = am
		asa.top_level = true
		add_child(asa)
	if D.has("hacim"):
		hacim = MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3.ONE
		hacim.mesh = bm
		hacim.material_override = _sm("mod_%s_hacim" % {"rch": "rai", "rgk": "rai"}.get(tur, tur))
		hacim.material_override.set_shader_parameter("yog", D.get("yog", 1.0))
		_boya(hacim.material_override)
		hacim.material_override.render_priority = 3
		hacim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		hacim.top_level = true
		add_child(hacim)
	if D.has("isik"):
		isik = OmniLight3D.new()
		isik.light_color = renk[1] if renk.size() == 2 else D["isik"]
		isik.omni_range = 7.0
		isik.shadow_enabled = false
		isik.position = Vector3(0, 2.2, 0)   # gövdenin içinde olursa göğüste parlak leke yapıyor
		isik.light_specular = 0.0
		add_child(isik)


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	process_priority = 50   # iskelet pozundan sonra


func _boya(sm: ShaderMaterial) -> void:
	var kk: Array = T[tur].get("k", [])
	if renk.size() == 2:
		kk = [Vector3(renk[0].r, renk[0].g, renk[0].b), Vector3(renk[1].r, renk[1].g, renk[1].b)]
	if kk.size() == 2:
		sm.set_shader_parameter("k0", kk[0])
		sm.set_shader_parameter("k1", kk[1])


func _process(dt: float) -> void:
	if c == null or not is_instance_valid(c):
		return
	_t += dt
	_bekle -= dt
	if _bekle > 0.0 and not _bitti:
		return
	if c.has_method("is_dead") and c.is_dead():
		_bitti = true
	if not _bitti and (m == null or not is_instance_valid(m) or m != c.get("model")):
		m = c.get("model")
		yenile(c)
		if m == null:
			return
	_imza_t -= dt
	if _imza_t <= 0.0 and not _bitti:   # canavar örtüsü açılıp kapanınca giysi değişir: desen yeni bedene oturur
		_imza_t = 0.35
		if _imza_al() != _imza:
			yenile(c)
	_guc = move_toward(_guc, 0.0 if _bitti else 1.0, dt * (2.2 if _bitti else 5.0))
	_kabar = move_toward(_kabar, 0.0, dt * 1.5)
	if _bitti and _guc <= 0.0:
		var l := hepsi(c)
		for i in range(l.size() - 1, -1, -1):
			l[i]._sok()
		name = "Eski"
		queue_free()
		if l.size() > 1:
			yenile(c)
		return
	if m == null or not is_instance_valid(m) or not is_instance_valid(m.skel):
		return
	var v: Vector3 = (c.global_position - _son) / maxf(dt, 0.001)
	_son = c.global_position
	_yel = _yel.lerp(v.limit_length(16.0), minf(1.0, dt * 6.0))
	var g3: Transform3D = m.skel.get_global_transform_interpolated()   # ekranda çizilen yer (fizik ara değerlemesi)
	var yer: Vector3 = c.get_global_transform_interpolated().origin
	var ol: float = g3.basis.get_scale().y
	var z: Vector3 = g3.basis.z
	z.y = 0.0
	z = z.normalized() if z.length() > 0.05 else Vector3.BACK
	var yaw := Basis(Vector3.UP.cross(z), Vector3.UP, z).scaled(Vector3.ONE * ol)
	for s: ShaderMaterial in mats:
		s.set_shader_parameter("guc", _guc)
		s.set_shader_parameter("kabar", _kabar)
		s.set_shader_parameter("yel", _yel)
		s.set_shader_parameter("yaw", yaw)
	for q in _tenler:
		CharacterModel.ten_yaz(q[0], "tint", (q[1] as Color).lerp(T[tur]["ten"], _guc))
	if Engine.get_process_frames() - _kare > 1:   # uzaktaki / duran kişide iskelet her kare güncellenmez
		_poz()
	if toplar != null:
		_top_poz(yaw, ol, yer)
	if asa != null:   # şakujō sırtın arkasında, eğik ve yere değmeden süzülür
		asa.global_transform = Transform3D(yaw * Basis(Vector3(0, 0, 1), 0.42) * Basis.from_scale(Vector3.ONE * maxf(0.01, _guc)), yer + yaw * Vector3(0.10, 1.12 + 0.03 * sin(_t * 1.3), -0.34) - _yel * 0.02)
	if isik != null:
		isik.light_energy = _guc * (0.85 + 0.12 * sin(_t * 5.0)) * (1.0 + 2.0 * _kabar)


## İskeletin SON pozu hazır olunca (düz vuruş pozu iskelete sonradan ekleniyor): eteğin bacakları ve hacmin kapsülleri
func _poz() -> void:
	_kare = Engine.get_process_frames()
	if OS.get_thread_caller_id() != OS.get_main_thread_id():
		return   # düşman iskeleti iş parçacığında güncellenir: pozu _process kendisi alır
	if m == null or not is_instance_valid(m) or not is_instance_valid(m.skel) or mats.is_empty():
		return
	var g3: Transform3D = m.skel.get_global_transform_interpolated()
	var ol: float = g3.basis.get_scale().y
	var bc: Array[Vector4] = []
	for q in [["LeftLowerLeg", 0.105], ["LeftFoot", 0.085], ["RightLowerLeg", 0.105], ["RightFoot", 0.085]]:
		var p: Vector3 = g3 * m.skel.get_bone_global_pose(m.skel.find_bone(q[0])).origin
		bc.append(Vector4(p.x, p.y, p.z, float(q[1]) * ol))
	for s: ShaderMaterial in mats:
		s.set_shader_parameter("bacak", bc)
	if hacim != null:
		_hacim_poz(g3, ol)


func _hacim_poz(g3: Transform3D, ol: float) -> void:
	var a: Array[Vector4] = []
	var b: Array[Vector4] = []
	var kutu := AABB((g3 * m.skel.get_bone_global_pose(m.skel.find_bone("Hips"))).origin, Vector3.ZERO)
	for q in LazyFx.g("KapiGorunum").KAPSUL:
		var i: int = m.skel.find_bone(q[0])
		var j: int = m.skel.find_bone(q[1])
		if i < 0 or j < 0:
			continue
		var p0: Vector3 = g3 * m.skel.get_bone_global_pose(i).origin
		var p1: Vector3 = g3 * m.skel.get_bone_global_pose(j).origin
		if q[0] == q[1]:
			p1 += Vector3.UP * 0.12 * ol
		kutu = kutu.expand(p0).expand(p1)
		a.append(Vector4(p0.x, p0.y, p0.z, float(q[2]) * ol))
		b.append(Vector4(p1.x, p1.y, p1.z, 0.0))
	kutu = kutu.grow(0.5 * ol * (1.0 + 0.6 * _kabar))
	kutu.size.y += 0.6 * ol
	hacim.global_transform = Transform3D(Basis.from_scale(kutu.size), kutu.get_center())
	hacim.material_override.set_shader_parameter("ka", a)
	hacim.material_override.set_shader_parameter("kb", b)
	hacim.material_override.set_shader_parameter("olc", ol)


## Topların yeri (yerel): yatay = bel hizasında çevrede döner, sirt = sırtta dönen halka, yay = başın arkasında duran yay
func _top_poz(yaw: Basis, ol: float, yer: Vector3) -> void:
	var q: Array = T[tur]["top"]
	var n: int = q[0]
	for i in n:
		var t: Node3D = toplar.get_child(i)
		var y := Vector3.ZERO
		match String(q[3]):
			"yatay":
				var a := _t * 0.9 + i * TAU / n
				y = Vector3(cos(a) * float(q[2]), 1.02 + 0.10 * sin(a * 2.0 + _t), sin(a) * float(q[2]))
			"sirt":
				var a := _t * 0.55 + i * TAU / n
				y = Vector3(cos(a) * float(q[2]), 1.22 + sin(a) * float(q[2]) * 0.82, -0.40 - 0.03 * sin(_t * 1.7 + i))
			_:
				var a := lerpf(-0.35, PI + 0.35, i / float(n - 1))
				y = Vector3(cos(a) * float(q[2]), 1.32 + sin(a) * float(q[2]) * 0.80 + 0.02 * sin(_t * 1.4 + i * 1.7), -0.46)
		var hedef: Vector3 = yer + yaw * y
		var gc: float = clampf(_guc * 1.6 - i * 0.05, 0.0, 1.0)
		t.global_position = hedef if _t < 0.1 or t.global_position.distance_to(hedef) > 4.0 else t.global_position.lerp(hedef, 0.28)
		t.scale = Vector3.ONE * maxf(0.001, float(q[1]) * ol * gc)


## Rastgele bir arayış topunun yeri (mermi oradan çıkar)
func top_yeri() -> Vector3:
	if toplar == null or not is_instance_valid(toplar) or toplar.get_child_count() == 0:
		return c.global_position + Vector3.UP * 1.5
	return (toplar.get_child(randi() % toplar.get_child_count()) as Node3D).global_position


## Düz vuruş anı
static func vur(kim: Node3D, id: String, i: int) -> void:
	var k = bul(kim)
	if k != null:
		k._kabar = maxf(k._kabar, 0.55 if i >= preload("res://scripts/combat/tai_styles.gd").son(id) else 0.25)
