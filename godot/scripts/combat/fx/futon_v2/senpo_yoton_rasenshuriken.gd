extends RefCounted
## Senpō: Yōton Rasenshuriken v2 (Fūton rehberi kart 081, palet R + lav kabuğu #492A2B / yarık #FF7828): lav kabuklu sarmal disk.
## Oynanış eskisiyle birebir (YotonFXA.senpo_yoton_rasenshuriken): meşguliyet 1.2 + 1.8, menzil 34, elde 1.0 sn büyüme (el + 0.9 m),
## 1.0 sn'de atış: hız 20, ömür 1.8, hedefe yönelir, hasar 2.0 (itme 10, ağır, yōton, yanma 4); yarıçap 1.2;
## çarpmada yarık zemin 4.16 m + 5.2 m (4 sn), sarsıntı 0.9 + 1.2, alan isabeti 7 m (hasar 1.6, itme 20, fırlatma 6, yanma 5);
## su üstünde çarpma suyu buharlaştırır (eski çatlak izinin dünya tepkisi). Yanık izi merminin kendi (ortak) yanık bırakışı, eskisi gibi.
## Görsel: plan/blender/futon/v2/senpo_yoton_rasenshuriken.py → data/fx_senpo_yoton_rasenshuriken.bin.
## Ağır lav göbeği yavaş, dış rüzgâr kanatları hızlı döner (ayrı kökler); kanatların ön lifi uzun ve keskin, arka lifleri parçalı;
## göbek çevresinde üç eğik akış çizgisi, dış çeperde kısa kesik halka. İz ayrı kökte, son geçerli noktada kesilir.
## Çarpma: önce kesme yayı yayılır, sonra lav kubbesi kabarıp çöker, yay çizen lav ipleri, kabuk taşları, soğuyan göl.

const ID := "senpo_yoton_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")
const LAV_ISIK := Color(1.0, 0.5, 0.18)
const KANAT_HIZ := TAU * 2.2      # 60 karede kare başı 13° (< dört kanadın yarım aralığı 45°): ters dönüş görünmez
const GOBEK_HIZ := 1.9            # ağır eriyik: yavaş
const CIZGI_HIZ := TAU * 0.9

static var _mat := {}
static var _isik_say := 0

