extends RefCounted
## Katon: Bakufū Ranbu v2 (Katon rehberi kart 14): yatay eksen çevresinde burulan, geniş ağızlı ateş burgusu.
## Oynanış eskisiyle birebir (katon_fx_c.katon_bakufu_ranbu → katon_g4.ranbu): meşguliyet 1.35, sarsıntı; 0.25 sn'de ağızdan beslenir:
## açılma 1.0 sn (ağız önünden 6 m öne ve R·0.85+0.6 yükseğe, ölçek 0.14→1), savrulma 0.6 sn (hedefin o anki yerine 8..34 m, yoksa 26 m;
## koridor isabeti: yere izdüşen merkezde R·0.78·ölçek küre, herkes bir kez, hasar 1.6, savurma 12, ağır, yanma 3), çökme 0.3 sn.
## Bitişte 7 m küre (aynı vuruş listesi) + 3 sn boyunca her 0.75 sn'de 4.5 m yanma (0.12). Oynanış adımı eskisi gibi 1/30 sn.
## Görsel: plan/blender/katon/v2/katon_bakufu_ranbu.py → data/fx_katon_bakufu_ranbu.bin. İki geniş alev bandı arasında açık spiral kanal,
## önde sarım çapı büyür (üstten bakışta ileri yön okunur, dik hortum değil); eksende sıcak çekirdek ağızdan beslenir. Hazırlıkta ağız
## önünde ince hava çizgileri dönmeye başlar. Temasta dış sargı yere yana açılır, iç sargı ileri kıvrılıp söner, toz dönüşü izler.

