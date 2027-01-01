extends RefCounted
## Oyuncu modları (2026-12-31 kullanıcı: "modlar desteği jutsu, kıyafet, animasyon, silah"): kayıt klasörü/mods/{outfits,weapons,jutsu,animations}.
## Yalnız json ve glb okunur; betik çalıştırılmaz. Kıyafet: kiyafet_mod.gd.
static var KOK := "user://mods"
const EN_COK_BAYT := 60 * 1024 * 1024
static var SILAH := {}
static var hatalar := []
static var _okundu := false
static var _sahne := {}
static var _silah_mesh := {}


static func _klasorler(ad: String) -> PackedStringArray:
	var k := KOK.path_join(ad)
	return DirAccess.get_directories_at(k) if DirAccess.dir_exists_absolute(k) else PackedStringArray()


static func _json(p: String) -> Dictionary:
	var j = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else null
	return j if j is Dictionary else {}


static func _sayi(j: Dictionary, k: String, v: float, a: float, b: float) -> float:
	var x = j.get(k, v)
	return clampf(float(x), a, b) if (x is float or x is int) and is_finite(float(x)) else v


static func _yazi(j: Dictionary, k: String, v: String, n := 400) -> String:
	return str(j.get(k, v)).left(n)


static func _ad(k: String) -> String:
	return k.to_lower().validate_filename().replace(" ", "_")


## glb -> hazır sahne (bir kez okunur); olmuyorsa null
static func sahne(p: String) -> PackedScene:
	if _sahne.has(p):
		return _sahne[p]
	_sahne[p] = null
	var f := FileAccess.open(p, FileAccess.READ)
	if f == null or f.get_length() > EN_COK_BAYT:
		hatalar.append("%s: cannot be read or is larger than 60 MB" % p.trim_prefix(KOK + "/"))
		return null
	f.close()
	var g := GLTFDocument.new()
	var st := GLTFState.new()
	var n: Node = null
	if g.append_from_file(ProjectSettings.globalize_path(p), st) == OK:
		n = g.generate_scene(st)
	if n == null:
		hatalar.append("%s: not a valid GLB file" % p.trim_prefix(KOK + "/"))
		return null
	for q in n.find_children("*", "", true, false):
		q.owner = n
	var ps := PackedScene.new()
	ps.pack(n)
	n.free()
	_sahne[p] = ps
	return ps


static func tara(zorla := false) -> void:
	if _okundu and not zorla:
		return
	_okundu = true
	SILAH.clear()
	hatalar.clear()
	_sahne.clear()
	_silah_mesh.clear()
	var G = LazyFx.g("Gear")
	for ad in _klasorler("weapons"):
		if ad.begins_with("_"):
			continue
		var k := KOK.path_join("weapons").path_join(ad)
		var j := _json(k.path_join("weapon.json"))
		var taban := String(str(j.get("base", "")))
		if j.is_empty() or not G.ITEMS.has(taban) or not G.ITEMS[taban].has("weapon"):
			hatalar.append("weapons/%s: weapon.json missing, not valid, or unknown \"base\"" % ad)
			continue
		var it: Dictionary = (G.ITEMS[taban] as Dictionary).duplicate(true)
		it.erase("clan")
		it.merge({"name": _yazi(j, "name", ad, 40), "desc": _yazi(j, "description", ""), "price": int(_sayi(j, "price", 800, 0, 1000000)), "base": taban, "skin": true, "_yol": k}, true)
		it["weapon"]["dmg"] = _sayi(j, "damage", float(it["weapon"].get("dmg", 1.0)), 0.2, 3.0)
		it["weapon"]["reach"] = _sayi(j, "reach", float(it["weapon"].get("reach", 0.4)), 0.0, 3.0)
		SILAH["modw_" + _ad(ad)] = it


# ------------------------------------------------------------------ silah
static func silah(id: String) -> Dictionary:
	tara()
	if SILAH.has(id):
		return SILAH[id]
	var y: Dictionary = LazyFx.g("Gear").ITEMS["tanto"].duplicate(true)
	y.merge({"name": "Kayıp mod silahı", "desc": "Bu silahın mod klasörü bulunamadı; yerine tantō görünür.", "base": "tanto", "price": 0}, true)
	return y


static func silah_raf() -> Array:
	tara()
	return SILAH.keys()


