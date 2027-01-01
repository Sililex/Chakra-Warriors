extends RefCounted
## Uchiha Ryū: Higasa no Mai v2 (Katon rehberi kart 35, palet F, kaynak refs/fx/uchiha_ryu_higasa_no_mai): tantō ucundan ayrılıp açılan ince alev halesi.
## Oynanış eskisiyle birebir (katon_g9.higasa, MsArts): menzil 24, hedefe dönüş, meşguliyet 0.85, "slash_a" 1.5, alevli tantō sağ elde 0.8 sn;
## 0.22 sn'de (yaşıyorsa) hale göğüs (1.1 m) + 1 m önden çıkar, 0.55 sn'de 20 m ilerler, yarıçap 1.6 → 7.1; her karede
## (konum + yön*R*0.5) merkezli R*0.75 yarıçapta 1.0 çarpan (itme 7, yanma 4, yön), herkese bir kez.
## Görsel: plan/blender/katon/v2/uchiha_ryu_higasa_no_mai.py → data/fx_uchiha_ryu_higasa_no_mai.bin. Kesici kenarda başlayan hilal, bırakılınca
## İNCELEREK genişler (gölgelendirici yayı merkez çizgisine çeker), iç boşluk açık; hale dünyada kalır (bilekle geri dönmez);
## çarpan kesimden geriye ince turuncu tüyler savrulur. Atış klibi k_uchiha_ryu_higasa_no_mai 60 kare/sn (zamanlama aynı).

const ID := "uchiha_ryu_higasa_no_mai"
const BOYA := {
	"hale": [Vector3(0.3, 0.018, 0.03), Vector3(1.8, 0.26, 0.02), Vector3(3.2, 1.5, 0.08), Vector3(6, 5, 2), {"sik": Vector2(0.6, 8), "kontrast": 1.7, "yirt": 0.5, "kontur": 0.1}],
	"tuy": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(0.7, 4), "kontrast": 1.4, "yirt": 0.65, "kontur": 0.1}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")