const ID := "katon_bakufu_ranbu"
const BOYA := {
	"bant": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 3.2), "kontrast": 1.9, "yirt": 0.5, "delik": 0.14, "kontur": 0.13}],
	"ic": [Vector3(0.22, 0.012, 0.03), Vector3(1.55, 0.2, 0.02), Vector3(2.8, 1.1, 0.05), Vector3(5.2, 4, 1.2), {"sik": Vector2(1.0, 6.0), "kontrast": 1.9, "yirt": 0.6, "delik": 0.26, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const HAVA := ["FFFFFF", "FFF7E6", "F2E8D5", "E0D2BA", "C9B89C", "A8977C"]


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func _sars(pj, at: Vector3, s: float) -> void:   # eski _bkr_shake birebir (oyuncuya uzaklıkla azalır)
	var pl = Game.player
	var f = 1.0
	if pl != null and is_instance_valid(pl):
		f = clampf(1.0 - at.distance_to(pl.global_position) / 70.0, 0.12, 1.0)
	pj.shake(s * f)


## Hazırlık (salınımdan önceki son 0.4 sn): ağız önünde ince hava çizgileri dönmeye başlar
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var cw = O.zb(c)
	pj.after(maxf(0.0, rt - 0.4), func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		var h := O.mi(v, "hava", O.alev(HAVA, 1.0), {"akis": 6.0, "salinim": 0.02, "dalga": 0.01})
		O.sahne().add_child(h)
		Sfx.play("wind", c1.global_position, 0.8, 0.5)
		var don := [0.0]
		O.surec(h, 0.75, func(x: float):
			var c2 = cw.get_ref()
			if not is_instance_valid(c2):
				return
			var f: Vector3 = c2.face_dir()
			h.global_position = KA.agiz(pj, c2) + f * 0.25
			h.look_at(h.global_position + f, Vector3.UP)
			don[0] += lerpf(4.0, 16.0, clampf(x / 0.4, 0.0, 1.0)) / 60.0
			h.rotate_object_local(Vector3.FORWARD, don[0])
			var u := clampf(x / 0.25, 0.0, 1.0)
			h.scale = Vector3(0.6 + 0.6 * u, 0.6 + 0.6 * u, 0.4 + 0.6 * u)
			h.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var FC = LazyFx.g("KatonFXC")
	var GROW: float = FC.BKR_GROW
	var FLY: float = FC.BKR_FLY
	var FALL: float = FC.BKR_FALL
	var RR: float = FC.BKR_R
	pj.busy(c, 1.35)
	var d = pj.fwd(c, t)
	_sars(pj, c.global_position, 0.25)
	Sfx.play("fire", c.global_position, 0.5)
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen düğümü (atan, hedef, kök) doğrudan yakalamasın
	var tw_ = O.zb(t)
	pj.after(0.25, func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		var mo = KA.agiz(pj, c1)
		var g0 = pj.gp(c1.global_position)
		var root := Node3D.new()
		O.sahne().add_child(root)
		root.global_position = mo + d * 1.4
		# --- hedef noktası: savrulma başında hedefin o anki yeri (8..34 m), yoksa 26 m ileri
		var stt = {"P": c1.global_position + d * 26.0, "hit": [], "rot": 0.0, "scorch": 0.0, "gp": mo + d * 1.4}
		var c_rise = g0 + Vector3.UP * (RR * 0.85 + 0.6) + d * 6.0
		var tot = GROW + FLY + FALL
		var info = pj.inf(c1, ID, 1.6, {"knock": 12.0, "kind": "heavy", "element": "katon", "burn": 3.0})
		var gor := _burgu(pj, c1, v, root, d, stt, mo, c_rise, GROW, FLY, FALL) if not v.is_empty() else {}
		var rw = O.zb(root)
		var fin = func():
			var rt_ = rw.get_ref()
			var c2 = cw.get_ref()
			if is_instance_valid(rt_):
				rt_.queue_free()
			_carp(pj, c2, v, d, stt["P"], info, stt["hit"])
		# oynanış adımı (eski 1/30 sn döngüsü birebir; görsel kendi karesinde ayrı)
		var tick = func(fi: int, k: float):
			var rt_ = rw.get_ref()
			var c2 = cw.get_ref()
			var t2 = tw_.get_ref()
			if c2 == null:
				return
			if not is_instance_valid(rt_):
				return
			var tm = k * tot
			var cpos: Vector3
			if tm < GROW:
				var q = tm / GROW
				cpos = (mo + d * 1.4).lerp(c_rise, smoothstep(0.0, 1.0, q))
				if fi % 9 == 0:
					_sars(pj, stt["gp"], 0.18)
			elif tm < GROW + FLY:
				if not stt.has("c1"):
					stt["c1"] = stt["gp"]
					var P = c2.global_position + d * 26.0
					if pj.live(t2) and t2 != c2:
						var tv = t2.global_position - c2.global_position
						tv.y = 0.0
						P = c2.global_position + d * clampf(tv.dot(d), 8.0, 34.0)
					stt["P"] = pj.gp(P)
					Sfx.play("whoosh", stt["gp"], 0.8)
				var q2 = (tm - GROW) / FLY
				var e2 = q2 * q2 * (3.0 - 2.0 * q2)
				var P2: Vector3 = stt["P"]
				var c_end = P2 + Vector3.UP * (RR * 0.55) - d * 2.0
				cpos = (stt["c1"] as Vector3).lerp(c_end, e2)
				var s = lerpf(1.0, 1.15, q2)
				# hasar: sarmalın altındaki koridor (görünen çapla aynı), herkes bir kez
				var gc = pj.gp(cpos) + Vector3.UP * 1.5
				var got = Combat.hit_sphere(c2, gc, RR * 0.78 * s, info, stt["hit"])
				for h in got:
					(stt["hit"] as Array).append(h)
			else:
				var q3 = (tm - GROW - FLY) / FALL
				var P3: Vector3 = stt["P"]
				cpos = (stt["gp"] as Vector3).lerp(P3 + Vector3.UP * 1.5, minf(1.0, q3 * 1.4))
			stt["gp"] = cpos
			if gor.is_empty():
				rt_.global_position = cpos
		pj.every(tot, 1.0 / 30.0, tick, fin)
		pj.free_after(tot + 1.5, root))


## Burgu görseli: her karede (60+) eski yörünge formülleriyle; ölçek, burulma, besleme akışı, köz, toz
static func _burgu(pj, c: Node3D, v: Dictionary, root: Node3D, d: Vector3, stt: Dictionary, mo: Vector3, c_rise: Vector3, GROW: float, FLY: float, FALL: float) -> Dictionary:
	var F := _boya("bant")
	var uzak := O.kamera_uzak(root.global_position)
	var don := Node3D.new()
	root.add_child(don)
	var bg := O.mi(v, "burgu", F, {"akis": 5.5, "salinim": 0.35, "dalga": 0.2})
	don.add_child(bg)
	var ic := O.mi(v, "ic", _boya("ic"), {"akis": 7.0, "salinim": 0.12, "dalga": 0.08, "ton_kay": 0.1})
	don.add_child(ic)
	var bes := O.mi(v, "ic", _boya("ic"), {"akis": 8.0, "salinim": 0.08, "dalga": 0.05})   # ağızdan besleme akışı
	O.sahne().add_child(bes)
	var l := O.isik(root, 3.0, 30.0)
	var kr: GPUParticles3D = null
	if uzak < 50.0:
		kr = O.kor(40 if uzak < 20.0 else 15, 3.0, Vector3(0, 0.3, 1), 60.0, 2.0, 8.0)
		kr.local_coords = false
		root.add_child(kr)
		kr.position = Vector3(0, 0, 2.0)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("fire")
	a.unit_size = 14.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.pitch_scale = 0.7
	a.autoplay = true
	root.add_child(a)
	var tot := GROW + FLY + FALL
	var st := {"t": 0.0, "rot": 0.0, "toz": 0.0, "pos": mo + d * 1.4, "s": 0.14}
	var yon := Basis.looking_at(d, Vector3.UP)
	var besw = O.zb(bes)   # besleme akışı açılma bitince silinir; atan ölebilir: doğrudan yakalanmaz
	var cw = O.zb(c)
	var tw := root.create_tween()
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(x: float):
		var root_can = VFX.canli(root_kutu)
		var bs = besw.get_ref()
		var cc = cw.get_ref()
		if not is_instance_valid(root_can):
			return
		var dt := maxf(0.0, x - float(st["t"]))
		st["t"] = x
		var s := 1.0
		var cpos: Vector3 = st["pos"]
		var bz := yon
		if x < GROW:
			var q := x / GROW
			s = lerpf(0.14, 1.0, 1.0 - pow(1.0 - q, 2.2))
			cpos = (mo + d * 1.4).lerp(c_rise, smoothstep(0.0, 1.0, q))
			st["rot"] = float(st["rot"]) + dt * lerpf(9.0, 4.0, q)
			if l:
				l.light_energy = lerpf(3.0, 9.0, q)
		elif x < GROW + FLY:
			var q2 := (x - GROW) / FLY
			var e2 := q2 * q2 * (3.0 - 2.0 * q2)
			var c1: Vector3 = stt.get("c1", st["pos"])
			var P2: Vector3 = stt["P"]
			cpos = c1.lerp(P2 + Vector3.UP * (LazyFx.g("KatonFXC").BKR_R * 0.55) - d * 2.0, e2)
			s = lerpf(1.0, 1.15, q2)
			st["rot"] = float(st["rot"]) + dt * 6.5
			if l:
				l.light_energy = 10.0
		else:
			var q3 := clampf((x - GROW - FLY) / FALL, 0.0, 1.0)
			var P3: Vector3 = stt["P"]
			# eski çökme: her 1/30 sn adımında min(1, q3·1.4) kadar yaklaşır → kare süresine çevrildi
			var f30 := minf(1.0, q3 * 1.4)
			cpos = (st["pos"] as Vector3).lerp(P3 + Vector3.UP * 1.5, clampf(1.0 - pow(1.0 - f30, dt * 30.0), 0.0, 1.0))
			s = lerpf(1.15, 0.2, q3 * q3)
			st["rot"] = float(st["rot"]) + dt * lerpf(10.0, 22.0, q3)
			bz = Basis.looking_at(d.lerp(Vector3.DOWN, q3 * 0.75).normalized(), d if q3 > 0.5 else Vector3.UP)
		st["pos"] = cpos
		st["s"] = s
		root_can.global_position = cpos
		root_can.global_basis = bz
		don.rotation.z = -float(st["rot"])
		don.scale = Vector3.ONE * s
		# besleme akışı: ağızdan burgunun arka ucuna; açılma bitince kopar ve söner
		if is_instance_valid(bs):
			var arka: Vector3 = root_can.global_position + root_can.global_basis.z * 6.0 * s
			var agz: Vector3 = KA.agiz(pj, cc) if pj.live(cc) else arka
			var L := agz.distance_to(arka)
			if L > 0.3:
				# "ic" modeli 9 m (yerel z +6 arka .. -3 ön): arka ucu ağızda, ön ucu burgunun arkasında
				var fw := (arka - agz) / L
				bs.global_position = agz + fw * 6.0 * L / 9.0
				bs.look_at(bs.global_position + fw, Vector3.UP if absf(fw.y) < 0.95 else Vector3.RIGHT)
				bs.scale = Vector3(0.35 + 0.35 * s, 0.35 + 0.35 * s, L / 9.0)
			bs.set_instance_shader_parameter("sonum", clampf((x - GROW + 0.05) / 0.25, 0.0, 1.0))
			if x > GROW + 0.25:
				bs.queue_free()
		bg.set_instance_shader_parameter("isi", 1.0 - 0.3 * clampf((x - GROW - FLY) / FALL, 0.0, 1.0))
		# toz dönüşü izler: burgu yere yakınken altında yana savrulan toz (dönüş yönünde)
		st["toz"] = float(st["toz"]) + dt
		if float(st["toz"]) > 0.1 and x > GROW * 0.6 and uzak < 60.0:
			st["toz"] = 0.0
			var yer := Game.jutsu_floor_at(cpos)
			if cpos.y - yer.y < 7.8 * s + 1.0:
				var yan := d.cross(Vector3.UP).normalized()
				var toz := O.kor(6, 1.5 * s, yan + Vector3.UP * 0.4, 35.0, 3.0, 8.0, true, false)
				var pm := toz.process_material as ParticleProcessMaterial
				var gr := Gradient.new()
				gr.colors = PackedColorArray([Color(0.55, 0.45, 0.33), Color(0.4, 0.33, 0.25)])
				var gt := GradientTexture1D.new()
				gt.gradient = gr
				pm.color_ramp = gt
				pm.gravity = Vector3(0, -4.0, 0)
				O.sahne().add_child(toz)
				toz.global_position = yer + Vector3.UP * 0.2
				toz.get_tree().create_timer(0.9).timeout.connect(toz.queue_free)
				O.YI.ekle(yer, 3.0 * s, O.YI.RUZGAR, 0.6, yan, 1.0)
				var wl := WaterWaves.surface_at(yer, 4.0)
				if not is_nan(wl):
					WaterWaves.react(Vector3(yer.x, wl, yer.z), 3.0 * s, "fire"), 0.0, tot, tot)
	tw.tween_callback(func():
		var bs = besw.get_ref()
		if is_instance_valid(bs):
			bs.queue_free())
	return {"bg": bg}


## Temas (eski _ranbu_carp oynanışı birebir): dış sargı yere yana açılır, iç sargı ileri kıvrılıp söner, toz, kendi sarmal yanığı
static func _carp(pj, c: Node3D, v: Dictionary, d: Vector3, P: Vector3, info: Dictionary, hit: Array) -> void:
	var g = pj.gp(P)
	if not v.is_empty():
		_acilim(v, g, d)
	_sars(pj, g, 1.3)
	Sfx.play("boom", g, 1.4)
	Sfx.play("wind", g, 0.6, 0.8)
	Dangle.blast(g, 60.0, 10.0)
	# --- oynanış (_bkr_impact'ten birebir)
	if pj.live(c):
		var got = Combat.hit_sphere(c, g + Vector3.UP * 1.5, 7.0, info, hit)
		for h in got:
			hit.append(h)
	var binf = pj.inf(c, ID, 0.12, {"kind": "light", "element": "katon", "burn": 1.5}) if is_instance_valid(c) else info
	var cw = O.zb(c)
	pj.every(3.0, 0.75, func(_i, _k):
		var cc = cw.get_ref()
		if pj.live(cc):
			Combat.hit_sphere(cc, g + Vector3.UP * 1.2, 4.5, binf))


static func _acilim(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var F := _boya("bant")
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	kok.look_at(g + d, Vector3.UP)
	var su := WaterWaves.ground_on_water(g, 6.0, "fire")
	# dış sargı: yere yana açılan iki spiral kol; 3 sn alçak yanar (yanma süresi kadar), sonra kesik kenarla söner
	var ac := O.mi(v, "acilim", F, {"akis": 3.0, "salinim": 0.25, "dalga": 0.1})
	kok.add_child(ac)
	ac.scale = Vector3.ONE * 0.3
	# iç sargı: ileri kıvrılıp söner
	var ic := O.mi(v, "ic", _boya("ic"), {"akis": 7.0, "salinim": 0.2, "dalga": 0.08, "ton_kay": 0.3})
	kok.add_child(ic)
	ic.position = Vector3(0, 2.0, 0)
	var don := [0.0]
	var ic_kutu := [ic]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 3.4, func(x: float):
		var ic_can = VFX.canli(ic_kutu)
		var a := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		ac.scale = Vector3(0.3 + 0.75 * a, (0.3 + 0.7 * a) * (1.0 - 0.55 * clampf((x - 0.4) / 0.6, 0.0, 1.0)), 0.3 + 0.75 * a)
		don[0] += lerpf(6.0, 0.4, clampf(x / 0.8, 0.0, 1.0)) / 60.0
		ac.rotation.y = -don[0]
		ac.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.3) / 1.2, 0.0, 1.0))
		ac.set_instance_shader_parameter("sonum", 1.0 if su and x > 0.4 else clampf((x - 2.8) / 0.6, 0.0, 1.0))
		if is_instance_valid(ic_can):
			var u := clampf(x / 0.5, 0.0, 1.0)
			ic_can.rotation.x = -1.2 * u
			ic_can.scale = Vector3(1.0, 1.0, 0.4 + 0.6 * (1.0 - u))
			ic_can.set_instance_shader_parameter("kivir", 1.2 * u)
			ic_can.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.4, 0.0, 1.0)))
	var l := O.isik(kok, 11.0, 40.0)
	if l:
		l.position = Vector3.UP * 3.0
		O.surec(l, 3.0, func(x: float): l.light_energy = 11.0 * exp(-x * 2.2) + 1.5 * (1.0 - x / 3.0))
	if uzak < 60.0:
		var kr := O.kor(60 if uzak < 25.0 else 20, 2.5, Vector3.UP, 80.0, 6.0, 20.0, true)
		(kr.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
		O.sahne().add_child(kr)
		kr.global_position = g + Vector3.UP
		kr.get_tree().create_timer(2.0).timeout.connect(kr.queue_free)
		# toz: aynı dönüşle dışa savrulur
		for i in 6:
			var a := i / 6.0 * TAU
			var r := Vector3(cos(a), 0, sin(a))
			var tz := O.kor(6, 1.0, (r + r.cross(Vector3.UP) * 0.8 + Vector3.UP * 0.3).normalized(), 25.0, 5.0, 12.0, true, false)
			var pm := tz.process_material as ParticleProcessMaterial
			var gr := Gradient.new()
			gr.colors = PackedColorArray([Color(0.55, 0.45, 0.33), Color(0.4, 0.33, 0.25)])
			var gt := GradientTexture1D.new()
			gt.gradient = gr
			pm.color_ramp = gt
			pm.gravity = Vector3(0, -4.0, 0)
			O.sahne().add_child(tz)
			tz.global_position = g + r * 3.0 + Vector3.UP * 0.3
			tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
	if su:
		WaterWaves.react(g, 8.0, "fire")
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(21.0, 4.0, 21.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.8
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(14.0, 17.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.5)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(g, 10.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.4)
	O.YI.ekle(g, 7.0, O.YI.YANIK, 16.0)
