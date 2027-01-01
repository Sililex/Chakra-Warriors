extends RefCounted
## Doton: Chiwari v2 (Doton rehberi kart 046, palet T): önde kapanarak sıkıştıran derin yarık.
## Oynanış eskisiyle birebir (doton_fx_c.chiwari): meşguliyet 0.8, yön = hedefe / nişana; 0.3 sn sonra (çağıran yaşıyorsa) çağıranın
## o anki yerinden 2 + k * 2 m önde 6 nokta, k * 0.05 sn arayla: 2 m içindeki her rakibe bağ 1.5 sn + isabet (yarıçap kendi + 0.3,
## hasar 0.5, geri itme 0, ağır, doton); sarsıntı 0.7. Toprak sesi. (Eski yerde kalan "çatlak bölge" sistemi oyunda kapalı: yazmaz.)
## Görsel (plan/blender/doton/v2/doton_chiwari.py → data/fx_doton_chiwari.bin): avuç darbesinden ileri ince koyu kesik koşar, her
## noktada yarık iki yana kısa açılır (0.13 sn) sonra daralır; iki yakadaki üç katlı levhalar iç kenarından kalkıp yarığa yatar
## (içteki düşey tabakalar görünür), yakalanan rakibin çevresinde daha dik kapanır; kenar taşları içeri kayar. Sonunda levhalar
## oturur, yarık kapanır ve taban moloz ile geri dolar.

const ID := "doton_chiwari"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var v := O.yukle(ID)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var bas: Vector3 = c.global_position
		var df := Vector3(d.x, 0, d.z).normalized() if Vector3(d.x, 0, d.z).length() > 0.01 else Vector3.FORWARD
		for k in 6:
			var q = pj.gp(c.global_position + d * (2.0 + k * 2.0))
			if not v.is_empty():
				_kesik(pj, v, bas + df * (1.0 + k * 2.0), df, k)
			pj.after(k * 0.05, func():
				var yakaladi := false
				for e in pj.enemies_near(c, q, 2.0):
					if pj.live(e) and e.has_method("apply_status"):
						e.apply_status("bind", 1.5)
						pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.5, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
						yakaladi = true
				if not v.is_empty():
					_yarik(pj, v, q, df, k, yakaladi))
		pj.shake(0.7))
	Sfx.play("earth", c.global_position, 0.7)


## Avuçtan ileri koşan ince koyu kesik (yarık açılmadan hemen önce)
static func _kesik(pj, v: Dictionary, p: Vector3, df: Vector3, k: int) -> void:
	pj.after(maxf(0.0, k * 0.05 - 0.03), func():
		Y.iz(v, "kesik", pj.gp(p), Vector2(0.45, 2.3), atan2(df.x, df.z), 0.5, 0.3))


