extends RefCounted
## 040 Raiton: Ikazuchi Unagi v2 (Raiton rehberi kart 040, palet D): kamçıya dönüşen elektrik yılan balığı, hedefi sarar.
## Oynanış eskisiyle birebir (raiton_g1.ikazuchi_unagi): menzil 14, meşguliyet 0.9; hedef yoksa kamçı öne savrulup boşta kopar;
## hedef varsa bağ 2.0 sn, 2.0 sn boyunca her 0.4 sn hasar 0.25 (geri itme 0, hafif), gök gürültüsü sesi.
## Görsel: plan/blender/raiton/v2/raiton_ikazuchi_unagi.py → data/fx_raiton_ikazuchi_unagi.bin. Beden düz modellenir; bu dosyadaki
## gölgelendirici her kare bedeni el → hedef eğrisine büker (96 nokta, Catmull-Rom): arkadan gelen dalga, uçta geniş yay, sıkışan halkalar.
## Bağ bitince ya da yapan / hedef kaybolunca kuyruk (el tarafı) önce çözülür, halkalar dışa kopar. Takip yılanından farkı: sarma.
## Gecikmeli işler düğüm yakalamaz: tutucu sözlük + is_instance_valid.

const ID := "raiton_ikazuchi_unagi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const N := 96
const RENK := ["2C78C8", "15468C", "0A2048"]   # koyu canlı form: ışık alan / ana / gölge
const DAMAR := ["1656A4", "40C9EF", "D6FFFF"]  # palet D

const EGRI := """
uniform vec3 yol[96];
uniform float ara = 0.1;      // noktalar arası (m)
uniform float boy = 1.0;      // eğri uzunluğu (m): baştan ele
uniform float kal = 1.0;
uniform float sonum = 0.0;    // 0 tam, 1 söndü: el tarafı (kuyruk) önce
uniform float nabiz = -2.0;   // elden başa yürüyen akım dalgası (0 baş .. 1 el)
varying float vs;
vec3 nk(int i) { return yol[clamp(i, 0, 95)]; }
vec3 egri(float s) {
	float f = clamp(s / ara, 0.0, 94.999);
	int i = int(floor(f));
	float t = f - float(i);
	vec3 a = nk(i - 1); vec3 b = nk(i); vec3 c = nk(i + 1); vec3 d = nk(i + 2);
	return 0.5 * ((2.0 * b) + (-a + c) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (-a + 3.0 * b - 3.0 * c + d) * t * t * t);
}
void buk(inout vec3 v, inout vec3 n, out float u) {
	float s = v.z;
	float sk = min(s, boy);
	vec3 p = egri(sk);
	vec3 T = egri(min(sk + 0.04, boy)) - egri(max(sk - 0.04, 0.0));
	T = length(T) > 1e-5 ? normalize(T) : vec3(0.0, 0.0, 1.0);
	vec3 yan = cross(vec3(0.0, 1.0, 0.0), T);
	yan = length(yan) > 1e-4 ? normalize(yan) : vec3(1.0, 0.0, 0.0);
	vec3 ust = cross(T, yan);
	float inc = clamp((boy - s) / 0.7, 0.1, 1.0) * kal;
	u = s / max(boy, 0.01);
	v = p + (yan * v.x + ust * v.y) * inc;
	n = normalize(yan * n.x + ust * n.y + T * n.z);
}
"""

