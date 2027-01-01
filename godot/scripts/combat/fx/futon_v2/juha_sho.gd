extends RefCounted
## Jūha Shō v2 (Fūton rehberi kart 028, palet V). Oynanış eskisiyle birebir (futon_g3.juha_sho; rehberdeki eski 1.2 / 0.15 değerleri
## yerine oyundaki güncel kod): meşguliyet 0.7, menzil 26, çıkış sağ el, yön dikeyde ±0.25 ile sınırlı; 0.8 sn boyunca 0.04 sn'de bir
## 22 m ilerleyen noktada 3 m vuruş (her düşman bir kez: hasar 1.0, savurma 9, kaldırma 4).
## Görsel: plan/blender/futon/v2/juha_sho.py → data/fx_juha_sho.bin. Avucun önünde açılan düz sarmal → kısa dik eksenli hortum
## (iç sargılar dar ve hızlı, dış sargılar geniş ve yavaş, ortası boş) yere basarak ilerler; tepeden kopan uçlar ve yanlara savrulan
## toz; sonda sarmal tabana kapanır. Yol boyunca yerde üç tırmık izi kalır.

const ID := "juha_sho"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var d: Vector3 = pj.aim_at(c, tt, from)
	d.y = clampf(d.y, -0.25, 0.25)
	d = d.normalized()
	_avuc(v, from, d)
	Y.toz(pj.gp(c.global_position) + Vector3.UP * 0.15, 8, 0.6, Vector3.UP - d * 0.3, 60.0, 1.5, 4.0, 0.8)
	var cv := _hortum(v, from, d)   # 22 m koşan hortum: yolundaki herkes bir kez yer (konumu vuruş noktası)
	var tut := {"cv": cv}
	var done := []
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.8, 0.04, func(_i, u):
		var c_can: Node3D = VFX.canli(c_kutu)
		var h = tut["cv"]
		if h == null or not is_instance_valid(h):
			return
		h.global_position = from + d * 22.0 * u
		if pj.live(c_can):
			done.append_array(pj.hit(c_can, h.global_position, 3.0, pj.inf(c_can, ID, 1.0, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"}), done)), Callable())
	var at: Vector3 = pj.gp(c.global_position + d * 2.0)
	pj.after(0.25, func():   # tırmık izi yerde kalır (yol boyunca)
		_yarik(v, at, Vector3(d.x, 0, d.z)))
	Sfx.play("wind", from, 0.9)


## Avucun önünde dışa açılan düz sarmal (0.3 sn)
static func _avuc(v: Dictionary, from: Vector3, d: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d), from)
	var m := Y.serit(v, "acil", "V", {"akis": 8.0, "bosluk": 0.2})
	n.add_child(m)
	Y.oynat(n, [m], 0.1, 0.06, 0.16, func(x: float):
		m.rotation.z += 0.3
		n.scale = Vector3.ONE * (0.6 + 0.6 * x))


## Hortum düğümü (vuruş noktası, 0.95 sn): görünüş tabanı her karede yere basar; iç / dış sargı ayrı hızlarda aynı yöne döner
static func _hortum(v: Dictionary, from: Vector3, d: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = from
	var gor := Node3D.new()
	gor.top_level = true
	kok.add_child(gor)
	var ic := Y.serit(v, "hortum_ic", "V", {"akis": 9.0, "bosluk": 0.3, "yuru": 0.0})
	var dis := Y.serit(v, "hortum_dis", "V", {"akis": 5.0, "bosluk": 0.45, "yuru": 0.0, "salinim": 0.08})
	var tb := Y.serit(v, "taban", "V", {"akis": 7.0, "bosluk": 0.2, "yuru": 0.0})
	for m in [ic, dis, tb]:
		gor.add_child(m)
	var yd := Vector3(d.x, 0.0, d.z).normalized()
	var say := [0]
	O.surec(kok, 0.95, func(x: float):
		var p := kok.global_position
		var g := FutonLib.floor_at(p)
		var taban_y := g.y if p.y - g.y < 3.5 else p.y - 1.2
		gor.global_transform = Transform3D(Y.taban(yd).rotated(Vector3.UP, 0.0), Vector3(p.x, taban_y, p.z))
		var ac := clampf(x / 0.12, 0.0, 1.0)
		var kap := clampf((x - 0.75) / 0.2, 0.0, 1.0)   # sarmal tabana kapanır
		gor.scale = Vector3(1.0 - 0.5 * kap, 0.35 + 0.65 * ac - 0.6 * kap, 1.0 - 0.5 * kap)
		ic.rotation.y += 0.42
		dis.rotation.y += 0.2
		tb.rotation.y += 0.3
		for m in [ic, dis, tb]:
			m.set_instance_shader_parameter("yuru", 2.0 * ac)
			m.set_instance_shader_parameter("sonum", kap)
		say[0] += 1
		if say[0] % 5 == 0 and p.y - g.y < 3.5:
			var yan := yd.cross(Vector3.UP) * (1.0 if say[0] % 10 == 0 else -1.0)
			Y.toz(g + Vector3.UP * 0.2, 5, 0.9, (yan + Vector3.UP * 0.5).normalized(), 30.0, 3.0, 6.0, 0.8)
			Y.yer_tepki(g, 2.5, yan, 3.5, 1.0))
	Sfx.play("wind", from + d * 6.0, 0.75, 0.6)   # hızlanan uğultu
	return kok


## Yol boyunca yerde üç tırmık izi (4 sn, sonra söner)
static func _yarik(v: Dictionary, at: Vector3, d: Vector3) -> void:
	if d.length() < 0.05:
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d.normalized()), at + Vector3.UP * 0.04)
	var m := Y.serit(v, "yarik", "V", {"akis": 0.0, "bosluk": 0.0})
	n.add_child(m)
	Y.oynat(n, [m], 0.5, 3.0, 1.0)
	for k in 5:
		O.YI.ekle(at + d.normalized() * (2.0 + k * 4.5), 1.5, O.YI.YARIK, 4.0, d, 0.6)
