extends RefCounted
## Tenrō Kaken v2 (Katon rehberi kart 66, palet P; kaynak refs/kusa/Heavenly_Prison_Fire_Sword.png): uzatılan avucun önünde üç mavi chakra
## halkası döner ve üst üste sıkışır, merkez sarı alev kütlesine döner, ileri uzanan ağır alev bıçağı olur (kök mavi kalır). Atılıp göğse
## saplar: korumayı deler, alev hedefin sırtından fışkırır ve bedenini sarar; ardından yanan hedef savrulur, bıçağın ucu çözülür.
## Oynanış eskisiyle birebir (katon_g10.tenro_kaken): menzil 14, meşguliyet 1.6, 0.55 sn bıçak, 0.8 sn atılış (0.12 sn), 0.13 sn sonra
## göğüs vuruşu 1.4 m / 1.4 × çarpan (koruma deler, yanma 6, hitstop 0.12), sarsıntı 0.4; 0.45 sn sonra savurma 0.25 × çarpan (knock 18, launch 7).
## Görsel: plan/blender/katon/v2/tenro_kaken.py → data/fx_tenro_kaken.bin. Hareket her karede (60+ FPS).

const ID := "tenro_kaken"
const BOYA := {
	"mavi": [Vector3(0.012, 0.02, 0.24), Vector3(0.03, 0.28, 1.7), Vector3(0.35, 1.6, 2.6), Vector3(2.4, 3.6, 3.6), {"sik": Vector2(0.7, 5), "kontrast": 1.4, "yirt": 0.42, "delik": 0.04, "kontur": 0.1}],
	"bicak": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.5, 5), "kontrast": 1.6, "yirt": 0.45, "kontur": 0.12}],
	"sarma": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.9, 5), "kontrast": 1.8, "yirt": 0.6, "delik": 0.06, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const MAVI := Color(0.35, 0.6, 1.0)
