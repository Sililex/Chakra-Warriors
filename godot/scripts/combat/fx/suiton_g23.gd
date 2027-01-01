extends RefCounted
## Suiton grup 23 — Suien klanı II: Ryokuu, Ryūsō, Shugo Izumi, Chakra Junkan, Eiyū no Hana. Görünen her şey Blender'dan
## (plan/blender/suiton/grup23.py; yeşim boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuienFX ile aynı; klan çarpanı,
## hedef noktası, izleme, görüş perdesi onun mekanik yardımcılarından (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


# ================================================================ Ryokuu — Yeşil Yağmur
## Hedef alana 7 sn yeşil yağmur: içindekiler aşınır, ıslanır, görüşü bulanır (NPC hedefini kaybeder, oyuncunun ekranı yeşil perdeyle kapanır).
static func ryokuu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_ryokuu"
	var tt = pj.tg(c, t, 28.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 12.0)
	pj.busy(c, 0.8)
	_S()._face(c, at)
	pj.anim(c, "cast", 1.0)
	var host: Node = _S()._host(c)
	var m: float = _S()._mult(c)
	var R := 14.0
	var DUR := 7.0
	var parts: Array = []
	var cloud = KA.kur(ID, "bulut", 1.0, {"omur": DUR, "sonme": 0.6, "dogus": 0.5})
	KA.koy(pj, cloud, at + Vector3.UP * 19.0, Vector3.FORWARD)
	parts.append(cloud)
	for gx in [-1, 0, 1]:
		for gz in [-1, 0, 1]:
			var o := Vector3(gx * 9.4, 0.0, gz * 9.4)
			var g: Vector3 = pj.gp(at + o)
			var zm = KA.kur(ID, "zemin", 1.0, {"omur": DUR, "sonme": 0.6, "dogus": 0.6})
			KA.koy(pj, zm, g, Vector3.FORWARD)
			parts.append(zm)
			for h in 4:
				var yg = KA.kur(ID, "yagmur", 1.0, {"omur": DUR, "sonme": 0.6, "dogus": 0.3 + h * 0.15})
				KA.koy(pj, yg, Vector3(g.x, at.y + h * 4.75, g.z), Vector3.FORWARD)
				parts.append(yg)
	Sfx.play("water", at, 0.6, 0.8)
	var veil := {"layer": null, "rect": null, "k": 0.0}
	pj.every(DUR, 0.033, func(i, k):
		var fade: float = minf(1.0, k * 8.0) * (1.0 - smoothstep(0.85, 1.0, k))
		# görüş perdesi (oyuncuya düşman biri atınca)
		var pl = Game.player
		var inside: bool = pl != null and is_instance_valid(pl) and pl != c and Combat.hostile(c, pl) and Vector2(pl.global_position.x - at.x, pl.global_position.z - at.z).length() < R
		veil["k"] = move_toward(float(veil["k"]), (0.85 * fade) if inside else 0.0, 0.05)
		if float(veil["k"]) > 0.01 and veil["layer"] == null:
			var cl := CanvasLayer.new()
			cl.layer = 3
			host.add_child(cl)
			var rect := ColorRect.new()
			rect.set_anchors_preset(Control.PRESET_FULL_RECT)
			rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var sm := ShaderMaterial.new()
			var sh := Shader.new()
			sh.code = Game.sh(_S().VEIL)
			sm.shader = sh
			rect.material = sm
			cl.add_child(rect)
			veil["layer"] = cl
			veil["rect"] = rect
		if veil["rect"] != null and is_instance_valid(veil["rect"]):
			(veil["rect"].material as ShaderMaterial).set_shader_parameter("k", float(veil["k"]))
		if i % 15 == 0:
			var hits: Array = pj.hit(c, at + Vector3.UP * 1.0, R, pj.inf(c, ID, 0.045 * m, {"knock": 0.0, "kind": "light", "element": "suiton"}))
			_wet(pj, hits, 3.0)
			for e in hits:
				if e is Enemy and randf() < 0.4:
					e.lose_target(0.8)   # yağmur perdesinde hedefi kaybeder
		if i % 30 == 0:
			SavasSuyu.bas(pj.gp(at + Vector3(randf_range(-R, R), 0, randf_range(-R, R)) * 0.6), 1.0)
		, func():
		for p in parts:
			if is_instance_valid(p):
				p.queue_free()
		if veil["layer"] != null and is_instance_valid(veil["layer"]):
			veil["layer"].queue_free())


