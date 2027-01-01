extends RefCounted
## Fūton: Shinkūha v2 (Fūton rehberi kart 020, palet B): derin nefesten ileri uzanan keskin vakum dalgaları (Danzō).
## Oynanış eskisiyle birebir (futon_fx_d.futon_shinkuha): meşguliyet 0.6, hedef 30 m, yön ağızdan nişan (atışta bir kez),
## üç delici mermi k*0.08 sn arayla aynı noktadan (hız 42, ömür 0.75, yarıçap 1.3, hasar 0.37, savurma 5, ağır, kanama 2.0).
## Görsel: plan/blender/futon/v2/futon_shinkuha.py → data/fx_futon_shinkuha.bin. Mühürden sonra ağza yatay yelpazeden hava
## çekilir; üç dalga aynı yönde katman katman (her biri üç eşit aralıklı ince cephe, yanlar geriye incelir), baş savrulmaz;
## hedef geçişinde yalnız temas kesimi parlar, dalga ilerlemeyi sürdürür; ilk dalga altındaki zemini süpürür.

const ID := "futon_shinkuha"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


## Mühürden sonra, salınımdan önceki son 0.3 sn: derin nefes (hava ağza çekilir), uzun soluk sesi
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	var h := {"c": c}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	pj.after(maxf(0.0, rt - 0.3), func():
		var c0 = Y.al(h, "c")
		if c0 == null or not pj.live(c0) or v.is_empty():
			return
		Sfx.play("wind", c0.global_position, 0.4, 0.5)
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		var m := O.mi(v, "nefes", O.akim("B"), {"yuru": 0.0, "akis": 8.0, "bosluk": 0.35})
		kok.add_child(m)
		kok.global_position = pj._mouth_pos(c0)
		O.surec(kok, 0.3, func(x: float):
			var cc = Y.al(h, "c")
			if cc:
				kok.global_position = pj._mouth_pos(cc)
				Y.yonle(kok, cc.face_dir())
			m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.2 * 1.1))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.08, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 30.0)
	var from = pj._mouth_pos(c)
	var d = pj.aim_at(c, tt, from)
	Y.mercek(from + d * 0.5, 1.0, 0.12, 1.3)
	var h := {"c": c}
	for k in 3:
		pj.after(k * 0.08, func():
			var cc = Y.al(h, "c")
			if cc == null or not pj.live(cc):
				return
			var kok := _dalga(v, k)
			var pr = pj.shot(cc, from, d, 42.0, kok, pj.inf(cc, ID, 0.37, {"knock": 5.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0}), null, true, 0.75)
			pr.radius = 1.3
			pr.on_hit = func(at: Vector3, hedef) -> void:
				if is_instance_valid(hedef):
					_kesim(v, at, d)
			if k == 0:
				_supur(pr, d)
			Sfx.play("whoosh", from, 1.3 + 0.2 * k, 0.6))
	Sfx.play("wind", from, 0.9)


## Dalga (-Z ileri): üç katmanlı cephe; ortadan uçlara ilk 3 karede açılır, uçları kısa salınır; ömür sonunda kesik söner
static func _dalga(v: Dictionary, k: int) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var m := O.mi(v, "cephe", O.akim("B"), {"yuru": 0.0, "akis": 10.0, "bosluk": 0.12, "salinim": 0.04})
	kok.add_child(m)
	var olc := 1.0 + 0.17 * k
	O.surec(m, 1.4, func(x: float):
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.05 * 2.0))
		var e := minf(1.0, x / 0.12)
		m.scale = Vector3(olc * (0.35 + 0.65 * e), olc, olc * (0.6 + 0.4 * e))
		m.set_instance_shader_parameter("sonum", clampf((x - 1.15) / 0.25, 0.0, 1.0)))
	return kok


## Temas kesimi: yalnız geçilen hedefte kısa parlak yarık (dalganın düzleminde), 0.3 sn
static func _kesim(v: Dictionary, at: Vector3, d: Vector3) -> void:
	Sfx.play("whoosh", at, 2.1, 0.45)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at - d * 0.25
	Y.yonle(n, d)
	var m := O.mi(v, "kesim", O.akim("B"), {"yuru": 0.0, "akis": 4.0, "bosluk": 0.0})
	m.rotation.z = randf_range(-0.5, 0.5)
	n.add_child(m)
	O.surec(n, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.04 * 2.0))
		m.scale = Vector3.ONE * (1.0 + 0.5 * minf(1.0, x / 0.08))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.18, 0.0, 1.0)))


## İlk dalga: altındaki zemin süpürülür (yalnız yere yakınken; havada / kapalıda hiçbir şey)
static func _supur(pr, d: Vector3) -> void:
	var yas := [0.0]
	pr.on_tick = func(p, dt: float) -> void:
		yas[0] += dt
		if yas[0] > 0.08:
			yas[0] = 0.0
			Y.tepki(p.global_position, d, 1.8, 0.35, 2.4)
