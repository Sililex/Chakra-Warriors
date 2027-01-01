extends RefCounted
## Kirin v2 (Raiton rehberi kart 022, palet G; kaynak refs/kirin/Kirin.png + Kirin2.png): fırtına tabanından dalan yıldırım ejderi.
## Oynanış eskisiyle birebir (raiton_g18.kirin / LightningFX.kirin): hedef 45 m (yoksa nişan noktası 20-40 m), bulut hedefin 30 m üstünde
## ve 10 m önünde, gök kararır (hava sistemi kendisi dağıtır), 0.35 sn ejder belirir (0.6 sn iner), 1.4 sn hedef konumu yenilenir ve
## dalış başlar (0.8 sn, k*k), temasta 7 m küre: hasar x3.0, stun 2, knock 18, launch 8; ekran sarsıntısı 2.0.
## Görsel: plan/blender/raiton/v2/kirin.py → data/fx_kirin.bin. Bulut içi altı vurgu 0.20 + 0.18k sn; boynuz ve kaşlar önce belirir,
## dalışta gövde kuyruktan başlayarak kısalır (kesit sayısı azalır, damarlar sıkışmaz); temasta tek dik kanal + iki halka + zemin kökleri + toz.
## Sonradan çalışan işler yapanı / hedefi yalnız sözlük tutucuyla görür (silinen düğüm yakalanmaz).

const ID := "kirin"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const BULUT := ["4A5F8A", "263C67", "141E36"]
const TOZ := ["C9A57E", "8C6E52", "4E3D30"]
const KAYA := ["8E8478", "5E574F", "2F2B27"]

