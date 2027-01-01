extends RefCounted
## Chidori v2 (Raiton rehberi kart 002): avuçta birbiri üstüne binen keskin yıldırım tüyleri.
## Oynanış eskisiyle birebir (raiton_g9.raiton_chidori): hasar 34 × çarpan, knock 14, launch 3, heavy, hitstop 0.12, stun 1.0;
## avuç kemiğe bağlı + Chidori hazırlık pozu, 0.55 sn sonra 60 kare/sn hücum (hız 30, en çok 0.6 sn), isabet küresi önde 1.0 m / yarıçap 1.0,
## isabette sarsıntı 1.0 + "boom"; 3 sn emniyet temizliği.
## Görsel: plan/blender/raiton/v2/raiton_chidori.py → data/fx_raiton_chidori.bin. 0-0.20 sn ilk teller avuçtan yere iner, 0.20-0.45 avuçta
## düğüm sıkışır, tüyler yoğunlaşır, bilekten parmaklara çatallar yürür; koşuda teller geriye taranır; temasta avuç ekseninde kama + dışa
## açılan yan kollar; son teller bileğe çekilerek söner. Elin sürttüğü yerde dağlanmış oluk.

const ID := "raiton_chidori"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	var info := {"dmg": 34.0 * m, "element": "raiton", "knock": 14.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.12, "stun": 1.0}
	var hand := Node3D.new()
	Jutsu._palm(c, hand)
	var gv := _gorsel(pj, c, hand, v)
	Sfx.play("chidori", c.global_position)
	Jutsu._pose_chidori_charge(c)   # anime hazırlık: çömelir, sağ el yere yakın önde, sol el sağ bileği tutar
	var cw: WeakRef = weakref(c)
	var hw: WeakRef = weakref(hand)
	var tid: int = t.get_instance_id() if is_instance_valid(t) else 0
	var st := {"t": 0.0, "done": false, "ran": false, "p0": Vector3.ZERO, "iz": 0.0}
	pj.after(0.55, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		st["p0"] = pj.gp(cc.global_position)
		gv["kosu"] = true
		var timer := Timer.new()
		timer.wait_time = 1.0 / 60.0
		cc.add_child(timer)
		timer.timeout.connect(func():
			var cx = cw.get_ref()
			var tt = instance_from_id(tid) if tid != 0 and is_instance_id_valid(tid) else null
			st["t"] += 1.0 / 60.0
			if bool(st["done"]) or cx == null:
				timer.queue_free()
				return
			var d: Vector3
			if cx is Player:
				d = Jutsu._aim_flat(cx, tt)
				cx.facing = atan2(-d.x, -d.z)
			elif tt and is_instance_valid(tt) and not tt.is_dead():
				d = R.yassi(tt.global_position - cx.global_position)
			else:
				d = cx.face_dir()
			cx.velocity = d * 30.0
			gv["yon"] = d
			if cx is Player:
				cx.combat.action = "cast"
				cx.combat.t = -10.0
			if cx.get("model"):   # kaymadan koşar: sağ kol geride aşağıda
				if not bool(st["ran"]):
					st["ran"] = true
					Jutsu._pose_chidori_run(cx)
				cx.model.play("run", 0.08, 1.9)
			var g: Vector3 = pj.gp(cx.global_position)
			if (g - Vector3(st["p0"])).length() > 1.2:   # elin sürttüğü yerde dağlanmış oluk
				var p0: Vector3 = st["p0"]
				R.iz(v, "oluk", (p0 + g) * 0.5, 0.5, p0.distance_to(g), 6.0, g - p0)
				st["p0"] = g
			var pt: Vector3 = cx.global_position + Vector3.UP * 1.1 + d * 1.0
			var hits = Combat.hit_sphere(cx, pt, 1.0, info)
			if not hits.is_empty() or float(st["t"]) > 0.6:
				st["done"] = true
				Jutsu._palm_release(cx)
				if cx.get("model") and cx.model.get("overlay"):
					cx.model.overlay.set_pose("cast", 0.0)
				if cx is Player:
					cx.combat.action = ""
				cx.velocity = Vector3.ZERO
				if not hits.is_empty():   # delip geçer: avuç ekseninde kama, yan kollar dışa; yerde yanık
					_kama(pj, v, pt, d, hits)
					pj.shake(1.0)
					Sfx.play("boom", pt, 1.2)
				gv["bit"] = 0.0
				var h = hw.get_ref()
				if h != null:
					h.get_tree().create_timer(0.25).timeout.connect(func():
						var h2 = hw.get_ref()
						if h2 != null and is_instance_valid(h2):
							h2.queue_free())
				timer.queue_free())
		timer.start())
	pj.after(3.0, func():   # her ihtimale karşı (yapan öldü / iptal)
		var h = hw.get_ref()
		if h != null:
			h.queue_free())


