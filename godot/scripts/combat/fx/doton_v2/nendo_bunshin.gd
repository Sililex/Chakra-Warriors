extends RefCounted
## Nendo Bunshin v2 (Doton rehberi kart 004): içten çatlayan patlayıcı kil klonu.
## Oynanış eskisiyle birebir (DotonFXD.nendo_bunshin): meşguliyet 0.5; yanda 2.5 m'de yem klon (10 sn); 0.2 sn'de bir 2 m içinde düşman
## varsa klon söner; sönünce (yaklaşma ya da süre bitişi) 4 m patlama: hasar 1.4, itme 14, fırlatma 6, ağır, bakuton.
## Görsel: plan/blender/doton/v2/nendo_bunshin.py -> data/fx_nendo_bunshin.bin. Yanda soluk kil iki omuz halinde kabarır; klonun
## bedeni önce kil kaplıdır, kil yukarıdan aşağı süzülür, ayaktan damlar. Patlamada kil kabuk dilimlerinin kenarında kısa sıcak yarık
## yanar (0.06 sn), kabuk içten dışa açılır, ince kil pulları saçılır. İkinci karakter üretilmez (klon mevcut yem klon).

const ID := "nendo_bunshin"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")

const KAPLAMA_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.953, 0.929, 0.827);
uniform vec3 c1 : source_color = vec3(0.851, 0.784, 0.647);
uniform vec3 c2 : source_color = vec3(0.557, 0.471, 0.373);
uniform float kes = 100.0;   // bu dünya yüksekliğinin üstünde kil süzülmüş (görünmez)
varying float wy;
void vertex() {
	wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	VERTEX += NORMAL * 0.006;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = kes - wy;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	ALBEDO = c1;
	ROUGHNESS = 1.0;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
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
	var at = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	if not v.is_empty():
		_kutle(v, at, c.face_dir())
	var d = pj.decoy(c, at, 10.0, func(pos):
		if not v.is_empty():
			_patla(v, pos)
		pj.hit(c, pos + Vector3.UP, 4.0, pj.inf(c, "nendo_bunshin", 1.4, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "bakuton"})))
	if d:
		pj.after(0.05, func():
			if not is_instance_valid(d) or v.is_empty():
				return
			_kapla(v, d))
		var W := {"d": weakref(d), "c": weakref(c)}   # gecikmeli adım silinen klonu doğrudan yakalamasın
		pj.every(10.0, 0.2, func(_i, _k):
			var d2 = W["d"].get_ref()
			var c2 = W["c"].get_ref()
			if is_instance_valid(d2) and is_instance_valid(c2) and not pj.enemies_near(c2, d2.global_position, 2.0).is_empty():
				d2.queue_free(), Callable())
	Sfx.play("poof", at, 1.0)


## Yanda yerden iki omuz halinde kabaran soluk kil kütlesi (0.3 sn), sonra klonun içine erir (0.35 sn)
static func _kutle(v: Dictionary, at: Vector3, fd: Vector3) -> void:
	var k := O.mi(v, "kil_omuz", O.tas("K"))
	O.sahne().add_child(k)
	k.global_position = at
	k.rotation.y = atan2(fd.x, fd.z)
	O.surec(k, 0.7, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var c1 := 1.70158
		var bk := 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
		k.scale = Vector3(1.0 - 0.25 * u, maxf(0.05, bk) * 1.15, 1.0 - 0.25 * u)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.35, 0.0, 1.0)))
	Sfx.play("earth", at, 1.5, 0.4)


