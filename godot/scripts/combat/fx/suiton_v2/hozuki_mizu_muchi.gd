extends RefCounted
## Suiton: Suiben (Hōzuki kırbacı) v2 (Suiton rehberi kart 067): avuçtan çıkan kalın, burgulu su halatı hedefin dış yanından dolanır;
## sargı bedende belirir, uç geri dönüp ilk sargının altına girer (gerilim nabzı); Raiton bilen yapanda halat boyunca ince kesikli şimşek
## damarı akar (Raiton yoksa bu katman HİÇ yok); bağ bitince gerilim çözülür, sargı gevşer, uçlardan damlalar kopar.
## Hedef yoksa halat önde yatay yay çizip ucu yere şaklar (hilal sıçrama + ıslak iz).
## Oynanış eskisiyle birebir (suiton_g20.mizu_muchi): meşguliyet 0.8, menzil 12, 0.2 sn'de: hedef yoksa önde yay (0.35 sn) + hit_zone
## (9 m, 14°... eski değerler: 9.0, 14.0, 2.5), hasar 0.6 itme 8 ağır; hedef varsa bağ 2.2 sn + ıslak 6 sn + hasar 0.5 (itme 0, hafif);
## Raiton: 0.5 sn sonra şimşek hasarı 0.9 (ağır, sersemletme 1.0) + yazı. Yapay zekâ için Raiton koşulu aynı (kendi elementi).
## Görsel: plan/blender/suiton/v2/hozuki_mizu_muchi.py → data/fx_hozuki_mizu_muchi.bin

const ID := "hozuki_mizu_muchi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")
const SIMSEK := ["3FA9E0", "BFF4FF", "FFFFFF"]   # tekniğin kendi kesikli damarı (Raiton yardımcısı değil)


## Yol gövdesi: sn boyunca her kare fn(k) -> 24 nokta (boşsa gizlenir)
static func _yol(v: Dictionary, ad: String, aile, sn: float, fn: Callable, prm := {}) -> MeshInstance3D:
	var g := SO.yol_govde(v, ad, aile, 1.0, 0.6, prm)
	O.surec(g, sn, func(x: float):
		var o: PackedVector3Array = fn.call(x / sn)
		if o.size() == 24:
			g.visible = true
			SO.yol_ver(g, o)
		else:
			g.visible = false)
	return g


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 12.0)
	var d = pj.fwd(c, tt if tt else t)
	var rai = ("raiton" in Game.profile.get("elements", [])) if c is Player else String(c.get("element") if c.get("element") != null else "") == "raiton"
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	pj.after(0.2, func():
		var cc = SO.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var t2 = SO.al(h, "t")
		if t2 == null or not pj.live(t2):
			var side = d.cross(Vector3.UP).normalized()
			if not v.is_empty():
				_yol(v, "ip", "J", 0.35, func(k: float) -> PackedVector3Array:   # önde yatay yay, uç geriden gelir
					var o := PackedVector3Array()
					var c3 = SO.al(h, "c")
					if c3 == null:
						return o
					var a: Vector3 = pj.hand_pos(c3, true)
					var ang = lerpf(-0.9, 0.9, smoothstep(0.0, 1.0, k))
					var reach = clampf(k * 2.0, 0.1, 1.0)
					for i in 24:
						var u = i / 23.0
						var dd = d.rotated(Vector3.UP, ang - u * u * 0.6)
						o.append(a + dd * 9.0 * u * reach + Vector3.UP * (sin(u * PI) * 0.6 - u * 1.0) + side * sin(u * 8.0 - k * 14.0) * 0.12 * u)
					return o, {"dalga": 0.02, "akis": 5.0, "salinim": 0.03})
			pj.after(0.3, func():
				var c4 = SO.al(h, "c")
				if c4 and not v.is_empty():
					_sak(v, pj.gp(c4.global_position + d.rotated(Vector3.UP, 0.6) * 8.5), d))
			Combat.hit_zone(cc, cc.global_position, d, 9.0, 14.0, 2.5, pj.inf(cc, ID, 0.6, {"knock": 8.0, "kind": "heavy", "element": "suiton"}))
			Sfx.play("whoosh", cc.global_position, 1.1, 0.6)
			return
		# halat elden hedefe uzanır, dış yanından dolanır, bağlar
		var sgn = 1.0 if randf() < 0.5 else -1.0
		if not v.is_empty():
			_yol(v, "ip", "J", 2.2, func(k: float) -> PackedVector3Array:
				var o := PackedVector3Array()
				var c3 = SO.al(h, "c")
				var t3 = SO.al(h, "t")
				if c3 == null or t3 == null:
					return o
				var tm = k * 2.2
				var a: Vector3 = pj.hand_pos(c3, true)
				var b: Vector3 = t3.global_position + Vector3.UP * 1.0
				var reach = clampf(tm / 0.22, 0.05, 1.0)
				var span = b - a
				var sd = span.cross(Vector3.UP)
				sd = (sd.normalized() if sd.length() > 0.01 else Vector3.RIGHT) * sgn
				var slack = (1.0 - reach) * 1.4 + 0.25
				if tm > 1.8:
					slack += (tm - 1.8) * 1.5   # gerilim çözülür, halat sarkar
				for i in 24:
					var u = i / 23.0 * reach
					var wv = sin(u * TAU * 1.5 - tm * 9.0) * 0.12 * (1.0 - u) * (1.0 + (1.0 - reach) * 3.0)
					o.append(a + span * u + Vector3.UP * (sin(u * PI) * slack * 0.8 - (maxf(0.0, tm - 1.8) * u * 2.0)) + sd * (sin(u * PI) * slack + wv))
				return o, {"dalga": 0.02, "akis": 4.0, "salinim": 0.02})
			_dolan(pj, v, t2, sgn)
		pj.st(t2, "bind", 2.2)
		pj.st(t2, "wet", 6.0)
		t2.take_hit(pj.inf(cc, ID, 0.5, {"knock": 0.0, "kind": "light", "element": "suiton"}))
		if rai:
			pj.after(0.5, func():
				var c5 = SO.al(h, "c")
				var t5 = SO.al(h, "t")
				if t5 == null or not pj.live(t5) or c5 == null:
					return
				if not v.is_empty():
					_yol(v, "simsek", SIMSEK, 0.6, func(_k: float) -> PackedVector3Array:   # kesikli damar halat boyunca titrer
						var o := PackedVector3Array()
						var c6 = SO.al(h, "c")
						var t6 = SO.al(h, "t")
						if c6 == null or t6 == null:
							return o
						var a: Vector3 = pj.hand_pos(c6, true)
						var b: Vector3 = t6.global_position + Vector3.UP * 1.0
						for i in 24:
							var u = i / 23.0
							o.append(a.lerp(b, u) + Vector3.UP * sin(u * PI) * 0.25 + Vector3(randf_range(-0.06, 0.06), randf_range(-0.06, 0.06), randf_range(-0.06, 0.06)) * sin(u * PI))
						return o, {"dalga": 0.0, "akis": 9.0, "kopuk": 2.0, "sonum": 0.45})
				Combat.popup_text(t5.global_position + Vector3.UP * 2.4, "Kırbaçtan şimşek!", Color(0.8, 0.9, 1.0))
				Sfx.play("zap", t5.global_position, 1.0)
				t5.take_hit(pj.inf(c5, ID, 0.9, {"knock": 0.0, "kind": "heavy", "element": "raiton", "stun": 1.0})))
		Sfx.play("water", t2.global_position, 1.0, 0.6))   # ıslak halat gerilimi
	Sfx.play("water", c.global_position, 1.3)