static func silah_mesh(id: String) -> ArrayMesh:
	if _silah_mesh.has(id):
		return _silah_mesh[id]
	_silah_mesh[id] = null
	if SILAH.has(id):
		var ps := sahne(String(SILAH[id]["_yol"]).path_join("model.glb"))
		if ps != null:
			var kok := ps.instantiate() as Node3D
			var out := ArrayMesh.new()
			for mi in kok.find_children("*", "MeshInstance3D", true, false):
				var xf := Transform3D.IDENTITY
				var n: Node = mi
				while n != null and n != kok:
					xf = (n as Node3D).transform * xf
					n = n.get_parent()
				for si in (mi as MeshInstance3D).mesh.get_surface_count():
					var st := SurfaceTool.new()
					st.append_from(mi.mesh, si, xf)
					st.set_material(mi.get_active_material(si))
					st.commit(out)
			kok.free()
			if out.get_surface_count() > 0:
				_silah_mesh[id] = out
	return _silah_mesh[id]


# ------------------------------------------------------------------ jutsu
const SEKIL := ["projectile", "beam", "aoe", "wall", "bind", "field", "melee", "rush", "heal", "buff", "trap", "model"]
const RUTBE := ["E", "D", "C", "B", "A", "S"]
const ELEMENT := ["", "katon", "suiton", "raiton", "fuuton", "doton"]


## Mod jutsularını oyunun jutsu tablosuna ekler (açılışta ve klasör yeniden okununca)
static func jutsu_ekle(tablo: Dictionary) -> int:
	var n := 0
	for ad in _klasorler("jutsu"):
		if ad.begins_with("_"):
			continue
		var k := KOK.path_join("jutsu").path_join(ad)
		var j := _json(k.path_join("jutsu.json"))
		if j.is_empty():
			hatalar.append("jutsu/%s: jutsu.json missing or not valid" % ad)
			continue
		var el := _yazi(j, "element", "", 12).to_lower()
		if el == "futon":
			el = "fuuton"
		var sek := _yazi(j, "shape", "projectile", 12).to_lower()
		var r := maxi(0, RUTBE.find(_yazi(j, "rank", "C", 1).to_upper()))
		var ornek := _yazi(j, "effect_of", "", 80)
		if not el in ELEMENT or not sek in SEKIL or (ornek != "" and not tablo.has(ornek)):
			hatalar.append("jutsu/%s: unknown \"element\", \"shape\" or \"effect_of\"" % ad)
			continue
		if sek == "model" and not FileAccess.file_exists(k.path_join("effect.glb")):
			hatalar.append("jutsu/%s: shape \"model\" needs effect.glb" % ad)
			continue
		var muh := []
		for m in (j.get("seals", []) if j.get("seals", []) is Array else []).slice(0, 12):
			if String(str(m)) in ["Ne", "Ushi", "Tora", "U", "Tatsu", "Mi", "Uma", "Hitsuji", "Saru", "Tori", "Inu", "I"]:
				muh.append(str(m))
		var id := "modj_" + _ad(ad)
		var d := {"id": id, "name": _yazi(j, "name", ad, 48), "name_en": _yazi(j, "name", ad, 48), "desc": _yazi(j, "description", ""), "cost": _sayi(j, "chakra", 12.0 + r * 9.0, 1, 400), "cd": _sayi(j, "cooldown", 5.0 + r * 3.0, 1, 600),
			"element": el, "elements": [el] if el != "" else [], "clan": "", "level": int(_sayi(j, "power", [1, 5, 12, 22, 35, 55][r], 1, 150)), "rank": clampi(r - 1, 0, 3), "learn": "trainer:mod", "seals": muh,
			"canon_rank": RUTBE[r], "category": "ninjutsu", "shape": sek, "tier": r, "dmg_k": _sayi(j, "damage", 1.0, 0.1, 2.5), "requires": {}, "_mod": k}
		if ornek != "":
			d["impl"] = String((tablo[ornek] as Dictionary).get("impl", ornek)) if tablo[ornek] is Dictionary else ornek
		if sek == "model":
			d["_m"] = {"tur": _yazi(j, "motion", "projectile", 12), "hiz": _sayi(j, "speed", 24, 2, 90), "cap": _sayi(j, "radius", 1.5 + r * 0.5, 0.3, 15), "an": _sayi(j, "hit_time", 0.4, 0, 8), "vur": int(_sayi(j, "hits", 1, 1, 20)), "ara": _sayi(j, "hit_interval", 0.2, 0.05, 3), "omur": _sayi(j, "lifetime", 2.5, 0.2, 15), "boy": _sayi(j, "scale", 1, 0.05, 20)}
		tablo[id] = d
		n += 1
	return n


