extends RefCounted
## Raisō: Ikazuchi no Utage v2 (Raiton rehberi kart 077, palet G): alan bulutla örtülmez; her inişten 0.18 sn önce yerde ince odak işareti
## (ön uyarı) → on dar iniş davul gibi ardışık düşer, her biri kendi konumunda kısa yanar (aktif evre), yerde sönük kısa çizik kalır (art iz)
## → isabet eden rakipte küçük şok düğümü. Sarsıntı birikmez (yalnız eski tek sarsıntı), ışık her üç inişte bir ve kısa.
## Görsel: plan/blender/raiton/v2/raiso_ikazuchi_no_utage.py → data/fx_raiso_ikazuchi_no_utage.bin
## Oynanış eskisiyle birebir (raiton_g12.ikazuchi_no_utage): meşguliyet 1.0, menzil 30, yer hedefi (yoksa 14 m ileri), 0.3 + k*0.12 sn'de
## 10 iniş ±6 m (k%3==0 ve hedef yaşıyorsa hedefin o anki yeri), 2.6 m küre (hasar 0.35, geri itme 6, kaldırma 3, felç 0.8); başta sarsıntı 0.8.
## Rastgele sapma atışta önceden çekilir (aynı dağılım) ki odak işareti inişin yerini göstersin.

const ID := "raiso_ikazuchi_no_utage"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const GOK := Color(0.6, 0.8, 1.0)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var ref := {"c": weakref(c), "t": weakref(tt) if tt else null}
	var yr := 2.6 * sqrt(maxf(1.0, VFX.yog))
	for k in 10:
		var ofs := Vector3(randf_range(-6, 6), 0, randf_range(-6, 6))
		pj.after(0.12 + k * 0.12, func():
			_odak(v, ref, at + ofs, k % 3 == 0, yr))
		pj.after(0.3 + k * 0.12, func():
			var cc = ref["c"].get_ref()
			var x = ref["t"].get_ref() if ref["t"] != null else null
			var p: Vector3 = at + ofs
			if k % 3 == 0 and x != null and pj.live(x):
				p = x.global_position
			p = pj.gp(p)
			_inis(v, p, k)
			Sfx.play("thunder", p, randf_range(0.9, 1.2))
			if cc != null and pj.live(cc):
				for e in pj.hit(cc, p + Vector3.UP, 2.6, pj.inf(cc, ID, 0.35, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
					if is_instance_valid(e) and e is Node3D:
						_dugum(v, e))
	pj.shake(0.8)
	Sfx.play("thunder", at, 0.9)


## Ön uyarı: inişin düşeceği yerde 0.18 sn ince kesik işaret (hedefi izleyen inişlerde hedefle kayar)
static func _odak(v: Dictionary, ref: Dictionary, p: Vector3, izle: bool, yr: float) -> void:
	var m := R.mi(v, "odak", R.simsek("G", 1.0), {"yuru": 0.0, "titre": 0.0})
	R.sahne().add_child(m)
	m.scale = Vector3.ONE * yr
	m.rotation.y = randf() * TAU
	var st := {"p": Game.jutsu_floor_at(p)}
	m.global_position = st["p"] + Vector3.UP * 0.06
	R.surec(m, 0.2, func(x: float):
		if izle and ref["t"] != null:
			var tx = ref["t"].get_ref()
			if tx != null and is_instance_valid(tx) and tx.is_inside_tree():
				st["p"] = Game.jutsu_floor_at(tx.global_position)
		m.global_position = st["p"] + Vector3.UP * 0.06
		m.scale = Vector3.ONE * yr * (1.15 - 0.15 * clampf(x / 0.18, 0.0, 1.0))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", 0.3 + 0.7 * clampf((x - 0.17) / 0.03, 0.0, 1.0)))


## Tek dar iniş: 0.03 sn'de iner, 0.06 sn tam, 0.14 sn'de söner (bir sonraki inişle üst üste yığılmaz); yerde sönük çizik 1.5 sn
static func _inis(v: Dictionary, p: Vector3, k: int) -> void:
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = randf() * TAU
	var b := R.mi(v, "inis%d" % (k % 3), R.simsek("G", 1.7), {"yuru": 0.0, "titre": 0.15, "sik": 16.0})
	kok.add_child(b)
	var iz := R.mi(v, "iz", R.simsek("G", 1.1), {"yuru": 0.0, "titre": 0.0})
	kok.add_child(iz)
	iz.scale = Vector3.ONE * randf_range(0.85, 1.15)
	var l := R.isik(kok, 4.0, 10.0, GOK) if k % 3 == 0 else null
	if l:
		l.position = Vector3.UP * 2.0
	R.surec(kok, 1.6, func(x: float):
		b.set_instance_shader_parameter("yuru", clampf(x / 0.03, 0.0, 1.0) * 1.05)
		b.set_instance_shader_parameter("sonum", clampf((x - 0.09) / 0.14, 0.0, 1.0))
		iz.set_instance_shader_parameter("yuru", clampf((x - 0.02) / 0.08, 0.0, 1.0) * 1.05)
		iz.set_instance_shader_parameter("sonum", 0.25 + 0.75 * clampf((x - 0.2) / 1.4, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
	if R.kamera_uzak(p) < 35.0:
		var s := R.kivilcim(6, 0.2, Vector3.UP, 70.0, 2.5, 6.0, ["D9F5FF", "559CED"])
		R.sahne().add_child(s)
		s.global_position = p + Vector3.UP * 0.15
		s.get_tree().create_timer(0.5).timeout.connect(s.queue_free)
	var wl := WaterWaves.surface_at(p, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(p.x, wl, p.z), 1.0, "impact")
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(2.4, 2.0, 2.4)
	dc.cull_mask = 0xFFFFF
	R.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(5.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	R.YI.ekle(p, 1.2, R.YI.YANIK, 6.0)


## İsabet eden rakipte küçük şok düğümü (göğüs hizası, 0.6 sn, yavaş döner)
static func _dugum(v: Dictionary, e: Node3D) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	var m := R.mi(v, "dugum", R.simsek("G", 1.4), {"titre": 0.02, "sik": 20.0})
	e.add_child(m)
	m.position = Vector3(0, boy * 0.6, 0)
	R.surec(m, 0.6, func(x: float):
		m.rotate_y(0.15)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))
