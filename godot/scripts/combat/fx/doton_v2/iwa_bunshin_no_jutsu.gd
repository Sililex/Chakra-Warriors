extends RefCounted
## Iwa Bunshin no Jutsu v2 (Doton rehberi kart 027, palet D): taş eklemli sağlam kaya klonu.
## Oynanış eskisiyle birebir (DotonFXC.iwa_bunshin_no_jutsu): meşguliyet 0.5; kişinin iki yanında 2.5 m'de birer yem klon
## (pj.decoy, 12 sn, can 4, dumansız), doğduğu yerde ve dağıldığı yerde eski çatlak alanı (2.2 * 1.3 / 2.2 * 1.4, destan ölçeğiyle).
## Görsel: plan/blender/doton/v2/iwa_bunshin_no_jutsu.py → data/fx_iwa_bunshin_no_jutsu.bin.
##   Klonun GERÇEK iskeletine bağlı iri kaya levhaları ayaktan omuza kademeli kilitlenir (baldır → uyluk → kalça → gövde → omuz → kollar);
##   aynı anda bedenin kendisi ayaktan yukarı taşa döner, sonra taş geri çekilir ve yalnız kıyafet kıvrımlarını izleyen koyu kaya
##   gölgeleri kalır. Levhalar arasında eklem boşlukları açık. Dağılırken levhalar ve iri parçalar kendi ağırlığıyla tabana dökülür
##   (parlama / duman yok). Ses: kısa taş oturuşları.

const ID := "iwa_bunshin_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
## [kemik, uç kemiği (boy için), levha, gecikme, ölçek türü]  tür 0: kemik boyu, 1: gövde boyu
const LEVHA := [
	["LeftLowerLeg", "LeftFoot", "tas_kaval", 0.0, 0], ["RightLowerLeg", "RightFoot", "tas_kaval", 0.02, 0],
	["LeftUpperLeg", "LeftLowerLeg", "tas_uyluk", 0.07, 0], ["RightUpperLeg", "RightLowerLeg", "tas_uyluk", 0.09, 0],
	["Hips", "Spine", "tas_kalca", 0.15, 1],
	["UpperChest", "Neck", "tas_govde", 0.21, 2], ["UpperChest", "Neck", "tas_govde", 0.23, 3],
	["LeftUpperArm", "LeftLowerArm", "tas_omuz", 0.27, 4], ["RightUpperArm", "RightLowerArm", "tas_omuz", 0.28, 4],
	["LeftUpperArm", "LeftLowerArm", "tas_pazu", 0.31, 0], ["RightUpperArm", "RightLowerArm", "tas_pazu", 0.32, 0],
	["LeftLowerArm", "LeftHand", "tas_kol", 0.35, 0], ["RightLowerArm", "RightHand", "tas_kol", 0.36, 0],
]

const KAPLA_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.757, 0.588, 0.408);
uniform vec3 c1 : source_color = vec3(0.518, 0.388, 0.286);
uniform vec3 c2 : source_color = vec3(0.271, 0.216, 0.184);
uniform float taban = 0.0;
uniform float dolum = -1.0;    // ayaktan bu boya (m) kadar beden tamamen taş
uniform float kontur = 0.0;    // 1: dolumun üstünde yalnız kıvrım / kenar gölgeleri taş
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float jag = (sin(wp.x * 23.0 + wp.z * 17.0) * 0.5 + 0.5) * 0.05 + sin(wp.x * 7.0 - wp.z * 11.0) * 0.03;
	bool dolu = wp.y - taban < dolum + jag;
	float f = 1.0 - abs(dot(NORMAL, VIEW));
	if (dolu) {
		ALBEDO = c1;
	} else {
		{ hd_k *= (hd_ken((kontur) - (0.0))); hd_k *= (hd_ken((f) - (0.8))); }
		ALBEDO = c2;
	}
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.12 - w, -0.12 + w, nl));
	b = mix(b, c0, smoothstep(0.48 - w, 0.48 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""

static var _sh: Shader


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	for sx in [-1.0, 1.0]:
		var at: Vector3 = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5 * sx)
		_burst_zone(at, 1.3)
		_dogus(at)
		var d = pj.decoy(c, at, 12.0, func(pos):
			_burst_zone(pos, 1.4))
		if d:
			d.set("max_hp", 4.0)
			d.set_meta("no_smoke", true)   # kanon: taş kopya taşa dağılır, duman yok
			if not v.is_empty():
				_kaya(pj, v, d, c.face_dir())
	Sfx.play("earth", c.global_position, 1.1)


## Eski oyun tarafı (birebir): çatlak 2.2 * s, destan ölçeğiyle; 1.5 altı yok
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s * VFX.epic
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


## Doğuş: ayak dibinde kısa yarık izi + alçak iki tonlu zerre (gövde levhaları ayaktan kalkar)
static func _dogus(at: Vector3) -> void:
	O.YI.ekle(at, 1.2, O.YI.YARIK, 6.0)
	if O.kamera_uzak(at) < 35.0:
		var z := O.toz(10, 0.5, Vector3.UP, 60.0, 1.0, 2.5, ["C19668", "846349"], true, 0.6)
		O.sahne().add_child(z)
		z.global_position = at + Vector3.UP * 0.05
		z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)


