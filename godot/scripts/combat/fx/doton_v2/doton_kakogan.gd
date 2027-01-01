extends RefCounted
## Doton: Kakōgan v2 (Doton rehberi kart 029, palet A): parlatılmış sert taş yüzeyi.
## Oynanış eskisiyle birebir (DotonFXC.kakogan, klan işleyicisinden): oyuncuda 15 sn "kakogan" etkisi (yakın dövüş ×1.3), taş sesi.
## Görsel: plan/blender/doton/v2/doton_kakogan.py → data/fx_doton_kakogan.bin. İki yumruk GERÇEK el kemiğine bağlı, az sayıda geniş
## düzlemli cilalı sert taşla kaplanır (bilek kuşağı → kabuk → boğum sırtı sırayla oturur, köşeler netleşir). Tek geniş, mat yansıma
## eğim boyunca kayar (metal / plastik ayna parlaklığı yok, gölgeler koyu kalır). Vuruşta (el hızı) boğum hizasında kısa açık çizgi
## belirip eski parlaklığa döner. 15 sn sonra parçalar dökülür. Yeniden kullanımda eski kaplama kaldırılır (katman çoğalmaz);
## karakterin kendi malzemesine dokunulmaz.

const ID := "doton_kakogan"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const SURE := 15.0

const CILA_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.671, 0.698, 0.725);
uniform vec3 c1 : source_color = vec3(0.396, 0.404, 0.475);
uniform vec3 c2 : source_color = vec3(0.188, 0.188, 0.224);
instance uniform float sonum = 0.0;
instance uniform float kay = 0.0;      // tek geniş yansımanın eğim boyunca yeri (birim boy)
instance uniform float cizgi = 0.0;    // vuruş çizgisi (0-1)
instance uniform float evre = 0.0;
varying vec4 vc;
varying vec3 lp;
void vertex() {
	vc = COLOR;
	lp = VERTEX;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.02;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
		ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
		
	}
	float w = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.08);
	float sirt = smoothstep(0.62 - w, 0.62 + w, vc.g);
	ALBEDO = mix(c1, c0, sirt * 0.5);
	float e = lp.y + 0.45 * lp.x;
	float ew = max(fwidth(e), 1e-4);
	float hl = 1.0 - smoothstep(0.13 - ew, 0.13 + ew, abs(e - kay));
	ALBEDO = mix(ALBEDO, c0 * 1.1, hl * 0.6);
	float cw = max(fwidth(lp.y), 1e-4);
	float cz = 1.0 - smoothstep(0.035 - cw, 0.035 + cw, abs(lp.y - 0.9));
	ALBEDO += vec3(0.95, 0.92, 0.85) * cz * cizgi * 0.7;
	ROUGHNESS = 1.0;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, c0, smoothstep(0.5 - w, 0.5 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""

static var _mat: ShaderMaterial


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if not v.is_empty():
		_kaldir(c)
		var liste: Array = []
		for sag in [true, false]:
			var ba = _kapla(pj, v, c, sag)
			if ba:
				liste.append(weakref(ba))
		c.set_meta("kakogan_v2", liste)
	# oynanış (klan işleyicisinden birebir)
	if c is Player:
		Buffs.add("kakogan", 15.0, {"melee": 1.3})
	Sfx.play("earth", c.global_position, 1.3)
	Sfx.play("earth", c.global_position, 2.1, 0.25)   # kuru bileme


static func _malzeme() -> ShaderMaterial:
	if _mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(CILA_SH)
		_mat = ShaderMaterial.new()
		_mat.shader = sh
		var pal: Array = O.AILE["A"]
		for k in 3:
			_mat.set_shader_parameter("c%d" % k, Color(pal[k]))
	return _mat


## Önceki kaplama (yeniden kullanım): dökülmeden hemen kaldırılır, katman çoğalmaz
static func _kaldir(c: Node3D) -> void:
	if not c.has_meta("kakogan_v2"):
		return
	for w in c.get_meta("kakogan_v2"):
		var x = (w as WeakRef).get_ref()
		if x != null and is_instance_valid(x):
			x.queue_free()
	c.remove_meta("kakogan_v2")


static func _kapla(_pj, v: Dictionary, c: Node3D, sag: bool) -> Node3D:
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.skel == null:
		return null
	var sk: Skeleton3D = m.skel
	var on := "Right" if sag else "Left"
	var hi := sk.find_bone(on + "Hand")
	if hi < 0:
		return null
	var tb := sk.get_bone_global_pose(hi)
	var y := Vector3.ZERO
	var mi_ := sk.find_bone(on + "MiddleProximal")
	if mi_ >= 0:
		y = (sk.get_bone_global_pose(mi_).origin - tb.origin) * 2.0
	else:
		var li := sk.find_bone(on + "LowerArm")
		y = (tb.origin - sk.get_bone_global_pose(li).origin) * 0.6 if li >= 0 else Vector3(0, -0.17, 0)
	var L := y.length()
	if L < 0.01:
		return null
	y /= L
	var fw: Vector3 = (sk.global_basis.orthonormalized().inverse() * c.face_dir()).normalized()
	var z := fw - y * fw.dot(y)
	z = z.normalized() if z.length() > 0.01 else y.cross(Vector3.RIGHT).normalized()
	var x := y.cross(z).normalized()
	var rs := L * 0.55
	var yerel := tb.affine_inverse() * Transform3D(Basis(x * rs, y * L, z * rs), tb.origin - y * L * 0.05)
	var ba := BoneAttachment3D.new()
	ba.bone_name = sk.get_bone_name(hi)
	sk.add_child(ba)
	var kok := Node3D.new()
	ba.add_child(kok)
	kok.transform = yerel
	var mat := _malzeme()
	var parcalar: Array = []
	var gec := {"tas_bilek0": 0.0, "tas_bilek1": 0.05, "tas_bilek2": 0.1, "tas_eldiven": 0.12, "tas_mafsal": 0.32}
	for ad in gec:
		var p := O.mi(v, ad, mat, {}, false)
		kok.add_child(p)
		p.scale = Vector3.ONE * 0.001
		parcalar.append([p, float(gec[ad])])
	var el := {"son": Vector3.ZERO, "ilk": true, "cz": 0.0, "bek": 0.0, "dokul": false}
	var kok_kutu := [kok]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(ba, SURE, func(t: float):
		var kok_can = VFX.canli(kok_kutu)
		if not is_instance_valid(kok_can):
			return
		# oturuş: her parça 0.16 sn'de geniş yüzleri düzleşerek oturur (önce basık, sonra tam)
		for e in parcalar:
			var pp: MeshInstance3D = e[0]
			var u := clampf((t - float(e[1])) / 0.16, 0.0, 1.0)
			u = 1.0 - pow(1.0 - u, 3.0)
			pp.scale = Vector3(maxf(0.001, u * (1.0 + 0.15 * (1.0 - u))), maxf(0.001, u * u), maxf(0.001, u * (1.0 + 0.15 * (1.0 - u))))
			pp.set_instance_shader_parameter("kay", fposmod(t * 0.45, 1.8) - 0.4)
		# vuruş: el hızı (gerçek kemik) eşiği aşınca kısa açık çizgi
		var hp = kok_can.global_position
		var dt := maxf(1e-3, kok_can.get_process_delta_time())
		if not el["ilk"]:
			var hiz = (hp - (el["son"] as Vector3)).length() / dt
			if hiz > 6.0 and t > 0.5 and t - float(el["bek"]) > 0.3:
				el["bek"] = t
				el["cz"] = 1.0
		el["ilk"] = false
		el["son"] = hp
		el["cz"] = maxf(0.0, float(el["cz"]) - dt / 0.15)
		for e in parcalar:
			(e[0] as GeometryInstance3D).set_instance_shader_parameter("cizgi", el["cz"])
		if t >= SURE - 0.05 and not el["dokul"]:
			el["dokul"] = true
			_dokul(parcalar))
	return ba


## Süre bitti: parçalar elden ayrılıp kendi ağırlığıyla düşer ve söner (karakterin malzemesi hiç değişmedi)
static func _dokul(parcalar: Array) -> void:
	var sahne := O.sahne()
	if sahne == null:
		return
	var mat := _malzeme()
	for e in parcalar:
		var src: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
		if not is_instance_valid(src) or not src.is_inside_tree():
			continue
		var p := MeshInstance3D.new()
		p.mesh = src.mesh
		p.material_override = mat
		sahne.add_child(p)
		p.global_transform = src.global_transform
		var p0 := p.global_position
		var b0 := p.global_basis
		var yer := Game.jutsu_floor_at(p0).y + 0.03
		var hiz := Vector3(randf_range(-0.6, 0.6), randf_range(0.2, 0.9), randf_range(-0.6, 0.6))
		var eks := Vector3(randf_range(-1, 1), 0.2, randf_range(-1, 1)).normalized()
		O.surec(p, 1.4, func(x: float):
			var q := p0 + hiz * x + Vector3(0, -9.0 * x * x, 0)
			if q.y < yer:
				q.y = yer
			else:
				p.global_basis = Basis(eks, 4.0 * x) * b0
			p.global_position = q
			p.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.6, 0.0, 1.0)))
	if not parcalar.is_empty() and is_instance_valid(parcalar[0][0]):
		Sfx.play("earth", (parcalar[0][0] as Node3D).global_position, 1.8, 0.25)
