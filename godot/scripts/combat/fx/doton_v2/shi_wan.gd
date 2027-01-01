extends RefCounted
## Shī Wan (C1) v2 (Doton rehberi kart 076, palet K): çevik kil örümcekleri ve küçük kuşlar.
## Oynanış eskisiyle birebir (bakuton_fx_a.shi_wan): meşguliyet 0.7, hedef 26 m, çıkış sağ el (atış anındaki yer) + 0.3 m yukarı;
## 0.15 + k*0.12 sn'de dört figür (1. ve 3. örümcek, 0. ve 2. kuş; eskiden 3. böcekti — kart: örümcek + kuş), hız 18, nişan + 0.25 yukarı,
## güdümlü (dönüş 5), ömür 2.5, hasar 0.7, savurma 10, kaldırma 4, ağır. İsabette eski patlamanın oyun tarafı: zemine 3.85 m'den yakınsa
## yarık zemin (4.95 m, 8 sn → 5 sn), sarsıntı 0.66, "boom".
## Görsel: plan/blender/doton/v2/shi_wan.py → data/fx_shi_wan.bin. Avuçta katlı gövde belirir, uzuvlar açılır; elde kalan figür salındığı
## karede silinir (çift görünmez). Kuş kanat kökünden çırpar, örümcek çapraz bacak ritmiyle (sol 1-3 / sağ 2-4 ile karşı takım) kürek çeker.
## Tetik: figürün kabuğu çatlayıp dağılır, avuç büyüklüğünde kabaran top, beyaz kil kabuk kırıkları saçılır, tek gri topak yükselir.

const ID := "shi_wan"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


## Eski _blast_side (oyun tarafı)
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
	var tt = pj.tg(c, t, 26.0)
	var from: Vector3 = pj.hand_pos(c, true)
	for k in 4:
		var orumcek := k == 1 or k == 3
		var rt := 0.15 + k * 0.12
		# avuçta katlı doğuş (salınımdan 0.12 sn önce): el kemiğini izler, salındığı karede silinir
		pj.after(maxf(0.0, rt - 0.12), func():
			if pj.live(c):
				_avuc(pj, c, v, orumcek, minf(0.12, rt)))
		pj.after(rt, func():
			if not pj.live(c):
				return
			var fig := _figur(v, orumcek)
			var pr = pj.shot(c, from + Vector3.UP * 0.3, (pj.aim_at(c, tt, from) + Vector3.UP * 0.25).normalized(), 18.0, fig, pj.inf(c, ID, 0.7, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "element": "bakuton"}), tt, false, 2.5, func(p, _h):
				_pop(pj, v, p, orumcek))
			pr.homing_turn = 5.0
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				_hareket(fig, orumcek, yas[0]))
	Sfx.play("poof", from, 1.4)


## Figür (-Z ileri): kuş = gövde + iki kanat (kök dönme noktası); örümcek = gövde + 8 bacak
static func _figur(v: Dictionary, orumcek: bool) -> Node3D:
	var kok := Node3D.new()
	var K := KO.kil()
	if orumcek:
		kok.add_child(O.mi(v, "ork_govde", K))
		for i in 8:
			var sag := i < 4
			var j := i % 4
			var pv := Node3D.new()
			pv.name = "b%d" % i
			pv.position = Vector3(0.07 if sag else -0.07, 0.0, -0.13 + j * 0.06)
			pv.rotation.y = (0.0 if sag else PI) + (-0.6 + j * 0.4) * (1.0 if sag else -1.0)
			pv.add_child(O.mi(v, "ork_bacak", K))
			kok.add_child(pv)
		kok.scale = Vector3.ONE * 1.5
	else:
		kok.add_child(O.mi(v, "kus_govde", K))
		for s in [1.0, -1.0]:
			var pv := Node3D.new()
			pv.name = "kr" if s > 0 else "ks"
			pv.position = Vector3(0.1 * s, 0.05, -0.02)
			pv.add_child(O.mi(v, "kus_kanat_r" if s > 0 else "kus_kanat_s", K))
			kok.add_child(pv)
		kok.scale = Vector3.ONE * 1.6
	return kok


## 60 kare/sn uzuv hareketi (her karede); a = 0 katlı, 1 açık
static func _hareket(fig: Node3D, orumcek: bool, t: float, a := 1.0) -> void:
	if not is_instance_valid(fig):
		return
	if orumcek:
		for i in 8:
			var b: Node3D = fig.get_node_or_null("b%d" % i)
			if b == null:
				continue
			var sag := i < 4
			var j := i % 4
			var takim := 1.0 if ((j % 2 == 0) == sag) else -1.0   # çapraz takım: sol 0-2 + sağ 1-3 birlikte
			var f := t * 16.0
			var acik := (-0.6 + j * 0.4) * (1.0 if sag else -1.0)
			b.rotation.y = (0.0 if sag else PI) + acik * a + sin(f) * 0.35 * takim * a * (1.0 if sag else -1.0)
			b.rotation.z = (maxf(0.0, cos(f) * takim) * 0.45 * a + (1.0 - a) * 1.2) * (1.0 if sag else -1.0)
	else:
		var kr: Node3D = fig.get_node_or_null("kr")
		var ks: Node3D = fig.get_node_or_null("ks")
		var cir := sin(t * 24.0) * 0.85 * a + (1.0 - a) * -1.3
		if kr:
			kr.rotation.z = cir
		if ks:
			ks.rotation.z = -cir
		fig.get_child(0).position.y = -sin(t * 24.0) * 0.02 * a


