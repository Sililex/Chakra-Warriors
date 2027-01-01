extends RefCounted
## Ketsueki Henkan no Jutsu v2 (Suiton rehberi kart 015): kızıldan berrak suya dönüşen ince aktarım hattı.
## Oynanış eskisiyle birebir (suiton_g16.ketsueki_henkan): menzil 4.5 (yoksa uyarı), meşguliyet 2.3, "push" 1.0, hedef bağlı 2.1,
## 2.0 sn × 0.05 sn: kol ve bacaklar 1.0 → 0.62 incelir (gerçek kemik), 5 adımda bir 0.32 hasar (siper deler), hasarın 0.6'sı can,
## chakra +%2; sonda canı %30 altındaysa kurur (güçlü hedefi Combat kırpar), değilse 1.0 hasar + 1.2 sersemletme; incelme 1.5 sn sonra geri.
## Görsel: plan/blender/suiton/v2/ketsueki_henkan_no_jutsu.py → data/fx_ketsueki_henkan_no_jutsu.bin. Hedefin göğsünde tek koyu nabız,
## iki ince kavisli hat; hat üzerindeki dönüşüm çizgisi hedefe doğru yavaşça ilerler (kızıl → açık camgöbeği), avuca yalnız arıtılmış
## damlalar ulaşır; şifa anında avuçta halka kapanır. Hedef ölür / kurtulursa hat hemen çözülür.

const ID := "ketsueki_henkan_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

