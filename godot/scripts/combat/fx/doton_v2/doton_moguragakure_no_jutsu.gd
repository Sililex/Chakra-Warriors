extends RefCounted
## Doton: Moguragakure no Jutsu v2 (Doton rehberi kart 015, palet Y): köstebek gibi dalış ve alçak tünel izi. Ayağın altında kırık
## topak dudaklı koyu ağız açılır, toprak kürek kürek geriye savrulur; yer altında ilerlerken üstte alçak, ortasından yarılıp çadır gibi
## kalkan kabuk sırtı yürür; çıkışta ağız yeniden yarılır, toprak başı koruyan kolların üstünden dökülür.
## Gizlilik: sırt izi yalnız atanın kendisi ya da müttefiki oyuncuysa çizilir (düşman köstebeğin yeri oyuncunun ekranına sızmaz).
## Oynanış eskisiyle birebir (doton_fx_a.moguragakure_no_jutsu + _stealth): yarık zemin (2.2 × 0.8), gizlenme etkisi 8 + 2 × kademe sn,
## 30 m'deki düşmanlar hedefi süre / 2 kaybeder, beden en çok 4 sn görünmez, "poof" sesi; iz 4 sn boyunca 0.18 sn'de bir (0.7 m).
## Görsel: plan/blender/doton/v2/doton_moguragakure_no_jutsu.py → data/fx_doton_moguragakure_no_jutsu.bin.

const ID := "doton_moguragakure_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["AE9574", "5C4637"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var p0: Vector3 = pj.gp(c.global_position)
	_crack_zone(c.global_position, 2.2 * 0.8, 6.0)
	var geri: Vector3 = -c.face_dir()
	geri.y = 0.0
	geri = geri.normalized() if geri.length() > 0.1 else Vector3.BACK
	var gor := _gorunur(c)
	if not v.is_empty():
		_agiz(pj, v, p0, geri, 4.4, false)
	var last := {"p": p0}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.18, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var q: Vector3 = pj.gp(c_can.global_position)
		if q.distance_to(last["p"]) < 0.7:
			return
		var yon: Vector3 = q - (last["p"] as Vector3)
		last["p"] = q
		if gor and not v.is_empty():
			_sirt(v, q, yon), Callable())
	_stealth(pj, c, ID, func():
		if v.is_empty():
			return
		var q: Vector3 = pj.gp(c.global_position)
		_agiz(pj, v, q, geri, 1.6, true)
		_dokul(pj, v, c, q))


## Eski zemin çatlağının oyun tarafı (doton_fx_a, birebir)
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