# ================================================================ Ryūsō — Akıntı Atılışı
## Ayağının altından fışkıran su seli seni ileri fırlatır: yaklaşma ya da kaçış. Yoldakiler savrulur; atılış boyunca kaçış çerçevesi.
static func ryuso(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_ryuso"
	var tt = pj.tg(c, t, 16.0)
	var fw: Vector3 = pj.fwd(c, tt)
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.01 else Vector3.FORWARD
	var dist := 18.0
	if tt != null and pj.live(tt):
		dist = clampf(Vector2(tt.global_position.x - c.global_position.x, tt.global_position.z - c.global_position.z).length() - 1.4, 2.0, 20.0)
	pj.busy(c, 0.45)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "dash", 1.6)
	var m: float = _S()._mult(c)
	if "evade_t" in c:
		c.evade_t = maxf(float(c.evade_t), 0.36)
	var start: Vector3 = c.global_position
	var rider = KA.kur(ID, "binek", 1.0, {"omur": 0.6, "sonme": 0.2})
	KA.koy(pj, rider, pj.gp(start - fw * 1.6), fw)
	KA.koy(pj, KA.kur(ID, "cik"), pj.gp(start), fw)
	Sfx.play("water", start, 1.3, 0.8)
	var done: Array = []
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var rider_kutu := [rider]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.32, 0.02, func(i, k):
		var rider_can = VFX.canli(rider_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var p: Vector3 = start + fw * dist * k
		var g: Vector3 = pj.gp(p)
		c_can.global_position = Vector3(p.x, maxf(g.y, c_can.global_position.y - 0.4), p.z)
		if is_instance_valid(rider_can):
			rider_can.global_position = pj.gp(c_can.global_position - fw * 1.6)
		var hits: Array = pj.hit(c_can, c_can.global_position + Vector3.UP * 1.0 + fw * 0.6, 1.6, pj.inf(c_can, ID, 0.4 * m, {"knock": 11.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "dir": fw}), done)
		done.append_array(hits)
		_wet(pj, hits)
		if i % 4 == 0:
			KA.iz(pj, ID, g - fw * 1.5, Vector2(3.2, 4.0), 6.0, fw), func():
		var rider_can = VFX.canli(rider_kutu)
		if is_instance_valid(rider_can):
			var g: Vector3 = rider_can.global_position
			rider_can.queue_free()
			KA.koy(pj, KA.kur(ID, "bit"), g + fw * 1.2, fw)
			SavasSuyu.bas(g, 1.5))


