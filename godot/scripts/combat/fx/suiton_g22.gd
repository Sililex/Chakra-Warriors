extends RefCounted
## Suiton grup 22 — Suien klanı I: Suihonryū, Midori Uzu, Mikazuki Suijin, Wakimizu Hashira, Kiyome no Ike. Görünen her şey Blender'dan
## (plan/blender/suiton/grup22.py; yeşim boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuienFX ile aynı; klan çarpanı,
## hedef noktası, dev gövde denetimi onun mekanik yardımcılarından (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


# ================================================================ Suihonryū — Yeşim Seli
## Kutsal yeşil sudan öne koşan dev dalga (sırtında su ejderi): yoluna çıkanı süpürür, ıslatır, savurur. Arkasında ıslak iz.
static func suihonryu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_suihonryu"
	var tt = pj.tg(c, t, 26.0)
	var fw: Vector3 = pj.fwd(c, tt)
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.01 else Vector3.FORWARD
	pj.busy(c, 0.9)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "push", 1.2)
	var m: float = _S()._mult(c)
	var start: Vector3 = pj.gp(c.global_position + fw * 2.5)
	var wave = KA.kur(ID, "dalga", 1.0, {"omur": 1.4, "sonme": 0.3})
	KA.koy(pj, wave, start, fw)
	wave.scale = Vector3.ONE * 0.2
	wave.create_tween().tween_property(wave, "scale", Vector3.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sfx.play("water", c.global_position, 0.85, 1.0)
	pj.shake(0.2)
	var done: Array = []
	var DIST := 32.0
	var wave_kutu := [wave]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.95, 0.03, func(i, k):
		var wave_can = VFX.canli(wave_kutu)
		if not is_instance_valid(wave_can):
			return
		var g: Vector3 = pj.gp(start + fw * DIST * k)
		wave_can.global_position = g
		var hits: Array = pj.hit(c, g + Vector3.UP * 2.0, 5.2, pj.inf(c, ID, 0.9 * m, {"knock": 18.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "dir": fw, "hitstop": 0.06}), done)
		done.append_array(hits)
		_wet(pj, hits)
		if i % 5 == 0:
			KA.iz(pj, ID, g - fw * 1.5, Vector2(10.0, 5.0), 8.0, fw), func():
		var wave_can = VFX.canli(wave_kutu)
		if not is_instance_valid(wave_can):
			return
		var g: Vector3 = wave_can.global_position
		var tw2 = wave_can.create_tween()
		tw2.tween_property(wave_can, "scale", Vector3(1.3, 0.05, 1.2), 0.3).set_ease(Tween.EASE_IN)
		tw2.tween_callback(wave_can.queue_free)
		KA.koy(pj, KA.kur(ID, "cok"), g, fw)
		SavasSuyu.bas(g, 6.0)
		pj.shake(0.3)
		Sfx.play("water", g, 0.6))


# ================================================================ Midori Uzu — Yeşil Girdap
## Hedefin altında dönen 10 m yeşil girdap: içindekileri merkeze çeker, döndükçe aşındırır (dev gövdeler kıpırdamaz).
static func midori_uzu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_midori_uzu"
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 9.0)
	pj.busy(c, 0.7)
	_S()._face(c, at)
	pj.anim(c, "cast", 1.2)
	var m: float = _S()._mult(c)
	var R := 10.0
	var DUR := 4.2
	var root = KA.kur(ID, "girdap", 1.0, {"omur": DUR + 0.2, "sonme": 0.35})
	KA.koy(pj, root, at, Vector3.FORWARD)
	root.scale = Vector3(0.1, 1.0, 0.1)
	root.create_tween().tween_property(root, "scale", Vector3.ONE, 0.35).set_ease(Tween.EASE_OUT)
	Sfx.play("water", at, 0.7, 0.9)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.04, func(i, k):
		var root_can = VFX.canli(root_kutu)
		if not is_instance_valid(root_can):
			return
		for e in pj.enemies_near(c, at, R):
			if _S()._big(e):
				continue
			var to: Vector3 = at - e.global_position
			to.y = 0.0
			if to.length() < 0.6:
				continue
			var tan: Vector3 = to.normalized().cross(Vector3.UP)
			var np: Vector3 = e.global_position + to.normalized() * minf(to.length(), 0.22) + tan * 0.12
			e.global_position = Vector3(np.x, e.global_position.y, np.z)
		if i % 6 == 0:
			_wet(pj, pj.hit(c, at + Vector3.UP * 0.9, R, pj.inf(c, ID, 0.075 * m, {"knock": 0.0, "kind": "light", "element": "suiton"})), 3.0)
		if i % 4 == 0:
			var a := randf() * TAU
			KA.koy(pj, KA.kur(ID, "serpinti", randf_range(0.8, 1.2)), at + Vector3(cos(a), 0.0, sin(a)) * R * 0.9 + Vector3.UP * 4.0, Vector3(-sin(a), 0, cos(a))), func():
		var root_can = VFX.canli(root_kutu)
		if is_instance_valid(root_can):
			var tw2 = root_can.create_tween()
			tw2.tween_property(root_can, "scale", Vector3(0.05, 1.0, 0.05), 0.3)
			tw2.tween_callback(root_can.queue_free)
		SavasSuyu.bas(at, 4.0))


