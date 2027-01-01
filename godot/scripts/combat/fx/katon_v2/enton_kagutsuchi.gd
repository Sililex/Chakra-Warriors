extends RefCounted
## Enton: Kagutsuchi v2 (Katon rehberi kart 10): yoğrularak kılıç ve mızrak biçimi alan kara alev (palet B).
## Oynanış eskisiyle birebir (path_jutsu.p_enton_kagutsuchi → jutsu.j_enton_kagutsuchi): Mangekyō kanaması 2 sn; hedef 45 m;
## isabet 0.45 (savurma 10, kaldırma 2, ağır, duraksama 0.05), yanma tiki 0.08. Sahada sahibinin Amaterasu alevleri varsa (45 m, en çok 6)
## her biri söner ve üç mızrağa dönüşür (0.25 / 0.37 / 0.49 sn bekler, hedefin şimdiki yerine gider, uçuş = mesafe / 55 (0.08-0.9 sn),
## uçta 1.5 m küre: Amaterasu tutuşur 6 sn). Yoksa 2.2 m önde 4 sn kara alev bariyeri: 3 m'deki düşman mermilerini yakar,
## her 0.3 sn'de 2.6 m küre isabet + tutuşma.
## Görsel: plan/blender/katon/v2/enton_kagutsuchi.py → data/fx_enton_kagutsuchi.bin. Omuz yanında ince yarıklı kara kütle (hazırlık);
## kütle tabandan uca sıkışıp düz kesici yüzlü, çentikli dumanlı sırtlı mızrağa döner; uç değince iki yana kanca açılır, dar yanık.

