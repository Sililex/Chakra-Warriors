extends RefCounted
## Suiton: Daibakufu no Jutsu v2 (Suiton rehberi kart 037, palet W): yatağı dolduran kalın ve coşkun çağlayan.
## Oynanış eskisiyle birebir (suiton_g1.daibakufu + _sel): 14 m önde girdap; 0.8 sn'de kademe 5 sel dalgası (en (5 + 10) × boy,
## yol (14 + 15) × max(1, boy × 0.8), 1 sn'de yapanın 2 m önünden ilerler, her karede en/2 yarıçaplı küre vuruşu, itme 14 + 10),
## aynı anda start + 10 m'de 20 m vuruş (çarpan 1.4, itme 22, kaldırma 6), sarsıntı 1.2; 1.1 sn sonra sel yatağının sonunda
## savaş suyu (260 m³ × yoğurma) bu tekniğin sel görüntüsüyle.
## Görsel: plan/blender/suiton/v2/suiton_daibakufu_no_jutsu.py → data/fx_suiton_daibakufu_no_jutsu.bin. Önde koyu burgulu girdap
## yükselir ve öne devrilir; birbirini geçen iri kütleli çağlayan ön hattı (çukur girdaplı, beyaz yalnız yüksek sırtlarda) ilerler,
## ardında akış oluklu sel yatağı kalır; yol sonunda akış iki yana döner, ortadan dik serpinti kalkar.

const ID := "suiton_daibakufu_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var dir: Vector3 = Jutsu._aim_flat(c, t)
	var start: Vector3 = Jutsu._ground(c.global_position + dir * 14.0)   # sütun oyuncu kamerasını yutmasın
	Sfx.play("water", start, 0.6)
	if not v.is_empty():
		_girdap(v, start, dir)
	var cw: WeakRef = weakref(c)
	var tw = weakref(t) if t else null
	pj.get_tree().create_timer(0.8).timeout.connect(func():
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		var tx = tw.get_ref() if tw else null
		var d = Jutsu._jd(ID).duplicate()
		d["tier"] = 5
		_sel(pj, v, cc, d, Jutsu._aim_flat(cc, tx if tx != null and is_instance_valid(tx) else null))
		var yk := Combat.yogurma(cc)
		pj.get_tree().create_timer(1.1).timeout.connect(func():   # sel yatağının sonunda su kalır (CLAUDE.md 26), kendi sel görüntüsüyle
			var at: Vector3 = start + dir * 14.0
			var g = _havuz(v, Game.jutsu_floor_at(at), dir) if not v.is_empty() else null
			SavasSuyu.bas(at, 260.0 * yk, g))
		Combat.hit_sphere(cc, start + dir * 10.0 + Vector3.UP, 20.0, Jutsu._inf(cc, ID, 1.4, {"knock": 22.0, "launch": 6.0}))
		if Game.world: Game.world.env.add_shake(1.2))


## Girdap: 0.5 sn'de yükselir, burgulanarak döner, 0.6-0.95 sn'de öne devrilip dalgaya karışır
static func _girdap(v: Dictionary, start: Vector3, dir: Vector3) -> void:
	var p := S.parca(start, dir)
	var g := Node3D.new()
	p.add_child(g)
	var m := S.mi(v, "girdap", "W", {"akis": -2.5, "dalga": 0.12, "salinim": 0.2, "kopuk": 1.0})
	g.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var x := n.t
		var yuk := S.ease_out(x / 0.5)
		m.rotation.y = x * 2.4
		m.scale = Vector3(lerpf(0.5, 1.0, yuk), maxf(0.03, yuk), lerpf(0.5, 1.0, yuk))
		var dev := clampf((x - 0.6) / 0.35, 0.0, 1.0)
		g.rotation.x = -dev * dev * 1.35   # öne devrilir
		m.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.2, 0.0, 1.0))
	p.omur = 1.05
	p.sonme = 0.01
	S.damla(start + Vector3.UP * 11.0, 50, 3.0, Vector3.UP + dir * 0.6, 50.0, 5.0, 12.0, "W")