## Lav: koyu kaya kabuğu sahne ışığı alır (toon), aralarındaki yarıklar kendi ışığıyla parlar; yarık genişliği / ısı örnek başına.
## Köşe rengi: R = kökten uca (yuru ile açılır), B = 1 eriyik / 0 katı kaya. Çözülme hücre hücre (kabuk parçaları düşer), saydamlık yok.
const LAV_SH := """
shader_type spatial;
render_mode diffuse_toon, specular_disabled, cull_disabled;
uniform vec3 kabuk : source_color = vec3(0.286, 0.165, 0.169);
uniform vec3 kabuk2 : source_color = vec3(0.40, 0.22, 0.19);
uniform vec3 yarik_c : source_color = vec3(1.0, 0.471, 0.157);
uniform vec3 oz_c : source_color = vec3(1.0, 0.82, 0.40);
uniform vec3 sogu_c : source_color = vec3(0.50, 0.10, 0.06);
instance uniform float isi = 1.0;     // 1.3 taze, 0 soğumuş
instance uniform float yarik = 1.0;   // 0 kapalı kabuk, 1 açık yarıklar
instance uniform float sonum = 0.0;   // 0 tam, 1 bütün kabuk hücreleri düştü
instance uniform float yuru = 2.0;    // kökten uca açılış (R)
instance uniform float akis = 0.15;   // kabuğun ağır akışı
instance uniform float olcek = 9.0;   // metre başına hücre
instance uniform float evre = 0.0;
varying vec3 op;
varying vec4 vc;
""" + I.GUR + """
void vertex() { op = VERTEX; vc = COLOR; }
void fragment() {
	if (vc.r > yuru) { discard; }
	vec3 x = op * olcek + vec3(evre, evre * 0.7 - TIME * akis, evre * 1.3);
	x *= 0.55;                                                                // akan eriyik: kabuk salları eğri gürültüyle sürüklenir (hücre deseni yok)
	vec3 e3 = vec3(ivn(x * 0.7 + 3.1), ivn(x * 0.7 + 11.7), ivn(x * 0.7 + 23.9)) - 0.5;
	float n1 = ivn(x + e3 * 2.6);
	float n2 = ivn(x * 2.3 + e3 * 3.4 + 7.0);
	float n = n1 * 0.68 + n2 * 0.32;
	if (ivn(x * 1.3 + 41.0) < sonum * 1.15 - 0.08) { discard; }
	float ii = clamp(isi, 0.0, 1.3);
	float es = mix(0.64, 0.44, clamp(vc.b * yarik, 0.0, 1.0)) + (1.0 - min(ii, 1.0)) * 0.22;   // eşik: soğudukça kabuk büyür
	float aw = max(fwidth(n), 1e-3);
	float cr = smoothstep(es - aw, es + aw, n);
	float hot = smoothstep(es + 0.115 - aw, es + 0.115 + aw, n);
	float ken = smoothstep(es - 0.045 - aw, es - 0.045 + aw, n) - cr;             // kabuk kenarında kor çizgisi
	vec3 kab = mix(kabuk, kabuk2, step(0.40, n));
	vec3 sic = mix(sogu_c, yarik_c, clamp(ii * 1.5, 0.0, 1.0));
	sic = mix(sic, oz_c, hot * clamp((ii - 0.4) * 2.0, 0.0, 1.0));
	ALBEDO = kab * (1.0 - cr);
	EMISSION = sic * cr * (0.7 + 0.8 * ii) + sogu_c * ken * 0.9 * ii;
	ROUGHNESS = 0.95;
}
"""


