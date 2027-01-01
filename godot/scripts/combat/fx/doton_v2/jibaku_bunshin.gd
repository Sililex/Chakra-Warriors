extends RefCounted
## Jibaku Bunshin v2 (Doton rehberi kart 083, palet K): yer değiştirmeden sonra eski yerde kalan patlayıcı kil kopyası.
## Oynanış eskisiyle birebir (bakuton_fx_b.jibaku_bunshin): meşguliyet 0.4, kullanan 5 m geriye (zemine) geçer, eski yerde 8 sn'lik yem
## kopya (ShadowClone, yakındaki düşmanlar ona yönelir); kopya yok olunca (vurulunca ya da süre dolunca) o noktada 1 m yukarıda 5 m küre
## hasar 1.8, savurma 18, kaldırma 7, ağır; eski patlama oyun tarafı (s 2.0: zemine 7 m'den yakınsa yarık 9 m 8→5 sn, sarsıntı 1.2, "boom")
## + sarsıntı 0.9; "poof".
## Görsel: plan/blender/doton/v2/jibaku_bunshin.py → data/fx_jibaku_bunshin.bin. Hazır: eski yerde kil kırıntıları dökülür (yeni yerde
## iz YOK: gerçek konum ele verilmez), kopya kullananın son pozunda kalır, yüzeyinde ince beyaz çatlaklar ayaktan başa yürür; sona doğru
## çatlaklar kızarır. Tetik: kabuk levhaları dışa açılır, kör edici ışınlı beyaz çakma (yakın kamerada küçülür), beyaz kubbe, kil
## tanecikleri, yere yatık halka, geç kalan gri topaklar. Sona erince yalnız kurum kalır (yeni tetik gibi görünmez).

const ID := "jibaku_bunshin"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")
const KIL := ["F3EDD3", "B8A584"]

