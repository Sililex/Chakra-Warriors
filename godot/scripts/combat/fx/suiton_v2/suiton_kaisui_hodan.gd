extends RefCounted
## Suiton: Kaisui Hōdan v2 (Suiton rehberi kart 007): rakibin 9 m üstünde dört yandan tırmanan sularla ağır kütle toplanır, iner, yayvan çöker.
## Oynanış eskisiyle birebir (suiton_g15.kaisui_hodan): hedef 24 m, meşgul 0.9, mühür; yer = hedef (yoksa 10 m önde); kütle 9 m üstte;
## 0.55 sn'de güncel hedef yerine 0.22 sn'de iner; 0.78 sn'de çöküş: kalıcı savaş suyu 8 m, sarsıntı 0.8, 4.2 m içinde vuruş
## (hedefe 2.3, diğerlerine 1.2; itme 4, kaldırma -4, ağır, sersemletme 1, duraklama 0.1) + ıslak 8 sn.
## Görsel: plan/blender/suiton/v2/suiton_kaisui_hodan.py → data/fx_suiton_kaisui_hodan.bin.

const ID := "suiton_kaisui_hodan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")

## Çöken su çanağı: tabaka yerde yayılır, kenarı eşitsiz loblarla kalkıp dışa kıvrılır, sonra yatıp yere iner.
## UV.x çevre, UV.y merkezden dudağa; biçim bütünüyle el süresinden (e) gelir.
const CANAK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
instance uniform float e = 0.0;
instance uniform float yr = 4.6;      // yarıçap
instance uniform float hh = 2.6;      // dudak boyu
instance uniform float kop = 0.0;     // 1 ikinci (köpük) kat
instance uniform float to = 0.0;
varying vec2 q;
varying float lb;
""" + I.GUR + """
float lob(float a) { return 0.55 + 0.30 * sin(a * 5.0 + to) + 0.22 * sin(a * 8.0 - to * 1.7) + 0.16 * sin(a * 13.0 + to * 2.3); }
void vertex() {
	float a = UV.x * 6.28318, s = UV.y;
	float ac = 1.0 - pow(1.0 - clamp(e / 0.32, 0.0, 1.0), 2.4);
	float kalk = ac * (1.0 - smoothstep(0.26, 0.85, e));
	lb = lob(a);
	float R = yr * (0.22 + 0.78 * ac) * (1.0 + 0.22 * smoothstep(0.3, 1.0, e));
	float r = R * (0.10 + 0.90 * s) + 0.55 * pow(s, 6.0) * (0.4 + lb);
	float h = hh * kalk * (0.35 + 0.85 * lb) * pow(s, 2.3) - 0.42 * hh * kalk * lb * pow(s, 9.0);
	h += 0.05 + 0.16 * (1.0 - smoothstep(0.5, 1.0, e)) * sin(s * 11.0 - e * 16.0) * s * (1.0 - s);
	VERTEX = vec3(cos(a) * r, h, sin(a) * r);
	q = UV;
}
void fragment() {
	float a = q.x * 6.28318;
	vec3 c3 = vec3(cos(a) * 3.0, sin(a) * 3.0, q.y * 2.2 - e * 2.6);
	float n = ivn(c3 * vec3(2.2, 2.2, 0.9)), n2 = ivn(c3 * vec3(5.0, 5.0, 1.6) + 7.0);
	float t = n * 0.65 + n2 * 0.35;
	vec3 c = mix(vec3(0.015, 0.085, 0.24), vec3(0.02, 0.29, 0.50), step(0.40, t));
	c = mix(c, vec3(0.14, 0.58, 0.76), step(0.56, t + (q.y - 0.5) * 0.18));
	float kd = q.y + (n2 - 0.5) * 0.34 + kop * 0.10;
	c = mix(c, vec3(0.62, 0.90, 0.96), step(0.86, kd));
	c = mix(c, vec3(0.96, 1.0, 1.0) * 1.08, step(0.95, kd));
	float er = smoothstep(0.42, 1.05, e);
	if (t < er * 1.05 || n2 > 1.72 - q.y - er * 0.4) { discard; }                 // dudakta kopuk damla boşlukları, sonra yer yer çözülme
	ALBEDO = c;
}
"""


static func _canak_ag() -> ArrayMesh:
	return I.cached("kaisui_canak", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var N := 88
		var M := 18
		for j in M + 1:
			for i in N + 1:
				st.set_uv(Vector2(i / float(N), j / float(M)))
				st.add_vertex(Vector3(cos(i * TAU / N) * j / M, 0, sin(i * TAU / N) * j / M))
		for j in M:
			for i in N:
				var a := j * (N + 1) + i
				for q in [a, a + 1, a + N + 1, a + 1, a + N + 2, a + N + 1]:
					st.add_index(q)
		var m := st.commit()
		m.custom_aabb = AABB(Vector3(-9, -1, -9), Vector3(18, 7, 18))
		return m)


static func _canak(p: Vector3, yr: float, hh: float, kop: float) -> void:
	var m := MeshInstance3D.new()
	m.mesh = _canak_ag()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.material_override = I.cached("kaisui_canak_m", func() -> ShaderMaterial:
		var x := ShaderMaterial.new()
		x.shader = Shader.new()
		x.shader.code = Game.sh(CANAK_SH)
		return x)
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation.y = randf() * TAU
	m.set_instance_shader_parameter("yr", yr)
	m.set_instance_shader_parameter("hh", hh)
	m.set_instance_shader_parameter("kop", kop)
	m.set_instance_shader_parameter("to", randf() * TAU)
	O.surec(m, 1.05, func(x: float): m.set_instance_shader_parameter("e", x))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.9)
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var at: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 10.0)
	var top = at + Vector3.UP * 9.0
	_topla(v, top, d)
	var ball := _kutle(v, top, d)
	var tut := {"b": weakref(ball)}
	Sfx.play("water", c.global_position, 0.7)
	pj.after(0.55, func():
		var b: Node3D = (tut["b"] as WeakRef).get_ref()
		if b == null:
			return
		var x = tw.get_ref() if tw else null
		var p: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else at
		b.set_meta("in", true)
		var t2 = b.create_tween()
		t2.tween_property(b, "global_position", p + Vector3.UP * 2.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t2.tween_callback(b.queue_free))
	pj.after(0.78, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		var p: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else at
		_cok(v, p, d)
		SavasSuyu.bas(p, 8.0)
		pj.shake(0.8)
		Sfx.play("water", p, 0.4)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, p, 4.2):
			e.take_hit(pj.inf(cc, ID, 2.3 if e == x else 1.2, {"knock": 4.0, "launch": -4.0, "kind": "heavy", "element": "suiton", "stun": 1.0, "hitstop": 0.1}))
			pj.st(e, "wet", 8.0))


## Dört kol yerden kütleye kıvrılarak tırmanır; sonra kökten yukarı çekilerek kütleye akar
static func _topla(v: Dictionary, top: Vector3, d: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "topla", O.su("W"), {"dalga": 0.06, "akis": 5.0})
	O.sahne().add_child(n)
	var b0 := Basis.looking_at(d, Vector3.UP)
	O.surec(n, 0.6, func(x: float):
		var u := pow(clampf(x / 0.2, 0.0, 1.0), 0.6)
		n.global_transform = Transform3D(b0.rotated(Vector3.UP, -x * 2.0).scaled(Vector3(1, u, 1)), top + Vector3.DOWN * 9.0 * (1.0 - u))
		n.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	var g := Game.jutsu_floor_at(top - Vector3.UP * 9.0)
	for k in 4:   # kolların kökünde ıslak iz
		var a := TAU * k / 4.0 + 0.5
		O.YI.ekle(g + Vector3(cos(a), 0, sin(a)) * 3.2, 1.2, O.YI.SU, 4.0, Vector3.ZERO, 0.6)


## Kütle: 0.45 sn'de büyür, yavaşça döner ve şişip söner; inerken dikine uzar (eski kütlenin yerinde)
static func _kutle(v: Dictionary, top: Vector3, d: Vector3) -> Node3D:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), top)
	if v.is_empty():
		return k
	var mi := O.mi(v, "kutle", O.su("W"), {"dalga": 0.12, "akis": 2.0, "salinim": 0.08})
	k.add_child(mi)
	if O.kamera_uzak(top) < 60.0:
		var dm := O.damla(30, 2.0, Vector3.DOWN, 40.0, 1.0, 3.0, ["C3F4FA", "289BBF"], false)
		dm.position = Vector3.DOWN * 1.8
		k.add_child(dm)
	O.surec(k, 1.0, func(x: float):
		var s := pow(clampf(x / 0.45, 0.0, 1.0), 0.5)
		var nf := 1.0 + 0.05 * sin(x * 14.0)
		var uz := 1.35 if k.has_meta("in") else 1.0
		mi.scale = Vector3(s * nf, s / nf * uz, s * nf)
		mi.rotation.y = x * 1.6)
	return k


## Çöküş: iki katlı su çanağı, sıçrayan damlalar, geniş ıslak leke
static func _cok(v: Dictionary, p: Vector3, _d: Vector3) -> void:
	var wl := WaterWaves.surface_at(p, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(p.x, wl, p.z), 6.0, "water")
	O.YI.ekle(p, 6.0, O.YI.SU, 25.0, Vector3.ZERO, 1.0)
	if v.is_empty():
		return
	_canak(p, 5.0, 2.7, 0.0)                                                      # taban yere yayılıp geniş çanak olur
	var sc := O.sahne()
	sc.get_tree().create_timer(0.13).timeout.connect(func(): _canak(p + Vector3.UP * 0.12, 3.1, 3.6, 1.0))   # üstte kalan kütle ikinci köpük katını doldurur
	if O.kamera_uzak(p) < 55.0:
		var dm := O.damla(70, 3.5, Vector3.UP, 70.0, 5.0, 12.0)
		O.sahne().add_child(dm)
		dm.global_position = p + Vector3.UP * 0.8
		dm.emitting = true
		dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("islak")
	dc.size = Vector3(11.0, 4.0, 11.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.8
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(20.0)
	tw.tween_property(dc, "modulate:a", 0.0, 4.0)
	tw.tween_callback(dc.queue_free)
