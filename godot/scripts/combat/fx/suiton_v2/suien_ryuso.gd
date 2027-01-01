extends RefCounted
## Suien: Ryūsō v2 (Suiton rehberi kart 103): topuk altından ileri atan yeşil su kızağı. Palet G.
## Oynanış eskisiyle birebir (suiton_g23.ryuso): hedef menzili 16, mesafe 18 (hedefte: yatay uzaklık - 1.4, 2..20), meşguliyet 0.45,
## "dash" 1.6, evade_t en az 0.36, 0.32 sn boyunca 0.02 sn'de bir konum = başlangıç + yön × mesafe × k (zemin; en çok 0.4 m iniş),
## 1.6 yarıçaplı isabet (hasar 0.4 × klan çarpanı, savurma 11, kaldırma 3, ağır), ıslak 5 sn; bitişte binek noktasında SavasSuyu 1.5.
## Görsel: plan/blender/suiton/v2/suien_ryuso.py → data/fx_suien_ryuso.bin. Başta arka ayak altında sıkışan yay; atılışta ayaklardan
## geriye kama açan jet (her kare kullanıcının ayağına bağlı); yan temasta dışa saçılma; durmada öndeki ayağın kısa perdesi; ıslak iz.

const ID := "suien_ryuso"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 16.0)
	var fw: Vector3 = pj.fwd(c, tt)
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.01 else Vector3.FORWARD
	var dist := 18.0
	if tt != null and pj.live(tt):
		dist = clampf(Vector2(tt.global_position.x - c.global_position.x, tt.global_position.z - c.global_position.z).length() - 1.4, 2.0, 20.0)
	pj.busy(c, 0.45)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "dash", 1.6)
	var m: float = _S()._mult(c)
	if "evade_t" in c:
		c.evade_t = maxf(float(c.evade_t), 0.36)
	var start: Vector3 = c.global_position
	var rider := Node3D.new()   # eski binek noktası (bitişteki su bu noktadan)
	O.sahne().add_child(rider)
	rider.global_position = pj.gp(start - fw * 1.6)
	_yay(v, pj.gp(start), fw)
	var jet := _jet(v, c, pj, fw)
	Sfx.play("water", start, 1.3, 0.8)
	Sfx.play("whoosh", start, 0.8, 0.6)   # ani yükseliş
	var done: Array = []
	var h := {"c": c, "rider": rider, "jet": jet}   # sonra çalışan işlevler düğümleri sözlükten alır
	pj.every(0.32, 0.02, func(i, k):
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var p: Vector3 = start + fw * dist * k
		var g: Vector3 = pj.gp(p)
		cc.global_position = Vector3(p.x, maxf(g.y, cc.global_position.y - 0.4), p.z)
		var rd = h["rider"]
		if is_instance_valid(rd):
			rd.global_position = pj.gp(cc.global_position - fw * 1.6)
		var hits: Array = pj.hit(cc, cc.global_position + Vector3.UP * 1.0 + fw * 0.6, 1.6, pj.inf(cc, ID, 0.4 * m, {"knock": 11.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "dir": fw}), done)
		done.append_array(hits)
		_wet(pj, hits)
		for e in hits:
			_sacil(v, e, cc, fw)
		if i % 4 == 0:
			S.islak(v, "islak", g - fw * 1.5, Vector2(3.2, 4.0), 6.0, fw), func():
		var jt = h["jet"]
		if is_instance_valid(jt):
			jt.queue_free()
		var rd = h["rider"]
		if is_instance_valid(rd):
			var g: Vector3 = rd.global_position
			rd.queue_free()
			var cc = h["c"]
			_perde(v, pj, cc if is_instance_valid(cc) else null, g, fw)
			SavasSuyu.bas(g, 1.5))


