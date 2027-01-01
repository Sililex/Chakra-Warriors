extends RefCounted
## Gufū Suika no Jutsu v2 (Suiton rehberi kart 123, palet K + su W): Fūton Rasengan elden çıkan su akıntısını yutar; savrulan yoğun buhar
## hedefte katı bir girdap bariyerine döner, içerisi görünmez olur.
## Oynanış eskisiyle birebir (FlowFX.gufu_suika_no_jutsu): menzil 24, meşguliyet 1.0, "push" hareketi 1.1, elden 22 m/sn mermi
## (hasar 0.3, savrulma 3, hafif, ömür 1.2, delmez), 0.5 sn sonra hedef yerde 6 sn girdap: her 0.3 sn 6 m içindekilere yavaşlama 0.6
## + %15 olasılıkla 0.08 hasar (savrulma 2, suiton). Yeni çarpışma / ıslaklık / su kaynağı yok.
## Görsel: plan/blender/suiton/v2/gufu_suika_no_jutsu.py → data/fx_gufu_suika_no_jutsu.bin. Çekirdek: rüzgâr hilalleri + dış çepere sarılan su;
## akıntı elden çekirdeğe uzanır ve kökten yutulur. Girdap: önce 4 berrak su şeridi tabandan gerilir, aynı dönüşle 11 buhar bandı
## (6 m duvar) + ters dönen iç bant ve öbekler açılıp boşlukları kapanır (görüş kapanır); sonunda içten dışa çözülür (görüş merkezden açılır).
## Tabanı 12 kıyı rulosu kendi zemin yüksekliğine oturur (basamak / eğimde taşmaz). Her kare kodla döner (60 kare/sn+).

const ID := "gufu_suika_no_jutsu"
const SO := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const FO := preload("res://scripts/combat/fx/futon_v2/ortak.gd")

