extends RefCounted
## Kuroi Kaminari v2 (Raiton rehberi kart 004): koyu omurgalı delici şimşek (palet B).
## Oynanış eskisiyle birebir (raiton_g10.kuroi_kaminari): meşguliyet 0.9, menzil 24; 0.3 sn'de el konumundan nişana 22 m; isabet bölgesi
## (yapandan, boy 22, açı 6, yükseklik 3) hasar 2.2, knock 14, heavy, stun 1.0, hitstop 0.1; sarsıntı 0.7; "thunder" 0.7.
## Görsel: plan/blender/raiton/v2/kuroi_kaminari.py → data/fx_kuroi_kaminari.bin. Hazırlıkta bileğe içe çekilen ince ışık; kara ana kanal
## (gerçek boy 22 m, hedefin ötesine sürer) 0.06 sn'de uzar; yalnız tek kenarında buz mavisi kırıklar kökten uca ilerler; hedefte ince açık
## yarık + ileri dönük kara kollar; yerde kara yanık. Gece de kara çekirdek ayrı seçilir (kendi ışığı soğuk, gövde mat koyu).

const ID := "kuroi_kaminari"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")
const KARA := ["090B16", "202344", "2E3462"]
const ACIK := ["202344", "B9E6FF", "F2FBFF"]
const KARA_ISIK := Color(0.85, 0.82, 0.7)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var v := O.yukle(ID)
	if not v.is_empty():
		_el(pj, c, v, 0.3)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt != null else null
	pj.after(0.3, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var tx = tw.get_ref() if tw != null else null
		if tx != null and not is_instance_valid(tx):
			tx = null
		var from: Vector3 = pj.hand_pos(cc, true)
		var dir: Vector3 = pj.aim_at(cc, tx, from)
		if not v.is_empty():
			_isin(v, from, dir)
		for e in Combat.hit_zone(cc, cc.global_position, pj.aim_at(cc, tx, from), 22.0, 6.0, 3.0, pj.inf(cc, ID, 2.2, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.1})):
			if e is Node3D and not v.is_empty():
				R.sars(v, "sert_karakol", e, 1.0, KARA)
		if tx != null and is_instance_valid(tx) and not v.is_empty():
			var hp: Vector3 = tx.global_position + Vector3.UP
			_yarik(v, hp, R.yassi(hp - from))
			if hp.y - Game.jutsu_floor_at(hp).y < 2.5:
				R.iz(v, "kara_iz", pj.gp(hp), 3.6 * VFX.yog, 3.6 * VFX.yog, 8.0, hp - from)
		R.isik(from, 4.0, 9.0, 0.3, KARA_ISIK)
		pj.shake(0.7)
		Sfx.play("thunder", from, 0.7))


## Hazırlık: bileğe içe çekilen ince ışık çizgileri (eli izler)
static func _el(pj, c: Node3D, v: Dictionary, sn: float) -> void:
	var m := R.kanal(v, "sert_el", "B", {"titre": 0.02, "sik": 22.0, "yuru": 0.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, sn + 0.04, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not cc.is_inside_tree():
			m.visible = false
			return
		var u := clampf(x / sn, 0.0, 1.0)
		m.global_transform = Transform3D(Basis.looking_at(R.yassi(cc.face_dir()), Vector3.UP).scaled(Vector3.ONE * (1.0 - 0.55 * u)), pj.live_hand(cc, true))
		m.set_instance_shader_parameter("yuru", clampf(x / (sn * 0.7), 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn) / 0.04, 0.0, 1.0)))


## Kara ana kanal + tek kenardaki buz mavisi kırıklar
static func _isin(v: Dictionary, from: Vector3, dir: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(R.bakis(dir), from)
	var a := R.kanal(v, "sert_isin", KARA, {"titre": 0.02, "sik": 10.0, "yuru": 0.0}, 0.95)
	kok.add_child(a)
	var k := R.kanal(v, "sert_kenar", ACIK, {"titre": 0.03, "sik": 24.0, "yuru": 0.0}, 0.6)
	kok.add_child(k)
	O.surec(kok, 0.55, func(x: float):
		a.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		k.set_instance_shader_parameter("yuru", clampf((x - 0.03) / 0.2, 0.0, 2.0))   # kırıklar kökten uca ilerler
		k.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0))
		a.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.2, 0.0, 1.0)))


## Temas: ince açık yarık + yönünü koruyan kara kollar
static func _yarik(v: Dictionary, hp: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), hp)
	var y := R.kanal(v, "sert_yarik", ACIK, {"titre": 0.01, "sik": 30.0}, 0.5)
	kok.add_child(y)
	var kk := R.kanal(v, "sert_karakol", KARA, {"titre": 0.03, "sik": 18.0, "yuru": 0.0}, 0.95)
	kok.add_child(kk)
	O.surec(kok, 0.4, func(x: float):
		y.scale = Vector3(1.0, 0.3 + 0.7 * clampf(x / 0.05, 0.0, 1.0), 1.0)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.15, 0.0, 1.0))
		kk.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		kk.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.2, 0.0, 1.0)))