static func _lav() -> ShaderMaterial:
	if not _mat.has("lav"):
		var sh := Shader.new()
		sh.code = Game.sh(LAV_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		_mat["lav"] = m
	return _mat["lav"]


## Gölgesiz lav ışığı (aynı anda en çok 3); dolunca null
static func _isik(at: Node3D, enerji: float, menzil: float) -> OmniLight3D:
	if _isik_say >= 3:
		return null
	var l := OmniLight3D.new()
	l.light_color = LAV_ISIK
	l.light_energy = enerji
	l.omni_range = menzil
	l.shadow_enabled = false
	_isik_say += 1
	l.tree_exiting.connect(func(): _isik_say -= 1)
	at.add_child(l)
	return l


## Kişi hâlâ geçerli ve canlı mı (tutucudan; silinmiş düğüm yakalanmaz)
static func _canli(pj, h: Dictionary) -> bool:
	var c = h.get("c")
	return c != null and is_instance_valid(c) and pj.live(c)


## Hedef silindiyse tutucudan düşer (mermi hedefsiz düz gider)
static func _hedef(h: Dictionary) -> Node3D:
	var t = h.get("t")
	return t if t != null and is_instance_valid(t) else null


static func _yer(p: Vector3) -> Vector3:
	return Game.jutsu_floor_at(p)


## Eski yarık zemin (oynanış: zemin durumu "cracked"), birebir
static func _yarik_zemin(pos: Vector3, size: float, dur: float) -> void:
	if size >= 1.5 and is_nan(WaterWaves.surface_at(pos, 1.5)):
		GroundFX.add(_yer(pos), "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 34.0)
	# geç çalışan işlevler düğüm yakalamaz (silinen yakalama hatası): kişi / hedef tutucuda
	var h := {"c": c, "t": tt}
	var from: Vector3 = pj.hand_pos(c, true) + Vector3.UP * 0.4
	_topla(pj, h, v, from)
	pj.busy(c, 1.8)
	# elde: koyu kaya göbeği belirir, yarıklar açılır, ardından rüzgâr kanatları kökten uca yerleşir (1.0 sn)
	var held := _disk(v, O.kamera_uzak(from))
	O.sahne().add_child(held)
	held.global_position = from
	held.scale = Vector3.ONE * 0.1
	_disk_kare(held, 0.0, 0.0)
	var held_kutu := [held]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(held, 1.0, func(x: float):
		var held_can = VFX.canli(held_kutu)
		if not is_instance_valid(held_can):
			return
		if _canli(pj, h):
			held_can.global_position = pj.hand_pos(h["c"], true) + Vector3.UP * 0.9
			held_can.scale = Vector3.ONE * lerpf(0.1, 1.0, minf(1.0, x * 1.6))
		_disk_kare(held_can, x, x))
	pj.after(1.0, func():
		if not _canli(pj, h):
			return
		var fr: Vector3 = pj.hand_pos(h["c"], true) + Vector3.UP * 0.9
		var uzak := O.kamera_uzak(fr)
		var kok := _disk(v, uzak)
		_disk_kare(kok, 1.0, 1.0)
		var iz := _iz(v)
		var pr = pj.shot(h["c"], fr, pj.aim_at(h["c"], _hedef(h), fr), 20.0, kok, pj.inf(h["c"], ID, 2.0, {"knock": 10.0, "kind": "heavy", "element": "yoton", "burn": 4.0}), _hedef(h), false, 1.8, func(p, _h):
			_carp(pj, v, p)
			# eski _impact_marks(p, 2.6) + yarık + alan isabeti + sarsıntı, aynı sırayla
			_yarik_zemin(p, 1.6 * 2.6, 4.0)
			pj.shake(0.25 + 0.25 * 2.6)
			_yarik_zemin(p, 5.2, 4.0)
			pj.hit(h["c"], p, 7.0, pj.inf(h["c"], ID, 1.6, {"knock": 20.0, "launch": 6.0, "kind": "heavy", "element": "yoton", "burn": 5.0}))
			pj.shake(1.2))
		pr.radius = 1.2
		var izt := {"iz": iz}
		var yas := [0.0, 0.0]
		pr.on_tick = func(pp, dt: float) -> void:
			yas[0] += dt
			yas[1] += dt
			_disk_kare(kok, 1.0 + yas[0], 1.0)
			var iz2 = izt.get("iz")
			if iz2 != null and is_instance_valid(iz2):
				_iz_kare(iz2, pp, yas[0])
			if yas[1] > 0.07:   # eski savrulma aralığı
				yas[1] = 0.0
				if uzak < 45.0 or randf() < 0.4:
					_savur(pj, v, pp)
		# iz kendi kökünde: mermi bitince (isabet / ömür) son geçerli noktada kalır ve söner
		var wr: WeakRef = weakref(pr)
		var bit := [-1.0]
		var iz_kutu := [iz]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		O.surec(iz, 2.6, func(x: float):
			var iz_can = VFX.canli(iz_kutu)
			if not is_instance_valid(iz_can):
				return
			var canli = wr.get_ref() != null and is_instance_valid(wr.get_ref()) and not wr.get_ref().dead
			if not canli and bit[0] < 0.0:
				bit[0] = x
			var m: MeshInstance3D = iz_can.get_child(0)
			m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.2 * 1.05))
			if bit[0] >= 0.0:
				m.set_instance_shader_parameter("sonum", clampf((x - bit[0]) / 0.25, 0.0, 1.0))
				if x - bit[0] > 0.3:
					iz_can.visible = false))
	Sfx.play("wind", c.global_position, 0.8)


