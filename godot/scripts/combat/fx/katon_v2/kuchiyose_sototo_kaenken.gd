extends RefCounted
## Kuchiyose: Sōtō Kaenken v2 (Katon rehberi kart 68, palet F): çağrı girişi. Eski çağrı mührü (kullanıcı kuralı: bütün Kuchiyose eski
## mühürde) üstünde İKİ AYRI alev çenesi yerden kalkar, farklı açılara döner ve ayrı zamanlarda kapanır (iki baş); aralarından burgulu alev
## direği yükselir, Hōzuki'nin iki başlı bekçi köpeği içinden çıkar. Köpeğin kendisi, iki çene soketinden ayrı alev selleri, koku izi ve
## koşusu çağrı sisteminin kendi modeli / efektidir (kaenken.glb); burada değişmedi.
## Oynanış eskisiyle birebir (katon_g10.sototo): meşguliyet 0.8, tek bekçi (eskisi döner), 4.5 m önde, 0.35 sn'de çağrı (köpek sözleşmesi,
## kademe 1, Tenrō damgalı kaçak önce, yoksa hedef), sarsıntı 0.5.
## Görsel: plan/blender/katon/v2/kuchiyose_sototo_kaenken.py → data/fx_kuchiyose_sototo_kaenken.bin. Hareket her karede (60+ FPS).

const ID := "kuchiyose_sototo_kaenken"
const BOYA := {
	"akim": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.7, 5.5), "kontrast": 1.9, "yirt": 0.6, "delik": 0.08, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KU := preload("res://scripts/combat/fx/kuchi_fx.gd")
const KIZIL := Color(1.0, 0.28, 0.1)
## eski etkin zamanlama (summon stili, 0.5 / 0.6); kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "summon", "bl": "k_kuchiyose_sototo_kaenken", "pre": 0.5, "post": 0.6, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __tw = O.zb(t)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	for s in c.get_tree().get_nodes_in_group("summons"):   # tek bekçi: eskisi döner
		if s.get("owner_f") == c and String(s.def.get("model", "")) == "hozuki_hound":
			s.dismiss()
	var fw: Vector3 = pj.fwd(c, t)
	var pos: Vector3 = pj.gp(c.global_position + fw * 4.5)
	pj.anim(c, "push", 1.4)
	var DEF: Dictionary = LazyFx.g("TenroClanFX").HOUND_DEF
	KU.muhur(pj, pos, atan2(-fw.x, -fw.z), 3.6, 0.2, 1.4, Color(1.0, 0.22, 0.08))
	if not v.is_empty():
		_giris(v, pos, fw)
	Sfx.play("fire", pos, 0.7, 0.9)
	# --- oynanış (eski kayıttan birebir)
	pj.after(0.35, func():
		var c_l0: Node3D = __cw.get_ref()
		var t_l0: Node3D = __tw.get_ref()
		if not pj.live(c_l0):
			return
		var sm = Summon.new()
		sm.contract = "köpek"
		sm.tier = 1
		sm.def = DEF.duplicate(true)
		sm.owner_f = c_l0
		sm.team = c_l0.team
		c_l0.get_tree().current_scene.add_child(sm)
		sm.global_position = pos
		sm.facing = c_l0.facing if c_l0.get("facing") != null else 0.0
		pj.shake(0.5)
		Sfx.play("boom", pos, 0.7)
		sm.say(DEF["lines"].pick_random(), 3.0)
		# iz sürme: çağıranın damgaladığı (kaçan) hedef önce
		var prey: Node3D = null
		for f in c_l0.get_tree().get_nodes_in_group("fighters"):
			var rc = (f.get_meta("tenro") if f.has_meta("tenro") else null)
			if rc is Dictionary and rc.get("by") == c_l0 and pj.live(f):
				prey = f
		if prey == null and pj.live(t_l0):
			prey = t_l0
		if prey != null:
			sm.tgt = prey)


