extends RefCounted
## Byōen Hōka v2 (Katon rehberi kart 12): iki yana kulak gibi sivrilen kobalt ateş başı (palet M).
## Oynanış eskisiyle birebir (katon_fx_b.byoen_hoka + BijuuArts._byoen_hoka): yalnız Matatabi'ye tam dönüşmüşken (örtü seviyesi 6, canavar
## gövdesi); ağız konumundan, hedef 60 m; s = örtü ölçeği, R = 2.6 s; hasar (30 + 8 × seviye) × jutsu çarpanı × 1.3; mermi hızı 26 × max(0.6, √s),
## yarıçap 0.8 R, ömür 3.5, bilgi {hasar × 1.1, katon, yanma 3, savurma 16, kaldırma 6, ağır}; isabette dünya hasarı (yarıçap 1.6 R) + sarsıntı 0.9.
## Görsel: plan/blender/katon/v2/byoen_hoka.py → data/fx_byoen_hoka.bin. Lacivert loblar arasından turkuaz çekirdek, iki kulak sivrisi,
## ikiye ayrılan kuyruk; temasta yukarı açılan mavi yelpaze, alt kenarda kısa camgöbeği iz. Kedama'nın küçük ardışık tanelerinden ayrı:
## tek, geniş alınlı, çatallı baş.

