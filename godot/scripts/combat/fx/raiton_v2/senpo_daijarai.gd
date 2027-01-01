extends RefCounted
## 100 Senpō: Daijarai v2 (Raiton rehberi, palet D yeşil sennin yılanı): yılan biçimli yeşil şimşekler kıvrılarak saldırır.
## Oynanış eskisiyle birebir (raiton_g15.senpo_daijarai): hedef 22 m, meşguliyet 1.2; k = 0..2 için 0.35 + k*0.15 sn'de el (k=1 sol)
## → hedef göğsü (hedefsiz 18 m ileri) sinüslü yol (1.5 dalga, 1.4 m yan, 1.2 m kavis) 0.3 sn; varışta küre 1.8 m: hasar 0.8, knock 6,
## stun 0.6; ses lightning.
## Görsel: plan/blender/raiton/v2/senpo_daijarai.py → data/fx_senpo_daijarai.bin. Gövde bu dosyadaki gölgelendiriciyle aynı yol formülüne
## her karede oturur (ayrı hareket kodu yok: baş yolun ilerleyişi, gövde arkasında), boyunlar farklı fazda; koyu zümrüt üçgen baş,
## çift göz boşluğu, açılıp kapanan çene, çatallı dil. Isırınca lifler baştan kuyruğa geri yürüyerek gövdeyi çözer.

const ID := "senpo_daijarai"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const ZUMRUT := ["2E9C74", "0B5A45", "042E24"]

const YILAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.031, 0.361, 0.286);
uniform vec3 c1 : source_color = vec3(0.212, 0.855, 0.529);
uniform vec3 c2 : source_color = vec3(0.776, 1.0, 0.808);
instance uniform vec3 pa = vec3(0.0);
instance uniform vec3 pb = vec3(0.0, 0.0, -10.0);
instance uniform vec3 yan = vec3(1.0, 0.0, 0.0);
instance uniform float ph = 0.0;
instance uniform float bas_q = 0.0;   // başın yol üzerindeki yeri (0..1)
instance uniform float uzun = 0.3;    // gövde boyu (yol oranı)
instance uniform float kalin = 2.0;
instance uniform float sonum = 0.0;   // 0 tam; artınca baştan kuyruğa çözülür
instance uniform float evre = 0.0;
varying float sv;
varying float qv;
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
vec3 yol(float q) {
	return mix(pa, pb, q) + yan * sin(q * 6.2831853 * 1.5 + ph) * 1.4 * (1.0 - q * 0.6) + vec3(0.0, 1.0, 0.0) * sin(q * 3.14159265) * 1.2;
}
void vertex() {
	vc = COLOR;
	float s = clamp(-VERTEX.z, 0.0, 1.0);
	sv = s;
	float q = bas_q - (1.0 - s) * uzun;
	qv = q;
	float qq = max(q, 0.0);
	vec3 P = yol(qq);
	vec3 T = yol(qq + 0.01) - P;
	T = length(T) > 1e-4 ? normalize(T) : vec3(0.0, 0.0, -1.0);
	vec3 N = cross(T, vec3(0.0, 1.0, 0.0));
	N = length(N) > 1e-3 ? normalize(N) : vec3(1.0, 0.0, 0.0);
	vec3 B = cross(N, T);
	// ana kırıklar birkaç kare sabit, ince lifler daha sık
	float hz = mix(22.0, 6.0, vc.g);
	float adim = floor((TIME + evre) * hz);
	float k = h1(adim + floor(s * 12.0) * 7.0 + vc.b * 31.0) - 0.5;
	float k2 = h1(adim * 1.7 + floor(s * 12.0) * 3.0 + vc.b * 17.0) - 0.5;
	vec3 tit = (N * k + B * k2) * 0.06 * (1.6 - vc.g);
	VERTEX = P + (N * VERTEX.x + B * VERTEX.y) * kalin * (0.35 + 0.65 * s) + tit;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float dd = (1.0 - sonum * 1.3) - sv;   // baştan (sv=1) kuyruğa doğru kesilir
	float d = min(qv * 20.0, sonum > 0.0 ? dd : 1.0);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	float cek = smoothstep(0.6 - vc.g * 0.12 - w, 0.6 - vc.g * 0.12 + w, m);
	float ana = smoothstep(0.22 - w, 0.22 + w, m);
	ALBEDO = mix(mix(c0, c1, ana), c2 * 1.5, cek);

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _ym: ShaderMaterial = null


static func _yilan_mat() -> ShaderMaterial:
	if _ym == null:
		var sh := Shader.new()
		sh.code = Game.sh(YILAN_SH)
		_ym = ShaderMaterial.new()
		_ym.shader = sh
	return _ym


static func _yol(a: Vector3, b: Vector3, side: Vector3, ph: float, q: float) -> Vector3:
	return a.lerp(b, q) + side * sin(q * TAU * 1.5 + ph) * 1.4 * (1.0 - q * 0.6) + Vector3.UP * sin(q * PI) * 1.2


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.2)
	var ttw: WeakRef = weakref(tt) if tt else weakref(null)
	var cw: WeakRef = weakref(c)
	var fw: Vector3 = pj.fwd(c, t)
	for k in 3:
		pj.after(0.35 + k * 0.15, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var a: Vector3 = pj.hand_pos(cc, k != 1)
			var hdf = ttw.get_ref()
			var b: Vector3 = (hdf.global_position + Vector3.UP) if hdf != null and is_instance_valid(hdf) else cc.global_position + fw * 18.0 + Vector3.UP
			var side: Vector3 = (b - a).cross(Vector3.UP).normalized()
			var ph := randf() * TAU
			if not v.is_empty():
				_yilan(v, a, b, side, ph, k)
			pj.after(0.3, func():
				var c2 = cw.get_ref()
				if c2 == null or not is_instance_valid(c2):
					return
				var g: Vector3 = pj.gp(b)
				if b.y - g.y < 2.0:
					O.YI.ekle(g, 1.6, O.YI.YANIK, 6.0, side, 0.6)
				Sfx.play("th_snake", b, 1.2, 0.5)
				pj.hit(c2, b, 1.8, pj.inf(c2, ID, 0.8, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))))
	Sfx.play("lightning", c.global_position, 0.9)


