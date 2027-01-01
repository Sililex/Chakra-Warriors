extends RefCounted
## Fūton rehberi kart 078 · Kaze Gaeshi v2: kısa bir an rüzgârı dinler, gelen Fūton'u yutup sahibine kasırga olarak çevirir.
## Oynanış eskisiyle birebir (futon_g7.kaze_gaeshi): pencere 0.9 sn, menzil 16, meşguliyet 1.2, "cast" 1.0, Temari yelpazesi elde 1.5 sn;
## 1/30 sn'de bir tarama: düşman, Fūton etiketli, en çok 6 m uzaktaki mermi yok edilir ve sayılır; ilk yakalamada (ya da pencere sonunda)
## salım: "slash_b" 1.4, sarsıntı 0.2 + 0.12 * n, hasar 0.45 + 0.55 * n (n en çok 3), ileri 1.8 + k * 2.9 m'de beş 2.5 m küre
## (knock 9, launch 3, heavy, fuuton, hitstop 0.05; aynı hedef bir kez).
## Görsel: plan/blender/futon/v2/kaze_gaeshi.py → data/fx_kaze_gaeshi.bin. Hazırda yalnız ince dinleme halkası; GERÇEK yakalamada mermiden gövde
## önüne burulan lif + yakalama sayısıyla büyüyen düğüm (yabancı elementte hiçbir şey); salımda kısa ters spiral ileri açılır, tek kasırga
## uzanır. Karşılıksız bitişte halka kopar, düğüm yok, kasırga ince ve kısa.

const ID := "kaze_gaeshi"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var W = 0.9
	var d: Vector3 = pj._face(c, pj.tg(c, t, 16.0))
	pj.busy(c, W + 0.3)
	pj.anim(c, "cast", 1.0)
	var m = c.get("model")
	if m != null and m.has_method("hold_temp"):
		m.hold_temp("temari_ogi_3", W + 0.6, "Right", 1.0)
	var s = {"n": 0, "done": false}
	var cw = weakref(c)
	# görsel düğümler tutucuda (gecikmeli işlerde doğrudan yakalanmaz)
	var hv := {"halka": null, "dugum": null}
	var hl := O.mi(v, "dinle", O.akim("V"), {"akis": 3.0, "bosluk": 0.35, "yuru": 0.0})
	c.add_child(hl)
	hl.position = Vector3(0, 1.0, 0)
	hl.scale = Vector3.ONE * 1.15
	hv["halka"] = hl
	O.surec(hl, W + 0.4, func(x: float):
		hl.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.1)
		hl.rotation.y = 1.5 * x
		if bool(s["done"]) or x > W:
			if not hv.has("t0"):
				hv["t0"] = x
			hl.set_instance_shader_parameter("sonum", clampf((x - float(hv["t0"])) / 0.3, 0.0, 1.0)))
	var release = func() -> void:
		var cc = cw.get_ref()
		if bool(s["done"]) or cc == null or not pj.live(cc):
			return
		s["done"] = true
		var o: Vector3 = pj.gp(cc.global_position)
		pj.anim(cc, "slash_b", 1.4)
		var nn = mini(int(s["n"]), 3)
		_salim(v, hv, cc.global_position + Vector3.UP * 1.2 + d * 0.8, o, d, nn)
		Sfx.play("wind", o, 0.8, 0.9)
		pj.shake(0.2 + 0.12 * nn)
		var mul = 0.45 + 0.55 * nn
		var done = []
		for k in 5:
			done.append_array(pj.hit(cc, o + Vector3.UP * 1.2 + d * (1.8 + k * 2.9), 2.5, pj.inf(cc, ID, mul, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), done))
	pj.every(W, 1.0 / 30.0, func(_i, _k):
		var cc = cw.get_ref()
		if bool(s["done"]) or cc == null or not pj.live(cc):
			return
		for n in cc.get_tree().current_scene.get_children():
			if not (n is Projectile) or n.dead or n.shooter == cc or not is_instance_valid(n.shooter) or not Combat.hostile(cc, n.shooter):
				continue
			if str((n.info as Dictionary).get("element", "")) != "fuuton" or n.global_position.distance_to(cc.global_position) > 6.0:
				continue
			_yakala(v, hv, n.global_position, cc.global_position + Vector3.UP * 1.2 + d * 0.8, d, int(s["n"]) + 1)
			n.queue_free()   # kanon: gelen rüzgâr boşa çıkar, gücü kasırgaya katılır
			s["n"] += 1
		if int(s["n"]) > 0:
			release.call(), release)
	Sfx.play("wind", c.global_position, 1.6, 0.2)   # kısa sessizlik: yalnız ince bir hışırtı