## Buhar: ışık alan 3 keskin bant (K paleti), opak; boşluklar alfa kesme (bosluk 0 = dolu duvar), üst kenar ve delik kıyısı kesik beyaz.
## R = bant boyunca (yuru ile tabandan açılır), G = üst kenar, B = faz, A = çözülme sırası (iç bantlar önce).
const BUHAR_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.259, 0.373, 0.451);
uniform vec3 c1 : source_color = vec3(0.545, 0.686, 0.749);
uniform vec3 c2 : source_color = vec3(0.851, 0.925, 0.933);
instance uniform float sonum = 0.0;
instance uniform float yuru = 2.0;
instance uniform float bosluk = 0.15;
instance uniform float akis = 0.6;
instance uniform float dalga = 0.12;
instance uniform float evre = 0.0;
varying vec4 vc;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	float t = TIME + vc.b * 6.0 + evre;
	float n = n3(VERTEX * 0.8 + vec3(t * 0.3, -t * 0.7, 0.0)) - 0.5;
	VERTEX += NORMAL * n * dalga;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.b * 6.0 + evre;
	float lek = n3(vec3(UV.x * 5.0 - t * akis, UV.y * 4.0, vc.b * 9.0));
	float lek2 = n3(vec3(UV.x * 13.0 - t * akis * 1.6, UV.y * 9.0, vc.b * 5.0 + 3.0));
	float ed = abs(cos(UV.y * 6.2831853));
	float dh = lek * 0.75 + lek2 * 0.25 + 0.25 - bosluk - 0.3 * ed * ed;
	float dy = (yuru - vc.r) * 3.0 + (lek - 0.5) * 0.3;
	float ds = vc.a - sonum * 1.2 + (lek - 0.5) * 0.2;
	float d = min(dh, min(dy, ds));
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float kp = vc.g + (lek2 - 0.5) * 0.3;
	float w = clamp(fwidth(kp) * 0.75, 1e-4, 0.08);
	float f = smoothstep(0.55 - w, 0.55 + w, kp);
	float kw = clamp(fwidth(dh) * 0.75, 1e-4, 0.05);
	f = max(f, 1.0 - smoothstep(0.05 - kw, 0.05 + kw, dh));
	ALBEDO = mix(c1, c2, f);
	ROUGHNESS = 0.9;
	EMISSION = mix(c1, c2, f) * 0.12;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c0, c1, smoothstep(-0.15 - w, -0.15 + w, nl));
	b = mix(b, c2, smoothstep(0.55 - w, 0.55 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.8;
}
"""

static var _bm: ShaderMaterial = null


static func _buhar() -> ShaderMaterial:
	if _bm == null:
		var sh := Shader.new()
		sh.code = Game.sh(BUHAR_SH)
		_bm = ShaderMaterial.new()
		_bm.shader = sh
	return _bm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := SO.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 1.0)
	pj.anim(c, "push", 1.1)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 9.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var kok := _cekirdek(v, SO.kamera_uzak(from))
	var pr = pj.shot(c, from, (at + Vector3.UP - from).normalized(), 22.0, kok, pj.inf(c, ID, 0.3, {"knock": 3.0, "kind": "light"}), null, false, 1.2, Callable())
	var hk := {"k": kok}
	pr.on_tick = func(_p, dt: float) -> void:
		var kk = hk["k"]
		if is_instance_valid(kk):
			_cekirdek_don(kk, dt)
	pr.on_hit = func(pos: Vector3, _h: Node3D) -> void:   # yalnız görüntü (eski mermi de çarpınca sönüyordu; hasar mermi sisteminde)
		_sacil(v, pos)
	_akinti(pj, c, v, pr)
	Sfx.play("water", c.global_position, 0.8)
	var hc := {"c": c}   # sonradan çalışan işlevler düğümü doğrudan yakalamaz (silinen düğüm hata yağdırıyordu)
	pj.after(0.5, func():
		Sfx.play("th_steam", at, 0.7)
		var dur = 6.0
		_girdap(pj, v, at, dur)
		var tick = func(_i, _k):
			var cc = hc["c"]
			if not is_instance_valid(cc):
				return
			for e in pj.enemies_near(cc, at, 6.0):
				pj.st(e, "slow", 0.6)
				if randf() < 0.15:
					e.take_hit(pj.inf(cc, ID, 0.08, {"knock": 2.0, "kind": "light", "element": "suiton"}))
		pj.every(dur, 0.3, tick, Callable()))


## Uçan çekirdek (-Z ileri): rüzgâr hilalleri hızla döner, dış çepere sarılan su şeritleri yavaş döner, ortada basınç düğümü
static func _cekirdek(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var rz := SO.mi(v, "cekirdek_ruzgar", FO.akim("R"), {"akis": 7.0, "bosluk": 0.25})
	rz.name = "rz"
	kok.add_child(rz)
	var su := SO.mi(v, "cekirdek_su", SO.su("W"), {"akis": 3.5, "dalga": 0.02, "kopuk": 1.0})
	su.name = "su"
	kok.add_child(su)
	kok.add_child(SO.mi(v, "cekirdek_ic", SO.su("J"), {"akis": 2.0, "dalga": 0.025, "kopuk": 0.0}))
	if uzak < 40.0:
		var d := SO.damla(10 if uzak < 15.0 else 4, 0.3, Vector3(0, 0.3, 1), 50.0, 1.0, 3.0, ["C3F4FA", "289BBF"], false)
		kok.add_child(d)
	return kok


static func _cekirdek_don(kok: Node3D, dt: float) -> void:
	var rz: Node3D = kok.get_node_or_null("rz")
	if rz:
		rz.rotate_object_local(Vector3(0.3, 1.0, 0.2).normalized(), 15.0 * dt)
	var su: Node3D = kok.get_node_or_null("su")
	if su:
		su.rotate_object_local(Vector3(0.0, 0.2, 1.0).normalized(), -6.0 * dt)


## Elden çekirdeğe burgulu akıntı (0.6 sn): uçları her kare el kemiği ve gerçek mermiye bağlı, el tarafından yutulur
static func _akinti(pj, c: Node3D, v: Dictionary, pr) -> void:
	var m := SO.mi(v, "akinti", SO.su("W"), {"akis": 5.0, "dalga": 0.03, "kopuk": 1.0})
	SO.sahne().add_child(m)
	var uc := [pj.hand_pos(c, true), pr.global_position]
	m.global_position = uc[0]
	m.scale = Vector3(1, 1, 0.001)
	var h := {"c": c, "pr": pr, "m": m}
	SO.surec(m, 0.6, func(x: float):
		var m2 = h["m"]
		if not is_instance_valid(m2):
			return
		var cc = h["c"]
		var pp = h["pr"]
		if is_instance_valid(cc) and pj.live(cc):
			uc[0] = pj.hand_pos(cc, true)
		if is_instance_valid(pp):
			uc[1] = pp.global_position
		var a: Vector3 = uc[0]
		var b: Vector3 = uc[1]
		var L := a.distance_to(b)
		m2.global_position = a
		if L > 0.05:
			var yon := (b - a) / L
			m2.look_at(b, Vector3.UP if absf(yon.y) < 0.97 else Vector3.RIGHT)
		m2.scale = Vector3(1.0, 1.0, maxf(L, 0.01) / 10.0)
		m2.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.38, 0.0, 1.0)))


## Mermi bir şeye çarparsa: sarılı su şeritleri açılıp dağılır + damla
static func _sacil(v: Dictionary, pos: Vector3) -> void:
	var n := Node3D.new()
	SO.sahne().add_child(n)
	n.global_position = pos
	var su := SO.mi(v, "cekirdek_su", SO.su("W"), {"dalga": 0.03, "kopuk": 1.0})
	n.add_child(su)
	SO.surec(n, 0.35, func(x: float):
		n.scale = Vector3.ONE * (1.0 + x * 7.0)
		su.rotate_y(0.15)
		su.set_instance_shader_parameter("sonum", x / 0.35))
	var d := SO.damla(12, 0.3, Vector3.UP, 80.0, 2.0, 5.0)
	SO.sahne().add_child(d)
	d.global_position = pos
	d.emitting = true
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	Sfx.play("water", pos, 1.2, 0.5)


## Girdap bariyeri (dur sn; eski görselle aynı yer ve süre)
static func _girdap(pj, v: Dictionary, at: Vector3, dur: float) -> void:
	var uzak := SO.kamera_uzak(at)
	var kok := Node3D.new()
	SO.sahne().add_child(kok)
	kok.global_position = at
	var B := _buhar()
	var duvar := SO.mi(v, "duvar", B, {"yuru": -0.1, "bosluk": 0.7, "dalga": 0.14})
	kok.add_child(duvar)
	var ic: MeshInstance3D = null
	if uzak < 60.0:
		ic = SO.mi(v, "ic", B, {"yuru": -0.1, "bosluk": 0.7, "dalga": 0.1, "akis": 0.9})
		kok.add_child(ic)
	var serit := SO.mi(v, "serit", SO.su("W"), {"sonum": 1.0, "akis": 4.0, "dalga": 0.03, "kopuk": 1.0})
	kok.add_child(serit)
	# kıyı rulosu: 12 parça, her biri dönerken kendi açısındaki zemin yüksekliğine oturur
	var hs := PackedFloat32Array()
	for i in 24:
		var a := i * TAU / 24.0
		var p: Vector3 = at + Vector3(cos(a), 0, -sin(a)) * 6.0
		var g: Vector3 = pj.gp(p)
		hs.append(clampf(g.y - at.y, -2.5, 2.5))
	var kiyi: Array = []
	for i in 12:
		var k := SO.mi(v, "kiyi", SO.su("W"), {"akis": 2.5, "dalga": 0.06, "kopuk": 1.0})
		k.scale = Vector3(1, 0.01, 1)
		kok.add_child(k)
		kiyi.append(k)
	# iç öbekler (içeriyi kapatan opak buhar)
	var obek: Array = []
	if uzak < 45.0:
		for i in 6:
			var b := SO.mi(v, "bulut", B, {"yuru": 2.0, "bosluk": 0.2, "dalga": 0.15, "akis": 0.5})
			b.scale = Vector3.ONE * 0.01
			kok.add_child(b)
			obek.append([b, i * TAU / 6.0 + randf_range(-0.3, 0.3), 1.0 + (i % 3) * 1.15, randf_range(0.9, 1.3), randf_range(1.8, 2.8)])
	var su_var := false
	var wl := WaterWaves.surface_at(at, 1.5)
	if not is_nan(wl):
		su_var = true
		WaterWaves.react(Vector3(at.x, wl, at.z), 6.0, "water")
	else:
		SO.YI.ekle(at, 5.5, SO.YI.SU, dur + 1.5)
		SO.YI.ekle(at, 6.5, SO.YI.RUZGAR, dur, Vector3.ZERO, 0.8)
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
		dc.size = Vector3(10.0, 3.0, 10.0)
		dc.cull_mask = 0xFFFFF
		SO.sahne().add_child(dc)
		dc.global_position = at + Vector3.UP * 0.6
		dc.rotation.y = randf() * TAU
		dc.modulate.a = 0.0
		var tw := dc.create_tween()
		tw.tween_property(dc, "modulate:a", 1.0, 0.8)
		tw.tween_interval(dur + 0.5)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	var son_bas := dur - 0.55
	SO.surec(kok, dur, func(x: float):
		var buyu := clampf(x / 0.35, 0.0, 1.0)
		var geri := 1.0 + 2.2 * pow(buyu - 1.0, 3.0) + 1.2 * pow(buyu - 1.0, 2.0)   # hafif taşan açılış (eski TRANS_BACK gibi)
		var e := clampf((x - son_bas) / 0.55, 0.0, 1.0)
		var yayil := 1.0 + 0.25 * e * e   # sonda çeper dışa açılır
		var sk := lerpf(0.55, 1.0, geri) * yayil
		# su şeridi: 0-0.35 tabandan gerilir, 1.0-1.9 buhar yoğunlaşırken tepeden çözülür
		serit.set_instance_shader_parameter("sonum", 1.0 - buyu if x < 1.0 else clampf((x - 1.0) / 0.9, 0.0, 1.0))
		serit.rotation.y = x * 1.3
		serit.scale = Vector3(sk, 1.0, sk)
		var yog := clampf((x - 0.3) / 1.3, 0.0, 1.0)
		var bos := lerpf(0.72, 0.1, yog * yog * (3.0 - 2.0 * yog)) + 0.5 * e
		duvar.rotation.y = x * 0.9
		duvar.scale = Vector3(sk, 1.0, sk)
		duvar.set_instance_shader_parameter("yuru", clampf((x - 0.12) / 0.5, 0.0, 1.0) * 1.1 - 0.05)
		duvar.set_instance_shader_parameter("bosluk", bos)
		duvar.set_instance_shader_parameter("sonum", e)
		if ic:
			ic.rotation.y = -x * 1.3
			ic.scale = Vector3(sk, 1.0, sk)
			ic.set_instance_shader_parameter("yuru", clampf((x - 0.25) / 0.5, 0.0, 1.0) * 1.1 - 0.05)
			ic.set_instance_shader_parameter("bosluk", bos)
			ic.set_instance_shader_parameter("sonum", clampf(e * 1.8, 0.0, 1.0))
		var ka := x * 0.5
		for i in kiyi.size():
			var k: MeshInstance3D = kiyi[i]
			var a := i * TAU / 12.0 + ka
			var f := fposmod(a / TAU * 24.0, 24.0)
			var i0 := int(f)
			var h := lerpf(hs[i0], hs[(i0 + 1) % 24], f - i0)
			k.rotation.y = a
			k.position = Vector3(0, h, 0)
			var ky := clampf(x / 0.3, 0.0, 1.0)
			k.scale = Vector3(sk, maxf(0.01, ky) * (1.0 - 0.6 * e), sk)
			k.set_instance_shader_parameter("sonum", e)
		for o in obek:
			var b: MeshInstance3D = o[0]
			var a: float = o[1] - x * 1.0
			var r: float = o[4]
			b.position = Vector3(cos(a) * r, o[2] + 0.15 * sin(x * 1.7 + a), -sin(a) * r)
			b.rotation.y = a + PI * 0.5
			var gs := clampf((x - 0.6) / 0.8, 0.0, 1.0)
			b.scale = Vector3.ONE * maxf(0.01, o[3] * gs * gs * (3.0 - 2.0 * gs))
			b.set_instance_shader_parameter("sonum", clampf(e * 2.2, 0.0, 1.0)))
	if su_var:
		pj.after(dur - 0.5, func():
			WaterWaves.react(Vector3(at.x, wl, at.z), 6.5, "water"))