const GOVDE_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.17, 0.47, 0.78);
uniform vec3 c1 : source_color = vec3(0.08, 0.27, 0.55);
uniform vec3 c2 : source_color = vec3(0.04, 0.125, 0.28);
//EGRI
varying vec4 vc;
void vertex() {
	vc = COLOR;
	float u0;
	vec3 vv = VERTEX;
	vec3 nn = NORMAL;
	buk(vv, nn, u0);
	VERTEX = vv;
	NORMAL = nn;
	vs = u0;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((1.0) - (vs))); hd_k *= (hd_ken(((1.0 - vs) - sonum * 1.05) - (0.0))); }
	float w = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.08);
	float sirt = smoothstep(0.62 - w, 0.62 + w, vc.g);
	ALBEDO = mix(c1, c0, sirt * 0.5);
	ROUGHNESS = 1.0;
	float pw = max(fwidth(vs), 1e-4);
	float p = 1.0 - smoothstep(0.03 - pw, 0.03 + pw, abs(vs - nabiz));
	EMISSION = vec3(0.25, 0.79, 0.94) * 1.6 * p;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.12 - w, -0.12 + w, nl));
	b = mix(b, c0, smoothstep(0.48 - w, 0.48 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""

const DAMAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.086, 0.337, 0.643);
uniform vec3 c1 : source_color = vec3(0.25, 0.79, 0.94);
uniform vec3 c2 : source_color = vec3(0.84, 1.0, 1.0);
uniform float parlak = 1.6;
uniform float titre = 0.012;
uniform float sik = 20.0;
//EGRI
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	float hz = mix(sik, sik * 0.25, vc.g);
	float adim = floor(TIME * hz);
	float k = h1(adim + vc.b * 31.0 + floor(VERTEX.z * 5.0) * 7.0) - 0.5;
	float k2 = h1(adim * 1.7 + vc.b * 17.0 + floor(VERTEX.z * 5.0) * 3.0) - 0.5;
	VERTEX.xy += vec2(k, k2) * titre * (1.6 - vc.g);
	float u0;
	vec3 vv = VERTEX;
	vec3 nn = NORMAL;
	buk(vv, nn, u0);
	VERTEX = vv;
	NORMAL = nn;
	vs = u0;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((1.0) - (vs))); hd_k *= (hd_ken(((1.0 - vs) + vc.g * 0.08 - sonum * 1.12) - (0.0))); }
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	float pw = max(fwidth(vs), 1e-4);
	float p = 1.0 - smoothstep(0.04 - pw, 0.04 + pw, abs(vs - nabiz));
	float e = 0.6 - vc.g * 0.12 - p * 0.3;
	float cek = smoothstep(e - w, e + w, m);
	float ana = smoothstep(0.22 - w, 0.22 + w, m);
	vec3 col = mix(c0, c1, ana);
	ALBEDO = mix(col, c2 * parlak * (1.0 + p * 0.6), cek);
	if (hd_k < 0.5) { discard; }
}
"""

static var _sh := {}


static func _shader(tur: String) -> Shader:
	if not _sh.has(tur):
		var s := Shader.new()
		s.code = Game.sh((GOVDE_SH if tur == "g" else DAMAR_SH).replace("//EGRI", EGRI))
		_sh[tur] = s
	return _sh[tur]


## Bükülen yılan balığı: gövde + sırt / yan damarları + baş damarları
static func _yilan(v: Dictionary) -> Dictionary:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var mg := ShaderMaterial.new()
	mg.shader = _shader("g")
	var md := ShaderMaterial.new()
	md.shader = _shader("d")
	for k in 3:
		mg.set_shader_parameter("c%d" % k, Color(RENK[k]))
		md.set_shader_parameter("c%d" % k, Color(DAMAR[k]))
	for e in [["govde", mg], ["damar", md], ["bas_damar", md]]:
		var m := MeshInstance3D.new()
		m.mesh = (v.get("m", {}) as Dictionary).get(e[0])
		m.material_override = e[1]
		m.top_level = true
		m.custom_aabb = Game.yol_kutusu()   # gölgelendirici dünyaya büker
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if e[0] == "govde" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(m)
		m.global_transform = Transform3D.IDENTITY
	return {"kok": kok, "mats": [mg, md]}


static func _ayar(y: Dictionary, ad: String, deger) -> void:
	for m in y["mats"]:
		(m as ShaderMaterial).set_shader_parameter(ad, deger)


## Yoğun yol (elden başa) → baştan ele eşit aralıklı 96 nokta; Lv: görünen uzunluk (elden ölçülür)
static func _ver(y: Dictionary, pts: PackedVector3Array, Lv: float) -> void:
	if pts.size() < 2:
		return
	var cum := PackedFloat32Array()
	cum.resize(pts.size())
	cum[0] = 0.0
	for i in range(1, pts.size()):
		cum[i] = cum[i - 1] + pts[i].distance_to(pts[i - 1])
	Lv = clampf(Lv, 0.05, maxf(0.05, cum[cum.size() - 1]))
	var out := PackedVector3Array()
	out.resize(N)
	var j := 0
	for k in N:
		var dist := Lv * (1.0 - float(k) / float(N - 1))   # baş (k = 0) elden Lv uzakta
		while j < pts.size() - 2 and cum[j + 1] < dist:
			j += 1
		while j > 0 and cum[j] > dist:
			j -= 1
		var sg := maxf(cum[j + 1] - cum[j], 1e-5)
		out[k] = pts[j].lerp(pts[j + 1], clampf((dist - cum[j]) / sg, 0.0, 1.0))
	_ayar(y, "yol", out)
	_ayar(y, "boy", Lv)
	_ayar(y, "ara", Lv / float(N - 1))


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Elden ileri dalgalı beden (hedefe yaklaşma ya da boş kamçı): dalga arkadan öne yürür, zamanla söner
static func _dalga(pts: PackedVector3Array, a: Vector3, q: Vector3, x: float) -> void:
	var sag := _yassi(q - a).cross(Vector3.UP)
	var L := a.distance_to(q)
	var n := maxi(10, int(L / 0.2))
	var sal := 0.5 * exp(-x * 2.5) + 0.08
	for i in n + 1:
		var w := float(i) / n
		var z := sin(PI * w)
		pts.append(a + (q - a) * w + sag * sin(w * 8.0 - x * 16.0) * sal * z
			+ Vector3.UP * (0.35 * z * exp(-x * 2.0) + cos(w * 6.0 - x * 13.0) * sal * 0.35 * z))


## Avuç önünde oval kısa baş ve dar boyun (mühürden sonra, salınımdan 0.3 sn önce)
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": c}
	pj.after(maxf(0.0, rt - 0.3), func():
		_on_bas(pj, v, tut))


static func _on_bas(pj, v: Dictionary, tut: Dictionary) -> void:
	if not is_instance_valid(tut["c"]):
		return
	var y := _yilan(v)
	_ayar(y, "sonum", 1.0)
	Sfx.play("rai_eda_topla", (tut["c"] as Node3D).global_position, 1.5, 0.45)
	O.surec(y["kok"], 0.34, func(x: float):
		var cx = tut["c"]
		if not is_instance_valid(cx):
			_ayar(y, "sonum", 1.0)
			return
		var a: Vector3 = pj.live_hand(cx, true)
		var f: Vector3 = cx.face_dir()
		var pts := PackedVector3Array([a, a + f * 0.25 + Vector3.UP * 0.04 * sin(x * 20.0), a + f * 0.55 + f.cross(Vector3.UP) * 0.05 * sin(x * 17.0)])
		_ver(y, pts, 0.6)
		_ayar(y, "sonum", clampf(1.0 - x / 0.25, 0.0, 1.0)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.9)
	var tut := {"c": c, "t": tt}   # gecikmeli işlerde düğüm yerine tutucu (silinmiş düğüm yakalanmaz)
	if tt == null:   # tutacak kimse yok: kamçı öne savrulur, boşta kopar
		if not v.is_empty():
			_bos(pj, v, tut)
		return
	pj.st(tt, "bind", 2.0)
	if not v.is_empty():
		_sar(pj, v, tut)
	pj.every(2.0, 0.4, func(_i, _k):
		var tx = tut["t"]
		var cx = tut["c"]
		if is_instance_valid(tx) and is_instance_valid(cx) and pj.live(tx):
			A.isik((tx as Node3D).global_position + Vector3.UP, 2.2, 6.0, 0.18)
			tut["nabiz"] = Time.get_ticks_msec() / 1000.0
			tx.take_hit(pj.inf(cx, ID, 0.25, {"knock": 0.0, "kind": "light", "element": "raiton"})), Callable())
	Sfx.play("thunder", tt.global_position, 1.5)


## Boş kamçı: 0.2 sn'de 7 m öne uzanır, ucu kırılıp çözülür
static func _bos(pj, v: Dictionary, tut: Dictionary) -> void:
	var y := _yilan(v)
	Sfx.play("slash", (tut["c"] as Node3D).global_position, 1.4, 0.6)
	O.surec(y["kok"], 0.36, func(x: float):
		var cx = tut["c"]
		if not is_instance_valid(cx):
			_ayar(y, "sonum", 1.0)
			return
		var a: Vector3 = pj.live_hand(cx, true)
		var pts := PackedVector3Array()
		_dalga(pts, a, a + cx.face_dir() * 7.0, x)
		_ver(y, pts, 7.4 * clampf(x / 0.2, 0.05, 1.0))
		_ayar(y, "sonum", clampf((x - 0.2) / 0.16, 0.0, 1.0)))


## Sarma: 0-0.15 sn baş hedefe atılır, 0.15-0.4 geniş yayla dolanır, halkalar sıkışır; 2.0'da kuyruk çözülür, halkalar kopar
static func _sar(pj, v: Dictionary, tut: Dictionary) -> void:
	var y := _yilan(v)
	var yon := 1.0 if randf() < 0.5 else -1.0
	var hal := {"bitti": false, "son": 0.0}
	Sfx.play("rai_eda_salim", (tut["c"] as Node3D).global_position, 1.2, 0.7)
	O.surec(y["kok"], 2.45, func(x: float):
		_sar_kare(pj, v, y, tut, hal, yon, x))


static func _sar_kare(pj, v: Dictionary, y: Dictionary, tut: Dictionary, hal: Dictionary, yon: float, x: float) -> void:
	var cx = tut["c"]
	var tx = tut["t"]
	var gecerli: bool = is_instance_valid(cx) and is_instance_valid(tx) and pj.live(tx)
	if not hal["bitti"] and (not gecerli or x >= 2.0):   # bağ bitti / yapan ya da hedef kayboldu: eski teller temizlenir
		hal["bitti"] = true
		hal["son"] = x
		if is_instance_valid(tx):
			_kop(v, (tx as Node3D).global_position + Vector3.UP * float(hal.get("orta", 1.0)), float(hal.get("r", 0.5)))
	if hal["bitti"]:
		_ayar(y, "sonum", clampf((x - float(hal["son"])) / 0.3, 0.0, 1.0))
		if not gecerli:
			(y["kok"] as Node3D).visible = false
			return
	var a: Vector3 = pj.live_hand(cx, true)
	var tn: Node3D = tx
	var hb: float = float(tn.get("height")) if tn.get("height") != null else 1.8
	var hr: float = float(tn.get("radius")) if tn.get("radius") != null else 0.4
	var orta := hb * 0.55
	var merkez := tn.global_position + Vector3.UP * orta
	var q := merkez - _yassi(merkez - a) * (hr + 0.5)
	var pts := PackedVector3Array()
	_dalga(pts, a, q, x)
	var La := 0.0
	for i in range(1, pts.size()):
		La += pts[i].distance_to(pts[i - 1])
	# halkalar: geniş yaydan sıkışan sarmala (1.8 tur, göğüsten dize); sıkılık zamanla artar, çözülürken gevşer
	var sk := clampf((x - 0.15) / 0.35, 0.0, 1.0)
	var r_son := hr + lerpf(0.3, 0.07, sk * sk)
	if hal["bitti"]:
		r_son += 0.25 * clampf((x - float(hal["son"])) / 0.3, 0.0, 1.0)
	hal["r"] = r_son
	hal["orta"] = orta
	var a0 := atan2(q.z - merkez.z, q.x - merkez.x)
	var r0 := Vector2(q.x - merkez.x, q.z - merkez.z).length()
	var Lc := 0.0
	var onceki := pts[pts.size() - 1]
	for i in range(1, 55):
		var w := float(i) / 54.0
		var aci := a0 + w * 1.8 * TAU * yon
		var r := lerpf(r0, r_son, minf(1.0, w * 2.2))
		var h := (-0.42 * w + 0.12 * sin(w * PI)) * hb
		var p := merkez + Vector3(cos(aci) * r, h + 0.03 * sin(x * 30.0 + w * 9.0) * sk, sin(aci) * r)
		Lc += p.distance_to(onceki)
		onceki = p
		pts.append(p)
	_ver(y, pts, La * clampf(x / 0.15, 0.02, 1.0) + Lc * clampf((x - 0.15) / 0.25, 0.0, 1.0))
	# hasar anında elden başa yürüyen akım dalgası
	var gecen := Time.get_ticks_msec() / 1000.0 - float(tut.get("nabiz", -10.0))
	_ayar(y, "nabiz", 1.0 - gecen / 0.22 if gecen < 0.3 else -2.0)
	if x > 0.15 and not hal.get("sardi", false):
		hal["sardi"] = true
		Sfx.play("rai_eda_vurus", merkez, 1.3, 0.7)
		A.kivilcim(merkez, 8, Vector3.UP, 80.0, 2.0, 5.0, ["D6FFFF", "40C9EF"])
		var g := A.zemin(merkez)
		if merkez.y - g.y < 2.5:
			O.YI.ekle(g, 1.4, O.YI.YANIK, 4.0)


## Halkalar dışa kopar: hedefin çevresinde kısa lifler açılıp söner
static func _kop(v: Dictionary, at: Vector3, r: float) -> void:
	var k := A.kanal(v, "kopma", "D", {"yuru": 0.0, "titre": 0.04, "sik": 26.0})
	O.sahne().add_child(k)
	k.global_position = at
	k.rotation.y = randf() * TAU
	var s0 := maxf(0.6, r / 0.42)
	O.surec(k, 0.4, func(x: float):
		k.scale = Vector3.ONE * s0 * (1.0 + 0.5 * x / 0.4)
		k.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.2)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	Sfx.play("rai_eda_sonme", at, 1.2, 0.6)
