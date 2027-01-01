extends RefCounted
## Doton: Kaido Shōkutsu v2 (Doton rehberi kart 017, palet T): derin kırık ve yukarı savrulan zemin katları.
## Oynanış eskisiyle birebir (DotonFXB.kaido_shokutsu): meşguliyet 0.9, hedef 20 m (yoksa 9 m önde zemin); atışta yarık zemin
## (5.5 x destan), 0.45 sn'de yarık zemin (8 x destan) + 4.5 m içine hasar 1.5 (itme 4, fırlatma 18, ağır, doton) + sarsıntı 0.9.
## Görsel: plan/blender/doton/v2/doton_kaido_shokutsu.py → data/fx_doton_kaido_shokutsu.bin.
##   0.00-0.45 hazırlık: hedefin altında zikzak kırık merkezden iki uca açılır (fiziksel engel yok, yalnız çizgi)
##   0.40-0.58 açılış : yarığın iki yanındaki kalın zemin katları menteşeden kalkar (iki yanda ters eğim; kırık iç yüzde katlar),
##                      arada koyu derin yarık açılır
##   0.45      sonuç  : biri fırlatıldıysa iri taşlar ve kırıntı yukarı savrulur; kimse yoksa toz ve kırıntı yarığa düşer (içeri)
##   1.45-2.05 kapanış: katlar geri yatar ve gömülür, yarık kapanır, çizgi silinir
## Yarık zeminin kendisi (yavaşlatan bölge) eski oynanış izinden, görseli bu dosyada.

const ID := "doton_kaido_shokutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
## levha yerleşimi (Blender'daki önizlemeyle aynı): [yan, boy ekseninde merkez (Godot -Z), varyant, eğim derece]
const LEV := [[1, 2.75, 0, 31.0], [1, -0.05, 1, 36.0], [1, -2.8, 2, 27.0], [-1, -2.75, 1, 29.0], [-1, 0.05, 2, 34.0], [-1, 2.8, 0, 26.0]]
const MENTESE := 2.05


## eski yarık zemin izi (birebir): büyük yarık üstünden geçeni yavaşlatır; boy destan ölçeğiyle büyür
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var ileri: Vector3 = pj.fwd(c, t)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.basis = D.yaw_baz(ileri)
	var uzak := O.kamera_uzak(at)
	_gorsel(v, kok, at, uzak)
	# --- oynanış (eski: yükselen kütlenin 0.45 sn'lik tween'i; atan ölse de vurur)
	var tw := kok.create_tween()
	tw.tween_interval(0.45)
	tw.tween_callback(func():
		_zone(at, 8.0)
		var vurulan: Array = pj.hit(c, at + Vector3.UP, 4.5, pj.inf(c, ID, 1.5, {"knock": 4.0, "launch": 18.0, "kind": "heavy", "element": "doton"}))
		pj.shake(0.9)
		_sonuc(v, kok, at, uzak, not vurulan.is_empty()))
	_zone(at, 2.2 * 2.5, 6.0)
	Sfx.play("earth", at, 0.6)