## Bilge hazırlığı: avucun çevresinden lav damlaları sarmal çizerek içeri akar (eski 10 damla, 0.75 sn), avuçta sıcak ışık
static func _topla(pj, h: Dictionary, v: Dictionary, to: Vector3) -> void:
	var L := _lav()
	for k in 10:
		var a0 := k * TAU / 10.0
		var y0 := randf_range(-0.4, 0.8)
		var dly := randf() * 0.25
		var d := O.mi(v, "damla", L, {"isi": 1.1, "yarik": 1.0, "olcek": 22.0})
		d.scale = Vector3.ONE * 0.01
		O.sahne().add_child(d)
		d.global_position = to + Vector3(cos(a0) * 1.5, y0, sin(a0) * 1.5)
		var sure := maxf(0.1, 0.75 - dly)
		var d_kutu := [d]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		O.surec(d, dly + sure, func(x: float):
			var d_can = VFX.canli(d_kutu)
			if not is_instance_valid(d_can) or x < dly:
				return
			var u := (x - dly) / sure
			u = u * u
			var dest: Vector3 = (pj.hand_pos(h["c"], true) + Vector3.UP * 0.9) if _canli(pj, h) else to
			var a := a0 + u * 3.6
			var rr := 1.5 * (1.0 - u)
			var p := dest + Vector3(cos(a) * rr, y0 * (1.0 - u), sin(a) * rr)
			var yon = p - d_can.global_position
			d_can.global_position = p
			if yon.length() > 0.001:
				d_can.look_at(p + yon, Vector3.UP if absf(yon.normalized().y) < 0.95 else Vector3.RIGHT)
			d_can.scale = Vector3.ONE * (1.0 + u * 0.6) * 1.2)
	var hk := Node3D.new()
	O.sahne().add_child(hk)
	hk.global_position = to + Vector3.UP * 0.5
	var l := _isik(hk, 0.0, 3.0)
	O.surec(hk, 1.0, func(x: float):
		if l:
			l.light_energy = 1.4 * sin(clampf(x, 0.0, 1.0) * PI)
		if _canli(pj, h):
			hk.global_position = pj.hand_pos(h["c"], true) + Vector3.UP * 0.9)
	Sfx.play("earth", to, 0.7, 0.35)


