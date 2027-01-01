extends RefCounted
## Yılan Yolu'nun ortak bedeni: tek ağ (kuyruk → boyun → menteşeli çene), her örnek kendi eğrisinde ekran kartında bükülür.
## Örnek verisi: konum = kuyruk kökü, temel = eğrinin üç düğümü (köke göre), renk = (kalınlık, s0, s1, ağız), özel = (dalga m, faz, ton, sarım turu).
## sarım turu > 0: eğrinin ilk yarısı P0→A→C, ikinci yarısı C'den başlayıp B ekseni çevresinde B.y yüksekliğine tırmanan sarmal.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const N := 40
const R := 10
const MOR := [Color("261C35"), Color("8964AB"), Color("EEE1BB")]
const AK := [Color("665C84"), Color("C9BDBC"), Color("FFFBEA")]
const KARA := [Color("0F0A18"), Color("33254A"), Color("8964AB")]
const BOZ := [Color("33291F"), Color("8A6E4E"), Color("EEE1BB")]
const PEMBE := [Color("5E2347"), Color("C8689C"), Color("FBDCE4")]
const BAS := ["engerek", "ince", "boynuzlu"]

const SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, depth_draw_opaque;
uniform vec3 c0 : source_color = vec3(0.2);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.8);
uniform vec3 goz : source_color = vec3(1.0, 0.76, 0.20);
uniform float dal = 1.6;        // gövdedeki kıvrım sayısı
uniform float bas_k = 1.0;      // baş ölçeği
uniform float sis_q = -1.0;     // yutulan kütlenin gövdedeki yeri
uniform float sis_a = 0.0;
uniform float coz = 0.0;
uniform float mikro = 0.0;      // gövdeyi ören küçük yılanlar
uniform float mt = 0.0;
uniform float pul_k = 1.0;      // iri gövdede pul sıklığı
varying vec2 duv;
varying vec4 cins;              // ton, cins, çene, baş mı
varying vec3 wn;
varying vec3 lp;
varying float tn;
varying vec3 bak;
""" + I.GUR + """
vec3 egri(float s, vec3 A, vec3 B, vec3 C, float tur) {
	if (tur < 0.01) {
		float k = 1.0 - s;
		return 3.0 * k * k * s * A + 3.0 * k * s * s * B + s * s * s * C;
	}
	if (s < 0.5) {
		float t = s * 2.0;
		return 2.0 * (1.0 - t) * t * A + t * t * C;
	}
	float t = (s - 0.5) * 2.0;
	vec2 v = C.xz - B.xz;
	float a = tur * 6.2832 * t;
	return vec3(B.x + v.x * cos(a) - v.y * sin(a), mix(C.y, B.y, t), B.z + v.x * sin(a) + v.y * cos(a));
}
void vertex() {
	vec3 A = MODEL_MATRIX[0].xyz, B = MODEL_MATRIX[1].xyz, C = MODEL_MATRIX[2].xyz, P0 = MODEL_MATRIX[3].xyz;
	float r = COLOR.r, s0 = COLOR.g, s1 = COLOR.b, agiz = COLOR.a;
	float amp = INSTANCE_CUSTOM.x, faz = INSTANCE_CUSTOM.y, tur = INSTANCE_CUSTOM.w;
	tn = INSTANCE_CUSTOM.z;
	vec3 hd = vec3(C.x, 0.0, C.z);
	if (tur > 0.01) { hd = vec3(B.x, 0.0, B.z); }
	hd = length(hd) > 0.05 ? normalize(hd) : vec3(0.0, 0.0, 1.0);
	vec3 bi = normalize(cross(hd, vec3(0.0, 1.0, 0.0)));
	bool bas = UV2.x > 0.5;
	float q = UV2.y;
	float s = bas ? s1 : mix(s0, s1, q);
	vec3 P[3];
	for (int i = 0; i < 3; i++) {
		float si = s + float(i - 1) * 0.012;
		float env = sin(3.14159 * clamp(si, 0.0, 1.0));
		if (tur > 0.01) { env *= smoothstep(0.5, 0.35, si); }
		P[i] = egri(si, A, B, C, tur) + bi * sin(si * dal * 6.2832 - faz) * amp * env;
	}
	vec3 t = normalize(P[2] - P[0] + vec3(0.00001, 0.0, 0.0));
	vec3 b = bi - t * dot(bi, t);
	b = length(b) > 0.05 ? normalize(b) : normalize(cross(t, vec3(0.0, 1.0, 0.0)));
	vec3 u = normalize(cross(b, t));
	vec3 w;
	float boy = max(length(C), 0.2) * (s1 - s0);
	cins = CUSTOM0;
	if (!bas) {
		float a = UV.y * 6.28318;
		float rr = r * (0.10 + 1.10 * smoothstep(0.0, 0.40, q) - 0.52 * smoothstep(0.66, 0.98, q));
		rr *= 1.0 + sis_a * exp(-pow((q - sis_q) / 0.075, 2.0));
		vec3 n = u * cos(a) + b * sin(a);
		float ka = mikro > 0.0 ? 1.0 + mikro * 0.16 * sin(q * 46.0 + a * 3.0 - mt) : 1.0;
		w = P[1] + n * rr * ka * mix(1.0, 0.86, step(cos(a), 0.0));
		wn = n;
		duv = vec2(q * boy / max(r, 0.01) * 0.085, UV.y);
		cins.w = 0.0;
	} else {
		float S = r * 4.1 * bas_k;
		vec3 v = VERTEX;
		vec3 n = NORMAL;
		float ac = cins.z > 0.5 ? -agiz * 0.85 : agiz * 0.30;   // alt çene menteşeden iner, kafatası hafif kalkar
		vec3 o = vec3(0.0, -0.07, -0.05);
		float ca = cos(ac), sa = sin(ac);
		v -= o;
		v = vec3(v.x, v.y * ca - v.z * sa, v.y * sa + v.z * ca) + o;
		n = vec3(n.x, n.y * ca - n.z * sa, n.y * sa + n.z * ca);
		if (cins.z > 0.5 && cins.y > 0.8 && cins.x < 0.2) { v = mix(v, vec3(0.0, -0.05, -0.3), smoothstep(0.25, 0.0, agiz) * step(0.6, -VERTEX.z)); }
		w = P[1] + (b * v.x + u * v.y - t * v.z) * S;
		wn = normalize(b * n.x + u * n.y - t * n.z);
		lp = VERTEX;
		cins.w = 1.0;
	}
	if (s1 - s0 < 0.004) { w = vec3(0.0); }
	vec3 W = P0 + w;
	bak = normalize(CAMERA_POSITION_WORLD - W);
	VERTEX = (VIEW_MATRIX * vec4(W, 1.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
}
void fragment() {
	vec3 w = normalize(wn);
	vec3 l = normalize(vec3(0.45, 0.80, 0.40));
	float is = clamp(dot(w, l) * 0.5 + 0.5, 0.0, 1.0);
	float fr = 1.0 - clamp(dot(w, bak), 0.0, 1.0);
	vec3 col;
	if (cins.w < 0.5) {
		float yy = 1.0 - abs(duv.y - 0.5) * 2.0;             // 1 karın, 0 sırt
		vec2 g = vec2(duv.x * 15.0, duv.y * 10.0) * pul_k;
		g.y += mod(floor(g.x), 2.0) * 0.5;
		vec2 f = fract(g) - 0.5;
		float pul = smoothstep(0.62, 0.26, abs(f.x) + abs(f.y) * 0.8);
		float eg = abs(fract(duv.x * 2.6) - 0.5) * 2.0;
		float eyer = smoothstep(0.08, 0.02, yy - 0.46 * (1.0 - eg * eg));
		float sirt = smoothstep(0.10, 0.03, abs(yy - 0.12)) * smoothstep(0.35, 0.55, is);   // sırtta uzun sedef kesik
		float t = is * 0.66 + pul * 0.18 - eyer * 0.36 + 0.04 + tn;
		col = mix(c0 * 0.75, c1, smoothstep(0.20, 0.44, t));
		col = mix(col, mix(c1, c2, 0.62), smoothstep(0.62, 0.82, t));
		col = mix(col, c2, sirt * 0.55 * pul);
		float bel = smoothstep(0.60, 0.68, yy);              // karın plakaları, altta geniş koyu dönüş
		float bant = smoothstep(0.70, 0.95, abs(fract(duv.x * 11.0 * min(pul_k, 1.6)) - 0.5) * 2.0);
		col = mix(col, mix(c0, mix(c1, c2, 0.72), smoothstep(0.12, 0.45, is)) * (1.0 - 0.35 * bant), bel);
		col = mix(col, c2, smoothstep(0.74, 0.96, fr) * smoothstep(0.55, 0.9, is) * 0.6);
	} else if (cins.y < 0.2) {
		vec2 g = vec2(lp.z * 13.0, lp.x * 13.0 + lp.y * 6.0) * (0.5 + 0.5 * pul_k);
		g.y += mod(floor(g.x), 2.0) * 0.5;
		vec2 f = fract(g) - 0.5;
		float pul = smoothstep(0.62, 0.28, abs(f.x) + abs(f.y) * 0.8);
		float t = is * 0.70 + pul * 0.13 + (cins.x - 0.5) * 0.62 + 0.02 + tn;
		col = mix(c0 * 0.75, c1, smoothstep(0.20, 0.44, t));
		col = mix(col, c2, smoothstep(0.64, 0.92, t));
		col = mix(col, c2, smoothstep(0.76, 0.96, fr) * smoothstep(0.55, 0.9, is) * 0.6);
	} else if (cins.y < 0.5) {
		col = mix(vec3(0.02, 0.01, 0.03), goz * mix(0.75, 1.25, cins.x), smoothstep(0.25, 0.45, cins.x));
	} else if (cins.y < 0.8) {
		col = mix(vec3(0.62, 0.52, 0.45), vec3(1.0, 0.97, 0.88), smoothstep(0.25, 0.6, is));
	} else {
		col = mix(vec3(0.20, 0.03, 0.09), vec3(0.72, 0.20, 0.28), smoothstep(0.1, 0.8, is) * 0.6 + cins.x * 0.35);
	}
	if (coz > 0.001) {
		float n = ivn(lp * 5.0 + vec3(duv * vec2(9.0, 14.0), 0.0));
		if (n < coz * 1.15) { discard; }
		col = mix(col, c2 * 1.2, smoothstep(coz * 1.15 + 0.07, coz * 1.15, n) * 0.7);
	}
	ALBEDO = col;
}
"""


static func _ag(b: int) -> ArrayMesh:
	return I.cached("ysr_ag%d" % b, func():
		var v := PackedVector3Array()
		var n := PackedVector3Array()
		var uv := PackedVector2Array()
		var uv2 := PackedVector2Array()
		var cu := PackedFloat32Array()
		var ix := PackedInt32Array()
		for i in N + 1:
			for j in R + 1:
				v.append(Vector3(j * 0.01, i * 0.01, 0))
				n.append(Vector3.UP)
				uv.append(Vector2(0, j / float(R)))
				uv2.append(Vector2(0, i / float(N)))
				cu.append_array([0.5, 0.0, 0.0, 0.0])
		for i in N:
			for j in R:
				var a := i * (R + 1) + j
				var c := a + R + 1
				ix.append_array([a, c, a + 1, a + 1, c, c + 1])
		var kok: Node = (load("res://assets/fx_bl/yilan/bas.glb") as PackedScene).instantiate()
		var A: Array = (kok.find_child(BAS[b], true, false) as MeshInstance3D).mesh.surface_get_arrays(0)
		kok.free()
		var o := v.size()
		var hv: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
		var hn: PackedVector3Array = A[Mesh.ARRAY_NORMAL]
		var hc: PackedColorArray = A[Mesh.ARRAY_COLOR]
		for k in hv.size():
			v.append(hv[k])
			n.append(hn[k])
			uv.append(Vector2.ZERO)
			uv2.append(Vector2(1, 1))
			cu.append_array([hc[k].r, hc[k].g, hc[k].b, 1.0])
		for k in (A[Mesh.ARRAY_INDEX] as PackedInt32Array):
			ix.append(o + k)
		var ar := []
		ar.resize(Mesh.ARRAY_MAX)
		ar[Mesh.ARRAY_VERTEX] = v
		ar[Mesh.ARRAY_NORMAL] = n
		ar[Mesh.ARRAY_TEX_UV] = uv
		ar[Mesh.ARRAY_TEX_UV2] = uv2
		ar[Mesh.ARRAY_CUSTOM0] = cu
		ar[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		return m)


static func mal(pal: Array, kw := {}, ozel := false) -> ShaderMaterial:
	var kur := func():
		var m := ShaderMaterial.new()
		m.shader = I.cached("ysr_sh", func():
			var s := Shader.new()
			s.code = Game.sh(SH)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m
	return kur.call() if ozel else I.cached("ysr_m_%s_%s" % [(pal[1] as Color).to_html(), str(kw)], kur)


## n yılan, sure saniye. fn(i, el) -> [P0, A, B, C, kalınlık, s0, s1, ağız, dalga, faz, ton, tur]; P'ler dünya konumu (ton / tur yazılmazsa 0)
## kw: bas 0..2, ozel (bu sahneye özel malzeme), golge, m {gölgelendirici değerleri}
static func suru(pj: Node, n: int, sure: float, pal: Array, fn: Callable, kw := {}) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _ag(int(kw.get("bas", 0)))
	mm.instance_count = n
	mm.custom_aabb = AABB(Vector3.ONE * -60000.0, Vector3.ONE * 120000.0)
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = mal(pal, kw.get("m", {}), bool(kw.get("ozel", false)))
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bool(kw.get("golge", false)) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g := func(el: float):
		for i in n:
			var q: Array = fn.call(i, el)
			if q.is_empty():
				mm.set_instance_color(i, Color(0.01, 0, 0, 0))
				continue
			var p: Vector3 = q[0]
			mm.set_instance_transform(i, Transform3D(Basis((q[1] as Vector3) - p, (q[2] as Vector3) - p, (q[3] as Vector3) - p), p))
			mm.set_instance_color(i, Color(q[4], q[5], q[6], q[7]))
			mm.set_instance_custom_data(i, Color(q[8], fposmod(q[9], TAU), q[10] if q.size() > 10 else 0.0, q[11] if q.size() > 11 else 0.0))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, sure, sure)
	tw.tween_callback(x.queue_free)
	return x


## Kök → hedef arasında S kavisi: [A, B] (yan ve yukarı, uzunluğun oranı)
static func s_kavis(a: Vector3, c: Vector3, yan: float, yuk: float, yan2 := 999.0) -> Array:
	var d := c - a
	var L := d.length()
	var sd := d.cross(Vector3.UP).normalized() if absf(d.normalized().y) < 0.95 else Vector3.RIGHT
	if yan2 > 900.0:
		yan2 = -yan * 0.6
	return [a + d * 0.33 + sd * yan * L + Vector3.UP * yuk * L, a + d * 0.70 + sd * yan2 * L + Vector3.UP * yuk * 0.6 * L]


static func cik(x: float) -> float:   # hızlı çıkış, yumuşak varış
	return 1.0 - pow(1.0 - clampf(x, 0.0, 1.0), 3.0)
