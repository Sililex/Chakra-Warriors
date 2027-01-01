extends RefCounted
## Daikamaitachi no Jutsu v2 (Fūton rehberi kart 007, palet B): dev yelpazeden katmanlı kesik bombardımanı.
## Oynanış eskisiyle birebir (futon_g5.daikamaitachi_no_jutsu): meşguliyet 1.1, savuruş hareketi, elde yelpaze yoksa Temari yelpazesi
## (üç ay, 1.3 sn); 0.2 sn sonra saç / kumaş savrulması, 12 kesik (0.04 sn arayla, 3 + 2k m önde, yanlara ±6 m, 0.6-3.5 m yükseklik),
## her kesiğin altında yarık zemin (1.2 m, 5 sn); 32 m / 40° / 6 m alan vuruşu (çarpan 2.0, savurma 26, kaldırma 6, ağır, kanama 5), sarsıntı 1.0.
## Görsel: plan/blender/futon/v2/daikamaitachi_no_jutsu.py → data/fx_daikamaitachi_no_jutsu.bin. Üç farklı geniş hilal, farklı eğimlerde
## art arda 8 m ilerler (tek Kamaitachi yayından katmanlarla ayrılır); kenarlarda yırtık yapraklar sürüklenir; isabet alanlar farklı
## yüksekliklerde kısa dilim; yerde yarık izi ve toz.

const ID := "daikamaitachi_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const FANS := ["temari_ogi", "temari_ogi_1", "temari_ogi_2", "temari_ogi_3", "yelpaze", "bashosen", "gunbai"]


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	pj.anim(c, "slash_c", 1.0)
	if not FANS.has(pj._held_or(c, "")):
		var md = c.get("model")
		if md != null and md.has_method("hold_temp"):
			md.hold_temp("temari_ogi_3", 1.3, "Right")
	var d = pj.fwd(c, t)
	var v := O.yukle(ID)
	var hc := Y.zayif(c)
	pj.after(0.2, func():
		var cc = Y.al(hc)
		if not pj.live(cc):
			return
		var o = cc.global_position + Vector3.UP * 1.4
		var yd := _yatay(d)
		var side := yd.cross(Vector3.UP)
		Dangle.gust(o + d * 15.0, d * 28.0, 20.0, 0.7)
		for k in 12:
			pj.after(k * 0.04, func():
				var c2 = Y.al(hc)
				if c2 == null:
					return
				var q: Vector3 = c2.global_position + yd * (3.0 + k * 2.0) + side * randf_range(-6.0, 6.0) + Vector3.UP * randf_range(0.6, 3.5)
				if not v.is_empty():
					_kesik(v, q, yd, k)
				GroundFX.add(pj.gp(q), "cracked", 1.2, 5.0))
		var vurulan: Array = Combat.hit_zone(cc, cc.global_position, d, 32.0, 40.0, 6.0, pj.inf(cc, ID, 2.0, {"knock": 26.0, "launch": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 5.0, "dir": d}))
		pj.shake(1.0)
		if not v.is_empty():
			for i in vurulan.size():
				var f = vurulan[i]
				if is_instance_valid(f):
					_dilim(v, f, yd, i)
			if O.kamera_uzak(o) < 45.0:
				_yapraklar(v, cc.global_position, yd, side))
	Sfx.play("wind", c.global_position, 0.4)


## Bir kesik: kendi eğiminde 0.6 sn'de 8 m ilerler; ortası önde açılır, uçlar geriden; yerde yarık izi
static func _kesik(v: Dictionary, q: Vector3, yd: Vector3, k: int) -> void:
	var kok := Node3D.new()
	Y.koy(kok, q, yd)
	kok.rotate_object_local(Vector3.FORWARD, randf_range(-0.8, 0.8))
	var m := O.mi(v, "yay%d" % (k % 3), O.akim("B"), {"bosluk": 0.15, "akis": 9.0, "yuru": 0.0})
	kok.add_child(m)
	var s := randf_range(0.75, 1.1)
	m.scale = Vector3.ONE * s
	O.surec(kok, 0.6, func(x: float):
		kok.global_position = q + yd * 8.0 * (x / 0.6)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.15, 0.0, 1.0)))
	var g := FL.floor_at(q)
	if q.y - g.y < 4.0:
		O.YI.ekle(g, 1.2, O.YI.YARIK, 5.0, yd)
		if k % 3 == 0:
			Y.zemin(g, 1.4, yd, 4, 0.8, false)
	if k % 3 == 0:
		Sfx.play("wind", q, 2.2 + randf() * 0.4, 0.35)   # üst üste keskin ıslıklar


## İsabet: ayrı yüksekliklerde kısa dilim
static func _dilim(v: Dictionary, f: Node3D, yd: Vector3, i: int) -> void:
	var boy := float(f.get("height")) if f.get("height") != null else 1.8
	var oran: float = [0.35, 0.65, 0.85][i % 3]
	var p: Vector3 = f.global_position + Vector3.UP * boy * oran
	var k := Node3D.new()
	Y.koy(k, p - yd * 0.35, -yd)
	k.rotate_object_local(Vector3.FORWARD, randf_range(-1.0, 1.0))
	var m := O.mi(v, "dilim", O.akim("B"), {"bosluk": 0.0, "akis": 10.0, "yuru": 0.0})
	k.add_child(m)
	O.surec(k, 0.24, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.03, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.16, 0.0, 1.0)))


## Kenarlarda sürüklenen yırtık yapraklar (opak, ormanda yeşil, başka yerde kuru)
static func _yapraklar(v: Dictionary, cp: Vector3, yd: Vector3, side: Vector3) -> void:
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("6E9A3A") if FL.has_leaves(cp) else Color("A08A5A")
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in 10:
		var m := MeshInstance3D.new()
		m.mesh = (v["m"] as Dictionary).get("yaprak")
		m.material_override = mt
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		O.sahne().add_child(m)
		var s := 1.0 if i % 2 == 0 else -1.0
		var p0 := cp + side * s * randf_range(5.0, 8.0) + yd * randf_range(2.0, 10.0) + Vector3.UP * randf_range(0.5, 3.0)
		var hiz := yd * randf_range(10.0, 16.0) + side * s * randf_range(1.0, 3.0) + Vector3.UP * randf_range(0.5, 2.0)
		var don := Vector3(randf(), randf(), randf()) * 12.0
		m.global_position = p0
		O.surec(m, 1.3, func(x: float):
			m.global_position = p0 + hiz * x + Vector3(0, -1.5, 0) * x * x
			m.rotation = don * x
			m.scale = Vector3.ONE * (1.0 - clampf((x - 1.0) / 0.3, 0.0, 1.0)))