## Disk: ayrı dönen kökler (göbek yavaş, kanatlar hızlı, çizgiler orta); uzakta ikincil lifler ve çizgiler düşer
static func _disk(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var R := O.akim("R")
	var gb := Node3D.new()
	gb.name = "gb"
	kok.add_child(gb)
	gb.add_child(O.mi(v, "cekirdek", _lav(), {"isi": 1.15, "yarik": 1.0, "olcek": 11.0, "akis": 0.25}))
	gb.add_child(O.mi(v, "kaya_kabuk", _lav(), {"isi": 0.6, "yarik": 1.0, "olcek": 14.0, "akis": 0.0}))
	var kn := Node3D.new()
	kn.name = "kn"
	kok.add_child(kn)
	var on := O.mi(v, "kanat", R, {"bosluk": 0.0, "akis": 0.0, "salinim": 0.0})
	on.name = "on"
	kn.add_child(on)
	if uzak < 40.0:
		var ar := O.mi(v, "kanat_arka", R, {"bosluk": 0.5, "akis": 3.5, "salinim": 0.02})
		ar.name = "ar"
		kn.add_child(ar)
		var cz := Node3D.new()
		cz.name = "cz"
		kok.add_child(cz)
		cz.add_child(O.mi(v, "cizgi", R, {"bosluk": 0.45, "akis": 5.0}))
	var hl := O.mi(v, "halka", R, {"bosluk": 0.62, "akis": 2.5})
	hl.name = "hl"
	kok.add_child(hl)
	if uzak < 30.0:
		var l := _isik(kok, 1.3, 4.5)
		if l:
			l.position = Vector3(0, 0.3, 0)
		var a := AudioStreamPlayer3D.new()
		a.stream = Sfx._pick("wind")
		a.unit_size = 5.0
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
		a.pitch_scale = 1.6
		a.autoplay = true
		kok.add_child(a)
	return kok


## Kare başı disk: t = yaş (sn), acil 0..1 elde açılış (önce yarıklar, sonra kanatlar kökten uca)
static func _disk_kare(kok: Node3D, t: float, acil: float) -> void:
	var gb: Node3D = kok.get_node_or_null("gb")
	var kn: Node3D = kok.get_node_or_null("kn")
	if gb == null or kn == null:
		return
	gb.rotation = Vector3(0.0, t * GOBEK_HIZ, sin(t * 1.3) * 0.12)
	kn.rotation.y = t * KANAT_HIZ
	var cz: Node3D = kok.get_node_or_null("cz")
	if cz:
		cz.rotation.y = t * CIZGI_HIZ
	if acil < 1.0:
		var yr := clampf(acil / 0.45, 0.0, 1.0)
		for m in gb.get_children():
			(m as GeometryInstance3D).set_instance_shader_parameter("yarik", yr)
		var yu := clampf((acil - 0.3) / 0.55, 0.0, 1.0) * 1.05
		for m in kn.get_children():
			(m as GeometryInstance3D).set_instance_shader_parameter("yuru", yu)
		var hl: GeometryInstance3D = kok.get_node_or_null("hl")
		if hl:
			hl.set_instance_shader_parameter("sonum", 1.0 - clampf((acil - 0.6) / 0.35, 0.0, 1.0))
		if cz:
			(cz.get_child(0) as GeometryInstance3D).set_instance_shader_parameter("sonum", 1.0 - clampf((acil - 0.15) / 0.4, 0.0, 1.0))
	elif acil == 1.0 and t < 1.05:
		for m in gb.get_children():
			(m as GeometryInstance3D).set_instance_shader_parameter("yarik", 1.0)
		for m in kn.get_children():
			(m as GeometryInstance3D).set_instance_shader_parameter("yuru", 2.0)


## İz (ayrı kök): disk arkasında iki sarmal şerit
static func _iz(v: Dictionary) -> Node3D:
	var iz := Node3D.new()
	var m := O.mi(v, "iz", O.akim("R"), {"bosluk": 0.35, "akis": 4.5, "yuru": 0.0})
	iz.add_child(m)
	O.sahne().add_child(iz)
	iz.visible = false
	return iz


static func _iz_kare(iz: Node3D, pp: Node3D, t: float) -> void:
	var p: Vector3 = pp.global_position
	var vel: Vector3 = pp.vel
	if vel.length() < 0.1:
		return
	iz.visible = true
	iz.global_position = p
	var d := vel.normalized()
	iz.look_at(p + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	(iz.get_child(0) as Node3D).rotation.z = t * 7.0


## Dönen kanatlardan savrulan lav damlası (eski: 0.07 sn'de bir, 1.2 sn ömür): yere düşünce yassılaşıp soğur
static func _savur(pj, v: Dictionary, pp: Node3D) -> void:
	var a := randf() * TAU
	var dis: Vector3 = pp.global_basis * Vector3(cos(a), 0.0, sin(a))
	var tan: Vector3 = pp.global_basis * Vector3(-sin(a), 0.0, cos(a))
	var p0: Vector3 = pp.global_position + dis * 1.1
	var hiz := dis * randf_range(1.5, 2.6) + tan * 2.2 + Vector3.DOWN * 0.3
	_damla(v, p0, hiz, randf_range(0.8, 1.2), 1.2)


static func _damla(v: Dictionary, p0: Vector3, hiz0: Vector3, s: float, omur: float) -> void:
	var d := O.mi(v, "damla", _lav(), {"isi": 1.1, "yarik": 1.0, "olcek": 22.0, "akis": 0.0})
	O.sahne().add_child(d)
	d.global_position = p0
	d.scale = Vector3.ONE * s
	var st := {"p": p0, "v": hiz0, "yer": false, "t0": 0.0, "son": 0.0}
	var d_kutu := [d]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(d, omur + 0.9, func(x: float):
		var d_can = VFX.canli(d_kutu)
		if not is_instance_valid(d_can):
			return
		var dt := x - float(st["son"])
		st["son"] = x
		if not st["yer"]:
			var vv: Vector3 = st["v"] + Vector3(0, -24.0, 0) * dt
			var q: Vector3 = st["p"] + vv * dt
			var gy: float = Game.terrain_height(q.x, q.z)
			if q.y <= gy or x > omur:
				st["yer"] = true
				st["t0"] = x
				if q.y <= gy:
					q.y = gy + 0.02
					d_can.rotation = Vector3(0, randf() * TAU, 0)
					d_can.scale = Vector3(1.6, 0.35, 1.6) * s   # yassı sıçrama
			elif vv.length() > 0.1:
				d_can.look_at(q + vv, Vector3.UP if absf(vv.normalized().y) < 0.95 else Vector3.RIGHT)
			st["v"] = vv
			st["p"] = q
			d_can.global_position = q
		else:
			var u := clampf((x - float(st["t0"])) / 0.8, 0.0, 1.0)
			d_can.set_instance_shader_parameter("isi", 1.1 * (1.0 - u))
			d_can.set_instance_shader_parameter("sonum", clampf((u - 0.5) * 2.0, 0.0, 1.0)))


## Çarpma: kesme yayı → lav kubbesi → ipler + taşlar → soğuyan göl
static func _carp(pj, v: Dictionary, p: Vector3) -> void:
	var g := _yer(p)
	var base := g if p.y - g.y < 3.0 else p
	var uzak := O.kamera_uzak(p)
	var L := _lav()
	# su üstü: lav suya değince buhar + halka (eski çatlak izinin dünya tepkisi)
	var suda := WaterWaves.ground_on_water(g, 6.5, "fire")
	if p.y - g.y < 3.0 and not suda:
		O.YI.ekle(g, 7.5, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.2)
		O.YI.ekle(g, 4.5, O.YI.YANIK, 12.0)
	# 1) kesme yayı: üç hilal ortadan açılır, dönerek dışa yayılır (0.5 sn)
	var ks := O.mi(v, "kesme", O.akim("R"), {"bosluk": 0.0, "akis": 0.0, "yuru": 0.0})
	O.sahne().add_child(ks)
	ks.global_position = base + Vector3.UP * 0.6
	var r0 := randf() * TAU
	O.surec(ks, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - x / 0.5, 2.0)
		ks.scale = Vector3(1.0, 1.0, 1.0) * lerpf(1.2, 9.0, u)
		ks.rotation.y = r0 + x * 5.0
		ks.set_instance_shader_parameter("yuru", minf(2.0, x / 0.1 * 1.05))
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.28, 0.0, 1.0)))
	Sfx.play("whoosh", base, 1.5, 0.8)
	# 2) lav tacı: kalın eriyik dilleri merkezden fışkırır, uçları ağırlaşıp dışa devrilir, göle çöker
	var L2 := _lav().duplicate() as ShaderMaterial
	var f0 := randf() * TAU
	var tac: MultiMeshInstance3D = I.suru(pj, _dil(), [Color.WHITE, Color.WHITE, Color.WHITE], 30, 1.5, func(i: int, u: float) -> Array:
		var el := u * 1.5 - 0.015 * (i % 7)
		if el <= 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), base), 1.0, 1.0]
		var hk := 0 if i < 6 else (1 if i < 16 else 2)                               # iç uzun, orta, dış alçak
		var say: int = [6, 10, 14][hk]
		var a: float = f0 + (i - int([0, 6, 16][hk])) * TAU / say + hk * 0.35 + sin(i * 2.7) * 0.14
		var dd := Vector3(cos(a), 0, sin(a))
		var kal := 1.0 - pow(1.0 - clampf(el / 0.24, 0.0, 1.0), 3.0)
		var dus := smoothstep(0.30, 1.25, el)
		var boy: float = [3.7, 3.1, 2.2][hk] * (0.75 + 0.45 * fposmod(i * 0.618, 1.0)) * maxf(0.05, kal * (1.0 - dus * dus))
		var en: float = [1.5, 1.35, 1.15][hk] * (0.8 + 0.4 * fposmod(i * 0.37, 1.0)) * (0.4 + 0.6 * kal) * (1.0 + 0.5 * dus)
		var yat: float = [0.16, 0.55, 1.0][hk] + dus * 0.55
		var y := (Vector3.UP * cos(yat) + dd * sin(yat)).normalized()
		var z := dd.cross(Vector3.UP).normalized()
		var r: float = [0.7, 1.7, 2.7][hk] * (0.35 + 0.65 * kal) + dus * 0.8
		return [Transform3D(Basis(y.cross(z) * en, y * boy, z * en), base + dd * r - Vector3.UP * 0.25), 1.0, 1.0])
	tac.material_override = L2
	tac.set_instance_shader_parameter("olcek", 3.4)
	tac.set_instance_shader_parameter("akis", 2.2)
	O.surec(tac, 1.49, func(x: float):
		tac.set_instance_shader_parameter("isi", lerpf(1.3, 0.35, clampf((x - 0.25) / 1.0, 0.0, 1.0)))
		tac.set_instance_shader_parameter("sonum", clampf((x - 1.15) / 0.33, 0.0, 1.0)))
	pj.after(0.10, func():
		_gol(v, g, 4.6, 1.6, 1.4))
	# 3) geniş soğuyan göl (0.7 sn sonra, 4 m, 6 sn)
	pj.after(0.7, func():
		_gol(v, g, 4.0, 6.0, 1.2))
	# 4) her yöne yay çizen ağır lav ipleri (kökten uca uzar), uçlarında küçük göl + damla
	var ip_say := 8 if uzak < 40.0 else 4
	for k in ip_say:
		var a := k * TAU / ip_say + randf() * 0.3
		var dest := _yer(base + Vector3(cos(a), 0.0, sin(a)) * randf_range(5.5, 8.0))
		var yon := dest - base
		for i in 2:                                                              # yay çizen ağır eriyik topakları
			var tu := 0.55 + 0.12 * i
			_damla(v, base + Vector3.UP * 0.6, Vector3(yon.x / tu, 12.0 * tu, yon.z / tu) * (1.0 - 0.18 * i), 3.2 - 1.0 * i, 2.2)
		pj.after(0.55, func():
			_gol(v, dest, 0.8, 3.5, 0.9)
			if uzak < 30.0:
				for i in 3:
					_damla(v, dest + Vector3.UP * 0.3, (Vector3.UP + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6))) * randf_range(1.6, 3.0), 0.9, 0.8))
	# 5) merkezden dağılan koyu turuncu lav damlaları + soğumuş kabuk taşları
	var ds := 24 if uzak < 20.0 else (12 if uzak < 45.0 else 5)
	for k in ds:
		var hv := (Vector3.UP + Vector3(randf_range(-0.8, 0.8), randf_range(-0.8, 0.8), randf_range(-0.8, 0.8))).normalized() * 11.0 * randf_range(0.55, 1.0)
		_damla(v, p, hv, randf_range(1.2, 2.2), 2.2)
	var ts := 10 if uzak < 45.0 else 4
	for k in ts:
		_tas(v, p, Vector3(randf_range(-7, 7), randf_range(4, 10), randf_range(-7, 7)), randf_range(0.15, 0.32))
	# ışık: eski lav parlaması (7 enerji, 16 m, 1.2 sn)
	var lk := Node3D.new()
	O.sahne().add_child(lk)
	lk.global_position = base + Vector3.UP * 1.5
	var l := _isik(lk, 7.0, 16.0)
	O.surec(lk, 1.2, func(x: float):
		if l:
			l.light_energy = 7.0 * (1.0 - x / 1.2))
	Sfx.play("boom", p, 0.75, 0.9)
	Sfx.play("earth", p, 0.6, 0.7)
	Sfx.play("fire", p, 0.7, 0.6)


