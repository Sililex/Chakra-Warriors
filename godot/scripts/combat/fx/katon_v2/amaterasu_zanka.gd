extends RefCounted
## Amaterasu: Zanka v2 (Katon rehberi kart 34, palet B, kaynak refs/fx/amaterasu_zanka): dev avuçtaki kara ana küreden dökülen bekleyen tuzaklar.
## Oynanış eskisiyle birebir (katon_fx_c.amaterasu_zanka, MsArts): Susanoo yoksa olmaz; menzil 30 + Susanoo boyu; meşguliyet 1.2; "cast" 1.0;
## Susanoo silahları 1.6 sn gizli, avuç yukarı pozu 1.4 sn; ana küre 1.3 sn avuçta (el + S*0.35 yukarı); 5 küçük küre 0.45 + k*0.14 sn'de
## (ilki hedef noktasına, diğerleri 3.2 m çevreye) 0.45 sn'de 3 m yay çizerek iner; 8 sn bekler, 0.15 sn'de bir 1.7 m içinde düşman arar;
## tetiklenince 3 m'de 0.3 çarpan (itme 6, kaldırma 2) + değene Amaterasu (6 sn, 0.06 çarpan).
## Görsel: plan/blender/katon/v2/amaterasu_zanka.py → data/fx_amaterasu_zanka.bin. Ana küre loblu kara öbek + ters kancalar; küçük küreler damla gibi
## kopup yere yerleşir, beklerken ince mor kenar soluk alır (AKTİF); tetiklenen sivri kara taç açar ve yerde kara kök kalır (TÜKETİLMİŞ).

const ID := "amaterasu_zanka"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const PAL := ["83529D", "5A3878", "2B1A3E", "1A1026", "0B0911", "0B0911"]

static var _tm: ShaderMaterial = null


