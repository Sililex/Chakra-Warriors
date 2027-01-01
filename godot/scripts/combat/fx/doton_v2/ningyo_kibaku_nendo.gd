extends RefCounted
## Ningyō Kibaku Nendo v2 (Doton rehberi kart 087, palet K): küçük eklemli kil bebekler koşup patlar.
## Oynanış eskisiyle birebir (bakuton_fx_b.ningyo_kibaku_nendo): meşguliyet 0.7, hedef 24 m; 0.2 + k*0.15 sn'de üç bebek, çıkış 1 m önde
## (yan aralık 0.8) zemin + 0.4, yön düz (y = 0), hız 14, güdümlü (dönüş 4), ömür 2.5, hasar 0.9, savurma 12, kaldırma 5, ağır.
## İsabette eski patlama oyun tarafı (s 1.3): zemine 4.55 m'den yakınsa yarık 5.85 m (8→5 sn), sarsıntı 0.78, "boom".
## Görsel: plan/blender/doton/v2/ningyo_kibaku_nendo.py → data/fx_ningyo_kibaku_nendo.bin. Bebek avuç hizasında iri baş + kısa gövdeyle
## şekillenir (sol el), yere iner ve kısa adımlarla koşar: kalça / diz, omuz / dirsek ayrı bükülür, baş adımı hafif gecikmeyle izler.
## Her bebek kendi tetik anında yüzeyini açıp siler (yakındakiler erken kaybolmaz): yuvarlak kabaran top, kopan baş / kol / bacak
## savrulur, ayak hizasında alçak halka, kurum.

const ID := "ningyo_kibaku_nendo"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")
const GOZ := ["2A2626", "1A1717", "0E0C0C"]
const ADIM := 12.0   # adım evresi (rad/sn): eski zıplama sıklığıyla aynı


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
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 24.0)
	for k in 3:
		# avuçta şekillenme (salınımdan önce, sol el; ilk bebek 0.2 sn önce başlar)
		pj.after(k * 0.15, func():
			if pj.live(c):
				_avuc(pj, c, v, 0.2))
		pj.after(0.2 + k * 0.15, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.0 + c.face_dir().cross(Vector3.UP) * (k - 1) * 0.8) + Vector3.UP * 0.4
			var dir: Vector3 = pj.aim_at(c, tt, from)
			dir.y = 0
			var rig := Node3D.new()
			var d := _bebek(v)
			rig.add_child(d)
			var pr = pj.shot(c, from, dir.normalized(), 14.0, rig, pj.inf(c, ID, 0.9, {"knock": 12.0, "launch": 5.0, "kind": "heavy", "element": "bakuton"}), tt, false, 2.5, func(p, _h):
				_pop(pj, v, p, d)
				_blast_side(pj, p, 1.3))
			pr.homing_turn = 4.0
			var age := [0.0, 0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				age[0] += dt
				_kos(d, age, dt)
			_kos(d, age, 0.0)
			Sfx.play("click", from, 2.0, 0.3))
	Sfx.play("th_clay", c.global_position, 1.3, 0.5)


## Bebek iskeleti (-Z ileri, kalça kökte; ayak tabanı -0.41): gövde, baş(+gözler), iki kol (omuz → dirsek), iki bacak (kalça → diz)
static func _bebek(v: Dictionary) -> Node3D:
	var K := KO.kil()
	var d := Node3D.new()
	d.add_child(O.mi(v, "govde", K))
	var bas := Node3D.new()
	bas.name = "bas"
	bas.position = Vector3(0, 0.22, 0)
	bas.add_child(O.mi(v, "bas", K))
	bas.add_child(O.mi(v, "goz", O.tas(GOZ), {}, false))
	d.add_child(bas)
	for s in [1, -1]:
		var ku := Node3D.new()
		ku.name = "ku%d" % s
		ku.position = Vector3(0.13 * s, 0.2, 0)
		ku.add_child(O.mi(v, "kol_ust", K))
		var ka := Node3D.new()
		ka.name = "ka"
		ka.position = Vector3(0, -0.12, 0)
		ka.add_child(O.mi(v, "kol_alt", K))
		ku.add_child(ka)
		d.add_child(ku)
		var bu := Node3D.new()
		bu.name = "bu%d" % s
		bu.position = Vector3(0.06 * s, 0.0, 0)
		bu.add_child(O.mi(v, "bacak_ust", K))
		var ba := Node3D.new()
		ba.name = "ba"
		ba.position = Vector3(0, -0.18, 0)
		ba.add_child(O.mi(v, "bacak_alt", K))
		bu.add_child(ba)
		d.add_child(bu)
	d.scale = Vector3.ONE * 1.15
	return d


