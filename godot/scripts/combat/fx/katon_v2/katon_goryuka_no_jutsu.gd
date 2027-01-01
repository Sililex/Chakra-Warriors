extends RefCounted
## Katon: Gōryūka no Jutsu v2 (Katon rehberi kart 16): yukarı ayrılıp dik dalan KISA BOYUNLU ejder başları.
## Etkin gönderici: PathJutsu (p_katon_goryuka_no_jutsu → katon_g2.goryuka; Jutsu.j_ sürümü çalışmıyor, oyuncu ve NPC aynı yol).
## Oynanış eskisiyle birebir: meşguliyet 1.4, menzil 34, üç baş 0.25 / 0.43 / 0.61 sn, ağız + yüz*0.8'den yukarı-yana (sd*(k-1)*0.45)
## 22 m/sn çıkış, 0.5 sn sonra hedefe (yoksa 22 m öne) 30 m/sn dönüş (lerp dt*4.5), yana kayma 3 m sönerek; ömür 3.0, yarıçap 1.6,
## isabet 0.9 (itme 14, kaldırma 5, ağır, yanma 3); çarpınca 5 m alan 0.6 (itme 12, kaldırma 4, ağır, yanma 3) + patlama izi / yarık bölgesi.
## Görsel: plan/blender/katon/v2/katon_goryuka_no_jutsu.py. Baş: V kaş, arkaya yatan iki boynuz, bıyıklar, açık çene (dalışta açılır),
## kısa boyun + yele (hızla uzar). Temas: iki bıyık yana açılır, ters taç, küçük yer alevleri, kendi yanık izi.

const ID := "katon_goryuka_no_jutsu"
const BOYA := {
	"bas": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 2.2), "kontrast": 1.2, "yirt": 0.3, "kontur": 0.1}],
	"boyun": [Vector3(0.16, 0.008, 0.035), Vector3(1.3, 0.13, 0.018), Vector3(2.6, 0.9, 0.04), Vector3(5, 3.8, 1), {"sik": Vector2(0.5, 7), "kontrast": 1.7, "yirt": 0.62, "delik": 0.05, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan), 1.0 sn toparlanma; kendi 60 kare/sn klibi (her başta göğüs darbesi)
const PANIM := {"base": "breath", "bl": "k_katon_goryuka_no_jutsu", "pre": 0.7, "post": 1.0, "kendi": true}
const OLC := 1.5                       # model → oyun ölçeği (baş ~2.1 m, boyun + yele ~3 m)
const CENE := Vector3(0, -0.05, 0.25)  # alt çene menteşesi (model uzayı, Godot)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra: çene yukarı, ağız kenarından kıvılcımlar + yükselen ıslık (salınımdan önceki son 0.3 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.3), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("wind", c_l0.global_position, 0.7, 0.45)
		var k := O.kor(8, 0.05, Vector3(0, 1, -0.4), 40.0, 0.6, 1.6, false, false)
		(k.process_material as ParticleProcessMaterial).scale_min = 0.3
		(k.process_material as ParticleProcessMaterial).scale_max = 0.6
		O.sahne().add_child(k)
		k.global_position = KA.agiz(pj, c_l0)
		var k_kutu := [k]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.3, 0.03, func(_i, _k):
			var k_can = VFX.canli(k_kutu)
			var c_l1: Node3D = __cw.get_ref()
			if is_instance_valid(k_can) and pj.live(c_l1):
				k_can.global_position = KA.agiz(pj, c_l1), func():
			var k_can = VFX.canli(k_kutu)
			if is_instance_valid(k_can):
				k_can.emitting = false
				k_can.get_tree().create_timer(0.7).timeout.connect(k_can.queue_free)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 34.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	for k in 3:
		pj.after(0.25 + k * 0.18, func():
			var c_l0: Node3D = __cw.get_ref()
			if not pj.live(c_l0):
				return
			pj.anim(c_l0, "push", 1.4)
			var fd = c_l0.face_dir()
			var sd = fd.cross(Vector3.UP)
			var from: Vector3 = KA.agiz(pj, c_l0) + fd * 0.8
			var up_dir: Vector3 = (fd * 0.7 + Vector3.UP * 0.8 + sd * (k - 1) * 0.45).normalized()
			var off: Vector3 = sd * (k - 1) * 3.0
			var uzak := O.kamera_uzak(from)
			var kok := _bas(v, k, uzak)
			_agiz_patlamasi(v, from, up_dir, k, uzak)
			Sfx.play("whoosh", from, 0.75 + 0.12 * k, 0.7)   # yükselen ıslık
			var pr = pj.shot(c_l0, from, up_dir, 22.0, kok, pj.inf(c_l0, ID, 0.9, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "katon", "burn": 3.0, "kendi_iz": true}), null, false, 3.0, func(p, _h):
				var c_l1: Node3D = __cw.get_ref()
				_carp(pj, c_l1, v, p, kok)
				pj.hit(c_l1, p, 5.0, pj.inf(c_l1, ID, 0.6, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 3.0})))
			pr.radius = 1.6
			var age = {"t": 0.0, "pc": 0.0, "yer": 0.0}
			pr.on_tick = func(p2, dt):
				var c_l2: Node3D = __cw.get_ref()
				var tt_l2 = __ttw.get_ref()
				age["t"] += dt
				if age["t"] > 0.5:
					var goal = ((tt_l2.global_position + Vector3.UP) if tt_l2 and pj.live(tt_l2) else pj.gp(c_l2.global_position + fd * 22.0)) + off * maxf(0.0, 1.0 - (age["t"] - 0.5) * 1.5)
					p2.vel = p2.vel.lerp((goal - p2.global_position).normalized() * 30.0, minf(1.0, dt * 4.5))
				_ucus(p2, kok, v, age, dt))
	Sfx.play("roar", c.global_position, 0.9)
	Sfx.play("fire", c.global_position, 0.6)