## Avuçta doğuş: el kemiğini izleyen katlı figür büyür ve uzuvlarını açar; salınım karesinde silinir
static func _avuc(pj, c: Node3D, v: Dictionary, orumcek: bool, sure: float) -> void:
	var fig := _figur(v, orumcek)
	var s0 := fig.scale
	O.sahne().add_child(fig)
	fig.global_position = pj.hand_pos(c, true) + Vector3.UP * 0.12
	fig.look_at(fig.global_position + c.face_dir(), Vector3.UP)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(fig, maxf(0.02, sure - 0.001), func(x: float):
		var c_g: Node3D = VFX.canli(c_k)
		if not pj.live(c_g):
			fig.visible = false
			return
		var u := clampf(x / maxf(0.02, sure), 0.0, 1.0)
		fig.global_position = pj.hand_pos(c_g, true) + Vector3.UP * 0.12
		fig.scale = s0 * (0.25 + 0.75 * u * u * (3.0 - 2.0 * u))
		_hareket(fig, orumcek, x, u))
	Sfx.play("step", fig.global_position, 2.2, 0.25)


## Tetik (katsu): kabuk dağılır + kabaran top + beyaz kırıklar + tek gri topak; yerde kurum
static func _pop(pj, v: Dictionary, p: Vector3, orumcek: bool) -> void:
	var uzak := O.kamera_uzak(p)
	# figürün kabuğu çatlayıp kendi kesik kenarlarıyla dağılır
	var kab := _figur(v, orumcek)
	O.sahne().add_child(kab)
	kab.global_position = p
	var kms := kab.find_children("*", "MeshInstance3D", true, false)
	O.surec(kab, 0.1, func(x: float):
		kab.scale = Vector3.ONE * 1.6 * (1.0 + x * 2.5)
		for m in kms:
			(m as MeshInstance3D).set_instance_shader_parameter("kizar", 1.0)
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", x / 0.1))
	# kabaran top (avuç büyüklüğü: 1.25 m)
	var R := 1.25
	var pt := O.mi(v, "pat", KO.patlama(), {"dalga": 0.1, "isi": 1.0}, false)
	O.sahne().add_child(pt)
	pt.global_position = p
	pt.rotation = Vector3(0, randf() * TAU, 0)
	var l := O.isik(pt, 3.0, 8.0, Color(1.0, 0.88, 0.6))
	O.surec(pt, 0.62, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.09, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * R * (0.2 + 0.8 * buyu + 0.15 * clampf(x / 0.6, 0.0, 1.0))
		pt.global_position = p + Vector3.UP * (x * 0.9)
		pt.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.08) / 0.32, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.32, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	# beyaz kil kabuk kırıkları
	var n := 8 if uzak < 20.0 else (4 if uzak < 45.0 else 0)
	var yer: float = pj.gp(p).y
	for i in n:
		var m := O.mi(v, "sert_kabuk%d" % (i % 3), KO.kil())
		O.sahne().add_child(m)
		m.global_position = p
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		m.scale = Vector3.ONE * randf_range(1.0, 1.8)
		var hiz := [Vector3(randf_range(-1, 1), randf_range(0.3, 1.2), randf_range(-1, 1)).normalized() * randf_range(4.0, 8.0)]
		var don := Vector3(randf_range(-9, 9), randf_range(-9, 9), 0)
		var on := [0.0]
		O.surec(m, 1.0, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 14.0 * dt
			hiz[0] *= 1.0 - 1.5 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			q.y = maxf(q.y, yer + 0.03)
			m.global_position = q
			m.rotation += don * dt
			m.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0)))
	# tek gri topak yükselir
	if uzak < 50.0:
		var d := O.mi(v, "duman", KO.duman())
		O.sahne().add_child(d)
		var dp := p + Vector3.UP * 0.4
		var yon := Vector3(randf_range(-0.4, 0.4), 1.4, randf_range(-0.4, 0.4))
		O.surec(d, 1.3, func(x: float):
			var u := clampf((x - 0.12) / 1.18, 0.0, 1.0)
			d.visible = x > 0.12
			d.scale = Vector3.ONE * (0.5 + 0.5 * u)
			d.global_position = dp + yon * u
			d.set_instance_shader_parameter("sonum", u * u))
	if p.y - yer < 1.2:
		O.YI.ekle(Vector3(p.x, yer, p.z), 1.4, O.YI.YANIK, 6.0)
		_kurum(v, Vector3(p.x, yer, p.z), 2.4)
	_blast_side(pj, p, 1.1)


static func _kurum(v: Dictionary, g: Vector3, r: float) -> void:
	var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
	if tex == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tex
	dc.size = Vector3(r, 1.6, r)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.3
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(5.0)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
