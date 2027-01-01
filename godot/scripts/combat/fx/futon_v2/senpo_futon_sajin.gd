extends RefCounted
## Senpō: Fūton Sajin v2 (Fūton rehberi kart 048, palet S + sennin turuncusu): doğa enerjili kum cephesi ileri yuvarlanır.
## Oynanış eskisiyle birebir (futon_fx_e.senpo_futon_sajin): meşguliyet 1.0, dört dalga 0 / 0.12 / 0.24 / 0.36 sn (atan yaşıyorsa),
## 1.2 sn boyunca 0.2 sn'de bir: atanın o anki yerinden 4 + k*18 m ilerideki 6 m içine hasar 0.35 (savurma 8, kaldırma 2, ağır),
## hedef kaybı 3 sn, yavaşlatma 3 sn; sarsıntı 0.7. (Sennin modu şartı veri tablosunda; değişmedi.)
## Görsel: plan/blender/futon/v2/senpo_futon_sajin.py → data/fx_senpo_futon_sajin.bin. Hazırlıkta omuzdan aşağı inen ince açık çizgiler;
## her dalga kendi üzerine öne katlanan opak kum kütlesi (alt koyu, üst açık ve parçalı), kıvrımın altından altın damarlar;
## ilerlerken iri kum kümeleri kopar, yerde süpürülmüş kum izi kalır. Tehlike merkezi ile aynı hızda ilerler (4 → 22 m / 1.2 sn).

const ID := "senpo_futon_sajin"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KUM6 := ["E9CF98", "E9CF98", "B88E5E", "B88E5E", "76543D", "76543D"]


## Hazırlık (son 0.3 sn): iki omuzdan aşağı inen ince açık çizgiler kumu kaldırır
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(maxf(0.0, rt - 0.3), func(): _omuz(pj, v, h))


static func _omuz(pj, v: Dictionary, h: Dictionary) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var d: Vector3 = c.face_dir()
	var yan: Vector3 = d.cross(Vector3.UP).normalized()
	for s in [-1.0, 1.0]:
		var m := O.mi(v, "omuz", O.akim("S"), {"bosluk": 0.3, "akis": 6.0, "yuru": 0.0})
		O.sahne().add_child(m)
		var p0: Vector3 = c.global_position + Vector3.UP * 1.45 + yan * s * 0.25
		m.global_position = p0
		m.global_basis = Basis.looking_at(yan * s, Vector3.UP)
		O.surec(m, 0.32, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 2.0)
			m.global_position = p0 + Vector3.DOWN * x * 1.2
			m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.1, 0.0, 1.0)))
	var gc: Color = FutonLib.ground_col(c.global_position)
	if O.kamera_uzak(c.global_position) < 30.0:
		var z := O.zerre(10, 0.8, Vector3.UP, 30.0, 1.0, 2.5, [gc.to_html(false), "B88E5E"])
		O.sahne().add_child(z)
		z.global_position = c.global_position + Vector3.UP * 0.1
		z.get_tree().create_timer(1.0).timeout.connect(z.queue_free)
	Sfx.play("th_sand", c.global_position, 0.8, 0.5)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	for k in 4:
		pj.after(k * 0.12, func(): _dalga_baslat(pj, v, h, d, k))
	pj.every(1.2, 0.2, func(_i, k): _vur(pj, h, d, k), Callable())
	pj.shake(0.7)
	Sfx.play("wind", c.global_position, 0.6)
	Sfx.play("th_sand", c.global_position, 0.55, 1.0)


static func _vur(pj, h: Dictionary, d: Vector3, k: float) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	var q = c.global_position + d * (4.0 + k * 18.0)
	for e in pj.enemies_near(c, q, 6.0):
		if pj.live(e):
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.5, pj.inf(c, "senpo_futon_sajin", 0.35, {"knock": 8.0, "launch": 2.0, "kind": "heavy", "element": "fuuton"}))
			if e.has_method("lose_target"):
				e.lose_target(3.0)
			if e.has_method("apply_status"):
				e.apply_status("slow", 3.0)


