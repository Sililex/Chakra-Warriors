extends RefCounted
## Suien: Midori Uzu v2 (Suiton rehberi kart 107): merkezi çökük yeşil çekim hunisi. Palet G.
## Oynanış eskisiyle birebir (suiton_g22.midori_uzu): hedef menzili 22, nokta = hedefin ayağı ya da önde 9 m, meşguliyet 0.7, "cast" 1.2,
## R 10, süre 4.2; 0.04 sn'de bir R içindeki (dev olmayan) düşmanlar merkeze en çok 0.22 + yana 0.12 m çekilir (0.6 m içi hariç);
## her 6. adımda R yarıçaplı aşınma (hasar 0.075 × klan çarpanı, hafif) + ıslak 3 sn; bitişte SavasSuyu 4.0.
## Görsel: plan/blender/suiton/v2/suien_midori_uzu.py → data/fx_suien_midori_uzu.bin. Hazırlıkta kıyıdan içe dönen kanallar; dış hat
## ağır, boğaz hızlı döner (her kare); köpük parçaları merkeze sürüklenip batar; aşınma darbesinde iç çember kısaca sıkışır; kıyıda içe
## kıvrılan sıçramalar; finalde yüzey düzleşir. Dev hedefler görsel olarak da sürüklenmez (görsel yalnız suyun kendisi).

const ID := "suien_midori_uzu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")
const DERIN := 1.75   # huninin çöküklüğü (kıyı ile boğaz arası yükseklik çarpanı)


const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")

