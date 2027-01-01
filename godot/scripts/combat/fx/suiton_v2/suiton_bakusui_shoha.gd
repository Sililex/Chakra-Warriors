extends RefCounted
## Suiton: Bakusui Shōha v2 (Suiton rehberi kart 031, palet W): ağızdan zemine dökülen ve göl bırakan su baskını.
## Oynanış eskisiyle birebir (suiton_g2.bakusui): meşguliyet 1.6, 0.3 sn sonra; 1.2 sn boyunca 0.2'de bir önde 22 m / ±35° koni
## vuruşu (çarpan 0.35, itme 14); 7 sn boyunca 0.5'te bir göl merkezinin (10 m önde) 14 m çevresindekiler yavaşlar; 0.5 sn sonra
## savaş suyu (420 m³ × yoğurma) bu tekniğin göl görüntüsüyle; sarsıntı 1.0.
## Görsel: plan/blender/suiton/v2/suiton_bakusui_shoha.py → data/fx_suiton_bakusui_shoha.bin. Ağızdan dar başlayan sel yere eğilir,
## ilk temasta iki yana ayrılır; düştüğü yerde yığın kabarır; vuruş konisinin içinde kıvrılan yüksek ön hat ilerler, arkasında
## sakinleşen göl açılır; ön hat kırılınca kıyı halkaları sürer; göl, savaş suyu bitince kenarlarından geri çekilir.

const ID := "suiton_bakusui_shoha"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const PARCA := 7          # ön hat parça sayısı (±35°)
const YAY := 35.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	var h := {"c": c, "gol": null}   # sonra çalışan lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.after(0.3, func():
		var c0 = h["c"]
		if not is_instance_valid(c0):
			return
		var lake_c = pj.gp(c0.global_position + d * 10.0)
		var fall_at = pj.gp(c0.global_position + d * 3.2)
		var mo: Vector3 = KA.agiz(pj, c0)
		if not v.is_empty():
			_sel(pj, c0, v, mo, fall_at, d)
			h["gol"] = _gol(v, pj.gp(c0.global_position + d * 8.0) + Vector3.UP * 0.05, d)
			_cephe(v, c0.global_position, d)
		pj.after(0.5, func():   # deniz sayaçla bitmez: savaş suyu kuruyana / buharlaşana dek durur (CLAUDE.md 26)
			var c1 = h["c"]
			if not is_instance_valid(c1):
				return
			var g1 = h["gol"] if is_instance_valid(h["gol"]) else null
			SavasSuyu.bas(pj.gp(c1.global_position + d * 8.0), 420.0 * Combat.yogurma(c1), g1))
		S.damla(fall_at + Vector3.UP * 1.2, 46, 1.2, Vector3.UP + d * 0.3, 60.0, 5.0, 11.0, "W")
		pj.every(1.2, 0.2, func(_i, _k):
			var c2 = h["c"]
			if not is_instance_valid(c2):   # atan bu arada öldü / silindi
				return
			Combat.hit_zone(c2, c2.global_position, d, 22.0, 35.0, 4.0, pj.inf(c2, "suiton_bakusui_shoha", 0.35, {"knock": 14.0, "kind": "heavy", "element": "suiton", "dir": d})), Callable())
		pj.every(7.0, 0.5, func(i, _k):
			var c3 = h["c"]
			if not is_instance_valid(c3):
				return
			for e in pj.enemies_near(c3, pj.gp(c3.global_position + d * 10.0), 14.0):
				pj.st(e, "slow", 0.8)
			if i < 12 and i % 2 == 1 and not v.is_empty():   # gölde kabarıp köpürerek inen tümsek
				var q = lake_c + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(1.0, 10.0)
				_kabarma(v, pj.gp(q)), Callable())
		if not v.is_empty():
			S.islak(v, "islak", lake_c, Vector2.ONE * 26.0, 8.0, d)
		pj.shake(1.0)
		Sfx.play("water", mo, 0.55, 0.9)
		pj.after(1.3, func():
			Sfx.play("water", lake_c, 1.5, 0.35)))   # kıyı sesi
	Sfx.play("water", c.global_position, 0.3)