## Sargı (hedefe bağlı, 2.2 sn): 0-0.25 sn sarmal belirir (dış yandan uca), uç ilk sargının altına girince gerilim nabzı;
## 1.8 sn'den sonra gevşer, çözülür, uçlardan damlalar kopar
static func _dolan(pj, v: Dictionary, tt: Node3D, sgn: float) -> void:
	var coil := Node3D.new()
	var dm := O.mi(v, "dolan", O.su("J"), {"dalga": 0.015, "akis": 2.0, "salinim": 0.0, "sonum": 1.0})
	dm.rotation.y = 0.0 if sgn > 0.0 else PI   # sargı halatın geldiği yandan başlar
	var boy: float = float(tt.get("height")) if tt.get("height") != null else 1.75
	dm.scale = Vector3(1.0, boy / 1.75, 1.0)
	coil.add_child(dm)
	pj.attach(tt, coil, 2.2, Vector3.ZERO)
	var s0: Vector3 = coil.scale
	var damla := {"ok": false}
	var coil_kutu := [coil]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(dm, 2.2, func(x: float):
		var coil_can = VFX.canli(coil_kutu)
		var ac := clampf(x / 0.25, 0.0, 1.0)
		var kap := 1.0 + 0.5 * (1.0 - ac) * (1.0 - ac)   # dıştan içe kapanır (eski 1.5 → 1)
		var ger := 1.0 - (0.05 * (0.5 + 0.5 * sin(x * 11.0)) if x > 0.25 else 0.0)
		var cz := clampf((x - 1.8) / 0.4, 0.0, 1.0)
		var gev := 1.0 + 0.25 * cz
		if is_instance_valid(coil_can):
			coil_can.scale = Vector3(s0.x * kap * ger * gev, s0.y * (1.0 - 0.1 * cz), s0.z * kap * ger * gev)
		dm.set_instance_shader_parameter("sonum", (1.0 - ac) if x < 0.3 else cz)
		if cz > 0.0 and not damla["ok"]:
			damla["ok"] = true
			if O.kamera_uzak(dm.global_position) < 35.0:
				var dr := O.damla(10, 0.35, Vector3.DOWN, 45.0, 0.5, 2.0, ["E1FFFF", "40C5DE"])
				O.sahne().add_child(dr)
				dr.global_position = dm.global_position + Vector3.UP * 1.0
				dr.get_tree().create_timer(1.3).timeout.connect(dr.queue_free))


## Şaklama: ucun yere vurduğu yerde hilal sıçrama + kısa ıslak iz
static func _sak(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var sk := O.mi(v, "sak", O.su("J"), {"dalga": 0.03, "salinim": 0.05})
	O.sahne().add_child(sk)
	sk.global_position = g
	sk.look_at(g + d, Vector3.UP)
	O.surec(sk, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 2.0)
		sk.scale = Vector3(0.4 + 1.1 * u, 0.3 + 1.0 * u - 0.5 * clampf((x - 0.25) / 0.3, 0.0, 1.0), 0.4 + 1.1 * u)
		sk.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	SO.islak(v, "islak", g, 1.2, 4.0)
	O.YI.ekle(g, 1.2, O.YI.SU, 4.0)
	Sfx.play("water", g, 1.6, 0.6)
