extends RefCounted
## Fūton: Hataryū v2 (Fūton rehberi kart 059): sancak gibi dalgalanan uzun rüzgâr şeritleri ileri akar; yoldakileri sürükleyip yere çalar.
## Oynanış eskisiyle birebir (futon_fx_c.futon_hata_ryu): meşguliyet 0.8; anında 22 m / ±30° / 3 m bölge isabeti (çarpan 1.0, savurma 16,
## fırlatma 1, ağır, yön ileri); rüzgâr sesi. Eski eldeki direk + bez kaldırıldı (kart: görünür katı kumaş / direk yok).
## Görsel: plan/blender/futon/v2/futon_hata_ryu.py → data/fx_futon_hata_ryu.bin. Beş şeridin kökleri yan yana farklı yükseklikte açılır,
## uçlar öne ilerlerken kesik desen şerit boyunca geriye akar (ilk kıvrım geriye taşınır); üst yüz açık, alt yüz koyu. Yakalanan hedefte
## uç aşağı kıvrılıp zemin tozunu bastırır.

const ID := "futon_hata_ryu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const X := preload("res://scripts/combat/fx/stil5_fx.gd")   # görünüş
const UST := ["4B8589", "A6DFCF", "E4FFF5"]
const ALT := ["2E5A5E", "5E9E98", "A6DFCF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var o = c.global_position + Vector3.UP * 1.0
	var hs = Combat.hit_zone(c, c.global_position, d, 22.0, 30.0, 3.0, pj.inf(c, ID, 1.0, {"knock": 16.0, "launch": 1.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	if not v.is_empty():
		_seritler(v, o, d)
		for h in hs:
			if is_instance_valid(h):
				_bastir(v, h, d, o)
	Sfx.play("wind", c.global_position, 1.0)


static func _seritler(v: Dictionary, o: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	kok.global_basis = Basis.looking_at(d.normalized() if d.length() > 0.1 else Vector3.FORWARD, Vector3.UP)
	X.at("futon_hata_ryu", o - Vector3.UP, o - Vector3.UP + kok.global_basis * Vector3(0, 0, -21.0), 1.75, X.CIKIS - 0.08, {"temassiz": true, "yay": 1.6})
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 8.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 0.7
	a.autoplay = true
	kok.add_child(a)
	# yer: şerit altında çim ileri yatar, iz boyunca hafif toz
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	var uzak := O.kamera_uzak(o)
	for i in 6:
		var p: Vector3 = FutonLib.floor_at(o + yd * (2.0 + i * 3.6))
		if (o + yd * (2.0 + i * 3.6)).y - p.y < 3.0:
			O.YI.ekle(p, 3.0, O.YI.RUZGAR, 1.0, yd, 1.1)
			if uzak < 40.0 and i % 2 == 1:
				var gc: Color = FutonLib.ground_col(p)
				var z := O.zerre(6, 1.2, yd + Vector3.UP * 0.4, 30.0, 3.0, 6.0, [gc, gc.darkened(0.3)])
				O.sahne().add_child(z)
				z.global_position = p + Vector3.UP * 0.15
				z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	O.surec(kok, 1.15, func(x: float):
		var son := clampf((x - 0.5) / 0.65, 0.0, 1.0)
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6 * (1.0 - son))))


## Yakalanan hedef: şeridin ucu hedefin üstünden aşağı kıvrılır (şerit vardığında), zemin tozu yere bastırılıp yana kaçar
static func _bastir(v: Dictionary, h: Node3D, d: Vector3, o: Vector3) -> void:
	var gec := clampf(o.distance_to(h.global_position) / 50.0, 0.0, 0.45)
	var hw: WeakRef = weakref(h)
	h.get_tree().create_timer(gec).timeout.connect(func():
		var hh = hw.get_ref()
		if hh == null or not is_instance_valid(hh):
			return
		var g: Vector3 = FutonLib.floor_at(hh.global_position)
		var kp := Node3D.new()
		O.sahne().add_child(kp)
		kp.global_position = Vector3(hh.global_position.x, g.y, hh.global_position.z)
		var yd := Vector3(d.x, 0.0, d.z)
		kp.global_basis = Basis.looking_at(yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD, Vector3.UP)
		X.at("futon_hata_ryu", kp.global_position + kp.global_basis * Vector3(0, 0, 3.4), kp.global_position, 1.45, X.CIKIS - 0.04)   # uç hedefte aşağı kıvrılır
		kp.queue_free()
		if hh.global_position.y - g.y < 2.0 and O.kamera_uzak(g) < 40.0:
			var gc: Color = FutonLib.ground_col(g)
			var z := O.zerre(10, 0.8, Vector3(0, -0.2, 0) + yd.normalized() * 0.6, 70.0, 2.0, 5.0, [gc, gc.darkened(0.3)])
			(z.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.25
			z.get_tree().create_timer(1.0).timeout.connect(z.queue_free))
