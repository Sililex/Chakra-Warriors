extends RefCounted
## 091 Bijū no Rairai Netsutō v2 (Raiton rehberi, palet A): Gyūki chakrasıyla dev lariat.
## Oynanış eskisiyle birebir (raiton_g15.biju_rairai_netsuto): meşguliyet 1.0, 0.2 sn sonra 16 m ileri (zemin noktası) ışınlanma,
## hit_zone(başlangıç, yön, 16 m, 30°, 3.5 m yükseklik) hasar 2.4, knock 22, launch 6, stun 1.0, sarsıntı 0.5; ses thunder.
## Görsel: plan/blender/raiton/v2/biju_rairai_netsuto.py → data/fx_biju_rairai_netsuto.bin. Kılıf gerçek omuz → el kemiğini izler,
## kütle hızlanınca kol boyunca uzar (pelerin üstüne ikinci dönüşüm modeli yok); hat boyunca yatay savurma izi + ağır toz;
## yalnız gerçek isabet alan her hedefte kısa basınç halkası.

const ID := "biju_rairai_netsuto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const TOPRAK := ["D0A274", "90664B", "49362F"]

## Dış chakra kılıfı: opak, ışıksız; kenarda koyu kontur, yüzde ana mavi, kol boyunca akan açık şeritler (3 keskin bant)
const KILIF_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.133, 0.298, 0.722);
uniform vec3 c1 : source_color = vec3(0.31, 0.686, 1.0);
uniform vec3 c2 : source_color = vec3(0.796, 0.976, 1.0);
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float akis = 3.0;
varying vec4 vc;
void vertex() {
	vc = COLOR;
	float t = TIME * 13.0 + evre;
	VERTEX += NORMAL * (sin(t + VERTEX.y * 11.0 + vc.b * 9.0) * 0.5 + 0.5) * 0.018 * (1.2 - vc.g);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.15 + sin(UV.x * 31.0 + UV.y * 17.0 + evre) * 0.04;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float f = 1.0 - abs(dot(NORMAL, VIEW));
	float w = clamp(fwidth(f) * 0.75, 1e-3, 0.08);
	float ser = fract(vc.r * 5.0 - TIME * akis + vc.b * 0.7 + UV.y * 2.0);
	float sw = clamp(fwidth(ser) * 0.75, 1e-3, 0.1);
	float acik = (1.0 - smoothstep(0.16 - sw, 0.16 + sw, ser)) * (1.0 - smoothstep(0.5 - w, 0.5 + w, f));
	vec3 col = mix(c1, c2, acik);
	col = mix(col, c2 * 1.3, (1.0 - smoothstep(0.2 - w, 0.2 + w, f)) * ke_ad(0.7, vc.g));
	col = mix(col, c0, smoothstep(0.72 - w, 0.72 + w, f));
	ALBEDO = col;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _kilif_mat: ShaderMaterial = null


static func _kilif() -> ShaderMaterial:
	if _kilif_mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(KILIF_SH)
		_kilif_mat = ShaderMaterial.new()
		_kilif_mat.shader = sh
	return _kilif_mat


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	if not v.is_empty():
		_kol(pj, c, v, d)
		_kalkis(pj, c, v, d)
	var cw: WeakRef = weakref(c)
	pj.after(0.2, func():
		var c2 = cw.get_ref()
		if c2 == null or not pj.live(c2):
			return
		var a: Vector3 = c2.global_position
		var b: Vector3 = pj.gp(a + d * 16.0)
		c2.global_position = b
		var ip: Vector3 = b + d
		pj.shake(0.5)
		var vurulan: Array = []
		for e in Combat.hit_zone(c2, a, d, 16.0, 30.0, 3.5, pj.inf(c2, ID, 2.4, {"knock": 22.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d})):
			if e is Node3D:
				vurulan.append(e)
		if not v.is_empty():
			_hat(pj, v, a, b, d)
			_varis(pj, v, ip, d)
			for e in vurulan:
				_basinc(v, e, d))
	Sfx.play("thunder", c.global_position, 1.0)


## Kılıf: omuz (RightArm) → el (RightHand) eksenine her karede oturur; 0-0.2 sn kol boyunca uzar (0.55 → 1.25 boy), ışınlanmadan sonra
## 0.5 sn daha kalıp uçtan köke doğru çözülür. Arka lobları koşu yönünün tersine savrulur.
static func _kol(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var omuz = pj.bone_attach(c, "RightArm")
	var el = pj.bone_attach(c, "RightHand")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = c.global_position + Vector3.UP * 1.4
	var kl := O.mi(v, "kilif", _kilif(), {"akis": 3.0})
	kok.add_child(kl)
	var uzak := O.kamera_uzak(c.global_position)
	var ks: MeshInstance3D = null
	if uzak < 35.0:
		ks = O.mi(v, "kol_simsek", O.simsek("A"), {"titre": 0.025, "sik": 20.0})
		kok.add_child(ks)
	var l := O.isik(kok, 2.2, 5.0, Color(0.45, 0.7, 1.0))
	if l:
		l.position = Vector3(0, 0.3, -0.5)
	var cw: WeakRef = weakref(c)
	var ow: WeakRef = weakref(omuz)
	var ew: WeakRef = weakref(el)
	O.surec(kok, 0.75, func(x: float):
		var cc = cw.get_ref()
		var on = ow.get_ref()
		var en = ew.get_ref()
		var a: Vector3
		var b: Vector3
		if on != null and en != null and is_instance_valid(on) and is_instance_valid(en) and on.is_inside_tree() and en.is_inside_tree():
			a = on.global_position
			b = en.global_position
		elif cc != null and is_instance_valid(cc):
			var yan: Vector3 = d.cross(Vector3.UP).normalized()
			a = cc.global_position + Vector3.UP * 1.4 + yan * 0.2
			b = a + yan * 0.6
		else:
			return
		var kol := b - a
		var L := maxf(0.3, kol.length())
		var z := -kol / L
		var ileri := d - z * d.dot(z)
		if ileri.length() < 0.05:
			ileri = Vector3.UP - z * z.y
		var xa := ileri.normalized()
		var ya := z.cross(xa)
		var hiz := clampf(x / 0.2, 0.0, 1.0)
		var boy := L * lerpf(0.55, 1.25, hiz * hiz)
		var kalin := lerpf(0.8, 1.05, hiz) * clampf(L / 0.55, 0.7, 1.6)
		kok.global_transform = Transform3D(Basis(xa, ya, z) * Basis.from_scale(Vector3(kalin, kalin, boy)), a)
		var son := clampf((x - 0.25) / 0.5, 0.0, 1.0)
		kl.set_instance_shader_parameter("sonum", son)
		kl.set_instance_shader_parameter("akis", 3.0 + 4.0 * hiz)
		if ks:
			ks.set_instance_shader_parameter("yuru", 0.3 + x * 6.0)
			ks.set_instance_shader_parameter("sonum", son * 1.2)
		if l:
			l.light_energy = 2.2 * (1.0 - son))
	if omuz:
		pj.free_after(0.8, omuz)
	if el:
		pj.free_after(0.8, el)


## Kalkış: arka ayak altında ağır toz (katı kütleler yükselip çözülür) + birkaç kesek; çimen koşu yönünde yatar
static func _kalkis(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var g: Vector3 = pj.gp(c.global_position)
	if c.global_position.y - g.y > 1.5:
		return   # havada: zemine toz yok
	_toz(v, g - d * 0.4, d, 0.9, 0.0)
	O.YI.ekle(g, 1.6, O.YI.RUZGAR, 0.6, d, 0.8)
	Sfx.play("earth", g, 0.7, 0.5)


## Ağır toz kütlesi: yerde basık doğar, geriye ve yukarı kabarır, parça parça çözülür
static func _toz(v: Dictionary, g: Vector3, d: Vector3, s: float, gec: float) -> void:
	var m := O.mi(v, "toz%d" % (randi() % 2), O.govde(TOPRAK))
	O.sahne().add_child(m)
	m.global_position = g
	m.rotation.y = randf() * TAU
	m.scale = Vector3.ONE * 0.01
	var gx := -d * randf_range(0.8, 1.6) + Vector3.UP * randf_range(0.5, 0.9)
	O.surec(m, 0.85 + gec, func(x: float):
		var u := clampf((x - gec) / 0.85, 0.0, 1.0)
		if x < gec:
			return
		var b := 1.0 - pow(1.0 - clampf(u / 0.3, 0.0, 1.0), 3.0)
		m.scale = Vector3(1.0 + 0.4 * u, 0.6 + 0.6 * b, 1.0 + 0.4 * u) * s * (0.35 + 0.65 * b)
		m.global_position = g + gx * u * 0.9
		m.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))


## Savurma izi: başlangıç → varış arası (16 m birim boy Z ölçekli); 0.06 sn'de kökten uca açılır, sonra baştan sona söner.
## Hat boyunca her 2.5 m'de bir ağır toz (uzakta azalır).
static func _hat(pj, v: Dictionary, a: Vector3, b: Vector3, d: Vector3) -> void:
	var ga: Vector3 = pj.gp(a)
	var L := ga.distance_to(pj.gp(b))
	if L < 0.5:
		return
	var h := O.mi(v, "hat", O.simsek("A"), {"titre": 0.03, "sik": 16.0, "yuru": 0.0})
	O.sahne().add_child(h)
	h.global_position = ga
	h.global_basis = Basis.looking_at(d, Vector3.UP) * Basis.from_scale(Vector3(1, 1, L))
	O.surec(h, 0.55, func(x: float):
		h.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.47, 0.0, 1.0)))
	var uzak := O.kamera_uzak(ga)
	var adim := 2.5 if uzak < 30.0 else 5.0
	var n := int(L / adim)
	for i in n:
		var p: Vector3 = pj.gp(ga + d * (i + 0.5) * adim)
		if absf(p.y - ga.y) < 4.0:
			_toz(v, p + d.cross(Vector3.UP) * randf_range(-0.5, 0.5), d, randf_range(0.7, 1.0), i * 0.012)
			if i % 2 == 0:
				O.YI.ekle(p, 2.0, O.YI.RUZGAR, 0.7, d, 0.9)


