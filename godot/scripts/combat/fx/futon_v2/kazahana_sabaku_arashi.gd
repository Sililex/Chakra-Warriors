extends RefCounted
## Fūton: Sabaku Arashi v2 (Fūton rehberi kart 039, palet S): içeride hız kazandıran kum fırtınası.
## Oynanış eskisiyle birebir (futon_g9.kazahana_sabaku_arashi): atanın yerinde 14 m alan 8 sn; atana "sabaku_arashi" hız 1.3 (8 sn,
## oyuncu ve yapay zekâ); 0.5 sn'de bir alandaki düşmanlar yavaş (0.6 sn), her ikinci adımda hedef kaybı (0.8 sn), her dördüncüde
## isabet (hasar 0.1, savurma yok); açılışta 0.4 sarsıntı.
## Görsel: plan/blender/futon/v2/kazahana_sabaku_arashi.py → data/fx_kazahana_sabaku_arashi.bin.
## Hazırlık: çeper boyunca alçak toz sırtı (her parça kendi zemin yüksekliğinde) yükselir. Etkin: dış bantlarda yoğun, dönen kum perdeleri;
## kullanıcının yanında yalnız ince hız çizgileri; etkilenen hedefin başında kişisel kum halkası (pus). Kamera filtresi yok.
## Bitiş: önce görüş (perdeler) açılır, sonra zemin tozu (sırt) çöker.

const ID := "kazahana_sabaku_arashi"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const RA := 14.0


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var center = c.global_position
	if c is Player:
		Buffs.add("sabaku_arashi", 8.0, {"speed": 1.3})
	elif c.has_method("add_buff"):
		c.add_buff("sabaku_arashi", 8.0, {"speed": 1.3})
	var tut := {"c": c, "pus": []}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.every(8.0, 0.5, func(i, _k):
		if not is_instance_valid(tut["c"]):
			return
		var cc = tut["c"]
		for e in pj.enemies_near(cc, center, 14.0):
			if not pj.live(e):
				continue
			pj.st(e, "slow", 0.6)
			if i % 2 == 0 and e.has_method("lose_target"):
				e.lose_target(0.8)
			if i % 4 == 0:
				pj.hit(cc, e.global_position + Vector3.UP, 0.8, pj.inf(cc, ID, 0.1, {"knock": 0.0, "element": "fuuton"}))
			if not v.is_empty():
				_pus(v, e))
	Sfx.play("wind", center, 0.4)
	pj.shake(0.4)
	if not v.is_empty():
		_alan(pj, v, center, tut)


