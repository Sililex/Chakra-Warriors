class_name KuklaLib
## Eklemli savaş kuklası (plan/blender/kukla/kukla.py): pim, eklem yuvası, iki kat ahşap kabuk; her eklem ayrı döner.
## Yüz -Z, sağ +X, dinlenmede kollar aşağı. Eklem x açısı + = öne / yukarı. Parmak emri verilir, eklem yarım vuruş sonra kilitlenir.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const PAL := [Color("493332"), Color("97674C"), Color("D9B184")]
const IPLIK := [Color("3E93AC"), Color("9DE4EC"), Color("F4FEFF")]
const YOL := "res://assets/fx_bl/kukla/%s.glb"

const SH := """
shader_type spatial;
render_mode diffuse_toon, specular_disabled, cull_back;
instance uniform float goz = 0.35;
instance uniform float solma = 0.0;
instance uniform float kumas = 0.0;
instance uniform float koyu = 0.0;
varying vec3 vp;
varying vec3 vn;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { vp = VERTEX; vn = NORMAL; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	float a = COLOR.a;
	vec2 g = abs(vn.y) > 0.75 ? vp.xz * vec2(90.0, 9.0) : vec2((abs(vn.x) > abs(vn.z) ? vp.z : vp.x) * 95.0, vp.y * 8.0);
	float dam = n2(g + n2(vp.xy * 14.0) * 2.5);
	float genis = n2(vp.xy * 7.0 + vp.z * 5.0);
	if (a > 0.9) {
		c *= mix(0.80, 1.16, smoothstep(0.30, 0.62, dam)) * mix(0.86, 1.10, genis);
		c = mix(c, c * vec3(0.50, 0.44, 0.46), hd_sm(0.80, 0.90, dam) * 0.55);
	} else if (a > 0.5 && a < 0.7) {
		c = mix(c, vec3(0.78, 0.73, 0.64) * (0.55 + 0.75 * dot(COLOR.rgb, vec3(0.6))), kumas) * mix(0.86, 1.10, n2(vp.xy * 22.0));
	} else if (a > 0.7 && a < 0.9) {
		c *= mix(0.42, 0.74, n2(vp.xy * 30.0 + vp.z * 20.0));
	}
	c *= 1.0 - 0.75 * koyu;
	ALBEDO = min(c * 0.86, vec3(0.62));
	ROUGHNESS = 0.9;
	if (a > 0.3 && a < 0.5) { EMISSION = c * goz * 1.8; }
	if (solma > 0.001) {
		float d = n2(vp.xy * 16.0 + vp.z * 9.0) * 0.7 + 0.3 * h2(floor(vp.xy * 40.0));
		{ hd_k *= (hd_ken((d) - (solma * 1.02))); }
	}
	if (hd_k < 0.5) { discard; }
}
"""

static var _sahne := {}


static func mat() -> ShaderMaterial:
	return I.cached("kukla_mat", func():
		var s := Shader.new()
		s.code = Game.sh(SH)
		var m := ShaderMaterial.new()
		m.shader = s
		return m)


static func _ac(dosya: String) -> Node3D:
	if not _sahne.has(dosya):
		_sahne[dosya] = load(YOL % dosya)
	var n: Node3D = (_sahne[dosya] as PackedScene).instantiate()
	for g in n.find_children("*", "MeshInstance3D", true, false):
		g.material_override = mat()
		g.set_instance_shader_parameter("solma", 0.0)
	return n


## tip: 0 üç gözlü, 1 boynuzlu, 2 kaburga kapaklı sandık kukla. Kökün metası "p": ad -> düğüm
static func kur(tip := 0, s := 1.0) -> Node3D:
	var r := Node3D.new()
	var n := _ac("sandik" if tip == 2 else "savas")
	r.add_child(n)
	n.scale = Vector3.ONE * s
	var p := {}
	for g in n.find_children("*", "MeshInstance3D", true, false):
		p[String(g.name)] = g
	if tip != 2:
		var at := "A" if tip == 1 else "B"
		var al := "B" if tip == 1 else "A"
		var bosta: Node = p["bas" + at]
		p["bas"] = p["bas" + al]
		p["cene"] = p["cene" + al]
		for k in ["basA", "basB", "ceneA", "ceneB"]:
			p.erase(k)
		bosta.get_parent().remove_child(bosta)
		bosta.free()
	else:
		p["bas"] = p["sbas"]
		p["cene"] = p["scene"]
	r.set_meta("p", p)
	r.set_meta("s", s)
	r.set_meta("ic", n)
	return r


