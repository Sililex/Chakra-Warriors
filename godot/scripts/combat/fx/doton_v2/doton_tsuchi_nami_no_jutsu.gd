extends RefCounted
## Doton: Tsuchi Nami no Jutsu v2 (Doton rehberi kart 026, palet T): art arda üç toprak kabarması.
## Oynanış eskisiyle birebir (DotonFXD.tsuchi_nami_no_jutsu): meşguliyet 1.0, "hook" pozu, avuç 0.30 sn'de yere; üç cephe 0.24 sn
## aralıkla (0.30 / 0.54 / 0.78), her biri every(0.9, 0.07) ile 1.6 → 13 m yay (±0.85 rad), tepe (1.45 - 0.75k)(1 - 0.18w);
## cephe ±1.1 m içindeki ve ±0.95 rad açıdaki düşmana hasar 0.36 (knock 2, launch 6, heavy, doton, hitstop 0.03) + 2.5 sn yavaşlama,
## üçüncü cephe ayrıca 0.9 sn sersemletir (yere serer). Sarsıntı 0.5.
## Görsel: plan/blender/doton/v2/doton_tsuchi_nami_no_jutsu.py → data/fx_doton_tsuchi_nami_no_jutsu.bin.
##   Her cephe 15 "sirt" diliminden yay: arkada yumuşak yamaç, önde katmanlı dik kesit, dibi gömülü koyu kök; tepe çizgisi ileri yürür.
##   İlk iki dalga hafif yalpalar; üçüncüde tepeden kalın dudak çıkar, sona doğru öne devrilir, iri kesekler kopar, geniş toz.
##   Dilimler her karede zeminin yüksekliğine oturur (yokuşta kök gömülü kalır). Ses: iki hafif vurgu, bir ağır bas.

const ID := "doton_tsuchi_nami_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const N := 15


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	d.y = 0.0
	d = d.normalized()
	pj.anim(c, "hook", 1.2)
	var g0: Vector3 = pj.gp(c.global_position + d * 0.7)
	var cw: WeakRef = weakref(c)
	var slam := func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		O.YI.ekle(g0, 1.6, O.YI.YARIK, 7.0)
		if O.kamera_uzak(g0) < 40.0:
			var z := O.toz(14, 0.4, Vector3.UP, 70.0, 2.0, 5.0, ["D0A274", "90664B"], true, 0.6)
			O.sahne().add_child(z)
			z.global_position = g0 + Vector3.UP * 0.2
			z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)
		pj.shake(0.5)
		Sfx.play("earth", g0, 0.8)
		for w in 3:
			_dalga(pj, cw, v, g0, d, w)
	pj.after(0.3, slam)