## Kalın eriyik dili (boy 1, +Y): kökü geniş, beli ince, ucu damla gibi şiş ve yana sarkık
static func _dil() -> ArrayMesh:
	return I.cached("sylav_dil", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var N := 14
		var M := 10
		for i in N + 1:
			var s := i / float(N)
			var r := (0.42 * pow(1.0 - s, 1.6) + 0.11 + 0.13 * exp(-pow((s - 0.86) / 0.13, 2.0))) * sqrt(maxf(0.0, 1.0 - pow(s, 14.0)))
			var o := Vector3(0.42 * pow(s, 2.6), s - 0.16 * pow(s, 4.0), 0.10 * sin(s * 5.0) * s)
			for j in M + 1:
				var a := j / float(M) * TAU
				st.set_color(Color(0.0, 0.0, 1.0))
				st.set_uv(Vector2(j / float(M), s))
				st.set_normal(Vector3(cos(a), 0.25, sin(a)).normalized())
				st.add_vertex(o + Vector3(cos(a) * r, 0, sin(a) * r))
		for i in N:
			for j in M:
				var a := i * (M + 1) + j
				for q in [a, a + M + 1, a + 1, a + 1, a + M + 1, a + M + 2]:
					st.add_index(q)
		return st.commit())


## Soğuyan lav gölü: genişler (0.35), ısısı düşer, kabuk hücreleri düşerek söner
static func _gol(v: Dictionary, p: Vector3, r: float, sure: float, hgt: float) -> void:
	var g := _yer(p)
	var m := O.mi(v, "gol", _lav(), {"isi": 1.0, "yarik": 1.0, "olcek": clampf(r * 1.6, 2.5, 7.0), "akis": 0.05})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.01
	m.rotation.y = randf() * TAU
	m.scale = Vector3(r * 0.2, hgt, r * 0.2)
	O.surec(m, sure, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
		m.scale = Vector3(lerpf(r * 0.2, r, u), hgt, lerpf(r * 0.2, r, u))
		m.set_instance_shader_parameter("isi", lerpf(1.0, 0.1, clampf(x / (sure * 0.85), 0.0, 1.0)))
		m.set_instance_shader_parameter("sonum", clampf((x - (sure - 0.6)) / 0.6, 0.0, 1.0)))


