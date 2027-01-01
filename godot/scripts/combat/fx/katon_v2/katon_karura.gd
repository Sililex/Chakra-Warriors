extends RefCounted
## Katon Renkei: Karura v2 (Katon rehberi kart 47, palet F): iki akıştan şekillenen çengelli gagalı büyük ateş kuşu.
## Oynanış eskisiyle birebir (katon_g7.karura): meşguliyet 1.1, hedef 34 m; ağızdan iki akış 0.62 sn; 0.4 sn'de itme hareketi, kuş ağız + 2.5 m
## önden hız 14, ömür 2.6, güdüm (dönüş 2.0), yarıçap 2.2, hasar 2.2 (itme 16, fırlatma 6, yanık 5); çarpınca patlama izi + yarık + 7 m alan
## vuruşu 0.9 (itme 14, fırlatma 6, yanık 3) + sarsıntılar. Görsel: plan/blender/katon/v2/katon_karura.py → data/fx_katon_karura.bin.
## Hazırlık: iki üfleme akışı burularak göğüste birleşir; önce baş, sonra kanatlar açılır (dirsek, bilek ve ayrı telekler gecikmeli).
## Uçuş: ağır kanat çırpışı (her vuruşta hava sesi), yön anlık hızdan; hedefe yaklaşınca kanatlar geriye katlanır (dalış).
## Temas: gaga önce değer, iki kanat öne kapanıp tüy biçimli kıvılcımlara ayrılır; yere yakınsa yatay alev halkası + kendi yanık izi.

const ID := "katon_karura"
const BOYA := {
	"govde": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1, 2.6), "kontrast": 1.7, "yirt": 0.38, "kontur": 0.15}],
	"telek": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.55, 7), "kontrast": 1.7, "yirt": 0.5, "kontur": 0.14}],
	"jet": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(0.8, 6), "kontrast": 1.8, "yirt": 0.6, "delik": 0.08, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (Gōkakyū hareketi zorlaması yerine kendi 60 kare/sn klibi), 0.6 sn toparlanma