## Avuç görseli: kare kare elin gerçek yerini izler (dünya yönünde: koşuda teller geriye taranır)
static func _gorsel(pj, c: Node3D, hand: Node3D, v: Dictionary) -> Dictionary:
	var gv := {"kosu": false, "yon": R.yassi(c.face_dir()), "bit": -1.0, "t": 0.0}
	var kok := Node3D.new()
	kok.top_level = true
	hand.add_child(kok)
	var dg := R.kanal(v, "sert_dugum", "E", {"titre": 0.012, "sik": 24.0})
	kok.add_child(dg)
	var tuy: Array = []
	for i in 3:
		var tm := R.kanal(v, "sert_tuy%d" % i, "E", {"titre": 0.03, "sik": 20.0, "yuru": 0.0})
		tm.visible = false
		kok.add_child(tm)
		tuy.append(tm)
	var tara: Array = []
	for i in 2:
		var tm := R.kanal(v, "sert_tara%d" % i, "E", {"titre": 0.045, "sik": 22.0, "yuru": 0.0})
		tm.visible = false
		kok.add_child(tm)
		tara.append(tm)
	var kol := R.kanal(v, "sert_kol", "E", {"titre": 0.006, "sik": 26.0, "yuru": 0.0})
	kol.top_level = true
	kok.add_child(kol)
	var yer := R.kanal(v, "sert_yer", "E", {"titre": 0.025, "sik": 18.0, "yuru": 0.0})
	yer.top_level = true
	kok.add_child(yer)
	var l := O.isik(kok, 2.6, 7.0)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 3.0, func(x: float):
		var t := x
		if not hand.is_inside_tree():
			return
		var p: Vector3 = hand.global_position
		var bilek: Vector3 = hand.get_parent().global_position if hand.get_parent() is BoneAttachment3D else p - Vector3.UP * 0.1
		var cc = cw.get_ref()
		var uzak := O.kamera_uzak(p)
		var y: Vector3 = gv["yon"]
		var g := clampf((t - 0.05) / 0.4, 0.15, 1.0)
		var olc := 1.0
		if float(gv["bit"]) >= 0.0:   # bitiş: son teller bileğe çekilir
			if not gv.has("b0"):
				gv["b0"] = t
			var u := clampf((t - float(gv["b0"])) / 0.2, 0.0, 1.0)
			olc = 1.0 - u
			p = p.lerp(bilek, u)
		kok.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP).scaled(Vector3.ONE * maxf(0.01, olc)), p)
		dg.scale = Vector3.ONE * (0.5 + 0.5 * g)
		dg.set_instance_shader_parameter("guc", g)
		var hz := int(t * 12.0)   # ince lif dizilimi saniyede 12 kez değişir (kırık titreşimi ayrıca her kare)
		for i in 3:
			var tm: MeshInstance3D = tuy[i]
			tm.visible = not bool(gv["kosu"]) and t > 0.12 and hz % 3 == i and (uzak < 40.0 or i == 0)
			tm.scale = Vector3.ONE * (0.45 + 0.55 * g)
			tm.set_instance_shader_parameter("yuru", clampf((t - 0.12) / 0.2, 0.0, 2.0))
			tm.set_instance_shader_parameter("guc", g)
		for i in 2:
			var tm: MeshInstance3D = tara[i]
			tm.visible = bool(gv["kosu"]) and hz % 2 == i
			tm.set_instance_shader_parameter("yuru", clampf((t - 0.55) / 0.06, 0.0, 2.0))
		# bilekten parmaklara yürüyen çatallar (gerçek bilek → avuç ekseninde)
		var bk := p - bilek
		kol.visible = t > 0.2 and bk.length() > 0.02 and uzak < 25.0
		if kol.visible:
			kol.global_transform = Transform3D(R.bakis(bk).scaled(Vector3.ONE * (bk.length() / 0.117) * maxf(0.01, olc)), bilek)
			kol.set_instance_shader_parameter("yuru", clampf((t - 0.2) / 0.2, 0.0, 2.0))
		# ilk teller yere: gerçek zemin, avuç yüksekliğine göre boy
		yer.visible = t < 0.5 and not bool(gv["kosu"])
		if yer.visible:
			var gz: Vector3 = pj.gp(p)
			var hgt := clampf(p.y - gz.y, 0.1, 1.2)
			yer.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP).scaled(Vector3(1.0, hgt / 0.5, 1.0)), Vector3(p.x, gz.y, p.z))
			yer.set_instance_shader_parameter("yuru", clampf(t / 0.18, 0.0, 2.0))
			yer.set_instance_shader_parameter("sonum", clampf((t - 0.38) / 0.12, 0.0, 1.0))
		if l:
			l.light_energy = 2.6 * g * olc
		if cc == null and float(gv["bit"]) < 0.0:
			gv["bit"] = 0.0)
	return gv


## Temas: avuç ekseninde kama + dışa açılan yan kollar (yalnız gerçek isabette), yanık, beden yayları, keskin kıvılcım
static func _kama(pj, v: Dictionary, pt: Vector3, d: Vector3, hits: Array) -> void:
	var k := R.kanal(v, "sert_kama", "E", {"titre": 0.03, "sik": 26.0, "yuru": 0.0})
	O.sahne().add_child(k)
	k.global_transform = Transform3D(R.bakis(d), pt - d * 0.6)
	O.surec(k, 0.42, func(x: float):
		k.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		k.set_instance_shader_parameter("guc", 1.0 - 0.3 * clampf((x - 0.05) / 0.2, 0.0, 1.0))
		k.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.32, 0.0, 1.0)))
	R.iz(v, "delis", pj.gp(pt), 4.8 * VFX.yog, 4.8 * VFX.yog, 9.0, d)
	R.isik(pt, 12.0, 20.0, 0.5)
	R.kivilcim(pt + d * 0.3, 12, d, 60.0)
	for e in hits:
		if e is Node3D:
			R.sars(v, "sert_sars", e, 1.0)
