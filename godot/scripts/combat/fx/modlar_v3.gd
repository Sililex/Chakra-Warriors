extends RefCounted
## Eski modların Blender'dan geçmiş hâli: mekanik ve sayılar aynı, görünüş ModGorunum'da. Oyuncu ve yapay zekâ aynı işi görür.


## Ortak kurulum: güç, süre izleme, kapanış. Döner: patlama anı (sn)
static func _mod(pj, c: Node3D, buff: String, tr: String, komb: String, mods: Dictionary, dt: float, tick: Callable, son := Callable(), sure := 0.0, rk: Array = []) -> float:
	var MD = LazyFx.g("Modes")
	var G = LazyFx.g("ModGorunum")
	var D: float = sure if sure > 0.0 else MD.mode_s(buff)
	var an: float = G.kur(pj, c, tr, komb, rk, buff)
	var no: int = G.bul(c).get_instance_id()
	pj.busy(c, an + 0.25)
	if c is Player:
		Buffs.add(buff, D, mods)
	elif c.has_method("add_buff"):
		var nm := mods.duplicate()
		nm.erase("_name")
		nm.erase("_desc")
		c.add_buff(buff, D, nm)
	MD.watch(c, buff, D, dt, tick, func():
		G.bitir(c if is_instance_valid(c) else null, no)
		if son.is_valid():
			son.call())
	return an


## Gelen mermiyi siler: çevrede dönen toplardan biri önüne geçer
static func _sil(pj, c: Node3D, r: float) -> void:
	for p in pj.get_tree().get_nodes_in_group("projectiles"):
		if p.get("shooter") != c and p.global_position.distance_to(c.global_position + Vector3.UP) < r:
			LazyFx.g("SenjutsuFXA")._orb_swallow(pj, p.global_position)
			p.queue_free()


static func _uc(c: Node3D) -> void:
	if not c is Player:
		c.set_meta("fly_h", 3.0)


static func _in(c, oteki: String) -> void:
	if not is_instance_valid(c):
		return
	if not c is Player:
		c.remove_meta("fly_h")
	elif c.flight_source() == "rikudo" and not Buffs.has(oteki):
		c.stop_flight()


static func tenseigan(pj, c: Node3D) -> void:
	_mod(pj, c, "tenseigan_modo", "ten", "ten", {"melee": 1.3, "speed": 1.15, "armor": 0.75, "jutsu": 1.1, "_name": "Tenseigan Chakra Modu", "_desc": "turkuaz örtü, toplar mermileri siler"}, 0.1, func(_i):
		if pj.live(c):
			_sil(pj, c, 2.5))
	Sfx.play("chakra", c.global_position, 0.7)


static func rikudo_sennin(pj, c: Node3D) -> void:
	var S = LazyFx.g("SenjutsuFXA")
	var MD = LazyFx.g("Modes")
	S._shape_nunoboko(c)
	S._sage_face(pj, c, 1, MD.mode_s("rikudo_sennin"), true, "rikudo_sennin")
	_uc(c)
	_mod(pj, c, "rikudo_sennin", "rik", "rik", {"melee": 1.7, "speed": 1.4, "jutsu": 1.4, "armor": 0.75, "_name": "Altı Yol Bilge Modu", "_desc": "uçuş (havada Space), arayış topları yakına gelen jutsuyu siler ve düşmana atılır, düşmanlık algısı"}, 0.15, func(i):
		if not pj.live(c):
			return
		_sil(pj, c, 5.0)
		if int(i) % 7 == 0:   # düşmanlık algısı (kanon)
			for e in pj.enemies_near(c, c.global_position, 80.0):
				pj.st(e, "marked", 1.3)
		if int(i) % 10 == 5:
			var tt = pj.tg(c, null, 24.0)
			var g = LazyFx.g("ModGorunum").bul(c)
			if tt and pj.live(tt) and g != null:
				var from: Vector3 = g.top_yeri()
				var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 34.0, top(0.13), pj.inf(c, "rikudo_sennin_modo", 0.6, {"knock": 6.0, "kind": "heavy"}), tt, false, 1.0, func(pp, _h): S._orb_hit(pj, pp))
				if pr:
					S._orb_trail(pj, pr), func(): _in(c, "rikudo_senjutsu"))
	Sfx.play("chakra", c.global_position, 0.6)


static func top(r: float) -> Node3D:
	var k := Node3D.new()
	var t := MeshInstance3D.new()
	t.mesh = load("res://assets/fx_bl/mod2/top.res")
	var tm := ShaderMaterial.new()
	tm.shader = load("res://shaders/mod_top.gdshader")
	t.material_override = tm
	t.scale = Vector3.ONE * r
	k.add_child(t)
	return k


static func rikudo_senjutsu(pj, c: Node3D) -> void:
	LazyFx.g("SenjutsuFXA")._shape_nunoboko(c)
	_uc(c)
	_mod(pj, c, "rikudo_senjutsu", "rsj", "rik", {"melee": 1.75, "speed": 1.35, "jutsu": 1.45, "armor": 0.8, "_name": "Altı Yol Senjutsu", "_desc": "uçuş (havada Space), arayış topları, düşmanlık algısı"}, 0.3, func(i):
		if not pj.live(c):
			return
		_sil(pj, c, 5.0)
		if int(i) % 4 == 0:
			for e in pj.enemies_near(c, c.global_position, 80.0):
				pj.st(e, "marked", 1.3), func(): _in(c, "rikudo_sennin"))
	pj.shake(0.6)
	Sfx.play("roar", c.global_position, 1.2)


