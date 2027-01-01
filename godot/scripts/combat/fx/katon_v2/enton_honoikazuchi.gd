extends RefCounted
## Enton: Honoikazuchi v2 (Katon rehberi kart 33, palet B, kaynak refs/fx/enton_honoikazuchi): bedene sarılı siyah ateşten bir anda açılan radyal dikenler.
## Oynanış eskisiyle birebir (katon_fx_c.enton_honoikazuchi, MsArts): meşguliyet 1.1, "cast" 1.1, Amaterasu odak parlaması;
## 0.38 sn'de (yapan yaşıyorsa) "cast_out" 1.5, merkez göğüs (0.9 m), yarıçap 5.2: 1.0 çarpan (itme 10, kaldırma 2, kanama 3, savunma deler),
## değen herkese Amaterasu (6 sn, 0.08 çarpan); sarsıntı 0.7, delme sesi.
## Görsel: plan/blender/katon/v2/enton_honoikazuchi.py → data/fx_enton_honoikazuchi.bin. Önce bedeni saran kara kabuk (savunma hali),
## sonra kabuk yüzeyinden kalın tabanlı, iğne uçlu, kırık kenarlı dikenler (aralarda açık sektörler) 0.09 sn'de açılır; uçlar bir an kalıp
## merkezden kopar, kıymıklar savrulur. Yerde etkin alan sınırı (üstten bütün alan görülür). Mor yalnız kenarda; ışık yok (kara alev).

const ID := "enton_honoikazuchi"
const BOYA := {
	"kabuk": [Vector3(0.004, 0.002, 0.007), Vector3(0.018, 0.009, 0.032), Vector3(0.11, 0.05, 0.19), Vector3(0.3, 0.17, 0.42), {"sik": Vector2(1.4, 3.5), "kontrast": 1.1, "yirt": 0.4, "delik": 0.08, "kontur": 0.05}],
	"diken": [Vector3(0.004, 0.002, 0.007), Vector3(0.022, 0.011, 0.04), Vector3(0.24, 0.11, 0.38), Vector3(0.65, 0.42, 0.85), {"sik": Vector2(0.45, 6), "kontrast": 1.2, "yirt": 0.14, "kontur": 0.04}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## B paleti: mat siyah dolgu ağırlıklı, mor yalnız en açık bantta (küçük)
const PAL := ["83529D", "5A3878", "2B1A3E", "1A1026", "0B0911", "0B0911"]


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 1.1)
	MsArts._anim(c, "cast", 1.1)
	Amaterasu.focus_flash(c)
	if not v.is_empty():
		_kabuk(c, v)
	Sfx.play("fire", c.global_position, 0.6)
	Sfx.play("charge", c.global_position, 0.6, 0.35)   # gerilme
	MsArts._later(0.38, func():
		var c_l0: Node3D = __cw.get_ref()
		if not MsArts._alive(c_l0):
			return
		MsArts._anim(c_l0, "cast_out", 1.5)
		var ctr = c_l0.global_position + Vector3.UP * 0.9
		var R = 5.2
		if not v.is_empty():
			_dikenler(v, ctr, R)
		# --- oynanış (eski kayıttan birebir)
		var small = MsArts._inf(c_l0, "enton_honoikazuchi", 0.08, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
		for f in Combat.hit_sphere(c_l0, ctr, R, MsArts._inf(c_l0, "enton_honoikazuchi", 1.0, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "element": "katon", "bleed": 3.0, "hitstop": 0.09, "pierce_guard": true})):
			if MsArts._alive(f):
				Amaterasu.ignite(c_l0, f, f.global_position, 6.0, small)
		MsArts._shake(0.7)
		Sfx.play("hit_blade", ctr, 0.7))


## Savunma kabuğu: bedeni saran ağır kara diller (aşağıdan sarılarak kalkar), 1.0 sn'de silinir (eski süre)
static func _kabuk(c: Node3D, v: Dictionary) -> void:
	var boy := float(c.get("height")) if c.get("height") != null else 1.8
	var w := Node3D.new()
	c.add_child(w)
	w.position = Vector3(0, 0.1, 0)
	var m := O.mi(v, "kabuk", _boya("kabuk"), {"dalga": 0.05, "salinim": 0.08, "akis": 3.0})
	w.add_child(m)
	var s := boy / 1.8
	O.surec(w, 1.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var sik := clampf((x - 0.3) / 0.08, 0.0, 1.0)   # dikenler çıkmadan önce kabuk içe sıkışır
		w.scale = Vector3(1.0 - 0.15 * sik, maxf(0.1, u), 1.0 - 0.15 * sik) * s
		m.set_instance_shader_parameter("isi", 0.6 + 0.4 * sik)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.5, 0.0, 1.0)))


