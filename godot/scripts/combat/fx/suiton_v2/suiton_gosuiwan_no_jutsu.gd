extends RefCounted
## Suiton: Gōsuiwan no Jutsu v2 (Suiton rehberi kart 052): ön kola yürüyen su kütlesi ve ağır yumruk.
## Oynanış eskisiyle birebir (suiton_g11.gosuiwan): sağ pazı gerçek kemikle şişer (1 → 2.2 + 0.6·yoğurma, 0.3 sn, 1.6 sn kalır, 0.5 sn'de
## iner), meşguliyet 0.55, çömelme → 0.3 sn sonra çapraz vuruş; vuruş noktası 1.1 m yükseklik 1.6 m önde, yarıçap 1.8 + 0.3·yoğurma,
## hasar 1.8 (itme 18, kaldırma 3, ağır, 0.1 vuruş donması).
## Görsel: plan/blender/suiton/v2/suiton_gosuiwan_no_jutsu.py → data/fx_suiton_gosuiwan_no_jutsu.bin.
## Dolum: dört su damarı omuzdan bileğe yürür (gerçek omuz ve el kemiği arasına her kare gerilir, kalınlığı kolun gerçek şişkinliğini izler;
## tek durum: şişkinlik). Vuruş: sıkışan su parmak aralarından yatay yelpaze açar; yalnız gerçek isabette yumruk ekseninde geriye
## kıvrılan taç (ıskada temas sisi / taç yok). Kol inerken damarlar bilekten çözülür.