## Kayıtta adı geçen ama klasörü silinmiş mod jutsuları: oyun bozulmasın diye sade bir teknik olarak kalır
static func eksik_doldur(kayit: Dictionary) -> void:
	var yazi := JSON.stringify(kayit)
	if not yazi.contains("modj_"):
		return
	var rx := RegEx.create_from_string("modj_[^\"\\\\]+")
	for m in rx.search_all(yazi):
		var id := m.get_string()
		if not Data.jutsu.has(id):
			Data.jutsu[id] = {"id": id, "name": id.trim_prefix("modj_").capitalize(), "name_en": "", "desc": "Bu jutsunun mod klasörü bulunamadı.", "cost": 15.0, "cd": 8.0, "element": "", "elements": [], "clan": "", "level": 1, "rank": 0,
				"learn": "locked:mod", "seals": [], "canon_rank": "D", "category": "ninjutsu", "shape": "projectile", "tier": 1, "dmg_k": 1.0, "requires": {}}


## shape "model": oyuncunun kendi efekt modeli. projectile = hedefe uçar, değince vurur; target = hedefin yerinde, self = atanın yerinde
static func at(c: Node3D, d: Dictionary, t: Node3D) -> void:
	var o: Dictionary = d.get("_m", {})
	var ps := sahne(String(d.get("_mod", "")).path_join("effect.glb"))
	if ps == null or o.is_empty() or not c.is_inside_tree():
		return
	var J = c.get_node("/root/Jutsu")
	var E = LazyFx.g("JutsuEngine")
	var n := ps.instantiate() as Node3D
	var boy: float = float(o["boy"]) * VFX.epic
	var kok := Node3D.new()
	var cl := {"n": 0}
	var oynat := func():
		for ap in n.find_children("*", "AnimationPlayer", true, false):
			var L: PackedStringArray = (ap as AnimationPlayer).get_animation_list()
			if not L.is_empty():
				ap.play(L[0])
	n.scale = Vector3.ONE * boy
	kok.add_child(n)
	Sfx.play(E._snd(d), c.global_position)
	if String(o["tur"]) == "projectile":
		var dir: Vector3 = J._aim(c, t)
		var pr := Projectile.new()
		pr.shooter = c
		pr.vel = dir * float(o["hiz"])
		pr.radius = float(o["cap"]) * 0.5
		pr.life = float(o["omur"])
		pr.info = E.info(c, d, 1.0)
		if t != null and is_instance_valid(t):
			pr.homing = t
			pr.homing_turn = 1.6
		pr.add_child(kok)
		c.get_tree().current_scene.add_child(pr)
		pr.global_position = J._cast_origin(c, String(d["id"])) + dir * 0.8
		kok.global_basis = Basis.looking_at(-dir, Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT)   # modelin önü +Z (Blender'da -Y)
		oynat.call()
		return
	c.get_tree().current_scene.add_child(kok)
	kok.global_position = J._ground(J._aim_ground(c, t, 10.0, 30.0)) if String(o["tur"]) == "target" else c.global_position
	var y: Vector3 = J._aim(c, t)
	kok.rotation.y = atan2(y.x, y.z)
	oynat.call()
	var tw := kok.create_tween()
	tw.tween_interval(float(o["an"]))
	for i in int(o["vur"]):
		tw.tween_callback(func():
			if is_instance_valid(c):
				Combat.hit_sphere(c, kok.global_position + Vector3.UP, float(o["cap"]), E.info(c, d, 1.0 / float(o["vur"]))))
		tw.tween_interval(float(o["ara"]))
	kok.get_tree().create_timer(maxf(float(o["omur"]), float(o["an"]) + int(o["vur"]) * float(o["ara"]))).timeout.connect(func():
		if is_instance_valid(kok):
			kok.queue_free())