const ID := "enton_kagutsuchi"
const BOYA := {
	"kutle": [Vector3(0.004, 0.002, 0.007), Vector3(0.02, 0.01, 0.036), Vector3(0.15, 0.065, 0.25), Vector3(0.4, 0.24, 0.55), {"sik": Vector2(2, 2.6), "kontrast": 1.0, "yirt": 0.3, "damar": 0.7, "kontur": 0.05}],
	"keskin": [Vector3(0.003, 0.002, 0.005), Vector3(0.016, 0.009, 0.028), Vector3(0.2, 0.1, 0.32), Vector3(0.55, 0.38, 0.7), {"sik": Vector2(0.5, 7), "kontrast": 0.9, "yirt": 0.16, "kontur": 0.04}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const MOR := Color(0.51, 0.32, 0.62)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func _mat() -> ShaderMaterial:
	return _boya("kutle")


## Hazırlık (mühürden sonra, son 0.35 sn): omuz yanında toplanan kara kütle, ince mor yarıklar; salınımda çözülür
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.35), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		var k := O.mi(v, "kutle", _mat(), {"akis": 2.0, "dalga": 0.05, "salinim": 0.05})
		O.sahne().add_child(k)
		var omuz := func() -> Vector3:
			var c_l1: Node3D = __cw.get_ref()
			var f: Vector3 = c_l1.face_dir() if is_instance_valid(c_l1) else Vector3.FORWARD
			var sag := f.cross(Vector3.UP).normalized()
			return (c_l1.global_position if is_instance_valid(c_l1) else k.global_position) + Vector3.UP * 1.55 + sag * 0.45 + f * 0.15
		k.global_position = omuz.call()
		Sfx.play("genjutsu", c_l0.global_position, 0.8, 0.35)
		O.surec(k, 0.5, func(x: float):
			k.global_position = omuz.call()
			var u := clampf(x / 0.3, 0.0, 1.0)
			k.scale = Vector3.ONE * (0.2 + 0.8 * u * u * (3.0 - 2.0 * u)) * (1.0 + 0.05 * sin(x * 31.0))
			k.rotation.y += 2.0 / 60.0
			k.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.15, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj._mangekyo(c, 2.0)
	var v := O.yukle(ID)
	var J = Jutsu
	var tg = J._tg(c, t, 45.0)
	Sfx.play("genjutsu", c.global_position, 0.5)
	var inf = J._inf(c, ID, 0.45, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.05, "element": "katon"})
	var tick_inf = J._inf(c, ID, 0.08, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
	var own = Amaterasu.spots_of(c, c.global_position, 45.0)
	if not own.is_empty():
		var n = 0
		for s in own:
			if n >= 6:
				break
			n += 1
			var from: Vector3 = (s["pos"] as Vector3) + Vector3.UP * 1.0
			var foe = tg if tg else Combat.nearest_enemy(c, 40.0)
			Amaterasu.extinguish(s)
			for k in 3:
				var tgt = foe
				if k > 0:
					var near = Combat.nearest_enemy(c, 40.0)
					tgt = near if near else foe
				var aim: Vector3 = (tgt.global_position + Vector3.UP * float(tgt.height) * 0.5) if tgt and is_instance_valid(tgt) else from + c.face_dir() * 10.0
				_mizrak(c, v, from + Vector3(randf_range(-0.6, 0.6), randf_range(0.0, 0.8), randf_range(-0.6, 0.6)), aim, 0.25 + k * 0.12, inf, tick_inf, tgt)
		if c is Player:
			Hud.msg("Kagutsuchi: kara alevler şekil aldı", Color(0.75, 0.5, 0.9), 1.2)
		return
	# sahada alev yok: önde dikenli kara alev bariyeri (kanon: değeni deler ve yakar)
	var d: Vector3 = J._aim_flat(c, t)
	var center: Vector3 = J._ground(c.global_position + d * 2.2)
	var root := Node3D.new()
	O.sahne().add_child(root)
	root.global_position = center
	root.look_at(center + d, Vector3.UP)   # -Z dışa (bariyerin önü)
	var parcalar: Array = []
	if not v.is_empty():
		_bariyer(v, root, parcalar)
	var DUR = 4.0
	J._ticks(int(DUR / 0.1), 0.1, func(i):
		var c_l0: Node3D = __cw.get_ref()
		if not is_instance_valid(root):
			return
		for nn in J.get_tree().current_scene.get_children():
			if nn is Projectile and not nn.dead and nn.shooter != c_l0 and Combat.hostile(c_l0, nn.shooter) and nn.global_position.distance_to(center + Vector3.UP * 1.2) < 3.0:
				_kara_kor(nn.global_position, 10, 4.0, 0.6)
				nn.block()
		if i % 3 == 0:
			for h in Combat.hit_sphere(c_l0, center + Vector3.UP * 1.0 + d * 0.8, 2.6, inf):
				Amaterasu.ignite(c_l0, h, h.global_position, 6.0, tick_inf), func():
		if is_instance_valid(root):
			O.surec(root, 0.35, func(x: float):
				root.scale = Vector3(1.0, maxf(0.05, 1.0 - x / 0.35 * 0.95), 1.0)
				for m in parcalar:
					if is_instance_valid(m):
						m.set_instance_shader_parameter("sonum", x / 0.35)))


## Bariyer: yay biçimli kara alev tabanı + iki sıra diken (eski 16 diken: k × 0.02 sn arayla, 0.18 sn'de 1.6-2.6 m'ye uzar)
static func _bariyer(v: Dictionary, root: Node3D, parcalar: Array) -> void:
	var B := _mat()
	var tb := O.mi(v, "taban", B, {"akis": 1.8, "dalga": 0.06, "salinim": 0.12})
	root.add_child(tb)
	tb.scale = Vector3(1.0, 0.05, 1.0)
	tb.create_tween().tween_property(tb, "scale", Vector3(1.0, 1.2, 1.0), 0.2).set_trans(Tween.TRANS_BACK)
	parcalar.append(tb)
	var uzak := O.kamera_uzak(root.global_position)
	for k in 16:
		if uzak > 40.0 and k % 2 == 1:
			continue
		var sp := O.mi(v, "diken", _boya("keskin"), {"akis": 2.5, "dalga": 0.02, "salinim": 0.04})
		root.add_child(sp)
		var a = lerpf(-1.1, 1.1, (k % 8) / 7.0)
		var row = k / 8
		var dirl := Vector3(sin(a) * 0.9, 0.35 + row * 0.45 + randf_range(-0.1, 0.1), -1.0).normalized()
		sp.position = Vector3(sin(a) * 1.4, 0.6 + row * 0.9, -cos(a) * 0.3)
		var bz := Basis.looking_at(dirl, Vector3.UP)
		var L := randf_range(1.6, 2.6)
		sp.basis = bz * Basis.from_scale(Vector3.ONE * 0.05)
		var tw := sp.create_tween()
		tw.tween_interval(k * 0.02)
		tw.tween_property(sp, "basis", bz * Basis.from_scale(Vector3(1.0, 1.0, L)), 0.18).set_trans(Tween.TRANS_BACK)
		parcalar.append(sp)
	var l := O.isik(root, 1.2, 4.0, MOR)
	if l:
		l.position = Vector3(0, 1.2, -0.6)
	if uzak < 30.0:
		var kr := _kara_kor(root.global_position + Vector3.UP * 1.2, 12, 1.5, 0.9, false)
		kr.reparent(root)


## Kara alev mızrağı: kütleden tabandan uca sıkışarak biçimlenir, kısa bekler, hedefin ŞİMDİKİ yerine fırlar (yön anlık hızdan);
## uç değince iki yana kanca açılır, Amaterasu tutuşur, dar yanık
static func _mizrak(c: Node3D, v: Dictionary, from: Vector3, aim: Vector3, delay: float, inf: Dictionary, tick_inf: Dictionary, tgt: Node3D = null) -> void:
	var __tgtw = O.zb(tgt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var sp := Node3D.new()
	var __spw = O.zb(sp)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(sp)
	sp.global_position = from
	if from.distance_to(aim) > 0.1:
		sp.look_at(aim, Vector3.UP if absf((aim - from).normalized().y) < 0.95 else Vector3.RIGHT)
	var gv: MeshInstance3D = null
	var km: MeshInstance3D = null
	var __kmw = O.zb(km)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not v.is_empty():
		gv = O.mi(v, "mizrak", _boya("keskin"), {"akis": 3.0, "dalga": 0.015, "salinim": 0.03})
		sp.add_child(gv)
		gv.scale = Vector3(1.8, 1.8, 0.05)
		km = O.mi(v, "kutle", _mat(), {"akis": 2.0, "dalga": 0.05})
		__kmw = O.zb(km)
		sp.add_child(km)
		km.position = Vector3(0, 0, 1.2)
	sp.scale = Vector3.ONE * 0.05
	var off = Vector3(randf_range(-0.4, 0.4), randf_range(-0.3, 0.3), randf_range(-0.4, 0.4))
	var st = {"end": aim + off, "son": from}
	var live_end = func() -> Vector3:   # fırlarken hedefin ŞİMDİKİ yerine gider
		var tgt_l0: Node3D = __tgtw.get_ref()
		if tgt_l0 != null and is_instance_valid(tgt_l0) and not tgt_l0.is_dead():
			st["end"] = tgt_l0.global_position + Vector3.UP * float(tgt_l0.get("height") if tgt_l0.get("height") != null else 1.8) * 0.5 + off * 0.5
		return st["end"]
	var tw = sp.create_tween()
	# biçimlenme (eski 0.2 sn büyüme): kütle küçülürken mızrak tabandan uca sıkışıp uzar
	tw.tween_method(func(x: float) -> void:
		var km_l1: MeshInstance3D = __kmw.get_ref()
		var sp_l1 = __spw.get_ref()
		if not is_instance_valid(sp_l1):
			return
		sp_l1.scale = Vector3.ONE * lerpf(0.05, 1.0, minf(1.0, x * 1.15))
		if gv:
			var u := x * x * (3.0 - 2.0 * x)
			gv.scale = Vector3(lerpf(1.8, 1.0, u), lerpf(1.8, 1.0, u), lerpf(0.05, 1.0, u))
			gv.position.z = lerpf(1.2, 0.0, u)
		if km_l1:
			km_l1.scale = Vector3.ONE * maxf(0.01, 1.0 - x)
			km_l1.set_instance_shader_parameter("sonum", x), 0.0, 1.0, 0.2)
	tw.tween_callback(func():
		var km_l2: MeshInstance3D = __kmw.get_ref()
		if is_instance_valid(km_l2):
			km_l2.queue_free())
	tw.tween_interval(delay)
	tw.tween_callback(func(): Sfx.play("whoosh", sp.global_position, 1.4, 0.5))
	tw.tween_method(func(u: float) -> void:
		var sp_l4 = __spw.get_ref()
		if not is_instance_valid(sp_l4):
			return
		var e: Vector3 = live_end.call()
		var yeni := from.lerp(e, u)
		var hiz: Vector3 = yeni - (st["son"] as Vector3)
		st["son"] = yeni
		sp_l4.global_position = yeni
		if hiz.length() > 0.02:
			sp_l4.look_at(yeni + hiz, Vector3.UP if absf(hiz.normalized().y) < 0.95 else Vector3.RIGHT)
		if gv:
			gv.set_instance_shader_parameter("salinim", 0.03 + 0.08 * u), 0.0, 1.0, clampf(from.distance_to(aim) / 55.0, 0.08, 0.9))
	tw.tween_callback(func():
		var c_l5: Node3D = __cw.get_ref()
		var sp_l5 = __spw.get_ref()
		var end: Vector3 = st["end"]
		if is_instance_valid(c_l5):
			for h in Combat.hit_sphere(c_l5, end, 1.5, inf):
				Amaterasu.ignite(c_l5, h, h.global_position, 6.0, tick_inf)
		_temas(v, end, -sp_l5.global_basis.z if is_instance_valid(sp_l5) else Vector3.FORWARD))
	tw.tween_property(sp, "scale", Vector3.ONE * 0.01, 0.25)
	tw.tween_callback(sp.queue_free)


## Temas: uçta iki yana açılan kanca + kara köz + (yere yakınsa) mızrak yönünde dar yanık
static func _temas(v: Dictionary, at: Vector3, ileri: Vector3) -> void:
	_kara_kor(at, 10, 4.0, 0.8)
	Sfx.play("hit_blade", at, 1.3, 0.5)
	if v.is_empty():
		return
	var k := O.mi(v, "kanca", _boya("keskin"), {"akis": 2.0, "dalga": 0.02, "salinim": 0.05})
	O.sahne().add_child(k)
	k.global_position = at
	k.look_at(at + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	O.surec(k, 0.5, func(x: float):
		var a := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		k.scale = Vector3(0.1 + 0.9 * a, 1.0, 0.6 + 0.4 * a)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.28, 0.0, 1.0)))
	var g := Game.jutsu_floor_at(at)
	if at.y - g.y < 1.4 and not WaterWaves.ground_on_water(g, 0.5, "fire"):
		var f := ileri * Vector3(1, 0, 1)
		f = f.normalized() if f.length() > 0.1 else Vector3.FORWARD
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(0.9, 2.0, 2.6)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.look_at(dc.global_position + f, Vector3.UP)
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(6.0, 8.0))
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)


## Kara köz (siyah-mor), sahneye eklenir; tek patlama ya da sürekli
static func _kara_kor(at: Vector3, n: int, hiz: float, omur: float, tek := true) -> GPUParticles3D:
	var k := O.kor(n, 0.3, Vector3.UP, 80.0, hiz * 0.4, hiz, tek)
	var pm := k.process_material as ParticleProcessMaterial
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	gr.colors = PackedColorArray([Color("83529D"), Color("2B1A3E"), Color("0B0911")])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	k.lifetime = omur
	O.sahne().add_child(k)
	k.global_position = at
	if tek:
		k.get_tree().create_timer(omur + 0.3).timeout.connect(k.queue_free)
	return k