const ID := "byoen_hoka"
const BOYA := {
	"lob": [Vector3(0.01, 0.014, 0.17), Vector3(0.018, 0.15, 1.15), Vector3(0.08, 0.85, 2.1), Vector3(1, 2.7, 3), {"sik": Vector2(1.6, 4), "kontrast": 1.7, "yirt": 0.58, "delik": 0.06, "kontur": 0.12}],
	"oz": [Vector3(0.02, 0.18, 1.1), Vector3(0.1, 0.95, 2.2), Vector3(0.7, 2.4, 2.8), Vector3(1.9, 3.4, 3.4), {"sik": Vector2(2.5, 3), "kontrast": 1.2, "yirt": 0.2, "kontur": 0.05}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const MAVI := Color(0.35, 0.6, 1.0)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	# kanon: Yugito, Matatabi'ye tam dönüşmüşken canavarın ağzından dev ateş topu
	var md = c.combat.modes if "combat" in c and c.combat and c.combat.modes else null
	var cl = md.cloak if md else null
	if cl == null or cl.level < 6 or not is_instance_valid(cl.rig):
		return   # yalnız tam dönüşümde (begin_cast zaten engeller)
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 60.0)
	var from: Vector3 = cl.rig.mouth_pos()
	var aim = tt.global_position + Vector3.UP * 1.0 if tt else from + c.face_dir() * 40.0
	var s: float = cl._scale()
	var dmg: float = (30.0 + cl.level * 8.0) * Stats.jutsu_mult(Game.profile) * 1.3
	# --- BijuuArts._byoen_hoka birebir (görsel kendi)
	var R = 2.6 * s
	var dir = (aim - from).normalized()
	Sfx.play("roar", from, 1.0)
	Sfx.play("fire", from, 0.6)
	if not v.is_empty():
		_yanak(v, from, dir, R)
	var oh = func(pos: Vector3, _t: Node3D) -> void:
		if not v.is_empty():
			_patla(v, pos, dir, R * 1.6)
		WorldDamage.impact(pos, R * 1.6, {"dmg": dmg, "element": "katon", "kind": "heavy"})
		if Game.world:
			Game.world.env.add_shake(0.9)
	var top: Node3D = _top(v, R) if not v.is_empty() else Node3D.new()
	top.ready.connect(func(): top.look_at(top.global_position + dir, Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT), CONNECT_ONE_SHOT)
	var pr = BijuuArts._shot(c, from + dir * R * 1.2, dir * 26.0 * maxf(0.6, sqrt(s)), R * 0.8, {"dmg": dmg * 1.1, "element": "katon", "burn": 3.0, "knock": 16.0, "launch": 6.0, "kind": "heavy"}, top, oh, 0.0, 3.5)
	if pr and not v.is_empty():
		var yas := [0.0, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			yas[0] += dt
			_ucus(p, top, v, R, yas, dt)


## Hazırlık: baş hedefe dönerken yanaklardan kısa mavi kıvılcımlar
static func _yanak(v: Dictionary, from: Vector3, dir: Vector3, R: float) -> void:
	var yan := dir.cross(Vector3.UP).normalized()
	if yan.length() < 0.1:
		yan = Vector3.RIGHT
	for sx in [-1.0, 1.0]:
		for i in 2:
			var k := O.mi(v, "kivilcim", _boya("oz"), {"salinim": 0.04, "dalga": 0.01, "akis": 5.0})
			O.sahne().add_child(k)
			var p0: Vector3 = from + yan * sx * R * (0.35 + 0.15 * i) - dir * R * 0.2
			k.global_position = p0
			k.look_at(p0 + (yan * sx + Vector3.UP * 0.4 - dir * 0.3).normalized(), Vector3.UP)
			k.scale = Vector3.ONE * R * 0.5
			O.surec(k, 0.3, func(x: float):
				k.global_position = p0 + (yan * sx + Vector3.UP * 0.3) * x * R * 0.6
				k.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))


## Mermi gövdesi (-Z ileri): baş + çekirdek + kuyruk; yakında köz ve ısı, mavi ışık
static func _top(v: Dictionary, R: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var M := _boya("lob")
	var ck := O.mi(v, "cekirdek", _boya("oz"), {"akis": 4.5, "dalga": 0.03, "salinim": 0.0, "ton_kay": 0.05})
	ck.name = "ck"
	g.add_child(ck)
	g.add_child(O.mi(v, "bas", M, {"akis": 3.5, "dalga": 0.06, "salinim": 0.1}))
	var ky := O.mi(v, "kuyruk", M, {"akis": 4.0, "dalga": 0.06, "salinim": 0.3})
	ky.name = "ky"
	g.add_child(ky)
	g.scale = Vector3.ONE * R
	var l := O.isik(kok, 6.0, R * 5.0, MAVI)
	if l:
		l.position = Vector3(0, R * 0.4, R * 0.3)
	return kok


static func _ucus(p, kok: Node3D, v: Dictionary, R: float, yas: Array, dt: float) -> void:
	var t: float = yas[0]
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	# doğuş 0.2 sn: ağızdan sıkışık çıkar, alnı açılır; sonra baş hafif nefes alır, kuyruk ikiye açılıp kapanır
	var u := clampf(t / 0.2, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - u, 3.0)
	g.scale = Vector3(0.4 + 0.6 * e, 0.4 + 0.6 * e, 1.6 - 0.6 * e) * R
	var ck: Node3D = g.get_node_or_null("ck")
	if ck:
		ck.scale = Vector3.ONE * (1.0 + 0.06 * sin(t * 19.0))
	var ky: Node3D = g.get_node_or_null("ky")
	if ky:
		ky.scale = Vector3(1.0 + 0.12 * sin(t * 6.0), 1.0, 1.0 + 0.08 * sin(t * 9.0 + 1.0))
	yas[1] += dt
	if yas[1] > 0.12 and O.kamera_uzak(p.global_position) < 50.0:
		yas[1] = 0.0
		var geri: Vector3 = kok.global_basis.z
		var kr := _mavi_kor(6, R * 0.5, geri, 40.0, R * 0.8, R * 2.0)
		O.sahne().add_child(kr)
		kr.global_position = p.global_position + geri * R * 1.2
		kr.get_tree().create_timer(0.8).timeout.connect(kr.queue_free)
	var pos: Vector3 = p.global_position
	var wl := WaterWaves.surface_at(pos, R * 1.5)
	if not is_nan(wl) and fmod(t, 0.1) < dt:
		WaterWaves.react(Vector3(pos.x, wl, pos.z), R, "fire")


## Temas: yukarı açılan mavi yelpaze (çarpma düzleminde) + alt kenarda kısa camgöbeği iz + kendi yanığı
static func _patla(v: Dictionary, pos: Vector3, dir: Vector3, R: float) -> void:
	var g := Game.jutsu_floor_at(pos)
	var f := dir * Vector3(1, 0, 1)
	f = f.normalized() if f.length() > 0.1 else Vector3.FORWARD
	var yerde := pos.y - g.y < R * 1.2
	var M := _boya("lob")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = Vector3(pos.x, g.y if yerde else pos.y - R * 0.4, pos.z)
	kok.look_at(kok.global_position + f, Vector3.UP)
	var ye := O.mi(v, "yelpaze", M, {"akis": 4.0, "dalga": 0.08, "salinim": 0.25})
	kok.add_child(ye)
	var l := O.isik(kok, 12.0, R * 5.0, MAVI)
	if l:
		l.position = Vector3.UP * R
	O.surec(kok, 0.9, func(x: float):
		# +0-0.06 ezilme, 0.06-0.22 açılım, sonra yükselip söner
		var a := 1.0 - pow(1.0 - clampf(x / 0.22, 0.0, 1.0), 3.0)
		ye.scale = Vector3(a, a * (1.0 + 0.15 * clampf((x - 0.22) / 0.4, 0.0, 1.0)), 0.6 + 0.4 * a) * R * 0.8
		ye.set_instance_shader_parameter("kivir", 0.3 * clampf((x - 0.2) / 0.3, 0.0, 1.0))
		ye.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf((x - 0.25) / 0.4, 0.0, 1.0))
		ye.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.5, 0.0, 1.0))
		if l:
			l.light_energy = 12.0 * (1.0 - clampf(x / 0.6, 0.0, 1.0)))
	var kr := _mavi_kor(30 if O.kamera_uzak(pos) < 40.0 else 10, R * 0.4, Vector3.UP, 70.0, R * 1.5, R * 4.0)
	O.sahne().add_child(kr)
	kr.global_position = g + Vector3.UP * R * 0.4
	kr.get_tree().create_timer(1.6).timeout.connect(kr.queue_free)
	if not yerde:
		return
	if WaterWaves.ground_on_water(g, R, "fire"):
		return
	# alt kenarda kısa camgöbeği iz (yelpazenin önünde)
	var iz := O.mi(v, "iz", M, {"akis": 2.0, "salinim": 0.06, "dalga": 0.03})
	O.sahne().add_child(iz)
	iz.global_position = g + f * R * 0.3
	iz.look_at(iz.global_position + f, Vector3.UP)
	iz.scale = Vector3.ONE * R * 0.9
	O.surec(iz, 1.8, func(x: float):
		iz.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.8, 0.0, 1.0)))
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(R * 2.8, 3.0, R * 2.8)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(7.0, 9.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(g, R * 1.4, O.YI.YANIK, 9.0)


## Mavi köz (ortak köz yerine kendi rengi)
static func _mavi_kor(n: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float) -> GPUParticles3D:
	var k := O.kor(n, yaricap, yon, ac, v0, v1, true)
	var pm := k.process_material as ParticleProcessMaterial
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	gr.colors = PackedColorArray([Color("97F6FF"), Color("167DEB"), Color("162890")])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	pm.gravity = Vector3(0, -6.0, 0)
	return k
