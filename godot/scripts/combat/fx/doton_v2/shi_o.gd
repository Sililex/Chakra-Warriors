extends RefCounted
## Shī Ō (C0) v2 (Doton rehberi kart 080, palet K): kullanan kendini dev patlamaya çevirir (son çare).
## Oynanış eskisiyle birebir (bakuton_fx_a.shi_o): meşguliyet 2.0; modelin kendi toon malzemelerinin kopyası 1.1 sn'de kararır, beden
## 1.2 sn'de GERÇEK KEMİKLE şişer (karın / göğüs kesiti, baş ve uzuvlar orantılı); 1.4 sn'de malzemeler geri, ölçek 1; atış yerinde yarık zemin 22 m; atan yaşıyorsa 1 m yukarıda 15 m küre
## hasar 6.0, savurma 36, kaldırma 12, ağır, duraksama 0.2; oyuncuysa canı %10'a iner (en az 1); "boom", sarsıntı 2.6. Başta "charge".
## Görsel: plan/blender/doton/v2/shi_o.py → data/fx_shi_o.bin. Hazırlık: siluet koyulaşır, göğüste tek soluk çizgi gittikçe yoğunlaşır,
## bedenden kara kil külü yükselir. Salım: merkezde kısa beyaz basık kubbe (yakın kamerada küçülür, tam ekran flaş yok), merkezden
## gerçek etki sınırına (15 m) giden geniş enerji halkası, halkanın ardından yükselen ağır toz duvarı, yağan kül; ışık kademeli söner.

const ID := "shi_o"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")
const ALAN := 15.0


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 2.0)
	var at := c.global_position
	# modelin kendi toon malzemelerinin kopyası karartılır; patlamada eskileri geri konur (eski davranış)
	var saved = []
	var mdl: Node3D = c.model if "model" in c and c.model else c
	for mi in mdl.find_children("*", "MeshInstance3D", true, false):
		var orig = mi.material_override
		var src = orig if orig else (mi.mesh.surface_get_material(0) if mi.mesh and mi.mesh.get_surface_count() > 0 else null)
		if src is ShaderMaterial and src.get_shader_parameter("tint") != null:
			var dm: ShaderMaterial = src.duplicate()
			saved.append([mi, orig, dm])
			mi.material_override = dm
	var tw0 := mdl.create_tween()
	tw0.tween_method(func(k: float):
		for e in saved:
			e[2].set_shader_parameter("tint", Color.WHITE.lerp(Color(0.26, 0.23, 0.27), k)), 0.0, 1.0, 1.1)
	var ov = mdl.get("overlay")
	if ov != null and "grow" in ov:                                                    # gerçek kemik: karın ve göğüs balon gibi şişer, baş ve uzuvlar orantılı kalır
		tw0.parallel().tween_method(func(k: float): _sis(ov, k), 0.0, 1.0, 1.2).set_ease(Tween.EASE_IN)
	_dikis(pj, c, v)
	# bedenden kara kil külü yükselir (10 kez, 0.12 sn arayla)
	for k in 10:
		pj.after(k * 0.12, func():
			if pj.live(c) and O.kamera_uzak(c.global_position) < 50.0:
				var kl := O.toz(8, 0.45, Vector3.UP, 45.0, 0.5, 1.5, ["2C2828", "141212"], true, 1.1)
				var klm := kl.process_material as ParticleProcessMaterial
				klm.gravity = Vector3(0, 0.5, 0)
				klm.scale_min = 0.22                                                       # ince kül: şişen silueti örtmesin
				klm.scale_max = 0.55
				klm.initial_velocity_min = 1.2
				klm.initial_velocity_max = 2.6
				O.sahne().add_child(kl)
				kl.global_position = c.global_position + Vector3.UP * 1.0
				kl.emitting = true
				kl.get_tree().create_timer(1.4).timeout.connect(kl.queue_free))
	pj.after(1.4, func():
		for e in saved:
			if is_instance_valid(e[0]):
				e[0].material_override = e[1]
		if ov != null and is_instance_valid(ov):
			_sis(ov, 0.0)
		var o := at + Vector3.UP
		_patla(pj, v, at)
		_crack_zone(pj.gp(at), 22.0)
		if pj.live(c):
			pj.hit(c, o, 15.0, pj.inf(c, ID, 6.0, {"knock": 36.0, "launch": 12.0, "kind": "heavy", "element": "bakuton", "hitstop": 0.2}))
			if c is Player:
				c.hp = maxf(1.0, c.hp * 0.1)
		Sfx.play("boom", o, 0.4)
		pj.shake(2.6))
	Sfx.play("charge", at, 0.6)


## Şişme: omurga (karın) ve göğüs kesitçe genişler; boyun, kol ve bacak ölçeği ana kemiğin büyümesini geri alır (baş, eller aynı boy)
static func _sis(ov, k: float) -> void:
	var G: Dictionary = ov.grow
	var ad := ["Spine", "Chest", "Neck", "LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg"]
	if k <= 0.001:
		for b in ad:
			G.erase(b)
		return
	var kar := Vector3(1.0 + 0.85 * k, 1.0 + 0.12 * k, 1.0 + 1.05 * k)                   # karın
	var gog := Vector3(1.0 + 0.55 * k, 1.0 + 0.08 * k, 1.0 + 0.65 * k)                   # göğüs (etkin)
	G["Spine"] = kar
	G["Chest"] = gog / kar
	G["Neck"] = Vector3.ONE / gog
	var kol := Vector3.ONE * (1.0 + 0.18 * k) / ((gog.x + gog.z) * 0.5)
	G["LeftUpperArm"] = kol
	G["RightUpperArm"] = kol
	G["LeftUpperLeg"] = Vector3(1.0 + 0.35 * k, 1.0, 1.0 + 0.35 * k)
	G["RightUpperLeg"] = G["LeftUpperLeg"]