## Baş gövdesi (-Z ileri): kafa + menteşeli alt çene + boyun / yele; ışık, köz, ısı, uğultu (uzaklığa göre azalır)
static func _bas(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var F := _boya("bas")
	g.add_child(O.mi(v, "kafa", F, {"dalga": 0.025, "salinim": 0.03, "akis": 1.8}))
	var cn := Y.pivotla(O.mi(v, "cene", F, {"dalga": 0.02, "salinim": 0.0, "akis": 2.0}), CENE)
	cn.name = "cene"
	cn.rotation.x = deg_to_rad(-6.0)
	g.add_child(cn)
	var by := O.mi(v, "boyun", _boya("boyun"), {"dalga": 0.06, "salinim": 0.18, "akis": 3.6})
	by.name = "boyun"
	g.add_child(by)
	g.scale = Vector3.ONE * OLC * 0.25   # ağızdan çıkarken küçük, ilk 0.2 sn'de açılır
	if uzak < 40.0:
		var kr := O.kor(16 if uzak < 15.0 else 6, 0.5, Vector3(0, 0.4, 1), 35.0, 1.5, 4.5)
		kr.position = Vector3(0, 0.2, 2.4)
		kok.add_child(kr)
		var l := O.isik(kok, 3.5, 10.0)
		if l:
			l.position = Vector3(0, 0.5, 0.5)
		if k == 1:
			Y.dongu_ses(kok, "fire", 0.75, 0.6)
	if uzak < 15.0 and k == 1:
		var h := Y.isi(Vector2(3.0, 2.6))
		h.position = Vector3(0, 0.4, 2.0)
		kok.add_child(h)
	return kok


## Ağızdan çıkış: çıkış yönünde kısa alev dili (boyun meshinin kısa hali), 0.16 sn'de söner
static func _agiz_patlamasi(v: Dictionary, from: Vector3, yon: Vector3, k: int, uzak: float) -> void:
	if uzak > 40.0:
		return
	var n := O.mi(v, "boyun", _boya("boyun"), {"ton_kay": 0.35, "salinim": 0.1})
	O.sahne().add_child(n)
	n.global_position = from
	n.look_at(from - yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)   # yele geriye (ağza) doğru
	n.scale = Vector3.ONE * 0.35
	O.surec(n, 0.18, func(x: float):
		n.scale = Vector3(0.35, 0.35, 0.35 + x * 1.5)
		n.set_instance_shader_parameter("sonum", x / 0.18))


## Uçuş: açılma, boyun hızla uzar, dalışta çene açılır, yeleden kopan parçalar, yere yakınken çim / su tepkisi
static func _ucus(p, kok: Node3D, v: Dictionary, age: Dictionary, dt: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var t: float = age["t"]
	var ac := clampf(t / 0.2, 0.0, 1.0)
	g.scale = Vector3.ONE * OLC * (0.25 + 0.75 * (1.0 - pow(1.0 - ac, 3.0)))
	var hiz: float = p.vel.length()
	var by: Node3D = g.get_node_or_null("boyun")
	if by:
		by.scale = Vector3(1.0, 1.0, 0.8 + clampf(hiz / 30.0, 0.0, 1.0) * 0.6)
	var cn: Node3D = g.get_node_or_null("cene")
	if cn:
		# çıkışta çene hafif açık; tepe noktasından sonra (dalış: hız aşağı) çene yörüngeye açılır
		var dal := clampf(-p.vel.normalized().y * 2.0, 0.0, 1.0) if t > 0.3 else 0.0
		cn.rotation.x = lerp_angle(cn.rotation.x, deg_to_rad(-6.0 - 26.0 * dal + 3.0 * sin(t * 17.0)), 1.0 - exp(-10.0 * dt))
	var pos: Vector3 = p.global_position
	var geri: Vector3 = p.global_basis.z
	age["pc"] += dt
	if age["pc"] > 0.07 and t > 0.15 and O.kamera_uzak(pos) < 40.0:
		age["pc"] = 0.0
		var pc := O.mi(v, "parca", _boya("boyun"), {"salinim": 0.05, "dalga": 0.03})
		O.sahne().add_child(pc)
		pc.global_position = pos + geri * randf_range(2.6, 4.0) + Vector3(randf_range(-0.5, 0.5), randf_range(-0.3, 0.6), randf_range(-0.5, 0.5))
		pc.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		pc.scale = Vector3.ONE * randf_range(0.9, 1.5)
		O.surec(pc, 0.3, func(x: float):
			pc.global_position += Vector3(0, 0.9, 0) / 60.0
			pc.set_instance_shader_parameter("isi", 1.0 - x * 2.5)
			pc.set_instance_shader_parameter("sonum", x / 0.3))
	age["yer"] += dt
	if age["yer"] > 0.08:
		age["yer"] = 0.0
		var wl := Y.su(pos, 2.5)
		if not is_nan(wl):
			if pos.y - wl < 3.0:
				WaterWaves.react(Vector3(pos.x, wl, pos.z), 1.0, "fire")
		else:
			var yer := Y.zemin(pos)
			if pos.y - yer < 3.0:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 2.4, O.YI.RUZGAR, 0.6, -geri, 1.0)


## Temas: başın gömüldüğü yerde iki bıyık yana açılır, ters taç yükselip dışa devrilir, yer alevleri kalır; kendi yanık izi
static func _carp(pj, c: Node3D, v: Dictionary, p: Vector3, kok: Node3D) -> void:
	var ileri: Vector3 = -kok.global_basis.z if is_instance_valid(kok) else Vector3.DOWN
	var g := Y.zemin(p)
	var yerde := p.y - g < 4.0
	var wl := Y.su(p, 3.0)
	var suda := not is_nan(wl) and p.y - wl < 4.0
	var at := Vector3(p.x, (wl if suda else g), p.z) if yerde or suda else p
	var uzak := O.kamera_uzak(at)
	var F := _boya("bas")
	# --- oynanış (eski çarpma: patlama izi 2.6 + mermi izi 2.2 + 6 m yarık; zemin bölgeleri ve itiş; sarsıntı tek, en güçlüsü)
	Dangle.blast(p, 40.0 * 2.6, 6.0 * 2.6)
	if p.y - g < 3.0 * 2.6:
		GroundFX.add(Vector3(p.x, g, p.z) + Vector3.UP * 0.12, "burning", 1.2 * 2.6 + 0.8, 4.0)
	if p.y - g < 2.5:
		GroundFX.add(Vector3(p.x, g, p.z), "cracked", 3.0 * 2.2 * 0.6, 5.0)
	GroundFX.add(pj.gp(p), "cracked", 6.0 * 0.6, 5.0)
	pj.shake(1.2)
	Sfx.play("boom", p, 0.8, 1.0)   # ağır düşüş
	Sfx.play("fire", p, 0.7, 0.8)
	# --- ters taç (yerde yatay; havada çarpma yönüne dik)
	var kt := Node3D.new()
	O.sahne().add_child(kt)
	kt.global_position = at
	var yon_yatay := Vector3(ileri.x, 0, ileri.z)
	if yon_yatay.length() < 0.1:
		yon_yatay = Vector3.FORWARD
	yon_yatay = yon_yatay.normalized()
	if yerde or suda:
		kt.rotation.y = atan2(-yon_yatay.x, -yon_yatay.z)
	else:
		kt.look_at(at + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
		kt.rotate_object_local(Vector3.RIGHT, PI * 0.5)   # taç tepesi geldiği yöne (-ileri)
	var tac := O.mi(v, "tac", _boya("boyun"), {"dalga": 0.05, "salinim": 0.08, "akis": 3.0, "ton_kay": 0.2})
	kt.add_child(tac)
	var biy: Array = []
	if uzak < 60.0:
		for s in [-1.0, 1.0]:
			var b := O.mi(v, "biyik", _boya("boyun"), {"dalga": 0.04, "salinim": 0.12, "akis": 3.4})
			kt.add_child(b)
			b.position = Vector3(0, 0.15, 0)
			biy.append([b, s])
	var R := 2.6
	var l := O.isik(kt, 9.0, 24.0)
	if l:
		l.position = Vector3(0, 3.0, 0)
	var bas: MeshInstance3D = null
	if uzak < 20.0:
		bas = Y.isi(Vector2(1, 1))
		bas.position = Vector3(0, 2.5, 0)
		kt.add_child(bas)
	O.surec(kt, 1.4, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		var dev := clampf((x - 0.14) / 0.4, 0.0, 1.0)       # taç dışa devrilir
		var son := clampf((x - 0.35) / 0.65, 0.0, 1.0)
		tac.scale = Vector3(R * (0.3 + 0.5 * buyu) * (1.0 + 0.10 * dev), R * buyu * (1.35 - 0.25 * dev), R * (0.3 + 0.5 * buyu) * (1.0 + 0.10 * dev))
		tac.set_instance_shader_parameter("ton_kay", 0.45 * (1.0 - clampf(x / 0.1, 0.0, 1.0)))
		tac.set_instance_shader_parameter("isi", 1.0 - 0.5 * dev - 0.3 * son)
		tac.set_instance_shader_parameter("kivir", 0.55 + 0.35 * dev)   # uçlar yukarı kalkar
		tac.set_instance_shader_parameter("sonum", son * son)
		for e in biy:
			var b: MeshInstance3D = e[0]
			var ac := 1.0 - pow(1.0 - clampf((x - 0.03) / 0.2, 0.0, 1.0), 2.0)
			b.scale = Vector3(float(e[1]) * R * 0.9 * maxf(0.05, ac), R * 0.7, R * 0.8)
			b.set_instance_shader_parameter("isi", 1.0 - 0.6 * dev)
			b.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.7, 0.0, 1.0))
		if bas:
			bas.scale = Vector3.ONE * R * 3.0 * buyu
			bas.set_instance_shader_parameter("guc", 1.4 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 1.3, 0.0, 1.0)))
	if uzak < 40.0:
		Y.zerre_at(at + Vector3.UP, 40 if uzak < 15.0 else 16, 1.5, Vector3.UP, 55.0, 7.0, 18.0, ["FFE458", "FF7214", "B91E0B"], -13.0)
	if suda:
		WaterWaves.react(at, 4.0, "fire")
		return
	if not yerde:
		return
	Y.iz((v["t"] as Dictionary).get("yanik"), at, 12.0, 12.0, 10.0)
	O.YI.ekle(at, R * 2.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.4)
	O.YI.ekle(at, R * 1.4, O.YI.YANIK, 10.0)
	# yerde kalan üç küçük alev öbeği (2.4 sn, eski yer ateşleriyle aynı)
	if uzak < 40.0:
		for q in 3:
			var yp := at + Vector3(randf_range(-2.6, 2.6), 0, randf_range(-2.6, 2.6))
			yp.y = Y.zemin(yp)
			var ya := O.mi(v, "yer", _boya("boyun"), {"dalga": 0.05, "salinim": 0.1, "akis": 2.4})
			O.sahne().add_child(ya)
			ya.global_position = yp
			ya.rotation.y = randf() * TAU
			var sc := randf_range(0.8, 1.3)
			O.surec(ya, 2.4, func(x: float):
				var u := clampf((x - 0.1) / 0.25, 0.0, 1.0)
				ya.scale = Vector3.ONE * sc * maxf(0.02, u) * (1.0 + 0.08 * sin(x * 13.0))
				ya.set_instance_shader_parameter("isi", 1.0 - 0.4 * x / 2.4)
				ya.set_instance_shader_parameter("sonum", clampf((x - 1.8) / 0.6, 0.0, 1.0)))