## Tuzak malzemesi: ortak bantlı alev + aktifken soluk alan ince mor kenar (yalnız kenar şeridi; saydamlık yok)
static func _tuzak_mat() -> ShaderMaterial:
	if _tm == null:
		var code: String = O.ALEV_SH
		code = code.replace("instance uniform float evre = 0.0;", "instance uniform float evre = 0.0;\ninstance uniform float aktif = 1.0;\nuniform vec3 kenar : source_color = vec3(0.514, 0.322, 0.616);")
		code = code.replace("ALBEDO = col * mix(1.0, parlak, smoothstep(0.58 - w, 0.58 + w, ton));",
			"float fr = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));\n\tfloat nf = 0.5 + 0.5 * sin(TIME * 2.6 + evre);\n\tif (aktif > 0.5 && fr > 0.86 - 0.1 * nf) { col = kenar * (0.8 + 0.5 * nf); }\n\tALBEDO = col;")
		var sh := Shader.new()
		sh.code = Game.sh(code)
		_tm = ShaderMaterial.new()
		_tm.shader = sh
		for k in 6:
			_tm.set_shader_parameter("c%d" % k, Color(PAL[k]))
	return _tm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var sn = Susanoo.of(c, "amaterasu_zanka")
	if sn == null:
		return
	var H = sn.h()
	var S = H / 1.8
	var tg = Jutsu._tg(c, t, 30.0 + H)
	var aim = MsArts._aim_fn(c, tg, 12.0 + H * 0.4)
	var d = MsArts._turn(c, aim.call())
	pj.busy(c, 1.2)
	MsArts._anim(c, "cast", 1.0)
	sn.hide_weapons(1.6)
	var ad = (d + Vector3.UP * 0.25).normalized()
	sn.pose({"arms": Susanoo.arm(true, ad, ad, Vector3.UP), "spine": 6.0}, 1.4, true)
	Amaterasu.focus_flash(c)
	var M := O.alev(PAL, 1.0)
	var big := Node3D.new()
	var __bigw = O.zb(big)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	MsArts._scene().add_child(big)
	if not v.is_empty():
		var km := O.mi(v, "kure", M, {"dalga": 0.06, "salinim": 0.1, "akis": 2.2})
		km.scale = Vector3.ONE * S * 0.3
		big.add_child(km)
	big.scale = Vector3.ONE * 0.1
	big.create_tween().tween_property(big, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	sn.follow_fx(big, 1.3, func(): return sn.hand(true) + Vector3.UP * S * 0.35)
	MsArts._later(1.3, func():
		var big_l1 = __bigw.get_ref()
		if is_instance_valid(big_l1):
			if not v.is_empty():
				_tac(v, big_l1.global_position, S * 0.5, false)
			big_l1.queue_free())
	Sfx.play("fire", c.global_position, 0.5)
	var boom = MsArts._inf(c, "amaterasu_zanka", 0.3, {"knock": 6.0, "launch": 2.0, "kind": "heavy", "element": "katon", "hitstop": 0.05})
	var small = MsArts._inf(c, "amaterasu_zanka", 0.06, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
	for k in 5:
		MsArts._later(0.45 + k * 0.14, func():
			var big_l2 = __bigw.get_ref()
			var c_l2: Node3D = __cw.get_ref()
			if not (MsArts._alive(c_l2) and is_instance_valid(big_l2)):
				return
			var ctr: Vector3 = aim.call()
			var a = k * TAU / 4.0 + 0.4
			var spot = Jutsu._ground(ctr + (Vector3(sin(a), 0, cos(a)) * 3.2 if k > 0 else Vector3.ZERO)) + Vector3.UP * 0.9
			var from = big_l2.global_position
			var orb := Node3D.new()
			var dm: MeshInstance3D = null
			if not v.is_empty():
				dm = O.mi(v, "damla", _tuzak_mat(), {"dalga": 0.03, "salinim": 0.06, "akis": 1.8})
				dm.position = Vector3.DOWN * 0.45   # damlanın tabanı yere otursun (bekleme noktası yerden 0.9 m)
				orb.add_child(dm)
			MsArts._scene().add_child(orb)
			orb.global_position = from
			orb.scale = Vector3.ONE * 0.4
			var stt = {"live": true, "t": 0.0}
			var pop = func():
				var c_l3: Node3D = __cw.get_ref()
				if not stt["live"] or not is_instance_valid(orb):
					return
				stt["live"] = false
				var p = orb.global_position
				orb.queue_free()
				if not v.is_empty():
					_tac(v, Jutsu._ground(p), 1.2, true)
				Sfx.play("fire", p, 1.2, 0.7)
				if MsArts._alive(c_l3):
					for f in Combat.hit_sphere(c_l3, p, 3.0, boom):
						if MsArts._alive(f):
							Amaterasu.ignite(c_l3, f, f.global_position, 6.0, small)
			var tw = orb.create_tween()
			var orb_kutu := [orb]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tw.tween_method(func(x: float):
				var orb_can = VFX.canli(orb_kutu)
				if is_instance_valid(orb_can):
					orb_can.global_position = from.lerp(spot, x) + Vector3.UP * sin(x * PI) * 3.0
					# damla gibi kopar: önce uzar, inişte yayvanlaşıp oturur
					orb_can.scale = Vector3(0.4 + 0.6 * x, 0.4 + 0.9 * sin(x * PI) * 0.6 + 0.6 * x, 0.4 + 0.6 * x), 0.0, 1.0, 0.45)
			tw.tween_callback(func():
				if is_instance_valid(orb):
					orb.scale = Vector3.ONE
					Sfx.play("poof", spot, 0.55, 0.45))   # damla gibi tok ses
			# tuzak: 8 sn bekler, yaklaşana patlar
			var orb_kutu2 := [orb]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tw.tween_method(func(x: float):
				var orb_can = VFX.canli(orb_kutu2)
				var c_l6: Node3D = __cw.get_ref()
				if not stt["live"] or not is_instance_valid(orb_can):
					return
				orb_can.global_position = spot + Vector3.UP * sin(x * 40.0) * 0.12
				if x * 8.0 - stt["t"] >= 0.15 and is_instance_valid(c_l6):
					stt["t"] = x * 8.0
					if not MsArts._foes(c_l6, spot, 1.7).is_empty():
						pop.call(), 0.0, 1.0, 8.0)
			tw.tween_callback(func():
				if stt["live"] and is_instance_valid(orb):
					stt["live"] = false
					if dm:   # süresi dolan tuzak tetiklenmeden söner (kenar kapanır, erir)
						dm.set_instance_shader_parameter("aktif", 0.0)
						O.surec(orb, 0.4, func(x: float): dm.set_instance_shader_parameter("sonum", x / 0.4))
					else:
						orb.queue_free()))


## Sivri kara taç (tetik) — yerde ise tüketilmiş kara kök kalır (aktif tuzaktan ayrı okunur); ışık yok
static func _tac(v: Dictionary, p: Vector3, s: float, yerde: bool) -> void:
	var M := O.alev(PAL, 1.0)
	var tc := O.mi(v, "tac", M, {"dalga": 0.03, "salinim": 0.05, "akis": 2.5})
	O.sahne().add_child(tc)
	tc.global_position = p
	tc.rotation.y = randf() * TAU
	O.surec(tc, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 4.0)
		tc.scale = Vector3(s * (0.4 + 0.6 * u), s * maxf(0.05, u) * 1.4, s * (0.4 + 0.6 * u))
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.3, 0.0, 1.0)))
	if yerde:
		var kk := O.mi(v, "kok", M, {"dalga": 0.0, "salinim": 0.02, "akis": 0.6, "isi": 0.3})
		O.sahne().add_child(kk)
		kk.global_position = p + Vector3.UP * 0.02
		kk.rotation.y = randf() * TAU
		kk.scale = Vector3.ONE * 1.6
		O.surec(kk, 6.0, func(x: float):
			kk.set_instance_shader_parameter("sonum", clampf((x - 4.8) / 1.2, 0.0, 1.0)))
	Sfx.play("fire", p, 1.6, 0.4)   # tekil tıslama
