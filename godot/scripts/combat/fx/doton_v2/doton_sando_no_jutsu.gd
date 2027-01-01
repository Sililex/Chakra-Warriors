extends RefCounted
## Doton: Sando no Jutsu v2 (Doton rehberi kart 021, palet S): karşılıklı iki büyük kaya duvarı.
## Oynanış eskisiyle birebir (DotonFXB.sando_no_jutsu): hedef 18 m (yoksa yalnız meşguliyet), meşguliyet 0.9; iki yanda (3.5 m)
## yarık zemin (3.08 x destan); 0.45 sn'de (atan yaşıyorsa) 2.0 m içine hasar 1.8 (itme yok, ağır, doton) + sersemletme 1.5 + sarsıntı 0.8.
## Görsel: plan/blender/doton/v2/doton_sando_no_jutsu.py → data/fx_doton_sando_no_jutsu.bin.
##   0.00-0.30 hedefin iki yanında iki paralel toprak temeli kabarır, duvarlar dik yükselir
##   0.30-0.45 duvarlar dik duruşlarını koruyarak merkeze kayar, boşluk daralır; İKİSİ AYNI KAREDE kapanır
##   0.45      birleşim çizgisinden dik dar toz ve ufak kıymıklar fışkırır
##   2.05-2.55 duvarlar toprağa geri iner (sersemletme süresi); hedef ölürse hemen açılıp iner.

const ID := "doton_sando_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
const T2 := 0.45      # duvar yarı kalınlığı (iç yüz merkezde birleşir)
const BOY := 3.4


static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var side: Vector3 = (tt.global_position - c.global_position).cross(Vector3.UP).normalized()
	for sx in [-1.0, 1.0]:
		_zone(at + side * sx * 3.5, 2.2 * 1.4, 6.0)
	_duvarlar(v, at, side, tt)
	pj.after(0.45, func():
		pj.hit(c, at + Vector3.UP, 2.0, pj.inf(c, ID, 1.8, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
		pj.st(tt, "stun", 1.5)
		pj.shake(0.8))
	Sfx.play("earth", at, 0.6)


static func _duvarlar(v: Dictionary, at: Vector3, side: Vector3, tt: Node3D) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var uzak := O.kamera_uzak(at)
	var tas := O.tas("S")
	var ileri := side.cross(Vector3.UP).normalized()
	var ym := D.yer_mat("S", at, 5.0)
	var duv := []
	for i in 2:
		var sx := -1.0 if i == 0 else 1.0
		# yerel +X = iç yüz (hedefe bakar): -side*sx
		var x := -side * sx
		var bas := Basis(x, Vector3.UP, x.cross(Vector3.UP))
		var dis := at + side * sx * 3.5
		var y0 := Game.jutsu_floor_at(dis + Vector3.UP).y - at.y
		var y1 := Game.jutsu_floor_at(at + side * sx * (T2 + 0.03) + Vector3.UP).y - at.y
		var h := Node3D.new()
		kok.add_child(h)
		h.basis = bas
		var m := O.mi(v, "tas_duvar_%d" % i, tas)
		h.add_child(m)
		h.visible = false
		var tm := D.yer_mi(v, "temel", ym, 4.0)
		tm.basis = bas
		tm.position = side * sx * 3.5
		tm.set_instance_shader_parameter("sonum", 1.0)
		kok.add_child(tm)
		duv.append({"h": h, "m": m, "tm": tm, "sx": sx, "y0": y0, "y1": y1})
	var dur := {"kapandi": false, "erken": -1.0, "toz": false}
	var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(kok, 2.6, func(x: float):
		var tt_g: Node3D = VFX.canli(tt_k)
		if dur["erken"] < 0.0 and x < 2.05 and not (tt_g != null and is_instance_valid(tt_g) and not tt_g.is_dead()):
			dur["erken"] = maxf(x, 0.46)
		var bit: float = dur["erken"] if dur["erken"] >= 0.0 else 2.05
		var cik := D.geri(0.0, 0.3, x, 1.1)                      # dik yükseliş
		var kay := D.ss(0.3, 0.45, x)                             # merkeze kayma (ikisi aynı eğri)
		kay = kay * kay                                           # sona doğru hızlanır
		var in_ := D.ss(bit, bit + 0.5, x)
		for e in duv:
			var h = e["h"]
			var sx: float = e["sx"]
			h.visible = x > 0.02
			var d := lerpf(3.5, T2 + 0.03, kay)
			var y := lerpf(e["y0"], e["y1"], kay) - BOY * (1.0 - cik) - (BOY + 0.7) * in_
			h.position = side * sx * d + Vector3.UP * y
			var m = e["m"]
			m.set_instance_shader_parameter("titre", 0.03 * (1.0 - D.ss(0.0, 0.3, x)) + 0.05 * D.ss(0.45, 0.47, x) * (1.0 - D.ss(0.47, 0.62, x)))
			m.set_instance_shader_parameter("sonum", D.ss(bit + 0.3, bit + 0.5, x))
			var tm = e["tm"]
			tm.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.12, x) + D.ss(0.6, 1.1, x))
			tm.scale = Vector3(1.0, 0.2 + 0.8 * D.ss(0.0, 0.15, x), 1.0)
		if x >= 0.45 and not dur["kapandi"]:
			dur["kapandi"] = true
			_birles(v, tas, at, ileri, uzak)
		if x > 0.05 and not dur["toz"]:
			dur["toz"] = true
			for e in duv:
				D.toz(at + side * e["sx"] * 3.5 + Vector3.UP * 0.2, 10, 1.6, Vector3.UP, 40.0, 1.5, 3.5, "S", 0.7, uzak))


## birleşim çizgisi: dik dar toz perdesi + ufak kıymıklar (çizgi boyunca)
static func _birles(v: Dictionary, tas: Material, at: Vector3, ileri: Vector3, uzak: float) -> void:
	Sfx.play("hit_heavy", at, 0.55, 0.9)
	for k in 3:
		var p := at + ileri * (k - 1) * 1.4 + Vector3.UP * 3.2
		D.toz(p, 10, 0.2, Vector3.UP, 8.0, 3.5, 7.0, "S", 0.8, uzak)
	if uzak < 45.0:
		for i in 6:
			var p := at + ileri * randf_range(-1.8, 1.8) + Vector3.UP * randf_range(1.5, 3.3)
			D.parca(v, "tas_kiymik_%d" % (i % 3), tas, p, ileri * randf_range(-2.5, 2.5) + Vector3.UP * randf_range(3.0, 6.0), randf_range(0.8, 1.2), 1.0)
