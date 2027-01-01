extends RefCounted
## KUCHIYOSE — Gyaku (ters çağrı), Zōfuku (çoğalan çağrı), Kirikiri Mai, Doton: Tsuiga ve Hatake ninkenleri.
## Efektler assets/fx/kuchiyose/<teknik>, hayvanlar assets/chars/kuchiyose. Girişler KuchiFX üstünden.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const BL = preload("res://scripts/actors/summon_bl.gd")
const FPS := 30.0


# ================================================================== GYAKU KUCHIYOSE
## Yerde açılan mürekkep şeritleri gövdeye sarılıp içe çöker, kişi sisle birlikte yok olur; diyarda aynı şeritler ters sırayla çözülür
static func gyaku(pj, c: Node3D, _t: Node3D) -> void:
	if not c is Player:
		return
	var id: String = Contracts.active()
	if id == "" or Contracts.DEFS[id]["realm"] == "":
		Hud.msg("Ters çağırma için gizli diyarı olan bir sözleşme gerekli (kurbağa, yılan, sümüklüböcek).", Color(1, 0.7, 0.5))
		return
	if ContractRealms.realm_pos(id) == Vector3.ZERO:
		return
	pj.busy(c, 0.9)
	var p: Vector3 = pj.gp(c.global_position)
	K.sahne(pj, "serit", "serit", p, c.face_dir())                    # mühür şeritleri yapanın çevresinde içe sarılıp kapanır
	K.bulut(pj, "gyaku/duman_git", p, c.facing, 1.0, Color(0.97, 0.985, 1.0), Color(0.6, 0.7, 0.8))
	Sfx.play("whoosh", p, 0.6)
	pj.after(17.0 / FPS, func():
		if not pj.live(c):
			return
		var rp: Vector3 = ContractRealms.realm_pos(id)
		if rp == Vector3.ZERO:
			return
		Contracts.p()["realm_return"] = [c.global_position.x, c.global_position.y, c.global_position.z]
		Sfx.play("poof", c.global_position)
		c.respawn(rp + Vector3(0, 0.5, 0))
		Hud.banner(Contracts.DEFS[id]["realm"], "Ters çağırma", Contracts.DEFS[id]["color"])
		var q: Vector3 = rp + Vector3.UP * 0.05   # diyarın zemini henüz kurulmamış olabilir: ölçmeden varış noktasının kendisi
		K.sahne(pj, "serit", "serit", q, c.face_dir())
		K.bulut(pj, "gyaku/duman_gel", q, c.facing, 1.0, Color(0.97, 0.985, 1.0), Color(0.6, 0.7, 0.8), false))


# ================================================================== ZŌFUKU KUCHIYOSE
## Oynanış Contracts.summon ile aynı (kademe, chakra, eski çağrıyı geri gönderme, sayı, ustalık); üstüne tekniğin kendi işi:
## çağrılan hayvan can yitirdikçe büyür ve yanına küçük bir eşi kopar (Cogal)
static func zofuku(pj, c: Node3D, _t: Node3D) -> void:
	var jd: Dictionary = Data.jutsu.get("zofuku_kuchiyose_no_jutsu", {"id": "zofuku_kuchiyose_no_jutsu"})
	var tree := c.get_tree()
	var sec: Array = K.al(K.CAGRI).sec(c, jd, true)
	if sec.is_empty():
		return
	var id: String = sec[0]
	var tier: int = sec[1]
	pj.busy(c, 1.0)
	var sd: Dictionary = Contracts.DEFS[id]["tiers"][tier]
	var h := float(sd["h"])
	var pos: Vector3 = Jutsu._aim_ground(c, null, 3.0 + h * 0.4, 6.0 + h * 0.6) if c is Player else c.global_position + c.face_dir() * (3.0 + h * 0.4)
	pos = pj.gp(pos)
	var a: Vector3 = K.avuc(pj, c)
	K.muhur(pj, a, c.facing, clampf(a.distance_to(pos) + maxf(1.2, h * 0.45), 2.6, 9.0), 0.45, 1.6, Contracts.DEFS[id]["color"])
	Sfx.play("poof", a, 0.7)
	var count := int(sd.get("count", 1))
	var u := clampf(h / 10.0, 0.2, 1.8)
	for i in count:
		K.bulut(pj, "zofuku/duman", _yer(pj, pos, i, count), c.facing + i, u, Color(0.98, 0.95, 0.98), Color(0.62, 0.54, 0.72))
	pj.after(10.0 / FPS, func():
		if not pj.live(c):
			return
		Sfx.play("poof" if h < 3.0 else "boom", pos, clampf(1.6 - h * 0.04, 0.5, 1.6))
		pj.shake(clampf(h * 0.08, 0.1, 1.5))
		for i in count:
			var s := Summon.new()
			s.contract = id
			s.tier = tier
			s.def = sd
			s.owner_f = c
			s.team = c.team
			s.scale_m = 1.0 + clampf(Contracts.mastery(id) / 600.0, 0.0, 0.15)
			tree.current_scene.add_child(s)
			s.global_position = _yer(pj, pos, i, count)
			s.facing = c.facing
			if String(sd.get("role", "")) != "staff":   # asaya dönüşen Enma bölünmez
				var g := Cogal.new()
				g.pj = pj
				g.kalan = 2 if count == 1 else 1   # sürüde her üye bir kez bölünür
				s.add_child(g)
			if i == 0 and not (sd.get("lines", []) as Array).is_empty():
				s.say(sd["lines"].pick_random(), 3.0))


