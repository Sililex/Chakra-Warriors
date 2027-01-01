extends RefCounted
## Suiton: Ameshikō v2 (Suiton rehberi kart 033, palet D): dört dalıcıdan minik köpekbalığı yağmuruna.
## Oynanış eskisiyle birebir (suiton_g18.ameshiko + _kopek): meşguliyet 1.2, hedef 24 m, "hook" hareketi; 0.3 sn'de 1.1 m önde sütun
## (savaş suyu 3 m³; 2.2 m içindekiler çarpan 0.35, kaldırma 7); 0.75 sn'de 9.5 m yükseklikten 0.14 sn arayla dört köpekbalığı
## (boy 1.3, hız 27, çarpan 0.95, güdüm canlı hedefe, yarıçap 0.715); her çarpışta 0.1 + j × 0.06 sn'de beş minik köpekbalığı
## (boy 0.32, hız 20, çarpan 0.14, yarıçap 0.45). Kanama 1.5 / 0.5.
## Görsel: plan/blender/suiton/v2/suiton_ameshiko.py → data/fx_suiton_ameshiko.bin. Avucun vurduğu yerde taç kabarır, tek fıskiye
## göğe yükselir ve tepede dört kola ayrılır; dalıcılar tepede burnu dışa dönük doğar, kıvrılıp burnunu hedefe çevirir;
## dağılınca damla boyu köpekbalıkları (sırt ve kuyruk çentikli) yağar; her dalışta dar dik taç, minikte küçük sıçrama.

const ID := "suiton_ameshiko"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")


static func _kopek(pj, c: Node3D, from: Vector3, dir: Vector3, s: float, speed: float, mul: float, homing: Node3D = null, extra := {}, on_hit := Callable()) -> void:
	var v := O.yukle(ID)
	var info = {"knock": 6.0 * s, "kind": "heavy", "element": "suiton", "bleed": 1.5}
	info.merge(extra, true)
	var kok := _govde(v, s, dir)
	var pr = pj.shot(c, from, dir, speed, kok, pj.inf(c, ID, mul, info), homing, false, 3.0, func(p, h):
		_carp(v, p, dir, s)
		if on_hit.is_valid():
			on_hit.call(p, h))
	if pr:
		pr.radius = maxf(0.45, s * 0.55)
		var yas := [0.0]
		pr.on_tick = func(_p, dt: float) -> void:
			yas[0] += dt
			_yuz(kok, yas[0], s)


## Gövde: kök (-Z ileri). Büyükte: gövde + savrulan kuyruk + damla izi; minikte tek damla gövde
static func _govde(v: Dictionary, s: float, dir: Vector3) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	if s >= 0.5:
		g.add_child(S.mi(v, "kopek", "D", {"akis": 2.2, "dalga": 0.03, "salinim": 0.03}))
		var kp := Node3D.new()
		kp.name = "k"
		kp.position = Vector3(0, 0.0, 1.0)
		g.add_child(kp)
		kp.add_child(S.mi(v, "kuyruk_k", "D", {"akis": 2.5, "dalga": 0.03}))
		var r: Array = O.AILE["D"]
		var iz := O.damla(10, 0.25 * s, Vector3(0, 0.4, 1), 35.0, 1.0, 3.0, [r[2], r[1]], false)   # ayrı kök: damla izi
		iz.position = Vector3(0, 0, 1.4 * s)
		kok.add_child(iz)
		# tepede burnu dışa / yukarı dönük doğar, 0.18 sn'de dalış yönüne kıvrılır
		g.rotation.x = deg_to_rad(65.0)
	else:
		g.add_child(S.mi(v, "sert_minik", "D", {"akis": 1.5, "dalga": 0.0, "kopuk": 1.0}))
		g.rotation.x = deg_to_rad(25.0)
	g.scale = Vector3.ONE * s * 0.2
	return kok