## Gizlenme (eski genel gizlenme mekaniği birebir)
static func _stealth(pj, c: Node3D, id: String, on_show := Callable()) -> void:
	var d: Dictionary = Data.jutsu.get(id, {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	if c.get("model"):
		c.model.visible = false
		pj.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			if is_instance_valid(c) and c.get("model"):
				c.model.visible = true
				if on_show.is_valid():
					on_show.call())
	Sfx.play("poof", c.global_position)


## İz yalnız oyuncunun kendisi / müttefiki için (düşmanın yer altı yolu oyuncuya gösterilmez)
static func _gorunur(c: Node3D) -> bool:
	if c == Game.player or Game.player == null or not is_instance_valid(Game.player):
		return true
	return not Combat.hostile(Game.player, c)


## Ağız: kırık topak dudak kalkar (0.12 sn), koyu kuyu; dalışta toprak kürek kürek geriye / yana, çıkışta halka halinde savrulur
static func _agiz(pj, v: Dictionary, p: Vector3, geri: Vector3, omur: float, cikis: bool) -> void:
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p + Vector3.UP * 0.01
	kok.rotation.y = randf() * TAU
	var mt := O.tas("Y")
	var ku := O.mi(v, "agiz_kuyu", mt, {}, false)
	var du := O.mi(v, "agiz_dudak", mt, {"titre": 0.02})
	kok.add_child(ku)
	kok.add_child(du)
	var s := 1.2 if cikis else 1.0
	O.surec(kok, omur, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		var e := 1.0 + 2.7 * pow(u - 1.0, 3.0) + 1.7 * pow(u - 1.0, 2.0)
		du.scale = Vector3(s * (0.7 + 0.3 * u), s * maxf(0.05, e), s * (0.7 + 0.3 * u))
		ku.scale = Vector3.ONE * s * maxf(0.05, u)
		du.set_instance_shader_parameter("titre", 0.02 * (1.0 - u))
		var son := clampf((x - omur + 0.6) / 0.6, 0.0, 1.0)
		du.set_instance_shader_parameter("sonum", son)
		ku.set_instance_shader_parameter("sonum", son))
	O.YI.ekle(p, 1.3, O.YI.YARIK, omur + 1.0)
	if uzak > 50.0:
		return
	var az := uzak > 25.0
	if cikis:
		for i in (5 if az else 10):
			var a := TAU * i / (5.0 if az else 10.0) + randf_range(-0.2, 0.2)
			var dv := Vector3(cos(a), 0, sin(a))
			_topak(v, p + dv * 0.5 + Vector3.UP * 0.2, (dv * 0.5 + Vector3.UP).normalized() * randf_range(5.0, 7.0), p.y, randf_range(0.8, 1.3))
	else:
		for k in 4:
			pj.after(k * 0.07, func():
				for i in (2 if az else 4):
					var dv: Vector3 = (geri + geri.cross(Vector3.UP) * randf_range(-0.9, 0.9) + Vector3.UP * randf_range(1.2, 1.8)).normalized()
					_topak(v, p + Vector3.UP * 0.2, dv * randf_range(4.0, 7.0), p.y, randf_range(0.7, 1.2)))
	var tz := O.toz(8 if az else 16, 0.6, (Vector3.UP + (Vector3.ZERO if cikis else geri)).normalized(), 40.0, 2.0, 4.5, TOZ, true, 0.8)
	O.sahne().add_child(tz)
	tz.global_position = p + Vector3.UP * 0.15
	tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	Sfx.play("earth", p, 1.1 if not cikis else 0.9, 0.5)


## Yer altı yolu: kabuk ortasından yarılıp çadır gibi kalkar (0.1 sn), bekler (0.9), geri çöker (0.7, A sırasıyla dağılır)
static func _sirt(v: Dictionary, q: Vector3, yon: Vector3) -> void:
	if O.kamera_uzak(q) > 55.0:
		return
	yon.y = 0.0
	var m := O.mi(v, "sirt%d" % randi_range(0, 2), O.tas("Y"), {"titre": 0.015})
	O.sahne().add_child(m)
	m.global_basis = Basis.looking_at(yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD, Vector3.UP)
	m.global_position = q
	var s := Vector3(randf_range(0.9, 1.15), 1.0, minf(1.6, yon.length() / 0.9 + 0.2))
	O.YI.ekle(q, 0.6, O.YI.YARIK, 1.8)
	O.surec(m, 1.7, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		var d := clampf((x - 1.0) / 0.7, 0.0, 1.0)
		m.scale = Vector3(s.x, maxf(0.05, u * (1.0 - 0.8 * d)), s.z)
		m.set_instance_shader_parameter("titre", 0.015 * (1.0 - u))
		m.set_instance_shader_parameter("sonum", d * d))


## Çıkış: başı koruyan kolların üstünden toprak dökülür (baş hizasından omuzlara yuvarlanan topaklar)
static func _dokul(pj, v: Dictionary, c: Node3D, q: Vector3) -> void:
	if not pj.live(c) or O.kamera_uzak(q) > 35.0:
		return
	var boy := float(c.get("height")) if c.get("height") != null else 1.8
	for i in 7:
		var a := randf() * TAU
		var p := c.global_position + Vector3(cos(a) * 0.25, boy * randf_range(0.85, 1.05), sin(a) * 0.25)
		_topak(v, p, Vector3(cos(a), 0, sin(a)) * randf_range(0.6, 1.6) + Vector3.UP * randf_range(0.0, 1.2), q.y, randf_range(0.5, 0.8))


## Savrulan topak: her karede balistik, yere oturur, sonra kaybolur (fizik gövdesi yok)
static func _topak(v: Dictionary, p0: Vector3, v0: Vector3, yer: float, olcek: float) -> void:
	var c := O.mi(v, "topak%d" % randi_range(0, 2), O.tas("Y"))
	O.sahne().add_child(c)
	c.global_position = p0
	c.scale = Vector3.ONE * olcek
	c.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var don := Vector3(randf_range(-8, 8), randf_range(-5, 5), randf_range(-8, 8))
	var s := {"p": p0, "v": v0, "t": 0.0, "dur": false}
	var omur := randf_range(1.6, 2.2)
	O.surec(c, omur, func(x: float):
		var dt: float = x - float(s["t"])
		s["t"] = x
		if not s["dur"]:
			var vv: Vector3 = s["v"]
			vv.y -= 16.0 * dt
			var pp: Vector3 = s["p"] + vv * dt
			if pp.y < yer + 0.07 * olcek and vv.y < 0.0:
				pp.y = yer + 0.07 * olcek
				s["dur"] = true
			s["v"] = vv
			s["p"] = pp
			c.global_position = pp
			c.rotation += don * dt
		if x > omur - 0.45:
			c.set_instance_shader_parameter("sonum", (x - omur + 0.45) / 0.45))