static func _yarik(pj, v: Dictionary, q: Vector3, df: Vector3, k: int, yakaladi: bool) -> void:
	var g: Vector3 = q
	var side := df.cross(Vector3.UP).normalized()
	var uzak := O.kamera_uzak(g)
	var T := O.tas("T")
	Sfx.play("land", g, 0.55 + k * 0.05, 0.4)
	if k == 5:
		Sfx.play("block", g, 0.5, 0.45)   # uzun yırtılmanın sonunda kilit
	var su := not is_nan(WaterWaves.surface_at(g, 1.5))
	if su:
		WaterWaves.react(g, 2.0, "quiet")
	var dc: Decal = null
	if not su:
		dc = Y.iz(v, "yarik", g, Vector2(0.3, 2.3), atan2(df.x, df.z), 3.2, 0.01)
		O.YI.ekle(g, 1.6, O.YI.YARIK, 4.0)
	var aci := deg_to_rad(randf_range(38.0, 46.0) if yakaladi else randf_range(24.0, 36.0))
	var yak: Array = []
	var kok := Node3D.new()   # dünya kökünde tutucu: süreç bitince bütün parçalar birlikte silinir
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D.IDENTITY
	for s in [-1.0, 1.0]:
		var inn: Vector3 = -side * s
		var hp: Vector3 = g + side * s * 1.625
		var ty := Y.taban(hp, 0.9)
		var m := O.mi(v, "tas_yaka%d" % (0 if s < 0 else 1), T)
		kok.add_child(m)
		var b0 := Basis(inn, Vector3.UP, inn.cross(Vector3.UP))
		yak.append([m, Vector3(hp.x, ty, hp.z), inn, b0])
	var dl: MeshInstance3D = null
	if not su:
		dl = O.mi(v, "tas_dolgu", T)
		dl.visible = false
		kok.add_child(dl)
		dl.global_basis = Basis.looking_at(df, Vector3.UP)
		dl.global_position = g - Vector3.UP * 0.5
	var kay := {"oldu": false}
	var dh := Y.tut(dc)   # yarık izi süreçten önce silinir: kutudan alınır
	var dl_kutu := [dl]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 3.3, func(tm: float):
		var dl_can = VFX.canli(dl_kutu)
		var ac := 0.0       # yarık açıklığı (decal eni)
		var kalk := 0.0     # levha iç kenar kalkışı (0-1)
		var ice := 0.0      # içe kayma (m)
		var son := 0.0
		if tm < 0.13:
			var u := tm / 0.13
			kalk = Y.geri(u)
			ice = -0.15 * u
			ac = lerpf(0.3, 2.6, u)
		elif tm < 2.03:
			var u := clampf((tm - 0.13) / 0.27, 0.0, 1.0)
			kalk = 1.0
			ice = lerpf(-0.15, 0.35 if yakaladi else 0.2, Y.yumusak(u))
			ac = lerpf(2.6, 1.5 if yakaladi else 1.8, Y.yumusak(u))
		else:
			var u := clampf((tm - 2.03) / 0.5, 0.0, 1.0)
			kalk = 1.0 - u * u
			ice = lerpf(0.35 if yakaladi else 0.2, 0.5, u)
			ac = lerpf(1.5 if yakaladi else 1.8, 0.0, u)
			son = clampf((tm - 2.4) / 0.6, 0.0, 1.0)
		for e in yak:
			var m: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(m):
				continue
			m.global_basis = (e[3] as Basis) * Basis(Vector3(0, 0, 1), aci * kalk)
			m.global_position = (e[1] as Vector3) + (e[2] as Vector3) * ice - Vector3.UP * (0.12 * (1.0 - kalk) + 0.3 * son)
			m.set_instance_shader_parameter("titre", 0.025 if tm < 0.16 or (tm > 2.03 and tm < 2.12) else 0.0)
			m.set_instance_shader_parameter("sonum", son)
		var dd = Y.al(dh)
		if dd != null:
			dd.size = Vector3(maxf(0.05, ac), 1.3, 2.3)
		# kenar taşları içeri kayar (açılmadan sonra, yakın kamerada)
		if not kay["oldu"] and tm > 0.15:
			kay["oldu"] = true
			if uzak < 30.0:
				_kayan(v, T, g, side, df)
		# kurtulma: taban moloz ile geri dolar
		if dl_can and is_instance_valid(dl_can) and tm > 2.03:
			dl_can.visible = true
			var u := clampf((tm - 2.03) / 0.35, 0.0, 1.0)
			dl_can.global_position = g - Vector3.UP * 0.5 * (1.0 - Y.yumusak(u)) - Vector3.UP * 0.25 * son
			dl_can.set_instance_shader_parameter("sonum", son))
	Y.toz(g + Vector3.UP * 0.4 + side * randf_range(-0.4, 0.4), 6, 0.5, Vector3.UP, 30.0, 1.0, 3.0, ["C9A57E", "7A5A45"], 0.7)


## İki yakadan yarığa kayıp batan kenar taşları
static func _kayan(v: Dictionary, T: Material, g: Vector3, side: Vector3, df: Vector3) -> void:
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var p0 := g + side * s * randf_range(0.9, 1.2) + df * randf_range(-0.7, 0.7) + Vector3.UP * 0.15
		var p1 := g + side * s * 0.1 + df * randf_range(-0.5, 0.5) - Vector3.UP * 0.45
		var m := O.mi(v, "tas_parca%d" % i, T)
		O.sahne().add_child(m)
		m.global_position = p0
		m.scale = Vector3.ONE * randf_range(0.8, 1.2)
		var eks := df.cross(Vector3.UP) * s
		O.surec(m, 0.6, func(tm: float):
			var u := clampf(tm / 0.45, 0.0, 1.0)
			m.global_position = p0.lerp(p1, u * u)
			m.rotation = eks.normalized() * u * 2.0
			m.set_instance_shader_parameter("sonum", clampf((tm - 0.35) / 0.25, 0.0, 1.0)))
