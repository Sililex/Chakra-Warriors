extends RefCounted
## Kanchi Suikyū v2 (Suiton rehberi kart 023, palet B): uzak görüş sağlayan sakin su merceği.
## Oynanış eskisiyle birebir (suiton_g9.kanchi_suikyu + arcane_fx algı ölçüsü): algı yarıçapı / süresi tekniğin kademesinden
## (Combat.start_sensing), işaret yalnız oyuncuda ve yalnız gerçekten algılanan rakiplerde, küre 2.8 sn, 0.6 sn'de yer dalgası.
## Görsel: plan/blender/suiton/v2/kanchi_suikyu.py → data/fx_kanchi_suikyu.bin. Önce ince ekvator, sonra berrak küre (kameraya bakan
## ortası kesik: iç yüzey temiz kalır, yalnız kenar + alt yavaş akış görünür; yakında küçük kırılma), bitişte küre avuca tek damla olup çekilir.

const ID := "kanchi_suikyu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

## Mercek: ortak su bantları + kameraya bakan ortası kesik (alfa kesme), alt %30 dolu (sakin alt su)
const MERCEK_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.357, 0.682, 0.8);
uniform vec3 c1 : source_color = vec3(0.725, 0.957, 1.0);
uniform vec3 c2 : source_color = vec3(0.949, 0.78, 0.878);
instance uniform float sonum = 0.0;
instance uniform float acik = 0.62;   // kameraya bakan ortanın kesilme eşiği (büyüdükçe daha az kesilir)
varying float vr;
void vertex() {
	vr = COLOR.r;
	VERTEX += NORMAL * sin(TIME * 2.3 + VERTEX.y * 18.0) * 0.004;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float yuz = dot(NORMAL, VIEW);
	float alt = hd_sm(0.34, 0.26, vr);          // alt su: dolu
	float kes = ke_ad(acik, yuz) * (1.0 - alt);
	{ hd_k *= (hd_ken((0.5) - (kes))); hd_k *= (hd_ken((1.0 - sonum) - (vr))); }
	float kenar = 1.0 - yuz;
	float w = max(fwidth(kenar), 1e-3);
	float dar = smoothstep(0.86 - w, 0.86 + w, kenar);   // yalnız dar açıda gökkuşağı kenarı
	ALBEDO = mix(mix(c1, c0, alt * 0.6), c2, dar);
	ROUGHNESS = 0.5;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c0, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, vec3(1.0), 0.35 * smoothstep(0.7 - w, 0.7 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""
static var _mercek: ShaderMaterial = null


static func _mercek_mat() -> ShaderMaterial:
	if _mercek == null:
		var sh := Shader.new()
		sh.code = Game.sh(MERCEK_SH)
		_mercek = ShaderMaterial.new()
		_mercek.shader = sh
	return _mercek


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var AF = load("res://scripts/combat/fx/arcane_fx.gd")   # algı yarıçapı / süresi ve hedefler eski kayıttaki gibi
	var rd: Vector2 = AF._sense_rd(ID)
	Combat.start_sensing(c, rd.x, rd.y)
	var cw = weakref(c)
	var ust = func():
		var x = cw.get_ref()
		return pj.hand_pos(x, true) + Vector3.UP * 0.3 if x != null and is_instance_valid(x) else null
	var ayak = pj.gp(c.global_position)
	var uzak := O.kamera_uzak(ayak)
	# --- yerden avuca sarmal iplikler (0.35 sn): kökten çözülerek yukarı çekilir
	var tp := O.mi(v, "topla", O.su("B", 0.75), {"akis": 4.0, "dalga": 0.01, "kopuk": 0.4})
	O.sahne().add_child(tp)
	tp.global_position = ayak
	tp.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP)
	O.surec(tp, 0.42, func(x: float):
		var u := x / 0.42
		tp.scale = Vector3(1.0 - 0.3 * u, 1.0, 1.0 - 0.3 * u)
		tp.set_instance_shader_parameter("sonum", clampf(u * 1.1, 0.0, 1.0)))
	# --- küre: önce ekvator, sonra küre; avuçla birlikte her kare
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = ust.call()
	var ekv := O.mi(v, "ekvator", O.su("B", 0.7), {"akis": 1.0, "dalga": 0.0, "kopuk": 0.8})
	kok.add_child(ekv)
	var kure := O.mi(v, "kure", _mercek_mat())
	kure.visible = false
	kok.add_child(kure)
	var ak := O.mi(v, "akis", O.su("B", 0.72), {"akis": 0.5, "dalga": 0.0, "kopuk": 0.6})
	ak.visible = false
	kok.add_child(ak)
	var kir: MeshInstance3D = null
	if uzak < 14.0:
		kir = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(0.34, 0.34)
		kir.mesh = q
		kir.material_override = O.kirilma_mat()
		kir.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kir.visible = false
		kok.add_child(kir)
	Sfx.play("water", c.global_position, 0.8)
	Sfx.play("charge", c.global_position, 2.2, 0.2)   # cam tınısı
	O.surec(kok, 2.8, func(x: float):
		var pv = ust.call()
		if pv == null:
			kok.visible = false
			return
		kok.global_position = pv
		var cam := kok.get_viewport().get_camera_3d() if kok.is_inside_tree() else null
		# ekvator 0-0.3 açılır; küre 0.3'ten sonra ekvatordan dolar; alt akış yavaşça döner
		var e := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		ekv.scale = Vector3(e, 1.0, e)
		var k := clampf((x - 0.3) / 0.25, 0.0, 1.0)
		kure.visible = x > 0.3
		ak.visible = x > 0.45
		kure.scale = Vector3(1.0, maxf(0.05, k), 1.0)
		ak.rotation.y = x * 0.6
		ekv.rotation.y = -x * 0.25
		if kir:
			kir.visible = x > 0.5
			if cam:
				kir.global_basis = cam.global_basis)
	pj.after(2.8, func():
		var pv = ust.call()
		if pv == null:
			return
		_cek(v, pv)
		pj.after(0.35, func():
			_iz(v, pj.gp(pv), 1.8, 4.0)))
	pj.after(0.6, func():
		var x = cw.get_ref()
		if x != null and is_instance_valid(x):
			_dalga(v, pj.gp((x as Node3D).global_position) + Vector3.UP * 0.03))
	if c is Player:
		for f in AF._targets(c, rd.x):
			_isaret(pj, v, f, rd.y)


## Bitiş: küre avuca tek damla olup çekilir, ince damlalar düşer
static func _cek(v: Dictionary, p: Vector3) -> void:
	var k := O.mi(v, "kure", O.su("B", 0.8), {"akis": 0.3, "dalga": 0.02, "kopuk": 0.0})
	O.sahne().add_child(k)
	k.global_position = p
	O.surec(k, 0.3, func(x: float):
		var u := x / 0.3
		k.scale = Vector3(1.0 - 0.8 * u, 1.0 - 0.7 * u + 0.4 * u * u, 1.0 - 0.8 * u)
		k.global_position = p + Vector3.DOWN * 0.25 * u * u)
	var d := O.damla(12, 0.12, Vector3.UP, 110.0, 0.8, 2.2, ["F2C7E0", "B9F4FF"], true)
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	Sfx.play("water", p, 1.6, 0.5)


## Yerde dışa yayılan ince algı dalgası (16 m'ye 1.1 sn'de; sırt incelerek çözülür)
static func _dalga(v: Dictionary, at: Vector3) -> void:
	var d := O.mi(v, "dalga", O.su("B", 0.7), {"akis": 0.4, "dalga": 0.0, "kopuk": 0.6})
	O.sahne().add_child(d)
	d.global_position = at
	O.surec(d, 1.1, func(x: float):
		var u := x / 1.1
		var r := 0.5 + 15.5 * (1.0 - pow(1.0 - u, 2.0))
		d.scale = Vector3(r, 1.0 - 0.5 * u, r)
		d.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))