static func _kaya(pj, v: Dictionary, d: Node3D, ileri: Vector3) -> void:
	var cm = d.get("model")
	if cm == null or not is_instance_valid(cm):
		return
	var sk: Skeleton3D = cm.get("skel")
	# 1) beden kaplaması (gerçek ağ, kabuk yok): ayaktan yukarı taş, sonra yalnız kıvrım gölgeleri
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(KAPLA_SH)
	var m := ShaderMaterial.new()
	m.shader = _sh
	var pal: Array = O.AILE["D"]
	for k in 3:
		m.set_shader_parameter("c%d" % k, Color(pal[k]))
	m.set_shader_parameter("taban", d.global_position.y - 0.05)
	_kapla(cm, m)
	var h := {"cm": cm, "d": d}   # gecikmeli çağrılar silinen klonu doğrudan yakalamaz
	pj.after(0.3, func():
		if is_instance_valid(h["cm"]):
			_kapla(h["cm"], m))   # geç yüklenen parçalar
	var tw := (cm as Node).create_tween()
	tw.tween_method(func(x: float):
		var dd = h["d"]
		if is_instance_valid(dd):
			m.set_shader_parameter("taban", (dd as Node3D).global_position.y - 0.05)
		m.set_shader_parameter("dolum", x), -0.1, 2.3, 0.42)
	tw.tween_interval(0.3)
	tw.tween_callback(func(): m.set_shader_parameter("kontur", 1.0))
	tw.tween_method(func(x: float): m.set_shader_parameter("dolum", x), 2.3, -0.2, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	# 2) gerçek iskelete bağlı levhalar, ayaktan omuza kademeli
	var levhalar: Array = []
	if sk:
		var inv := sk.global_basis.orthonormalized().inverse()
		var fw: Vector3 = (inv * ileri).normalized()
		var hips := sk.find_bone("Hips")
		var neck := sk.find_bone("Neck")
		var govde := 0.5
		if hips >= 0 and neck >= 0:
			govde = sk.get_bone_global_pose(hips).origin.distance_to(sk.get_bone_global_pose(neck).origin)
		var mat := O.tas("D")
		var ses := 0
		for e in LEVHA:
			var bi := _kemik(sk, String(e[0]))
			var ui := _kemik(sk, String(e[1]))
			if bi < 0 or ui < 0:
				continue
			var tb := sk.get_bone_global_pose(bi)
			var y := sk.get_bone_global_pose(ui).origin - tb.origin
			var L := y.length()
			if L < 0.01:
				continue
			y /= L
			var tur: int = e[4]
			var z := (fw - y * fw.dot(y))
			if tur == 4:   # omuz kapağı yukarı bakar
				y = (inv * Vector3.UP).normalized()
				z = (fw - y * fw.dot(y))
			z = z.normalized() if z.length() > 0.01 else Vector3.BACK
			if tur == 3:   # sırt levhası
				z = -z
			var x := y.cross(z).normalized()
			var ls := L
			var rs := L
			var kay := Vector3.ZERO
			match tur:
				1:
					ls = govde * 0.45
					rs = govde * 0.42
					kay = -y * govde * 0.12
				2, 3:
					ls = govde * 0.62
					rs = govde * 0.3
					kay = -y * govde * 0.35
				4:
					ls = govde * 0.38
					rs = govde * 0.32
					kay = y * 0.01
			var hedef := Transform3D(Basis(x * rs, y * ls, z * rs), tb.origin + kay)
			var ba := BoneAttachment3D.new()
			ba.bone_name = sk.get_bone_name(bi)
			sk.add_child(ba)
			var lv := O.mi(v, String(e[2]), mat, {}, false)
			ba.add_child(lv)
			var yerel := tb.affine_inverse() * hedef
			lv.transform = yerel
			lv.scale = Vector3.ONE * 0.001
			levhalar.append(lv)
			var gec: float = e[3]
			var tl := lv.create_tween()
			tl.tween_interval(gec)
			tl.tween_method(func(u: float):
				var s := u / 0.6 * 1.08 if u < 0.6 else lerpf(1.08, 1.0, (u - 0.6) / 0.4)
				lv.transform = Transform3D(yerel.basis * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), yerel.origin), 0.0, 1.0, 0.11)
			if ses < 4 and int(gec * 100) % 7 == 0:
				ses += 1
				pj.after(gec, func():
					var dd = h["d"]
					if is_instance_valid(dd):
						Sfx.play("earth", (dd as Node3D).global_position, 1.7, 0.18))
	# 3) dağılış: levhalar ve iri parçalar kendi ağırlığıyla tabana dökülür
	# (çocuklar klondan önce ağaçtan çıktığı için) levhaların son dünya dönüşümü her karede ayrı bir izleyicide tutulur;
	# klon dağılınca (vurulma ya da süre) bu son hâlden dökülür.
	var izci := Node.new()
	O.sahne().add_child(izci)
	var dw: WeakRef = weakref(d)
	var son := {"dok": [], "p": d.global_position, "bitti": false}
	O.surec(izci, 12.6, func(_x: float):
		if son["bitti"]:
			return
		var x2 = dw.get_ref()
		if x2 != null and is_instance_valid(x2) and (x2 as Node).is_inside_tree():
			var dok: Array = []
			for lv in levhalar:
				if is_instance_valid(lv) and (lv as Node3D).is_inside_tree():
					dok.append([0, (lv as Node3D).global_transform, (lv as MeshInstance3D).mesh])
			son["dok"] = dok
			son["p"] = (x2 as Node3D).global_position
		else:
			son["bitti"] = true
			_dokul(v, son["dok"], son["p"]))

