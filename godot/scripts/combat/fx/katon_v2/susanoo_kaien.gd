extends RefCounted
## Susanoo: Kaien v2 (Katon rehberi kart 36, palet F): matkap mızrağın oluklarında dönen kırmızı ateş.
## Oynanış eskisiyle birebir (katon_fx_c.susanoo_kaien, MsArts): Susanoo yoksa olmaz; menzil 16 + 1.5*boy; meşguliyet 1.7; "cast" 0.9;
## Susanoo silahları 2.0 sn gizli; geri çekiş pozu, 0.5 sn'de saplama pozu + 0.18 sn'de uzanma + sarsıntı 0.5; Susanoo'nun KENDİ matkabı
## (Susanoo sistemi, chakra malzemesi) 1.75 sn elde; 7 darbe 0.62 + k*0.12 sn'de, matkap gövdesi boyunca üç noktada (1.2 + S*0.3) yarıçap,
## 0.14 çarpan (itme 0.6, sonuncu 12, yanma 3), aynı darbede herkese bir kez.
## Görsel: plan/blender/katon/v2/susanoo_kaien.py → data/fx_susanoo_kaien.bin. Ateş matkabın sarmal oluğunu izler, yalnız oluğun geride kalan
## yüzünden (dönüşün tersine) savrulur, uç net kalır; matkabın çocuğu olduğundan dönüş yönü mızrakla kilitli. Temas boyunca dönüş
## yoğunlaşır; her GERÇEK darbede uçta küçük spiral kor çıkışı; geri çekişte delici iz uca doğru toplanır.

