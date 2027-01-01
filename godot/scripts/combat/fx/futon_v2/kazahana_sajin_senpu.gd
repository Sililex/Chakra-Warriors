extends RefCounted
## Fūton: Sajin Senpū v2 (Fūton rehberi kart 037, palet S): yürüyen kum hunisi.
## Oynanış eskisiyle birebir (futon_g8.kazahana_sajin_senpu): huni atanın 3 m önünde zeminde doğar, 3 sn boyunca 1/30 sn adımla
## 0.32 m ileri yürür (zemine oturur), 4.2 m içindeki düşmana kişi başı 0.5 sn arayla isabet (hasar 0.35, savurma 3, havaya 9, ağır).
## Görsel: plan/blender/futon/v2/kazahana_sajin_senpu.py → data/fx_kazahana_sajin_senpu.bin (yarıçap 3, boy 6 m).
## Dar kum ayağı her karede zemine oturur (taban havada kalmaz); koyu alt kat hızlı, açık tepe yavaş döner ve ileri yuvarlanır;
## ortası boş (yakalanan hedef seçilir). İsabette savrulma yönünde tepeden kalın kum kolu kopar. İri taneler alçakta, ince perde yukarıda.

const ID := "kazahana_sajin_senpu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KOYU := ["3E2A1E", "76543D", "A27B52"]
const R := 3.0
const H := 6.0


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var d = _yatay(pj.fwd(c, t))
	var tor := Node3D.new()   # oynanış noktası (eski hortum düğümünün yeri, 1/30 sn adımla)
	O.sahne().add_child(tor)
	tor.global_position = pj.gp(c.global_position + d * 3.0)
	var tut := {"c": c, "tor": tor, "kol": []}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	var hit_t = {}
	pj.every(3.0, 1.0 / 30.0, func(_i, _k):
		if not is_instance_valid(tut["tor"]) or not is_instance_valid(tut["c"]):
			return
		var tr = tut["tor"]
		var cc = tut["c"]
		tr.global_position = pj.gp(tr.global_position + d * 0.32)
		for e in pj.enemies_near(cc, tr.global_position, 4.2):
			var key = e.get_instance_id()
			if Time.get_ticks_msec() - int(hit_t.get(key, 0)) > 500:
				hit_t[key] = Time.get_ticks_msec()
				pj.hit(cc, e.global_position + Vector3.UP, 1.0, pj.inf(cc, ID, 0.35, {"knock": 3.0, "launch": 9.0, "kind": "heavy", "element": "fuuton"}))
				(tut["kol"] as Array).append(e.global_position - tr.global_position), func():
		if is_instance_valid(tut["tor"]):
			(tut["tor"] as Node3D).queue_free())
	Sfx.play("wind", c.global_position, 0.6)
	if not v.is_empty():
		_gorsel(pj, v, tut, d)


static func _gorsel(pj, v: Dictionary, tut: Dictionary, d: Vector3) -> void:
	var tor = tut["tor"]
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = tor.global_position
	var govde := Node3D.new()   # tepe ileri yuvarlanır: gövde hafif öne yatar
	kok.add_child(govde)
	var par: Array = []
	for e in [["ayak", KOYU, 12.0, 0.1], ["alt", KOYU, 9.0, 0.15], ["ust", "S", 3.5, 0.3]]:
		var m := O.mi(v, e[0], O.akim(e[1]), {"yuru": 0.0, "akis": 3.0, "bosluk": e[3], "salinim": 0.05})
		m.scale = Vector3(R, H, R)
		govde.add_child(m)
		par.append([m, float(e[2])])
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("wind")
	ses.unit_size = 8.0
	ses.pitch_scale = 0.55
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	ses.autoplay = true
	kok.add_child(ses)
	var yan := d.cross(Vector3.UP).normalized()
	var st := {"t": 0.0, "toz": 0.0, "son": kok.global_position}
	O.surec(kok, 3.45, func(t: float):
		var dt := clampf(t - float(st["t"]), 0.0, 0.1)
		st["t"] = t
		# oynanış noktasını 30 Hz adımlarına takılmadan izle; zemin her karede
		var hedef: Vector3 = st["son"]
		if is_instance_valid(tut["tor"]):
			hedef = (tut["tor"] as Node3D).global_position
			st["son"] = hedef
		var p := kok.global_position.lerp(hedef, clampf(dt * 14.0, 0.0, 1.0))
		p = pj.gp(p)
		kok.global_position = p
		govde.basis = Basis(yan, -0.12 + 0.05 * sin(t * 4.0))
		var ac := clampf(t / 0.3, 0.0, 1.0)
		var sn := clampf((t - 3.0) / 0.4, 0.0, 1.0)
		for k in par.size():
			var m: MeshInstance3D = par[k][0]
			m.rotation.y += float(par[k][1]) * dt
			m.set_instance_shader_parameter("yuru", ac * (1.2 + k * 0.3) * 1.4)
			m.set_instance_shader_parameter("sonum", clampf(sn * 1.3 - (2 - k) * 0.15, 0.0, 1.0))
		ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6 * (1.0 - sn)))
		# isabet: savrulma yönünde tepeden kalın kum kolu
		var kl: Array = tut["kol"]
		while not kl.is_empty():
			_kol(v, p + Vector3.UP * H * 0.85, kl.pop_back())
		# iri taneler alçakta; çim / kum dönerek yatar
		st["toz"] = float(st["toz"]) + dt
		if float(st["toz"]) > 0.14 and t < 3.0:
			st["toz"] = 0.0
			O.YI.ekle(p, 3.0, O.YI.RUZGAR, 1.0, d, 1.0)
			if O.kamera_uzak(p) < 40.0:
				var a := randf() * TAU
				var z := O.zerre(7, 0.9, Vector3(-sin(a), 0.4, cos(a)), 30.0, 2.5, 5.0, ["C9A26E", "8A6646"])
				(z.process_material as ParticleProcessMaterial).scale_min = 1.0
				(z.process_material as ParticleProcessMaterial).scale_max = 1.9
				O.sahne().add_child(z)
				z.global_position = p + Vector3(cos(a), 0.0, sin(a)) * 1.2 + Vector3.UP * 0.3
				z.get_tree().create_timer(1.2).timeout.connect(z.queue_free))


## Kopan kum kolu: tepeden hedef yönünde dışa kıvrılıp savrulur, 0.6 sn'de söner
static func _kol(v: Dictionary, p: Vector3, yon: Vector3) -> void:
	var y := Vector3(yon.x, 0.0, yon.z)
	y = y.normalized() if y.length() > 0.1 else Vector3.FORWARD
	var k := O.mi(v, "kol", O.akim("S"), {"yuru": 0.0, "akis": 4.0, "bosluk": 0.12, "salinim": 0.08})
	O.sahne().add_child(k)
	k.global_position = p
	var b := Basis.looking_at((y + Vector3.UP * 0.35).normalized(), Vector3.UP)
	O.surec(k, 0.6, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		k.global_position = p + y * 2.5 * u + Vector3.UP * (1.2 * u - 2.0 * x * x)
		k.global_basis = b * Basis.from_scale(Vector3(2.2, 2.2, lerpf(1.0, 4.0, u)))
		k.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 2.0)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.3, 0.0, 1.0)))
	Sfx.play("th_sand", p, 1.0, 0.6)