static var _hm: ShaderMaterial = null


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Hale malzemesi: ortak bantlı alev + "incel" (0 tam kalınlık, 1 merkez çizgiye çekilmiş; yay yarıçapı modelde 4 m)
static func _hale_mat() -> ShaderMaterial:
	if _hm == null:
		var code: String = O.ALEV_SH
		code = code.replace("instance uniform float evre = 0.0;", "instance uniform float evre = 0.0;\ninstance uniform float incel = 0.0;")
		code = code.replace("\tvc = COLOR.rgb;\n\tfloat t = TIME + vc.g * 7.0 + evre;\n\tfloat r = vc.r;\n\t// akan",
			"\tvc = COLOR.rgb;\n\tfloat L = length(VERTEX.xy);\n\tif (L > 0.01) { VERTEX.xy *= (4.0 + (L - 4.0) * (1.0 - incel)) / L; VERTEX.z *= 1.0 - 0.5 * incel; }\n\tfloat t = TIME + vc.g * 7.0 + evre;\n\tfloat r = vc.r;\n\t// akan")
		var sh := Shader.new()
		sh.code = Game.sh(code)
		_hm = ShaderMaterial.new()
		_hm.shader = sh
		var renk: Array = O.AILE["F"]
		for k in 6:
			_hm.set_shader_parameter("c%d" % k, Color(renk[k]))
		_hm.set_shader_parameter("parlak", 1.15)
	return _hm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var tg = Jutsu._tg(c, t, 24.0)
	var d = MsArts._turn(c, MsArts._aim_fn(c, tg, 12.0).call())
	pj.busy(c, 0.85)
	MsArts._anim(c, "slash_a", 1.5)
	var ba = pj.bone_attach(c, "RightHand")
	if ba and not v.is_empty():
		var kl := Node3D.new()
		ba.add_child(kl)
		kl.rotation.y = PI   # kılıç elde +Z boyunca uzanır
		kl.add_child(O.mi(v, "tanto", O.duz_mat(Color(0.62, 0.64, 0.68))))
		var kp := O.mi(v, "kaplama", _boya("hale"), {"dalga": 0.015, "salinim": 0.04, "akis": 5.0})
		kl.add_child(kp)
		kp.scale = Vector3(1, 0.2, 1)
		O.surec(kl, 0.8, func(x: float):
			kp.scale = Vector3(1.0, minf(1.0, 0.2 + x / 0.12), 1.0)   # alev ağız boyunca kökten uca yalar
			kp.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.25, 0.0, 1.0)))
		pj.free_after(0.8, ba)
	elif ba:
		pj.free_after(0.8, ba)
	Sfx.play("fire", c.global_position, 1.3)
	Sfx.play("clink", c.global_position, 1.4, 0.5)   # kısa metal şakırtısı
	MsArts._later(0.22, func():
		var c_l1: Node3D = __cw.get_ref()
		if not MsArts._alive(c_l1):
			return
		var from = c_l1.global_position + Vector3.UP * 1.1 + d * 1.0
		var yay: MeshInstance3D = null
		var b0 := Basis.looking_at(d, Vector3.UP) * Basis(Vector3.BACK, -0.5)   # ters omuzdan aşağı-dışa savuruş: çapraz hilal
		if not v.is_empty():
			yay = O.mi(v, "hale", _hale_mat(), {"dalga": 0.03, "salinim": 0.05, "akis": 5.0, "ton_kay": 0.15})
			O.sahne().add_child(yay)
			yay.global_transform = Transform3D(b0 * Basis.from_scale(Vector3.ONE * 0.4), from)
			if O.kamera_uzak(from) < 30.0:
				var kr := O.kor(14, 1.0, Vector3(0, 0, 1), 40.0, 1.0, 3.0)
				kr.position = Vector3(0, 3.6, 0)
				yay.add_child(kr)
			O.isik(yay, 3.0, 9.0)
		# --- oynanış (eski kayıttan birebir)
		var inf = MsArts._inf(c_l1, ID, 1.0, {"knock": 7.0, "kind": "heavy", "element": "katon", "burn": 4.0, "dir": d})
		var hit: Array = []
		var tw = MsArts._tw()
		var yay_kutu := [yay]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(x: float):
			var yay_can = VFX.canli(yay_kutu)
			var c_l2: Node3D = __cw.get_ref()
			var R = 1.6 + x * 5.5   # hale ilerledikçe açılır
			var pos = from + d * x * 20.0
			if is_instance_valid(yay_can):
				yay_can.global_transform = Transform3D(b0 * Basis.from_scale(Vector3.ONE * R / 4.0), pos)
				yay_can.set_instance_shader_parameter("incel", clampf(x * 1.3, 0.0, 0.75))   # genişledikçe incelir
				yay_can.set_instance_shader_parameter("isi", 1.0 - 0.4 * x)
				yay_can.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.3, 0.0, 1.0))
			if MsArts._alive(c_l2):
				for f in Combat.hit_sphere(c_l2, pos + d * R * 0.5, R * 0.75, inf, hit):
					hit.append(f)
					if not v.is_empty():
						_tuy(v, MsArts._chest(f), d), 0.0, 1.0, 0.55)
		tw.tween_callback(func():
			if is_instance_valid(yay):
				yay.queue_free())
		Sfx.play("whoosh", from, 0.8))   # kayan ıslık


## Çarpan kesimden geriye savrulan ince turuncu tüyler
static func _tuy(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var F := _boya("tuy")
	var l := O.isik(O.sahne(), 3.0, 5.0)
	if l:
		l.global_position = p
		l.get_tree().create_timer(0.25).timeout.connect(l.queue_free)
	for j in 5:
		var m := O.mi(v, "tuy", F, {"dalga": 0.0, "salinim": 0.08, "akis": 4.0, "isi": 0.55})
		O.sahne().add_child(m)
		var yon := (d + Vector3(randf_range(-0.6, 0.6), randf_range(-0.1, 0.7), randf_range(-0.6, 0.6))).normalized()
		m.global_position = p
		m.look_at(p + yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
		m.scale = Vector3.ONE * randf_range(0.8, 1.3)
		var hiz := randf_range(3.0, 6.0)
		O.surec(m, 0.4, func(x: float):
			m.global_position = p + yon * hiz * x * (1.0 - 0.5 * x)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	Sfx.play("fire", p, 1.5, 0.4)