## Tek parça çökük huni: kabarık kıyı dudağı, merkeze derinleşen iç duvar; köpük kolları logaritmik sarmal, boğaz iki kat hızlı
const HUNI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
instance uniform float sonum = 0.0;
instance uniform float sikis = 0.0;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	float dl = sin(UV.x * 37.699 + TIME * 2.2) * 0.05 + sin(UV.x * 18.85 - TIME * 1.4) * 0.05;
	VERTEX.y += dl * smoothstep(0.45, 0.95, UV.y);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float r = UV.y;
	float lr = log(r + 0.05);
	float q = UV.x * 6.28319 + lr * 2.1 + TIME * 1.3;
	float n = ivn(vec3(cos(q) * 1.6, sin(q) * 1.6, lr * 3.4 + TIME * 0.9));
	float n2 = ivn(vec3(cos(q) * 4.5, sin(q) * 4.5, lr * 8.0 + TIME * 1.8));
	if (n2 < sonum || r > 1.05 + (n - 0.5) * 0.10) { discard; }
	vec3 c = mix(vec3(0.004, 0.055, 0.050), vec3(0.020, 0.215, 0.180), smoothstep(0.04, 0.42, r));
	c = mix(c, vec3(0.045, 0.440, 0.330), smoothstep(0.40, 0.90, r + (n - 0.5) * 0.25));
	float ak = fract(UV.x * 7.0 + lr * 3.0 + TIME * 0.85 + (n - 0.5) * 0.30);                     // su telleri: koyu oluk, açık sırt
	c = mix(c, c * 0.62, smoothstep(0.50, 0.62, ak) * smoothstep(0.98, 0.86, ak));
	c = mix(c, c * 1.55 + vec3(0.01, 0.05, 0.04), smoothstep(0.10, 0.20, ak) * smoothstep(0.42, 0.32, ak));
	float kol = fract(UV.x * 3.0 + lr * 1.35 + TIME * 0.42 + (n - 0.5) * 0.14);                    // üç köpük kolu: içeri gidince incelir
	float kal = mix(0.10, 0.20, smoothstep(0.1, 0.9, r)) * (0.55 + 0.9 * n2);
	float kp = smoothstep(0.0, 0.015, kol) * smoothstep(kal, kal - 0.03, kol);
	kp = max(kp * step(0.30, n2 + r * 0.15), smoothstep(0.90, 0.97, r + (n2 - 0.5) * 0.16));
	kp = max(kp, sikis * smoothstep(0.07, 0.0, abs(r - 0.30 + 0.12 * sikis)));
	c = mix(c, vec3(0.62, 0.98, 0.80), kp * 0.92);
	c = mix(c, vec3(1.0), smoothstep(0.70, 0.85, n2) * kp * 0.7);
	c *= 0.72 + 0.40 * smoothstep(-0.1, 0.9, dot(wn, normalize(vec3(0.45, 0.75, 0.35))));
	ALBEDO = c;
}
"""


static func _huni() -> ArrayMesh:
	return I.cached("sln_huni", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var P := func(r: float) -> Vector2:                                     # (yarıçap, yükseklik)
			var y := 0.06 + 1.10 * pow(smoothstep(0.03, 0.90, r), 1.35)
			return Vector2(r, y if r < 0.93 else lerpf(y, -0.05, pow((r - 0.93) / 0.17, 1.6)))
		for i in 34:
			for j in 96:
				for w in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
					var r := 0.02 + 1.08 * float(w[0]) / 34.0
					var a := TAU * float(w[1]) / 96.0
					var p: Vector2 = P.call(r)
					var p2: Vector2 = P.call(r + 0.01)
					var eg := (p2.y - p.y) / 0.01 * 0.10                                 # R ~ 10 m: gerçek eğim
					st.set_normal(Vector3(-cos(a) * eg, 1.0, -sin(a) * eg).normalized())
					st.set_uv(Vector2(float(w[1]) / 96.0, r))
					st.add_vertex(Vector3(cos(a) * p.x, p.y, sin(a) * p.x))
		return st.commit())


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


## Huninin kesiti: kıyıdan (r = 1) merkeze yükseklik (m)
static func _z(r: float) -> float:
	return 0.06 + 1.10 * pow(smoothstep(0.03, 0.90, r), 1.35)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 9.0)
	pj.busy(c, 0.7)
	_S()._face(c, at)
	pj.anim(c, "cast", 1.2)
	var m: float = _S()._mult(c)
	var R := 10.0
	var DUR := 4.2
	var root := Node3D.new()   # eski girdap düğümü
	O.sahne().add_child(root)
	root.global_position = at
	root.global_basis = S.egim(pj, at, R * 0.6)
	var durum := {"sikis": -1.0, "root": root, "c": c}   # sonra çalışan işlevler düğümleri buradan alır
	_gorsel(v, root, R, DUR, durum)
	Sfx.play("water", at, 0.7, 0.9)
	pj.every(DUR, 0.04, func(i, _k):
		var rt = durum["root"]
		var cc = durum["c"]
		if not is_instance_valid(rt) or not is_instance_valid(cc):
			return
		for e in pj.enemies_near(cc, at, R):
			if _S()._big(e):
				continue
			var to: Vector3 = at - e.global_position
			to.y = 0.0
			if to.length() < 0.6:
				continue
			var tan: Vector3 = to.normalized().cross(Vector3.UP)
			var np: Vector3 = e.global_position + to.normalized() * minf(to.length(), 0.22) + tan * 0.12
			e.global_position = Vector3(np.x, e.global_position.y, np.z)
		if i % 6 == 0:
			_wet(pj, pj.hit(cc, at + Vector3.UP * 0.9, R, pj.inf(cc, ID, 0.075 * m, {"knock": 0.0, "kind": "light", "element": "suiton"})), 3.0)
			durum["sikis"] = 0.0
			Sfx.play("step_water", at, randf_range(0.7, 0.85), 0.35)   # düzenli sürtünme
		if i % 4 == 0:
			var a := randf() * TAU
			_serpinti(v, pj.gp(at + Vector3(cos(a), 0.0, sin(a)) * R * 0.9), at), func():
		var rt = durum["root"]
		if is_instance_valid(rt):
			_duzles(rt)
		SavasSuyu.bas(at, 4.0))


## Huni: açılış 0.35 sn (eski), dış hat ağır / boğaz hızlı dönüş, köpük parçaları, aşınma sıkışması; her kare
static func _gorsel(v: Dictionary, root: Node3D, R: float, dur: float, durum: Dictionary) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(root.global_position)
	var root_p := root.global_position
	var mt := O.su("G", 0.62)
	var olc := Node3D.new()
	olc.name = "olc"
	root.add_child(olc)
	var hm: Material = I.cached("sln_huni_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(HUNI_SH)
		return m)
	var hn: MeshInstance3D = I.mi(_huni(), hm)
	hn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hn.extra_cull_margin = 4.0
	olc.add_child(hn)
	var pj = LazyFx.g("PathJutsu").get_pinst()
	for k in 6:                                                                 # hazırlık: tabanı çevreleyen küçük kanallar kenardan içeri döner
		var a0 := TAU * k / 6.0
		I.serit(pj, 0.55, 0.55, [Color("085F55"), Color("27BC8A"), Color("C6FFDB")], func(u: float) -> Array:
			var P := []
			for i in 14:
				var s := i / 13.0
				var z := clampf(u * 1.7 - 0.7 * (1.0 - s), 0.0, 1.0)
				var r := R * lerpf(1.0, 0.12, z)
				var a := a0 + 2.6 * z
				P.append((pj.gp(root_p + Vector3(cos(a), 0, sin(a)) * r) as Vector3) + Vector3.UP * 0.12)
			return P, {"yer": true, "incel": 1.0, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.7, 1.0, u)})
	olc.scale = Vector3(R * 0.1, 1.0, R * 0.1)
	var parca: Array = []
	if uzak < 55.0:
		for k in 12:
			var p := O.mi(v, "kopuk", mt, {"dalga": 0.0, "kopuk": 1.0})
			root.add_child(p)
			p.scale = Vector3.ONE * randf_range(1.5, 3.0)
			parca.append([p, randf(), randf() * TAU])
	var ses := S.ses(root, "water", 0.5, 0.6, 8.0)   # alçalan emiş
	var tw := root.create_tween()
	tw.tween_method(func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
		olc.scale = Vector3(R * (0.1 + 0.9 * ac), DERIN, R * (0.1 + 0.9 * ac))
		var sk := float(durum["sikis"])
		var p := 0.0
		if sk >= 0.0:
			sk += 1.0 / 60.0
			durum["sikis"] = sk if sk < 0.25 else -1.0
			p = sin(clampf(sk / 0.25, 0.0, 1.0) * PI)
		hn.set_instance_shader_parameter("sikis", p)   # aşınmada iç çember sıkışır
		ses.pitch_scale = 0.55 - 0.1 * clampf(x / dur, 0.0, 1.0)
		for e in parca:
			var pm: MeshInstance3D = e[0]
			var f := fposmod(x / 1.8 + float(e[1]), 1.0)   # kıyıdan merkeze 1.8 sn
			var r := 0.95 - 0.92 * f
			var a: float = float(e[2]) + x * (0.7 + 2.0 / maxf(r, 0.15))
			var y := _z(r) * DERIN + 0.03
			if r < 0.14:
				y -= (0.14 - r) * 3.0   # merkezde su altına geçer
			pm.position = Vector3(cos(a) * r * R * ac, y, sin(a) * r * R * ac)
			pm.set_instance_shader_parameter("sonum", clampf((0.14 - r) / 0.1, 0.0, 1.0) + (1.0 - ac)), 0.0, dur + 0.3, dur + 0.3)


## Final: yüzey düzleşir (0.3 sn) ve söner
static func _duzles(root: Node3D) -> void:
	var olc: Node3D = root.get_node_or_null("olc")
	if olc == null:
		root.queue_free()
		return
	var s0 := olc.scale
	var tw := root.create_tween()
	tw.tween_method(func(x: float):
		olc.scale = Vector3(s0.x * (1.0 + 0.1 * x), maxf(0.03, s0.y * (1.0 - x)), s0.z * (1.0 + 0.1 * x))
		for ch in olc.get_children():
			(ch as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.6, 0.0, 1.0)), 0.0, 1.0, 0.35)
	tw.tween_callback(root.queue_free)


## Kıyıda kalkıp içe kıvrılan sıçrama (0.5 sn)
static func _serpinti(v: Dictionary, at: Vector3, mrk: Vector3) -> void:
	if v.is_empty() or O.kamera_uzak(at) > 50.0:
		return
	var s := O.mi(v, "serpinti", O.su("G", 0.6), {"dalga": 0.04, "salinim": 0.05, "kopuk": 1.0})
	O.sahne().add_child(s)
	s.global_position = at
	var ice := Vector3(mrk.x - at.x, 0, mrk.z - at.z).normalized()
	if ice.length() < 0.1:
		ice = Vector3.FORWARD
	# model -X içe: X = -ice, Y yukarı
	s.global_basis = Basis(-ice, Vector3.UP, (-ice).cross(Vector3.UP))
	var k := randf_range(0.8, 1.2)
	O.surec(s, 0.5, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		s.scale = Vector3(k, k * (0.2 + 0.8 * u), k)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.32, 0.0, 1.0)))