static func _yer(pj, pos: Vector3, i: int, n: int) -> Vector3:
	return pos if n == 1 else pj.gp(pos + Vector3(cos(i * TAU / n), 0.3, sin(i * TAU / n)) * 1.6)


## Her yüzde 22'lik can kaybında: gövde yüzde 12 büyür, yanından yarı boyda bir eşi kopar. Asıl hayvan gidince eşleri de gider.
class Cogal extends Node:
	const ESIK := 0.22
	const BUYUME := 1.12
	var pj
	var s: Summon
	var kalan := 3
	var kayip := 0.0
	var onceki := -1.0
	var esler: Array = []

	func _ready() -> void:
		s = get_parent()

	func _physics_process(_dt: float) -> void:
		if s.dead or s.hp <= 0.0:
			return
		if onceki >= 0.0:
			kayip += maxf(0.0, onceki - s.hp)
		onceki = s.hp
		if kalan > 0 and kayip >= s.max_hp * ESIK and not (s.bl != null and s.bl.under):
			kayip -= s.max_hp * ESIK
			kalan -= 1
			# bölünme bedava değil (2026-12-30 oyuncu: "tek bu teknikle Rinnegan'lıyı yendim"): her eş çağıranın chakrasından doğar
			var c = s.owner_f
			var bedel: float = Contracts.TIER_COST[s.tier] * 0.5
			if c == null or not is_instance_valid(c) or float(c.chakra) < bedel:
				return
			c.chakra -= bedel
			bolun()

	func bolun() -> void:
		var b := Basis(Vector3.UP, s.facing)
		K.bulut(pj, "zofuku/bolun", s.global_position, s.facing, clampf(s.height / 10.0, 0.15, 2.4), Color(0.98, 0.95, 0.98), Color(0.62, 0.54, 0.72))
		Sfx.play("poof", s.global_position, clampf(1.5 - s.height * 0.04, 0.6, 1.5))
		Combat.popup_text(s.global_position + Vector3.UP * (s.height + 1.0), "Bölündü!", Color(0.8, 0.7, 1.0))
		var sd: Dictionary = s.def.duplicate(true)
		sd["h"] = float(sd.get("h", 2.0)) * 0.5
		if sd.has("len"):
			sd["len"] = float(sd["len"]) * 0.5
		sd["hp"] = float(sd.get("hp", 200.0)) * 0.25
		sd["dmg"] = float(sd.get("dmg", 10.0)) * 0.3
		for q in ["count", "mount", "split"]:
			sd.erase(q)
		if String(sd.get("role", "")) == "giant":
			sd["role"] = "fighter"
		var y := Summon.new()
		y.contract = s.contract
		y.tier = s.tier
		y.def = sd
		y.owner_f = s.owner_f
		y.team = s.team
		y.scale_m = s.scale_m
		get_tree().current_scene.add_child(y)
		y.global_position = pj.gp(s.global_position + b.x * (s.radius + y.radius + 1.0) + Vector3.UP)
		y.facing = s.facing
		y.life = minf(y.life, s.life)
		y.cd = 1.2
		y.set_meta("cogal", true)   # eşin darbesi sersemletmez: dört hayvan sırayla vurup hedefi kilitliyordu
		esler.append(y.get_instance_id())
		var son := [1.0]
		create_tween().tween_method(func(q: float):
			gorsel(q / float(son[0]))
			son[0] = q, 1.0, BUYUME, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		govde(BUYUME)

	func gorsel(g: float) -> void:                    # model ve tekniklerin ölçü birimi birlikte
		var r: Node3D = s.parts["root"]
		r.scale *= g
		if s.bl != null:
			s.bl._k *= g
			s.bl._u *= g

	func govde(g: float) -> void:                     # isabet ölçüleri ve katı gövde
		s.height *= g
		s.radius *= g
		for e in s.parts.get("segs", []):
			e[1] *= g
			e[2] *= g
		for x in s.get_children():
			if x is CollisionShape3D and x.shape is CapsuleShape3D:
				x.shape.height *= g
				x.shape.radius *= g
				x.position.y *= g
		for e in s._solids:
			for x in e[1].get_children():
				if x is CollisionShape3D:
					x.scale *= g                      # şekil kaynağı aynı türde ortak: kaynağa dokunulmaz
					x.position *= g

	func _exit_tree() -> void:
		for i in esler:
			_kapat.call_deferred(i)

	static func _kapat(i: int) -> void:
		var y = instance_from_id(i)
		if y != null and is_instance_valid(y) and y.is_inside_tree() and not y.is_queued_for_deletion():
			y.dismiss()


# ================================================================== KIRIKIRI MAI
## Yelpazenin savruluşuna binen orak gelincik 24 m boyunca burgu gibi döner; geçtiği yerde sarmal kesikler, yerde üçer tırmık izi
static func kirikiri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 24.0)
	var d: Vector3 = pj.fwd(c, tt if tt else t)
	var yon := atan2(-d.x, -d.z)
	var m = c.get("model")
	var own: bool = m != null and m.get("weapons") != null and (m.weapons as Array).any(func(w): return String(w["id"]) == "temari_ogi")
	if own:
		preload("res://scripts/combat/keyed_combos.gd")._ogi_stage(c, 3, 1.1)
	else:
		_yelpaze(pj, c)
	var a: Vector3 = pj.gp(c.global_position + d * 0.3)
	K.muhur(pj, a, yon, 2.2)
	var n := Gelincik.new()
	n.pj = pj
	n.c = c
	n.d = d
	n.yon = yon
	n.bas = pj.gp(c.global_position + d * 0.8)
	pj.get_tree().current_scene.add_child(n)
	Dangle.gust(n.bas + d * 12.0, d * 28.0, 13.2, 0.7)
	Sfx.play("wind", c.global_position, 0.6)
	pj.shake(0.5)