static func _dalga_baslat(pj, v: Dictionary, h: Dictionary, d: Vector3, k: int) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c) or v.is_empty():
		return
	_dalga(pj, v, c.global_position, d, k)


## Bir kum cephesi: atanın yerinden 2 m → 22 m (tehlike merkeziyle aynı hızda), ölçek 0.55 → 1.25 (dalga sırasına göre),
## yuvarlanma her karede (kütle öne devrilip toparlanır), kopan kümeler, yerde süpürülmüş iz
static func _dalga(_pj, v: Dictionary, c0: Vector3, d: Vector3, k: int) -> void:
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var uzak := O.kamera_uzak(c0)
	var g := Node3D.new()
	kok.add_child(g)
	var ce := O.mi(v, "cephe", O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.92), {"dalga": 0.08, "akis": 3.5, "salinim": 0.05})
	g.add_child(ce)
	var dm := O.mi(v, "damar", O.akim("SENNIN"), {"bosluk": 0.2, "akis": 5.0})
	if k % 2 == 0 or uzak < 25.0:
		g.add_child(dm)
	var B := Basis.looking_at(yd, Vector3.UP) * Basis(Vector3.UP, (k - 1.5) * 0.08)
	var yan := yd.cross(Vector3.UP).normalized() * (k - 1.5) * 0.9
	var sure := 1.25 - k * 0.12
	var dur := {"kum": 0.0, "iz": 0.0, "onceki": 0.0}
	O.surec(kok, sure, func(x: float):
		var u := clampf(x / sure, 0.0, 1.0)
		var r := lerpf(2.0, 22.0, u)
		var gp: Vector3 = c0 + yd * r + yan
		var yer := Game.terrain_height(gp.x, gp.z)
		kok.global_position = Vector3(gp.x, yer - 0.1, gp.z)
		kok.global_basis = B
		var bu := clampf(x / 0.18, 0.0, 1.0)
		var s := (0.55 + 0.7 * u) * (0.3 + 0.7 * bu) * (1.0 - 0.08 * k)
		var yuv := sin(x * 11.0 + k) * 0.06   # yuvarlanma: öne devrilip toparlanır
		g.basis = Basis(Vector3.RIGHT, -yuv) * Basis.from_scale(Vector3(s * 1.1, s * (1.0 + 0.1 * sin(x * 7.0)), s))
		var son := clampf((u - 0.82) / 0.18, 0.0, 1.0)
		ce.set_instance_shader_parameter("sonum", son)
		dm.set_instance_shader_parameter("sonum", son)
		var dt := x - float(dur["onceki"])
		dur["onceki"] = x
		dur["kum"] = float(dur["kum"]) + dt
		dur["iz"] = float(dur["iz"]) + dt
		if dur["iz"] > 0.12:
			dur["iz"] = 0.0
			O.YI.ekle(Vector3(gp.x, yer, gp.z), 3.5 * s, O.YI.RUZGAR, 1.5, yd, 1.0)
		if uzak < 45.0 and dur["kum"] > (0.16 if uzak < 20.0 else 0.32) and son < 0.5:
			dur["kum"] = 0.0
			_kume(v, kok.global_position + Vector3.UP * 2.2 * s + yd * 0.6 * s + yd.cross(Vector3.UP) * randf_range(-3.0, 3.0) * s, yd))


## Kopan iri kum kümesi: öne ve yukarı savrulur, düşer, kesik kenarla erir
static func _kume(v: Dictionary, p0: Vector3, yd: Vector3) -> void:
	var m := O.mi(v, "parca", O.kutle(KUM6, 1.0), {"dalga": 0.04, "akis": 2.0})
	O.sahne().add_child(m)
	var hz := yd * randf_range(6.0, 10.0) + Vector3.UP * randf_range(2.0, 4.5)
	var s0 := randf_range(0.6, 1.2)
	var don := Vector3(randf(), randf(), randf()).normalized()
	O.surec(m, 0.7, func(x: float):
		m.global_position = p0 + hz * x + Vector3.DOWN * 6.0 * x * x
		m.global_basis = Basis(don, x * 6.0) * Basis.from_scale(Vector3.ONE * s0 * (1.0 - 0.3 * x))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.35, 0.0, 1.0)))