## Soğumuş kabuk taşı (sert, düz pahlı): dönerek fırlar, yere çarpınca bir kez seker, durur ve söner (2.2 sn)
static func _tas(v: Dictionary, p: Vector3, hiz0: Vector3, s: float) -> void:
	var m := O.mi(v, "kaya%d" % randi_range(0, 2), _lav(), {"isi": 0.35, "yarik": 1.0, "olcek": 5.0, "akis": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.scale = Vector3.ONE * s * 1.6
	var st := {"p": p, "v": hiz0, "son": 0.0, "sek": 0, "don": Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))}
	var m_kutu := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(m, 2.2, func(x: float):
		var m_can = VFX.canli(m_kutu)
		if not is_instance_valid(m_can):
			return
		var dt := x - float(st["son"])
		st["son"] = x
		if st["sek"] < 2:
			var vv: Vector3 = st["v"] + Vector3(0, -20.0, 0) * dt
			var q: Vector3 = st["p"] + vv * dt
			m_can.rotation += (st["don"] as Vector3) * dt
			var gy: float = Game.terrain_height(q.x, q.z)
			if q.y < gy + s * 0.5:
				q.y = gy + s * 0.5
				vv = Vector3(vv.x * 0.35, -vv.y * 0.3, vv.z * 0.35)
				st["don"] = (st["don"] as Vector3) * 0.4
				st["sek"] += 1
			st["v"] = vv
			st["p"] = q
			m_can.global_position = q
		m_can.set_instance_shader_parameter("isi", lerpf(0.35, 0.05, x / 2.2))
		m_can.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.6, 0.0, 1.0)))
