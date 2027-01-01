extends RefCounted
## Katon: Enshōdan no Jutsu v2 (Katon rehberi kart 54): aynı çıkıştan yükselip hedefin üstüne kıvrılan kavisli atışlar.
## Oynanış eskisiyle birebir (katon_g8.enshodan): meşguliyet 0.7; hedef 26 m; 4 mermi 0.2 + k*0.1 sn'de ağızdan, nişan + 0.9 yukarı +
## yana (k-1.5)*0.3; hız 22, ömür 2.0, hedef izleme 3.5 → 0.22 sn'den sonra 10 (tepeden dalış); hasar 0.4 (geri itme 6, ağır, yanma 2.0);
## çarpmada patlama izi 0.7*destan; "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_enshodan.py → data/fx_katon_enshodan.bin. Burnu hız yönüne bakan sıkı baş; şeritler yükselişte kısa,
## tepe noktasında ince, dalışta uzun (anlık hızdan); tepede incelen ıslık; dikey temasta dar halka + yukarı kor; kendi yanık izi.

const ID := "katon_enshodan"
const BOYA := {
	"bas": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.4, 3), "kontrast": 1.3, "yirt": 0.35, "kontur": 0.1}],
	"serit": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.5, 5), "kontrast": 1.6, "yirt": 0.6, "delik": 0.05, "kontur": 0.12}],
	"halka": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1, 5), "kontrast": 1.7, "yirt": 0.6, "delik": 0.08, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (kendi 60 kare/sn klibi), 0.45 sn bırakış