## Tek parça: bicak, uzunbicak (uç -Y), kalkanR, kalkanL, panel, bomba
static func parca(ad: String) -> MeshInstance3D:
	var k := "kukla_p_" + ad
	var m: Mesh = I.cached(k, func():
		var n: Node = (load(YOL % "parca") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)
	var x := MeshInstance3D.new()
	x.mesh = m
	x.material_override = mat()
	return x


static func p(k, ad: String) -> Node3D:
	if k == null or not is_instance_valid(k):
		return null
	return (k.get_meta("p") as Dictionary).get(ad)


static func par(k: Node3D, ad: String, v: float) -> void:   # bütün parçalara örnek değeri
	if k == null or not is_instance_valid(k):
		return
	for q in k.get_meta("p").values():
		if is_instance_valid(q):
			q.set_instance_shader_parameter(ad, v)


const DUR := {"bas": Vector3(-6, 0, 0), "cene": Vector3.ZERO, "govde": Vector3(8, 0, 0), "bel": Vector3.ZERO,
	"ustR0": Vector3(28, 0, 20), "onR0": Vector3(58, 0, 0), "elR0": Vector3(18, 0, 0), "ustL0": Vector3(28, 0, -20), "onL0": Vector3(58, 0, 0), "elL0": Vector3(18, 0, 0),
	"ustR1": Vector3(8, 0, 34), "onR1": Vector3(72, 0, 0), "elR1": Vector3(20, 0, 0), "ustL1": Vector3(8, 0, -34), "onL1": Vector3(72, 0, 0), "elL1": Vector3(20, 0, 0),
	"butR": Vector3(14, 0, 7), "baldirR": Vector3(-34, 0, 0), "ayakR": Vector3(-30, 0, 0), "butL": Vector3(4, 0, -7), "baldirL": Vector3(-22, 0, 0), "ayakL": Vector3(-34, 0, 0)}
const KATLI := {"bas": Vector3(-52, 0, 14), "cene": Vector3(-10, 0, 0), "govde": Vector3(-30, 0, 0),
	"ustR0": Vector3(4, 0, 4), "onR0": Vector3(12, 0, 0), "ustL0": Vector3(4, 0, -4), "onL0": Vector3(12, 0, 0), "ustR1": Vector3(0, 0, 6), "onR1": Vector3(6, 0, 0),
	"ustL1": Vector3(0, 0, -6), "onL1": Vector3(6, 0, 0), "butR": Vector3(62, 0, 4), "baldirR": Vector3(-110, 0, 0), "butL": Vector3(50, 0, -4), "baldirL": Vector3(-96, 0, 0)}


static func derinlik(ad: String) -> int:
	return 0 if ad in ["bel", "govde"] else (1 if ad.begins_with("ust") or ad.begins_with("but") or ad == "bas" else (2 if ad.begins_with("on") or ad.begins_with("baldir") or ad == "cene" else 3))


static func _b(v: Vector3) -> Basis:
	return Basis.from_euler(v * (PI / 180.0))


static func dur(k: Node3D, H: Dictionary) -> void:   # anında poz
	var q: Dictionary = k.get_meta("p")
	for ad in H:
		if q.has(ad):
			q[ad].basis = _b(H[ad])


## Poz: kökten uca yarım vuruş gecikerek döner, hedefini az aşıp pimde kilitlenir
static func poz(k: Node3D, H: Dictionary, sn := 0.16, gec := 0.045, bekle := 0.0) -> void:
	if k == null or not is_instance_valid(k):
		return
	var q: Dictionary = k.get_meta("p")
	for ad in H:
		var n = q.get(ad)
		if n == null or not is_instance_valid(n):
			continue
		var es = n.get_meta("tw", null) if n.has_meta("tw") else null
		if es is Tween and es.is_valid():
			es.kill()
		var a: Quaternion = n.basis.get_rotation_quaternion()
		var b: Quaternion = _b(H[ad]).get_rotation_quaternion()
		var tw: Tween = n.create_tween()
		n.set_meta("tw", tw)
		tw.tween_interval(maxf(0.001, bekle + gec * derinlik(ad)))
		var kn := [n]
		tw.tween_method(func(u: float):
			var x = VFX.canli(kn)
			if x != null:
				x.basis = Basis(a.slerp(b, u) if u <= 1.0 else b * Quaternion.IDENTITY.slerp(a.inverse() * b, u - 1.0)), 0.0, 1.0, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func nokta(k: Node3D, ad: String, yer := Vector3.ZERO) -> Callable:
	var n = p(k, ad)
	var kn := [n]
	var son := [n.global_position if n != null and n.is_inside_tree() else Vector3.ZERO]
	return func() -> Vector3:
		var x = VFX.canli(kn)
		if x != null and x.is_inside_tree():
			son[0] = x.global_transform * yer
		return son[0]


static func parmak(c: Node3D, i: int) -> Callable:   # sağ 0-4, sol 5-9 (başparmak -> serçe)
	var kc := [c]
	var son := [c.global_position + UP * 1.2]
	return func() -> Vector3:
		var x = VFX.canli(kc)
		if x != null and x.is_inside_tree():
			var L: Array = ClanConstruct.fingertips(x)
			son[0] = L[i % L.size()]
		return son[0]


## Chakra teli: parmaktan uzar; ger(sn) 0 sarkık, 1 gergin; gerilince incelip titrer. bitince parmağa toplanır
static func tel(pj, a: Callable, b: Callable, sure: float, kw := {}) -> void:
	var sark: float = kw.get("sark", 0.05)
	var ger: Callable = kw.get("ger", func(_t): return 0.0)
	var var_mi: Callable = kw.get("var", Callable())
	var f := randf() * 9.0
	var g = func(u: float) -> Array:
		if var_mi.is_valid() and not var_mi.call():
			return []
		var el := u * sure
		var A: Vector3 = a.call()
		var B: Vector3 = b.call()
		var L := A.distance_to(B)
		if L < 0.03:
			return []
		var uz := clampf(el / 0.12, 0.0, 1.0) * clampf((sure - el) / 0.12, 0.0, 1.0)
		if uz < 0.03:
			return []
		var t: float = ger.call(el)
		var yn := (B - A).cross(UP)
		yn = yn.normalized() if yn.length() > 0.01 else Vector3.RIGHT
		var o := []
		for i in 13:
			var s := i / 12.0 * uz
			var bow := 4.0 * s * (1.0 - s)
			o.append(A.lerp(B, s) + Vector3.DOWN * L * sark * bow * (1.0 - 0.92 * t) + yn * bow * (0.018 * t * sin(el * 70.0 + s * 9.0 + f) + 0.03 * (1.0 - t) * sin(el * 3.0 + f)))
		return o
	I.serit(pj, sure, float(kw.get("en", 0.016)), IPLIK, g, {"incel": 0.15})


## Belirme: katlı kukla telle çekilip açılır (parça parça kilitlenir), ayak dibinde kısa toz ve kıymık
static func belir(pj, k: Node3D, sn := 0.22, yerde := true) -> void:
	dur(k, KATLI)
	var ic: Node3D = k.get_meta("ic")
	var s: float = k.get_meta("s")
	ic.position.y = -0.35 * s
	ic.scale = Vector3.ONE * s * 0.55
	var tw := ic.create_tween().set_parallel()
	tw.tween_property(ic, "position:y", 0.0, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(ic, "scale", Vector3.ONE * s, sn * 0.7).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	poz(k, DUR, 0.18, 0.05, sn * 0.25)
	kiymik(pj, k.global_position + UP * s, 5, 2.6)
	if yerde:
		Y._toz(pj, k.global_position + UP * 0.12, 0.55 * s, 0.4, UP * 0.2, Y.YER, 0.5)


static func git(pj, k: Node3D, sn := 0.30) -> void:   # ipler boşalır: eklemler düşer, kukla söner
	if k == null or not is_instance_valid(k) or k.has_meta("gitti"):
		return
	k.set_meta("gitti", true)
	poz(k, KATLI, 0.16, 0.02)
	var kk := [k]
	var ic: Node3D = k.get_meta("ic")
	var tw := k.create_tween()
	tw.tween_interval(0.12)
	tw.tween_method(func(u: float):
		var x = VFX.canli(kk)
		if x != null:
			par(x, "solma", u)
			ic.position.y = -0.4 * u * u, 0.0, 1.0, sn)
	tw.tween_callback(k.queue_free)


static func kiymik(pj, pos: Vector3, n: int, hiz: float, s := 0.06) -> void:
	I.sac(pj, I.kiymik_mesh(), PAL, pos, n, hiz, 0.35, s, {"dus": 9.0})


static func ses(pos: Vector3, t := 1.0, g := 0.8) -> void:
	Sfx.play("th_puppet", pos, t, g)


## Canlı salınım (ClanConstruct her karede çağırır): kos 0..1 koşu; ipe asılı bacaklar gecikir
static func salin(k: Node3D, tm: float, kos: float, dt: float) -> void:
	var q: Dictionary = k.get_meta("p")
	var L := minf(1.0, dt * 9.0)
	for ad in ["butR", "butL", "baldirR", "baldirL", "bas", "govde"]:
		var n = q.get(ad)
		if n == null or (n.has_meta("tw") and (n.get_meta("tw") as Tween).is_valid()):
			continue
		var sg := 1.0 if ad.ends_with("R") else -1.0
		var h: Vector3 = DUR[ad]
		if ad.begins_with("but"):
			h.x += -26.0 * kos + sg * (8.0 + 26.0 * kos) * sin(tm * (3.0 + 7.0 * kos))
		elif ad.begins_with("bal"):
			h.x += -20.0 * kos + sg * (6.0 + 22.0 * kos) * sin(tm * (3.0 + 7.0 * kos) - 0.9)
		elif ad == "bas":
			h.z = 5.0 * sin(tm * 2.1)
			h.y = 9.0 * sin(tm * 1.3 + 1.0)
		else:
			h.x -= 16.0 * kos
		n.basis = Basis(n.basis.get_rotation_quaternion().slerp(_b(h).get_rotation_quaternion(), L))
