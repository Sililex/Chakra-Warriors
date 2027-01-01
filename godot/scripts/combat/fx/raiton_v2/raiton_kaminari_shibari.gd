extends RefCounted
## Raiton: Kaminari Shibari v2 (Raiton rehberi kart 054, palet E): hedef çevresine kapanan elektrik zincirleri.
## Oynanış eskisiyle birebir (raiton_g4.kaminari_shibari): menzil 18, meşguliyet 0.7, hedef yoksa çıkar; 3.0 sn bağ (bind),
## 3 sn boyunca her 0.5 sn'de hasar 0.2 (knock 0, light).
## Görsel: plan/blender/raiton/v2/raiton_kaminari_shibari.py → data/fx_raiton_kaminari_shibari.bin.
## Hazırlık (mühürden sonra): iki elin önünde iki karşılıklı küçük halka belirip döner. Atış: elden hedefe kısa kanal; bel ve göğüste iki
## oval baklalı zincir halkası (her ikinci bakla çeyrek tur dönük) genişten kapanır, aralarından ince akım geçer. Kilit: her hasar anında
## dört düğüm parlar, zincir şakırdar. Kurtuluş (3 sn) ya da ölüm: halkalar uçlardan açılıp dağılır. Halkalar hedefin kalça ve göğüs
## kemiklerini her karede izler (konum), hedefin baktığı yöne döner.

const ID := "raiton_kaminari_shibari"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")
const ZINCIR := ["E8FCFF", "64CFFF", "225BD7"]