static func _yuz(kok: Node3D, t: float, s: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var buy := S.ease_out(t / (0.12 if s >= 0.5 else 0.06))
	g.scale = Vector3.ONE * s * lerpf(0.2, 1.0, buy)
	g.rotation.x = deg_to_rad((65.0 if s >= 0.5 else 25.0) * (1.0 - S.ease_out(t / 0.18)))
	g.rotation.z = sin(t * 9.0) * 0.08
	var kp: Node3D = g.get_node_or_null("k")
	if kp:
		kp.rotation.y = sin(t * 11.0) * 0.45


## Dalış sıçraması: büyükte dar dik taç + damla + çimen yatar, minikte küçük sıçrama
static func _carp(v: Dictionary, p: Vector3, dir: Vector3, s: float) -> void:
	if v.is_empty():
		return
	var gy: float = Game.jutsu_floor_at(p).y
	var yerde := p.y - gy < 1.5
	var at := Vector3(p.x, gy, p.z) if yerde else p
	var uzak := O.kamera_uzak(at)
	var buyuk := s >= 0.5
	if not buyuk and uzak > 45.0:
		return
	var n := S.parca(at, S.duz(dir))
	if not yerde:
		S.yonelt(n, -dir)
		n.rotate_object_local(Vector3.RIGHT, -PI / 2.0)
	var m := S.mi(v, "carp" if buyuk else "sert_cit", "D", {"akis": 2.4, "dalga": 0.05, "salinim": 0.05, "kopuk": 1.0})
	n.add_child(m)
	var ol := maxf(0.35, s) * (1.0 if buyuk else 2.2)
	var sure := 0.75 if buyuk else 0.4
	n.tik = func(x: S.Parca, _dt: float) -> void:
		var a := S.ease_out(x.t / (sure * 0.3))
		var son := clampf((x.t - sure * 0.4) / (sure * 0.6), 0.0, 1.0)
		m.scale = Vector3(ol * (0.5 + 0.5 * a + 0.25 * son), maxf(0.03, ol * a * (1.0 - 0.5 * son)), ol * (0.5 + 0.5 * a + 0.25 * son))
		m.set_instance_shader_parameter("sonum", son)
	n.omur = sure
	n.sonme = 0.01
	if buyuk:
		S.damla(at + Vector3.UP * 0.3, 22, 0.5, Vector3.UP, 45.0, 4.0, 9.0, "D")
		if yerde:
			O.YI.ekle(at, 2.0, O.YI.SU, 4.0, Vector3.ZERO, 0.8)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	pj.anim(c, "hook", 1.2)
	var g0 = pj.gp(c.global_position + d * 1.1)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.after(0.3, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if not v.is_empty():
			_sutun(v, g0, d)
		SavasSuyu.bas(g0, 3.0)
		Sfx.play("water", g0, 0.8)
		for e in pj.enemies_near(cc, g0, 2.2):   # yükselen su da çarpar
			e.take_hit(pj.inf(cc, ID, 0.35, {"knock": 3.0, "launch": 7.0, "kind": "heavy", "element": "suiton"})))
	pj.after(0.75, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var aimp: Vector3 = pj.gp(cc.global_position + d * 9.0)
		for k in 4:
			var from = g0 + Vector3.UP * 9.5 + side * (k - 1.5) * 1.7 + d * (k % 2) * 1.2
			pj.after(k * 0.14, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				var x2 = tw.get_ref() if tw else null
				var okx = x2 != null and pj.live(x2)
				var to: Vector3 = (x2.global_position + Vector3.UP * 0.9) if okx else aimp + Vector3.UP * 0.5
				_kopek(pj, c2, from, (to - from).normalized(), 1.3, 27.0, 0.95, x2 if okx else null, {"knock": 4.0, "launch": -6.0, "hitstop": 0.05}, func(p, _h):
					var c3 = cw.get_ref()
					if c3 == null or not pj.live(c3):
						return
					for j in 5:   # damla boyu köpekbalıkları yağar
						var off = Vector3(randf_range(-2.2, 2.2), 0, randf_range(-2.2, 2.2))
						var f2: Vector3 = p + Vector3.UP * randf_range(4.0, 6.0) + off * 0.6
						pj.after(0.1 + j * 0.06, func():
							var c4 = cw.get_ref()
							if c4 != null and pj.live(c4):
								_kopek(pj, c4, f2, (p + off - f2).normalized(), 0.32, 20.0, 0.14, null, {"knock": 0.0, "bleed": 0.5, "kind": "light"})
								if j == 0:
									Sfx.play("water", f2, 2.0, 0.25)))   # ince yağmur
				Sfx.play("water", from, 1.4, 0.5)))


## Sütun: 0.3 sn'de yükselir, tepede dört kol açılır; dalıcılar çıkınca (0.75 + 0.42) tepeden çözülerek çöker. Dipte taç kabarır.
static func _sutun(v: Dictionary, g0: Vector3, d: Vector3) -> void:
	var p := S.parca(g0, d)
	var m := S.mi(v, "sutun", "D", {"akis": -3.5, "dalga": 0.06, "salinim": 0.1, "kopuk": 1.0})
	p.add_child(m)
	var dp := S.mi(v, "dip", "D", {"akis": 2.0, "dalga": 0.05, "kopuk": 1.0})
	p.add_child(dp)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var x := n.t
		var yuk := S.ease_out(x / 0.3)
		var dus := clampf((x - 0.95) / 0.55, 0.0, 1.0)
		m.scale = Vector3(lerpf(0.5, 1.0, yuk) * (1.0 + 0.3 * dus), maxf(0.02, yuk * (1.0 - 0.35 * dus)), lerpf(0.5, 1.0, yuk) * (1.0 + 0.3 * dus))
		m.set_instance_shader_parameter("sonum", dus)
		var a := S.ease_out(x / 0.18)
		var ds := clampf((x - 0.35) / 0.5, 0.0, 1.0)
		dp.scale = Vector3(0.4 + 0.7 * a + 0.3 * ds, maxf(0.03, a * (1.0 - 0.6 * ds)), 0.4 + 0.7 * a + 0.3 * ds)
		dp.set_instance_shader_parameter("sonum", ds)
	p.omur = 1.5
	p.sonme = 0.01
	S.damla(g0 + Vector3.UP * 0.4, 30, 0.8, Vector3.UP, 40.0, 4.0, 9.0, "D")
	S.islak(v, "islak", g0, Vector2.ONE * 4.0, 5.0)