## Kil kaplaması: klonun bütün parçaları önce kil; 0.35 sn sonra kil yukarıdan aşağı süzülür (0.8 sn), ayaktan damlar
static func _kapla(v: Dictionary, d: Node3D) -> void:
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(KAPLAMA_SH)
	var ov := ShaderMaterial.new()
	ov.shader = _sh
	var y0: float = d.global_position.y
	ov.set_shader_parameter("kes", y0 + 2.4)
	var meshes = d.find_children("*", "MeshInstance3D", true, false)
	for mi in meshes:
		if mi.material_overlay == null:
			mi.material_overlay = ov
	var tw := d.create_tween()
	tw.tween_interval(0.35)
	tw.tween_method(func(u: float):
		ov.set_shader_parameter("kes", y0 + 2.4 - 2.6 * u), 0.0, 1.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		for mi in meshes:
			if is_instance_valid(mi) and mi.material_overlay == ov:
				mi.material_overlay = null)
	if O.kamera_uzak(d.global_position) > 35.0:
		return
	var K := O.tas("K")
	for i in 6:
		var dm := O.mi(v, "damla", K)
		O.sahne().add_child(dm)
		var p0: Vector3 = d.global_position + Vector3(randf_range(-0.25, 0.25), randf_range(0.5, 1.0), randf_range(-0.25, 0.25))
		var zemin := Game.jutsu_floor_at(p0).y
		var gec := 0.35 + i * 0.12
		dm.global_position = p0
		dm.scale = Vector3.ONE * 0.01
		O.surec(dm, gec + 0.9, func(x: float):
			var t := x - gec
			if t < 0.0:
				return
			var y := p0.y - 0.5 * 12.0 * t * t
			var yer := y <= zemin
			dm.global_position = Vector3(p0.x, maxf(y, zemin), p0.z)
			dm.scale = Vector3(1.6, 0.35, 1.6) if yer else Vector3(0.9, 1.2, 0.9)
			dm.set_instance_shader_parameter("sonum", clampf((t - 0.5) / 0.4, 0.0, 1.0)))


## Patlama: kabuk (klon boyu) sıcak yarıkla tutuşur, içten dışa açılır; pullar, kırıntı, kısa sıcak ışık, tek patlama
static func _patla(v: Dictionary, pos: Vector3) -> void:
	var uzak := O.kamera_uzak(pos)
	var K := O.tas("K")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos
	var dilim: Array = []
	for i in 6:
		var pv := Node3D.new()
		kok.add_child(pv)
		var m := O.mi(v, "kabuk%d" % i, K, {"kizar": 0.0})
		pv.add_child(m)
		var a := (i + 0.5) / 6.0 * TAU
		# Blender açısı a (XY) -> oyunda dışa yön (cos a, 0, -sin a)
		dilim.append([pv, m, Vector3(cos(a), 0, -sin(a)), randf_range(0.8, 1.2)])
	var l := O.isik(kok, 0.0, 9.0, Color(1.0, 0.78, 0.55))
	if l:
		l.position = Vector3.UP
	O.surec(kok, 0.9, func(x: float):
		var sic := clampf(x / 0.06, 0.0, 1.0)
		var ac := clampf((x - 0.06) / 0.3, 0.0, 1.0)
		ac = 1.0 - (1.0 - ac) * (1.0 - ac)
		for e in dilim:
			var pv: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var dv: Vector3 = e[2]
			var k: float = e[3]
			var eks := dv.cross(Vector3.UP).normalized()
			pv.basis = Basis(eks, -1.4 * ac * k)
			pv.position = dv * 1.6 * ac * k + Vector3.UP * (2.0 * ac - 2.4 * ac * ac) * k
			m.set_instance_shader_parameter("kizar", sic * (1.0 - clampf((x - 0.15) / 0.25, 0.0, 1.0)))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.45, 0.0, 1.0))
		if l:
			l.light_energy = 7.0 * sic * (1.0 - clampf((x - 0.06) / 0.3, 0.0, 1.0)))
	# ince kil pulları + kırıntı
	if uzak < 50.0:
		var tz := O.toz(26 if uzak < 20.0 else 10, 0.4, Vector3.UP, 180.0, 6.0, 13.0, ["F3EDD3", "C9B994"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = pos + Vector3.UP
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	if uzak < 35.0:
		for i in 10:
			var pl := O.mi(v, "tas_pul%d" % (i % 3), K)
			O.sahne().add_child(pl)
			var p0: Vector3 = pos + Vector3.UP * randf_range(0.6, 1.5)
			var a := randf() * TAU
			var vel := Vector3(cos(a), randf_range(0.3, 1.0), sin(a)).normalized() * randf_range(5.0, 10.0)
			var zemin := Game.jutsu_floor_at(p0).y
			var don := Vector3(randf_range(-12, 12), randf_range(-12, 12), randf_range(-12, 12))
			O.surec(pl, 1.3, func(x: float):
				var y := p0.y + vel.y * x - 9.0 * x * x
				pl.global_position = Vector3(p0.x + vel.x * x * 0.8, maxf(y, zemin + 0.02), p0.z + vel.z * x * 0.8)
				if y > zemin:
					pl.rotation = don * x
				pl.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.4, 0.0, 1.0)))
	O.YI.ekle(pos, 3.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	O.YI.ekle(pos, 1.6, O.YI.YARIK, 6.0)
	Sfx.play("clink", pos, 1.6, 0.4)   # seramik tıkı
	Sfx.play("boom", pos, 1.05, 0.9)   # tek patlama