## İki paletli hat: R (köşe kırmızısı = hedef→avuç) < esik ise kızıl akış (R paleti), değilse arıtılmış su (J paleti); sınır kesik
const HAT_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform vec3 r0 : source_color; uniform vec3 r1 : source_color; uniform vec3 r2 : source_color;
uniform vec3 c0 : source_color; uniform vec3 c1 : source_color; uniform vec3 c2 : source_color;
instance uniform float esik = 1.0;    // dönüşüm çizgisi (R)
instance uniform float sonum = 0.0;
instance uniform float salinim = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
varying float kiz;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	float t = TIME + evre;
	float m = sin(vc.r * 3.14159);
	VERTEX.x += sin(t * 5.0 + vc.r * 9.0) * salinim * m;
	VERTEX.y += cos(t * 4.3 + vc.r * 7.0) * salinim * 0.6 * m;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + evre;
	float k = vc.r - esik + (fract(sin(floor(UV.x * 40.0 - t * 6.0) * 12.9898) * 43758.5) - 0.5) * 0.04;
	float w = max(fwidth(k), 1e-4);
	kiz = 1.0 - smoothstep(-w, w, k);
	float d = vc.a - sonum * 1.15 + (fract(sin(UV.x * 91.7 + vc.b * 13.0) * 4375.5) - 0.5) * 0.12;
	{ hd_k *= (hd_ken((d) - (0.0))); }
	// akan açık çizgi (G) yalnız arıtılmış kısımda
	float ak = hd_ken((fract(UV.x * 6.0 - t * 2.5)) - (0.82)) * vc.g;
	vec3 ana = mix(c1, r1, kiz);
	vec3 ac = mix(c2, r2, kiz);
	ALBEDO = mix(ana, ac, ak * (1.0 - kiz * 0.6));
	ROUGHNESS = 0.6;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 koyu = mix(c0, r0, kiz);
	vec3 ana = mix(c1, r1, kiz);
	vec3 b = mix(koyu, ana, smoothstep(-0.1 - w, -0.1 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(ana, vec3(0.02)) * 0.85;
	float r = 1.0 - max(dot(NORMAL, VIEW), 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * step(0.8, r) * max(nl + 0.3, 0.0) * 0.5;
}
"""
static var _hat: ShaderMaterial = null


static func _hat_mat() -> ShaderMaterial:
	if _hat == null:
		var sh := Shader.new()
		sh.code = Game.sh(HAT_SH)
		_hat = ShaderMaterial.new()
		_hat.shader = sh
		for k in 3:
			_hat.set_shader_parameter("r%d" % k, Color(O.AILE["R"][k]))
			_hat.set_shader_parameter("c%d" % k, Color(O.AILE["J"][k]))
	return _hat


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 4.5)
	if tt == null:
		if c == Game.player:
			Hud.msg("Ketsueki Henkan: kanını çekecek kadar yakın hedef yok", Color(0.75, 0.2, 0.25))
		return
	pj.busy(c, 2.3)
	pj._face(c, tt)
	pj.anim(c, "push", 1.0)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	pj.st(tt, "bind", 2.1)
	Combat.popup_text(tt.global_position + Vector3.UP * 2.6, "Kanı çekiliyor!", Color(0.85, 0.2, 0.25))
	Sfx.play("absorb", tt.global_position, 0.8)
	var m0 = tt.get("model")
	var mw = weakref(m0) if m0 else null
	var h := {"a": tt.global_position + Vector3.UP * 1.1, "b": pj.hand_pos(c), "k": 0.0, "bitti": false, "kopuk": false}
	_gorsel(v, pj, h, cw, tw)
	var drain = func(i, k):
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			h["kopuk"] = true
			return
		h["a"] = x.global_position + Vector3.UP * 1.1
		h["b"] = pj.hand_pos(cc)
		h["k"] = k
		var m = mw.get_ref() if mw else null
		if m != null and m.get("overlay") != null:   # kurban kuruyup büzülür: kol ve bacaklar incelir (gerçek kemik)
			var th = lerpf(1.0, 0.62, k)
			for bn in ["LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerArm", "RightLowerArm"]:
				m.overlay.bulk[bn] = th
		if i % 5 == 4:
			var info = pj.inf(cc, ID, 0.32, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true})
			x.take_hit(info)
			pj.heal(cc, float(info.get("dmg", 10.0)) * 0.6)
			if "chakra" in cc:
				cc.chakra = minf(cc.max_chakra, cc.chakra + cc.max_chakra * 0.02)
			if i % 10 == 9:
				Sfx.play("water", h["b"], 1.6, 0.25)   # temiz damla sesi
	var fin = func():
		h["bitti"] = true
		var cc = cw.get_ref()
		var x = tw.get_ref()
		var m = mw.get_ref() if mw else null
		if m != null and m.get("overlay") != null:
			var tw2 = m.create_tween()
			tw2.tween_interval(1.5)
			tw2.tween_callback(func():
				if mw.get_ref() != null:
					for bn in ["LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerArm", "RightLowerArm"]:
						mw.get_ref().overlay.bulk.erase(bn))
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var mx = float(x.get("max_hp")) if x.get("max_hp") != null else 100.0
		var hp = float(x.get("hp")) if x.get("hp") != null else mx
		if hp < mx * 0.3:   # kanı tükenen kurban kurur (güçlü hedefte Combat.cap_one_shot kırpar)
			var ex = pj.inf(cc, ID, 1.0, {"knock": 0.0, "kind": "heavy", "pierce_guard": true})
			ex["execute"] = true
			ex["dmg"] = hp + 1.0
			x.take_hit(ex)
			Combat.popup_text(x.global_position + Vector3.UP * 2.8, "Kurudu!", Color(0.85, 0.2, 0.25))
		else:
			x.take_hit(pj.inf(cc, ID, 1.0, {"knock": 4.0, "kind": "heavy", "stun": 1.2, "pierce_guard": true}))
	pj.every(2.0, 0.05, drain, fin)


## Her kare: hat uçları (hedef göğsü / avuç) canlı izlenir; düğümler bir tutucu kökte, gecikmeli çağrılar yalnız sözlük yakalar
static func _gorsel(v: Dictionary, pj, h: Dictionary, cw: WeakRef, tw: WeakRef) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var J := O.su("J")
	var R := O.su("R")
	var hat := _hat_mat()
	var ipler: Array = []
	for q in 2:
		var ip := O.mi(v, "ip", hat, {"esik": 0.85, "salinim": 0.05, "sonum": 1.0})
		ip.set_instance_shader_parameter("evre", q * 2.1)
		kok.add_child(ip)
		ipler.append(ip)
	var nb := O.mi(v, "nabiz", R, {"akis": 1.0, "dalga": 0.0, "kopuk": 0.6})
	kok.add_child(nb)
	var av := O.mi(v, "avuc", J, {"akis": 3.0, "dalga": 0.01, "sonum": 1.0})
	kok.add_child(av)
	var hl := O.mi(v, "halka", J, {"akis": 4.0, "dalga": 0.0, "sonum": 1.0})
	kok.add_child(hl)
	hl.visible = false
	var damlalar: Array = []
	for i in 6:
		var dm := O.mi(v, "damla", R, {"akis": 2.0, "dalga": 0.0})
		dm.visible = false
		kok.add_child(dm)
		damlalar.append([dm, -1.0 - i * 0.18])
	var st := {"t": 0.0, "cozul": 0.0}
	O.surec(kok, 3.2, func(x: float):
		var dt := 1.0 / 60.0
		st["t"] = x
		var a: Vector3 = h["a"]
		var b: Vector3 = h["b"]
		var xx = tw.get_ref()
		var cc = cw.get_ref()
		if xx != null and is_instance_valid(xx) and not bool(h["bitti"]):
			a = xx.global_position + Vector3.UP * 1.1
		if cc != null and is_instance_valid(cc) and not bool(h["bitti"]):
			b = pj.hand_pos(cc)
		if bool(h["kopuk"]) or bool(h["bitti"]):
			st["cozul"] = float(st["cozul"]) + dt
		var coz: float = clampf(float(st["cozul"]) / 0.3, 0.0, 1.0)
		var ab := b - a
		var L := ab.length()
		var k: float = clampf(x / 2.0, 0.0, 1.0)
		var esik := lerpf(0.85, 0.3, k)   # dönüşüm çizgisi hedefe doğru yavaşça ilerler
		if L > 0.1:
			var yan := ab.cross(Vector3.UP).normalized()
			for q in 2:
				var ip: MeshInstance3D = ipler[q]
				ip.global_position = a + yan * (0.05 if q == 0 else -0.05)
				ip.look_at(ip.global_position + ab, Vector3.UP if absf(ab.normalized().y) < 0.98 else Vector3.RIGHT)
				ip.scale = Vector3(1.0 if q == 0 else -1.0, 0.8 + 0.25 * q, L)
				ip.set_instance_shader_parameter("esik", esik)
				ip.set_instance_shader_parameter("sonum", maxf(1.0 - clampf(x / 0.25, 0.0, 1.0), coz))
			# akan damlalar: hedeften avuca, dönüşüm çizgisini geçince arıtılmış suya döner
			var ip0: MeshInstance3D = ipler[0]
			for e in damlalar:
				var dm: MeshInstance3D = e[0]
				e[1] = float(e[1]) + dt * 1.6
				if float(e[1]) > 1.0 and coz <= 0.0:
					e[1] = float(e[1]) - 1.0
				var u: float = float(e[1])
				if u < 0.0 or u > 1.0 or coz > 0.0:
					dm.visible = false
					continue
				dm.visible = true
				var lp := Vector3(0.08 * sin(u * PI * 3.0), 0.35 * sin(u * PI), -u)
				dm.global_position = ip0.global_transform * lp
				dm.look_at(dm.global_position + ab, Vector3.UP if absf(ab.normalized().y) < 0.98 else Vector3.RIGHT)
				dm.scale = Vector3.ONE * (1.0 + 0.3 * sin(u * 9.0))
				dm.material_override = J if u > esik else R
		# nabız: tek koyu atım (ilk 0.5 sn), sonra hat sürerken söner
		nb.global_position = a
		nb.look_at(a + (ab if L > 0.1 else Vector3.FORWARD), Vector3.UP)
		var nu := clampf(x / 0.35, 0.0, 1.0)
		nb.scale = Vector3.ONE * (0.4 + 1.0 * nu)
		nb.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.4, 0.0, 1.0))
		# avuçta arıtılmış su toplanır, şifa anında halka kapanır
		av.global_position = b
		av.rotation.y += 5.0 * dt
		av.scale = Vector3.ONE * (0.5 + 1.0 * k)
		av.set_instance_shader_parameter("sonum", maxf(1.0 - clampf((x - 0.3) / 0.3, 0.0, 1.0), clampf((float(st["cozul"]) - 0.25) / 0.3, 0.0, 1.0)))
		if bool(h["bitti"]) and not bool(h["kopuk"]):
			var hu := clampf(float(st["cozul"]) / 0.35, 0.0, 1.0)
			hl.visible = hu < 1.0
			hl.global_position = b
			hl.rotation = Vector3(0.0, x * 8.0, 0.0)
			hl.scale = Vector3.ONE * (1.6 - 1.1 * hu)
			hl.set_instance_shader_parameter("sonum", clampf((hu - 0.6) / 0.4, 0.0, 1.0)))
