extends RefCounted
## Raiton: Raikō Sō v2 (Raiton rehberi kart 068, palet A): hat boyunca şimşek koşusu.
## Oynanış eskisiyle birebir (raiton_g4.kaminarimon_raikou): meşguliyet 0.5; nişan yönünde 16 m ileri (zemine oturan) anlık yer değiştirme;
## başlangıçtan 16 m'lik alan vuruşu (genişlik 10, yükseklik 2): hasar 1.4, savurma 8, sersemletme 0.5.
## Görsel: plan/blender/raiton/v2/kaminarimon_raikou.py → data/fx_kaminarimon_raikou.bin. Çıkışta arka ayağın ittiği yerde geriye savrulan
## yaylar (kendi kökü, dünyada kalır); hat boyunca baş / omuz hizasında kesik hız çizgileri 0.08 sn'de öne yürür, arkadan söner;
## varışta baş ve omuzlar kısa yaylarla belirgin (kişiye bağlı yeni kök, eski iz bağlanmaz). Geçilen her gerçek hedefte yerel şok.
## Kalıcı iz yok (yalnız çim kısa süre yatar).

const ID := "kaminarimon_raikou"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var d: Vector3 = pj.fwd(c, t)
	var start: Vector3 = c.global_position
	var end: Vector3 = pj.gp(start + d * 16.0)
	var yd := _yassi(end - start)
	if not v.is_empty():
		_cikis(v, start, yd)
		_hat(v, start, end)
	c.global_position = end
	if not v.is_empty():
		_varis(v, c)
	for e in Combat.hit_zone(c, start, d, 16.0, 10.0, 2.0, pj.inf(c, ID, 1.4, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.5})):
		if e is Node3D and not v.is_empty():
			_sok(v, e)
	Sfx.play("thunder", c.global_position, 1.4)
	Sfx.play("whoosh", (start + end) * 0.5, 1.5, 0.7)


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _cikis(v: Dictionary, at: Vector3, yd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(yd, Vector3.UP), at)
	var m := O.mi(v, "sert_cikis", O.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.03, "sik": 22.0})
	kok.add_child(m)
	O.YI.ekle(at, 1.8, O.YI.RUZGAR, 0.6, yd, 1.0)
	O.surec(kok, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.32, 0.0, 1.0)))


## Hat: dünyada sabit; çizgiler 0.08 sn'de öne yürür, arkadakiler önce söner (A sırası)
static func _hat(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var L := a.distance_to(b)
	if L < 0.5:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yd := _yassi(b - a)
	kok.global_transform = Transform3D(Basis.looking_at((b - a).normalized(), Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT), a)
	kok.scale = Vector3(1, 1, L)
	var m := O.mi(v, "sert_hiz", O.simsek("A", 1.6), {"yuru": 0.0, "titre": 0.02, "sik": 20.0})
	kok.add_child(m)
	var l := O.isik(kok, 3.0, 8.0)
	if l:
		l.position = Vector3(0, 1.4, -0.5)
	for k in 3:   # çim hat boyunca kısa süre yatar (kalıcı değil)
		var p := a.lerp(b, (k + 0.5) / 3.0)
		O.YI.ekle(Vector3(p.x, Game.terrain_height(p.x, p.z), p.z), 2.0, O.YI.RUZGAR, 0.5, yd, 0.7)
	O.surec(kok, 0.45, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.37, 0.0, 1.0) * 1.05)
		if l:
			l.light_energy = 3.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))


## Varış: baş / omuz yayları kişiye bağlı (yeni kök), 0.35 sn
static func _varis(v: Dictionary, c: Node3D) -> void:
	var hb = c.get("height")
	var kok := Node3D.new()
	c.add_child(kok)
	kok.scale = Vector3.ONE * clampf((float(hb) if hb != null else 1.8) / 1.8, 0.6, 3.0)
	var m := O.mi(v, "sert_varis", O.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.025, "sik": 22.0})
	kok.add_child(m)
	O.surec(kok, 0.35, func(x: float):
		kok.rotation.y = x * 7.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))


static func _sok(v: Dictionary, e: Node3D) -> void:
	var hb = e.get("height")
	var boy: float = float(hb) if hb != null else 1.8
	var kok := Node3D.new()
	e.add_child(kok)
	kok.position = Vector3(0, boy * 0.6, 0)
	kok.scale = Vector3.ONE * clampf(boy / 1.8, 0.6, 3.0)
	var m := O.mi(v, "sert_sok", O.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.03, "sik": 18.0})
	kok.add_child(m)
	O.surec(kok, 0.5, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		kok.rotation.y = floor(x * 8.0) * 1.4
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.35, 0.0, 1.0)))