## Varış: ön ayak önünde kesekler fırlar, kısa mavi ışık
static func _varis(pj, v: Dictionary, ip: Vector3, d: Vector3) -> void:
	var g: Vector3 = pj.gp(ip)
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = g + Vector3.UP
	var l := O.isik(kk, 6.0, 10.0)
	var parca: Array = []
	if ip.y - g.y < 2.0:
		for k in 5:
			var m := O.mi(v, "kesek%d" % (k % 3), O.govde(TOPRAK))
			kk.add_child(m)
			var hz := (d * randf_range(2.0, 5.0) + Vector3.UP * randf_range(3.0, 6.0) + d.cross(Vector3.UP) * randf_range(-2.5, 2.5))
			parca.append([m, hz, Vector3(randf(), randf(), randf()) * 9.0])
			m.position = Vector3(0, -0.9, 0)
	O.surec(kk, 0.7, func(x: float):
		if l:
			l.light_energy = 6.0 * maxf(0.0, 1.0 - x / 0.25)
		for e in parca:
			var m: MeshInstance3D = e[0]
			m.position = Vector3(0, -0.9, 0) + (e[1] as Vector3) * x + Vector3(0, -9.0, 0) * x * x
			m.rotation = (e[2] as Vector3) * x
			m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.25, 0.0, 1.0)))


## Gerçek isabet: hedefin göğsünde yöne dik kırık halka 0.18 sn'de açılıp söner + kısa kıvılcım
static func _basinc(v: Dictionary, e: Node3D, d: Vector3) -> void:
	if not is_instance_valid(e):
		return
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	var p := e.global_position + Vector3.UP * boy * 0.6
	var r := O.mi(v, "basinc", O.simsek("A"), {"titre": 0.03, "sik": 22.0})
	O.sahne().add_child(r)
	r.global_position = p
	r.global_basis = Basis.looking_at(d, Vector3.UP)
	O.surec(r, 0.3, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 2.0)
		r.scale = Vector3.ONE * boy * 0.3 * (0.3 + 0.9 * u)
		r.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var k := O.kivilcim(10, 0.2, d, 60.0, 4.0, 9.0, ["CBF9FF", "4FAFFF"])
		O.sahne().add_child(k)
		k.global_position = p
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	Sfx.play("punch", p, 0.7, 0.7)