## Koşu (her kare): kısa adım, kalça / diz ve omuz / dirsek ayrı; baş hafif gecikmeli (yumuşatılmış eğim) — age = [süre, baş eğimi]
static func _kos(d: Node3D, age: Array, dt: float) -> void:
	if not is_instance_valid(d):
		return
	var t: float = age[0]
	var dog := clampf(t / 0.12, 0.0, 1.0)       # ilk 0.12 sn: avuçtan inen bebek açılır
	var f := t * ADIM
	d.position.y = absf(sin(f)) * 0.1 * dog
	for s in [1, -1]:
		var faz := f + (0.0 if s == 1 else PI)
		var bu: Node3D = d.get_node_or_null("bu%d" % s)
		var ku: Node3D = d.get_node_or_null("ku%d" % s)
		if bu:
			bu.rotation.x = sin(faz) * 0.75 * dog
			(bu.get_node("ba") as Node3D).rotation.x = -(0.25 + 0.75 * maxf(0.0, -cos(faz))) * dog
		if ku:
			ku.rotation.x = -sin(faz) * 0.7 * dog
			ku.rotation.z = 0.25 * s * dog
			(ku.get_node("ka") as Node3D).rotation.x = (0.6 + 0.35 * maxf(0.0, sin(faz))) * dog
	var bas: Node3D = d.get_node_or_null("bas")
	if bas:
		var hedef := -0.18 + 0.16 * sin(f - 0.6)     # baş öne düşük; adımı ~0.05 sn geriden izler
		age[1] = lerpf(float(age[1]), hedef, clampf(dt * 14.0, 0.0, 1.0)) if dt > 0.0 else hedef
		bas.rotation.x = float(age[1]) * dog
	d.scale = Vector3.ONE * 1.15 * (0.4 + 0.6 * dog)


## Avuçta şekillenme (sol el): iri baş + kısa gövde kabarır, uzuvlar gövdeye yapışık; süre sonunda (salınım karesi) silinir
static func _avuc(pj, c: Node3D, v: Dictionary, sure: float) -> void:
	var d := _bebek(v)
	O.sahne().add_child(d)
	for n in ["ku1", "ku-1", "bu1", "bu-1"]:
		(d.get_node(n) as Node3D).scale = Vector3.ONE * 0.4
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(d, sure, func(x: float):
		var c_g: Node3D = VFX.canli(c_k)
		if not pj.live(c_g):
			d.visible = false
			return
		var u := clampf(x / sure, 0.0, 1.0)
		d.global_position = pj.hand_pos(c_g, false) + Vector3.UP * 0.18
		d.look_at(d.global_position + c_g.face_dir(), Vector3.UP)
		d.scale = Vector3.ONE * 0.45 * (0.2 + 0.8 * u * u * (3.0 - 2.0 * u))
		for n in ["ku1", "ku-1", "bu1", "bu-1"]:
			(d.get_node(n) as Node3D).scale = Vector3.ONE * (0.4 + 0.6 * u)
		if x >= sure - 0.02:
			d.visible = false)