## Yelpazesi olmayan yapay zekâ da oyundaki yelpazeyi (gear: temari_ogi) kullanır: aynı model, aynı üç aşamalı açılış
static func _yelpaze(pj, c: Node3D) -> void:
	var el: Node3D = pj.bone_attach(c, "RightHand")
	if el == null:
		return
	var n := MeshInstance3D.new()
	n.mesh = CharacterModel.weapon_mesh("temari_ogi_1")
	el.add_child(n)
	n.rotation_degrees = Vector3(-90, 0, 0)
	Sfx.play("whoosh", c.global_position, 1.3, 0.4)
	var tw := n.create_tween()
	for k in [2, 3]:
		tw.tween_interval(0.08)
		tw.tween_callback(func(): n.mesh = CharacterModel.weapon_mesh("temari_ogi_%d" % k))
	tw.tween_interval(1.0)
	tw.tween_callback(func(): n.mesh = CharacterModel.weapon_mesh("temari_ogi"))
	tw.tween_interval(0.15)
	tw.tween_callback(el.queue_free)


class Gelincik extends Node3D:
	const YOL := 24.0
	var pj
	var c: Node3D
	var d: Vector3
	var yon := 0.0
	var bas: Vector3
	var t := 0.0
	var vur := 0.0
	var degen: Array = []
	var bitti := false

	func _ready() -> void:
		global_position = bas + Vector3.UP * 1.0
		rotation.y = yon
		var out := {"root": Node3D.new()}
		BL.build(out, "weasel_trio", 0.8)
		add_child(out["root"])
		out["root"].position.y = -0.4
		var ap: AnimationPlayer = out["bl_ap"]
		ap.play("sk_kirikiri")                         # 16-40. kareler burgu dönüşü
		ap.seek(13.0 / FPS, true)
		var f: Node3D = (K.al(K.CHARS + "kamatari/fx_kirikiri.glb") as PackedScene).instantiate()
		add_child(f)
		f.position.y = -0.4
		var fa: AnimationPlayer = K.ap_of(f)
		fa.play(fa.get_animation_list()[0])
		fa.seek(13.0 / FPS, true)
		fa.animation_finished.connect(func(_a): f.queue_free())
		# rüzgâr yolu başlangıç ile bitişin zeminine göre yatar
		var son: Vector3 = pj.gp(bas + d * YOL + Vector3.UP * 2.0)
		var e := atan2(clampf(son.y - bas.y, -14.0, 14.0), YOL)
		var ks = K.sahne(pj, "kirikiri", "kesik", bas, d, 1.0)   # 26 m, yerden yarım metre yukarıda; iz / kaya bırakmaz
		ks.rotate_object_local(Vector3.RIGHT, e)

	func _physics_process(dt: float) -> void:
		if Game.paused or bitti:
			return
		t += dt
		var x := YOL * pow(clampf((t * FPS - 1.0) / 20.0, 0.0, 1.0), 1.0 / 0.9)
		var p: Vector3 = pj.gp(bas + d * x + Vector3.UP * 1.5)
		global_position = Vector3(p.x, lerpf(global_position.y, p.y + 1.0, minf(1.0, dt * 14.0)), p.z)
		if t >= vur and pj.live(c):                     # yol boyunca; her hedefe bir kez
			vur = t + 0.05
			degen.append_array(pj.hit(c, global_position, 2.4 + 1.6 * x / YOL, pj.inf(c, "kuchiyose_kirikiri_mai", 1.6,
				{"knock": 20.0, "launch": 5.0, "kind": "heavy", "element": "fuuton", "bleed": 4.0, "dir": d, "hitstop": 0.05}), degen))
		if x >= YOL:
			bitti = true
			Sfx.play("wind", p, 1.4, 0.6)
			get_tree().create_timer(7.0 / FPS).timeout.connect(queue_free)


