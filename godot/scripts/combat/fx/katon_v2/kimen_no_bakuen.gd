extends RefCounted
## Kimen no Bakuen v2 (Katon rehberi kart 23): rüzgâr kabuğunun büyüttüğü içbükey ateş maskesi.
## Oynanış eskisiyle birebir (katon_g9.kimen): meşguliyet 1.0, hedef menzili 26 (yoksa 12 m önü), sırttan iki maske (0.16 sn çıkış,
## 0.7 sn durur, 0.2 sn geri), kızıl kütle 0.6 sn'de hedefe varır → hit(at, 6.0, 2.2, knock 18, launch 6, burn 3), sarsıntı 1.0.
## Görsel: plan/blender/katon/v2/kimen_no_bakuen.py → data/fx_kimen_no_bakuen.bin. Sol maske kızıl kütleyi, sağ maske gri hava
## kemerlerini tükürür; kemerler kütleyi sarıp sıkıştırır (rüzgâr yalnız dış çizgide). Hedefte kütle bir an iki oyuklu, sivri sırtlı
## bir yüze açılır; kemer kırılınca alev iki yana taşar, hafif kül kalır. Kendi kavruk izi.

const ID := "kimen_no_bakuen"
const BOYA := {
	"yuz": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.2, 2.6), "kontrast": 1.9, "yirt": 0.42, "kontur": 0.14}],
	"hava": [Vector3(0.2, 0.27, 0.3), Vector3(0.46, 0.58, 0.62), Vector3(0.85, 0.98, 1), Vector3(1.5, 1.6, 1.6), {"sik": Vector2(0.6, 9), "kontrast": 1.1, "yirt": 0.55, "delik": 0.2, "kontur": 0.04}],
	"kul": [Vector3(0.06, 0.045, 0.05), Vector3(0.22, 0.165, 0.14), Vector3(0.55, 0.42, 0.31), Vector3(0.8, 0.62, 0.45), {"sik": Vector2(4, 6), "kontrast": 1.1, "yirt": 0.7, "delik": 0.24, "kontur": 0.05}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.8 sn toparlanma
const PANIM := {"base": "breath", "bl": "k_kimen_no_bakuen", "pre": 0.7, "post": 0.8, "kendi": true}
## hava kemeri paleti (açık → koyu): beyaz kenar, gri gövde
const HAVA := ["FFFFFF", "EEF3F6", "CBD5DC", "CBD5DC", "8E9BA5", "6B7782"]

const MASKE_SH := """
shader_type spatial;
render_mode cull_disabled;
instance uniform float evre = 0.0;
varying float b;
void vertex() { b = COLOR.b; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	// Kakuzu maskesi: kemik beyazı seramik, göz / ağız yarıkları kara, dikiş çizgisi gri; iplik kara (B = 0)
	vec3 col = vec3(0.035, 0.03, 0.035);
	col = mix(col, vec3(0.42, 0.40, 0.38), hd_ken((b) - (0.15)));
	col = mix(col, vec3(0.86, 0.84, 0.78), hd_ken((b) - (0.6)));
	ALBEDO = col;
	ROUGHNESS = 0.55;
}
"""
static var _mm: ShaderMaterial


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func _maske_mat() -> ShaderMaterial:
	if _mm == null:
		var sh := Shader.new()
		sh.code = Game.sh(MASKE_SH)
		_mm = ShaderMaterial.new()
		_mm.shader = sh
	return _mm


## Mühürden sonra (salınımdan önceki son 0.3 sn): iki yandan ağzın arkasına dolan ince hava çizgileri + hava emişi sesi
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.3), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0) or O.kamera_uzak(c_l0.global_position) > 40.0:
			return
		Sfx.play("wind", c_l0.global_position, 0.6, 0.5)
		var W := _boya("hava")
		for s in 2:
			var h := O.mi(v, "kemer", W, {"dalga": 0.01, "salinim": 0.02, "akis": 5.0})
			O.sahne().add_child(h)
			var yan := 1.0 if s == 0 else -1.0
			O.surec(h, 0.3, func(x: float):
				var c_l1: Node3D = __cw.get_ref()
				if not pj.live(c_l1):
					return
				var fd: Vector3 = c_l1.face_dir()
				var sd := fd.cross(Vector3.UP).normalized()
				var m := KA.agiz(pj, c_l1)
				# yandan ağzın arkasına süzülür, daralır, döner
				h.global_position = m + sd * yan * (1.1 - 0.9 * x) - fd * (0.15 + 0.25 * x)
				h.global_basis = Basis.looking_at(fd, Vector3.UP).rotated(fd, yan * x * 3.0) * Basis.from_scale(Vector3.ONE * (0.55 - 0.3 * x))
				h.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = (tt.global_position + Vector3.UP if tt else c.global_position + pj.fwd(c, t) * 12.0 + Vector3.UP)
	var from0: Vector3 = KA.agiz(pj, c)
	var dd := (at - from0).normalized()
	var sd := dd.cross(Vector3.UP).normalized()
	var back: Vector3 = c.global_position + Vector3.UP * 1.25 - c.face_dir() * 0.25
	var uzak := O.kamera_uzak(from0)
	var agiz := []
	for s in 2:   # 0 ateş (sol), 1 rüzgâr (sağ)
		var son: Vector3 = from0 + sd * (0.95 if s == 1 else -0.95) + Vector3.UP * 0.4 + dd * 0.3
		agiz.append(son + dd * 0.2 + Vector3.DOWN * 0.16)
		_maske(v, back, son, dd, s, uzak)
	# kızıl kütle (0.6 sn) + hava kemerleri (0.55 sn'de kütleye sarılır)
	var kok := Node3D.new()
	var __kokw = O.zb(kok)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(kok)
	kok.global_position = agiz[0]
	var F := _boya("yuz")
	var g := Node3D.new()
	kok.add_child(g)
	var km := O.mi(v, "kutle", F, {"dalga": 0.06, "salinim": 0.08, "akis": 3.4})
	g.add_child(km)
	var l := O.isik(kok, 3.0, 9.0)
	var kemer: Node3D = null
	var __kemerw = O.zb(kemer)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if uzak < 40.0:
		kemer = O.mi(v, "kemer", _boya("hava"), {"dalga": 0.02, "salinim": 0.04, "akis": 6.0})
		__kemerw = O.zb(kemer)
		O.sahne().add_child(kemer)
		kemer.global_position = agiz[1]
		var kr := O.kor(10 if uzak < 15.0 else 4, 0.3, Vector3(0, 0.2, 1), 30.0, 1.0, 3.5)
		kr.position = Vector3(0, 0, 0.5)
		kok.add_child(kr)
	var bak := Basis.looking_at(dd, Vector3.UP if absf(dd.y) < 0.95 else Vector3.RIGHT)
	var tw := kok.create_tween()
	tw.tween_method(func(x: float):
		var kemer_l0: Node3D = __kemerw.get_ref()
		var kok_l0 = __kokw.get_ref()
		var u := x / 0.6
		kok_l0.global_position = (agiz[0] as Vector3).lerp(at, u)
		# kemerler sardıkça kütle sıkışır (yanlardan basılır), sonra büyür
		var sik := 1.0 - 0.22 * clampf((x - 0.2) / 0.2, 0.0, 1.0) * (0.6 + 0.4 * sin(x * 40.0))
		var b := 0.45 + 1.9 * u
		g.global_basis = bak * Basis.from_scale(Vector3(b * sik, b * (2.0 - sik) * 0.55 + b * 0.45, b * 1.15))
		if is_instance_valid(kemer_l0):
			var w := clampf(x / 0.3, 0.0, 1.0)
			kemer_l0.global_position = (agiz[1] as Vector3).lerp(kok_l0.global_position, w * w * (3.0 - 2.0 * w))
			kemer_l0.global_basis = bak.rotated(dd, x * 9.0) * Basis.from_scale(Vector3.ONE * b * (1.6 - 0.35 * w))
			kemer_l0.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.1, 0.0, 1.0)), 0.0, 0.6, 0.6)
	tw.tween_callback(func():
		var c_l1: Node3D = __cw.get_ref()
		var kemer_l1: Node3D = __kemerw.get_ref()
		var kok_l1 = __kokw.get_ref()
		var g0: Vector3 = pj.gp(at)
		var yer: Vector3 = g0 if at.y - g0.y < 3.0 else at - Vector3.UP
		_patla(pj, v, at, yer, dd, at.y - g0.y < 3.0)
		# --- oynanış (eski kayıttan birebir)
		if is_instance_valid(c_l1):
			pj.hit(c_l1, at, 6.0, pj.inf(c_l1, ID, 2.2, {"knock": 18.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(1.0)
		if is_instance_valid(kemer_l1):
			kemer_l1.queue_free()
		kok_l1.queue_free())
	Sfx.play("wind", c.global_position, 0.9)
	Sfx.play("fire", c.global_position, 0.6)


## Sırttan çıkan dikişli maske + kara iplik (0.16 sn dışarı, 0.7 sn durur, 0.2 sn geri)
static func _maske(v: Dictionary, back: Vector3, son: Vector3, dd: Vector3, s: int, uzak: float) -> void:
	var M := _maske_mat()
	var ms := O.mi(v, "maske", M)
	var __msw = O.zb(ms)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var ip := O.mi(v, "iplik", M)
	var __ipw = O.zb(ip)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(ms)
	O.sahne().add_child(ip)
	ms.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if uzak < 25.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var git := func(u: float) -> void:
		var ip_l0 = __ipw.get_ref()
		var ms_l0 = __msw.get_ref()
		if not is_instance_valid(ms_l0) or not is_instance_valid(ip_l0):
			return
		var p: Vector3 = back.lerp(son, u)
		ms_l0.global_transform = Transform3D(Basis.looking_at(dd, Vector3.UP).scaled(Vector3.ONE * maxf(0.08, u) * 2.6), p)
		var w: Vector3 = p - back
		ip_l0.visible = w.length() > 0.05
		if ip_l0.visible:
			ip_l0.global_transform = Transform3D(Basis.looking_at(w.normalized(), Vector3.UP) * Basis.from_scale(Vector3(1.4, 1.4, w.length())), back)
	git.call(0.0)
	var tw := ms.create_tween()
	tw.tween_method(git, 0.0, 1.0, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.7)
	tw.tween_method(git, 1.0, 0.0, 0.2).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		var ip_l1 = __ipw.get_ref()
		var ms_l1 = __msw.get_ref()
		ms_l1.queue_free()
		if is_instance_valid(ip_l1):
			ip_l1.queue_free())


## Hedefte: yüz açılır (0-0.1) → kemerler yanlardan sıkıştırır (0.1-0.32) → kemer kırılır, alev iki yana taşar (0.32-1.1) → kül
static func _patla(pj, v: Dictionary, at: Vector3, yer: Vector3, dd: Vector3, yerde: bool) -> void:
	var F := _boya("yuz")
	var uzak := O.kamera_uzak(at)
	var orta := uzak > 15.0
	var cok := uzak > 40.0
	var fl := Vector3(dd.x, 0.0, dd.z)
	fl = fl.normalized() if fl.length() > 0.1 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.6
	kok.look_at(kok.global_position + fl, Vector3.UP)   # yüzün önü (+Z) yapana bakar
	var yuz := O.mi(v, "yuz", F, {"dalga": 0.05, "salinim": 0.12, "akis": 2.4, "ton_kay": 0.25})
	kok.add_child(yuz)
	var kemerler: Array = []
	if not cok:
		for s in 2:
			var k := O.mi(v, "kemer", _boya("hava"), {"dalga": 0.02, "salinim": 0.05, "akis": 7.0})
			kok.add_child(k)
			k.rotation = Vector3(0, 0, PI * 0.5 * (1 if s == 0 else -1))
			kemerler.append(k)
	# kemer kırılınca alev iki yana taşar: yüzün iki yanağından yatay koşup uçta yukarı kıvrılan ayrı diller
	var ek := fl.cross(Vector3.UP).normalized()
	var ms := at + Vector3.UP * 0.3
	LazyFx.g("KurbagaV2").diller(pj, 64 if not cok else 20, 1.25, func(i: int, el: float) -> Array:
		var z := (el - 0.27 - 0.0062 * i) / (0.34 + 0.14 * fposmod(i * 0.71, 1.0))
		if z <= 0.0 or z >= 1.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), ms), 0.5, 0.0]
		var w := 1.0 if i % 2 == 0 else -1.0
		var h := fposmod(i * 0.618, 1.0)
		var e := 1.0 - pow(1.0 - z, 2.2)
		var p := ms + ek * w * (0.9 + (2.6 + 2.6 * (1.0 - absf(h - 0.45))) * e) + Vector3.UP * (-0.9 + 2.4 * h + 1.5 * z * z) + fl * (1.3 * sin(i * 2.1))
		var yn := (ek * w * (1.3 - 0.7 * z) + Vector3.UP * (0.15 + 1.1 * z) + fl * 0.3 * sin(i * 2.1)).normalized()
		var x := yn.cross(fl).normalized()
		var s := (1.25 + 1.0 * fposmod(i * 0.377, 1.0)) * sin(minf(z * 2.2, 1.0) * PI * 0.5) * (1.0 - 0.35 * z)
		return [Transform3D(Basis(x, yn, x.cross(yn)) * Basis.from_scale(Vector3(s * 1.05, s * 1.5, s * 1.05)), p), 0.08 + 0.9 * fposmod(i * 0.53, 1.0), 1.0 - smoothstep(0.45, 1.0, z)])
	var isi: MeshInstance3D = null
	if not orta:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(1, 1)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		kok.add_child(isi)
	var l := O.isik(kok, 9.0, 20.0)
	O.surec(kok, 1.2, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		var sik := clampf((x - 0.1) / 0.22, 0.0, 1.0)
		var kir := clampf((x - 0.32) / 0.1, 0.0, 1.0)
		var son := clampf((x - 0.4) / 0.7, 0.0, 1.0)
		# yüz: 3.2 kat (~6.7 m), sıkışınca yanları içeri, kırılınca iki yana yayılıp çözülür
		yuz.scale = Vector3(3.2 * ac * (1.0 - 0.18 * sik + 0.5 * kir), 3.2 * ac * (1.0 + 0.08 * sik), 3.2 * ac)
		yuz.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - sik) + 0.1)
		yuz.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		yuz.set_instance_shader_parameter("sonum", clampf((x - 0.30) / 0.22, 0.0, 1.0))
		for i in kemerler.size():
			var k: MeshInstance3D = kemerler[i]
			k.position = Vector3((1.0 if i == 0 else -1.0) * (3.6 - 1.4 * sik + 2.5 * kir), 0, 0)
			k.scale = Vector3.ONE * 2.8 * ac
			k.set_instance_shader_parameter("sonum", kir)
		if isi:
			isi.scale = Vector3.ONE * 9.0 * ac
			isi.set_instance_shader_parameter("guc", 1.5 * (1.0 - clampf(x / 0.6, 0.0, 1.0)))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 0.9, 0.0, 1.0)))
	var kr := O.kor(40 if not orta else (14 if not cok else 4), 1.2, Vector3.UP, 85.0, 5.0, 14.0, true, true)
	(kr.process_material as ParticleProcessMaterial).gravity = Vector3(0, -8.0, 0)
	O.sahne().add_child(kr)
	kr.global_position = yer + Vector3.UP
	kr.get_tree().create_timer(1.6).timeout.connect(kr.queue_free)
	# hafif kül: altı koyu üstü açık pullar, yavaşça çöker
	if not cok:
		var kul := O.mi(v, "kul", _boya("kul"), {"dalga": 0.0, "salinim": 0.04, "akis": 0.5})
		O.sahne().add_child(kul)
		var kp := at + Vector3.UP * 0.8
		kul.global_position = kp
		kul.scale = Vector3.ONE * 2.6
		kul.rotation.y = randf() * TAU
		O.surec(kul, 2.2, func(x: float):
			var u := clampf((x - 0.4) / 1.8, 0.0, 1.0)
			kul.visible = x > 0.4
			kul.global_position = kp + Vector3(0, -1.2 * u, 0)
			kul.rotation.y += 0.004
			kul.set_instance_shader_parameter("sonum", u * u))
	if yerde:
		var wl := WaterWaves.surface_at(yer, 3.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(yer.x, wl, yer.z), 2.5, "fire")
		else:
			O.YI.ekle(yer, 9.0, O.YI.RUZGAR, 0.9, Vector3.ZERO, 1.4)
			O.YI.ekle(yer, 5.5, O.YI.YANIK, 10.0)
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
			dc.size = Vector3(11.0, 3.0, 8.0)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = yer + Vector3.UP * 0.5
			dc.rotation.y = atan2(-fl.x, -fl.z) + PI * 0.5
			var tw := dc.create_tween()
			tw.tween_interval(6.0)
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	Sfx.play("boom", at, 0.75, 0.9)
	Sfx.play("boom", at, 1.15, 0.6)   # çift tonlu pat
	Sfx.play("fire", at, 0.7, 0.7)