static func _alan(pj, v: Dictionary, center: Vector3, tut: Dictionary) -> void:
	var uzak := O.kamera_uzak(center)
	var g0: Vector3 = pj.gp(center)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g0
	# çeper sırtı: 24 parça, her biri kendi zemininde
	var sirt: Array = []
	for k in 24:
		var a := k * TAU / 24.0
		var p: Vector3 = pj.gp(center + Vector3(cos(a), 0.0, sin(a)) * RA)
		var m := O.mi(v, "sirt", O.akim("S"), {"yuru": 2.0, "akis": 1.5, "bosluk": 0.15})
		kok.add_child(m)
		m.global_position = Vector3(center.x, p.y + 0.05, center.z)
		m.rotation.y = -a
		m.scale = Vector3(RA, 0.01, RA)
		sirt.append(m)
	# dış perdeler
	var perde: Array = []
	var pn := 6 if uzak < 40.0 else 4
	for k in pn:
		var m := O.mi(v, "perde", O.akim("S"), {"yuru": 0.0, "akis": 2.5, "bosluk": 0.25, "salinim": 0.15})
		kok.add_child(m)
		m.rotation.y = k * TAU / pn
		var s := RA * randf_range(0.88, 1.0)
		m.scale = Vector3(s, randf_range(5.5, 7.5), s)
		perde.append([m, randf_range(0.45, 0.75) * (1.0 if k % 2 == 0 else 1.25)])
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("wind")
	ses.unit_size = 14.0
	ses.pitch_scale = 0.5
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.45))
	ses.autoplay = true
	kok.add_child(ses)
	var st := {"t": 0.0, "toz": 0.0, "hiz": 0.0}
	O.surec(kok, 9.0, func(t: float):
		var dt := clampf(t - float(st["t"]), 0.0, 0.1)
		st["t"] = t
		var yuksel := clampf(t / 0.6, 0.0, 1.0)
		var cok := clampf((t - 8.0) / 1.0, 0.0, 1.0)
		for m in sirt:
			(m as MeshInstance3D).scale.y = maxf(0.01, 1.6 * yuksel * (1.0 - cok))
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", cok)
		var gor := clampf((t - 7.2) / 0.8, 0.0, 1.0)
		for p in perde:
			var m: MeshInstance3D = p[0]
			m.rotation.y += float(p[1]) * dt
			m.set_instance_shader_parameter("yuru", clampf((t - 0.2) / 0.6, 0.0, 1.0) * 2.0)
			m.set_instance_shader_parameter("sonum", gor)
		ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.45 * (1.0 - gor)))
		# çeperde iri kum taneleri alçakta
		st["toz"] = float(st["toz"]) + dt
		if float(st["toz"]) > 0.3 and t < 7.8 and uzak < 45.0:
			st["toz"] = 0.0
			var a := randf() * TAU
			var q: Vector3 = pj.gp(center + Vector3(cos(a), 0.0, sin(a)) * RA * randf_range(0.85, 1.0))
			var z := O.zerre(6, 1.5, Vector3(-sin(a), 0.25, cos(a)), 25.0, 3.0, 6.0, ["C9A26E", "8A6646"])
			(z.process_material as ParticleProcessMaterial).scale_min = 1.0
			(z.process_material as ParticleProcessMaterial).scale_max = 2.0
			O.sahne().add_child(z)
			z.global_position = q + Vector3.UP * 0.3
			z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
			O.YI.ekle(q, 3.0, O.YI.RUZGAR, 1.0, Vector3(-sin(a), 0.0, cos(a)), 0.8)
		# kullanıcının yanında ince hız çizgileri (güçlendirme süresince)
		st["hiz"] = float(st["hiz"]) + dt
		if float(st["hiz"]) > 0.12 and t < 8.0 and is_instance_valid(tut["c"]):
			st["hiz"] = 0.0
			_cizgi(v, tut["c"]))


## Hız çizgisi: kullanıcının yanından geriye akan tek ince çizgi
static func _cizgi(v: Dictionary, c: Node3D) -> void:
	if not c.is_inside_tree():
		return
	var d: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_basis.z
	var yan := d.cross(Vector3.UP).normalized()
	var p := c.global_position + Vector3.UP * randf_range(0.4, 1.7) + yan * randf_range(0.5, 0.9) * (1.0 if randf() < 0.5 else -1.0) + d * 0.4
	var m := O.mi(v, "cizgi", O.akim("S"), {"yuru": 2.0, "akis": 0.0, "bosluk": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	var b := Basis.looking_at(-d, Vector3.UP) * Basis.from_scale(Vector3(1.0, 1.0, randf_range(0.9, 1.5)))
	m.global_basis = b
	O.surec(m, 0.25, func(x: float):
		m.global_position = p - d * 2.0 * x
		m.set_instance_shader_parameter("sonum", clampf(x / 0.25, 0.0, 1.0)))


## Kişisel pus: hedefin başını saran küçük kum halkası (hedefle birlikte gider; hedef silinirse o da silinir)
static func _pus(v: Dictionary, e: Node3D) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var m := O.mi(v, "pus", O.akim("S"), {"yuru": 0.0, "akis": 3.0, "bosluk": 0.3})
	e.add_child(m)
	m.position = Vector3(0, boy * 0.82, 0)
	m.scale = Vector3(0.5, 0.6, 0.5)
	O.surec(m, 0.6, func(x: float):
		m.rotation.y += 0.12
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.2, 0.0, 1.0)))
