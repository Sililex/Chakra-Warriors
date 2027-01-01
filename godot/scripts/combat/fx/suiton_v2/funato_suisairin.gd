extends RefCounted
## Suiton: Suisairin v2 (Suiton rehberi kart 065): Shiomaneki kıskacı açılırken iki çene arasına üst üste binmiş ince oval su pulları
## dizilir; kapanışta pullar dışa farklı açılarla seri çıkar (yalnız ön kenar parlar, arkada kısa yassı iz); hedefte düz kenar iki ince
## su yarımına bölünür. Kıskaç yoksa teknik çıplak elden ÇIKMAZ (eski kural).
## Oynanış eskisiyle birebir (suiton_g20.suisairin): kıskaç şart (oyuncuya uyarı), menzil 26, meşguliyet 0.8, kıskaç 40° açılıp kapanır
## (0.12 / 0.6), 18 pul 0.12 + k*0.025 sn'de kıskaç ağzından (kök + ileri 0.8), yön ±0.28 rad + dikey -0.05..0.08 dağılım, hız 38,
## güdümsüz, ömür 1.0, hasar 0.18, itme 1, hafif, kanama 0.5; isabette ıslak 3 sn. Yapay zekâ da aynı.
## Görsel: plan/blender/suiton/v2/funato_suisairin.py → data/fx_funato_suisairin.bin

const ID := "funato_suisairin"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var cs = pj._crab_of(c)
	if cs.is_empty():
		if c is Player:
			Hud.msg("Önce Kuchiyose: Shiomaneki ile kıskacı çağır.", Color(1, 0.75, 0.45))
		return
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.8)
	pj._crab_snap(cs, 40.0, 0.12, 0.6)
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	if not v.is_empty():
		_dizi(pj, v, cs, h)
	for k in 18:
		pj.after(0.12 + k * 0.025, func():
			var cc = SO.al(h, "c")
			if cc == null or not pj.live(cc):
				return
			var t2 = SO.al(h, "t")
			var root = SO.al(cs, "root")
			var from = root.global_position + root.global_transform.basis.z * 0.8 if root != null else pj.hand_pos(cc, true)
			var dir = pj.aim_at(cc, t2, from).rotated(Vector3.UP, randf_range(-0.28, 0.28)) + Vector3(0, randf_range(-0.05, 0.08), 0)
			var holder := Node3D.new()
			if not v.is_empty():
				var s := randf_range(0.8, 1.15)
				var pl := O.mi(v, "pul", O.su("J", 0.62), {"dalga": 0.0, "akis": 4.0})
				pl.scale = Vector3.ONE * s * 1.6
				pl.rotation.z = randf_range(-0.8, 0.8)
				holder.add_child(pl)
				if O.kamera_uzak(from) < 35.0:
					var iz := O.mi(v, "iz", O.su("J"), {"dalga": 0.0, "akis": 6.0, "salinim": 0.02})
					iz.scale = Vector3(s * 1.4, s, s * 1.3)
					iz.rotation.z = pl.rotation.z
					holder.add_child(iz)
			var nd: Vector3 = dir.normalized()
			pj.shot(cc, from, nd, 38.0, holder, pj.inf(cc, ID, 0.18, {"knock": 1.0, "kind": "light", "element": "suiton", "bleed": 0.5}), null, false, 1.0, func(p, hd):
				_kesik(v, p, nd)
				if hd and pj.live(hd):
					pj.st(hd, "wet", 3.0))
			if k % 3 == 0 and O.kamera_uzak(from) < 30.0:   # kıskaç ağzından sıyrılan su
				var d := O.damla(3, 0.1, nd + Vector3.UP * 0.2, 20.0, 2.0, 4.0, ["E1FFFF", "40C5DE"])
				O.sahne().add_child(d)
				d.global_position = from
				d.get_tree().create_timer(0.8).timeout.connect(d.queue_free))
	Sfx.play("water", c.global_position, 1.3)
	Sfx.play("clink", c.global_position, 1.4, 0.4)   # kıskaç takırtısı


## Hazırlık: kıskaç açılırken (0-0.12) çeneler arasında üst üste binmiş pul yelpazesi belirir; seri çıkışta (0.12-0.6) seyrelip çözülür
static func _dizi(pj, v: Dictionary, cs: Dictionary, h: Dictionary) -> void:
	var dz := O.mi(v, "dizi", O.su("J", 0.62), {"dalga": 0.0, "akis": 3.0, "sonum": 1.0})
	O.sahne().add_child(dz)
	O.surec(dz, 0.6, func(x: float):
		var root = SO.al(cs, "root")
		var cc = SO.al(h, "c")
		if root == null and cc == null:
			dz.visible = false
			return
		var p: Vector3 = root.global_position + root.global_transform.basis.z * 0.6 if root != null else pj.hand_pos(cc, true)
		var fwd: Vector3 = root.global_transform.basis.z.normalized() if root != null else cc.face_dir()
		dz.global_position = p
		dz.look_at(p + fwd, Vector3.UP if absf(fwd.y) < 0.95 else Vector3.RIGHT)
		var ac := clampf(x / 0.12, 0.0, 1.0)
		dz.scale = Vector3.ONE * 1.6 * (0.3 + 0.7 * ac)
		dz.set_instance_shader_parameter("sonum", 1.0 - ac if x < 0.12 else clampf((x - 0.15) / 0.45, 0.0, 1.0)))


## Temas: düz kenar iki ince su yarımına bölünüp yana açılır, ortada kısa sıçrama dili; birkaç damla
static func _kesik(v: Dictionary, at: Vector3, ileri: Vector3) -> void:
	if v.is_empty():
		return
	var ks := O.mi(v, "kesik", O.su("J"), {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(ks)
	ks.global_position = at - ileri * 0.1
	ks.look_at(at + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	ks.rotate_object_local(Vector3.FORWARD, randf_range(-0.6, 0.6))
	O.surec(ks, 0.35, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 2.0)
		ks.scale = Vector3(0.4 + 1.0 * u, 1.0, 0.3 + 1.1 * u) * 1.4
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
	if O.kamera_uzak(at) < 30.0:
		var d := O.damla(4, 0.08, -ileri + Vector3.UP * 0.4, 50.0, 1.5, 3.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(d)
		d.global_position = at
		d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	Sfx.play("water", at, 1.9, 0.3)
