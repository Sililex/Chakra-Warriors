extends RefCounted
## 095 Shunrai: Konbinēshon Taggu v2 (Raiton rehberi, palet J): gölge klonla iki yandan şimşek gibi geçip çapraz kesik.
## Oynanış eskisiyle birebir (raiton_g10.shunrai_konbineshon): meşguliyet 0.7, hedef 14 m, kılıç güvencesi 0.8 sn, varış = hedef + 2 m
## (hedefsiz 12 m), gölge klon koşusu (klon sistemi, sol hat), atan varışa ışınlanır; hedef canlıysa küre (hedef + 1 m, yarıçap
## hedef + 0.5) hasar 1.8, knock 10, stun 0.8; ses chidori.
## Görsel: plan/blender/raiton/v2/shunrai_konbineshon.py → data/fx_shunrai_konbineshon.bin. İki geçiş izi iki ayrı eğik düzlemde
## (±20°), klonun izi klonun koşusuyla açılır ve klon kaybolurken söner (klondan sonra iz sürmez); yalnız gerçek isabette hedefte X kesiği.

const ID := "shunrai_konbineshon"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	pj._ensure_blade(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	var a: Vector3 = c.global_position
	var b: Vector3 = pj.gp((tt.global_position + d * 2.0) if tt else a + d * 12.0)
	LazyFx.g("KuchiFX").klon_kos(pj, c, a - side * 1.5, b + side * 1.5)   # gölge klon (klon sistemi)
	if not v.is_empty():
		for s in [-1.0, 1.0]:
			var p0: Vector3 = a + side * s * 1.5 + Vector3.UP
			var p1: Vector3 = b - side * s * 1.5 + Vector3.UP
			# s = -1: klonun hattı (klon 0.22 sn koşar, 0.12 bekler, 0.25 sn'de kaybolur); s = +1: atanın anlık geçişi
			_iz(v, p0, p1, s, 0.22 if s < 0.0 else 0.05, 0.34 if s < 0.0 else 0.3)
		_isik(a + Vector3.UP)
	c.global_position = b
	if tt and pj.live(tt):
		var hs: Array = pj.hit(c, tt.global_position + Vector3.UP, tt.radius + 0.5, pj.inf(c, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}))
		if not v.is_empty() and not hs.is_empty():
			_x(v, tt, d)
	Sfx.play("chidori", b, 1.4)
	Sfx.play("hit_sword", b, 1.3, 0.6)
	pj.after(0.08, func(): Sfx.play("hit_sword", b, 1.5, 0.5))


## Geçiş izi: hat boyunca açılır (yuru, 'acil' sn), 'kal' sn sonra uçtan köke söner; düzlem yan yana ±20° eğik (çapraz düzlemler)
static func _iz(v: Dictionary, p0: Vector3, p1: Vector3, s: float, acil: float, kal: float) -> void:
	var L := p0.distance_to(p1)
	if L < 0.5:
		return
	var m := O.mi(v, "iz", O.simsek("J"), {"titre": 0.02, "sik": 20.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = p0
	var dir := (p1 - p0) / L
	m.global_basis = Basis.looking_at(dir, Vector3.UP) * Basis(Vector3.BACK, deg_to_rad(20.0 * s)) * Basis.from_scale(Vector3(1.4, 1.4, L))
	O.surec(m, kal + 0.25, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / acil, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - kal) / 0.25, 0.0, 1.0)))


static func _isik(p: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	var l := O.isik(n, 3.0, 8.0)
	O.surec(n, 0.2, func(x: float):
		if l:
			l.light_energy = 3.0 * (1.0 - x / 0.2))


## X kesiği: hedefin göğsünde atana bakan düzlemde doğar, ortadan uçlara açılır, uçlardan söner; hedefle birlikte gider
static func _x(v: Dictionary, tt: Node3D, d: Vector3) -> void:
	var boy := float(tt.get("height")) if tt.get("height") != null else 1.75
	var kp := Node3D.new()
	tt.add_child(kp)
	kp.global_position = tt.global_position + Vector3.UP * boy * 0.6 - d * 0.35
	kp.global_basis = Basis.looking_at(-d, Vector3.UP)
	var x := O.mi(v, "x", O.simsek("J"), {"titre": 0.015, "sik": 24.0})
	kp.add_child(x)
	O.surec(kp, 0.5, func(q: float):
		var u := 1.0 - pow(1.0 - clampf(q / 0.05, 0.0, 1.0), 2.0)
		x.scale = Vector3(0.3 + 0.8 * u, 0.3 + 0.8 * u, 1.0) * boy / 1.75
		x.set_instance_shader_parameter("sonum", clampf((q - 0.15) / 0.35, 0.0, 1.0)))
	if O.kamera_uzak(kp.global_position) < 30.0:
		var k := O.kivilcim(10, 0.2, -d, 70.0, 3.0, 8.0, ["EDFAFF", "6AD4FF"])
		O.sahne().add_child(k)
		k.global_position = kp.global_position
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