## Radyal dikenler + yer sınırı + kopan kıymıklar
static func _dikenler(v: Dictionary, ctr: Vector3, R: float) -> void:
	var M := _boya("diken")
	var uzak := O.kamera_uzak(ctr)
	var yonler := []
	for k in 12:   # çevreye yatık on iki diken (aralarda açık sektör kalır)
		var a = k * TAU / 12.0 + randf_range(-0.12, 0.12)
		yonler.append((Vector3(sin(a), 0, cos(a)) + Vector3.UP * randf_range(0.05, 0.45)).normalized())
	if uzak < 30.0:
		for k in 4:   # yukarı kalkan dört diken (kaynakta her yöne)
			var a = k * TAU / 4.0 + 0.4
			yonler.append((Vector3(sin(a), 0, cos(a)) * 0.6 + Vector3.UP * randf_range(0.7, 1.1)).normalized())
	for i in yonler.size():
		var dir: Vector3 = yonler[i]
		var len := R * randf_range(0.8, 1.1) * (0.75 if i >= 12 else 1.0)
		var w := randf_range(1.6, 2.2)
		var sp := O.mi(v, "diken%d" % (i % 2), M, {"dalga": 0.02, "salinim": 0.0, "akis": 2.0})
		O.sahne().add_child(sp)
		var bz := Basis.looking_at(dir, Vector3.UP if absf(dir.y) < 0.95 else Vector3.RIGHT)
		var p0 := ctr + dir * 0.3
		sp.global_transform = Transform3D(bz * Basis.from_scale(Vector3(w, w, 0.05)), p0)
		var st := {"kop": false}
		O.surec(sp, 0.85, func(x: float):
			# 0-0.09 açılış (kuvartik), 0.09-0.54 bekleme, sonra uçlar merkezden kopar ve söner
			var u := 1.0 - pow(1.0 - clampf(x / 0.09, 0.0, 1.0), 4.0)
			var kop := clampf((x - 0.54) / 0.31, 0.0, 1.0)
			sp.global_transform = Transform3D(bz * Basis.from_scale(Vector3(w * (1.0 - 0.3 * kop), w * (1.0 - 0.3 * kop), maxf(0.05, u * len))), p0 + dir * (1.4 * kop * kop))
			sp.set_instance_shader_parameter("isi", 1.0 - 0.5 * kop)
			sp.set_instance_shader_parameter("sonum", kop)
			if kop > 0.0 and not st["kop"]:
				st["kop"] = true
				if uzak < 40.0 and i % 2 == 0:
					_kiymik(v, M, p0 + dir * len * 0.85, dir))
	# yerde etkin alan sınırı (üst kamerada bütün alan okunur)
	var g := Game.jutsu_floor_at(ctr)
	if ctr.y - g.y < 3.0:
		var sn := O.mi(v, "sinir", M, {"dalga": 0.0, "salinim": 0.0, "akis": 1.0, "ton_kay": 0.15})
		O.sahne().add_child(sn)
		sn.global_position = g + Vector3.UP * 0.03
		sn.rotation.y = randf() * TAU
		O.surec(sn, 0.9, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.09, 0.0, 1.0), 3.0)
			sn.scale = Vector3(R * u, 1.0, R * u)
			sn.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.4, 0.0, 1.0)))
	Sfx.play("hit_blade", ctr, 0.5, 0.8)   # toplu delme


## Kopan uçtan savrulan kara kıymıklar
static func _kiymik(v: Dictionary, M: Material, p: Vector3, dir: Vector3) -> void:
	for j in 3:
		var pc := O.mi(v, "parca", M, {"dalga": 0.0, "salinim": 0.05, "akis": 2.0})
		O.sahne().add_child(pc)
		var yon := (dir + Vector3(randf_range(-0.6, 0.6), randf_range(-0.2, 0.6), randf_range(-0.6, 0.6))).normalized()
		pc.global_position = p
		pc.look_at(p + yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
		pc.scale = Vector3.ONE * randf_range(1.2, 2.0)
		var hiz := randf_range(4.0, 8.0)
		O.surec(pc, 0.45, func(x: float):
			pc.global_position = p + yon * hiz * x + Vector3.DOWN * 3.0 * x * x
			pc.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