## Tetik: bebeğin yüzeyi açılıp silinir, yuvarlak kabaran top, kopan uzuvlar savrulur, ayak hizasında alçak halka
static func _pop(pj, v: Dictionary, p: Vector3, d: Node3D) -> void:
	var uzak := O.kamera_uzak(p)
	var yer: float = pj.gp(p).y
	# uzuvlar: bebeğin o anki pozundan kopar
	if is_instance_valid(d) and uzak < 45.0:
		for nm in ["bas", "ku1", "ku-1", "bu1", "bu-1"]:
			var src: Node3D = d.get_node_or_null(nm)
			if src == null:
				continue
			var tr := src.global_transform
			var kopya := Node3D.new()
			O.sahne().add_child(kopya)
			kopya.global_transform = tr
			for m in src.find_children("*", "MeshInstance3D", true, false):
				var mm := (m as MeshInstance3D).duplicate() as MeshInstance3D
				kopya.add_child(mm)
				mm.global_transform = (m as MeshInstance3D).global_transform
			var a := randf() * TAU
			var hiz := [Vector3(cos(a) * randf_range(3.0, 5.0), randf_range(5.0, 8.0), sin(a) * randf_range(3.0, 5.0))]
			var don := Vector3(randf_range(-10, 10), randf_range(-10, 10), randf_range(-10, 10))
			var on := [0.0]
			var omur := randf_range(1.0, 1.3)
			var ms := kopya.find_children("*", "MeshInstance3D", true, false)
			O.surec(kopya, omur, func(x: float):
				var dt: float = x - float(on[0])
				on[0] = x
				hiz[0].y -= 18.0 * dt
				var q: Vector3 = kopya.global_position + hiz[0] * dt
				if q.y < yer + 0.05:
					q.y = yer + 0.05
					hiz[0] = Vector3(hiz[0].x * 0.4, absf(hiz[0].y) * 0.25, hiz[0].z * 0.4)
				kopya.global_position = q
				kopya.rotation += don * dt
				for m in ms:
					(m as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - (omur - 0.35)) / 0.35, 0.0, 1.0)))
	# yuvarlak kabaran top
	var R := 1.6
	var pt := O.mi(v, "pat", KO.patlama(), {"dalga": 0.1, "isi": 1.0}, false)
	O.sahne().add_child(pt)
	pt.global_position = p
	pt.rotation.y = randf() * TAU
	var l := O.isik(pt, 4.0, 9.0, Color(1.0, 0.85, 0.6))
	O.surec(pt, 0.65, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.09, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * R * (0.15 + 0.85 * buyu + 0.1 * x)
		pt.global_position = p + Vector3.UP * x
		pt.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.07) / 0.33, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.32) / 0.33, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	if p.y - yer < 2.0:
		var h := O.mi(v, "halka", KO.patlama(), {"dalga": 0.04, "isi": 0.9}, false)
		O.sahne().add_child(h)
		h.global_position = Vector3(p.x, yer + 0.08, p.z)
		O.surec(h, 0.5, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.45, 0.0, 1.0), 2.0)
			h.scale = Vector3(0.4 + 2.8 * u, 1.0 - 0.5 * u, 0.4 + 2.8 * u)
			h.set_instance_shader_parameter("isi", 0.9 - 0.9 * clampf(x / 0.35, 0.0, 1.0))
			h.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
		O.YI.ekle(Vector3(p.x, yer, p.z), 1.6, O.YI.YANIK, 6.0)
		O.YI.ekle(Vector3(p.x, yer, p.z), 3.2, O.YI.RUZGAR, 0.6, Vector3.ZERO, 1.0)
		var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
		if tex:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = tex
			dc.size = Vector3(2.8, 1.6, 2.8)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = Vector3(p.x, yer + 0.3, p.z)
			dc.rotation.y = randf() * TAU
			var tw := dc.create_tween()
			tw.tween_interval(5.0)
			tw.tween_property(dc, "modulate:a", 0.0, 1.5)
			tw.tween_callback(dc.queue_free)
	if uzak < 50.0:
		var dm := O.mi(v, "duman", KO.duman())
		O.sahne().add_child(dm)
		var dp := p + Vector3.UP * 0.4
		O.surec(dm, 1.3, func(x: float):
			var u := clampf((x - 0.15) / 1.15, 0.0, 1.0)
			dm.visible = x > 0.15
			dm.scale = Vector3.ONE * (0.6 + 0.5 * u)
			dm.global_position = dp + Vector3.UP * u * 1.4
			dm.set_instance_shader_parameter("sonum", u * u))
