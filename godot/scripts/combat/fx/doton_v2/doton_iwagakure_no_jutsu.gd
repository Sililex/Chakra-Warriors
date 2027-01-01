extends RefCounted
## Doton: Iwagakure no Jutsu v2 (Doton rehberi kart 035, palet Y): kaya yüzeyine karışan silüet.
## Oynanış eskisiyle birebir (DotonFXA.iwagakure_no_jutsu + _stealth): gizlenme etkisi 8 + kademe*2 sn, 30 m içindeki düşmanlar
## hedefi yarı süre kaybeder, beden en çok 4 sn görünmez (gölgesi de yok). Kaya 0.3 sn'de yükselir, 3.8 sn'de çekilmeye başlar, 4.1'de biter.
## Görsel (plan/blender/doton/v2/doton_iwagakure_no_jutsu.py): iki yarım katmanlı kaya yerden çıkar; menteşe ARKADA, yarımlar arkadan öne
## kapanır (0.12-0.34 sn), ön kenarlar en son buluşur → tek doğal kaya çıkıntısı (yatay tortu damarları boy boyunca). Kapanırken tepeden
## ince çakıl dökülür. Çıkışta dış yüzden ince kabuk levhaları aşağı kayar, kaya tepeden aşağı çözülerek toprağa çekilir. Taş esnemez.

const ID := "doton_iwagakure_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const MENTE := 0.72   # menteşe: atanın arkasında (model ekseni)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var base: Vector3 = pj.gp(c.global_position)
	if not v.is_empty():
		_kaya(pj, v, c, base)
	_stealth(pj, c, ID)


## Gizlenme (eski genel gizlenme mekaniği birebir; yalnız ses kısa taş sürtünmesi)
static func _stealth(pj, c: Node3D, id: String) -> void:
	var d: Dictionary = Data.jutsu.get(id, {})
	if d.is_empty():
		return
	var tier := int(d.get("tier", 2))
	var dur := 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	var H := {"c": c}   # zamanlayıcı düğümü sözlükten alır
	if c.get("model"):
		c.model.visible = false
		pj.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			var cc = H["c"]
			if is_instance_valid(cc) and cc.get("model"):
				cc.model.visible = true)
	Sfx.play("step_stone", c.global_position, 0.55, 0.9)
	Sfx.play("earth", c.global_position, 1.4, 0.45)


static func _kaya(pj, v: Dictionary, c: Node3D, base: Vector3) -> void:
	var mat := O.tas("Y")
	var rk := Node3D.new()
	O.sahne().add_child(rk)
	rk.global_position = base
	var fd: Vector3 = c.face_dir()
	fd.y = 0.0
	if fd.length() < 0.01:
		fd = Vector3.FORWARD
	rk.global_basis = Basis.looking_at(fd.normalized(), Vector3.UP)
	var kok := Node3D.new()   # yükselen / çekilen gövde (yalnız konum, ölçek değil)
	rk.add_child(kok)
	var men := []
	var yar := []
	for s in [-1.0, 1.0]:
		var m := Node3D.new()
		m.position = Vector3(0, 0, MENTE)
		kok.add_child(m)
		var h := O.mi(v, "tas_yarim_" + ("sol" if s < 0 else "sag"), mat)
		h.position = Vector3(0, 0, -MENTE)
		m.add_child(h)
		men.append([m, s])
		yar.append(h)
	var kucuk := []
	for i in 3:
		var a := randf() * TAU
		var sm := O.mi(v, "tas_kucuk%d" % (i % 2), mat)
		sm.position = Vector3(cos(a) * 1.15, -0.05, sin(a) * 1.15)
		sm.rotation.y = randf() * TAU
		sm.scale = Vector3.ONE * randf_range(0.8, 1.15)
		kok.add_child(sm)
		kucuk.append(sm)
	var uzak := O.kamera_uzak(base)
	var kabuk := {"oldu": false}
	O.surec(rk, 4.1, func(x: float):
		# yükseliş 0-0.3 (hafif aşıp oturur), çekiliş 3.8-4.1
		var u := clampf(x / 0.3, 0.0, 1.0)
		var e := 1.0 + 2.4 * pow(u - 1.0, 3.0) + 1.4 * pow(u - 1.0, 2.0)
		var d := clampf((x - 3.8) / 0.3, 0.0, 1.0)
		kok.position.y = -2.7 * (1.0 - e) - 2.7 * d * d
		# yarımlar: 70° açık → 0.12-0.34 arkadan öne kapanır; 3.79-3.99 hafif aralanır
		var k := clampf((x - 0.12) / 0.22, 0.0, 1.0)
		var kc := 1.0 + 2.2 * pow(k - 1.0, 3.0) + 1.2 * pow(k - 1.0, 2.0)
		var ac := clampf((x - 3.79) / 0.2, 0.0, 1.0)
		for mm in men:
			var nd: Node3D = mm[0]
			nd.rotation.y = deg_to_rad(-70.0 * float(mm[1])) * (1.0 - kc) + deg_to_rad(-14.0 * float(mm[1])) * ac
		for h in yar:
			h.set_instance_shader_parameter("titre", 0.015 if (x < 0.34 or (x > 3.78 and x < 3.95)) else 0.0)
			h.set_instance_shader_parameter("sonum", d * 0.9)
		for sm in kucuk:
			sm.set_instance_shader_parameter("sonum", d)
		if x >= 3.78 and not kabuk["oldu"]:
			kabuk["oldu"] = true
			if uzak < 45.0:
				_kabuk_kay(v, mat, rk))
	O.YI.ekle(base, 1.4, O.YI.YARIK, 4.2)
	if uzak < 40.0:
		var tz := O.toz(10 if uzak < 18.0 else 4, 0.8, Vector3.UP, 55.0, 1.5, 3.5, ["AE9574", "5A4535"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = base + Vector3.UP * 0.1
		tz.emitting = true
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
		pj.after(0.34, func():   # yarık kapanırken tepeden ince çakıl dökülür
			var dz := O.toz(8 if uzak < 18.0 else 3, 0.35, Vector3.DOWN, 25.0, 0.5, 1.5, ["AE9574", "68503F"], true, 0.7)
			O.sahne().add_child(dz)
			dz.global_position = base + Vector3.UP * 2.3
			dz.emitting = true
			dz.get_tree().create_timer(1.0).timeout.connect(dz.queue_free))


## Çıkış: dış yüzden üç ince kabuk levhası aşağı kayar (yüzeye yaslı, dönerek değil), tabana varınca çözülür
static func _kabuk_kay(v: Dictionary, mat: Material, rk: Node3D) -> void:
	for i in 3:
		var a := randf_range(-PI * 0.8, PI * 0.8)   # ön ve yanlar (arka menteşe tarafı değil)
		var yon := Vector3(sin(a), 0, -cos(a))
		var h0 := randf_range(1.1, 1.9)
		var r := 0.95 * (1.0 - 0.3 * h0 / 2.5)
		var kb := O.mi(v, "tas_kabuk%d" % i, mat)
		O.sahne().add_child(kb)
		var tf: Transform3D = rk.global_transform
		var p0: Vector3 = tf * (yon * r + Vector3.UP * (h0 - 0.35))
		var dis: Vector3 = tf.basis * yon
		kb.global_basis = Basis.looking_at(dis, Vector3.UP)
		kb.global_position = p0
		var gec := i * 0.05
		O.surec(kb, 0.55 + gec, func(x: float):
			var u := clampf((x - gec) / 0.55, 0.0, 1.0)
			kb.global_position = p0 + Vector3.DOWN * (h0 - 0.3) * u * u + dis * 0.25 * u
			kb.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))
