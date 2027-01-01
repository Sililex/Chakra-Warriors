extends RefCounted
## Raisuiryūdan v2 (Raiton rehberi kart 088, palet D): omurgasında yıldırım akan su ejderi.
## Oynanış eskisiyle birebir (raiton_fx_c.raisuiryudan): meşguliyet 1.0, hedef 34 m; çıkış = önde 2.5 m yer + 2 m; yön = nişan + 0.4 yukarı;
## hız 18 güdümlü mermi (2.0, itme 14, kaldırma 6, sersem 1.0; ömür 3.0, dönüş 2.0, yarıçap 1.6); çarpınca 7 m vuruş (0.6, itme 6, sersem 1.2),
## sarsıntı 0.8. (Büyük Suiton su şartı kanon kuralında, değişmedi.)
## Görsel: plan/blender/raiton/v2/raisuiryudan.py → data/fx_raisuiryudan.bin. Kapalı su gövdesi (kendi bantlı su malzemesi: koyu / ana / açık +
## kesik köpük sırtı; saydam değil), baş merminin kendisi, gövde halkaları başın yol geçmişinde (0.75 m aralık, 40 halka; mermi gidince
## çarpma noktasına boşalır, eskisi gibi). Akım enseden başlar ve gövdede kuyruğa doğru yayılır (beyaz damarlar kıvrımı izler).
## Temasta su iki yana perde olarak açılır; iletim kolları YALNIZ su yüzeyi varsa yüzeyden ilerler (kuru zeminde zincir yok).

const ID := "raisuiryudan"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const SU := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SRD := preload("res://scripts/combat/fx/suiton_v2/suiton_suiryuudan.gd")
const X := preload("res://scripts/combat/fx/stil5_fx.gd")
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")
const BOY := 19.0
const DAMAR := [Color("2A63D8"), Color("7FE0FF"), Color("F6FDFF")]

static var _su: ShaderMaterial = null


static func su_mat() -> ShaderMaterial:
	if _su == null:   # boyalı su yüzeyi; köpük sırtı modelin kendi beyaz çizgisinden
		_su = SU.su("D", 1.6, {"sik": Vector2(1.3, 3.6), "kontrast": 1.1, "yirt": 0.1, "delik": 0.0, "kontur": 0.10, "derin": 0.7})
	return _su


static func _mi(v: Dictionary, ad: String, prm := {}) -> MeshInstance3D:
	var m := O.mi(v, ad, su_mat(), prm)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 34.0)
	var start: Vector3 = pj.gp(c.global_position + c.face_dir() * 2.5) + Vector3.UP * 2.0
	if not v.is_empty():
		_sicrama(v, start - Vector3.UP * 1.8)
	var dir0: Vector3 = (pj.aim_at(c, tt if pj.live(tt) else null, start) + Vector3.UP * 0.4).normalized()
	var h := {"c": c, "p": null}   # tutucu: sonradan çalışan işlevler silinmiş düğümü doğrudan yakalamaz
	var bas := Node3D.new()
	var pr = pj.shot(c, start, dir0, 18.0, bas, pj.inf(c, ID, 2.0, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.0}), tt, false, 3.0, func(p, _h):
		h["p"] = p
		if not v.is_empty():
			if h.has("carp"):
				h["carp"].call(p)
			_carpma(v, p, h)
		var cx: Node3D = h["c"] if is_instance_valid(h["c"]) else null
		if cx != null:
			pj.hit(cx, p, 7.0, pj.inf(cx, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.2}))
		pj.shake(0.8))
	pr.homing_turn = 2.0
	pr.radius = 1.6
	if not v.is_empty():
		_ejder(pj, v, pr, start, dir0, h)
	Sfx.play("water", c.global_position, 0.9)


