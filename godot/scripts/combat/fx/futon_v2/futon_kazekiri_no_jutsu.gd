extends RefCounted
## Fūton: Kazekiri no Jutsu v2 (Fūton rehberi kart 022, palet B). Oynanış eskisiyle birebir (futon_g2.futon_kazekiri_no_jutsu):
## meşguliyet 0.45, "slash_b" 1.6, menzil 26, çıkış göğüs hizası (+1.25 m, 0.7 m önde), 0.12 sn'de saç / kumaş savruluşu + delen kesit
## (hız 42, ömür 0.9, yarıçap 1.0, hasar 0.7, savurma 5, kanama 3).
## Görsel: plan/blender/futon/v2/futon_kazekiri_no_jutsu.py → data/fx_futon_kazekiri_no_jutsu.bin. Düz ortalı uzun yatay hilal, uçlarda
## geriye akan ince kancalar, arkada kısa akım çizgileri; temasta yüzeyde tek uzun ince yarık + yanal toz. Yelpaze yok.

const ID := "futon_kazekiri_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.45)
	pj.anim(c, "slash_b", 1.6)
	var tt = pj.tg(c, t, 26.0)
	var from: Vector3 = c.global_position + Vector3.UP * 1.25 + c.face_dir() * 0.7
	_savur(v, c.global_position + Vector3.UP * 1.25, c.face_dir())
	var tut := {"t": tt}   # hedef gecikmede silinebilir: sözlükten okunur
	pj.after(0.12, func():
		if not pj.live(c):
			return
		var x = tut["t"]
		var ad: Vector3 = pj.aim_at(c, x if x != null and is_instance_valid(x) else null, from)
		Dangle.gust(from + ad * 12.0, ad * 28.0, 14.4, 0.7)
		var kok := _bicak(v, O.kamera_uzak(from))
		var pr = pj.shot(c, from, ad, 42.0, kok, pj.inf(c, ID, 0.7, {"knock": 5.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0}), null, true, 0.9, func(p, h):
			_yarik(v, kok, p, h, ad))
		pr.radius = 1.0
		var yas := [0.0, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			_tik(p, kok, yas, dt))
	Sfx.play("wind", from, 1.8, 0.6)
	Sfx.play("whoosh", from, 2.0, 0.5)   # tek hızlı ıslık


## Hazırlık: kolun önünde kısa yatay süpürme yayı (0.12 sn'de açılır, söner)
static func _savur(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d), p)
	var m := Y.serit(v, "savur", "B", {"akis": 9.0, "bosluk": 0.2})
	n.add_child(m)
	Y.oynat(n, [m], 0.1, 0.02, 0.16)


## Uçan kesit (-Z ileri): düz orta, geri kancalar; ön kenar ilk 3 karede belirir
static func _bicak(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var k := Y.serit(v, "kesit", "B", {"akis": 5.0, "bosluk": 0.0, "yuru": 0.0})
	g.add_child(k)
	if uzak < 40.0:
		g.add_child(Y.serit(v, "iz", "B", {"akis": 14.0, "bosluk": 0.5, "yuru": 0.0}))
	return kok


static func _tik(p, kok: Node3D, yas: Array, dt: float) -> void:
	yas[0] += dt
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(yas[0] / 0.05, 0.0, 1.0)
	g.scale = Vector3(0.55 + 0.45 * u, 1.0, 1.0)   # çıkışta dar, 3 karede tam boy
	for m in g.get_children():
		m.set_instance_shader_parameter("yuru", 2.0 * clampf(yas[0] / 0.06, 0.0, 1.0))
	yas[1] += dt
	if yas[1] > 0.06:
		yas[1] = 0.0
		Y.yer_tepki(p.global_position, 1.2, -p.global_basis.z, 1.5, 0.8)


## Temas: yüzeyde (ya da hedefin gövdesinde) tek uzun ince yarık çizgisi + yanal toz; uçan kesit son noktada kalıp söner
static func _yarik(v: Dictionary, kok: Node3D, at: Vector3, h: Node3D, ad: Vector3) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	var yer := FutonLib.floor_at(at)
	var dunya := h == null
	if dunya and g:
		Y.birak(g, 0.1)
	var son := dunya and kok.get_parent() is Projectile and (kok.get_parent() as Projectile).life <= 0.0
	if son:
		return   # menzil sonu: yalnız söner, iz bırakmaz
	var n := Node3D.new()
	O.sahne().add_child(n)
	var yerde := at.y - yer.y < 0.8
	var nr := Vector3.UP if yerde else -ad
	n.global_transform = Transform3D(Y.normal_taban(nr, ad), (yer + Vector3.UP * 0.04) if yerde else at + (Vector3.UP * 0.9 if h else Vector3.ZERO) - ad * 0.1)
	var m := Y.serit(v, "yarik", "B", {"akis": 2.0, "bosluk": 0.0})
	n.add_child(m)
	Y.oynat(n, [m], 0.05, 0.25 if yerde else 0.08, 0.3)
	var yan := ad.cross(Vector3.UP).normalized()
	for s in [-1.0, 1.0]:
		Y.toz((yer if yerde else at) + Vector3.UP * 0.15, 5, 0.3, (yan * s + Vector3.UP * 0.5).normalized(), 25.0, 2.0, 5.0, 0.8)
	if yerde:
		O.YI.ekle(yer, 1.6, O.YI.YARIK, 4.0, yan, 0.6)
	Sfx.play("whoosh", at, 2.3, 0.35)