# ================================================================ Mikazuki Suijin — Hilal Su Bıçakları
## Sıkıştırılmış kutsal sudan beş hilal: kol savuruşuyla yelpaze gibi fırlar (gerçek mermi), çarpınca dağılır.
static func mikazuki_suijin(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_mikazuki_suijin"
	var tt = pj.tg(c, t, 30.0)
	var fw: Vector3 = pj.fwd(c, tt)
	pj.busy(c, 0.55)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "slash_c", 1.5)
	var host: Node = _S()._host(c)
	var m: float = _S()._mult(c)
	for k in 5:
		pj.after(0.08 + k * 0.08, func():
			if not pj.live(c):
				return
			var dir: Vector3 = fw.rotated(Vector3.UP, (k - 2) * 0.14)
			if tt != null and pj.live(tt):
				var aim: Vector3 = (tt.global_position + Vector3.UP * 1.1) - (c.global_position + Vector3.UP * 1.3)
				dir = aim.normalized().rotated(Vector3.UP, (k - 2) * 0.1)
			var pr := Projectile.new()
			pr.shooter = c
			pr.vel = dir * 46.0
			pr.radius = 1.25
			pr.life = 1.1
			pr.info = pj.inf(c, ID, 0.32 * m, {"knock": 7.0, "kind": "heavy", "element": "suiton", "dir": dir})
			var vis = KA.kur(ID, "hilal")
			vis.rotation.z = (k - 2) * 0.12
			pr.add_child(vis)
			pr.on_hit = func(pos: Vector3, tgt: Node3D) -> void:
				KA.koy(pj, KA.kur(ID, "dagil"), pos, dir)
				if tgt != null:
					pj.st(tgt, "wet", 4.0)
			host.add_child(pr)
			pr.global_transform = Transform3D(Basis.looking_at(dir, Vector3.UP), c.global_position + Vector3.UP * 1.3 + dir * 0.9)
			Sfx.play("swing", c.global_position, 1.3, 0.6))


# ================================================================ Wakimizu Hashira — Yükselen Pınarlar
## Yerden sırayla fışkıran yeşil su sütunları: önce zeminde halka (kaçma fırsatı), sonra sütun hedefi havaya atar.
static func wakimizu_hashira(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_wakimizu_hashira"
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 10.0)
	pj.busy(c, 0.8)
	_S()._face(c, at)
	pj.anim(c, "crouch", 1.3)
	var m: float = _S()._mult(c)
	var spots: Array = [at]
	var a0 := randf() * TAU
	for k in 6:
		var a := a0 + k * TAU / 6.0
		spots.append(pj.gp(at + Vector3(cos(a), 0, sin(a)) * 5.0))
	for k in spots.size():
		var p: Vector3 = spots[k]
		pj.after(0.15 + k * 0.16, func():
			KA.koy(pj, KA.kur(ID, "halka"), p, Vector3.FORWARD))
		pj.after(0.55 + k * 0.16, func():
			if not pj.live(c):
				return
			var s := 1.0 if k == 0 else 0.85
			var col = KA.kur(ID, "sutun", s)
			KA.koy(pj, col, p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
			pj.shake(0.12)
			_wet(pj, pj.hit(c, p + Vector3.UP * 2.0, 2.9, pj.inf(c, ID, 0.3 * m, {"knock": 2.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05})))
			SavasSuyu.bas(p, 1.0)
			Sfx.play("water", p, randf_range(1.0, 1.25), 0.7))


# ================================================================ Kiyome no Ike — Arındıran Havuz
## Ayağının altında küçük kutsal havuz: içindeyken can + chakra yavaşça döner, yavaşlık / zehir / yanık / donma / çamur silinir.
## Müttefikler de yararlanır. (Rinne Tensei bedeli olan iyileşemez.)
static func kiyome_no_ike(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suien_kiyome_no_ike"
	pj.busy(c, 0.6)
	pj.anim(c, "seal", 1.1)
	var at: Vector3 = pj.gp(c.global_position)
	var R := 5.5
	var DUR := 7.0
	var pool = KA.kur(ID, "havuz", 1.0, {"omur": DUR, "sonme": 0.4})
	KA.koy(pj, pool, at, Vector3.FORWARD)
	pool.scale = Vector3(0.1, 1.0, 0.1)
	pool.create_tween().tween_property(pool, "scale", Vector3.ONE, 0.4).set_ease(Tween.EASE_OUT)
	var spring = KA.kur(ID, "pinar", 1.0, {"omur": DUR, "sonme": 0.4})
	KA.koy(pj, spring, at, Vector3.FORWARD)
	spring.scale = Vector3(1.0, 0.05, 1.0)
	spring.create_tween().tween_property(spring, "scale", Vector3.ONE, 0.5).set_ease(Tween.EASE_OUT)
	Sfx.play("water", at, 1.2, 0.6)
	var pool_kutu := [pool]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.25, func(i, _k):
		var pool_can = VFX.canli(pool_kutu)
		if not is_instance_valid(pool_can) or i % 2 != 0:
			return
		for f in c.get_tree().get_nodes_in_group("fighters"):
			if not pj.live(f) or (f != c and Combat.hostile(c, f)) or f.global_position.distance_to(at) > R + 0.4:
				continue
			for s in ["slow", "poison", "burn", "chilled", "mud"]:
				if f.get("statuses") is Dictionary:
					f.statuses.erase(s)
			if not ((f is Player and Buffs.has("rinne_bedel")) or f.has_meta("rinne_bedel")):
				f.hp = minf(f.max_hp, f.hp + f.max_hp * 0.025)
			if f.get("chakra") != null and f.get("max_chakra") != null:
				f.chakra = minf(f.max_chakra, f.chakra + f.max_chakra * 0.03)
			if i % 4 == 0:
				Combat.popup_text(f.global_position + Vector3.UP * 2.3, LazyFx.g("Lang").t("Arınma"), _S().JADE_LIGHT), Callable())