## Ejderin gövdesi: koyu fırtına kütlesi + içinde burundan kuyruğa koşan kırık şimşek damarları + parlak siluet kenarı (düz mavi dolgu değil)
const GOVDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.10, 0.16, 0.36);
uniform vec3 c1 : source_color = vec3(0.24, 0.52, 0.95);
uniform vec3 c2 : source_color = vec3(0.85, 0.96, 1.0);
instance uniform float sonum = 0.0;
instance uniform float yuru = 2.0;
instance uniform float titre = 0.0;
instance uniform float sik = 12.0;
instance uniform float evre = 0.0;
instance uniform float guc = 1.0;
varying vec4 vc; varying vec3 yp; varying vec3 yn;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex() { vc = COLOR; yp = VERTEX; yn = NORMAL; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = min(yuru - vc.r, vc.a + vc.g * 0.6 - sonum * 1.6);
	{ hd_k *= (hd_ken((d) - (0.0))); }
	float adim = floor((TIME + evre) * 9.0);
	vec3 q = yp * vec3(0.95, 0.95, 0.42) + vec3(0.0, 0.0, -TIME * 2.4);
	float a1 = n3(q * 1.1 + adim * 0.13);
	float a2 = n3(q * 2.7 + a1 * 2.0 + adim * 0.31);
	float dm1 = 1.0 - abs(a1 * 2.0 - 1.0);
	float dm2 = 1.0 - abs(a2 * 2.0 - 1.0);
	float ust = yn.y * 0.5 + 0.5;
	float ton = ust * 0.55 + a2 * 0.45;
	vec3 col = mix(c0 * 0.45, c0 * 1.25, hd_sm(0.30, 0.36, ton));
	col = mix(col, c1 * 0.85, hd_sm(0.60, 0.66, ton));
	col = mix(col, c1 * 1.25, hd_sm(0.80, 0.86, dm2) * 0.8);
	col = mix(col, c2 * 1.9, hd_sm(0.93, 0.965, dm1));
	float k = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	col = mix(col, c1 * 1.5, hd_sm(0.62, 0.70, k));
	col = mix(col, c2 * 1.8, hd_sm(0.84, 0.90, k));
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""
static var _gm: ShaderMaterial = null


static func _govde_mat() -> ShaderMaterial:
	if _gm == null:
		var sh := Shader.new()
		sh.code = Game.sh(GOVDE_SH)
		_gm = ShaderMaterial.new()
		_gm.shader = sh
	return _gm


static func _bak(n: Node3D, d: Vector3) -> void:
	if d.length() > 0.01 and n.is_inside_tree():
		var u := d.normalized()
		n.global_basis = Basis.looking_at(u, Vector3.UP if absf(u.y) < 0.98 else Vector3.RIGHT)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var js = Jutsu
	var v := O.yukle(ID)
	var tg = js._tg(c, t, 45.0)
	var pos: Vector3 = tg.global_position if tg else js._ground(js._aim_ground(c, t, 20.0, 40.0))
	var fw: Vector3 = js._aim_flat(c, t)
	var cloud_at: Vector3 = js._ground(pos) + Vector3.UP * 30.0 + fw * 10.0
	Sfx.play("thunder", cloud_at, 0.6)
	if Game.world and Game.world.get("env"):   # gök gerçekten kararır; hava sistemi bulutu kendi hızıyla dağıtır
		Game.world.env.overcast = maxf(float(Game.world.env.overcast), 1.0)
	var h := {"c": c, "tg": tg, "pos": pos, "bas": null}
	var uzak := O.kamera_uzak(cloud_at)
	var G := O.simsek("G", 1.7)
	# ---------------- bulut: koyu, düz, loblu taban (yavaş döner) + dallanan damarlar
	var bk := Node3D.new()
	O.sahne().add_child(bk)
	bk.global_position = cloud_at
	bk.rotation.y = randf() * TAU
	var bu := O.mi(v, "bulut", O.govde(BULUT), {"sonum": 1.0})
	bk.add_child(bu)
	var dm := O.mi(v, "sert_damar", G, {"yuru": 0.0, "titre": 0.25, "sik": 10.0})
	bk.add_child(dm)
	var bl := O.isik(bk, 0.0, 60.0)
	if bl:
		bl.position = Vector3(0, -4, 0)
	var vur: Array = []
	if uzak < 90.0:
		for k in 6:
			var vm := O.mi(v, "sert_vurgu%d" % (k % 3), G, {"yuru": 0.0, "titre": 0.2, "sik": 14.0})
			var a := randf() * TAU
			var r := randf_range(4.0, 15.0)
			vm.position = Vector3(cos(a) * r, -2.8 + randf_range(-0.6, 0.3), sin(a) * r)
			vm.rotation.y = randf() * TAU
			vm.visible = false
			bk.add_child(vm)
			vur.append([vm, 0.2 + 0.18 * k])
	O.surec(bk, 3.6, func(x: float):
		var ac := clampf(x / 0.6, 0.0, 1.0)
		var son := clampf((x - 3.0) / 0.6, 0.0, 1.0)
		bk.scale = Vector3.ONE * (0.35 + 0.65 * (1.0 - pow(1.0 - ac, 2.0)))
		bk.rotation.y += 0.15 / 60.0
		bu.set_instance_shader_parameter("sonum", maxf(1.0 - ac, son))
		dm.set_instance_shader_parameter("yuru", 0.0 if x < 0.15 else clampf((x - 0.15) / 0.5, 0.0, 2.0))
		dm.set_instance_shader_parameter("sonum", clampf((x - 2.6) / 0.5, 0.0, 1.0))
		var parla := 0.0
		for e in vur:
			var vm: MeshInstance3D = e[0]
			var u := (x - float(e[1])) / 0.12
			vm.visible = u >= 0.0 and u < 1.0
			if vm.visible:
				vm.set_instance_shader_parameter("yuru", clampf(u * 4.0, 0.0, 2.0))
				vm.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0))
				parla = maxf(parla, 1.0 - u)
		if bl:
			bl.light_energy = 1.2 * ac * (1.0 - son) + 5.0 * parla)
	Sfx.play("thunder", cloud_at, 0.45, 0.4)
	# ---------------- 0.35 sn: ejder buluttan iner, atana bakar (boynuz ve kaşlar önce)
	var tree: SceneTree = O.sahne().get_tree()
	tree.create_timer(0.35).timeout.connect(func():
		var hd := Node3D.new()
		O.sahne().add_child(hd)
		var parc := {}
		for ad in ["ejder_govde", "ejder_bas", "sert_agiz", "sert_goz", "sert_ejder_hat"]:
			var p := O.mi(v, ad, _govde_mat() if ad.begins_with("ejder") else G, {"yuru": 0.0, "titre": 0.15 if ad == "sert_ejder_hat" else 0.0, "sik": 12.0})
			hd.add_child(p)
			parc[ad] = p
		var bas: Vector3 = js._ground(Vector3(h["pos"])) + Vector3.UP * 11.0 + fw * 4.0
		hd.global_position = bas + Vector3.UP * 6.0
		var cc = h["c"]
		var bak: Vector3 = (cc.global_position + Vector3.UP * 9.0) if is_instance_valid(cc) else bas - fw
		_bak(hd, bak - hd.global_position)
		h["bas"] = hd
		h["parc"] = parc
		var y0: Vector3 = hd.global_position
		var lh := O.isik(hd, 3.0, 22.0)
		if lh:
			lh.position = Vector3(0, -2, -3)
		var sure := {"x": 0.0}
		var tw := hd.create_tween()
		tw.tween_method(func(x: float):
			var k := clampf(x / 0.6, 0.0, 1.0)
			hd.global_position = y0.lerp(bas, 1.0 - pow(1.0 - k, 2.0)) + Vector3(0, sin(x * 5.0) * 0.25, 0)   # bulut önünde kıvrım / nefes
			for ad in parc:
				(parc[ad] as MeshInstance3D).set_instance_shader_parameter("yuru", clampf(x / 0.45, 0.0, 2.0)), 0.0, 1.05, 1.05)
		Sfx.play("thunder", bas, 0.9))
	# ---------------- 1.4 sn: hedef konumu yenilenir, ejder dalar (gövde kuyruktan kısalır)
	tree.create_timer(1.4).timeout.connect(func():
		var t2 = h["tg"]
		if t2 != null and is_instance_valid(t2):
			h["pos"] = t2.global_position
		var head = h["bas"]
		if head == null or not is_instance_valid(head):
			return
		var hp: Vector3 = h["pos"]
		var parc: Dictionary = h["parc"]
		var start: Vector3 = head.global_position
		var tw = head.create_tween()
		tw.tween_method(func(k: float):
			var p: Vector3 = start.lerp(hp, k * k)
			head.global_position = p
			if hp.distance_to(p) > 0.5:
				_bak(head, hp - p)
			var kis := 1.0 - 0.55 * k * k
			for ad in ["ejder_govde", "sert_ejder_hat"]:
				(parc[ad] as MeshInstance3D).set_instance_shader_parameter("yuru", kis), 0.0, 1.0, 0.8)
		tw.tween_callback(func():
			var g: Vector3 = js._ground(hp)
			_carp(pj, v, g, uzak)
			var c2 = h["c"]
			if is_instance_valid(c2):
				Combat.hit_sphere(c2, hp + Vector3.UP, 7.0, js._inf(c2, ID, 3.0, {"stun": 2.0, "knock": 18.0, "launch": 8.0}))
			Sfx.play("thunder", hp, 1.0)
			Sfx.play("boom", hp, 0.6)
			if Game.world:
				Game.world.env.add_shake(2.0)
			if is_instance_valid(head):
				head.queue_free()))


