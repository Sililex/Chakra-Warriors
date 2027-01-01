extends RefCounted
## Raiton: Kuropansā v2 (Raiton rehberi kart 029, palet B): keskin kürek kemikli kara panter. Önce yerde alçak kara omurga ve iki göz yarığı
## belirir, sonra mat koyu gövde kalkar; koşuda ön patiler uzanır, bel açılır, arka ayaklar göğüs altına toplanır, uzun kuyruk kalçayı gecikmeli
## izler (her karede). Temasta ön pençelerden hedefe siyah damarlar yayılır.
## Oynanış eskisiyle birebir (raiton_g7.raiton_kuropansa): meşguliyet 0.8, hedef 26 m, 0.25 sn sonra yapanın 1.5 m önünden, yerden 0.9 m'de;
## hız 24, ömür 2.0, takip dönüşü 4, yarıçap 1.2, x1.6 (knock 14, stun 1.5, hitstop 0.1); her adımda yüksekliği zemine + 0.9 m.
## Yön mermi hızından (gövde yalnız yatay hız yönüne bakar). Görsel: plan/blender/raiton/v2/raiton_kuropansa.py → data/fx_raiton_kuropansa.bin.

const ID := "raiton_kuropansa"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const KARA := ["343850", "14151F", "06070B"]
const OLC := 1.15
## Blender (x, y, z) → Godot (x, z, -y): bacak kökleri ve kuyruk
const OMUZ := Vector3(0.2, 0.86, -0.5)
const KALCA := Vector3(0.19, 0.84, 0.6)
const KUYRUK := Vector3(0.0, 0.88, 0.86)


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var h := {"c": c, "tt": tt}
	pj.after(0.25, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var t2 = h["tt"]
		var tv = t2 if (t2 != null and is_instance_valid(t2)) else null
		var from: Vector3 = pj.gp(cc.global_position + cc.face_dir() * 1.5) + Vector3.UP * 0.9
		var fd: Vector3 = _yassi(pj.aim_at(cc, tv, from))
		var hv := Node3D.new()
		var kok := _pars(v)
		hv.add_child(kok)
		var pr = pj.shot(cc, from, fd, 24.0, hv, pj.inf(cc, ID, 1.6, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.5, "hitstop": 0.1}), tv, false, 2.0, func(q, hh):
			_isir(pj, v, q, fd))
		pr.homing_turn = 4.0
		pr.radius = 1.2
		var st := {"t": 0.0}
		pr.on_tick = func(q, dt):
			q.global_position.y = Game.jutsu_floor_at(q.global_position).y + 0.9
			st["t"] += dt
			_kos(kok, float(st["t"]), _yassi(q.vel)))
	Sfx.play("roar", c.global_position, 1.0)
	Sfx.play("chidori", c.global_position, 0.8)


## Panter: gövde + 4 bacak (eklem kökünde döner) + kuyruk + kenar damarları + göz yarıkları; kök zeminde (mermi 0.9 m yukarıda)
static func _pars(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.position = Vector3(0, -0.9, 0)
	g.scale = Vector3.ONE * OLC
	kok.add_child(g)
	var M := O.govde(KARA)
	var B := O.simsek("B", 1.4)
	g.add_child(O.mi(v, "pars_govde", M))
	var dm := O.mi(v, "sert_damar", B, {"titre": 0.012, "sik": 16.0, "yuru": 0.0})
	dm.name = "dm"
	g.add_child(dm)
	g.add_child(O.mi(v, "sert_goz", O.simsek("B", 1.8), {"titre": 0.0}))
	for ad in ["onR", "onL", "arR", "arL"]:
		var p := Node3D.new()
		p.name = ad
		var s := 1.0 if ad.ends_with("R") else -1.0
		var base := OMUZ if ad.begins_with("on") else KALCA
		p.position = Vector3(base.x * s, base.y, base.z)
		p.add_child(O.mi(v, "pars_on" if ad.begins_with("on") else "pars_arka", M))
		g.add_child(p)
	var ky := Node3D.new()
	ky.name = "ky"
	ky.position = KUYRUK
	ky.add_child(O.mi(v, "pars_kuyruk", M))
	g.add_child(ky)
	var l := O.isik(kok, 1.6, 5.0, Color(0.6, 0.75, 1.0))
	if l:
		l.position = Vector3(0, 0.4, -0.6)
	return kok


## Koşu döngüsü (~3.4 adım/sn): ön çift ve arka çift ters evrede; bel / gövde hafif iner-kalkar; kuyruk gecikmeli
static func _kos(kok: Node3D, t: float, yon: Vector3) -> void:
	if not is_instance_valid(kok) or not kok.is_inside_tree():
		return
	kok.global_basis = Basis.looking_at(yon, Vector3.UP)
	var g: Node3D = kok.get_node("g")
	var dog := clampf(t / 0.18, 0.0, 1.0)   # doğuş: önce alçak omurga + gözler, sonra gövde kalkar
	g.scale = Vector3(OLC, OLC * (0.2 + 0.8 * dog), OLC)
	(g.get_node("dm") as MeshInstance3D).set_instance_shader_parameter("yuru", clampf(t / 0.12, 0.0, 2.0))
	var f := t * TAU * 3.4
	g.position.y = -0.9 + 0.06 * absf(sin(f))
	g.rotation.x = 0.07 * sin(f + 0.6)   # omurga esner: bel açılıp kapanır
	for ad in ["onR", "onL"]:
		var k := 0.0 if ad == "onR" else 0.35
		(g.get_node(ad) as Node3D).rotation.x = 0.75 * sin(f + k) + 0.15   # ön patiler öne uzanır
	for ad in ["arR", "arL"]:
		var k := 0.0 if ad == "arR" else 0.35
		(g.get_node(ad) as Node3D).rotation.x = 0.7 * sin(f + PI + k) - 0.1   # arka ayaklar göğüs altına toplanır
	(g.get_node("ky") as Node3D).rotation = Vector3(0.25 * sin(f - 1.2) - 0.1, 0.3 * sin(f * 0.5 - 1.5), 0)


## Temas: ön pençelerden hedefe siyah damarlar + koyu yanık
static func _isir(pj, v: Dictionary, q: Vector3, fd: Vector3) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = pj.gp(q)
	k.global_basis = Basis.looking_at(fd, Vector3.UP)
	var m := O.mi(v, "sert_kok", O.simsek("B", 1.6), {"yuru": 0.0, "titre": 0.02, "sik": 20.0})
	m.position = Vector3(0, 0, 0.4)
	k.add_child(m)
	var l := O.isik(k, 4.0, 8.0, Color(0.7, 0.7, 0.9))
	if l:
		l.position = Vector3.UP
	O.surec(k, 0.6, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	Sfx.play("growl", q, 1.2, 0.5)
	var g: Vector3 = pj.gp(q)
	if q.y - g.y < 2.5:
		var tx = (v.get("t", {}) as Dictionary).get("yanik")
		if tx != null:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = tx
			dc.size = Vector3(4.0, 2.0, 4.0) * Vector3(VFX.yog, 1.0, VFX.yog)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = g + Vector3.UP * 0.4
			dc.rotation.y = randf() * TAU
			var tw := dc.create_tween()
			tw.tween_interval(7.0)
			tw.tween_property(dc, "modulate:a", 0.0, 1.5)
			tw.tween_callback(dc.queue_free)