## Ejder: baş merminin kendisi, gövde tek parça ve başın gerçekten geçtiği yola bükülür (kaynaktan yükselen kavis dahil).
## Akım enseden başlar: sırt yelesinde kalın kırık şimşek, iki yanda gövdeye sarılan ince damarlar; kuyruğa doğru yayılır.
static func _ejder(pj, v: Dictionary, pr: Node3D, start: Vector3, dir0: Vector3, h: Dictionary) -> void:
	var sv := SU.yukle("suiton_suiryuudan")
	var bas: Node3D = SRD._bas(sv)
	pr.add_child(bas)
	var gm: ShaderMaterial = SRD._govde_mat(1.0)
	var govde := SU.mi(sv, "govde", gm)
	govde.mesh = X.ejder_govde(SRD.UZ)
	govde.custom_aabb = Game.yol_kutusu()
	O.sahne().add_child(govde)
	govde.global_transform = Transform3D.IDENTITY
	var gs := Game.jutsu_floor_at(start)
	var back := Vector3(-dir0.x, 0, -dir0.z)
	back = back.normalized() if back.length_squared() > 0.0001 else Vector3.BACK
	var dip := gs + back * 1.5
	var gec: Array = [dip + Vector3.DOWN * (SRD.UZ + 2.0), dip + Vector3.DOWN * 0.6]    # eskiden yeniye: yerin altından kabarıp öne kavislenir
	for i in range(1, 9):
		var f := i / 8.0
		gec.append(dip.lerp(start, f) + back * sin(f * PI) * 1.2 + Vector3.UP * sin(f * PI) * 0.5)
	SRD._yol(gec, SRD.UZ / 32.0, gm)
	var pw: WeakRef = weakref(pr)
	var kb := [bas]
	var st := {"son": -1.0, "x": 0.0}
	O.surec(govde, 4.6, func(x: float):
		st["x"] = x
		if float(st["son"]) >= 0.0:
			return
		var px = pw.get_ref()
		if px != null and is_instance_valid(px) and px.is_inside_tree() and not bool(px.get("dead")):
			var hp: Vector3 = px.global_position
			if (gec[gec.size() - 1] as Vector3).distance_to(hp) > 0.05:
				gec.append(hp)
				if gec.size() > 400:
					gec.pop_front()
			SRD._yol(gec, SRD.UZ / 32.0, gm)
			var b = VFX.canli(kb)
			if b != null:
				SRD._bas_canli(b, x, 0.0)
		elif h["p"] == null and x > 0.1:                                           # isabet etmeden bitti: gövde yerinde çözülür
			st["son"] = x
			var g: MeshInstance3D = govde
			var tw := g.create_tween()
			tw.tween_method(func(s: float): g.set_instance_shader_parameter("sonum", s), 0.0, 1.0, 0.4)
			tw.tween_callback(g.queue_free))
	h["carp"] = func(p: Vector3):                                                 # baştan kuyruğa sırayla iner, su perdesi iki yana açılır
		st["son"] = float(st["x"])
		var g2: Vector3 = Game.jutsu_floor_at(p)
		SRD._carpma(sv, VFX.canli(kb), govde if is_instance_valid(govde) else null, gm, g2, p.y - g2.y < 5.0, 1.0, 1.5)
	var el := func() -> float: return float(st["x"])
	for k in 5:
		var sirt := k < 2
		var x: MeshInstance3D = I.serit(pj, 4.4, 1.25 if k == 0 else (0.85 if k == 1 else 0.60), DAMAR, func(_u: float) -> Array:
			if not gm.has_meta("P"):
				return []
			var P: PackedVector3Array = gm.get_meta("P")
			var U: PackedVector3Array = gm.get_shader_parameter("yup")
			var T: PackedVector3Array = gm.get_shader_parameter("ytan")
			var t: float = el.call()
			var ilk := 0
			if float(st["son"]) >= 0.0:
				ilk = int((t - float(st["son"])) * 30.0 / SRD.UZ * 32.0)
			var bit := mini(27, int((t - 0.05) / 0.35 * 27.0))                           # enseden kuyruğa yayılır
			var O2 := []
			for i in range(ilk, bit):
				if P[i].y < gs.y - 0.3:
					break
				var r := 0.90 * pow(1.0 - i / 32.0, 0.45)
				var a := PI * 0.5 + (0.0 if sirt else 0.55 * sin(i * 0.55 + k * 2.1 - t * 5.0) + (0.95 if k % 2 == 0 else -0.95))
				var B := U[i].cross(T[i]).normalized()
				O2.append(P[i] + (B * cos(a) + U[i] * sin(a)) * r * (1.38 if k == 0 else 1.05))
			return O2, {"incel": 0.5, "sa": func(_u: float, s: float) -> float: return (1.0 if sirt else 0.8) * (1.0 - 0.5 * s)})
		x.material_override = LazyFx.g("MurekkepV2")._elek_m()
	# köpük ve ışık ayrı: boynuz uçlarında kısa atlayan kollar
	for k in 2:
		var y: MeshInstance3D = I.serit(pj, 3.2, 0.55, DAMAR, func(u: float) -> Array:
			var b = VFX.canli(kb)
			if b == null or float(st["son"]) >= 0.0 or fposmod(u * 9.0 + k * 0.5, 1.0) > 0.55:
				return []
			var gt: Transform3D = (b as Node3D).global_transform
			var s := -1.0 if k == 0 else 1.0
			var P := []
			for i in 7:
				var w := i / 6.0
				P.append(gt * Vector3(s * (0.5 + 1.1 * w), 0.9 + 0.9 * sin(w * 2.4), 0.2 + 1.6 * w))
			return P)
		y.material_override = LazyFx.g("MurekkepV2")._elek_m()
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.5))
	a.autoplay = true
	bas.add_child(a)


## Çıkış sıçraması: su dilleri yukarı açılır (0.15 sn) ve geri çöker (0.6 sn); suda ise yüzey halkası da
static func _sicrama(v: Dictionary, at: Vector3) -> void:
	var s := _mi(v, "sicrama", {"dalga": 0.05})
	O.sahne().add_child(s)
	s.global_position = at
	s.rotation.y = randf() * TAU
	O.surec(s, 0.8, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		s.scale = Vector3(0.8 + 0.5 * x, 0.2 + 0.8 * u - 0.5 * clampf((x - 0.3) / 0.5, 0.0, 1.0), 0.8 + 0.5 * x)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.45, 0.0, 1.0)))
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 2.2, "water")


## Temas: su iki yana perde olarak açılır; iletim kolları yalnız su yüzeyinden (kuru zeminde yok)
static func _carpma(v: Dictionary, p: Vector3, h: Dictionary) -> void:
	R.isik(p, 8.0, 16.0, 0.35)
	R.kivilcim(p, 14, Vector3.UP)
	Sfx.play("thunder", p, 1.4, 0.7)
	var wl := WaterWaves.surface_at(p, 3.0)
	if is_nan(wl):
		return
	WaterWaves.react(Vector3(p.x, wl, p.z), 3.0, "water")
	var o := Vector3(p.x, wl + 0.02, p.z)
	for i in 10:
		var a := TAU * i / 10.0 + randf_range(-0.2, 0.2)
		var q := o + Vector3(cos(a), 0, sin(a)) * randf_range(5.0, 9.0)
		var m := R.kanal(v, "kol", "D", {"titre": 0.02, "sik": 22.0, "yuru": 0.0})
		O.sahne().add_child(m)
		R.ger(m, o, q, 1.0)
		O.surec(m, 0.5, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)   # yüzeyden ilerler
			m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	Sfx.play("zap", o, 1.2, 0.6)