## Temas: tek dik kanal (yukarıdan iner) + iki yatay halka + zemine yayılan kökler + yükselen toz + kaya kırıntısı + yanık
static func _carp(pj, v: Dictionary, g: Vector3, uzak: float) -> void:
	var G := O.simsek("G", 1.8)
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = g
	k.rotation.y = randf() * TAU
	var su := O.mi(v, "sert_sutun", G, {"yuru": 0.0, "titre": 0.2, "sik": 16.0})
	var hl := O.mi(v, "sert_halka", G, {"titre": 0.15, "sik": 12.0})
	var kk := O.mi(v, "sert_kok", G, {"yuru": 0.0, "titre": 0.08, "sik": 14.0})
	k.add_child(su)
	k.add_child(hl)
	k.add_child(kk)
	var tz: Array = []
	if uzak < 70.0:
		for i in 3:
			var t := O.mi(v, "toz%d" % (i % 2), O.govde(TOZ), {"sonum": 0.0})
			var a := i * TAU / 3.0 + randf_range(-0.4, 0.4)
			t.position = Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 3.5)
			t.rotation.y = randf() * TAU
			k.add_child(t)
			tz.append(t)
		for i in 6:
			var kr := O.mi(v, "kaya_kirinti", O.govde(KAYA))
			var a := randf() * TAU
			var hz := Vector3(cos(a) * randf_range(3.0, 7.0), randf_range(5.0, 9.0), sin(a) * randf_range(3.0, 7.0))
			kr.scale = Vector3.ONE * randf_range(0.8, 1.6)
			O.sahne().add_child(kr)
			kr.global_position = g + Vector3.UP * 0.3
			var p0 := kr.global_position
			var dn := Vector3(randf() * 9.0, randf() * 9.0, 0)
			O.surec(kr, 1.1, func(x: float):
				var p := p0 + hz * x + Vector3.DOWN * 9.8 * 0.5 * x * x
				p.y = maxf(p.y, g.y + 0.1)
				kr.global_position = p
				kr.rotation = dn * x
				kr.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.3, 0.0, 1.0)))
	var l := O.isik(k, 16.0, 45.0)
	if l:
		l.position = Vector3.UP * 4.0
	O.surec(k, 1.4, func(x: float):
		su.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		su.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.5, 0.0, 1.0))
		hl.scale = Vector3.ONE * (0.4 + 0.8 * clampf(x / 0.3, 0.0, 1.0))
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0))
		kk.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 2.0))
		kk.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.5, 0.0, 1.0))
		for t in tz:
			(t as Node3D).scale = Vector3.ONE * (0.3 + 1.2 * clampf(x / 0.5, 0.0, 1.0))
			(t as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.8, 0.0, 1.0))
		if l:
			l.light_energy = 16.0 * (1.0 - clampf(x / 0.9, 0.0, 1.0)))
	var kv := O.kivilcim(16, 1.0, Vector3.UP, 80.0, 6.0, 14.0)
	O.sahne().add_child(kv)
	kv.global_position = g + Vector3.UP * 0.5
	kv.get_tree().create_timer(0.8).timeout.connect(kv.queue_free)
	var tx = (v.get("t", {}) as Dictionary).get("yanik")
	if tx != null:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(22.0, 4.0, 22.0) * Vector3(VFX.yog, 1.0, VFX.yog)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 1.0
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(14.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