## Gerçek yakalama: mermiden düğüme burulan lif; düğüm yakalama sayısıyla büyür
static func _yakala(v: Dictionary, hv: Dictionary, from: Vector3, to: Vector3, d: Vector3, n: int) -> void:
	var m := O.mi(v, "yakala", O.akim("V"), {"akis": 10.0, "bosluk": 0.15, "yuru": 0.0})
	O.sahne().add_child(m)
	var ax := to - from
	var L := maxf(0.3, ax.length())
	var y := ax / L
	var up := Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT
	var x := up.cross(y).normalized()
	var z := x.cross(y).normalized()
	# model ekseni Blender +Y → Godot -Z: yerel -Z ekseni lif boyunca
	m.global_transform = Transform3D(Basis(x * L * 0.6, z * L * 0.6, -y * L), from)
	O.surec(m, 0.3, func(t: float):
		m.set_instance_shader_parameter("yuru", clampf(t / 0.12, 0.0, 1.0) * 1.1)
		m.set_instance_shader_parameter("sonum", clampf((t - 0.15) / 0.15, 0.0, 1.0)))
	var dg = hv["dugum"]
	if not is_instance_valid(dg):
		dg = O.mi(v, "dugum", O.akim("V"), {"akis": 7.0, "bosluk": 0.2})
		O.sahne().add_child(dg)
		dg.global_position = to
		dg.look_at(to + d, Vector3.UP)
		hv["dugum"] = dg
		O.surec(dg, 1.2, func(t: float):
			dg.rotation.z = 12.0 * t
			dg.set_instance_shader_parameter("salinim", 0.02))
	dg.scale = Vector3.ONE * (0.22 + 0.1 * mini(n, 3))
	Sfx.play("wind", from, 1.3, 0.5)   # emiş


## Salım: düğümden kısa ters spiral ileri açılır, ardından tek kasırga ileri uzanır; yolda rüzgâr izi
static func _salim(v: Dictionary, hv: Dictionary, at: Vector3, o: Vector3, d: Vector3, nn: int) -> void:
	var sc := 0.7 + 0.15 * nn
	var dg = hv["dugum"]
	if is_instance_valid(dg):
		dg.queue_free()
	var hl = hv["halka"]
	if is_instance_valid(hl) and nn == 0:
		hl.set_instance_shader_parameter("bosluk", 0.8)   # karşılıksız: halka kopar
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + d, Vector3.UP)
	var tr := O.mi(v, "ters", O.akim("V"), {"akis": 8.0, "bosluk": 0.15, "yuru": 0.0})
	kok.add_child(tr)
	var ks := O.mi(v, "kasirga", O.akim("V"), {"akis": 9.0, "bosluk": 0.3 if nn > 0 else 0.55, "yuru": 0.0, "salinim": 0.01})
	kok.add_child(ks)
	var R := 14.0
	O.surec(kok, 0.95, func(x: float):
		var a := clampf(x / 0.15, 0.0, 1.0)
		tr.scale = Vector3.ONE * lerpf(0.3, 1.6, a) * sc
		tr.rotation.z = 6.0 * x
		tr.set_instance_shader_parameter("yuru", a * 1.1)
		tr.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.25, 0.0, 1.0))
		var b := clampf((x - 0.05) / 0.3, 0.0, 1.0)
		ks.scale = Vector3(R * sc, R * sc, R)
		ks.rotation.z = -9.0 * x
		ks.set_instance_shader_parameter("yuru", (1.0 - pow(1.0 - b, 2.0)) * 1.1)
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.4, 0.0, 1.0)))
	var yon := _yatay(d)
	for k in 4:
		var p: Vector3 = FutonLib.floor_at(o + d * (2.0 + k * 3.5))
		if absf(p.y - o.y) < 3.0:
			O.YI.ekle(p, 2.2 * sc, O.YI.RUZGAR, 1.0, yon, 1.0)
	if O.kamera_uzak(o) < 45.0:
		var gc: Color = FutonLib.ground_col(o)
		var toz := O.zerre(10 + 6 * nn, 1.5, yon + Vector3.UP * 0.5, 30.0, 6.0, 12.0, [gc, gc.darkened(0.35)])
		O.sahne().add_child(toz)
		toz.global_position = o + d * 2.0 + Vector3.UP * 0.3
		toz.get_tree().create_timer(1.4).timeout.connect(toz.queue_free)
