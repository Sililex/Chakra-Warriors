extends RefCounted
## Doton: Doryūkatsu v2 (Doton rehberi kart 009, palet T): önündeki toprak ileri doğru sırayla ikiye ayrılır; iki yanda eşit olmayan
## kaya tabakalarıyla dışa yatık sırtlar kalkar, ortada kesintisiz yol kalır (yolun çimi yarıkta kaybolur). Yan duvarlardan küçük
## çakıllar düşüp tabana oturur; sırtlar sonra tabakalarına ayrılarak gömülür. Hazırlıkta ön çizgide koyu dikiş belirir.
## Oynanış eskisiyle birebir (doton_fx_b.doryukatsu): 8 kesit, k * 0.05 sn arayla, 2 + 2k m önde; her kesitte yarık zemin (2.5 × destan),
## sarsıntı 0.5, eski "utility" güçlendirmesi (süre 10 + 3 × kademe, zırh, yakın dövüş). Ek engel / çarpışma yok (eskisinde de yoktu).
## Görsel: plan/blender/doton/v2/doton_doryukatsu.py → data/fx_doton_doryukatsu.bin (sirt0..2, dikis, cakil0..2).

const ID := "doton_doryukatsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["C9A57E", "7A5A45"]


## Mühürden sonra, salınımdan önceki son 0.3 sn: ellerin ayrıldığı yönde zeminde koyu dikiş ileri doğru uzar (henüz engel yok)
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.3), func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		d.y = 0.0
		d = d.normalized() if d.length() > 0.1 else Vector3.FORWARD
		for k in 4:
			var q: Vector3 = pj.gp(c.global_position + d * (1.6 + k * 2.1))
			var m := O.mi(v, "dikis", O.tas("T"), {}, false)
			O.sahne().add_child(m)
			m.global_position = q + Vector3.UP * 0.02
			m.global_basis = Basis.looking_at(d, Vector3.UP)
			m.scale = Vector3(1.0, 1.0, 0.01)
			O.surec(m, 0.75, func(x: float):
				var u := clampf((x - k * 0.05) / 0.2, 0.0, 1.0)
				m.scale = Vector3(1.0 + 0.4 * u, 1.0, maxf(0.01, u))
				m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var d: Vector3 = pj.fwd(c, t)
	for k in 8:
		pj.after(k * 0.05, func():
			var q: Vector3 = pj.gp(c.global_position + d * (2.0 + k * 2.0))
			_zone(q, 2.5)
			if not v.is_empty():
				_kesit(pj, v, q, d, k))
	pj.shake(0.5)
	_divide_buff(c)
	Sfx.play("earth", c.global_position + d * 3.0, 0.75, 0.7)
	pj.after(0.2, func():
		Sfx.play("earth", c.global_position + d * 10.0, 0.6, 0.55))


## Eski zemin çatlağının oyun tarafı (birebir): boy destan ölçeğiyle büyür, büyük yarık üstünden geçeni yavaşlatır
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Eski genel motorun "utility" biçiminden taşındı (birebir)
static func _divide_buff(c: Node3D) -> void:
	var dd: Dictionary = Data.jutsu.get("doton_doryukatsu", {})
	if dd.is_empty():
		return
	var tier = int(dd.get("tier", 2))
	var dur = 10.0 + tier * 3.0
	var mods = {"armor": maxf(0.5, 0.9 - 0.06 * tier), "melee": 1.05 + 0.04 * tier}
	Buffs.add(String(dd.get("id", "buff")), dur, mods)
	if c is Player:
		Hud.msg("%s: %d sn" % [String(dd.get("name", "")).split(" (")[0], int(dur)], Color(0.86, 0.74, 0.55))
	Sfx.play("seal", c.global_position, 0.8)


## Bir kesit: iki yan sırt (taban köşeleri ayrı ayrı zemine oturur, etek eğimde gömülü kalır), dipte yırtık yarık, düşen çakıllar
static func _kesit(pj, v: Dictionary, q: Vector3, d: Vector3, k: int) -> void:
	var sd := d.cross(Vector3.UP).normalized()
	var uzak := O.kamera_uzak(q)
	var tut := 4.6 - k * 0.05          # eski: kalkış 0.18 + bekleme (4.6 - 0.05k) + gömülme 0.5
	var omur := 0.18 + tut + 0.5
	O.YI.ekle(q, 1.5, O.YI.YARIK, omur + 0.5)   # yolun çimi yarıkta kaybolur
	for sx in [-1.0, 1.0]:
		var base: Vector3 = pj.gp(q + sd * sx * randf_range(1.15, 1.35))
		# eğim: sırtın ön ve arka ucunun zemini ayrı sorulur; sırt eğime yatar, 0.6 m'lik gömülü etek kalan farkı örter
		var on_y: float = pj.gp(base + d * 1.1).y
		var ar_y: float = pj.gp(base - d * 1.1).y
		var egim := clampf(atan2((on_y - ar_y) * (1.0 if sx > 0.0 else -1.0), 2.2), -0.35, 0.35)
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_basis = Basis.looking_at(d, Vector3.UP).rotated(Vector3.UP, PI if sx < 0.0 else 0.0)
		kok.global_position = base
		var ad := "sirt%d" % ((k + (1 if sx > 0.0 else 0)) % 3)
		var m := O.mi(v, ad, O.tas("T"), {"titre": 0.03})
		kok.add_child(m)
		var h := randf_range(0.8, 1.0) + k * 0.035
		m.rotation = Vector3(egim, randf_range(-0.06, 0.06), deg_to_rad(-18.0))
		m.scale = Vector3(1.0, h, randf_range(0.95, 1.1))
		m.position = Vector3(0, -2.0, 0)
		# dipte, yola bakan yüzün önünde yırtık yarık
		var yr := O.mi(v, "dikis", O.tas("T"), {}, false)
		O.sahne().add_child(yr)
		yr.global_basis = kok.global_basis
		yr.global_position = pj.gp(base - sd * sx * 0.35) + Vector3.UP * 0.02
		yr.scale = Vector3(1.6, 1.0, 1.05)
		var e := {"cak": 0.0}
		O.surec(kok, omur, func(x: float):
			# kalkış 0.18 sn (geri tepmeli), bekleme, gömülme 0.5 sn (tabakalar A sırasıyla dağılır)
			var y := 0.0
			if x < 0.18:
				var u := x / 0.18
				var c1 := 1.70158 * 1.3
				var bk := 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
				y = -2.0 * (1.0 - bk)
			elif x > 0.18 + tut:
				var u := (x - 0.18 - tut) / 0.5
				y = -1.9 * u * u
				m.set_instance_shader_parameter("sonum", clampf(u * 1.3, 0.0, 1.0))
				yr.set_instance_shader_parameter("sonum", clampf(u * 1.6, 0.0, 1.0))
			m.position.y = y
			m.set_instance_shader_parameter("titre", 0.03 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
			yr.scale.z = 1.05 * clampf(x / 0.15, 0.05, 1.0)
			# yan duvardan küçük çakıllar (yakında üç, ortada bir, uzakta yok)
			if x > 0.35 and x < tut and uzak < 45.0 and x > float(e["cak"]):
				e["cak"] = x + randf_range(0.6, 1.4) * (1.0 if uzak < 20.0 else 2.5)
				_cakil(pj, v, kok, sd * sx, d, h, x, omur))
		O.surec(yr, omur, func(_x: float): pass)   # yarık sırtla birlikte silinir
		# kopuş: kırık kabuk + toz sırta yakın, ayak altında
		if uzak < 50.0:
			var tz := O.toz(14 if uzak < 20.0 else 6, 0.6, (Vector3.UP * 1.2 + sd * sx).normalized(), 35.0, 2.0, 4.5, TOZ)
			O.sahne().add_child(tz)
			tz.global_position = base + Vector3.UP * 0.2
			tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)


## Sırtın yola bakan üst kenarından düşüp tabana oturan çakıl; sırtla birlikte gömülür
static func _cakil(pj, v: Dictionary, kok: Node3D, dis: Vector3, d: Vector3, h: float, t0: float, omur: float) -> void:
	if not is_instance_valid(kok):
		return
	var p0: Vector3 = kok.global_position - dis * 0.15 + d * randf_range(-0.9, 0.9) + Vector3.UP * (1.45 * h)
	var p1: Vector3 = pj.gp(kok.global_position - dis * randf_range(0.55, 0.95) + d * randf_range(-0.9, 0.9))
	var c := O.mi(v, "cakil%d" % randi_range(0, 2), O.tas("T"))
	O.sahne().add_child(c)
	c.global_position = p0
	c.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var dn := Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
	var kal := omur - t0
	var dus := sqrt(2.0 * maxf(0.2, p0.y - p1.y) / 14.0)
	O.surec(c, kal, func(x: float):
		if x < dus:
			var u := x / dus
			c.global_position = p0.lerp(Vector3(p1.x, p0.y, p1.z), u) - Vector3.UP * (p0.y - p1.y - 0.06) * u * u
			c.rotation += dn / 60.0 * 3.0
		elif x < dus + 0.16:
			var u := (x - dus) / 0.16
			c.global_position = p1 + Vector3.UP * (0.06 + 0.12 * sin(u * PI))
		else:
			c.global_position = p1 + Vector3.UP * 0.06
		if x > kal - 0.45:
			c.set_instance_shader_parameter("sonum", (x - kal + 0.45) / 0.45))