## Arka ayak altında sıkışan zümrüt yay (0.16 sn): sıkışır, kıvrılıp açılır
static func _yay(v: Dictionary, at: Vector3, fw: Vector3) -> void:
	if v.is_empty():
		return
	var y := O.mi(v, "yay", O.su("G", 0.6), {"dalga": 0.02, "akis": 3.0, "kopuk": 1.0})
	O.sahne().add_child(y)
	y.global_position = at + Vector3.UP * 0.02
	y.look_at(y.global_position + fw, Vector3.UP)
	O.surec(y, 0.22, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		y.scale = Vector3(1.0 + 0.4 * u, 0.6 + 0.8 * sin(u * PI * 0.5), 1.0 - 0.3 * u)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.14, 0.0, 1.0)))


## Jet: her kare kullanıcının ayağına bağlı; ilk 0.05 sn'de açılır, sonunda söner (hareketle biter)
static func _jet(v: Dictionary, c: Node3D, pj, fw: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	if v.is_empty():
		return kok
	var j := O.mi(v, "jet", O.su("G", 0.6), {"dalga": 0.05, "akis": 5.0, "salinim": 0.06, "kopuk": 1.0})
	kok.add_child(j)
	var sesn := S.ses(kok, "water", 1.25, 0.45, 5.0)   # kayan su
	sesn.max_distance = 40.0
	var h := {"c": c}
	O.surec(kok, 0.4, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var c2: Node3D = cc
		kok.global_position = Vector3(c2.global_position.x, pj.gp(c2.global_position).y + 0.02, c2.global_position.z)
		kok.look_at(kok.global_position + fw, Vector3.UP)
		var u := clampf(x / 0.05, 0.0, 1.0)
		j.scale = Vector3(0.6 + 0.4 * u, 0.7 + 0.3 * u + 0.08 * sin(x * 40.0), 0.3 + 0.7 * u)
		j.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.1, 0.0, 1.0)))
	return kok


## Yan temas: hedefin yanında dışa saçılan yelpaze
static func _sacil(v: Dictionary, e: Node3D, c: Node3D, fw: Vector3) -> void:
	if v.is_empty() or not is_instance_valid(e):
		return
	var dis := e.global_position - c.global_position
	dis.y = 0.0
	var yan := fw.cross(Vector3.UP)
	var sx := 1.0 if dis.dot(yan) >= 0.0 else -1.0
	var sc := O.mi(v, "sacil", O.su("G", 0.6), {"dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(sc)
	sc.global_position = e.global_position + Vector3.UP * 0.6
	var side := yan * sx   # model +X dışa
	sc.global_basis = Basis(side, Vector3.UP, side.cross(Vector3.UP))
	O.surec(sc, 0.35, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		sc.scale = Vector3.ONE * (0.4 + 0.8 * u)
		sc.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.25, 0.0, 1.0)))


## Durma: öndeki ayağın önünde kısa su perdesi (0.45 sn): yükselir, tepe dudağı kırılır, iner
static func _perde(v: Dictionary, pj, c: Node3D, g: Vector3, fw: Vector3) -> void:
	Sfx.play("water", g, 1.1, 0.6)
	if v.is_empty():
		return
	var at: Vector3 = (c.global_position if (c != null and pj.live(c)) else g + fw * 1.6) + fw * 0.6
	at = pj.gp(at)
	var p := O.mi(v, "perde", O.su("G", 0.6), {"dalga": 0.05, "akis": 2.5, "salinim": 0.04, "kopuk": 1.0})
	O.sahne().add_child(p)
	p.global_position = at
	p.look_at(at + fw, Vector3.UP)
	O.surec(p, 0.45, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 2.0)
		p.scale = Vector3(1.0, 0.2 + 0.8 * u, 1.0 + 0.3 * u)
		p.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.27, 0.0, 1.0)))
	if O.kamera_uzak(at) < 30.0:
		var dm := O.damla(6, 0.5, Vector3.UP + fw * 0.6, 30.0, 2.5, 4.5, ["C6FFDB", "27BC8A"])
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 0.8
		dm.get_tree().create_timer(1.1).timeout.connect(dm.queue_free)