## eski etkin zamanlama (power stili, 0.45 / 0.4); kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "power", "bl": "k_tenro_kaken", "pre": 0.45, "post": 0.4, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 14.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.busy(c, 1.6)
	if tt != null and c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "cast_in", 1.0)
	var hand: Node3D = pj.bone_attach(c, "RightHand")
	var __handw = O.zb(hand)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var fw: Vector3 = pj.fwd(c, tt)
	var el := func() -> Vector3:
		var c_l0: Node3D = __cw.get_ref()
		var hand_l0: Node3D = __handw.get_ref()
		return (hand_l0.global_position if hand_l0 != null and is_instance_valid(hand_l0) else (c_l0.global_position if is_instance_valid(c_l0) else Vector3.ZERO) + Vector3.UP * 1.3) + fw * 0.35
	var bicak := _bicak(v, c, el, fw)
	Sfx.play("chakra", c.global_position, 1.1, 0.6)
	pj.after(0.3, func():   # yükselen mavi tını
		var c_l1: Node3D = __cw.get_ref()
		if pj.live(c_l1):
			Sfx.play("chakra", c_l1.global_position, 1.45, 0.45))
	pj.after(0.55, func():
		var c_l2: Node3D = __cw.get_ref()
		if not pj.live(c_l2):
			return
		Sfx.play("fire", c_l2.global_position, 0.9, 0.9))
	# atılış + saplama (0.8 sn): hedefin dibine, göğse
	pj.after(0.8, func():
		var c_l3: Node3D = __cw.get_ref()
		var tt_l3 = __ttw.get_ref()
		if not pj.live(c_l3):
			return
		pj.anim(c_l3, "cross", 1.8)
		var dest: Vector3 = (tt_l3.global_position - fw * 1.2) if pj.live(tt_l3) else c_l3.global_position + fw * 4.0
		var tw := c_l3.create_tween()
		tw.tween_property(c_l3, "global_position", Vector3(dest.x, c_l3.global_position.y, dest.z), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		Sfx.play("whoosh", c_l3.global_position, 1.3, 0.5)
		pj.after(0.13, func():
			var c_l4: Node3D = __cw.get_ref()
			if not pj.live(c_l4):
				return
			# --- oynanış (eski kayıttan birebir)
			var chest: Vector3 = c_l4.global_position + fw * 1.3 + Vector3.UP * 1.25
			var m: float = Jutsu._mult(c_l4) * Jutsu._elem_bonus(c_l4, "katon")
			var hits: Array = pj.hit(c_l4, chest, 1.4, pj.inf(c_l4, ID, 1.4 * m, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "pierce_guard": true, "burn": 6.0, "hitstop": 0.12, "element": "katon", "dir": fw}))
			pj.shake(0.4)
			Sfx.play("hit_blade", chest, 0.8, 0.9)
			for e in hits:
				var back: Vector3 = e.global_position + Vector3.UP * 1.2 + fw * 0.4
				_sirt(v, back, fw)   # yalnız doğrulanmış isabette (ıskada arka alev yok)
				_sarma(v, e, 0.45)
				# yanan hedef bıçakla uzağa savrulur (0.45 sn sonra)
				pj.after(0.45, func():
					var c_l5: Node3D = __cw.get_ref()
					if is_instance_valid(bicak):
						bicak.set_meta("coz", true)   # savrulurken bıçağın ucu çözülür
					if pj.live(e):
						e.take_hit(pj.inf(c_l5, ID, 0.25 * m, {"knock": 18.0, "launch": 7.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": fw}))
						Sfx.play("whoosh", e.global_position, 0.7, 0.8)
						var kk := O.kor(14, 0.3, fw + Vector3.UP * 0.4, 25.0, 6.0, 13.0, true, true)
						O.sahne().add_child(kk)
						kk.global_position = e.global_position + Vector3.UP
						kk.get_tree().create_timer(0.9).timeout.connect(kk.queue_free))))
	pj.free_after(2.0, hand)


## Avuçtaki biçim (her kare elde, ileri bakar): 0-0.55 halkalar döner ve sıkışır → 0.4-0.6 sarı kütle → 0.55-0.73 bıçak ileri uzar;
## kök mavi kalır; 1.55'te ya da savurmada uçtan çözülür
static func _bicak(v: Dictionary, c: Node3D, el: Callable, fw: Vector3) -> Node3D:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var uzak := O.kamera_uzak(c.global_position)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = el.call()
	kok.global_basis = Basis.looking_at(fw, Vector3.UP)
	var M := _boya("mavi")
	var F := _boya("bicak")
	var halkalar: Array = []
	for k in 3:
		var h := O.mi(v, "halka", M, {"dalga": 0.0, "salinim": 0.0, "akis": 4.0, "sonum": 1.0})
		h.rotation.z = k * 2.1
		kok.add_child(h)
		halkalar.append(h)
	var kutle := O.mi(v, "kutle", F, {"dalga": 0.03, "salinim": 0.04, "akis": 3.0, "sonum": 1.0, "ton_kay": 0.25})
	kok.add_child(kutle)
	var kilic := O.mi(v, "kilic", F, {"dalga": 0.02, "salinim": 0.05, "akis": 4.2, "sonum": 0.0})
	kilic.scale = Vector3(1, 1, 0.001)
	kilic.visible = false
	kok.add_child(kilic)
	var kk := O.mi(v, "kok", M, {"dalga": 0.0, "salinim": 0.03, "akis": 3.0, "sonum": 1.0})
	var __kkw = O.zb(kk)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	kok.add_child(kk)
	var l := O.isik(kok, 3.0, 6.0, MAVI)
	var kr: GPUParticles3D = null
	if uzak < 30.0:
		kr = O.kor(10 if uzak < 15.0 else 4, 0.12, Vector3(0, 0.3, 1), 25.0, 0.6, 2.2)
		kr.emitting = false
		kr.position = Vector3(0, 0, -1.2)
		kok.add_child(kr)
	var coz := [-1.0]
	O.surec(kok, 1.62, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var kk_l0 = __kkw.get_ref()
		if is_instance_valid(c_l0):
			kok.global_position = el.call()
		# halkalar: avuç önünde dönerek üst üste sıkışır, sonra söner
		var sik := smoothstep(0.0, 0.55, x)
		for k in 3:
			var h: MeshInstance3D = halkalar[k]
			h.rotation.z += (0.09 + 0.03 * k) * (1.0 + 2.0 * sik)
			var r := lerpf(0.5 - 0.08 * k, 0.17 + 0.02 * k, sik) * smoothstep(0.0, 0.12 + 0.06 * k, x)
			h.scale = Vector3(r, r, r)
			h.position.z = lerpf(-0.08 - 0.16 * k, -0.28 - 0.02 * k, sik)
			h.set_instance_shader_parameter("sonum", maxf(1.0 - x / 0.1, clampf((x - 0.6) / 0.15, 0.0, 1.0)))
			h.set_instance_shader_parameter("ton_kay", 0.3 * sik)
		# kütle: sıkışan halkaların yerinde sarıya döner
		var ku := clampf((x - 0.4) / 0.2, 0.0, 1.0)
		kutle.scale = Vector3.ONE * (0.15 + 0.85 * ku) * (1.0 + 0.06 * sin(x * 31.0))
		kutle.position.z = -0.3 * (1.0 - ku)
		kutle.set_instance_shader_parameter("sonum", 1.0 - ku if x < 0.7 else clampf((x - 0.75) / 0.25, 0.0, 0.55))
		kutle.set_instance_shader_parameter("ton_kay", 0.45 * (1.0 - clampf((x - 0.55) / 0.3, 0.0, 1.0)))
		# bıçak: 0.55'ten 0.18 sn'de ileri uzar (önce sapsarı, oturunca turuncu); kök mavi
		if x >= 0.55:
			kilic.visible = true
			var u := clampf((x - 0.55) / 0.18, 0.0, 1.0)
			kilic.scale = Vector3(0.6 + 0.4 * u, 0.6 + 0.4 * u, maxf(0.02, 1.0 - pow(1.0 - u, 3.0)))
			kilic.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - clampf((x - 0.6) / 0.35, 0.0, 1.0)))
			kk_l0.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.5) / 0.1, 0.0, 1.0))
			if kr and not kr.emitting and x < 1.4:
				kr.emitting = true
		if l:
			l.light_color = MAVI.lerp(O.ISIK_RENK, clampf((x - 0.45) / 0.25, 0.0, 1.0))
			l.light_energy = 3.0 + 2.0 * clampf((x - 0.55) / 0.2, 0.0, 1.0)
		# çözülme: savurmada (ya da 1.4'ten sonra) uçtan köke; kullanıcı düşerse hemen
		if coz[0] < 0.0 and (kok.has_meta("coz") or x > 1.4 or not is_instance_valid(c_l0) or (c_l0.has_method("is_dead") and c_l0.is_dead())):
			coz[0] = x
		if coz[0] >= 0.0:
			var s := clampf((x - coz[0]) / 0.2, 0.0, 1.0)
			kilic.set_instance_shader_parameter("sonum", s * 1.1)
			kilic.set_instance_shader_parameter("isi", 1.0 - 0.6 * s)
			kk_l0.set_instance_shader_parameter("sonum", s)
			kutle.set_instance_shader_parameter("sonum", s)
			if kr:
				kr.emitting = false
			if l:
				l.light_energy *= 1.0 - s)
	return kok