## Giriş ateşi: 0.08 sn'de iki çene (ayrı boyun açıları, 0.07 sn arayla), 0.3 / 0.37'de kapanır; 0.3'te direk; 0.6'da yanık
static func _giris(v: Dictionary, pos: Vector3, fw: Vector3) -> void:
	var F := _boya("akim")
	var uzak := O.kamera_uzak(pos)
	var yan := fw.cross(Vector3.UP).normalized()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos
	var l := O.isik(kok, 7.0, 14.0, KIZIL)
	if l:
		l.position = Vector3(0, 1.5, 0)
	var basl: Array = []
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var bas := Node3D.new()
		kok.add_child(bas)
		bas.position = yan * s * 1.15 - Vector3.UP * 1.6
		var bak := (fw + Vector3.UP * 1.3 + yan * s * 0.35).normalized()   # her boyun kendi açısında
		bas.basis = Basis.looking_at(bak, fw).scaled(Vector3.ONE * 1.25)
		var ust := O.mi(v, "cene_ust", F, {"dalga": 0.03, "salinim": 0.06, "akis": 3.2, "sonum": 1.0})
		var alt := O.mi(v, "cene_alt", F, {"dalga": 0.03, "salinim": 0.06, "akis": 3.2, "sonum": 1.0})
		bas.add_child(ust)
		bas.add_child(alt)
		basl.append([bas, ust, alt, 0.08 + 0.07 * i, s])
	var dr: MeshInstance3D = null
	O.surec(kok, 1.0, func(x: float):
		for e in basl:
			var bas: Node3D = e[0]
			var ust: MeshInstance3D = e[1]
			var alt: MeshInstance3D = e[2]
			var t0: float = e[3]
			var y := x - t0
			if y < 0.0:
				continue
			var kalk := 1.0 - pow(1.0 - clampf(y / 0.2, 0.0, 1.0), 2.0)
			var kapan := clampf((y - 0.2) / 0.06, 0.0, 1.0)
			var ac := deg_to_rad(42.0 * (1.0 - kapan) + 4.0)
			bas.position.y = -1.6 + 2.6 * kalk
			ust.rotation.x = ac
			alt.rotation.x = -ac
			var son := clampf((y - 0.32) / 0.3, 0.0, 1.0)
			ust.set_instance_shader_parameter("sonum", maxf(1.0 - clampf(y / 0.08, 0.0, 1.0), son))
			alt.set_instance_shader_parameter("sonum", maxf(1.0 - clampf(y / 0.08, 0.0, 1.0), son))
			ust.set_instance_shader_parameter("ton_kay", 0.35 * kapan * (1.0 - son))
		if l:
			l.light_energy = 7.0 * (1.0 - clampf((x - 0.5) / 0.5, 0.0, 1.0)))
	var dk := Node3D.new()
	O.sahne().add_child(dk)
	dk.global_position = pos
	var tm := [false]
	O.surec(dk, 1.2, func(x: float):
		if x < 0.3:
			return
		if not tm[0]:
			tm[0] = true
			var d := O.mi(v, "direk", F, {"dalga": 0.05, "salinim": 0.12, "akis": 3.6})
			d.name = "d"
			dk.add_child(d)
			d.rotation.y = randf() * TAU
			var kk := O.kor(40 if uzak < 15.0 else (14 if uzak < 40.0 else 4), 1.2, Vector3.UP, 40.0, 5.0, 13.0, true, true)
			(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -7.0, 0)
			O.sahne().add_child(kk)
			kk.global_position = pos + Vector3.UP
			kk.get_tree().create_timer(1.3).timeout.connect(kk.queue_free)
		var d2: MeshInstance3D = dk.get_node_or_null("d")
		if d2 == null:
			return
		var y := x - 0.3
		var b := 1.0 - pow(1.0 - clampf(y / 0.12, 0.0, 1.0), 3.0)
		var son := clampf((y - 0.4) / 0.5, 0.0, 1.0)
		d2.scale = Vector3(4.0 * (0.6 + 0.4 * b), 4.8 * maxf(0.03, b), 4.0 * (0.6 + 0.4 * b))
		d2.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - clampf(y / 0.2, 0.0, 1.0)))
		d2.set_instance_shader_parameter("kivir", 0.3 * son)
		d2.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		d2.set_instance_shader_parameter("sonum", son))
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(8.0, 3.0, 8.0)
	dc.cull_mask = 0xFFFFF
	dc.modulate.a = 0.0
	O.sahne().add_child(dc)
	dc.global_position = pos + Vector3.UP * 0.5
	dc.rotation.y = atan2(-fw.x, -fw.z)
	var tw := dc.create_tween()
	tw.tween_interval(0.6)
	tw.tween_property(dc, "modulate:a", 1.0, 0.2)
	tw.tween_interval(5.0)
	tw.tween_property(dc, "modulate:a", 0.0, 1.0)
	tw.tween_callback(dc.queue_free)
