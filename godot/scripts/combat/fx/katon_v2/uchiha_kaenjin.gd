extends RefCounted
## Uchiha Kaenjin v2 (Katon rehberi kart 25): kızıl kare bariyer, kenarlarında yukarı koşan ateş.
## Oynanış eskisiyle birebir (katon_g9.kaenjin): r 4.6, H 13, süre 7; meşguliyet 1.0, "cast" sonra 0.45 sn'de "crouch"; zemin çatlağı,
## sarsıntı 0.45; her 0.1 sn: kare perdeye değen düşman mermisi engellenir (block), kare içindeki düşman 0.25 hasar (knock 14, launch 3,
## burn 3) alıp perdenin 2.2 m dışına atılır. Görsel: plan/blender/katon/v2/uchiha_kaenjin.py → data/fx_uchiha_kaenjin.bin.
## Önce yere oturan ince çerçeve çizilir, sonra çerçeve + damarlar + delikli iç perde yükselir (görüş boşluğu; saydam katman yok, kesme);
## engellenen vuruşta tek noktadan halkalar yayılır; kamera perdenin hemen dışına gelirse iç perde aralanır, çerçeve kalın kalır;
## bitişte üst hat zemine iner.

const ID := "uchiha_kaenjin"
const BOYA := {
	"cerceve": [Vector3(0.17, 0.006, 0.02), Vector3(1.25, 0.085, 0.015), Vector3(2.4, 0.62, 0.04), Vector3(4.6, 3, 0.6), {"sik": Vector2(1, 5), "kontrast": 1.6, "yirt": 0.45, "delik": 0.06, "kontur": 0.12}],
	"damar": [Vector3(0.2, 0.008, 0.02), Vector3(1.35, 0.1, 0.015), Vector3(2.6, 0.8, 0.04), Vector3(4.8, 3.4, 0.8), {"sik": Vector2(0.5, 7), "kontrast": 1.5, "yirt": 0.55, "delik": 0.1, "kontur": 0.1}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## kızıl ağırlıklı F (açık → koyu)
const KIZIL := ["FFE6A8", "FFB321", "FF6A1A", "D83812", "A81E0E", "6E0F0A"]

const PERDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// iç perde: yukarı akan dikey kızıl damar bantları, aralar kesik (görüş boşluğu). Yarı saydamlık yok: yalnız discard.
instance uniform float acik = 0.0;   // kamera yakınken ek aralık
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float boy = UV.x;     // 0 zemin, 1 üst hat
	float en = UV.y;      // 0..1 panel boyu
	float t = TIME + evre;
	float s = n3(vec3(en * 26.0, boy * 3.2 - t * 1.7, evre * 3.0));
	float s2 = n3(vec3(en * 9.0, boy * 1.4 - t * 0.9, evre * 7.0 + 4.0));
	float v = s * 0.65 + s2 * 0.35;
	{ float _d = v - (0.5 + 0.12 * boy + acik * 0.25 + sonum * 0.6); float _w = max(fwidth(_d), 1e-4); { hd_k *= (hd_ken((_d) - (-_w))); } ALPHA = clamp(_d / _w * 0.5 + 0.5, 0.0, 1.0);  }
	vec3 col = vec3(0.43, 0.04, 0.02);
	col = mix(col, vec3(0.69, 0.07, 0.03), hd_ken((v) - (0.6 - 0.1 * (1.0 - boy))));
	col = mix(col, vec3(1.0, 0.45, 0.05), hd_ken((v) - (0.72 - 0.1 * (1.0 - boy))));
	ALBEDO = col;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _pm: ShaderMaterial


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func _perde_mat() -> ShaderMaterial:
	if _pm == null:
		var sh := Shader.new()
		sh.code = Game.sh(PERDE_SH)
		_pm = ShaderMaterial.new()
		_pm.shader = sh
	return _pm


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var r = 4.6
	var H = 13.0
	var DUR = 7.0
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.4)
	_el(pj, c, v)
	Sfx.play("fire", c.global_position, 1.4, 0.5)
	pj.after(0.45, func():
		var c_l0: Node3D = __cw.get_ref()
		if not is_instance_valid(c_l0):
			return
		pj.anim(c_l0, "crouch", 2.0)
		var center = pj.gp(c_l0.global_position)
		GroundFX.add(center, "cracked", r * 0.8 * 0.6, 5.0)
		pj.shake(0.45)
		Sfx.play("fire", center, 0.6)
		var paneller := _kur(v, center, r)
		_iz(v, center, r, DUR)
		var isk := Node3D.new()
		O.sahne().add_child(isk)
		isk.global_position = center + Vector3.UP * 3.0
		var l := O.isik(isk, 4.0, r * 3.0, Color(1.0, 0.18, 0.08))
		# --- oynanış (eski kayıttan birebir)
		pj.every(DUR, 0.1, func(i, _k):
			var c_l1: Node3D = __cw.get_ref()
			if i % 5 == 0:
				_kivilcim(center, r, H)
			if i % 15 == 0:
				Sfx.play("fire", center, 0.5, 0.35)   # düşük sürekli tını
			_kamera(paneller, center, r)
			for n in pj.get_tree().current_scene.get_children():
				if n is Projectile and not n.dead and n.shooter != c_l1 and Combat.hostile(c_l1, n.shooter):
					var w = n.global_position - center
					var hd = maxf(absf(w.x), absf(w.z))   # kare perde
					if hd > r - 1.2 and hd < r + 1.2 and w.y < H + 1.0:
						_dalga(v, center, r, n.global_position)
						n.block()
			for e in pj.enemies_near(c_l1, center, (r + 1.3) * 1.42):
				var w = e.global_position - center
				w.y = 0.0
				if maxf(absf(w.x), absf(w.z)) > r + 1.3:
					continue   # kare perdenin dışında
				if w.length() < 0.1:
					w = Vector3.FORWARD
				pj.hit(c_l1, e.global_position + Vector3.UP, 0.8, pj.inf(c_l1, ID, 0.25, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": w.normalized()}))
				var vn = w.normalized()
				var out_d = (r + 2.2) / maxf(absf(vn.x), absf(vn.z))
				e.global_position = pj.gp(center + vn * out_d)
				_dil(v, center + vn * (r / maxf(absf(vn.x), absf(vn.z))) + Vector3.UP * 1.2, vn)
		, func():
			_bitir(paneller)
			if is_instance_valid(isk):
				var tw := isk.create_tween()
				if l:
					tw.tween_property(l, "light_energy", 0.0, 0.6)
				tw.tween_callback(isk.queue_free)))


## Parmak ucunda kızıl küçük alev (hazırlık 0.45 sn); el kemiğini izler
static func _el(pj, c: Node3D, v: Dictionary) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var el := O.mi(v, "el", _boya("damar"), {"salinim": 0.02, "dalga": 0.01, "akis": 4.0})
	ba.add_child(el)
	el.position = Vector3(0, 0.08, 0)
	el.scale = Vector3.ONE * 0.01
	O.surec(el, 0.6, func(x: float):
		el.scale = Vector3.ONE * (0.01 + 1.1 * clampf(x / 0.12, 0.0, 1.0))
		el.set_instance_shader_parameter("sonum", clampf((x - 0.42) / 0.18, 0.0, 1.0)))
	pj.free_after(0.7, ba)


## Dört yan: her biri çerçeve + damar + iç perde; yere oturan ince çerçeve (0-0.15) → yükseliş (0.15-0.55)
static func _kur(v: Dictionary, center: Vector3, r: float) -> Array:
	var uzak := O.kamera_uzak(center)
	var K := _boya("cerceve")
	var out := []
	for k in 4:
		var yon := Vector3.FORWARD.rotated(Vector3.UP, k * PI * 0.5)
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_position = center + yon * r
		kok.look_at(kok.global_position + yon, Vector3.UP)   # -Z dışarı: görsel normal = gerçek engelleme yönü
		var cer := O.mi(v, "cerceve", K, {"dalga": 0.08, "salinim": 0.22, "akis": 3.2})
		kok.add_child(cer)
		var dam: MeshInstance3D = null
		if uzak < 45.0:
			dam = O.mi(v, "damar", _boya("damar"), {"dalga": 0.05, "salinim": 0.15, "akis": 3.8})
			kok.add_child(dam)
		var per := O.mi(v, "perde", _perde_mat())
		kok.add_child(per)
		for n in [cer, dam, per]:
			if n:
				n.scale = Vector3(1.0, 0.02, 1.0)
		var gec := k * 0.04
		var tw := kok.create_tween()
		tw.tween_interval(0.15 + gec)
		tw.tween_method(func(x: float):
			var e := 1.0 - pow(1.0 - x, 3.0)
			cer.scale = Vector3(1.0, maxf(0.02, e), 1.0)
			if dam:
				dam.scale = Vector3(1.0, maxf(0.02, clampf((x - 0.15) / 0.85, 0.0, 1.0)), 1.0)
			per.scale = Vector3(1.0, maxf(0.02, clampf((x - 0.25) / 0.75, 0.0, 1.0)), 1.0), 0.0, 1.0, 0.4)
		out.append({"kok": kok, "per": per, "yon": yon, "cer": cer, "dam": dam})
	return out


## Kamera perdenin hemen dışına düşerse o yanın iç perdesi aralanır (içerisi görünür); çerçeve kalın kalır
static func _kamera(paneller: Array, center: Vector3, r: float) -> void:
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	if cam == null:
		return
	var w: Vector3 = cam.global_position - center
	for p in paneller:
		var per = p["per"]
		if not is_instance_valid(per):
			continue
		var yon: Vector3 = p["yon"]
		var yakin: bool = w.dot(yon) > r - 1.0 and absf(w.dot(yon.cross(Vector3.UP))) < r + 4.0
		per.set_instance_shader_parameter("acik", 1.0 if yakin else 0.0)


## Engellenen vuruş: mermi noktasında, o yanın düzleminde yayılan üç halka (+ çan sesi)
static func _dalga(v: Dictionary, center: Vector3, r: float, p: Vector3) -> void:
	var w := p - center
	var yon := Vector3(signf(w.x), 0, 0) if absf(w.x) > absf(w.z) else Vector3(0, 0, signf(w.z))
	if yon == Vector3.ZERO:
		yon = Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yan := yon.cross(Vector3.UP)
	kok.global_position = center + yon * r + yan * clampf(w.dot(yan), -r, r) + Vector3.UP * clampf(w.y, 0.4, 12.5)
	kok.look_at(kok.global_position + yon, Vector3.UP)
	var d := O.mi(v, "dalga", _boya("damar"), {"salinim": 0.0, "dalga": 0.01, "ton_kay": 0.3})
	kok.add_child(d)
	O.surec(kok, 0.45, func(x: float):
		d.scale = Vector3.ONE * (0.4 + 2.8 * (1.0 - pow(1.0 - x / 0.45, 2.0)))
		d.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - x / 0.45))
		d.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	var l := O.isik(kok, 3.0, 5.0, Color(1.0, 0.25, 0.1))
	if l:
		l.position = Vector3(0, 0, -0.6)
	Sfx.play("clink", p, 0.6, 0.7)


## Değen düşmanı yalayan dil kümesi (yan düzleminden dışa)
static func _dil(v: Dictionary, p: Vector3, vn: Vector3) -> void:
	var d := O.mi(v, "dil", _boya("cerceve"), {"salinim": 0.06, "dalga": 0.03})
	O.sahne().add_child(d)
	d.global_position = p
	var uy := (Vector3.UP + vn * 0.6).normalized()   # diller dışa yatık yukarı
	var ux := uy.cross(vn).normalized() if uy.cross(vn).length() > 0.1 else Vector3.RIGHT
	d.global_basis = Basis(ux, uy, ux.cross(uy))
	O.surec(d, 0.5, func(x: float):
		d.scale = Vector3.ONE * 1.6 * clampf(x / 0.08, 0.05, 1.0)
		d.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	Sfx.play("fire", p, 1.1, 0.6)


## Perdenin üstünden yükselen kıvılcımlar (eski 0.5 sn aralık)
static func _kivilcim(center: Vector3, r: float, H: float) -> void:
	var uzak := O.kamera_uzak(center)
	if uzak > 45.0:
		return
	var k := O.kor(10 if uzak < 15.0 else 4, r * 0.9, Vector3.UP, 15.0, 2.0, 5.0, true, false)
	O.sahne().add_child(k)
	k.global_position = center + Vector3.UP * H * 0.45
	k.get_tree().create_timer(1.0).timeout.connect(k.queue_free)


## Zemin: kare kavruk çerçeve izi + çevre yanığı
static func _iz(v: Dictionary, center: Vector3, r: float, dur: float) -> void:
	if WaterWaves.ground_on_water(center, r, "fire"):
		return
	O.YI.ekle(center, r * 1.1, O.YI.YANIK, dur + 2.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(r * 2.55, 3.0, r * 2.55)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = center + Vector3.UP * 0.4
	var tw := dc.create_tween()
	tw.tween_interval(dur + 2.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)


## Bitiş: üst hat zemine iner (0.6 sn), sonra yanlar silinir
static func _bitir(paneller: Array) -> void:
	for p in paneller:
		var kok = p["kok"]
		if not is_instance_valid(kok):
			continue
		var parts := [p["cer"], p["dam"], p["per"]]
		var tw: Tween = kok.create_tween()
		tw.tween_method(func(x: float):
			for n in parts:
				if is_instance_valid(n):
					n.scale = Vector3(1.0, maxf(0.02, 1.0 - x * x), 1.0)
					n.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0)), 0.0, 1.0, 0.6)
		tw.tween_callback(kok.queue_free)