## Göğüste tek soluk çizgi: 1.4 sn boyunca incecikten belirgin parlaklığa yoğunlaşır, göğsü izler
static func _dikis(pj, c: Node3D, v: Dictionary) -> void:
	var d := O.mi(v, "sert_dikis", KO.patlama(), {"isi": 0.6, "dalga": 0.0, "sonum": 0.9}, false)
	O.sahne().add_child(d)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(d, 1.4, func(x: float):
		var c_g: Node3D = VFX.canli(c_k)
		if not pj.live(c_g):
			d.visible = false
			return
		var u := x / 1.4
		var fd: Vector3 = c_g.face_dir()
		var boy: float = float(c_g.get("height")) if c_g.get("height") != null else 1.8
		d.global_position = c_g.global_position + Vector3.UP * boy * 0.68 + fd * 0.28
		d.look_at(d.global_position + fd, Vector3.UP)
		d.scale = Vector3(1.0 + 1.5 * u * u, 1.0, 1.0) * (1.0 + 0.15 * u)
		d.set_instance_shader_parameter("sonum", 0.9 - 0.9 * minf(1.0, u * 1.3))
		d.set_instance_shader_parameter("isi", 0.6 + 0.4 * u))


## Salım: kısa basık beyaz kubbe + çepere giden geniş halka + ardından ağır toz duvarı + kül; ışık kademeli söner
static func _patla(pj, v: Dictionary, at: Vector3) -> void:
	var g: Vector3 = pj.gp(at)
	var uzak := O.kamera_uzak(g)
	# merkez kubbesi: kameraya yakınsa küçük kalır (ekranı kaplamaz)
	var R := clampf(uzak - 3.0, 1.2, 3.6)
	var ck := O.mi(v, "cekirdek", KO.patlama(), {"dalga": 0.1, "isi": 1.0}, false)
	O.sahne().add_child(ck)
	ck.global_position = g
	var l := O.isik(ck, 16.0, 55.0, Color(0.95, 0.98, 1.0))
	if l:
		l.position = Vector3(0, 3.0, 0)
	O.surec(ck, 1.1, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		ck.scale = Vector3.ONE * R * (0.2 + 0.8 * buyu)
		ck.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.15) / 0.55, 0.0, 1.0))
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.65, 0.0, 1.0))
		if l:
			l.light_energy = 16.0 * pow(1.0 - clampf(x / 1.1, 0.0, 1.0), 1.5))
	# geniş enerji halkası: 0.6 sn'de 15 m'ye
	var h := O.mi(v, "sert_halka", KO.patlama(), {"dalga": 0.0, "isi": 1.0}, false)
	O.sahne().add_child(h)
	h.global_position = g + Vector3.UP * 0.15
	var rr := [0.0]
	O.surec(h, 0.85, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.2)
		var r := 1.0 + (ALAN - 1.0) * u
		rr[0] = r
		h.scale = Vector3(r, 14.0 - 6.0 * u, r)
		h.set_instance_shader_parameter("isi", 1.0 - 0.7 * u)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.3, 0.0, 1.0)))
	# ağır toz duvarı: halkanın 0.12 sn ardından, yükselip kalınlaşır, 3.5 sn'de erir
	var tz := O.mi(v, "toz", O.tas(["B8AE9E", "7E7568", "3E3934"]))
	O.sahne().add_child(tz)
	tz.global_position = g
	tz.rotation.y = randf() * TAU
	tz.visible = false
	O.surec(tz, 3.8, func(x: float):
		var u := clampf((x - 0.12) / 0.65, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		tz.visible = x > 0.12
		var r := 1.5 + (ALAN - 2.0) * e
		tz.scale = Vector3(r, 2.0 + 8.0 * e + 2.0 * clampf((x - 0.8) / 2.0, 0.0, 1.0), r)
		tz.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 2.2, 0.0, 1.0)))
	# yağan kül
	if uzak < 80.0:
		pj.after(0.5, func():
			var kl := O.toz(24, 9.0, Vector3.DOWN, 40.0, 0.3, 1.2, ["2C2828", "4A4545"], true, 3.0)
			(kl.process_material as ParticleProcessMaterial).gravity = Vector3(0, -1.2, 0)
			(kl.process_material as ParticleProcessMaterial).scale_min = 1.5
			(kl.process_material as ParticleProcessMaterial).scale_max = 3.0
			O.sahne().add_child(kl)
			kl.global_position = g + Vector3.UP * 8.0
			kl.emitting = true
			kl.get_tree().create_timer(3.5).timeout.connect(kl.queue_free))
	O.YI.ekle(g, 10.0, O.YI.YANIK, 16.0)
	O.YI.ekle(g, ALAN, O.YI.RUZGAR, 1.4, Vector3.ZERO, 1.6)
	var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
	if tex:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tex
		dc.size = Vector3(22.0, 8.0, 22.0)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 1.5
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(14.0)
		tw.tween_property(dc, "modulate:a", 0.0, 3.0)
		tw.tween_callback(dc.queue_free)