## zikzak çizgi + yarık + zemin katları; tek süreç her karede (60+ FPS)
static func _gorsel(v: Dictionary, kok: Node3D, at: Vector3, uzak: float) -> void:
	var ym := D.yer_mat("T", at, 5.0)
	var zz := D.yer_mi(v, "zikzak", ym, 6.0)
	kok.add_child(zz)
	zz.set_instance_shader_parameter("sonum", 1.0)
	var yr := D.yer_mi(v, "yarik", ym, 6.0)
	kok.add_child(yr)
	yr.visible = false
	var tas := O.tas("T")
	var lev := []
	for L in LEV:
		var s: float = L[0]
		var h := Node3D.new()
		kok.add_child(h)
		var yerel := Vector3(MENTESE * s, 0.0, L[1])
		var dunya := kok.global_transform * yerel
		yerel.y = Game.jutsu_floor_at(dunya + Vector3.UP).y - at.y
		h.position = yerel + Vector3.DOWN * 1.0
		var m := O.mi(v, "tas_levha_%d" % int(L[2]), tas)
		h.add_child(m)
		h.visible = false
		lev.append([h, yerel, deg_to_rad(L[3]) * randf_range(0.9, 1.1), m, 0.0 if s > 0.0 else PI])
	var toz_cikti := [false]
	O.surec(kok, 2.15, func(x: float):
		# hazırlık: zikzak merkezden açılır, sonda silinir
		zz.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.42, x) + D.ss(1.6, 2.05, x))
		# yarık: eni açılır / kapanır (içi koyu derinlik)
		var ac := D.ss(0.42, 0.56, x) * (1.0 - D.ss(1.45, 1.95, x))
		yr.visible = ac > 0.02
		yr.scale = Vector3(maxf(ac, 0.02), 0.4 + 0.6 * ac, 1.0)
		for e in lev:
			var h: Node3D = e[0]
			var m: MeshInstance3D = e[3]
			var kalk := D.geri(0.4, 0.58, x) * (1.0 - D.ss(1.45, 2.0, x))
			h.visible = x > 0.39
			h.position = (e[1] as Vector3) + Vector3.UP * (lerpf(-1.0, 0.12, D.ss(0.4, 0.5, x)) - 1.1 * D.ss(1.5, 2.05, x))
			var aci: float = e[2] * kalk * (1.0 - 0.08 * D.ss(0.6, 1.4, x))
			h.basis = Basis(Vector3.UP, e[4]) * Basis(Vector3(0, 0, 1), -aci)
			m.set_instance_shader_parameter("titre", 0.025 * (1.0 - D.ss(0.45, 0.62, x)) if x > 0.42 else 0.0)
			m.set_instance_shader_parameter("sonum", D.ss(1.8, 2.1, x))
		if x > 0.42 and not toz_cikti[0]:
			toz_cikti[0] = true
			# katlar kalkarken menteşe dibinden kısa toz (ayak hizasında)
			for s in [-1.0, 1.0]:
				D.toz(kok.global_transform * Vector3(MENTESE * s * 0.8, 0.2, 0.0), 10, 1.2, kok.global_basis * Vector3(s, 0.6, 0), 35.0, 1.5, 3.5, "T", 0.7, uzak))


## sonuç yönü: fırlatıldıysa taşlar yukarı; kimse yoksa toz ve kırıntı yarığa içeri düşer
static func _sonuc(v: Dictionary, kok: Node3D, at: Vector3, uzak: float, firlatti: bool) -> void:
	if not is_instance_valid(kok):
		return
	Sfx.play("boom", at, 0.7, 0.5)
	var tas := O.tas("T")
	if firlatti:
		var n := 9 if uzak < 30.0 else (5 if uzak < 60.0 else 0)
		for i in n:
			var z := randf_range(-3.2, 3.2)
			var p0 := kok.global_transform * Vector3(randf_range(-0.3, 0.3), 0.2, z)
			var hz := (Vector3(randf_range(-0.25, 0.25), 1.0, randf_range(-0.2, 0.2))).normalized() * randf_range(9.0, 14.0)
			D.parca(v, "tas_parca_%d" % (i % 3), tas, p0, hz, randf_range(0.7, 1.2), 1.5)
		D.toz(at + Vector3.UP * 0.3, 24, 1.0, Vector3.UP, 14.0, 7.0, 12.0, "T", 1.0, uzak)
	else:
		# düşme: dudaklardan yarığa içeri dökülen kırıntı ve toz
		for s in [-1.0, 1.0]:
			var p := kok.global_transform * Vector3(0.9 * s, 0.35, 0.0)
			var yon := (kok.global_basis * Vector3(-s, -0.5, 0.0)).normalized()
			D.toz(p, 12, 1.4, yon, 25.0, 1.5, 3.0, "T", 0.8, uzak, -9.0)
		if uzak < 40.0:
			for i in 4:
				var s := 1.0 if i % 2 == 0 else -1.0
				var p0 := kok.global_transform * Vector3(1.0 * s, 0.4, randf_range(-2.5, 2.5))
				D.parca(v, "tas_parca_%d" % (i % 3), tas, p0, kok.global_basis * Vector3(-s * 2.0, 1.5, 0.0), randf_range(0.5, 0.8), 1.0)
