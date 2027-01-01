extends RefCounted
## Katon: Homuranagase v2 (Katon rehberi kart 31, palet F): gökyüzünden aralıklı düşen yuvarlak alev kütleleri.
## Oynanış eskisiyle birebir (katon_g3.homuranagase): meşguliyet 0.9, menzil 28 (hedef yoksa 14 m ileri), 9 düşüş 0.6 + k*0.12 sn'de,
## hedefin ±5 m çevresine, 16 m yukarıdan ±4 m kaymayla, 0.35 sn'de (u²) iner; yerde 3 m yarıçap, 0.45 çarpan, itme 8, kaldırma 4, yanma 2,
## eski çarpma izi (sarsıntı + yanan zemin + yarık) aynı.
## Görsel: plan/blender/katon/v2/katon_homuranagase.py → data/fx_katon_homuranagase.bin. Kalın baş aşağı, kısa parçalı kuyruk yukarı;
## düşüş noktasında yere yapışan parıltı; her topun yana açılan kısa tacı; dumanlar perde kurmadan tek tek söner.
## Göğe çıkan ortak meteor yok (eski üç "göğe top" yalnız görseldi): ağızdan yalnız kısa yukarı alev.

const ID := "katon_homuranagase"
const BOYA := {
	"top": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.6, 3), "kontrast": 1.8, "yirt": 0.62, "kontur": 0.14}],
	"yer": [Vector3(0.1, 0.006, 0.02), Vector3(0.75, 0.06, 0.012), Vector3(1.7, 0.42, 0.03), Vector3(3, 1.7, 0.25), {"sik": Vector2(3, 3), "kontrast": 1.5, "yirt": 0.5, "delik": 0.18, "kontur": 0.1}],
	"tac": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1.2, 5), "kontrast": 1.8, "yirt": 0.65, "delik": 0.06, "kontur": 0.14, "soguma": 0.08}],
	"is": [Vector3(0.05, 0.038, 0.042), Vector3(0.13, 0.095, 0.09), Vector3(0.26, 0.19, 0.15), Vector3(0.42, 0.28, 0.18), {"sik": Vector2(2.4, 6), "kontrast": 1.0, "yirt": 0.7, "delik": 0.26, "kontur": 0.03}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## atış hareketi: eski koreografi (path_jutsu PANIM, aynı zamanlama); klibi k_katon_homuranagase 60 kare/sn yeniden üretildi


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 28.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	if not v.is_empty():
		_cikis(pj, c, v)
	for k in 9:
		pj.after(0.6 + k * 0.12, func():
			var c_l0: Node3D = __cw.get_ref()
			var q = at + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5))
			var start = q + Vector3(randf_range(-4, 4), 16.0, randf_range(-4, 4))
			var end = pj.gp(q) + Vector3.UP * 0.5
			_dusus(pj, c_l0, v, q, start, end, k))
	Sfx.play("fire", c.global_position, 0.8)


## Ağızdan kısa yukarı alev (çene kalkık): 0.3 sn'de 1.2 m'de söner
static func _cikis(pj, c: Node3D, v: Dictionary) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var m := O.mi(v, "cikis", _boya("tac"), {"dalga": 0.04, "salinim": 0.1, "akis": 4.0, "ton_kay": 0.15})
	O.sahne().add_child(m)
	var a0: Vector3 = KA.agiz(pj, c)
	m.global_position = a0
	m.look_at(a0 + Vector3.UP, c.face_dir())
	m.scale = Vector3.ONE * 0.1
	O.surec(m, 0.32, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			m.global_position = KA.agiz(pj, c_l0)
		var u := clampf(x / 0.08, 0.0, 1.0)
		m.scale = Vector3(0.9, 0.9, 0.4 + 0.8 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.2, 0.0, 1.0)))
	Sfx.play("fire", a0, 1.3, 0.5)