static func _sel(pj, v: Dictionary, c: Node3D, d: Dictionary, dir: Vector3) -> void:
	var tier = int(d.get("tier", 2))
	var vr = JutsuEngine.vary(d)
	var w = (5.0 + tier * 2.0) * vr["size"]
	var dist = (14.0 + tier * 3.0) * maxf(1.0, vr["size"] * 0.8)
	var inf = JutsuEngine.info(c, d, 1.0, {"knock": 14.0 + tier * 2})
	var start: Vector3 = Jutsu._ground(c.global_position + dir * 2.0)
	var hit = []
	var st = {"i": 0, "sel": 0}
	var cw: WeakRef = weakref(c)
	var dalga := S.parca(start + dir * 2.0, dir)
	var dm: MeshInstance3D = null
	if not v.is_empty():
		dm = S.mi(v, "dalga", "W", {"akis": 3.0, "dalga": 0.15, "salinim": 0.2, "kopuk": 1.0})
		dalga.add_child(dm)
	var sure := 1.0
	dalga.tik = func(n: S.Parca, _dt: float) -> void:
		var k := clampf(n.t / sure, 0.0, 1.0)
		st["i"] += 1
		var p = start + dir * k * dist
		n.global_position = Game.jutsu_floor_at(p + dir * 2.0)
		if dm:
			var dog := S.ease_out(n.t / 0.2)
			dm.scale = Vector3(w / 16.0 * lerpf(0.5, 1.0, dog), maxf(0.05, dog) * (1.0 - 0.5 * clampf((n.t - 1.0) / 0.3, 0.0, 1.0)), 1.0)
			dm.set_instance_shader_parameter("sonum", clampf((n.t - 1.0) / 0.3, 0.0, 1.0))
		while float(st["sel"]) * 7.0 + 4.0 < k * dist:   # dalganın ardında akan sel yatağı
			var q = start + dir * (float(st["sel"]) * 7.0 + 2.0)
			if not v.is_empty():
				_yatak(v, Game.jutsu_floor_at(q), dir, w, 2.4 - k)
				S.islak(v, "islak", q, Vector2(w, 8.0), 7.0, dir)
			st["sel"] += 1
		if st["i"] % 18 == 0:
			S.damla(p + dir * 2.5 + Vector3.UP * 3.5, 16, w * 0.3, (dir + Vector3.UP * 0.7).normalized(), 30.0, 4.0, 8.0, "W")
		var cc = cw.get_ref()
		if n.t <= sure and cc != null and is_instance_valid(cc):
			hit.append_array(Combat.hit_sphere(cc, p + Vector3.UP, w * 0.5, inf, hit))
		if n.t >= sure and not st.has("son"):
			st["son"] = true
			if not v.is_empty():
				_serpinti(v, Game.jutsu_floor_at(p + dir * 3.0), dir, w)
	dalga.omur = 1.3
	dalga.sonme = 0.01
	Sfx.play("water", start, 0.6)
	Sfx.play("water", start + dir * dist * 0.5, 0.35, 0.8)   # alçak taş uğultusu


## Sel yatağı parçası: kabarır, akar, omur sonra yırtılıp çekilir
static func _yatak(v: Dictionary, at: Vector3, dir: Vector3, w: float, omur: float) -> void:
	if O.kamera_uzak(at) > 120.0:
		return
	var p := S.parca(at + Vector3.UP * 0.02, dir)
	var m := S.mi(v, "sel", "W", {"akis": 3.5, "dalga": 0.08, "kopuk": 1.0})
	p.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.15)
		m.scale = Vector3(w / 16.0, maxf(0.05, a), 1.0)
	p.son = func(_n: S.Parca, x: float) -> void:
		m.set_instance_shader_parameter("sonum", x)
	p.omur = maxf(0.3, omur)
	p.sonme = 0.6


## Yol sonu: akış iki yana döner (yatak parçası yana açılır), ortadan dik serpinti kalkar
static func _serpinti(v: Dictionary, at: Vector3, dir: Vector3, w: float) -> void:
	var p := S.parca(at, dir)
	var m := S.mi(v, "serpinti", "W", {"akis": -3.0, "dalga": 0.1, "salinim": 0.15, "kopuk": 1.0})
	p.add_child(m)
	var yanlar: Array = []
	for s in [-1.0, 1.0]:
		var y := S.mi(v, "sel", "W", {"akis": 3.0, "dalga": 0.1, "kopuk": 1.0})
		p.add_child(y)
		y.rotation.y = s * 1.1
		y.position = Vector3(s * w * 0.3, 0.0, 0.0)
		yanlar.append(y)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.3)
		var son := clampf((n.t - 0.5) / 0.6, 0.0, 1.0)
		m.scale = Vector3(w / 12.0, maxf(0.03, a * (1.0 - 0.5 * son)), 1.0)
		m.set_instance_shader_parameter("sonum", son)
		for y in yanlar:
			(y as MeshInstance3D).scale = Vector3(w / 32.0, maxf(0.05, a), 0.5 + 0.5 * a)
			(y as MeshInstance3D).set_instance_shader_parameter("sonum", son)
	p.omur = 1.1
	p.sonme = 0.01
	S.damla(at + Vector3.UP * 4.0, 40, 2.5, Vector3.UP, 45.0, 5.0, 11.0, "W")
	Sfx.play("water", at, 0.7, 0.7)


## Sel havuzu: savaş suyunun görüntüsü (SavasSuyu t / omur / sonme / bitir ile yönetir); geniş, yavaş akan yatak
static func _havuz(v: Dictionary, at: Vector3, dir: Vector3) -> S.Parca:
	var p := S.parca(at + Vector3.UP * 0.03, dir)
	var m := S.mi(v, "sel", "W", {"akis": 0.8, "dalga": 0.05, "kopuk": 1.0})
	p.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.3)
		m.scale = Vector3(1.3 * lerpf(0.4, 1.0, a), maxf(0.05, a * 0.7), 1.3 * lerpf(0.4, 1.0, a))
	p.son = func(_n: S.Parca, x: float) -> void:
		m.set_instance_shader_parameter("sonum", x)
	p.omur = 7.0   # savaş suyu çağrılmazsa yine kurur
	p.sonme = 1.5
	return p