## Bir yılan: 0-0.3 sn baş yolu kat eder (gövde arkasında aynı yolu izler), çene açık, dil titrer; 0.3'te çene kapanır,
## 0.3-0.65 sn lifler baştan kuyruğa geri yürüyerek gövdeyi çözer, baş söner
static func _yilan(v: Dictionary, a: Vector3, b: Vector3, side: Vector3, ph: float, k: int) -> void:
	var L := maxf(2.0, a.distance_to(b) * 1.3)
	var uzun := clampf(5.0 / L, 0.25, 0.7)
	var g := O.mi(v, "govde", _yilan_mat(), {"pa": a, "pb": b, "yan": side, "ph": ph, "uzun": uzun, "bas_q": 0.0, "kalin": 2.0})
	O.sahne().add_child(g)
	g.global_transform = Transform3D.IDENTITY
	var lo := Vector3(minf(a.x, b.x), minf(a.y, b.y), minf(a.z, b.z)) - Vector3.ONE * 4.0
	var hi := Vector3(maxf(a.x, b.x), maxf(a.y, b.y), maxf(a.z, b.z)) + Vector3.ONE * 4.0
	g.custom_aabb = AABB(lo, hi - lo)
	var bas := Node3D.new()
	O.sahne().add_child(bas)
	var ust := O.mi(v, "bas", O.govde(ZUMRUT))
	var cene := O.mi(v, "cene", O.govde(ZUMRUT))
	var ken := O.mi(v, "bas_kenar", O.simsek("DY", 1.7), {"titre": 0.01, "sik": 14.0})
	var dil := O.mi(v, "dil", O.simsek("DY", 1.5), {"titre": 0.01, "sik": 20.0})
	for n in [ust, ken]:
		bas.add_child(n)
	var cp := Node3D.new()   # çene menteşesi: başın arkası
	cp.position = Vector3(0, -0.02, 0.05)
	bas.add_child(cp)
	cene.position = Vector3(0, 0, -0.05)
	cp.add_child(cene)
	cp.add_child(dil)
	dil.position = Vector3(0, 0.02, -0.05)
	bas.scale = Vector3.ONE * 1.6
	var l: OmniLight3D = O.isik(bas, 2.5, 6.0, Color(0.45, 1.0, 0.65)) if k == 0 else null
	var gw: WeakRef = weakref(g)
	O.surec(bas, 0.65, func(x: float):
		var gg = gw.get_ref()
		var q := clampf(x / 0.3, 0.0, 1.0)
		var p := _yol(a, b, side, ph, q)
		var tn := _yol(a, b, side, ph, minf(1.0, q + 0.03)) - p
		if q >= 1.0:
			tn = p - _yol(a, b, side, ph, 0.97)
		if tn.length() > 0.001:
			bas.global_transform = Transform3D(Basis.looking_at(tn.normalized(), Vector3.UP) * Basis.from_scale(Vector3.ONE * 1.6), p)
		var kapan := clampf((x - 0.26) / 0.05, 0.0, 1.0)
		cp.rotation.x = deg_to_rad(-38.0 * (1.0 - kapan) * (0.7 + 0.3 * sin(x * 30.0)))
		dil.scale = Vector3(1, 1, (0.6 + 0.4 * absf(sin(x * 34.0 + k))) * (1.0 - kapan))
		dil.visible = kapan < 0.95
		var son := clampf((x - 0.32) / 0.33, 0.0, 1.0)
		if gg != null and is_instance_valid(gg):
			gg.set_instance_shader_parameter("bas_q", q)
			gg.set_instance_shader_parameter("sonum", son)
		var bs := clampf((x - 0.34) / 0.2, 0.0, 1.0)
		for n in [ust, cene]:
			n.set_instance_shader_parameter("sonum", bs)
		ken.set_instance_shader_parameter("sonum", bs * 1.3)
		if l:
			l.light_energy = 2.5 * (1.0 - son))
	g.get_tree().create_timer(0.7).timeout.connect(g.queue_free)