## Algılanan rakibin ayağında süre boyunca iç içe halkalar (rakibi izler; ölünce / silinince söner)
static func _isaret(pj, v: Dictionary, f: Node3D, sn: float) -> void:
	var fw = weakref(f)
	var h := O.mi(v, "isaret", O.su("B", 0.68), {"akis": 0.8, "dalga": 0.0, "kopuk": 0.7})
	O.sahne().add_child(h)
	h.global_position = pj.gp(f.global_position) + Vector3.UP * 0.03
	var bitis := [sn]
	O.surec(h, sn + 0.4, func(x: float):
		var y = fw.get_ref()
		if y == null or not is_instance_valid(y) or y.is_dead():
			if bitis[0] > x:
				bitis[0] = x
		else:
			h.global_position = pj.gp((y as Node3D).global_position) + Vector3.UP * 0.03
		var nab := 1.0 + 0.12 * sin(x * 5.0)
		h.scale = Vector3(nab, 1.0, nab)
		h.rotation.y = x * 0.4
		h.set_instance_shader_parameter("sonum", clampf((x - bitis[0]) / 0.3, 0.0, 1.0)))


static func _iz(v: Dictionary, at: Vector3, boy: float, sn: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy, 2.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, sn - 1.2))
	tw.tween_property(dc, "modulate:a", 0.0, 1.2)
	tw.tween_callback(dc.queue_free)
