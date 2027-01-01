extends RefCounted
## Raiton: Daburu Rariatto v2 (Raiton rehberi kart 061, palet A): iki kişilik önden-arkadan makas.
## Oynanış eskisiyle birebir (raiton_g14.daburu_rariatto): ortak 21 m içinde aynı takımdan (kuyruklu değil) şart, yoksa uyarı;
## hedef 16 m, meşguliyet 1.0, 0.3 sn sonra kullanıcı hedefin önüne / ortak arkasına 1.2 m (0.2 sn), ortak 0.5 sn bekleyip 0.25 sn'de
## geri döner; 0.22 sn sonra boyun darbesi: hasar 3.6, savurma 6, kaldırma 10, sersemletme 1.0, duraklama 0.18, savunma deler; sarsıntı 1.0.
## Görsel: plan/blender/raiton/v2/raiton_daburu_rariatto.py → data/fx_raiton_daburu_rariatto.bin. Hazırlıkta iki savaşçının vuran kolunda
## yük omza toplanır; atılışta iki ayrı iz hedefe zıt yönlerden gelir (ortada boşluk); temasta iki hilal zıt yönde süpürüp söner.

const ID := "raiton_daburu_rariatto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 16.0)
	var partner: Node3D = null
	var best := 21.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f == c or f.is_dead() or Combat.hostile(c, f) or f is TailedBeast:
			continue
		var dd: float = f.global_position.distance_to(c.global_position)
		if dd < best and (f.get("team") == c.get("team")):
			best = dd
			partner = f
	if partner == null:
		if c is Player:
			Hud.msg("Daburu Rariatto iki kişilik tekniktir: yakında bir ortak (takım arkadaşı, gölge klon ya da çağrı) olmalı.", Color(0.75, 0.88, 1.0))
		return
	if tt == null:
		return
	if not v.is_empty():
		_omuz(pj, v, c, 1.4)
		_omuz(pj, v, partner, 1.4)
	pj.busy(c, 1.0)
	# geç çalışan işlevler serbest kalabilecek düğümü doğrudan yakalamaz (hedef / ortak ölürse "Lambda capture was freed")
	var tut := {"c": weakref(c), "tt": weakref(tt), "pt": weakref(partner)}
	pj.after(0.3, func():
		var cx = tut["c"].get_ref()
		var tx = tut["tt"].get_ref()
		var px = tut["pt"].get_ref()
		if not (pj.live(cx) and pj.live(tx)):
			return
		var d: Vector3 = tx.global_position - cx.global_position
		d.y = 0
		d = d.normalized()
		var p1: Vector3 = pj.gp(tx.global_position - d * 1.2)   # önden (kullanıcı)
		var p2: Vector3 = pj.gp(tx.global_position + d * 1.2)   # arkadan (ortak)
		if not v.is_empty():
			_iz(v, cx.global_position + Vector3.UP * 1.35, p1 + Vector3.UP * 1.35)
			if px != null and is_instance_valid(px):
				_iz(v, px.global_position + Vector3.UP * 1.35, p2 + Vector3.UP * 1.35)
		Sfx.play("whoosh", cx.global_position, 1.3, 0.55)
		var tw = cx.create_tween()
		tw.tween_property(cx, "global_position", p1, 0.2)
		if px != null and is_instance_valid(px):
			Sfx.play("whoosh", px.global_position, 1.15, 0.55)
			var back: Vector3 = px.global_position
			var tw2 = px.create_tween()
			tw2.tween_property(px, "global_position", p2, 0.2)
			tw2.tween_interval(0.5)
			tw2.tween_property(px, "global_position", back, 0.25)
		pj.after(0.22, func():
			var cy = tut["c"].get_ref()
			var ty = tut["tt"].get_ref()
			if cy != null and pj.live(ty):
				var neck: Vector3 = ty.global_position + Vector3.UP * 1.5
				if not v.is_empty():
					_makas(v, neck, d)
					_sok(v, ty)
				ty.take_hit(pj.inf(cy, ID, 3.6, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.18, "pierce_guard": true}))
				pj.shake(1.0)
				Sfx.play("zap", neck, 0.8, 0.9)))
	Sfx.play("thunder", c.global_position, 1.0)