## Kopya yüzeyinde yürüyen ince beyaz çatlaklar (gövdenin UV'sinde Voronoi kenarı; her hücre kendi sırasıyla belirir)
const CATLAK_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never;
instance uniform float yuru = 0.0;    // 0..1 çatlak ilerlemesi
instance uniform float kizar = 0.0;   // tetikten hemen önce çatlak içi kızarır
varying float yuk;
vec2 h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; uint krm_i = (krm_h ^ 2654435769u) * 2246822519u; krm_i ^= krm_i >> 15u; return vec2(float(krm_h >> 8u) / 16777216.0, float(krm_i >> 8u) / 16777216.0); }
void vertex() { yuk = clamp(VERTEX.y / 1.8, 0.0, 1.0); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec2 x = UV * vec2(11.0, 11.0);
	vec2 n = floor(x); vec2 f = fract(x);
	vec2 mg; vec2 mr; float md = 8.0;
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		vec2 g = vec2(float(i), float(j)); vec2 o = h2(n + g); vec2 r = g + o - f; float d = dot(r, r);
		if (d < md) { md = d; mr = r; mg = g; }
	}
	md = 8.0;
	for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
		vec2 g = mg + vec2(float(i), float(j)); vec2 o = h2(n + g); vec2 r = g + o - f;
		if (dot(mr - r, mr - r) > 0.00001) { md = min(md, dot(0.5 * (mr + r), normalize(r - mr))); }
	}
	float w = fwidth(md) * 0.8 + 0.004;
	float cizgi = 1.0 - smoothstep(0.025, 0.025 + w, md);
	float sira = h2(n + mg).x * 0.35 + yuk * 0.65;
	{ hd_k *= (hd_ken((cizgi) - (0.5))); hd_k *= (hd_ken((yuru) - (sira))); }
	ALBEDO = mix(vec3(0.96, 0.94, 0.88), vec3(1.0, 0.72, 0.38) * 2.2, kizar);
	if (hd_k < 0.5) { discard; }
}
"""
static var _cmat: ShaderMaterial


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _blast_side(pj, pos: Vector3, s: float) -> void:
	var g: Vector3 = pj.gp(pos)
	if pos.y - g.y < 3.5 * s:
		_crack_zone(g, 4.5 * s, 8.0)
	pj.shake(0.6 * s)
	Sfx.play("boom", pos)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var at := c.global_position
	_dokul(pj, v, at)
	c.global_position = pj.gp(at - c.face_dir() * 5.0)
	var d: Node3D = pj.decoy(c, at, 8.0, func(pos):
		_patla(pj, v, pos + Vector3.UP)
		_blast_side(pj, pos + Vector3.UP, 2.0)
		pj.hit(c, pos + Vector3.UP, 5.0, pj.inf(c, ID, 1.8, {"knock": 18.0, "launch": 7.0, "kind": "heavy", "element": "bakuton"}))
		pj.shake(0.9))
	if d:
		_catlak(d)
	Sfx.play("poof", at, 1.0)


## Eski yerde dökülen kil kırıntıları (göğüs hizasından yere)
static func _dokul(pj, v: Dictionary, at: Vector3) -> void:
	var yer: float = pj.gp(at).y
	var n := 10 if O.kamera_uzak(at) < 30.0 else 4
	for i in n:
		var m := O.mi(v, "sert_kirinti%d" % (i % 2), KO.kil())
		O.sahne().add_child(m)
		m.global_position = at + Vector3(randf_range(-0.3, 0.3), randf_range(0.5, 1.5), randf_range(-0.3, 0.3))
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		m.scale = Vector3.ONE * randf_range(0.8, 1.6)
		var hiz := [Vector3(randf_range(-1.2, 1.2), randf_range(0.0, 1.5), randf_range(-1.2, 1.2))]
		var on := [0.0]
		O.surec(m, 1.2, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 14.0 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			if q.y < yer + 0.03:
				q.y = yer + 0.03
				hiz[0] = Vector3.ZERO
			m.global_position = q
			m.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.4, 0.0, 1.0)))


## Kopyanın yüzeyine çatlak katmanı: 0.15-0.8 sn ayaktan başa yürür; son 1.2 sn kızarır (kopya 8 sn'de söner)
static func _catlak(d: Node3D) -> void:
	if _cmat == null:
		var sh := Shader.new()
		sh.code = Game.sh(CATLAK_SH)
		_cmat = ShaderMaterial.new()
		_cmat.shader = sh
	var w: WeakRef = weakref(d)
	var kur := func():
		var dd = w.get_ref()
		if dd == null:
			return
		var ms := (dd as Node3D).find_children("*", "MeshInstance3D", true, false)
		for m in ms:
			(m as MeshInstance3D).material_overlay = _cmat
			(m as MeshInstance3D).set_instance_shader_parameter("yuru", 0.0)
		var tw := (dd as Node3D).create_tween()
		tw.tween_method(func(x: float):
			for m in ms:
				if is_instance_valid(m):
					(m as MeshInstance3D).set_instance_shader_parameter("yuru", clampf((x - 0.15) / 0.65, 0.0, 1.0))
					(m as MeshInstance3D).set_instance_shader_parameter("kizar", clampf((x - 6.8) / 1.2, 0.0, 1.0)), 0.0, 8.0, 8.0)
	d.get_tree().create_timer(0.05).timeout.connect(kur)


## Tetik: kabuk açılır, ışınlı çakma, beyaz kubbe, kil tanecikleri, halka, gri topaklar, kurum
static func _patla(pj, v: Dictionary, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var yer: float = pj.gp(p).y
	# kör edici ışınlı çakma: yakın kamerada küçülür (ekranı kaplamaz), 0.25 sn
	var isn := O.mi(v, "sert_isin", KO.patlama(), {"isi": 1.0, "dalga": 0.0}, false)
	O.sahne().add_child(isn)
	isn.global_position = p
	isn.rotation = Vector3(randf_range(-0.2, 0.2), randf() * TAU, randf_range(-0.2, 0.2))
	var ol := clampf((uzak - 2.0) / 7.0, 0.35, 1.0) * 2.4
	O.surec(isn, 0.28, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.07, 0.0, 1.0), 3.0)
		isn.scale = Vector3.ONE * ol * (0.3 + 0.7 * u)
		isn.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0)))
	# beyaz kubbe (zemine oturur)
	var pt := O.mi(v, "pat", KO.patlama(), {"dalga": 0.15, "isi": 1.0}, false)
	O.sahne().add_child(pt)
	var taban := Vector3(p.x, maxf(yer, p.y - 1.0), p.z)
	pt.global_position = taban
	pt.rotation.y = randf() * TAU
	var R := minf(3.8, maxf(1.2, uzak - 4.0))
	var l := O.isik(pt, 9.0, 22.0, Color(0.92, 0.97, 1.0))
	O.surec(pt, 1.0, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * R * (0.15 + 0.85 * buyu + 0.08 * x)
		pt.global_position = taban + Vector3.UP * (0.3 * R * buyu + 0.6 * x)
		pt.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.12) / 0.45, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.5, 0.0, 1.0))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 0.5, 0.0, 1.0)))
	# kabuk levhaları dışa açılır
	var n := 8 if uzak < 25.0 else (4 if uzak < 50.0 else 0)
	for i in n:
		var m := O.mi(v, "sert_kabuk%d" % (i % 4), KO.kil(), {"kizar": 1.0})
		O.sahne().add_child(m)
		var a := i * TAU / n + randf_range(-0.3, 0.3)
		var dv := Vector3(cos(a), randf_range(-0.2, 0.8), sin(a)).normalized()
		m.global_position = p + dv * 0.3
		m.look_at(m.global_position + dv, Vector3.UP if absf(dv.y) < 0.95 else Vector3.RIGHT)
		m.scale = Vector3.ONE * randf_range(1.0, 1.5)
		var hiz := [dv * randf_range(8.0, 13.0) + Vector3.UP * 3.0]
		var don := Vector3(randf_range(-7, 7), randf_range(-7, 7), 0)
		var on := [0.0]
		O.surec(m, 1.3, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 16.0 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			if q.y < yer + 0.05:
				q.y = yer + 0.05
				hiz[0] = Vector3(hiz[0].x * 0.3, 0.0, hiz[0].z * 0.3)
			m.global_position = q
			m.rotation += don * dt
			m.set_instance_shader_parameter("kizar", 1.0 - clampf(x / 0.4, 0.0, 1.0))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.4, 0.0, 1.0)))
	if uzak < 45.0:
		var tz := O.toz(24 if uzak < 20.0 else 10, 0.6, Vector3.UP, 90.0, 4.0, 10.0, KIL, true, 1.2)
		O.sahne().add_child(tz)
		tz.global_position = p
		tz.emitting = true
		tz.get_tree().create_timer(1.6).timeout.connect(tz.queue_free)
	if p.y - yer < 3.0:
		var h := O.mi(v, "halka", KO.patlama(), {"dalga": 0.03, "isi": 0.8}, false)
		O.sahne().add_child(h)
		h.global_position = Vector3(p.x, yer + 0.1, p.z)
		O.surec(h, 0.55, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 2.0)
			h.scale = Vector3(0.8 + 6.7 * u, 1.0 - 0.6 * u, 0.8 + 6.7 * u)
			h.set_instance_shader_parameter("isi", 0.8 - 0.8 * clampf(x / 0.4, 0.0, 1.0))
			h.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.3, 0.0, 1.0)))
		O.YI.ekle(Vector3(p.x, yer, p.z), 3.0, O.YI.YANIK, 8.0)
		O.YI.ekle(Vector3(p.x, yer, p.z), 7.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.2)
		var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
		if tex:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = tex
			dc.size = Vector3(6.0, 2.5, 6.0)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = Vector3(p.x, yer + 0.5, p.z)
			dc.rotation.y = randf() * TAU
			var tw := dc.create_tween()
			tw.tween_interval(7.0)
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	# geç kalan gri topaklar
	if uzak < 60.0:
		for k in 3:
			var dm := O.mi(v, "duman", KO.duman())
			O.sahne().add_child(dm)
			dm.visible = false
			var a := k * TAU / 3.0 + randf()
			var off := Vector3(cos(a), randf_range(-0.2, 0.3), sin(a)) * 2.2
			var dp := p + off
			O.surec(dm, 1.9, func(x: float):
				var u := clampf((x - 0.3) / 1.6, 0.0, 1.0)
				dm.visible = x > 0.3
				dm.scale = Vector3.ONE * (1.2 + 0.8 * u)
				dm.global_position = dp + (off.normalized() * 1.2 + Vector3.UP * 0.8) * u
				dm.set_instance_shader_parameter("sonum", u * u))
