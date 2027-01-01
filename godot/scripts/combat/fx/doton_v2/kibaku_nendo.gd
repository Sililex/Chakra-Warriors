extends RefCounted
## Kibaku Nendo v2 (Doton rehberi kart 081, palet K): avuçta hareket kazanan küçük kil kuşlar (ince kırlangıç, çatal kuyruk).
## Oynanış eskisiyle birebir (bakuton_fx_b.kibaku_nendo): nişan yönü bir kez alınır; 0 / 0.18 / 0.36 sn'de üç kuş (atan yoksa çıkmaz),
## yön nişan + (±0.3, 0.25, ±0.3) sapma, hız 18, yarıçap 0.8, ömür 3, güdüm hedef (dönüş 2.5), hasar 0.4 bakuton; çıkış avuç (göğüs önü
## 1.35 m) + 0.5 yukarı. İsabette: 4 m küre hasar 0.6 (merminin vurduklarına ikinci kez değil), eski patlama oyun tarafı (zemine 3.5 m'den
## yakınsa yarık 4.5 m 8→5 sn, sarsıntı 0.6, "boom").
## Görsel: plan/blender/doton/v2/kibaku_nendo.py → data/fx_kibaku_nendo.bin. Avuç kıvrımından kil dili çıkar (el kemiğini izler); her kuş
## ayrıldığı karede avuçtaki topak sıfıra iner (çift görünmez), sonra yeniden kabarır. Kuş önce gövde, sonra kanatlarını açar; ilk güçlü
## kanat vuruşunda ağırlığı kendi kanatlarına geçer. Tetik: kanat açıklığında yassı kabaran top, kuşun kil tüyleri süzülerek düşer.

const ID := "kibaku_nendo"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _blast_side(pj, pos: Vector3, s: float) -> void:
	var g: Vector3 = pj.gp(pos)
	if pos.y - g.y < 3.5 * s:
		_crack_zone(g, 4.5 * s, 8.0)
	pj.shake(0.6 * s)
	Sfx.play("boom", pos)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var avuc := _avuc(pj, c, v)
	var dir: Vector3 = Jutsu._aim(c, t)
	for i in 3:
		pj.get_tree().create_timer(i * 0.18).timeout.connect(func():
			if not is_instance_valid(c):
				return
			if is_instance_valid(avuc):
				avuc.set_meta("ayril", Time.get_ticks_msec())
			var dd := (dir + Vector3(randf_range(-0.3, 0.3), 0.25, randf_range(-0.3, 0.3))).normalized()
			var pr := Projectile.new()
			pr.shooter = c
			pr.vel = dd * 18.0
			pr.radius = 0.8
			pr.life = 3.0
			pr.homing = t
			pr.homing_turn = 2.5
			pr.info = Jutsu._inf(c, ID, 0.4, {"element": "bakuton"})
			var kus := _kus(v)
			pr.add_child(kus)
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				_ucus(kus, yas[0])
			pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
				_patla(pj, v, pos, pr.vel)
				_blast_side(pj, pos, 1.0)
				Combat.hit_sphere(c, pos, 4.0, Jutsu._inf(c, ID, 0.6, {"element": "bakuton"}), pr.hit_list)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = Jutsu._hand(c) + Vector3.UP * 0.5
			pr.look_at(pr.global_position + dd, Vector3.UP if absf(dd.y) < 0.95 else Vector3.RIGHT)
			_ucus(kus, 0.0)
			Sfx.play("step", pr.global_position, 2.4, 0.2))
	Sfx.play("poof", c.global_position, 1.6, 0.35)