## Vuran kol (sağ üst kol): dirsekten omza yürüyen kısa yaylar; kol nereye giderse oraya (kemik ekleri, her kare)
static func _omuz(pj, v: Dictionary, f: Node3D, sn: float) -> void:
	if not is_instance_valid(f):
		return
	var a: Node3D = pj.bone_attach(f, "RightLowerArm")
	var b: Node3D = pj.bone_attach(f, "RightUpperArm")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var m := O.mi(v, "sert_omuz", O.simsek("A"), {"yuru": 0.0, "titre": 0.015, "sik": 22.0})
	kok.add_child(m)
	var fw: WeakRef = weakref(f)
	var aw: WeakRef = weakref(a)
	var bw: WeakRef = weakref(b)
	var yer := func() -> bool:
		var fx = fw.get_ref()
		if fx == null or not is_instance_valid(fx):
			return false
		var ax = aw.get_ref() if aw else null
		var bx = bw.get_ref() if bw else null
		var p0: Vector3 = ax.global_position if ax != null and is_instance_valid(ax) and ax.is_inside_tree() else fx.global_position + Vector3.UP * 1.15
		var p1: Vector3 = bx.global_position if bx != null and is_instance_valid(bx) and bx.is_inside_tree() else fx.global_position + Vector3.UP * 1.45
		var ek := p1 - p0
		if ek.length() < 0.05:
			ek = Vector3.UP * 0.3
		kok.global_transform = Transform3D(Basis.looking_at(ek.normalized(), Vector3.UP if absf(ek.normalized().y) < 0.95 else Vector3.RIGHT), p0)
		kok.scale = Vector3.ONE * clampf(ek.length() / 0.42, 0.6, 2.2)
		return true
	yer.call()
	var l := O.isik(kok, 0.0, 3.0)
	O.surec(kok, sn, func(x: float):
		if not yer.call():
			kok.visible = false
			return
		m.set_instance_shader_parameter("yuru", clampf(x / 0.35, 0.0, 1.0) * 1.1)
		m.set_instance_shader_parameter("guc", 0.6 + 0.4 * clampf(x / 0.3, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - (sn - 0.25)) / 0.25, 0.0, 1.0))
		if l:
			l.light_energy = 1.2 * clampf(x / 0.3, 0.0, 1.0) * (1.0 - clampf((x - (sn - 0.25)) / 0.25, 0.0, 1.0)))
	kok.tree_exiting.connect(func():
		for w in [aw, bw]:
			var e = w.get_ref() if w else null
			if e != null and is_instance_valid(e):
				e.queue_free())


## Atılış izi: başlangıçtan varışa 0.2 sn'de uzar (kök kaynakta), sonra arkadan söner; dünyada kalır
static func _iz(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var L := a.distance_to(b)
	if L < 0.3:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at((b - a).normalized(), Vector3.UP), a)
	kok.scale = Vector3(1.0, 1.0, L)
	var m := O.mi(v, "sert_iz", O.simsek("A"), {"yuru": 0.0, "titre": 0.03, "sik": 26.0})
	kok.add_child(m)
	O.surec(kok, 0.5, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.28, 0.0, 1.0)))


## Makas: iki hilal boyunda zıt yönde süpürür (önce yol, sonra ince lifler söner); tepeleri arasında koyu aralık
static func _makas(v: Dictionary, neck: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = neck
	var ms: Array = []
	for s in [1.0, -1.0]:
		var yon: Vector3 = d * s
		var h := Node3D.new()
		kok.add_child(h)
		h.global_transform = Transform3D(Basis.looking_at(yon, Vector3.UP), neck - yon * 0.14)
		var m := O.mi(v, "sert_yay", O.simsek("A"), {"yuru": 0.0, "titre": 0.025, "sik": 24.0})
		h.add_child(m)
		ms.append(m)
	var l := O.isik(kok, 6.0, 8.0)
	if O.kamera_uzak(neck) < 30.0:
		var k := O.kivilcim(10, 0.15, Vector3.UP, 80.0, 3.0, 7.0, ["CBF9FF", "4FAFFF"])
		O.sahne().add_child(k)
		k.global_position = neck
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	O.surec(kok, 0.42, func(x: float):
		for m in ms:
			m.set_instance_shader_parameter("yuru", clampf(x / 0.09, 0.0, 1.0) * 1.05)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.28, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))


## Hedefin boynunda kısa çatallar (sersemleme süresince seyrek yanıp söner)
static func _sok(v: Dictionary, tt: Node3D) -> void:
	var h = tt.get("height")
	var boy: float = float(h) if h != null else 1.8
	var kok := Node3D.new()
	tt.add_child(kok)
	kok.position = Vector3(0, boy * 0.82, 0)
	kok.scale = Vector3.ONE * clampf(boy / 1.8, 0.6, 3.0)
	var m := O.mi(v, "sert_sok", O.simsek("A"), {"titre": 0.03, "sik": 14.0})
	kok.add_child(m)
	O.surec(kok, 1.0, func(x: float):
		kok.rotation.y = floor(x * 7.0) * 1.3
		m.set_instance_shader_parameter("guc", 0.7 + 0.3 * sin(x * 40.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.6, 0.0, 1.0)))