static func yoton(pj, c: Node3D) -> void:
	var L = LazyFx.g("YotonFXA").L
	var an := _mod(pj, c, "yoton_chakura", "yot", "yot", {"melee": 1.35, "armor": 0.75, "_name": "Lav Çakra Modu", "_desc": "lav örtüsü: dokunan yanar, güç artar"}, 0.5, func(i):
		if not pj.live(c):
			return
		if i % 2 == 0:   # adım yerinde soğuyan lav lekesi
			L.lava_pool(pj, c.global_position, 0.45, 2.2, 0.9, 0.05)
		for e in pj.enemies_near(c, c.global_position, 2.8):
			e.take_hit(pj.inf(c, "yoton_chakura_modo", 0.25, {"knock": 0.0, "kind": "light", "element": "yoton", "burn": 2.0})))
	pj.after(an, func():
		if pj.live(c):
			L.cracks(pj, L.floor_at(c.global_position), 4.5, 4.0, 1.1, 0.5, 2.6)
			pj.shake(0.6))
	Sfx.play("fire", c.global_position, 0.7)


static func raiton_zirh(pj, c: Node3D, t: Node3D) -> void:
	Jutsu.j_raiton_armor(c, t)   # güç, refleks kaçış, süre
	izle(pj, c, "raiton_armor", "rai", "rai", LazyFx.g("Modes").mode_s("raiton_armor"))


## Gücü başka yerde verilen mod: yalnız görünüşü kur, güç bitince kapat. Döner: patlama anı (sn)
static func izle(pj, c: Node3D, buff: String, tr: String, komb: String, sure: float, rk: Array = []) -> float:
	var G = LazyFx.g("ModGorunum")
	var an: float = G.kur(pj, c, tr, komb, rk, buff)
	pj.busy(c, an + 0.2)
	var no: int = G.bul(c).get_instance_id()
	LazyFx.g("Modes").watch(c, buff, sure, 0.3, Callable(), func(): G.bitir(c if is_instance_valid(c) else null, no))
	return an


static func iwa(pj, c: Node3D) -> void:
	var an := _mod(pj, c, "iwa_no_yoroi", "iwa", "iwa", {"armor": 0.62, "speed": 0.75}, 0.5, Callable(), Callable(), 12.0)
	pj.after(an, func():
		if pj.live(c):
			GroundFX.add(pj.gp(c.global_position), "cracked", 1.5, 4.0)
			pj.shake(0.5))
	Sfx.play("earth", c.global_position, 0.9)


static func sanmai(pj, c: Node3D) -> void:
	_mod(pj, c, "sanmai_no_shinka", "san", "san", {"melee": 1.2, "katon": 1.3}, 0.5, Callable(), Callable(), 12.0)
	Sfx.play("fire", c.global_position, 0.8)


static func sennin(pj, c: Node3D) -> void:
	var S = LazyFx.g("SenjutsuFXA")
	var D: float = LazyFx.g("Modes").mode_s("sennin_modo")
	var tur: int = 1 if c is Player else int({"yılan": 2, "sümüklü": 3}.get(String((c.arch as Dictionary).get("sage_kind", "")), 1))   # öğrencinin öğrendiği bilgelik
	# kanon güç (Naruto - Pain): kurbağa dövüşü (doğa enerjisi yumruğu uzatır: görünmez menzil), ağır güç, algı. NPC de aynı
	var an := _mod(pj, c, "sennin_modo", "sen", "sen", {"melee": 1.6, "speed": 1.2, "reach": 1.5, "armor": 0.7, "_name": "Bilge Modu", "_desc": "doğa enerjisi: güç, hız, kurbağa dövüşü (görünmez menzil), algı"}, 1.0, func(_i):
		if pj.live(c):   # algı: 60 m içindeki düşmanlar işaretlenir
			for e in pj.enemies_near(c, c.global_position, 60.0):
				pj.st(e, "marked", 1.3)
			if tur > 1 and not c is Player:   # yılan / sümüklüböcek bilgesi yenilenir (oyuncudaki gibi saniyede 6 / 12)
				c.hp = minf(c.max_hp, c.hp + (6.0 if tur == 2 else 12.0)))
	pj.after(an, func():
		if pj.live(c):
			S._sage_face(pj, c, tur, D, false, "sennin_modo")
			S._cracks(pj, pj.gp(c.global_position), 2.6, 7, Color(0.1, 0.08, 0.06, 0.88), 6.0))
	Sfx.play("chakra", c.global_position, 0.6)


static func gyojin(pj, c: Node3D) -> void:
	c.set_meta("gyojin", true)   # Combat.hit_sphere: Samehada ısırığı chakra emer (oyuncu + NPC)
	var an := _mod(pj, c, "gyojin", "gyo", "gyo", {"melee": 1.4, "speed": 1.18, "armor": 0.7, "lifesteal": 0.15, "_name": "Samehada Yūgō", "_desc": "köpekbalığı-insan: ısırık can ve chakra çalar, suda çok hızlı"} if c is Player else {"melee": 1.4, "speed": 1.18, "armor": 0.7}, 0.5, func(_i):
		# kanon: suda köpekbalığı hızı (Kisame, Suirō Same Odori içinde)
		if is_instance_valid(c) and (c.get("swimming") == true or Game.terrain_height(c.global_position.x, c.global_position.z) < -0.3):
			if c is Player:
				Buffs.add("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2, "_name": "Köpekbalığı hızı", "_desc": "suda çok hızlı"})
			elif c.has_method("add_buff"):
				c.add_buff("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2}), func():
		if is_instance_valid(c):
			c.remove_meta("gyojin"))
	pj.after(an, func():
		if pj.live(c):
			Sfx.play("roar", c.global_position, 1.2)
			pj.shake(0.5))
	Sfx.play("th_bone", c.global_position, 0.8, 0.7)
	Sfx.play("water", c.global_position, 0.7, 0.5)
