extends RefCounted
## Doton: Kage Bunshin v2 (Doton rehberi kart 039, palet D): katmanlı sıkıştırılmış topraktan gölge klonu.
## Oynanış eskisiyle birebir (DotonFXC.kage_bunshin): meşguliyet 0.5; atanın 2.5 m yanında yarık bölgesi (1.3, destan ölçekli);
## 0.3 sn sonra (ata yaşıyorsa) mevcut yem kopya (12 sn, can 3, dumansız) doğar; kopya dağılınca yarık bölgesi (1.6) + toprak yığını.
## Görsel (plan/blender/doton/v2/doton_kage_bunshin.py): kopyanın ayak izinden üç ince tortu şeridi sarmal yukarı çekilir, tabakalı
## toprak sütunu yükselir (0.26 sn) ve kendi ağırlığıyla yayvanlaşıp çöker; kopyanın gerçek bedeni (ikinci karakter yok) yatay toprak
## tabakalarıyla kaplı doğar, tabakalar giysi kıvrımlarını izleyerek baştan ayağa süzülür (0.9 sn). Dağılınca kalın tabakalar yatay
## kırılıp üst üste yığılır; toz az.

const ID := "doton_kage_bunshin"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği (epic) okunur

## kopya bedenine tabakalı toprak kaplaması: "drain" sınırının altı toprak; tabakalar zamanla aşağı kayar (giysi kıvrımını izler)
const KAT_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.757, 0.588, 0.408);
uniform vec3 c1 : source_color = vec3(0.518, 0.388, 0.286);
uniform vec3 c2 : source_color = vec3(0.271, 0.216, 0.184);
uniform float drain = 2.3;
uniform float kay = 0.0;
varying vec3 lp;
varying vec3 wn;
void vertex() {
	float s = max(length(MODEL_MATRIX[0].xyz), 0.0001);
	lp = VERTEX * s;
	VERTEX += NORMAL * 0.004 / s;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float dal = sin(lp.x * 17.0 + lp.z * 11.0) * 0.03;
	{ hd_k *= (hd_ken((drain + dal) - (lp.y))); }
	// yatay tabakalar: yüzey eğimi (giysi kıvrımı) tabaka çizgisini büker; tabaka kalınlığı 9 cm, aralarında ince koyu derz
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float y = lp.y + kay + n.y * 0.05 + sin(lp.x * 6.0 + lp.z * 5.0) * 0.012;
	float f = fract(y / 0.09);
	float w = max(fwidth(y / 0.09), 1e-4);
	float derz = 1.0 - smoothstep(0.08 - w, 0.08 + w, f);
	float kat = floor(y / 0.09);
	float ton = fract(sin(kat * 12.9898) * 43758.5453);
	vec3 col = mix(c1, c0, ke_ad(0.62, ton) * 0.45);
	col = mix(col, c2, derz * 0.85);
	float bw = max(fwidth(lp.y), 1e-4);
	col = mix(col, c2, 1.0 - smoothstep(0.03 - bw, 0.03 + bw, drain + dal - lp.y));
	ALBEDO = col;
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, c0, smoothstep(0.5 - w, 0.5 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""
static var _sh: Shader = null


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	_burst_zone(at, 1.3)
	if not v.is_empty():
		_sutun(v, at)
		_serit(v, at)
	O.YI.ekle(at, 1.3, O.YI.YARIK, 2.4)
	var H := {"c": c}   # sonradan çalışan iş düğümü sözlükten alır
	pj.after(0.3, func():
		var cc = H["c"]
		if is_instance_valid(cc) and pj.live(cc):
			var d = pj.decoy(cc, at, 12.0, func(pos):
				_burst_zone(pos, 1.6)
				if not v.is_empty():
					_yigin(v, pos))
			if d:
				d.set("max_hp", 3.0)
				d.set_meta("no_smoke", true)   # toprak kopya toprağa çöker, duman yok
				var cm = d.get("model")
				if cm and is_instance_valid(cm) and (cm as Node).is_inside_tree():
					_kapla(cm))
	Sfx.play("earth", at, 1.1)
	Sfx.play("step_dirt", at, 0.7, 0.8)   # sıkışan kuru toprak


## Eski yarık bölgesi (DotonFXC._burst_zone / _zone birebir)
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s * VX.epic
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


## Tabakalı sütun: 0.26 sn'de yerden çıkar (hafif aşar), 0.06 sn durur, 0.45 sn'de yayvanlaşıp çöker (toprak: esner, kaya değil)
static func _sutun(v: Dictionary, at: Vector3) -> void:
	var col := O.mi(v, "toprak_kolon", O.tas("D"), {}, true)
	O.sahne().add_child(col)
	col.global_position = at - Vector3.UP * 2.2
	col.rotation.y = randf() * TAU
	O.surec(col, 0.78, func(x: float):
		var u := clampf(x / 0.26, 0.0, 1.0)
		var e := 1.0 + 2.2 * pow(u - 1.0, 3.0) + 1.2 * pow(u - 1.0, 2.0)
		var s := clampf((x - 0.32) / 0.45, 0.0, 1.0)
		var s2 := s * s
		col.global_position = at - Vector3.UP * 2.2 * (1.0 - e)
		col.scale = Vector3(1.0 + 0.6 * s2, 1.0 - 0.94 * s2, 1.0 + 0.6 * s2)
		col.set_instance_shader_parameter("titre", 0.01 if x < 0.3 else 0.0)
		col.set_instance_shader_parameter("sonum", clampf((s - 0.6) / 0.4, 0.0, 1.0)))
	if O.kamera_uzak(at) < 35.0:
		var tz := O.toz(6, 0.6, Vector3.UP, 70.0, 0.6, 1.6, ["C19668", "6E5444"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = at + Vector3.UP * 0.05
		tz.emitting = true
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)


## Ayak izinden üç ince tortu şeridi sarmal yukarı çekilir (alttan üste görünür olur), sonra yukarıdan aşağı çözülür
static func _serit(v: Dictionary, at: Vector3) -> void:
	if O.kamera_uzak(at) > 40.0:
		return
	for i in 3:
		var s := O.mi(v, "tortu_serit%d" % i, O.tas("D"), {"sonum": 1.0}, false)
		O.sahne().add_child(s)
		s.global_position = at
		var r0 := randf() * TAU
		s.rotation.y = r0
		O.surec(s, 1.1, func(x: float):
			var u := clampf((x - i * 0.04) / 0.3, 0.0, 1.0)
			var b := clampf((x - 0.7) / 0.4, 0.0, 1.0)
			s.set_instance_shader_parameter("sonum", maxf(1.0 - u, b))
			s.rotation.y = r0 + x * 2.4)


## Kopyanın kendi bedenine tabaka kaplaması: 0.15 sn bekler, 0.9 sn'de baştan ayağa süzülür, sonra kalkar
static func _kapla(cm: Node) -> void:
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(KAT_SH)
	var m := ShaderMaterial.new()
	m.shader = _sh
	m.set_shader_parameter("drain", 2.3)
	var list := []
	for mi in cm.find_children("*", "MeshInstance3D", true, false):
		var g: MeshInstance3D = mi
		if g.material_overlay != null or not g.visible or _ekli(g, cm):
			continue
		g.material_overlay = m
		list.append(weakref(g))
	if list.is_empty():
		return
	var tw := cm.create_tween()
	tw.tween_interval(0.15)
	tw.tween_method(func(u: float):
		m.set_shader_parameter("drain", lerpf(2.3, -0.3, u * u))
		m.set_shader_parameter("kay", -u * 0.35), 0.0, 1.0, 0.9)
	tw.tween_callback(func():
		for w in list:
			var x = w.get_ref()
			if x != null and is_instance_valid(x) and x.material_overlay == m:
				x.material_overlay = null)


static func _ekli(n: Node, mdl: Node) -> bool:
	var p := n.get_parent()
	while p != null and p != mdl:
		if p is BoneAttachment3D:
			return true
		p = p.get_parent()
	return false


## Dağılma: dört kalın tabaka kopyanın boyundan düşüp yatay kırılarak üst üste yığılır (0.28 sn), 1.4 sn durur, 1 sn'de toprağa iner
static func _yigin(v: Dictionary, pos: Vector3) -> void:
	var g := Game.jutsu_floor_at(pos)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	kok.rotation.y = randf() * TAU
	var mat := O.tas("D")
	var parca := []
	var yuk := 0.0
	for i in 4:
		var t := O.mi(v, "tas_tabaka%d" % i, mat, {}, i == 0)
		kok.add_child(t)
		var hedef := Vector3(randf_range(-0.12, 0.12), yuk, randf_range(-0.12, 0.12))
		yuk += 0.2 - i * 0.01
		var bas := Vector3(hedef.x * 2.5, 0.35 + i * 0.42, hedef.z * 2.5)
		t.position = bas
		t.rotation = Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25))
		parca.append([t, bas, hedef, t.rotation, Vector3(0, t.rotation.y, 0), (3 - i) * 0.03])
	var ses := {"oldu": false}
	O.surec(kok, 2.7, func(x: float):
		for e in parca:
			var t: MeshInstance3D = e[0]
			var gec: float = e[5]
			var u := clampf((x - gec) / 0.28, 0.0, 1.0)
			t.position = (e[1] as Vector3).lerp(e[2], u * u)
			t.rotation = (e[3] as Vector3).lerp(e[4], u)
			t.set_instance_shader_parameter("titre", 0.012 if u >= 1.0 and x < gec + 0.36 else 0.0)
			var s := clampf((x - 1.7) / 1.0, 0.0, 1.0)
			t.set_instance_shader_parameter("sonum", s * 0.8)
		kok.global_position = g - Vector3.UP * 0.75 * pow(clampf((x - 1.7) / 1.0, 0.0, 1.0), 2.0)
		if x > 0.28 and not ses["oldu"]:
			ses["oldu"] = true
			Sfx.play("step_dirt", g, 0.55, 0.9))
	if O.kamera_uzak(g) < 35.0:
		var tz := O.toz(8, 0.5, Vector3.UP, 80.0, 0.8, 2.2, ["C19668", "6E5444"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.3
		tz.emitting = true
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