# ================================================================== NINKEN
## Kuchiyose: Doton: Tsuiga: parşömen yere, beş toprak kabartısı hedefe koşar; Pakkun ve sürü hedefin altından ısırarak fırlar,
## dişlerini bırakmaz. Hedefsizken kabartılar 10 m ileride biter, sürü boşa fırlar.
static func tsuiga(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	_parsomen(pj, c, "kisa", 1.0 / FPS, 13.0 / FPS)
	var f: Vector3 = c.face_dir()
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	# kabartı parşömenin ucundan başlar (dibindeki hedefte aradaki yerden): kâğıdı örtmez
	var uzak := Vector2(at.x - c.global_position.x, at.z - c.global_position.z).length()
	var p: Vector3 = pj.gp(c.global_position + f * minf(1.7, uzak * 0.6))
	pj.after(6.0 / FPS, func(): K.muhur(pj, pj.gp(c.global_position + f * 1.2), c.facing, 2.4))   # mürekkep kâğıttan taşıp toprağa yürür
	var v := at - p
	var L := maxf(1.0, Vector2(v.x, v.z).length() - (K.kenar(tt) if tt else 0.0))
	var b := Basis(Vector3.UP, atan2(-v.x, -v.z)) * Basis(Vector3.RIGHT, atan2(v.y, L))
	pj.after(8.0 / FPS, func():
		K.sahne(pj, "kabarti", "toz", p, Vector3(v.x, 0.0, v.z), 1.0, true, {"boy": Vector3(1.0, 1.0, L / 11.0)})   # zeminin renginde kabarma
		K.topak(pj, "kabarti", 6, p + Vector3(v.x, 0.0, v.z).normalized() * L * 0.5, Vector3(v.x, 0.0, v.z), Vector2(0.5, 1.5), Vector2(2.0, 4.0), 0.8, PI)
		K.yer_izi(pj, "kabarti", p + Vector3(v.x, 0.0, v.z).normalized() * L * 0.5, Vector2(4.0, L + 1.0), 7.0, Vector3(v.x, 0.0, v.z))
		Sfx.play("earth", p, 1.1))
	var n := Suru.new()
	n.pj = pj
	n.c = c
	n.at = at
	n.hedef = tt.get_instance_id() if tt else 0
	n.jid = "kuchiyose_doton_tsuiga_no_jutsu"
	n.yeralti = true
	n.kim = ["dog_small", "dog_pack", "dog_pack", "dog_pack", "dog_pack", "dog_pack"]
	pj.get_tree().current_scene.add_child(n)


## Hatake ninkenleri: parşömenin sisinden sekiz köpek fırlar, yerden koşup hedefi her yandan ısırarak tutar (sonuncusu iri Bull)
static func ninken(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	if tt == null:
		if c is Player:
			Hud.msg("Ninken sürüsü: önce bir hedef seç", Color(0.9, 0.8, 0.6))
		return
	pj.busy(c, 0.8)
	var p: Vector3 = _parsomen(pj, c, "uzun", 3.0 / FPS, 17.0 / FPS)
	var yon: float = c.facing
	var fp: Vector3 = c.face_dir()
	pj.after(8.0 / FPS, func():
		K.yer_izi(pj, "pati_sis", p + fp * 1.6, Vector2(4.4, 6.0), 6.0, fp))   # her köpek kendi mürekkep işaretinden
	if tt.has_meta("hidden") or tt.has_meta("invisible"):   # köpekler kokuyu alır: gizlenen hedef açığa çıkar
		tt.remove_meta("hidden")
	var n := Suru.new()
	n.pj = pj
	n.c = c
	n.at = pj.gp(tt.global_position)
	n.cikis = p
	n.yonu = c.face_dir()
	n.hedef = tt.get_instance_id()
	n.jid = "hatake_ninken"
	n.tumsek = true               # parşömenden toprağa dalıp tümsek hâlinde yaklaşır, hedefin çevresinde burunları önce çıkar
	n.kim = ["dog_small", "dog_pack", "dog_pack", "dog_pack", "dog_pack", "dog_pack", "dog_pack", "dog_giant"]
	pj.get_tree().current_scene.add_child(n)


## Parşömen (Blender: gerçek sarmal rulo): yakın mil çağıranın avucunu izler, kâğıt boyunca ölçülen zemine oturur, mürekkep
## elden uca koyulaşır, iş bitince ele geri sarılır. Kök çağıranın ayağının dibi (hareket klibiyle aynı uzay).
static func _parsomen(pj, c: Node3D, ad: String, y0: float, y1: float) -> Vector3:
	var p: Vector3 = pj.gp(c.global_position)
	var f: Vector3 = c.face_dir()
	var yan := f.cross(Vector3.UP)
	var boy := 4.0 if ad == "uzun" else 1.8
	var yer := PackedVector2Array()
	for i in 12:
		var q := p + f * (boy * i / 11.0) + Vector3.UP * 0.6
		yer.append(Vector2(clampf(pj.gp(q - yan * 0.3).y - p.y, -2.0, 2.0), clampf(pj.gp(q + yan * 0.3).y - p.y, -2.0, 2.0)))
	var n: Node3D = K.oynat(pj, "parsomen/" + ad, p, atan2(-f.x, -f.z))
	var kagit: ShaderMaterial
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m = mi.mesh.surface_get_material(i)
			var sm := ShaderMaterial.new()
			sm.shader = K.al(K.PARS)
			sm.set_shader_parameter("tex", m.albedo_texture)
			sm.set_shader_parameter("boy", boy)
			sm.set_shader_parameter("yer", yer)
			if i == 0:                                     # yüzey sırası: kâğıt, kumaş, mil
				sm.set_shader_parameter("yazili", true)
				sm.set_shader_parameter("yazi", K.al("parsomen/%s_yazi.png" % ad))
				kagit = sm
			mi.set_surface_override_material(i, sm)
	var tw := n.create_tween()
	tw.tween_interval(y0)
	tw.tween_method(func(q: float): kagit.set_shader_parameter("yaz", q), 0.0, 1.15, y1 - y0)
	Sfx.play("whoosh", p, 1.4, 0.5)
	if OS.has_environment("KOLC"):   # gecici olcum
		for s in [0.2, 0.4, 0.6]:
			pj.after(s, func():
				var sk = n.find_children("*", "Skeleton3D", true, false)
				var el: Vector3 = pj.hand_pos(c, true) - p
				var el2: Vector3 = pj.hand_pos(c, false) - p
				print("KUCHI EL t=%.1f sag ileri=%.2f yan=%.2f y=%.2f | sol ileri=%.2f yan=%.2f y=%.2f | boy=%s" % [s, el.dot(f), el.dot(yan), el.y, el2.dot(f), el2.dot(yan), el2.y, str(c.get("height"))])
				for k in sk:
					for b in k.get_bone_count():
						var q: Vector3 = k.global_transform * k.get_bone_global_pose(b).origin - p
						if b < 4: print("KUCHI MIL ", k.get_bone_name(b), " ileri=%.2f yan=%.2f y=%.2f" % [q.dot(f), q.dot(yan), q.y]))
	return p


class Suru extends Node:
	const TUT := 3.0
	const CIK := 0.3               # ilk köpeğin kâğıttan çıktığı an
	const BOY := {"dog_small": 0.5, "dog_pack": 0.9, "dog_giant": 1.7}
	const AGIZ := {"dog_small": 0.46, "dog_pack": 0.95, "dog_giant": 7.2}        # gövde ortasından ağza (modelin kendi boyunda)
	const KLASOR := {"dog_small": "pakkun", "dog_pack": "ninken_shiba", "dog_giant": "bull"}
	var pj
	var c: Node3D
	var at: Vector3
	var cikis: Vector3
	var yonu := Vector3.FORWARD  # parşömenin uzandığı yön
	var hedef := 0
	var jid := ""
	var yeralti := false
	var tumsek := false          # yeraltı gelişi: her köpek için kendi toprak sırtı
	var kim: Array = []
	var kopek: Array = []      # [kök, oynatıcı, ağız uzaklığı, ölçek, gecikme, durum, kalkış yeri]
	var t := 0.0
	var tut_t := -1.0
	var tik := 0
	var gitti := false
	var ilk := 0.0             # ilk ısırığın anı
	var kenar := 0.2           # hedefin gövde yarıçapı

	func _ready() -> void:
		ilk = 0.75 if yeralti else 0.5 + clampf(cikis.distance_to(at) / 16.0, 0.25, 1.6)

	func tgt() -> Node3D:
		var e = instance_from_id(hedef) if hedef != 0 else null
		return e if pj.live(e) else null

	## Köpeğin duracağı yer: ağzı gövde kenarına değer (dev gövdede de)
	func yer(i: int, r: float) -> Vector3:
		var a := i * TAU / kim.size() + 0.4
		return pj.gp(at + Vector3(sin(a), 0, cos(a)) * (float(kopek[i][2]) + r * 0.9) + Vector3.UP * 0.5)

	func kur(i: int) -> void:
		var oran: float = BOY[kim[i]] / float(BL.GLB[kim[i]]["h"])
		var y: Array = K.yaratik(pj, kim[i], BOY[kim[i]], at, 0.0)
		kopek.append([y[0], y[1], AGIZ[kim[i]] * oran, oran, i * 0.035, 0, Vector3.ZERO])
		y[0].visible = false

	func _physics_process(dt: float) -> void:
		if Game.paused:
			return
		t += dt
		for _j in 2:                                   # kare başına iki köpek kurulur (tek karede sekiz model takılma yapar)
			if kopek.size() < kim.size():
				kur(kopek.size())
		var e := tgt()
		if e != null and not gitti:
			var g: Vector3 = pj.gp(e.global_position)
			if g.distance_to(at) < (4.0 if tut_t >= 0.0 else (6.0 if yeralti else INF)):
				at = g                                  # kokuyu izler / tutarken birlikte sürüklenir; uzağa kaçanı kaçırır
			elif tut_t >= 0.0:
				hedef = 0
			kenar = K.kenar(e)
		var r := kenar
		for i in kopek.size():
			surdur(i, r)
		if tut_t < 0.0 and t >= ilk + 0.05:
			tut_t = t
			isir(e)
		if tut_t < 0.0 or gitti:
			return
		if e != null and hedef != 0 and tik < 7 and t >= tut_t + 0.4 * (tik + 1):
			tik += 1
			if not yeralti:
				e.take_hit(pj.inf(c, jid, 0.15, {"knock": 0.0, "launch": 0.0, "kind": "crush", "attacker": c}))
			Sfx.play("bite", at, 1.3, 0.4)
		if t >= tut_t + (TUT if e != null and hedef != 0 else 0.5) or not pj.live(c):
			git(r)

	func surdur(i: int, r: float) -> void:
		var v: Array = kopek[i]
		var n: Node3D = v[0]
		var ap: AnimationPlayer = v[1]
		var q := yer(i, r)
		var bak := at - q
		var yuz := atan2(-bak.x, -bak.z)
		if int(v[5]) == 0:
			if tumsek and v[6] == Vector3.ZERO and t >= CIK - 0.1:
				v[6] = pj.gp(cikis + yonu * (1.12 + 0.319 * i) + Vector3.UP * 0.5)
				sirt(i, v[6])
			if (yeralti or tumsek) and t >= ilk - 6.0 / FPS + float(v[4]):            # klipte 36: yüzeye çıkar, 40: ısırık
				v[5] = 2
				ap.play("sk_toprak" if kim[i] == "dog_small" else "sk_tsuiga")
				ap.seek(35.0 / FPS, true)
				n.visible = true
				efekt(i, "toprak" if kim[i] == "dog_small" else "tsuiga", q, yuz)
			elif not yeralti and not tumsek and t >= CIK + float(v[4]):
				v[5] = 1
				v[6] = pj.gp(cikis + yonu * (1.12 + 0.319 * i) + Vector3.UP * 0.5)   # kâğıttaki i. durak
				n.visible = true
				n.global_position = v[6]
				n.rotation.y = yuz
				ap.play("run")
				ap.speed_scale = 2.6
		elif int(v[5]) == 1:                               # yerden koşu: yay çizip kendi yanına gelir
			var bas: Vector3 = v[6]
			var k := clampf((t - CIK - float(v[4])) / maxf(0.12, ilk - 0.4 - CIK - float(v[4])), 0.0, 1.0)
			var yan := (q - bas).cross(Vector3.UP).normalized() * sin(k * PI) * (1.4 if i % 2 else -1.4)
			var o: Vector3 = pj.gp(bas.lerp(q, k) + yan + Vector3.UP * 0.5)
			var g := o - n.global_position
			if Vector2(g.x, g.z).length() > 0.01:
				n.rotation.y = lerp_angle(n.rotation.y, atan2(-g.x, -g.z), 0.35)
			n.global_position = o
			if k >= 1.0:
				v[5] = 2
				ap.speed_scale = 1.0
				ap.play("sk_isir", 0.08)                   # 13. kare: ısırık
				efekt(i, "isir", q, yuz)
		if int(v[5]) == 2:
			n.global_position = q
			n.rotation.y = yuz
			var b := 74.0 if yeralti or tumsek else 38.0             # dişleri kenetli döngü
			if not gitti and ap.current_animation_position >= b / FPS:
				ap.seek((54.0 if yeralti or tumsek else 22.0) / FPS, true)

	## Köpeğin üstünde kabaran toprak: baş ilerler, arkası yavaşça çöker; hedefin çevresinde kendi durağında biter
	func sirt(i: int, bas: Vector3) -> void:
		var J3 = load("res://scripts/combat/fx/jugo_v3.gd")
		var P: Dictionary = load("res://scripts/combat/fx/lib/doton_lib.gd").pal(bas)
		var pal := [(P["deep"] as Color).darkened(0.25), P["body"], (P["body"] as Color).lightened(0.28)]
		var var_ := maxf(0.15, ilk - 6.0 / FPS + i * 0.035 - t)
		var kal: float = {"dog_small": 0.13, "dog_pack": 0.21, "dog_giant": 0.36}[kim[i]]
		var ben: WeakRef = weakref(self)
		var yan := 1.7 if i % 2 else -1.7
		J3.hortum(pj, var_ + 1.1, func(el: float) -> Array:
			var s = ben.get_ref()
			if s == null:
				return []
			var q: Vector3 = s.yer(i, s.kenar) if i < s.kopek.size() else at
			var k := clampf(el / var_, 0.0, 1.0)
			k = k * k * (3.0 - 2.0 * k)
			var kuy := maxf(clampf((el - 0.32) / var_, 0.0, 1.0), smoothstep(var_ + 0.3, var_ + 1.05, el))
			if k - kuy < 0.004:
				return []
			var dik := (q - bas).cross(Vector3.UP).normalized()
			var o := []
			for n in 17:
				var w := lerpf(kuy, k, n / 16.0)
				var p: Vector3 = bas.lerp(q, w) + dik * (sin(w * PI) * yan + 0.10 * sin(w * 23.0 + i))
				o.append(pj.gp(p + Vector3.UP * 0.6) - Vector3.UP * kal * 0.35)
			return o, func(s2: float): return kal * sin(clampf(0.06 + s2 * 0.90, 0.0, 1.0) * PI * 0.62), func(_e: float, s2: float): return 0.34 * sin(s2 * 41.0 + i * 2.0) + 0.12 * sin(s2 * 97.0), func(el: float): return 1.0 - smoothstep(var_ + 0.7, var_ + 1.1, el), pal)
		Sfx.play("earth", bas, 1.4, 0.35)

	## Hayvanın kendi efekt klibi, köpeğin boyuna göre
	func efekt(i: int, f: String, q: Vector3, yon: float) -> void:
		var n: Node3D = (K.al(K.CHARS + KLASOR[kim[i]] + "/fx_" + f + ".glb") as PackedScene).instantiate()
		get_tree().current_scene.add_child(n)
		n.global_transform = Transform3D(Basis(Vector3.UP, yon).scaled(Vector3.ONE * float(kopek[i][3])), q + Vector3.UP * 0.05)
		K.zemin(n)
		var ap: AnimationPlayer = K.ap_of(n)
		ap.play(ap.get_animation_list()[0])
		ap.animation_finished.connect(func(_a): n.queue_free())

	func isir(e: Node3D) -> void:
		if e == null or not pj.live(c):
			return
		if e.global_position.distance_to(at) > 2.5 + K.kenar(e):   # son anda kaçtı (ışınlandı / havalandı): boşa ısırdılar
			hedef = 0
			return
		pj.st(e, "bind", TUT)
		Sfx.play("bite", e.global_position, 1.0)
		if yeralti:
			e.take_hit(pj.inf(c, jid, 1.0, {"knock": 0.0, "kind": "heavy", "bleed": 3.0, "element": "doton", "attacker": c}))
		else:
			Combat.popup_text(e.global_position + Vector3.UP * (K.boy(e) + 0.6), "Ninkenler yakaladı!", Color(0.9, 0.8, 0.6))

	func git(r: float) -> void:
		gitti = true
		if yeralti or tumsek:                              # klibin sonu: toprağa geri dalar
			for v in kopek:
				(v[1] as AnimationPlayer).seek(76.0 / FPS, true)
			K.kati(K.oynat_t(pj, "tsuiga/kus", Transform3D(K.egim(pj, at, 0.0, 1.5).scaled(Vector3.ONE * clampf((r + 1.2) / 1.6, 0.9, 5.0)), at)))
			Sfx.play("earth", at, 1.2, 0.7)
		else:
			K.bulut(pj, "tsuiga/belir", at, 1.0, clampf((r + 1.6) / 1.9, 0.85, 4.5), Color(0.93, 0.87, 0.76), Color(0.58, 0.5, 0.42))
			Sfx.play("poof", at, 0.9)
		get_tree().create_timer((16.0 if yeralti or tumsek else 6.0) / FPS).timeout.connect(queue_free)

	func _exit_tree() -> void:
		for v in kopek:
			if is_instance_valid(v[0]):
				v[0].queue_free()