# ================================================================ Shugo Izumi — Koruyucu Pınar
## Çevrende akan su kubbesi (5 sn): içeri giren küçük mermileri (kunai, shuriken, ufak jutsu) yutar. Hasarı AZALTMAZ; yakın dövüş ve
## büyük teknikler (dev top, ışın) geçer. Kubbe seninle yürür.
static func shugo_izumi(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suien_shugo_izumi"
	pj.busy(c, 0.5)
	pj.anim(c, "seal", 1.2)
	var R := 4.6
	var dome = KA.kur(ID, "kubbe", 1.0, {"omur": 5.3, "sonme": 0.35})
	KA.koy(pj, dome, pj.gp(c.global_position), Vector3.FORWARD)
	dome.scale = Vector3(1.0, 0.1, 1.0)
	dome.create_tween().tween_property(dome, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sfx.play("water", c.global_position, 0.9, 0.7)
	_S()._follow(pj, c, dome, Vector3.ZERO, 5.3)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var dome_kutu := [dome]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 0.03, func(_i, _k):
		var dome_can = VFX.canli(dome_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(dome_can) or not pj.live(c_can):
			return
		var cen: Vector3 = dome_can.global_position + Vector3.UP * 0.6
		for pr in c_can.get_tree().get_nodes_in_group("projectiles"):
			if not is_instance_valid(pr) or pr.dead or not pr.blockable or pr.radius >= 1.3:
				continue
			if pr.shooter == null or not is_instance_valid(pr.shooter) or not Combat.hostile(c_can, pr.shooter):
				continue
			var d: Vector3 = pr.global_position - cen
			if d.length() > R + pr.radius:
				continue
			var hit_at: Vector3 = cen + d.normalized() * R
			KA.koy(pj, KA.kur(ID, "yut"), hit_at, d.normalized())
			pr.apply_clash(false, 0.0)   # su yuttu: mermi patlamadan söner
			Sfx.play("water", hit_at, 1.5, 0.4), func():
		var dome_can = VFX.canli(dome_kutu)
		if is_instance_valid(dome_can):
			var tw2 = dome_can.create_tween()
			tw2.tween_property(dome_can, "scale", Vector3(1.15, 0.05, 1.15), 0.35).set_ease(Tween.EASE_IN)
			tw2.tween_callback(dome_can.queue_free)
			SavasSuyu.bas(pj.gp(dome_can.global_position), 2.0))


# ================================================================ Chakra Junkan — Akan Döngü
## Kutsal su chakra yollarında döner: 12 sn chakra hızla dolar, Suien teknikleri %30 güçlenir. Bedenin çevresinde dönen su şeritleri.
static func chakra_junkan(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suien_chakra_junkan"
	pj.busy(c, 0.6)
	pj.anim(c, "power", 1.1)
	var DUR := 12.0
	c.set_meta("suien_junkan_until", Game.now() + DUR)
	var root = KA.kur(ID, "serit", 1.0, {"omur": DUR + 0.3, "sonme": 0.5, "dogus": 0.3})
	KA.koy(pj, root, c.global_position + Vector3.UP * 0.1, Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "cik"), pj.gp(c.global_position), Vector3.FORWARD)
	Combat.popup_text(c.global_position + Vector3.UP * 2.4, LazyFx.g("Lang").t("Chakra Junkan"), _S().JADE_LIGHT)
	Sfx.play("charge", c.global_position, 1.1, 0.6)
	_S()._follow(pj, c, root, Vector3.UP * 0.1, DUR + 0.3)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.03, func(i, _k):
		var root_can = VFX.canli(root_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(root_can) or not pj.live(c_can):
			return
		if i % 8 == 0 and c_can.get("chakra") != null and c_can.get("max_chakra") != null:
			c_can.chakra = minf(c_can.max_chakra, c_can.chakra + c_can.max_chakra * 0.02), func():   # ~2.5%/sn
		var root_can = VFX.canli(root_kutu)
		if is_instance_valid(root_can):
			root_can.queue_free())


# ================================================================ Eiyū no Hana — Kahramanın Çiçeği
## Kahraman Suyu'ndan dev nilüfer: yerden tomurcuk yükselir, açılır ve patlar — alan hasarı + kısa sersemletme.
## Kahraman Suyu içmişken (Eiyū no Mizu) nilüfer daha büyük, patlama daha güçlü (Suien kanonda bu suyla dövüştü).
static func eiyu_no_hana(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suien_eiyu_no_hana"
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 10.0)
	pj.busy(c, 1.3)
	_S()._face(c, at)
	pj.anim(c, "seal", 0.9)
	var m: float = _S()._mult(c)
	var hero: bool = (c is Player and Buffs.has("eiyu_mizu")) or (c.get("buffs") is Dictionary and c.buffs.has("eiyu_mizu"))
	var S := 3.7 if hero else 2.9
	if hero:
		m *= 1.5
		Combat.popup_text(c.global_position + Vector3.UP * 2.5, LazyFx.g("Lang").t("Kahraman Suyu"), _S().JADE_LIGHT)
	KA.koy(pj, KA.kur(ID, "cicek", S / 2.9), at, Vector3.FORWARD)
	Sfx.play("water", at, 0.6, 1.0)
	pj.after(0.95, func():   # patlama
		if not pj.live(c):
			return
		var R := 13.0 if hero else 10.0   # görünüş büyük, isabet alanı ayrı (denge)
		var hits: Array = pj.hit(c, at + Vector3.UP * 1.2, R, pj.inf(c, ID, 1.25 * m, {"knock": 22.0, "launch": 10.0, "kind": "heavy", "element": "suiton", "hitstop": 0.12}))
		_wet(pj, hits, 6.0)
		for e in hits:
			pj.st(e, "stun", 0.6 if _S()._big(e) else 1.2)
		pj.shake(0.45)
		KA.koy(pj, KA.kur(ID, "gayzer", S / 2.9), at, Vector3.FORWARD)
		KA.koy(pj, KA.kur(ID, "dalga", R / 10.0), at, Vector3.FORWARD)
		SavasSuyu.bas(at, 6.0)
		Sfx.play("boom", at, 0.8, 0.8)
		Sfx.play("water", at, 0.7, 1.0))