## Sırttan fışkıran alev: ileri (fw) açılır, uçları yukarı kıvrılır, 0.6 sn'de söner
static func _sirt(v: Dictionary, at: Vector3, fw: Vector3) -> void:
	var n := O.mi(v, "sirt", _boya("sarma"), {"dalga": 0.05, "salinim": 0.1, "akis": 3.6, "ton_kay": 0.4})
	O.sahne().add_child(n)
	n.global_position = at
	n.global_basis = Basis.looking_at(fw, Vector3.UP)
	var l := O.isik(n, 6.0, 12.0)
	if l:
		l.position = Vector3(0, 0, -1.0)
	O.surec(n, 0.7, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.2) / 0.5, 0.0, 1.0)
		n.scale = Vector3(0.6 + 0.5 * b, 0.6 + 0.5 * b, 0.1 + 0.95 * b)
		n.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
		n.set_instance_shader_parameter("kivir", 0.35 * son)
		n.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		n.set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.6, 0.0, 1.0)))
	var kk := O.kor(20 if O.kamera_uzak(at) < 15.0 else 8, 0.25, -fw + Vector3.UP * 0.3, 35.0, 5.0, 14.0, true, true)
	(kk.process_material as ParticleProcessMaterial).direction = fw + Vector3.UP * 0.3
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = at
	kk.get_tree().create_timer(1.0).timeout.connect(kk.queue_free)


## Bedeni saran alev: ayaktan göğse sarmal tırmanır, savrulana dek sarar, sonra söner (hedefe bağlı)
static func _sarma(v: Dictionary, e: Node3D, tut: float) -> void:
	var hgt := float(e.get("height")) if e.get("height") != null else 1.8
	var rad := maxf(0.45, float(e.get("radius")) if e.get("radius") != null else 0.5)
	var n := O.mi(v, "sarma", _boya("sarma"), {"dalga": 0.04, "salinim": 0.08, "akis": 3.0})
	e.add_child(n)
	n.position = Vector3.ZERO
	var sure := tut + 0.6
	O.surec(n, sure, func(x: float):
		var tir := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		var son := clampf((x - tut) / 0.6, 0.0, 1.0)
		n.scale = Vector3(rad * 1.3, hgt * 0.95 * maxf(0.05, tir), rad * 1.3)
		n.rotation.y += 0.05
		n.set_instance_shader_parameter("isi", 1.0 - 0.5 * son)
		n.set_instance_shader_parameter("sonum", son))