const ID := "susanoo_kaien"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var sn = Susanoo.of(c, "susanoo_kaien")
	if sn == null:
		return
	var H = sn.h()
	var S = H / 1.8
	var tg = Jutsu._tg(c, t, 16.0 + H * 1.5)
	var aim = MsArts._aim_fn(c, tg, 6.0 + H * 0.8)
	var d = MsArts._turn(c, aim.call())
	var side = d.cross(Vector3.UP).normalized()
	pj.busy(c, 1.7)
	MsArts._anim(c, "cast", 0.9)
	sn.hide_weapons(2.0)
	sn.pose({"arms": Susanoo.arm(true, -d * 0.5 + Vector3.UP * 0.3 + side * 0.5, d * 0.4 + Vector3.UP * 0.2), "spine": -14.0}, 0.5, true)   # geri çekiş
	# matkap: Susanoo'nun kendi mızrağı ve malzemesi (Susanoo sistemi)
	var mb = MB.new()
	Susanoo._drill(mb, Vector3.ZERO, Vector3(0, 0, -1), 2.6, 0.34, Color.WHITE)
	var dr = sn.chakra_mesh(mb, 1.5)
	var __drw = O.zb(dr)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	MsArts._scene().add_child(dr)
	dr.scale = Vector3.ONE * S * 0.55
	# oluktaki ateş: matkabın çocuğu (dönüşle kilitli)
	var sar: MeshInstance3D = null
	if not v.is_empty():
		sar = O.mi(v, "sarmal", O.alev("F"), {"dalga": 0.015, "salinim": 0.03, "akis": 6.0})
		dr.add_child(sar)
		var l := O.isik(dr, 3.0, 8.0 + S * 2.0)
		if l:
			l.position = Vector3(0, 0, -1.3)
		O.surec(sar, 1.75, func(x: float):
			var acil := clampf(x / 0.25, 0.0, 1.0)
			var temas := clampf((x - 0.55) / 0.1, 0.0, 1.0) * (1.0 - clampf((x - 1.4) / 0.1, 0.0, 1.0))
			var top := clampf((x - 1.45) / 0.3, 0.0, 1.0)   # geri çekiş: iz uca doğru toplanır
			sar.scale = Vector3(1.0, 1.0, maxf(0.02, acil * (1.0 - top)))
			sar.position = Vector3(0, 0, -2.6 * top)
			sar.set_instance_shader_parameter("salinim", 0.03 + 0.06 * temas)
			sar.set_instance_shader_parameter("akis", 6.0 + 6.0 * temas)
			sar.set_instance_shader_parameter("ton_kay", 0.25 * temas)
			sar.set_instance_shader_parameter("sonum", top * top))
	var L = 2.6 * S * 0.55   # matkabın boyu
	var st = {"spin": 0.0, "reach": 0.0}
	sn.follow_fx(dr, 1.75, func(): return sn.hand(true) + d * st["reach"] * S, func(): return aim.call() - dr.global_position)
	var spin_tw = MsArts._tw()
	spin_tw.tween_method(func(x: float):
		var dr_l3 = __drw.get_ref()
		if is_instance_valid(dr_l3):
			dr_l3.rotate_object_local(Vector3(0, 0, 1), 0.55), 0.0, 1.0, 1.7)
	Sfx.play("fire", c.global_position, 0.8)
	Sfx.play("charge", c.global_position, 0.5, 0.5)   # derin mekanik sürtünme
	MsArts._later(0.5, func():
		var c_l4: Node3D = __cw.get_ref()
		if not is_instance_valid(sn) or not MsArts._alive(c_l4):
			return
		sn.pose({"arms": Susanoo.arm(true, d * 0.95 + Vector3.UP * 0.05, d), "spine": 16.0}, 1.1, true)   # saplama
		var rt = MsArts._tw()
		rt.tween_method(func(x: float): st["reach"] = x, 0.0, 0.5, 0.18).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		MsArts._shake(0.5))
	var inf = MsArts._inf(c, "susanoo_kaien", 0.14, {"knock": 0.6, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.02})
	for k in 7:
		MsArts._later(0.62 + k * 0.12, func():
			var c_l6: Node3D = __cw.get_ref()
			var dr_l6 = __drw.get_ref()
			if not is_instance_valid(dr_l6) or not MsArts._alive(c_l6):
				return
			var ax: Vector3 = (aim.call() - dr_l6.global_position).normalized()
			var tip: Vector3 = dr_l6.global_position + ax * L
			var got: Array = []   # gövde boyunca: matkabın değdiği herkes (aynı vuruşta bir kez)
			for u in [0.35, 0.65, 0.95]:
				for f in Combat.hit_sphere(c_l6, dr_l6.global_position + ax * L * u, 1.2 + S * 0.3, inf.merged({"dir": d, "knock": 12.0 if k == 6 else 0.6}, true), got):
					got.append(f)
			if not v.is_empty() and not got.is_empty():
				_spiral(v, tip, ax, S, k)   # yalnız gerçek darbede
			if k % 2 == 0:
				Sfx.play("fire", tip, 1.4, 0.5))
	MsArts._later(1.75, func():
		var dr_l7 = __drw.get_ref()
		if is_instance_valid(dr_l7):
			dr_l7.queue_free())


## Uçta küçük spiral kor çıkışı (matkap ekseni çevresinde dışa sarmallanır, dönerek söner)
static func _spiral(v: Dictionary, tip: Vector3, ax: Vector3, S: float, k: int) -> void:
	var sp := O.mi(v, "spiral", O.alev("F"), {"dalga": 0.02, "salinim": 0.05, "akis": 5.0, "ton_kay": 0.3})
	O.sahne().add_child(sp)
	sp.global_position = tip
	sp.look_at(tip + ax, Vector3.UP if absf(ax.y) < 0.95 else Vector3.RIGHT)
	var b0: Basis = sp.global_basis
	var s := 0.9 + S * 0.35
	O.surec(sp, 0.3, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		sp.global_basis = b0 * Basis(Vector3.BACK, x * 9.0) * Basis.from_scale(Vector3.ONE * s * maxf(0.05, u))
		sp.set_instance_shader_parameter("isi", 1.0 - x * 2.0)
		sp.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	if O.kamera_uzak(tip) < 40.0:
		var kk := O.kor(10, 0.3, -ax, 70.0, 4.0, 9.0, true, true)
		O.sahne().add_child(kk)
		kk.global_position = tip
		kk.get_tree().create_timer(0.8).timeout.connect(kk.queue_free)
	if k == 6:
		var l := O.isik(sp, 4.0, 8.0)
		if l:
			l.position = Vector3.ZERO