static func _dalga(pj, cw: WeakRef, v: Dictionary, g0: Vector3, d: Vector3, w: int) -> void:
	var hitset: Array = []
	var segs: Array = []
	var dudak: Array = []
	var mat := O.tas("T")
	var uzak := O.kamera_uzak(g0 + d * 6.0)
	for j in N:
		var sg := O.mi(v, "sirt", mat, {}, uzak < 45.0)
		O.sahne().add_child(sg)
		sg.global_position = g0 - Vector3.UP * 0.4
		sg.scale = Vector3(0.1, 0.02, 1.0)
		segs.append(sg)
		if w == 2 and j % 2 == 1 and j > 0 and j < N - 1:
			var dk := O.mi(v, "dudak", mat, {}, uzak < 45.0)
			O.sahne().add_child(dk)
			dk.global_position = g0 - Vector3.UP * 2.0
			dk.scale = Vector3.ONE * 0.01
			dudak.append([dk, j])
	for sg in segs:
		pj.free_after(2.5, sg)
	for e in dudak:
		pj.free_after(2.8, e[0])
	var son := {"k": 0.0}
	var front := func(i: int, k: float):
		var c2 = cw.get_ref()
		son["k"] = k
		var r := lerpf(1.6, 13.0, k)
		var crest := (1.45 - k * 0.75) * (1.0 - w * 0.18)
		var sx := r * 1.7 / float(N) * 1.6
		for j in N:
			var sg2: MeshInstance3D = segs[j] if is_instance_valid(segs[j]) else null
			if not is_instance_valid(sg2):
				continue
			var a := lerpf(-0.85, 0.85, float(j) / float(N - 1))
			var dir := d.rotated(Vector3.UP, a)
			var p := g0 + dir * r
			p.y = Game.jutsu_floor_at(p).y - 0.12
			sg2.global_position = p
			var edge := 1.0 - pow(absf(a) / 0.85, 3.0) * 0.55
			var hy := crest * edge * (0.9 + 0.1 * sin(k * 20.0 + j))
			var b := Basis.looking_at(dir, Vector3.UP)
			if w < 2:
				b = b * Basis(Vector3(0, 0, 1), 0.07 * sin(k * 14.0 + j * 0.9 + w))   # hafif yalpa
			sg2.global_basis = b * Basis.from_scale(Vector3(sx, maxf(0.02, hy), 1.0 + 0.15 * crest))
		# üçüncü dalganın dudağı: k 0.45'ten sonra tepeden çıkar, 0.7'den sonra öne devrilir
		for e in dudak:
			var dk: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(dk):
				continue
			var j2: int = e[1]
			var a2 := lerpf(-0.85, 0.85, float(j2) / float(N - 1))
			var dir2 := d.rotated(Vector3.UP, a2)
			var edge2 := 1.0 - pow(absf(a2) / 0.85, 3.0) * 0.55
			var hy2 := crest * edge2 * (0.9 + 0.1 * sin(k * 20.0 + j2))
			var p2 := g0 + dir2 * (r - 0.05 * crest)
			p2.y = Game.jutsu_floor_at(p2).y - 0.12 + hy2 * 0.97
			var cik := clampf((k - 0.45) / 0.15, 0.0, 1.0)
			var dev := clampf((k - 0.7) / 0.3, 0.0, 1.0)
			dk.global_position = p2
			dk.global_basis = Basis.looking_at(dir2, Vector3.UP) * Basis(Vector3.RIGHT, -1.7 * dev * dev) * Basis.from_scale(Vector3(sx * 2.0, hy2, hy2) * maxf(0.01, cik))
		# tepe boyunca az toz; geçtiği yerde otlar ileri yatar
		if uzak < 35.0 and i % 3 == 0:
			var sa := randf_range(-0.8, 0.8)
			var q := g0 + d.rotated(Vector3.UP, sa) * r
			q.y = Game.jutsu_floor_at(q).y + crest * 0.8
			var z := O.toz(3, 0.3, (d.rotated(Vector3.UP, sa) + Vector3.UP).normalized(), 30.0, 2.0, 4.0, ["D0A274", "90664B"], true, 0.5)
			O.sahne().add_child(z)
			z.global_position = q
			z.get_tree().create_timer(0.8).timeout.connect(z.queue_free)
		if i % 4 == 0:
			O.YI.ekle(g0 + d * r, 2.5, O.YI.RUZGAR, 0.7, d, 0.8)
		if c2 == null or not pj.live(c2):
			return
		for e in pj.enemies_near(c2, g0, 14.5):
			if e in hitset:
				continue
			var vv: Vector3 = e.global_position - g0
			vv.y = 0.0
			if absf(vv.length() - r) < 1.1 and absf(d.signed_angle_to(vv.normalized(), Vector3.UP)) < 0.95:
				hitset.append(e)
				e.take_hit(pj.inf(c2, ID, 0.36, {"knock": 2.0, "launch": 6.0, "kind": "heavy", "element": "doton", "hitstop": 0.03}))
				pj.st(e, "slow", 2.5)
				if w == 2:
					pj.st(e, "stun", 0.9)   # üçüncü dalga yere serer
	var done := func():
		for sg3 in segs:
			if is_instance_valid(sg3):
				var m3: MeshInstance3D = sg3
				var b3 := m3.global_basis
				O.surec(m3, 0.35, func(x: float):
					var u := x / 0.35
					m3.global_basis = b3 * Basis.from_scale(Vector3(1.0, maxf(0.05, 1.0 - u * u), 1.0))
					m3.set_instance_shader_parameter("sonum", clampf(u * 1.2 - 0.2, 0.0, 1.0)))
		if w == 2:
			_kirilma(v, g0, d, uzak)
			for e in dudak:
				var dk2: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
				if is_instance_valid(dk2):
					var p3 := dk2.global_position
					O.surec(dk2, 0.5, func(x: float):
						dk2.global_position = p3 - Vector3.UP * 0.6 * x * x
						dk2.set_instance_shader_parameter("sonum", clampf(x / 0.5, 0.0, 1.0)))
	pj.after(w * 0.24, func():
		Sfx.play("earth", g0 + d * 2.0, 1.3 if w < 2 else 0.6, 0.45 if w < 2 else 1.0)   # iki hafif vurgu, bir ağır bas
		pj.every(0.9, 0.07, front, done))


## Son dalganın kırılması: devrilen dudaktan iri kesekler öne düşer, geniş ve alçak toz çıkar (ayak hizasında)
static func _kirilma(v: Dictionary, g0: Vector3, d: Vector3, uzak: float) -> void:
	var e2 := Game.jutsu_floor_at(g0 + d * 13.0)
	var adet := 7 if uzak < 30.0 else 3
	for i in adet:
		var a := randf_range(-0.8, 0.8)
		var p := Game.jutsu_floor_at(g0 + d.rotated(Vector3.UP, a) * 13.0) + Vector3.UP * 0.6
		var ks := O.mi(v, "tas_kesek%d" % (i % 3), O.tas("T"), {}, uzak < 30.0)
		O.sahne().add_child(ks)
		ks.global_position = p
		ks.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var hiz := d.rotated(Vector3.UP, a) * randf_range(2.0, 3.5) + Vector3.UP * randf_range(1.0, 2.5)
		var don := Vector3(randf_range(-6, 6), randf_range(-4, 4), randf_range(-6, 6))
		var yer := p.y - 0.55
		var r0 := ks.rotation
		O.surec(ks, 1.4, func(x: float):
			var q := p + hiz * x + Vector3(0, -7.0 * x * x, 0)
			if q.y < yer:
				q.y = yer
			else:
				ks.rotation = r0 + don * x
			ks.global_position = q
			ks.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.5, 0.0, 1.0)))
	if uzak < 50.0:
		var z := O.toz(24 if uzak < 25.0 else 10, 2.2, d * 1.2 + Vector3.UP * 0.5, 55.0, 2.0, 4.5, ["D0A274", "90664B"], true, 0.9)
		O.sahne().add_child(z)
		z.global_position = e2 + Vector3.UP * 0.4
		z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