static func _kemik(sk: Skeleton3D, ad: String) -> int:
	var i := sk.find_bone(ad)
	if i < 0 and ad == "UpperChest":
		i = sk.find_bone("Chest")
	if i < 0 and ad == "UpperChest":
		i = sk.find_bone("Spine")
	return i


static func _kapla(cm: Node, m: Material) -> void:
	for mi in cm.find_children("*", "MeshInstance3D", true, false):
		var g: MeshInstance3D = mi
		if g.material_overlay != null or not g.visible:
			continue
		var nm := String(g.name).to_lower()
		if nm.contains("hair") or nm.contains("sac") or nm.contains("eye") or nm.contains("goz"):
			continue
		var am := g.get_active_material(0)
		if am is BaseMaterial3D and (am as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue   # saç / kirpik kartları: taş kaplama kartın saydam kısmını boyamasın
		var p := g.get_parent()
		var bagli := false
		while p != null and p != cm:
			if p is BoneAttachment3D:
				bagli = true
				break
			p = p.get_parent()
		if not bagli:
			g.material_overlay = m


static func _dokul(v: Dictionary, dok: Array, p: Vector3) -> void:
	var sahne := O.sahne()
	if sahne == null:
		return
	var uzak := O.kamera_uzak(p)
	var mat := O.tas("D")
	var parcalar: Array = []
	for e in dok:
		var lv := MeshInstance3D.new()
		lv.mesh = e[2]
		lv.material_override = mat
		sahne.add_child(lv)
		lv.global_transform = e[1]
		parcalar.append(lv)
	if uzak < 40.0:
		for i in 3:
			var pc := O.mi(v, "tas_parca%d" % i, mat, {}, false)
			sahne.add_child(pc)
			pc.global_position = p + Vector3(randf_range(-0.2, 0.2), randf_range(0.7, 1.5), randf_range(-0.2, 0.2))
			pc.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			pc.scale = Vector3.ONE * randf_range(0.9, 1.3)
			parcalar.append(pc)
		var z := O.toz(12, 0.4, Vector3.UP, 80.0, 0.8, 2.2, ["C19668", "846349"], true, 0.7)
		sahne.add_child(z)
		z.global_position = Game.jutsu_floor_at(p) + Vector3.UP * 0.15
		z.get_tree().create_timer(1.0).timeout.connect(z.queue_free)
	for n in parcalar:
		var lv: MeshInstance3D = n
		var p0 := lv.global_position
		var b0 := lv.global_basis
		var yer := Game.jutsu_floor_at(p0).y + 0.05
		var hiz := Vector3(p0.x - p.x, 0.0, p0.z - p.z).normalized() * randf_range(0.3, 1.1) + Vector3.UP * randf_range(0.0, 0.8)
		var eks := Vector3(randf_range(-1, 1), randf_range(-0.3, 0.3), randf_range(-1, 1)).normalized()
		var donus := randf_range(2.0, 5.0)
		O.surec(lv, 1.9, func(x: float):
			var q := p0 + hiz * x + Vector3(0, -9.0 * x * x, 0)
			var tx := x
			if q.y < yer:
				q.y = yer
				tx = minf(x, sqrt(maxf(0.0, (p0.y - yer)) / 9.0) + 0.05)
			lv.global_position = q
			lv.global_basis = Basis(eks, donus * tx) * b0
			lv.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 0.7, 0.0, 1.0)))
	Sfx.play("earth", p, 1.3, 0.6)
