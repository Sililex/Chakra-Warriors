extends RefCounted
## Fūton: Rasengan v2 (Fūton rehberi kart 016, palet R): ele bağlı, dışı rüzgâr lifli Rasengan (şuriken kanadı doğmaz).
## Oynanış eskisiyle birebir (futon_fx_c.futon_rasengan): hedef 7 m, meşguliyet 1.0, sağ ele bağlı 1.0 sn; 0.45 sn'de hedefe atılış
## (ileri hız 16, hedef yoksa 4), 0.15 sn sonra göğüs hizası + 1.2 m önde 2.4 m vuruş (hasar 2.0, savurma 22, kaldırma 4, ağır,
## kanama 3.0; isabet olursa eski sarsıntı formülü), yoldaki saç-kumaş savruluşu (4.5 m önde, 28 güç, 5.4 m, 0.7 sn).
## Görsel: plan/blender/futon/v2/futon_rasengan.py → data/fx_futon_rasengan.bin. Avuç üstünde iki ayrı eksende dönen lifler
## toplanır, çekirdek sıkılaşır; lifler yüzeyi çapraz dolaşır (farklı hız / eksen). Yalnız gerçek isabette lifler hedef üstünde
## açılıp içeri sarılır; ıskada eldeki lifler dağılır.

const ID := "futon_rasengan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")
const RENK := ["E0FCFF", "E0FCFF", "9CE6F8", "65CCED", "3E8CC6", "236AA3"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var h := {"c": c, "tt": pj.tg(c, t, 7.0)}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	pj.busy(c, 1.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		h["top"] = _top(v, ba)
		pj.free_after(1.0, ba)
	pj.after(0.45, func():
		var cc = Y.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var tt = Y.al(h, "tt")
		var d = pj._jump_at(cc, tt, 0.0, 16.0 if tt else 4.0)
		pj.after(0.15, func():
			var c2 = Y.al(h, "c")
			if c2 == null or not pj.live(c2):
				return
			var at = c2.global_position + Vector3.UP * 1.2 + d * 1.2
			Dangle.gust(at + d * 4.5, d * 28.0, 5.4, 0.7)   # yoldaki saç/kumaş savrulur (eski hamlenin oyun etkisi)
			var info: Dictionary = pj.inf(c2, ID, 2.0, {"knock": 22.0, "launch": 4.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0})
			var hs = pj.hit(c2, at, 2.4, info)
			if not hs.is_empty():
				var s = clampf(0.8 + float(info.get("knock", 4.0)) * 0.04 + absf(float(info.get("launch", 0.0))) * 0.03, 0.8, 1.8)
				var heavy = String(info.get("kind", "")) == "heavy"
				pj.shake(0.2 + 0.3 * (s if heavy else s * 0.7))
				_acil(v, at, d)
			_bitir(Y.al(h, "top"), not hs.is_empty())
			Sfx.play("wind", at, 0.9)))
	Sfx.play("wind", c.global_position, 1.6, 0.5)
	Sfx.play("rasengan", c.global_position, 1.3, 0.6)   # kesintisiz ince dönüş


## Eldeki top (kemiğe bağlı): 0-0.35 sn lifler toplanır (dıştan içe, kökten uca açılır), çekirdek sıkılaşır; sonra iki eksende döner
static func _top(v: Dictionary, ba: Node3D) -> Node3D:
	var kok := Node3D.new()
	ba.add_child(kok)
	kok.position = Vector3(0.0, 0.06, 0.0)
	if v.is_empty():
		return kok
	var ck := O.mi(v, "cekirdek", O.kutle(RENK, 1.25), {"dalga": 0.006, "salinim": 0.0, "akis": 3.0, "ton_kay": 0.0})
	var l0 := O.mi(v, "lif0", O.akim("R"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.25})
	var l1 := O.mi(v, "lif1", O.akim("R"), {"yuru": 0.0, "akis": -6.0, "bosluk": 0.3})
	var eg := Node3D.new()   # ikinci ailenin ekseni eğik
	eg.rotation = Vector3(0.6, 0.0, 0.5)
	kok.add_child(ck)
	kok.add_child(l0)
	kok.add_child(eg)
	eg.add_child(l1)
	O.surec(kok, 1.0, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		ck.scale = Vector3.ONE * (0.15 + 0.85 * e) * (1.0 + 0.04 * sin(x * 40.0))
		ck.rotation.y = x * 3.5
		var lo := lerpf(1.8, 1.0, e)
		l0.scale = Vector3.ONE * lo
		l1.scale = Vector3.ONE * lo
		l0.rotation.y = x * 8.5          # 60 FPS'de kare başı ~8°: ters dönüş yanılsaması yok
		l1.rotation.y = -x * 6.3
		l0.set_instance_shader_parameter("yuru", minf(2.0, u * 2.2))
		l1.set_instance_shader_parameter("yuru", minf(2.0, maxf(0.0, u - 0.15) * 2.5)))
	return kok


## İsabette eldeki top hemen söner (lifler hedefe geçti); ıskada lifler 0.2 sn'de dışa dağılır
static func _bitir(kok, isabet: bool) -> void:
	if kok == null:
		return
	var ms: Array = []
	for n in kok.find_children("*", "MeshInstance3D", true, false):
		ms.append(n)
	var t0 := 0.08 if isabet else 0.22
	var tw: Tween = kok.create_tween()
	tw.tween_method(func(x: float):
		for m in ms:
			if is_instance_valid(m):
				m.set_instance_shader_parameter("sonum", x / t0)
				if not isabet:
					m.scale = m.scale * 1.04, 0.0, t0, t0)


## Temas: dört sarmal kol hedef üstünde açılır (0.12 sn) sonra içeri sarılıp söner (0.3 sn); kısa kırılma
static func _acil(v: Dictionary, at: Vector3, d: Vector3) -> void:
	Y.mercek(at, 1.8, 0.16, 1.5)
	Y.tepki(at, d, 2.0, 0.5, 2.4)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	Y.yonle(n, d)
	var m := O.mi(v, "acil", O.akim("R"), {"yuru": 0.0, "akis": 8.0, "bosluk": 0.15})
	n.add_child(m)
	O.surec(n, 0.42, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		var w := clampf((x - 0.12) / 0.3, 0.0, 1.0)
		m.scale = Vector3.ONE * (0.5 + 1.1 * (1.0 - pow(1.0 - u, 3.0)) - 1.0 * w * w)
		m.rotation.z = -x * 9.0
		m.set_instance_shader_parameter("yuru", minf(2.0, u * 2.2))
		m.set_instance_shader_parameter("sonum", clampf((w - 0.4) / 0.6, 0.0, 1.0)))