## Ağızdan yere eğilen sel (0.15 sn'de uzar, nabız atar, 1.1 sn'de daralıp kopar) + yerde iki yana ayrılan diller + kabaran yığın
static func _sel(pj, c: Node3D, v: Dictionary, mo: Vector3, fall_at: Vector3, d: Vector3) -> void:
	var p := S.parca(mo, d)
	var m := S.mi(v, "akis", "W", {"akis": 3.5, "dalga": 0.06, "salinim": 0.08, "kopuk": 1.0})
	p.add_child(m)
	var yat := Vector3(fall_at.x - mo.x, 0, fall_at.z - mo.z).length()
	var boy := clampf((mo.y - fall_at.y) / 1.5, 0.5, 2.5)
	var cw: WeakRef = weakref(c)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var x := n.t
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			n.global_position = KA.agiz(pj, cc)
		var uz := S.ease_out(x / 0.15)
		var nab := 1.0 + 0.1 * sin(x * 31.0)
		var ince := 1.0 - 0.85 * clampf((x - 0.95) / 0.3, 0.0, 1.0)   # kaynakta daralır
		m.scale = Vector3(nab * ince, boy * maxf(0.05, uz), maxf(0.05, uz) * yat / 3.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 1.05) / 0.25, 0.0, 1.0))
	p.omur = 1.3
	p.sonme = 0.05
	# yerde ilk temas: iki yana ayrılan yassı diller
	var ct := S.parca(fall_at + Vector3.UP * 0.02, d)
	var cm := S.mi(v, "catal", "W", {"akis": 2.0, "dalga": 0.05, "kopuk": 1.0})
	ct.add_child(cm)
	ct.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out((n.t - 0.1) / 0.35)
		cm.scale = Vector3(0.25 + 1.0 * a, 0.6 + 0.4 * a, 0.4 + 0.8 * a) * (1.0 if n.t > 0.1 else 0.01)
		cm.set_instance_shader_parameter("sonum", clampf((n.t - 1.1) / 0.4, 0.0, 1.0))
	ct.omur = 1.5
	ct.sonme = 0.05
	# düştüğü yerde kabaran yığın
	var dg := S.parca(fall_at, d)
	var dm := S.mi(v, "dag", "W", {"akis": 1.2, "dalga": 0.1, "salinim": 0.05, "kopuk": 1.0})
	dg.add_child(dm)
	dg.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out((n.t - 0.08) / 0.25)
		var iner := clampf((n.t - 1.0) / 0.6, 0.0, 1.0)
		var kab := 1.0 + 0.08 * sin(n.t * 17.0)
		dm.scale = Vector3(0.5 + 0.6 * a + 0.3 * iner, maxf(0.02, a * kab * (1.0 - 0.75 * iner)), 0.5 + 0.6 * a + 0.3 * iner)
		dm.set_instance_shader_parameter("sonum", iner * iner)
	dg.omur = 1.65
	dg.sonme = 0.05


## Göl: savaş suyunun görüntüsü (SavasSuyu.bas t / omur / sonme / bitir ile yönetir). Ön hat ilerledikçe açılır, ortası temiz,
## kıyı halkaları sürer; bitince kenarından geri çekilir.
static func _gol(v: Dictionary, yer: Vector3, d: Vector3) -> S.Parca:
	var g := S.parca(yer, d)
	var yz := S.mi(v, "yuzey", "W", {"akis": 0.35, "dalga": 0.035, "kopuk": 1.0})
	g.add_child(yz)
	yz.scale = Vector3(0.5, 1.0, 0.5)
	var halkalar: Array = []
	for k in 2:
		var h := S.mi(v, "halka", "W", {"akis": 0.8, "dalga": 0.03, "kopuk": 1.0})
		g.add_child(h)
		h.visible = false
		halkalar.append(h)
	g.omur = 7.0   # savaş suyu çağrılmazsa (atan öldü) yine kurur
	g.sonme = 1.5
	g.tik = func(n: S.Parca, _dt: float) -> void:
		var R := clampf((S.ease_out(n.t / 1.2) * 19.0 + 3.0) - 7.5, 0.5, 13.0)
		yz.scale = Vector3(R, 1.0, R)
		for k in 2:   # kıyıya koşan halkalar (1.6 sn, iki tane, döngülü)
			var h: MeshInstance3D = halkalar[k]
			var x := fmod(n.t + k * 0.8, 1.6) / 1.6
			h.visible = n.t > 0.9
			h.scale = Vector3.ONE * R * (0.35 + 0.65 * x) * Vector3(1, 1.0 - 0.5 * x, 1)
			h.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.3, 0.0, 1.0))
	g.son = func(n: S.Parca, x: float) -> void:
		yz.set_instance_shader_parameter("sonum", x)
		yz.position.y = -0.12 * x
		for h in halkalar:
			(h as MeshInstance3D).set_instance_shader_parameter("sonum", maxf(x * 1.5, 0.0))
	return g