## Bir düşüş: yerde parıltı yapışır → top başı aşağı iner (0.35 sn, u²) → yerde taç, oynanış isabeti, iz
static func _dusus(pj, c: Node3D, v: Dictionary, q: Vector3, start: Vector3, end: Vector3, k: int) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var kok := Node3D.new()
	var __kokw = O.zb(kok)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(kok)
	kok.global_position = start
	var g0: Vector3 = pj.gp(q)
	var uzak := O.kamera_uzak(g0)
	var isr: MeshInstance3D = null
	var gorsel := not v.is_empty()
	if gorsel:
		var F := _boya("top")
		var top := O.mi(v, "top", F, {"dalga": 0.05, "salinim": 0.12, "akis": 4.5})
		top.scale = Vector3.ONE * randf_range(0.95, 1.15)
		kok.add_child(top)
		if uzak < 40.0:
			var kr := O.kor(10 if uzak < 15.0 else 4, 0.4, Vector3(0, 0, 1), 25.0, 2.0, 5.0)
			kr.position = Vector3(0, 0, 0.6)
			kok.add_child(kr)
		if k % 2 == 0:
			O.isik(kok, 2.6, 10.0)
		# düşüş noktasındaki parıltı yere yapışır, top yaklaştıkça açılır
		isr = O.mi(v, "isaret", _boya("yer"), {"dalga": 0.02, "salinim": 0.0, "akis": 1.5, "isi": 0.6})
		O.sahne().add_child(isr)
		isr.global_position = g0 + Vector3.UP * 0.04
		isr.rotation.y = randf() * TAU
		isr.scale = Vector3.ONE * 0.2
	Sfx.play("whoosh", start, randf_range(0.75, 1.45), 0.5)   # farklı perdelerde düşüş ıslığı
	var st := {"p": start}
	var tw := kok.create_tween()
	var isr_kutu := [isr]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float) -> void:
		var isr_can = VFX.canli(isr_kutu)
		var kok_l0 = __kokw.get_ref()
		var p: Vector3 = start.lerp(end, u * u)
		var d: Vector3 = p - st["p"]
		kok_l0.global_position = p
		if d.length() > 0.01:
			kok_l0.look_at(p + d, Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)
		st["p"] = p
		if is_instance_valid(isr_can):
			isr_can.scale = Vector3.ONE * (0.4 + 1.1 * u * u)
			isr_can.set_instance_shader_parameter("isi", 0.5 + 0.5 * u), 0.0, 1.0, 0.35)
	tw.tween_callback(func():
		var c_l1: Node3D = __cw.get_ref()
		var kok_l1 = __kokw.get_ref()
		var g = pj.gp(q)
		if gorsel:
			_carpma(v, g, uzak, k)
		if is_instance_valid(isr):
			O.surec(isr, 0.35, func(x: float): isr.set_instance_shader_parameter("sonum", x / 0.35))
		# --- oynanış (eski kayıttan birebir)
		LazyFx.g("KatonFXA")._bolt_marks(pj, g + Vector3.UP * 0.5, 1.2, 1.0)
		pj.hit(c_l1, g + Vector3.UP, 3.0, pj.inf(c_l1, ID, 0.45, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 2.0}))
		for n in kok_l1.get_children():
			if n is GPUParticles3D:
				n.emitting = false
				n.reparent(O.sahne())
				n.get_tree().create_timer(0.8).timeout.connect(n.queue_free)
		kok_l1.queue_free())


## Yana açılan kısa taç + köz + küçük dumanlar + kendi yanık izi (suda iz yok, su tepkisi)
static func _carpma(v: Dictionary, g: Vector3, uzak: float, k: int) -> void:
	var F := _boya("top")
	var tac := O.mi(v, "tac", _boya("tac"), {"dalga": 0.05, "salinim": 0.06, "akis": 3.0})
	O.sahne().add_child(tac)
	tac.global_position = g + Vector3.UP * 0.05
	tac.rotation.y = randf() * TAU
	var R := randf_range(2.3, 2.8)
	var l := O.isik(tac, 5.0, 12.0) if k % 3 == 0 else null
	if l:
		l.position = Vector3.UP
	O.surec(tac, 0.6, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var yan := clampf((x - 0.1) / 0.2, 0.0, 1.0)
		tac.scale = Vector3(R * (0.3 + 0.7 * b), R * (0.5 + 0.5 * b) * (1.0 - 0.4 * yan), R * (0.3 + 0.7 * b))
		tac.set_instance_shader_parameter("kivir", 0.3 * yan)
		tac.set_instance_shader_parameter("isi", 1.0 - 0.6 * yan)
		tac.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.38, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	var kk := O.kor(18 if uzak < 15.0 else (8 if uzak < 40.0 else 2), 0.4, Vector3.UP, 65.0, 4.0, 11.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = g + Vector3.UP * 0.5
	kk.get_tree().create_timer(1.0).timeout.connect(kk.queue_free)
	if uzak < 30.0:
		for i in 2:   # perde değil: iki küçük öbek ayrı yönlere dağılır
			var d := O.mi(v, "duman", _boya("is"), {"dalga": 0.04, "salinim": 0.0, "akis": 1.0})
			var yon := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
			var dp := g + Vector3.UP * 0.6 + yon * 0.5
			O.sahne().add_child(d)
			d.global_position = dp
			d.scale = Vector3.ONE * 0.01
			var b0 := randf_range(0.6, 0.9)
			O.surec(d, 0.9, func(x: float):
				var u := clampf((x - 0.12) / 0.78, 0.0, 1.0)
				d.scale = Vector3.ONE * (0.01 if x < 0.12 else b0 * (0.6 + 0.6 * u))
				d.global_position = dp + (Vector3.UP * 1.4 + yon * 1.2) * u
				d.set_instance_shader_parameter("sonum", u * u))
	if not WaterWaves.ground_on_water(g, 2.0, "fire"):
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(4.6, 2.0, 4.6)
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(5.0, 7.0))
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