const ID := "suiton_gosuiwan_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = c.get("model")
	var ov = m.overlay if m and m.get("overlay") else null
	var yk := Combat.yogurma(c)
	var buy := 2.2 + 0.6 * yk
	if ov:
		var hm := {"m": m}
		var tw = c.create_tween()
		tw.tween_method(func(x: float): if is_instance_valid(hm["m"]): hm["m"].overlay.bulk["RightUpperArm"] = x, 1.0, buy, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(1.6)
		tw.tween_method(func(x: float): if is_instance_valid(hm["m"]): hm["m"].overlay.bulk["RightUpperArm"] = x, buy, 1.0, 0.5)
		tw.tween_callback(func(): if is_instance_valid(hm["m"]): hm["m"].overlay.bulk.erase("RightUpperArm"))
	_damar(pj, c, v, ov != null)
	Sfx.play("water", c.global_position, 0.7, 0.45)   # dolum
	pj.busy(c, 0.55)
	pj.anim(c, "crouch", 2.0)
	var hc := {"c": c, "t": t}   # sonra çalışan lambda düğüm yakalamasın (serbest kalan yakalama hatası)
	pj.after(0.3, func():
		var cc = hc["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		pj.anim(cc, "cross", 1.5)
		var d: Vector3 = pj.fwd(cc, hc["t"] if is_instance_valid(hc["t"]) else null)
		var p = cc.global_position + Vector3.UP * 1.1 + d * 1.6
		var vur: Array = pj.hit(cc, p, 1.8 + 0.3 * yk, pj.inf(cc, ID, 1.8, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1}))
		_yelpaze(pj, cc, v, d)
		if not vur.is_empty():
			_tac(v, p - d * 0.3, d)
		Sfx.play("punch", p, 0.7))


## Omuz → el arasına gerilen damarlar; 0-0.3 sn omuzdan bileğe açılır, şişkinlik sürdükçe akar, 1.9-2.4 sn bilekten çözülür
static func _damar(pj, c: Node3D, v: Dictionary, sis: bool) -> void:
	if O.kamera_uzak(c.global_position) > 60.0:
		return
	var ua: Node3D = pj.bone_attach(c, "RightUpperArm")
	var lf := O.mi(v, "lif", O.su("J"), {"dalga": 0.004, "akis": 4.0, "kopuk": 0.6, "sonum": 0.9})
	O.sahne().add_child(lf)
	var sure := 2.4 if sis else 0.8
	var hn := {"c": c, "ua": ua, "m": c.get("model")}
	lf.tree_exiting.connect(func():
		var u0 = hn["ua"]
		if u0 != null and is_instance_valid(u0):
			u0.queue_free())
	O.surec(lf, sure, func(x: float):
		var cc = hn["c"]
		if not is_instance_valid(cc) or not cc.is_inside_tree():
			lf.visible = false
			return
		var u0 = hn["ua"]
		var a: Vector3 = u0.global_position if u0 != null and is_instance_valid(u0) and u0.is_inside_tree() else cc.global_position + Vector3.UP * 1.4 + cc.global_basis.x * 0.2
		var b: Vector3 = pj.live_hand(cc, true)
		var uz := a.distance_to(b)
		if uz < 0.05:
			return
		var sk := 1.0
		var mm = hn["m"]
		if mm != null and is_instance_valid(mm) and mm.get("overlay"):
			sk = float(mm.overlay.bulk.get("RightUpperArm", 1.0))
		var r := 1.0 + 0.45 * (sk - 1.0)
		lf.global_transform = Transform3D(Basis.IDENTITY, a).looking_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
		lf.scale = Vector3(r, r, uz)
		var ac := clampf(x / 0.3, 0.0, 1.0)
		var son := clampf((x - (sure - 0.5)) / 0.5, 0.0, 1.0)
		lf.set_instance_shader_parameter("sonum", maxf(0.9 * (1.0 - ac), son))
		var vur := clampf(1.0 - absf(x - 0.38) / 0.12, 0.0, 1.0)   # vuruş anında köpük ve kıpırtı artar
		lf.set_instance_shader_parameter("kopuk", 0.6 + 0.7 * vur)
		lf.set_instance_shader_parameter("dalga", 0.004 + 0.01 * vur))


## Parmak aralarından yatay yelpaze: 0.06 sn'de açılır, ileri uzar, 0.08-0.42 sn uçtan söner + ağır damlalar
static func _yelpaze(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var el: Vector3 = pj.live_hand(c, true)
	var uzak := O.kamera_uzak(el)
	if uzak > 70.0:
		return
	var y := O.mi(v, "yelpaze", O.su("J"), {"dalga": 0.008, "akis": 6.0, "salinim": 0.02})
	O.sahne().add_child(y)
	y.global_position = el
	y.look_at(el + d, Vector3.UP)
	O.surec(y, 0.45, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 3.0)
		var uza := clampf((x - 0.06) / 0.3, 0.0, 1.0)
		y.scale = Vector3(0.3 + 0.7 * u, 0.6 + 0.4 * u, 0.2 + 0.8 * u + 0.3 * uza)
		y.global_position = el + d * 0.4 * uza
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.34, 0.0, 1.0)))
	if uzak < 40.0:
		var dm := O.damla(12, 0.08, d + Vector3.UP * 0.15, 28.0, 5.0, 10.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = el + d * 0.2
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)


## Gerçek isabet tacı: yumruk ekseninde açılıp geriye kıvrılır (+0-0.06 ezilme, +0.06-0.22 taç, sonra uçtan söner)
static func _tac(v: Dictionary, p: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var tc := O.mi(v, "tac", O.su("J"), {"dalga": 0.01, "akis": 3.0})
	O.sahne().add_child(tc)
	tc.global_position = p
	tc.look_at(p + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	tc.rotate_object_local(Vector3.BACK, randf() * TAU)
	O.surec(tc, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 3.0)
		var ac := clampf((x - 0.06) / 0.16, 0.0, 1.0)
		tc.scale = Vector3(0.35 + 0.65 * u + 0.35 * ac, 0.35 + 0.65 * u + 0.35 * ac, 1.0 - 0.4 * u + 0.6 * ac)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.34, 0.0, 1.0)))
	var dm := O.damla(10, 0.2, -d + Vector3.UP * 0.5, 60.0, 3.0, 6.0, ["E1FFFF", "40C5DE"])
	O.sahne().add_child(dm)
	dm.global_position = p
	dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)