# ------------------------------------------------------------------ animasyon
## animations klasöründeki glb'lerde adı oyunun hareket adıyla aynı olan her klip, o hareketin yerine geçer (yalnız oyuncuda).
## Her kemiğin dinlenmeye göre dönüşü oyunun iskeletine taşınır: Blender'ın kemik eksenleri farklı olsa da duruş aynı kalır.
static func anim_kitabi(sk: Skeleton3D, yol: String, adlar: Dictionary, dongu: Array) -> AnimationLibrary:
	var kit := AnimationLibrary.new()
	var kl := KOK.path_join("animations")
	for f in (DirAccess.get_files_at(kl) if DirAccess.dir_exists_absolute(kl) else PackedStringArray()):
		if f.get_extension().to_lower() != "glb" or f.begins_with("_"):
			continue
		var ps := sahne(kl.path_join(f))
		if ps == null:
			continue
		var n := ps.instantiate()
		var s2: Skeleton3D = null
		for q in n.find_children("*", "Skeleton3D", true, false):
			s2 = q
		var bulundu := false
		for ap in n.find_children("*", "AnimationPlayer", true, false):
			for an in (ap as AnimationPlayer).get_animation_list():
				var key := String(an).get_slice("/", String(an).get_slice_count("/") - 1).to_lower()
				if s2 == null or not adlar.has(key):
					continue
				var A := _cevir((ap as AnimationPlayer).get_animation(an), s2, sk, yol)
				if A != null:
					A.loop_mode = Animation.LOOP_LINEAR if key in dongu else Animation.LOOP_NONE
					if kit.has_animation(key):
						kit.remove_animation(key)
					kit.add_animation(key, A)
					bulundu = true
		if not bulundu:
			hatalar.append("animations/%s: no armature, or no action named like a game move (see moves.txt)" % f)
		n.free()
	return kit


static func _cevir(a: Animation, s2: Skeleton3D, sk: Skeleton3D, yol: String) -> Animation:
	if a.length <= 0.0 or a.length > 60.0:
		return null
	var iz := {}
	for ti in a.get_track_count():
		var bn := String(a.track_get_path(ti).get_concatenated_subnames())
		var b := s2.find_bone(bn)
		if b >= 0:
			iz[Vector2i(b, a.track_get_type(ti))] = ti
	var out := Animation.new()
	out.length = a.length
	var cift := []
	for b in s2.get_bone_count():
		var g := sk.find_bone(s2.get_bone_name(b))
		if g >= 0 and not String(s2.get_bone_name(b)).ends_with("Toes"):
			var tr := out.add_track(Animation.TYPE_ROTATION_3D)
			out.track_set_path(tr, NodePath("%s:%s" % [yol, s2.get_bone_name(b)]))
			cift.append([b, g, tr])
	var hb := s2.find_bone("Hips")
	var hg := sk.find_bone("Hips")
	var ht := -1
	if hb >= 0 and hg >= 0:
		ht = out.add_track(Animation.TYPE_POSITION_3D)
		out.track_set_path(ht, NodePath("%s:Hips" % yol))
	var kare := maxi(1, ceili(a.length * 30.0))
	for k in kare + 1:
		var t := a.length * k / kare
		var G2 := []
		for b in s2.get_bone_count():
			var q := s2.get_bone_rest(b)
			if iz.has(Vector2i(b, Animation.TYPE_ROTATION_3D)):
				q.basis = Basis(a.rotation_track_interpolate(iz[Vector2i(b, Animation.TYPE_ROTATION_3D)], t))
			if iz.has(Vector2i(b, Animation.TYPE_POSITION_3D)):
				q.origin = a.position_track_interpolate(iz[Vector2i(b, Animation.TYPE_POSITION_3D)], t)
			var u := s2.get_bone_parent(b)
			G2.append(G2[u] * q if u >= 0 else q)
		var yeni := {}
		for e in cift:   # oyunun iskeletinde kemik sırası: üst kemik önce
			var d: Basis = (G2[e[0]] as Transform3D).basis.orthonormalized() * s2.get_bone_global_rest(e[0]).basis.orthonormalized().inverse()
			yeni[e[1]] = d * sk.get_bone_global_rest(e[1]).basis.orthonormalized()
		for e in cift:
			var u := sk.get_bone_parent(e[1])
			var ara := Basis.IDENTITY   # animasyonda olmayan ara kemikler dinlenmede
			while u >= 0 and not yeni.has(u):
				ara = sk.get_bone_rest(u).basis.orthonormalized() * ara
				u = sk.get_bone_parent(u)
			var ub: Basis = (yeni[u] if u >= 0 else Basis.IDENTITY) * ara
			out.rotation_track_insert_key(e[2], t, (ub.inverse() * (yeni[e[1]] as Basis)).orthonormalized().get_rotation_quaternion())
		if ht >= 0:
			var fark: Vector3 = (G2[hb] as Transform3D).origin - s2.get_bone_global_rest(hb).origin
			var oran := sk.get_bone_global_rest(hg).origin.y / maxf(0.1, s2.get_bone_global_rest(hb).origin.y)
			var u := sk.get_bone_parent(hg)
			var hp := sk.get_bone_global_rest(hg).origin + fark * oran
			if u >= 0:
				hp = sk.get_bone_global_rest(u).affine_inverse() * hp
			out.position_track_insert_key(ht, t, hp / maxf(0.01, sk.motion_scale))
	return out