## Ön hat: vuruş konisinin (±35°, 22 m) içinde, 1.2 sn'de 3 → 22 m ilerleyen kıvrık parçalar; sonunda dudak kırılıp çözülür
static func _cephe(v: Dictionary, kok: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(kok + d * 10.0)
	var n := PARCA if uzak < 60.0 else 4
	var p := S.parca(kok, d)
	var ps: Array = []
	for i in n:
		var a := deg_to_rad(lerpf(-YAY, YAY, (i + 0.5) / n)) + randf_range(-0.03, 0.03)
		var m := S.mi(v, "cephe%d" % (i % 2), "W", {"akis": 2.6, "dalga": 0.09, "salinim": 0.12, "kopuk": 1.0})
		O.sahne().add_child(m)
		ps.append([m, d.rotated(Vector3.UP, a), randf_range(0.85, 1.1)])
	p.tik = func(x: S.Parca, _dt: float) -> void:
		var tt := x.t
		var R := 3.0 + 19.0 * S.ease_out(tt / 1.2) + maxf(0.0, tt - 1.2) * 4.0
		var gen := 2.0 * deg_to_rad(YAY) * R / n * 1.45 / 4.0
		var h := clampf(tt / 0.2, 0.25, 1.0) * (1.0 - 0.45 * clampf((tt - 0.6) / 0.6, 0.0, 1.0))
		var kir := clampf((tt - 1.2) / 0.35, 0.0, 1.0)
		for e in ps:
			var m: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(m):
				continue
			var dir: Vector3 = e[1]
			var q: Vector3 = kok + dir * R
			m.global_position = Game.jutsu_floor_at(q) + Vector3.UP * 0.02
			S.yonelt(m, dir)
			m.scale = Vector3(gen, h * float(e[2]) * (1.0 - 0.6 * kir), 1.0 + 0.4 * kir)
			m.set_instance_shader_parameter("sonum", kir)
	p.omur = 1.55
	p.sonme = 0.01
	p.tree_exiting.connect(func():
		for e in ps:
			if is_instance_valid(e[0]):
				(e[0] as Node).queue_free())


## Gölde kabarıp köpürerek inen tümsek (0.35 sn kabarır, 0.5 durur, 0.8 sn'de iner)
static func _kabarma(v: Dictionary, yer: Vector3) -> void:
	if O.kamera_uzak(yer) > 80.0:
		return
	var p := S.parca(yer, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	var m := S.mi(v, "kabarma", "W", {"akis": 0.8, "dalga": 0.08, "kopuk": 1.0})
	p.add_child(m)
	var s := randf_range(0.8, 1.2)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.35)
		var iner := clampf((n.t - 0.85) / 0.8, 0.0, 1.0)
		m.scale = Vector3(s * (0.6 + 0.4 * a + 0.3 * iner), maxf(0.02, s * a * (1.0 - iner)), s * (0.6 + 0.4 * a + 0.3 * iner))
		m.set_instance_shader_parameter("sonum", iner * 0.8)
	p.omur = 1.65
	p.sonme = 0.01