const PANIM := {"base": "breath", "bl": "k_katon_karura", "pre": 0.7, "post": 0.6, "kendi": true}
const VS := 2.0                                     # kuş ölçeği (model kanat açıklığı ~3.7 birim → ~7.4 m)
const OMUZ := Vector3(0.17, 0.1, -0.15)             # model birimi (Blender'daki eklem yerleri, Godot ekseninde)
const DIRSEK := Vector3(0.5, 0, 0)
const BILEK := Vector3(0.42, 0, 0)
const KUYRUK := Vector3(0, 0, 0.5)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 34.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var F := _boya("telek")
	# iki üfleme akışı: ağızdan çıkar, burularak uzar (göğüste birleşecek yer: 2.5 m önde)
	var jet := O.mi(v, "jet", _boya("jet"), {"dalga": 0.03, "salinim": 0.02, "akis": 5.0, "ton_kay": 0.1})
	O.sahne().add_child(jet)
	O.surec(jet, 0.62, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			jet.global_position = KA.agiz(pj, c_l0)
			jet.global_basis = Basis.looking_at(c_l0.face_dir(), Vector3.UP).scaled(Vector3(3.0, 3.0, 2.5 * (0.15 + 0.95 * smoothstep(0.0, 0.4, x))))
		jet.set_instance_shader_parameter("sonum", clampf((x - 0.47) / 0.15, 0.0, 1.0)))
	pj.after(0.4, func():
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1 = __ttw.get_ref()
		if not pj.live(c_l1):
			return
		pj.anim(c_l1, "push", 1.3)
		var mo = KA.agiz(pj, c_l1)
		var fd = c_l1.face_dir()
		var uzak := O.kamera_uzak(mo)
		var kus := _kus(v, F, uzak)
		var kok = kus["kok"]
		var pr = pj.shot(c_l1, mo + fd * 2.5, pj.aim_at(c_l1, tt_l1, mo), 14.0, kok, pj.inf(c_l1, ID, 2.2, {"knock": 16.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 5.0, "kendi_iz": true}), tt_l1, false, 2.6, func(p, hd):
			var c_l2: Node3D = __cw.get_ref()
			_carp(pj, v, kus, p, hd)
			# --- oynanış (p_katon_karura'dan birebir: patlama + yarık + ikinci alan vuruşu)
			var FB = LazyFx.g("KatonFXB")
			FB._blast_marks(p, 3.6)
			if Game.world:
				Game.world.env.add_shake(0.6 * 3.0)
			Sfx.play("boom", p)
			FB._crack_zone(pj.gp(p), 9.0)
			pj.hit(c_l2, p, 7.0, pj.inf(c_l2, ID, 0.9, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
			pj.shake(1.4))
		pr.homing_turn = 2.0
		pr.radius = 2.2
		var yas := [0.0, 0.0, false]
		pr.on_tick = func(p, dt: float) -> void:
			var tt_l3 = __ttw.get_ref()
			yas[0] += dt
			_ucus(p, kus, tt_l3, yas))
	Sfx.play("fire", c.global_position, 0.5)


## Kuş düğümü (-Z ileri): gövde, yelpaze kuyruk, iki kanat (omuz → dirsek → bilek eklemleri; sol kanat aynalı)
static func _kus(v: Dictionary, F: Material, uzak: float) -> Dictionary:
	var kok := Node3D.new()
	var g := Node3D.new()
	kok.add_child(g)
	g.scale = Vector3.ONE * VS * 0.3
	var govde := O.mi(v, "govde", _boya("govde"), {"dalga": 0.025, "salinim": 0.02, "akis": 3.0})
	g.add_child(govde)
	var kp := Node3D.new()
	kp.position = KUYRUK
	g.add_child(kp)
	kp.add_child(O.mi(v, "kuyruk", F, {"dalga": 0.02, "salinim": 0.08, "akis": 3.0}))
	var kanat: Array = []
	for s in [1.0, -1.0]:
		var om := Node3D.new()
		om.position = Vector3(OMUZ.x * s, OMUZ.y, OMUZ.z)
		om.scale = Vector3(s, 1, 1)
		g.add_child(om)
		var oz := Node3D.new()
		om.add_child(oz)
		oz.add_child(O.mi(v, "kanat_kol", F, {"dalga": 0.02, "salinim": 0.04, "akis": 3.0}))
		var dz := Node3D.new()
		dz.position = DIRSEK
		oz.add_child(dz)
		dz.add_child(O.mi(v, "kanat_on", F, {"dalga": 0.02, "salinim": 0.05, "akis": 3.0}))
		var bz := Node3D.new()
		bz.position = BILEK
		dz.add_child(bz)
		if uzak < 70.0:
			bz.add_child(O.mi(v, "kanat_tuy", F, {"dalga": 0.015, "salinim": 0.07, "akis": 3.2}))
		kanat.append([oz, dz, bz])
	if uzak < 45.0:
		var kr := O.kor(26 if uzak < 20.0 else 10, 1.4, Vector3(0, 0.2, 1), 35.0, 1.0, 5.0)
		kr.position = Vector3(0, 0, 1.0)
		kok.add_child(kr)
		var a := AudioStreamPlayer3D.new()
		a.stream = Sfx._pick("fire")
		a.unit_size = 6.0
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
		a.pitch_scale = 0.7
		a.autoplay = true
		kok.add_child(a)
	if uzak < 60.0:
		var l := O.isik(kok, 5.0, 16.0)
		if l:
			l.position = Vector3(0, 0.6, 0)
	return {"kok": kok, "g": g, "govde": govde, "kanat": kanat, "evre": 0.0}


## Uçuş: 0-0.12 sn baş ve gövde belirir; 0.08-0.4 kanatlar açılır (dirsek, bilek gecikmeli); ağır çırpış 2 Hz (omuz → dirsek → bilek
## gecikmeli dalga); hedefe ~10 m kala kanatlar geriye katlanır, çırpış söner (dalış)
static func _ucus(p, kus: Dictionary, tt, yas: Array) -> void:
	var t: float = yas[0]
	var g = kus["g"]
	if not is_instance_valid(g):
		return
	g.scale = Vector3.ONE * VS * lerpf(0.3, 1.0, 1.0 - pow(1.0 - clampf(t / 0.12, 0.0, 1.0), 3.0))
	var acil := clampf((t - 0.08) / 0.2, 0.0, 1.0)
	var acil2 := clampf((t - 0.16) / 0.24, 0.0, 1.0)
	var dal := 0.0
	if tt != null and is_instance_valid(tt):
		dal = clampf((10.0 - (tt.global_position - (p as Node3D).global_position).length()) / 6.0, 0.0, 1.0)
	else:
		dal = clampf((t - 1.7) / 0.5, 0.0, 1.0)
	if dal > 0.3 and not yas[2]:
		yas[2] = true
		Sfx.play("whoosh", (p as Node3D).global_position, 1.8, 0.45)
	var w := t * TAU * 2.0
	var gen := 1.0 - dal
	var son_sin := sin(w - TAU * 2.0 * 0.016)
	if sin(w) < 0.0 and son_sin >= 0.0 and gen > 0.4 and t > 0.3:   # aşağı vuruş başı: ağır hava vuruşu
		Sfx.play("whoosh", (p as Node3D).global_position, 0.6, 0.5)
	for k in kus["kanat"]:
		var oz: Node3D = k[0]
		var dz: Node3D = k[1]
		var bz: Node3D = k[2]
		oz.scale = Vector3.ONE * maxf(0.02, acil)
		oz.rotation = Vector3(0, -1.1 * dal, 0.5 * sin(w) * gen * acil + 0.1)
		dz.rotation = Vector3(0, -1.4 * (1.0 - acil2) - 0.5 * dal, 0.3 * sin(w - 0.7) * gen)
		bz.rotation = Vector3(0, -1.2 * (1.0 - acil2) - 0.4 * dal + 0.15 * sin(w - 1.4) * gen, 0.35 * sin(w - 1.4) * gen)
	g.position = Vector3(0, -0.15 * sin(w + 0.6) * gen, 0)


## Temas: gaga değer (ön ezilme + parlama), iki kanat öne kapanır (0.12 sn), kuş tüy biçimli kıvılcımlara ayrılır; yerde halka + iz
static func _carp(_pj, v: Dictionary, kus: Dictionary, p: Vector3, hedef) -> void:
	var kok = kus["kok"]
	var F := _boya("telek")
	var uzak := O.kamera_uzak(p)
	var ileri = -kok.global_basis.z.normalized() if is_instance_valid(kok) else Vector3.FORWARD
	if is_instance_valid(kok):
		kok.reparent(O.sahne())
		for ch in kok.get_children():
			if ch is GPUParticles3D:
				(ch as GPUParticles3D).emitting = false
			elif ch is AudioStreamPlayer3D:
				ch.queue_free()
		var g = kus["g"]
		var govde = kus["govde"]
		var kanat: Array = kus["kanat"]
		var meshler: Array = g.find_children("*", "MeshInstance3D", true, false)
		O.surec(kok, 0.45, func(x: float):
			var u := clampf(x / 0.12, 0.0, 1.0)
			g.scale = Vector3(1.0 + 0.15 * u, 1.0 + 0.15 * u, 1.0 - 0.3 * u) * VS
			govde.set_instance_shader_parameter("ton_kay", 0.5 * u)
			for k in kanat:
				(k[0] as Node3D).rotation = Vector3(0, 1.25 * u, -0.25 * u)
				(k[1] as Node3D).rotation = Vector3(0, 0.6 * u, 0)
			for m in meshler:
				(m as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.3, 0.0, 1.0)))
		# tüy biçimli kıvılcımlar: kapanan kanatlardan dışa, öne ve yukarı
		var n := 14 if uzak < 30.0 else (7 if uzak < 60.0 else 0)
		for i in n:
			var tu := O.mi(v, "tuy", F, {"dalga": 0.0, "salinim": 0.03, "akis": 3.0})
			O.sahne().add_child(tu)
			var yan = ileri.cross(Vector3.UP).normalized() * (1.0 if i % 2 == 0 else -1.0)
			var bas = p + yan * randf_range(1.0, 3.2) + Vector3.UP * randf_range(-0.3, 0.8)
			tu.global_position = bas
			tu.scale = Vector3.ONE * VS * randf_range(1.6, 2.4)
			var hiz = (yan * randf_range(3.0, 8.0) + ileri * randf_range(2.0, 6.0) + Vector3.UP * randf_range(3.0, 7.0))
			var don := Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
			var dur := [bas, hiz, 0.0]
			tu.look_at(bas + hiz, Vector3.UP)
			O.surec(tu, 0.8, func(x: float):
				var dt := x - float(dur[2])
				dur[2] = x
				dur[1] = (dur[1] as Vector3) * (1.0 - 2.5 * dt) + Vector3(0, -6.0, 0) * dt
				tu.global_position += (dur[1] as Vector3) * dt
				tu.rotation += don * dt
				tu.set_instance_shader_parameter("isi", 1.0 - x)
				tu.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.5, 0.0, 1.0)))
	# ışık parlaması ve közler
	var fl := Node3D.new()
	O.sahne().add_child(fl)
	fl.global_position = p + Vector3.UP * 1.5
	var l := O.isik(fl, 10.0, 26.0)
	O.surec(fl, 1.0, func(x: float):
		if l:
			l.light_energy = 10.0 * pow(1.0 - x, 2.0))
	if uzak < 60.0:
		var kz := O.kor(40 if uzak < 25.0 else 14, 1.2, Vector3.UP, 80.0, 5.0, 16.0, true, true)
		(kz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5.0, 0)
		O.sahne().add_child(kz)
		kz.global_position = p + Vector3.UP * 0.8
		kz.get_tree().create_timer(1.2).timeout.connect(kz.queue_free)
	# yere yakın: yatay yayılan alçak alev halkası + kendi yanık izi (suya düşerse buharlaştırır, iz bırakmaz)
	var gz: Vector3 = Game.jutsu_floor_at(p)
	if p.y - gz.y < 3.0:
		var R := 3.8
		var h := O.mi(v, "halka", _boya("jet"), {"dalga": 0.04, "salinim": 0.06, "akis": 3.0})
		O.sahne().add_child(h)
		h.global_position = gz + Vector3.UP * 0.05
		O.surec(h, 0.9, func(x: float):
			var b := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 3.0)
			h.scale = Vector3(R * (0.25 + 0.9 * b), R * (0.5 + 0.6 * clampf((x - 0.1) / 0.3, 0.0, 1.0)), R * (0.25 + 0.9 * b))
			h.set_instance_shader_parameter("kivir", 0.3 * clampf((x - 0.15) / 0.3, 0.0, 1.0))
			h.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.2) / 0.5, 0.0, 1.0))
			h.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.55, 0.0, 1.0)))
		O.YI.ekle(gz, R * 1.3, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.2)
	if hedef == null and p.y - Game.terrain_height(p.x, p.z) < 2.0:
		var r := clampf(2.2 * 1.8, 1.2, 5.0)
		if not (not SavasSuyu.hepsi.is_empty() and SavasSuyu.buharlastir(p, r, r * r * 1.5) > 0.2):
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
			dc.size = Vector3(r * 2.4, 3.0, r * 2.4)
			O.sahne().add_child(dc)
			dc.global_position = gz + Vector3.UP * 0.5
			dc.global_basis = Basis.looking_at(Vector3(ileri.x, 0, ileri.z).normalized() if Vector2(ileri.x, ileri.z).length() > 0.1 else Vector3.FORWARD, Vector3.UP)
			var tw := dc.create_tween()
			tw.tween_interval(randf_range(8.0, 11.0))
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	Sfx.play("fire", p, 0.8, 0.6)