# ------------------------------------------------------------------ klasör
const OKU := """CHAKRA WARRIORS MODS

Four folders, four kinds of mods. Only .json and .glb files are read; scripts are never run.
Folders and files starting with _ are ignored. To share a mod, send its folder.
After changing something: Settings > General > Mods. The game rereads everything and lists any problem.

outfits/     your own clothing. See outfits/README.txt

weapons/     my_sword/weapon.json + my_sword/model.glb
   {"name": "My Sword", "description": "...", "base": "katana", "price": 900, "damage": 1.7, "reach": 0.9}
   base: the game weapon whose combos, grip and sheath yours uses: kunai, tanto, wakizashi, katana, nodachi,
   bo, tonfa, sai, kama, nuncaku, yumi ... (full list in _ids/weapons.txt)
   Model: the hand holds it at the origin (0,0,0). In Blender the blade points along -Y. Real size in metres
   (a katana is about 1.0 m). Any material or texture. It is sold in every weapon shop.

jutsu/       my_jutsu/jutsu.json  (and effect.glb if you make your own effect)
   {"name": "Katon: My Jutsu", "description": "...", "element": "katon", "rank": "C", "power": 12,
    "chakra": 25, "cooldown": 9, "damage": 1.0, "seals": ["Tora", "Mi"], "shape": "projectile"}
   element: katon, suiton, raiton, fuuton, doton or "" (none). rank: E D C B A S. power: Power needed to learn it.
   damage: 1.0 is normal for the rank (0.1 to 2.5).
   shape, three ways:
     a) projectile, beam, aoe, wall, bind, field, melee, rush, heal, buff, trap: the game draws it from the element.
     b) add "effect_of": "<jutsu id>" to use an existing jutsu's effect, behaviour and damage (ids in _ids/jutsu.txt).
     c) "shape": "model" plays your own effect.glb, including its first animation. Extra settings:
        "motion": "projectile" (flies, front of the model is -Y in Blender), "target" or "self",
        "speed", "radius", "hit_time", "hits", "hit_interval", "lifetime", "scale"
   Learn it from the trainer in any village. You still need its element, Power and ninja rank.

animations/  any .glb with the game's skeleton (start from outfits/_template/m.glb or f.glb).
   Name each action in Blender like the move it replaces: idle, walk, run, ninja_run, jump, sit ...
   (full list in _ids/moves.txt). It changes only your own character. New animations load when the game starts.
"""


static func hazirla() -> String:
	for k in ["weapons", "jutsu", "animations", "_ids"]:
		DirAccess.make_dir_recursive_absolute(KOK.path_join(k))
	var G = LazyFx.g("Gear")
	var yaz := {"README.txt": OKU, "_ids/weapons.txt": "\n".join(G.ITEMS.keys().filter(func(i): return G.ITEMS[i].has("weapon") and not G.ITEMS[i].has("base"))),
		"_ids/jutsu.txt": "\n".join(Data.jutsu.keys().filter(func(i): return not String(i).begins_with("_") and not String(i).begins_with("modj_")).map(func(i): return "%s  =  %s" % [i, Data.jutsu[i].get("name", "")])),
		"_ids/moves.txt": "\n".join(load("res://scripts/actors/character_model.gd").ANIM.keys())}
	for y in yaz:
		var f := FileAccess.open(KOK.path_join(y), FileAccess.WRITE)
		if f == null:
			return ""
		f.store_string(yaz[y])
		f.close()
	if LazyFx.g("KiyafetMod").hazirla() == "":
		return ""
	tara(true)
	for id in Data.jutsu.keys():
		if String(id).begins_with("modj_") and not DirAccess.dir_exists_absolute(String(Data.jutsu[id].get("_mod", ""))) and not id in Game.profile.get("learned", []):
			Data.jutsu.erase(id)
	jutsu_ekle(Data.jutsu)
	return ProjectSettings.globalize_path(KOK)


static func sayim() -> Array:
	return [LazyFx.g("KiyafetMod").SETS.size(), SILAH.size(), Data.jutsu.keys().filter(func(i): return String(i).begins_with("modj_")).size(), DirAccess.get_files_at(KOK.path_join("animations")).size()]