const PANIM := {"base": "breath", "bl": "k_katon_enshodan", "pre": 0.7, "post": 0.45, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	# --- oynanış (katon_g8.enshodan'dan birebir)
	for k in 4:
		pj.after(0.2 + k * 0.1, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if not pj.live(c_l0):
				return
			var from = KA.agiz(pj, c_l0)
			var b := _govde(v)
			if not v.is_empty():
				_agiz(v, from, c_l0.face_dir())
			var dir = (pj.aim_at(c_l0, tt_l0, from) + Vector3.UP * 0.9 + c_l0.face_dir().cross(Vector3.UP) * (k - 1.5) * 0.3).normalized()
			var pr = pj.shot(c_l0, from, dir, 22.0, b, pj.inf(c_l0, ID, 0.4, {"knock": 6.0, "kind": "heavy", "element": "katon", "burn": 2.0, "kendi_iz": true}), tt_l0, false, 2.0)
			pr.homing_turn = 3.5
			var ep = pr.epic
			var sure := [0.0, 0.0, 1.0]
			pr.on_tick = func(p, dt: float) -> void:
				sure[0] += dt
				if sure[0] > 0.22:
					p.homing_turn = 10.0   # yükselişten sonra hedefin üstüne dalar
				_ucus(p, b, sure, dt)
			pr.on_hit = func(p: Vector3, _h: Node3D) -> void:
				if not v.is_empty():
					_carp(v, p, pr.vel, ep)
				LazyFx.g("KatonFXA")._blast_marks(p, 0.7 * ep))
	Sfx.play("fire", c.global_position, 1.1)


## Ağızdan küçük yukarı itiş: kısa kabarma + sarı parlama (her mermide)
static func _agiz(v: Dictionary, from: Vector3, yon: Vector3) -> void:
	var m := O.mi(v, "bas", _boya("bas"), {"ton_kay": 0.55, "dalga": 0.02})
	O.sahne().add_child(m)
	m.global_position = from
	var d := (yon + Vector3.UP * 0.9).normalized()
	m.look_at(from + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	O.surec(m, 0.1, func(x: float):
		m.scale = Vector3.ONE * (0.6 + 2.5 * x)
		m.set_instance_shader_parameter("sonum", x / 0.1))
	Sfx.play("whoosh", from, 1.3, 0.5)


## Gövde (-Z ileri = hız yönü; mermi kendini hıza çevirir): baş + arkada şerit
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var bas := O.mi(v, "bas", _boya("bas"), {"dalga": 0.03, "salinim": 0.04, "akis": 4.0, "ton_kay": 0.1})
	bas.name = "bas"
	bas.scale = Vector3.ONE * 1.3
	kok.add_child(bas)
	var s := O.mi(v, "serit", _boya("serit"), {"dalga": 0.03, "salinim": 0.14, "akis": 5.0})
	s.name = "serit"
	s.position = Vector3(0, 0, 0.35)
	s.scale = Vector3(1.4, 1.4, 0.7)
	kok.add_child(s)
	var l := O.isik(kok, 1.6, 5.0)
	if l:
		l.position = Vector3(0, 0.15, 0.3)
	return kok


## Anlık dikey hıza göre şerit: yükselişte kısa, tepede ince, dalışta uzun; tepede bir kez ıslık
static func _ucus(p, kok: Node3D, sure: Array, dt: float) -> void:
	var s: Node3D = kok.get_node_or_null("serit")
	if s == null:
		return
	var vy: float = (p.vel as Vector3).normalized().y
	var hedef := Vector3(1.4, 1.4, 0.7)          # yükseliş
	if absf(vy) < 0.3:
		hedef = Vector3(0.8, 0.8, 1.3)            # tepe: ince
	elif vy < 0.0:
		hedef = Vector3(1.2, 1.2, 1.6 + 2.2 * minf(1.0, -vy))   # dalış: uzar
	s.scale = s.scale.lerp(hedef, clampf(dt * 12.0, 0.0, 1.0))
	if sure[1] == 0.0 and sure[0] > 0.12 and vy < 0.15:
		sure[1] = 1.0
		Sfx.play("whoosh", (p as Node3D).global_position, 1.8, 0.45)   # tepe noktasında incelen ıslık
	var bas: Node3D = kok.get_node_or_null("bas")
	if bas:
		bas.scale = Vector3.ONE * 1.3 * (1.0 + 0.06 * sin(float(sure[0]) * 29.0))


## Dar halka + yukarı sıçrayan kor (yerdeyse yatay, havada/duvarda gidişe dik); kendi yanık izi
static func _carp(v: Dictionary, p: Vector3, vel: Vector3, ep: float) -> void:
	var s := clampf(float(ep), 0.6, 2.0)
	var yer := Game.terrain_height(p.x, p.z)
	var yerde := p.y - yer < 1.5
	var uzak := O.kamera_uzak(p)
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = (Vector3(p.x, yer + 0.05, p.z) if yerde else p)
	if not yerde and vel.length() > 0.1:
		var d := -vel.normalized()
		var yan := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
		n.global_basis = Basis(yan, d, yan.cross(d))
	var h := O.mi(v, "halka", _boya("halka"), {"dalga": 0.04, "salinim": 0.06, "akis": 4.0, "ton_kay": 0.45})
	n.add_child(h)
	var l := O.isik(n, 3.5, 6.0)
	O.surec(n, 0.5, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.12) / 0.38, 0.0, 1.0)
		h.scale = Vector3(1.0, 0.6 + 0.8 * e, 1.0) * s * (0.4 + 0.7 * e)
		h.set_instance_shader_parameter("ton_kay", 0.45 * (1.0 - clampf(x / 0.1, 0.0, 1.0)))
		h.set_instance_shader_parameter("kivir", 0.2 * son)
		h.set_instance_shader_parameter("sonum", son)
		if l:
			l.light_energy = 3.5 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	if uzak < 40.0:
		var k := O.kor(10 if uzak < 15.0 else 4, 0.15, Vector3.UP, 35.0, 3.0, 7.0, true, true)
		(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -9.0, 0)
		O.sahne().add_child(k)
		k.global_position = p
		k.get_tree().create_timer(1.0).timeout.connect(k.queue_free)
	if yerde:
		Y.iz(v, "iz", Vector3(p.x, yer, p.z), 2.4 * s, 4.0)