## Mühürden sonra: ön kollar çekilirken iki elde karşılıklı küçük halka (salınıma dek)
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty() or O.kamera_uzak(c.global_position) > 40.0:
		return
	var cw: WeakRef = weakref(c)
	for i in 2:
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.top_level = true
		var hk := O.mi(v, "halka%d" % i, O.govde(ZINCIR))
		var ak := O.mi(v, "sert_akim%d" % i, O.simsek("E", 1.7), {"titre": 0.01, "sik": 24.0, "guc": 0.6})
		kok.add_child(hk)
		kok.add_child(ak)
		var sag := i == 0
		var sure := maxf(0.2, rt)
		O.surec(kok, sure + 0.1, func(x: float):
			var cx = cw.get_ref()
			if cx == null or not is_instance_valid(cx):
				kok.visible = false
				return
			var gel := clampf(x / 0.2, 0.0, 1.0)
			var p: Vector3 = pj.live_hand(cx, sag)
			var fd: Vector3 = cx.face_dir()
			kok.global_transform = Transform3D(Basis.looking_at(fd, Vector3.UP).rotated(fd, (1.0 if sag else -1.0) * 0.6) * Basis(Vector3.RIGHT, PI * 0.5), p + fd * 0.12)
			kok.rotate_object_local(Vector3.UP, x * (9.0 if sag else -9.0))
			kok.scale = Vector3.ONE * 0.32 * gel
			hk.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.1, 0.0, 1.0) * 1.05))
	Sfx.play("chain", c.global_position, 1.4, 0.35)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var el: Vector3 = pj.hand_pos(c, true)
	var fr := O.mi(v, "sert_firlat", O.simsek("E", 1.9), {"titre": 0.05, "sik": 28.0})
	O.sahne().add_child(fr)
	H.kopru(fr, el, tt.global_position + Vector3.UP, 1.4)
	H.cak(fr, 0.06, 0.08, 0.15)
	pj.st(tt, "bind", 3.0)
	_zincir(pj, v, tt)
	var tw: WeakRef = weakref(tt)
	var cw: WeakRef = weakref(c)
	pj.every(3.0, 0.5, func(_i, _k):
		var tx = tw.get_ref()
		var cx = cw.get_ref()
		if tx != null and cx != null and pj.live(tx):
			tx.take_hit(pj.inf(cx, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton"}))
			if tx.has_meta("ks_kilit"):
				(tx.get_meta("ks_kilit") as Dictionary)["t"] = Time.get_ticks_msec() / 1000.0
			Sfx.play("chain", tx.global_position, 1.2 + randf() * 0.2, 0.4), Callable())
	Sfx.play("thunder", tt.global_position, 1.3)
	var il := Node3D.new()
	O.sahne().add_child(il)
	il.global_position = tt.global_position + Vector3.UP
	var l := O.isik(il, 4.0, 8.0)
	O.surec(il, 0.25, func(x: float):
		if l:
			l.light_energy = 4.0 * (1.0 - x / 0.25))


## İki halka: 0.12 sn'de genişten kapanır; 3 sn kilit; sonda (ya da hedef ölünce) uçlardan açılıp 0.15 sn'de söner
static func _zincir(pj, v: Dictionary, tt: Node3D) -> void:
	var b = tt.get("height")
	var boy := float(b) if b != null else 1.75
	var s := boy / 1.75
	var kilit := {"t": -10.0}
	tt.set_meta("ks_kilit", kilit)
	var tw: WeakRef = weakref(tt)
	var kemik := ["Hips", "Chest"]
	var yuks := [0.5, 0.72]
	for i in 2:
		var ba = pj.bone_attach(tt, kemik[i])
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		var hk := O.mi(v, "halka%d" % i, O.govde(ZINCIR))
		hk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		var ak := O.mi(v, "sert_akim%d" % i, O.simsek("E", 1.7), {"titre": 0.015, "sik": 22.0, "guc": 0.7, "yuru": 0.0})
		var dg := O.mi(v, "sert_dugum%d" % i, O.simsek("E", 2.0), {"titre": 0.02, "sik": 30.0, "sonum": 1.0})
		kok.add_child(hk)
		kok.add_child(ak)
		kok.add_child(dg)
		var bw: WeakRef = weakref(ba) if ba else null
		var dur := {"bitis": 3.0}
		var yon := 1.0 if i == 0 else -1.0
		O.surec(kok, 3.4, func(x: float):
			var tx = tw.get_ref()
			var olu: bool = tx == null or not is_instance_valid(tx) or not pj.live(tx)
			if olu and x < dur["bitis"]:
				dur["bitis"] = x   # erken bitiş: hedef öldü / silindi → hemen dağıl
			var bit: float = dur["bitis"]
			if not olu:
				var bx = bw.get_ref() if bw else null
				var p: Vector3 = bx.global_position if bx != null and is_instance_valid(bx) and bx.is_inside_tree() else tx.global_position + Vector3.UP * boy * yuks[i]
				var fd: Vector3 = tx.face_dir() if tx.has_method("face_dir") else -tx.global_basis.z
				fd.y = 0.0
				kok.global_transform = Transform3D(Basis.looking_at(fd.normalized() if fd.length() > 0.05 else Vector3.FORWARD, Vector3.UP), p)
			var kap := clampf(x / 0.12, 0.0, 1.0)
			var ac := clampf((x - bit) / 0.15, 0.0, 1.0)
			var r := (2.2 - 1.2 * (1.0 - pow(1.0 - kap, 3.0))) * (1.0 + 0.8 * ac)
			kok.scale = Vector3(r * s, s * (1.0 - 0.3 * ac), r * s)
			kok.rotate_object_local(Vector3.UP, yon * (1.6 * (1.0 - kap) + 0.12 * sin(x * 3.0)))   # kapanırken dönerek oturur
			hk.set_instance_shader_parameter("sonum", ac * 1.05)
			ak.set_instance_shader_parameter("yuru", clampf((x - 0.08) / 0.12, 0.0, 2.0))
			ak.set_instance_shader_parameter("sonum", ac)
			var kt: float = Time.get_ticks_msec() / 1000.0 - float(kilit["t"])
			var parla := 1.0 - clampf(kt / 0.22, 0.0, 1.0)
			dg.set_instance_shader_parameter("sonum", 1.0 - parla if ac <= 0.0 else 1.0)
			ak.set_instance_shader_parameter("guc", 0.6 + 0.4 * parla)
			if x > bit + 0.16:
				kok.visible = false)
		if ba:
			pj.free_after(3.5, ba)
	pj.after(3.2, func():
		var tx = tw.get_ref()
		if tx != null and is_instance_valid(tx) and tx.has_meta("ks_kilit"):
			tx.remove_meta("ks_kilit"))