## Kuş (-Z ileri): gövde + iki kanat (kök dönme noktası)
static func _kus(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var K := KO.kil()
	var g := O.mi(v, "govde", K)
	g.name = "g"
	kok.add_child(g)
	for s in [1.0, -1.0]:
		var pv := Node3D.new()
		pv.name = "kr" if s > 0 else "ks"
		pv.position = Vector3(0.06 * s, 0.03, -0.03)
		pv.add_child(O.mi(v, "kanat_r" if s > 0 else "kanat_s", K))
		kok.add_child(pv)
	kok.scale = Vector3.ONE * 2.0
	return kok


## Uçuş (her kare): 0-0.1 sn gövde kabarır (kanatlar katlı), 0.1-0.2 kanatlar açılır, 0.2'de ilk güçlü vuruş, sonra çırpış + süzülme
static func _ucus(kus: Node3D, t: float) -> void:
	if not is_instance_valid(kus):
		return
	var g: Node3D = kus.get_node_or_null("g")
	var kr: Node3D = kus.get_node_or_null("kr")
	var ks: Node3D = kus.get_node_or_null("ks")
	var gov := clampf(t / 0.1, 0.0, 1.0)
	var ac := clampf((t - 0.1) / 0.1, 0.0, 1.0)
	if g:
		g.scale = Vector3.ONE * (0.35 + 0.65 * gov * gov * (3.0 - 2.0 * gov))
	var cir := 0.0
	if t < 0.2:
		cir = lerpf(-1.45, 0.55, ac * ac)
	elif t < 0.3:
		cir = lerpf(0.55, -0.7, (t - 0.2) / 0.1)   # ilk güçlü aşağı vuruş: ağırlık kanatlara
	else:
		var f := (t - 0.3) * 19.0
		cir = sin(f) * 0.75 * (0.6 + 0.4 * absf(sin(f * 0.21)))
	for pv in [kr, ks]:
		if pv:
			(pv as Node3D).scale = Vector3.ONE * maxf(0.05, ac)
	if kr:
		kr.rotation.z = cir
	if ks:
		ks.rotation.z = -cir
	if g and t >= 0.3:
		g.position.y = -sin((t - 0.3) * 19.0) * 0.015


## Avuç kıvrımı: el kemiğini izleyen kil dili; her ayrılışta o karede sıfıra iner, sonra yeniden kabarır; son kuştan sonra söner
static func _avuc(pj, c: Node3D, v: Dictionary) -> Node3D:
	var m := O.mi(v, "avuc", KO.kil())
	O.sahne().add_child(m)
	m.global_position = pj.hand_pos(c, true)
	m.set_meta("ayril", -100000)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(m, 0.42, func(x: float):
		var c_g: Node3D = VFX.canli(c_k)
		if not pj.live(c_g):
			m.visible = false
			return
		var son := int(m.get_meta("ayril", -100000))
		var gecen := (Time.get_ticks_msec() - son) / 1000.0
		var k := clampf(gecen / 0.15, 0.0, 1.0) if x < 0.36 else 0.0
		if x < 0.15 and son < 0:
			k = x / 0.15
		m.global_position = pj.hand_pos(c_g, true) + Vector3.UP * 0.06
		m.look_at(m.global_position + c_g.face_dir(), Vector3.UP)
		m.rotate_object_local(Vector3.FORWARD, sin(x * 30.0) * 0.4)
		m.scale = Vector3.ONE * 1.3 * maxf(0.001, k)
		m.visible = k > 0.02)
	return m


## Kanat açıklığında yassı kabaran top + süzülen kil tüyleri + tek gri topak; yerde kurum
static func _patla(pj, v: Dictionary, pos: Vector3, vel: Vector3) -> void:
	var uzak := O.kamera_uzak(pos)
	var ileri := Vector3(vel.x, 0, vel.z)
	ileri = ileri.normalized() if ileri.length() > 0.1 else Vector3.FORWARD
	var pt := O.mi(v, "pat", KO.patlama(), {"dalga": 0.08, "isi": 1.0}, false)
	O.sahne().add_child(pt)
	pt.global_position = pos
	pt.look_at(pos + ileri, Vector3.UP)   # yassı eksen (X) kanat açıklığı yönünde
	var R := 1.2
	var l := O.isik(pt, 4.0, 8.0, Color(1.0, 0.88, 0.62))
	O.surec(pt, 0.6, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * R * (0.15 + 0.85 * buyu + 0.12 * x)
		pt.global_position = pos + Vector3.UP * x * 0.7
		pt.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.06) / 0.3, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.28) / 0.32, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	var yer: float = pj.gp(pos).y
	var n := 12 if uzak < 20.0 else (6 if uzak < 45.0 else 0)
	for i in n:
		var tf := O.mi(v, "tuy%d" % (i % 2), KO.kil())
		O.sahne().add_child(tf)
		tf.global_position = pos + Vector3(randf_range(-0.3, 0.3), randf_range(-0.1, 0.3), randf_range(-0.3, 0.3))
		tf.scale = Vector3.ONE * randf_range(1.6, 2.6)
		var hiz := [Vector3(randf_range(-1, 1), randf_range(0.2, 1.0), randf_range(-1, 1)).normalized() * randf_range(3.0, 6.0)]
		var ev := randf() * TAU
		var on := [0.0]
		var omur := randf_range(1.4, 2.0)
		O.surec(tf, omur, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0] *= 1.0 - 3.0 * dt          # hava direnci: tüy gibi yavaşlar
			hiz[0].y -= 2.2 * dt
			var q: Vector3 = tf.global_position + hiz[0] * dt + Vector3(sin(x * 5.0 + ev), 0, cos(x * 4.0 + ev)) * 0.6 * dt
			q.y = maxf(q.y, yer + 0.02)
			tf.global_position = q
			tf.rotation = Vector3(sin(x * 6.0 + ev) * 0.8, x * 3.0 + ev, cos(x * 5.0 + ev) * 0.6)
			tf.set_instance_shader_parameter("sonum", clampf((x - (omur - 0.45)) / 0.45, 0.0, 1.0)))
	if uzak < 50.0:
		var d := O.mi(v, "duman", KO.duman())
		O.sahne().add_child(d)
		var dp := pos + Vector3.UP * 0.3
		O.surec(d, 1.4, func(x: float):
			var u := clampf((x - 0.15) / 1.25, 0.0, 1.0)
			d.visible = x > 0.15
			d.scale = Vector3.ONE * (0.6 + 0.5 * u)
			d.global_position = dp + Vector3.UP * u * 1.5
			d.set_instance_shader_parameter("sonum", u * u))
	if pos.y - yer < 1.2:
		O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.5, O.YI.YANIK, 6.0)
		var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
		if tex:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = tex
			dc.size = Vector3(3.0, 1.6, 2.0)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = Vector3(pos.x, yer + 0.3, pos.z)
			dc.rotation.y = atan2(-ileri.x, -ileri.z) + PI * 0.5
			var tw := dc.create_tween()
			tw.tween_interval(5.0)
			tw.tween_property(dc, "modulate:a", 0.0, 1.5)
			tw.tween_callback(dc.queue_free)
