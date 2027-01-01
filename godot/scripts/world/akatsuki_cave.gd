class_name AkatsukiCave
extends RefCounted
## Akatsuki mağarası (kanon: Nehir Ülkesi'ndeki sığınak). Referans: refs/akatsuki (Five-Seal Barrier, Gedo_Mazo_Akatsuki_Rings,
## Magic Lantern Body, Nine Phantom Dragons, Statue_Sealed).
##  DIŞ  — kızıl-kahve kaya kütlesi, ağzı dev yuvarlak kayayla kapalı; kayanın üstünde "禁" etiketi, önünde kızıl torii.
##         Gofū Kekkai: kapıdaki etiketi kaldırmak için çevredeki dört etiket kısa süre içinde sökülmeli (kanon: aynı anda).
##  İÇ   — Interiors odası "akatsuki_cave": dev salon, beline kadar yere gömülü Gedō Mazō (tören pozu: prangalı eller önde,
##         parmaklar yukarı), parmak uçlarında yüzük kanjisi yeşil yanar; üyeler parmak uçlarında fener gölgesi olarak durur.
## Dış kısım oyuncu yaklaşınca kurulur (WorldAkatsuki.tick → sync), uzaklaşınca kalkar. Çarpışma görünen kayaların kendisinden.

const D := 130.0
const STATUE_D := 96.0
const EXT_ROCK := Color(0.52, 0.37, 0.34)
const RED := Color(0.7, 0.1, 0.1)
const TAG_R := 130.0          # dört dış etiketin kapıya uzaklığı
## dört etiketin kapıya göre dünya konumu (x doğu, z güney): kuzeydoğu 500 m, güneybatı 800 m, kuzeybatı 650 m (yayla ormanı), güneydoğu 700 m (karşı ova)
const TAGS := [Vector3(354.0, 0.0, -354.0), Vector3(-566.0, 0.0, 566.0), Vector3(-460.0, 0.0, -460.0), Vector3(495.0, 0.0, 495.0)]
const TAG_WINDOW := 480.0     # dört etiket bu süre (sn) içinde sökülmeli

static var ext: Node3D
static var ext_at := Vector3.ZERO
static var statue: GedoMazo
static var shades: Array = []
static var torn := {}          # sökülen dış etiketler: sıra -> gerçek saat (sn)
static var broken := false     # Gofū Kekkai kırıldı (dış kurulum kalkana dek)
static var copies := {}        # etiket sırası -> o etiketin yarattığı oyuncu kopyası (Enemy)
static var dragons: Node3D


# ------------------------------------------------------------------ dış
static var ext_founded := false
static func sync() -> void:
	# mağara örgütten önce de durur: kurulmamışken ağzı açık ve içi boş (Gedō Mazō çağrılmamış)
	var on = Game.player != null and Game.world != null and not Game.profile.is_empty()
	var at = WorldAkatsuki.cave_pos() if on else Vector3.ZERO
	if at == Vector3.ZERO:
		on = false
	var founded: bool = WorldAkatsuki.exists()
	var dist = Game.player.global_position.distance_to(at) if on else 1e9
	if is_instance_valid(ext) and (not on or dist > 2600.0 or ext_at.distance_to(at) > 1.0 or ext_founded != founded):
		drop()
	if on and not is_instance_valid(ext) and dist < 2400.0 and (_hazir(founded) or dist < 260.0):
		ext_founded = founded
		_exterior(at)


## Dış modeller (duvar oyuğu + kamp) arka planda yüklenir; kurulum ancak hepsi bellekteyken (ışınlanıp dibine gelindiyse beklemez)
static var _dis := {}   # yol -> null (yükleniyor) / kaynak
static func _hazir(founded: bool) -> bool:
	var tamam := true
	for p in [BM_KAPI] + ([AKA_DIR + "akatsuki_camp.glb"] if founded else []):
		if _dis.get(p) != null or not ResourceLoader.exists(p):
			continue
		if not _dis.has(p):
			_dis[p] = null
			ResourceLoader.load_threaded_request(p)
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_LOADED:
			_dis[p] = ResourceLoader.load_threaded_get(p)
		elif ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			tamam = false
	return tamam


static func drop() -> void:
	if is_instance_valid(ext):
		ext.queue_free()
	ext = null
	torn = {}
	broken = false
	for ck in copies.keys():
		if is_instance_valid(copies[ck]):
			copies[ck].queue_free()
	copies = {}
	for it in Interact.items.duplicate():
		if String(it.get("kind", "")) in ["aka_gate", "aka_tag"]:
			Interact.items.erase(it)


## Kapının önü (dünya): torii'nin altı
static func gate_pos() -> Vector3:
	var base: Vector3 = ext_at if ext_at != Vector3.ZERO else WorldAkatsuki.cave_pos()   # dış kurulmadan (uzaktan ışınlanma) da doğru yer
	var p = base + Basis(Vector3.UP, WorldAkatsuki.cave_yaw()) * Vector3(0, 0, 19.0)   # kanyonda kapı nehre bakar
	p.y = Game.ground_height(p.x, p.z)
	return p


static func _tag(b: Builder, c: Vector3, s: float) -> void:
	b.box(c, Vector3(4.4, 5.4, 0.16) * s, Color(0.93, 0.91, 0.84), 0.0, false)
	for k in 2:
		b.box(c + Vector3((k * 2 - 1) * 1.75 * s, 0, -0.06), Vector3(0.22, 4.6, 0.1) * s, RED, 0.0, false)
		b.box(c + Vector3(0, (k * 2 - 1) * 2.25 * s, -0.06), Vector3(3.7, 0.22, 0.1) * s, RED, 0.0, false)
	b.kanji(c + Vector3(0, 0, -0.14), "禁", 3.3 * s, RED, 0.0)


static func _exterior(at: Vector3) -> void:
	ext_at = at
	var b = Builder.new(Game.world, at.x, -at.z, at.y, "AkatsukiMagara")
	b.landscape = false
	ext = b.root
	b.don = WorldAkatsuki.cave_yaw()
	var g = func(x: float, n: float) -> float:
		var q: Vector3 = b.w(Vector3(x, 0.0, n))
		return Game.ground_height(q.x, q.z) - at.y
	var rng = RandomNumberGenerator.new()
	rng.seed = 7707
	# kaya kütlesi: önde alçalan, arkada yükselen iki sıra sarp kaya (ağız n = 0'da, güneye bakar)
	for row in 3:
		for i in 9:
			var x = (-72.0 + i * 18.0) * (1.0 - row * 0.14) + rng.randf_range(-5.0, 5.0)
			if row == 0 and absf(x) < 13.0:
				x = 16.0 * signf(x + 0.01)
			var n = 26.0 + row * 30.0 + rng.randf_range(0.0, 8.0) + absf(x) * 0.1
			var h = (rng.randf_range(46.0, 60.0) + row * 26.0) * (1.0 - absf(x) / 150.0)
			b.crag(Vector3(x, g.call(x, n) - 5.0, n), rng.randf_range(40.0, 54.0), h, EXT_ROCK.darkened(rng.randf() * 0.16 + row * 0.06), i + row * 5, true, rng.randf() * 360.0)
	b.crag(Vector3(0, g.call(0.0, 30.0) + 16.0, 30.0), 56.0, 46.0, EXT_ROCK.darkened(0.08), 3, true, 40.0)   # ağzın üstündeki alın
	# ağız: düzensiz taş kemer + içini dolduran dev yuvarlak kaya
	var g0: float = g.call(0.0, 4.0)
	LazyFx.g("PathLairs").rock_arch(b, 0.0, g0, 5.0, 27.0, 14.5, EXT_ROCK.darkened(0.12))
	if not WorldAkatsuki.exists():
		# kurulmamış: ağız açık, mühür / etiket / torii yok; içi boş ve karanlık
		b.box(Vector3(0, g0 + 9.0, 12.0), Vector3(22.0, 20.0, 1.0), Color(0.03, 0.03, 0.04), 0.0, false)
		b.interact(Vector3(0, g0 + 1.0, 2.0), 6.0, "enter", "[F] Mağaraya gir", {"room": "akatsuki_cave", "out": b.w(Vector3(0, g0 + 0.5, -6.0))})
		b.finish()
		_bl_ext(b, g, false, Vector3.INF)
		return
	b.boulder(Vector3(0, g0 + 9.0, 9.0), Vector3(24.0, 22.0, 13.0), EXT_ROCK.lightened(0.05), 5, true, 0.0)
	_tag(b, Vector3(0, g0 + 9.5, 2.2), 1.0)
	LazyFx.g("PathLairs").shimenawa(b, Vector3(-11.5, g0 + 16.5, 3.0), Vector3(11.5, g0 + 16.5, 3.0), 2.4)
	# kızıl torii
	var gt: float = g.call(0.0, -20.0)
	for s in [-1.0, 1.0]:
		b.cyl(Vector3(s * 7.0, gt + 6.5, -20.0), 1.3, 14.0, RED, true, 12)
		b.box(Vector3(s * 7.0, gt + 0.5, -20.0), Vector3(2.0, 1.0, 2.0), Color(0.2, 0.19, 0.2))
	b.box(Vector3(0, gt + 13.8, -20.0), Vector3(20.0, 1.1, 1.5), RED, 0.0, false)
	b.box(Vector3(0, gt + 14.7, -20.0), Vector3(21.5, 0.6, 2.0), Color(0.16, 0.14, 0.15), 0.0, false)
	b.box(Vector3(0, gt + 10.6, -20.0), Vector3(16.5, 0.8, 0.9), RED, 0.0, false)
	b.box(Vector3(0, gt + 12.2, -20.0), Vector3(1.6, 2.2, 0.5), Color(0.16, 0.14, 0.15), 0.0, false)
	b.interact(Vector3(0, g0 + 1.0, -1.5), 6.0, "aka_gate", "[F] Mühürlü kaya")
	# Gofū Kekkai'nin dört dış etiketi: kanondaki gibi geniş alana dağılır (manga 263: biri girişin 500 m kuzeydoğusunda, biri 800 m
	# güneybatısında; diğer ikisi yaylanın ormanında ve karşı ovada). Her biri bir kayanın üstünde; yer dünyaya göre (kapının dönüşünden bağımsız)
	for k in 4:
		var wo: Vector3 = TAGS[k]
		var lv: Vector3 = Basis(Vector3.UP, -b.don) * wo
		var x = lv.x
		var n = -lv.z
		var gy: float = g.call(x, n)
		b.boulder(Vector3(x, gy + 2.2, n), Vector3(7.0, 6.5, 6.0), EXT_ROCK.darkened(0.1), k + 9, true, k * 50.0)
		_tag(b, Vector3(x, gy + 3.0, n - 3.2), 0.42)
		b.interact(Vector3(x, gy + 0.8, n - 4.6), 8.5, "aka_tag", "[F] Etiketi sök (禁)", {"idx": k})
	# nöbet kampı (2026-12-08 Discord): torii'nin yanında küçük ateş; ava çıkmamış 1-2 üye dışarıda nöbet tutar / ateş başında oturur
	var fire_l := Vector3(18.0, 0.0, -12.0)   # kıyıda, torii'nin yanı (nehir 23 m önde)
	fire_l.y = g.call(fire_l.x, fire_l.z)
	var fb = MB.new()
	fb.dok = true
	LazyFx.g("CampKit").campfire(fb, Transform3D.IDENTITY)
	for k in 3:   # ateş çevresinde kütük oturaklar
		var a = TAU * k / 3.0 + 0.6
		fb.add("cyl", Vector3(cos(a) * 2.6, 0.25, sin(a) * 2.6), Vector3(0.45, 1.4, 0.45), Color(0.42, 0.3, 0.18), Vector3(90, rad_to_deg(-a), 0), 8)
	var fmi = MeshInstance3D.new()
	fmi.mesh = fb.build(LazyFx.g("Props").toon())
	b.root.add_child(fmi)
	var fire_w: Vector3 = b.w(fire_l)
	fmi.global_position = fire_w
	b.finish()
	_bl_ext(b, g, true, fire_w)
	LazyFx.g("CampKit").fire_fx(b.root, fire_w)   # kapı modeli yerleşince eski parçalar siliniyor: ateş önce kurulunca alevleri de gidiyordu
	_guards(b, g, fire_w)


## Dışarıda nöbet: ava çıkmamış takımlardan (lider hariç) en çok iki üye; biri torii'nin altında ayakta, biri ateş başında.
## Gerçek dünya kişileri (WorldPeople): üyeysen dost (selam verir), değilsen yabancıyı izler; saldırırsan karşılık verir.
static func _guards(b: Builder, g: Callable, fire_w: Vector3) -> void:
	var sl: Array = WorldAkatsuki.D()["slots"]
	var asg: Dictionary = WorldAkatsuki.D().get("assign", {})
	var ids: Array = []
	for pair in range(1, 5):
		if asg.has(str(pair)):
			continue   # bu takım avda
		for k in 2:
			var id := String(sl[pair * 2 + k]) if pair * 2 + k < sl.size() else ""
			if WorldAkatsuki._ok(id) and ids.size() < 2:
				ids.append(id)
	var spots := [b.w(Vector3(-9.0, g.call(-9.0, -22.0), -22.0)), fire_w + Vector3(2.2, 0, 1.4)]
	for i in ids.size():
		var a: Dictionary = WorldPeople.arch_of(WorldPeople.get_p(ids[i]))
		a.erase("world_person")   # nöbet yeri burası (dünyadaki konumuna taşınmasın)
		a["respawn"] = false
		var e := Enemy.new()
		e.setup(a)
		ext.add_child(e)
		var q: Vector3 = spots[i]
		q.y = Game.ground_height(q.x, q.z)
		e.global_position = q
		e.home = q
		e.wander_to = q
		e.team = "player" if WorldAkatsuki.player_in() else "neutral"   # üyeysen yanında dövüşür (sana saldıranı görünce), değilsen tarafsız
		e.set_meta("akatsuki", String(WorldPeople.get_p(ids[i]).get("name", "")))
		e.set_meta("aka_guard", true)
		e.set_meta("post", true)   # gezinmez: nöbet yerinde durur
		e.rotation.y = atan2(0.0, -1.0) if i == 0 else atan2((fire_w - q).x, (fire_w - q).z)


## Dış etiketlerden biri sökülmek istendi. Kanon (Gofū Kekkai): etikete dokunanın karşısına bariyerin yarattığı KENDİ KOPYASI
## çıkar: o anki canı, chakrası, gücü ve teknikleriyle. Kopya yenilince etiket sökülmüş sayılır; dördü TAG_WINDOW içinde
## sökülürse kapıdaki mühür düşer (üyeler için gerek yok). Kopyadan uzaklaşılırsa kopya dağılır, etiket yerinde kalır.
static func tear(it: Dictionary) -> void:
	var k = int(it.get("idx", 0))
	if broken:
		Hud.msg("Bariyer zaten düştü; kaya kapı açık.", Color(0.9, 0.8, 0.6))
		return
	_expire()
	if torn.has(k):
		Hud.msg("Bu etiket zaten söküldü (%d/4)." % torn.size(), Color(0.9, 0.8, 0.6))
		return
	if is_instance_valid(copies.get(k)):
		Hud.msg("Önce etiketten çıkan kopyanı yen.", Color(1, 0.7, 0.5))
		return
	Sfx.play("seal", Game.player.global_position, 0.7)
	_mark_gate()   # ölüp uzakta doğarsan ok mühürlü kayayı gösterir (2026-11-30 kullanıcı: "öldüm, kayayı bulamıyorum")
	var tag_at: Vector3 = it.get("pos", Game.player.global_position)
	copies[k] = _spawn_copy(tag_at, k)
	Hud.banner("GOFŪ KEKKAI", "Etikete dokundun: bariyer senin kopyanı yarattı. Onu yenmeden etiket sökülmez.", Color(0.9, 0.55, 0.4))


## Hedef oku mühürlü kayaya (sınav / etiketler sürerken)
static func _mark_gate() -> void:
	var g: Vector3 = WorldAkatsuki.cave_pos()
	if g == Vector3.ZERO:
		return
	Game.profile["waypoint"] = [g.x, Game.ground_height(g.x, g.z), g.z, LazyFx.g("Lang").t("Akatsuki: mühürlü kaya"), WorldAkatsuki.MARK_ID]
	Game.profile["track"] = "waypoint"


static func _expire() -> void:
	var now = Time.get_ticks_msec() / 1000.0
	for q in torn.keys():   # süresi geçen etiketler yeniden yapışır
		if now - float(torn[q]) > TAG_WINDOW:
			torn.erase(q)


## Kopya yenildi: etiket söküldü
static func _copy_down(k: int) -> void:
	copies.erase(k)
	if broken:
		return
	_expire()
	torn[k] = Time.get_ticks_msec() / 1000.0
	if torn.size() >= 4:
		broken = true
		Game.world.env.add_shake(0.5)
		Hud.banner("GOFŪ KEKKAI DÜŞTÜ", "Dört etiket birlikte söküldü. Kaya kapıdaki mühür artık tutmuyor.", Color(0.9, 0.75, 0.4))
	else:
		Hud.msg("Etiket söküldü (%d/4). Hepsi %d saniye içinde sökülmezse sökülenler yeniden yapışır." % [torn.size(), int(TAG_WINDOW)], Color(0.9, 0.8, 0.6))


## Oyuncunun kopyası: aynı görünüş, aynı Güç, yuvalardaki teknikler, o anki can ve chakra oranı
static func _spawn_copy(tag_at: Vector3, k: int) -> Enemy:
	var pr: Dictionary = Game.profile
	var pl = Game.player
	var lv = int(pr.get("level", 1))
	var a = Enemy.archetype("rogue", 0)
	a["respawn"] = false
	a["name"] = "%s (Kekkai kopyası)" % String(pr.get("name", ""))
	a["element"] = String((pr.get("elements", ["katon"]) as Array)[0])
	LazyFx.g("Stats").npc_ninja(a, lv)
	# kopya SENİN gerçek hâlin (kanon): canı senin azami canın, vuruşu gerçek ustalığından gelen gücün. Eskiden kayıttaki Güç
	# sayısıyla NPC eğrisinden kuruluyordu: Güç'ü yüksek ama ustalığı düşük oyuncuyu tek atıyordu (2026-11-30: "300 güçle tek yedim")
	var real_lv: float = minf(float(lv), float(LazyFx.g("Mastery").power(pr)))
	a["power"] = LazyFx.g("Stats").npc_power(real_lv)
	a["hp"] = maxf(100.0, float(pl.max_hp))
	a["xp"] = 0
	a["ryo"] = 0
	a["aggr"] = 1.0
	a["look"] = pl._look_with_age().duplicate(true)
	var js: Array = []
	for j in pr.get("slots", []):
		if String(j) != "" and Data.jutsu.has(j) and not (Data.jutsu[j] as Dictionary).has("virtual") and not j in js:
			js.append(j)
	if not js.is_empty():
		a["jutsu"] = js.slice(0, 6)
		a.erase("auto_jutsu")
	var clan = String(pr.get("clan", "none"))
	if clan != "none" and clan != "":
		a["clan"] = clan
	var e = Enemy.new()
	e.setup(a)
	pl.get_tree().current_scene.add_child(e)
	var dir: Vector3 = pl.global_position - tag_at
	dir.y = 0.0
	var at: Vector3 = tag_at + (dir.normalized() if dir.length() > 0.1 else Vector3.BACK) * 2.5
	at.y = Game.ground_height(at.x, at.z)
	e.global_position = at
	e.home = at
	e.hp = maxf(e.max_hp * clampf(pl.hp / maxf(1.0, pl.max_hp), 0.3, 1.0), 1.0)   # kanon: yaratıldığı andaki hâlin
	e.chakra = e.max_chakra * clampf(pl.chakra / maxf(1.0, pl.max_chakra), 0.3, 1.0)
	e.set_meta("no_loot", true)
	if a.has("clan"):
		ClanWorld.after_spawn_enemy(e, clan, lv, 0)
	e.target = pl
	FX.aura(e, Color(0.75, 0.2, 0.2), 1.2)
	var w = CopyWatch.new()
	w.k = k
	w.tag_at = tag_at
	w.foe = e
	pl.get_tree().current_scene.add_child(w)
	return e


## Kopyayı izler: yenilince etiketi söker; oyuncu uzaklaşırsa (ya da dış kurulum kalkarsa) kopya dağılır
class CopyWatch extends Node:
	var k := 0
	var tag_at := Vector3.ZERO
	var foe: Enemy
	func _process(_dt: float) -> void:
		if Combat.out(foe) or foe.hp <= 0.0 or foe.is_queued_for_deletion():
			AkatsukiCave._copy_down(k)
			queue_free()
			return
		var pl = Game.player
		if pl == null or not is_instance_valid(AkatsukiCave.ext) or AkatsukiCave.broken or pl.global_position.distance_to(tag_at) > 75.0 or pl.hp <= 0.0:
			FX.aura(foe, Color(0.75, 0.2, 0.2), 0.6)
			foe.queue_free()
			AkatsukiCave.copies.erase(k)
			if pl != null and not AkatsukiCave.broken and is_instance_valid(AkatsukiCave.ext):
				Hud.msg("Kopyadan uzaklaştın: kopya dağıldı, etiket yerinde kaldı.", Color(0.9, 0.8, 0.6))
			queue_free()


# ------------------------------------------------------------------ iç
static func _mat(col: Color, alpha := 1.0) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(col.r, col.g, col.b, alpha)
	if alpha < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


## Gentōshin no Jutsu (fener gölgesi, kanon): üyeler uzaktan, yüzüklerinin parmağında belirir. Kişinin KENDİ modeli (saçı, boyu, pelerini):
## bedeni koyu ve saydam, kenarı gökkuşağı gibi kayar, görüntü kesik kesik titrer; yalnız gözleri net parlar (refs/akatsuki/Magic_Lantern_Body_Technique).
const GOLGE_SH := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_always, shadows_disabled;
uniform float acik = 1.0;
uniform float faz = 0.0;
varying vec3 wp;
float rs(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float ser = floor(wp.y * 16.0);
	float an = floor(TIME * 14.0 + faz);
	float kes = step(0.86, rs(ser + an * 3.1)) * (rs(ser * 2.3 + an) - 0.5) * (0.22 + 1.6 * (1.0 - acik));
	wp += INV_VIEW_MATRIX[0].xyz * kes;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 gok = 0.5 + 0.5 * cos(6.2831853 * (fr * 1.1 + wp.y * 0.55 + wp.x * 0.35 + TIME * 0.22 + faz + vec3(0.0, 0.33, 0.67)));
	float cizgi = 0.82 + 0.18 * step(0.5, fract(wp.y * 26.0 - TIME * 2.0));
	float ken = smoothstep(0.50, 0.98, fr);
	ALBEDO = mix(vec3(0.030, 0.034, 0.055) + gok * 0.07, gok * 1.2, ken) * cizgi;
	float gel = step(rs(floor(wp.y * 22.0) + faz * 7.0), acik * 1.02);
	ALPHA = (0.74 + 0.22 * ken) * gel * (0.93 + 0.07 * sin(TIME * 23.0 + faz * 5.0));
}
"""
## Parmak ucundaki yüzük ışığı: yeşil parlayan disk (üstünde yüzüğün kanjisi)
const YUZUK_SH := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform float guc = 1.0;
void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float oz = smoothstep(0.60, 0.50, r);
	float hale = exp(-max(r - 0.5, 0.0) * 6.0) * (1.0 - smoothstep(0.80, 1.0, r));
	float nef = 0.94 + 0.06 * sin(TIME * 2.6);
	ALBEDO = mix(vec3(0.12, 0.95, 0.28), vec3(0.80, 1.0, 0.78), oz * (1.0 - 0.45 * smoothstep(0.1, 0.55, r))) * nef;
	ALPHA = clamp(max(oz * 0.96, hale * 0.75) * guc, 0.0, 1.0);
}
"""
const GOLGE_BOY := 1.5   # yansıtma bedenden biraz iri: 45 m öteden, parmak ucunda da seçilsin
static var _golge_s: Shader
static var _yuzuk_s: Shader


## Üyenin gölgesi: kendi görünüşü, parmak ucunda ayakta; belirirken satır satır oluşur
static func _shade(parent: Node3D, at: Vector3, idx: int, p: Dictionary) -> Node3D:
	if _golge_s == null:
		_golge_s = Shader.new()
		_golge_s.code = Game.sh(GOLGE_SH)
	var n := Node3D.new()
	parent.add_child(n)
	n.global_position = at
	n.set_meta("slot", idx)
	var cm := CharacterModel.new()
	n.add_child(cm)
	cm.setup((WorldPeople.arch_of(p) as Dictionary)["look"])
	cm.scale *= GOLGE_BOY
	cm.rotation.y = PI   # yüzü girişe (+z) dönük (modelin önü -z)
	cm.play("idle", 0.1, 0.55)
	var m := ShaderMaterial.new()
	m.shader = _golge_s
	m.set_shader_parameter("faz", float(idx) * 1.7)
	m.set_shader_parameter("acik", 0.0)
	for g in cm.find_children("*", "GeometryInstance3D", true, false):
		(g as GeometryInstance3D).material_override = m
		(g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# silinirken örtü malzemesi önce kaldırılır: yoksa çizici ölen malzemeyi arayıp gölge başına 16 hata satırı yazıyordu
	n.tree_exiting.connect(func():
		for g in cm.find_children("*", "GeometryInstance3D", true, false):
			(g as GeometryInstance3D).material_override = null)
	# gözler: Rinnegan mor halkalı, Sharingan kızıl, diğerleri soluk ak
	var ek := int((p.get("eye", [0, 0]) as Array)[0])
	var gz := MB.new()
	for s in [-1.0, 1.0]:
		var c := Vector3(s * 0.052, 0.0, 0.0)
		gz.add("sphere", c, Vector3(0.062, 0.030, 0.02), Color(0.80, 0.74, 0.96) if ek == 6 else (Color(0.95, 0.16, 0.14) if ek in [1, 4, 5] else Color(0.90, 0.93, 1.0)), Vector3.ZERO, 8)
		if ek == 6:
			for q in 2:
				gz.add("torus", c + Vector3(0, 0, 0.011), Vector3(0.016 + q * 0.014, 0.008 + q * 0.007, 0.004), Color(0.24, 0.16, 0.42), Vector3(90, 0, 0), 10)
	var gm := MeshInstance3D.new()
	gm.mesh = gz.build(null)
	var em := _mat(Color(1, 1, 1))
	em.vertex_color_use_as_albedo = true
	gm.material_override = em
	cm.add_child(gm)
	var bas := cm._bp("Head")
	gm.position = Vector3(bas.x, bas.y + 0.085, bas.z - 0.135)
	gm.rotation.y = PI
	var tw := n.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("acik", v), 0.0, 1.0, 0.9)
	Sfx.play("poof", at, 0.35)
	return n


## Interiors._build("akatsuki_cave") çağırır. Salon Blender'dan (plan/blender/akatsuki/magara.py -> ak_ic.glb: kaya, zemin, mangal, mühür
## yeri, pano, sancak ve çarpışma); burada yalnız ışık, ateş, etkileşim ve heykel. Loş ama okunur: yol, oyuncu ve heykel her saatte görünür
## (ortam ışığı environment.gd, kapalı mağara dalı: günün saatinden bağımsız).
static func interior(I: Interiors) -> void:
	shades = []
	dragons = null
	statue = null
	var ic: Node3D = (load("res://assets/world_bl/akatsuki2/ak_ic.glb") as PackedScene).instantiate()
	I.room.add_child(ic)
	ic.global_position = I.origin
	for m in ic.find_children("*", "MeshInstance3D", true, false):
		(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED   # dışarının güneşi tek yüzlü kayadan sızmasın
	for q in MANGAL:
		I._cave_fire(q[0], 1.85, q[1], 1.15)
		I.lamp(q[0], 3.3, q[1], Color(1.0, 0.60, 0.30), 6.0, 30.0, q[1] < 40.0)
	I.lamp(2.0, 45.0, 57.0, Color(0.70, 0.78, 1.0), 8.0, 90.0, false)      # tavandaki yarıktan giren ay ışığı
	I.lamp(0, 24.0, 58.0, Color(0.82, 0.74, 0.96), 8.5, 70.0, false)       # heykelin yüzü
	I.lamp(0, 46.0, 112.0, Color(0.45, 0.54, 1.0), 4.5, 50.0, false)       # kütüklerin arkasından vuran ışık: siluet ayrılsın
	I.lamp(0, 5.0, 5.0, Color(0.95, 0.85, 0.72), 1.6, 26.0, false)
	I.act(0, 3.0, 3.0, "exit", "[F] Dışarı çık")
	if not WorldAkatsuki.exists():   # örgüt yok: heykel yerin altında; Rinnegan sahibi onu çağırabilir
		I.act(0, STATUE_D - 30.0, 8.0, "gedo_summon", "[F] Gedō Mazō'yu çağır (Rinnegan)")
		return
	_statue(I, false)
	_dress.call_deferred(I)   # yüzük ışıkları + üyelerin gölgeleri


const MANGAL := [[-13.0, 14.0], [13.0, 14.0], [-17.0, 31.0], [17.0, 31.0], [-23.0, 50.0], [23.0, 50.0], [-26.0, 70.0], [26.0, 70.0]]


## Heykel (rise: çağırma anında yerden yükselir). Çarpışması modelin kendi gövdesinden.
static func _statue(I: Interiors, rise: bool) -> void:
	var g = load("res://scripts/actors/gedo_magara.gd").kur(I.room, I.origin, clampi(WorldAkatsuki.mazo_n(), 0, 9))   # açık gözler: yalnız mühürü bitmiş
	statue = g
	if rise:
		var g0p: Vector3 = g.position
		g.position = g0p - Vector3(0, 64.0, 0)
		var tw = g.create_tween()
		tw.tween_property(g, "position", g0p, 6.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


## Gedō Mazō'yu çağır (Rinnegan + azami chakra SUMMON_CHAKRA): Akatsuki oyuncunun liderliğinde kurulur
static func summon(I: Interiors) -> void:
	var L = LazyFx.g("Lang")
	var pl = Game.player
	if WorldAkatsuki.exists():
		return
	if not Progress.has_eye("rinnegan"):
		Hud.dialog(L.t("Boş mağara"), L.t("Kayaların altında çok eski, devasa bir şey uyuyor. Onu ancak Rinnegan'ın gözleri çağırabilir."), [])
		return
	if float(pl.max_chakra) < WorldAkatsuki.SUMMON_CHAKRA:
		Hud.dialog(L.t("Boş mağara"), L.t("Rinnegan'ın yeraltındaki dev bedeni görüyor ama onu kaldıracak chakra yok. En az %d chakra gerekir (sende %d).") % [int(WorldAkatsuki.SUMMON_CHAKRA), int(pl.max_chakra)], [])
		return
	pl.input_locked = maxf(pl.input_locked, 7.0)
	pl.chakra = maxf(0.0, pl.chakra - WorldAkatsuki.SUMMON_CHAKRA * 0.5)
	Interact.items = Interact.items.filter(func(x): return String(x.get("kind", "")) != "gedo_summon")
	Hud.banner(L.t("GEDŌ MAZŌ"), L.t("Ellerini yere koyuyorsun: \"Gedō Mazō!\""), Color(0.6, 0.5, 0.9))
	Sfx.play("seal", pl.global_position, 0.6)
	Game.world.env.add_shake(1.2)
	WorldAkatsuki.found_by_player()
	_statue(I, true)
	# heykel yükselip yerine oturunca: parmak uçlarındaki yüzükler, lider panosu
	I.get_tree().create_timer(6.3).timeout.connect(Combat.if_alive([I], func():
		if is_instance_valid(I) and I.inside == "akatsuki_cave":
			_dress(I)
			WorldAkatsuki.inside_built(I)
			Hud.banner(LazyFx.g("Lang").t("AKATSUKI"), LazyFx.g("Lang").t("Gedō Mazō uyandı. Kızıl bulutlar artık senin: heykelden üye aday et, kasayı doldur, sonra kuyruklu canavarları topla."), Color(0.85, 0.15, 0.18))))


## Yüzükler + üyeler: sahipli her yüzüğün parmağında yeşil kanji yanar. Oyuncu örgüttense yaşayan bütün üyeler sırayla kendi parmağında
## belirir; dışarıdan gelene yalnız lider görünür (tören sürerken hepsi).
static func _dress(I: Interiors) -> void:
	await I.get_tree().process_frame
	if not is_instance_valid(statue) or not is_instance_valid(I.room):
		return
	var st: GedoMazo = statue
	var tips = st.finger_tips()
	var sl: Array = WorldAkatsuki.D()["slots"]
	var sealing = not WorldAkatsuki.sealing().is_empty()
	var font = SystemFont.new()
	font.font_names = PackedStringArray(["Yu Mincho", "MS Mincho", "Yu Gothic UI", "Yu Gothic", "Meiryo", "MS Gothic", "Noto Serif CJK JP", "Noto Sans CJK JP", "Microsoft YaHei"])
	font.font_weight = 900
	if _yuzuk_s == null:
		_yuzuk_s = Shader.new()
		_yuzuk_s.code = Game.sh(YUZUK_SH)
	var el := [0, 0]
	for i in mini(10, tips.size()):
		if i >= sl.size() or String(sl[i]) == "":
			continue   # sahipsiz yüzük: parmak karanlık
		var tp: Vector3 = tips[RING_FINGER[i]] + Vector3(0, -0.9, 1.15)
		var qm := QuadMesh.new()
		qm.size = Vector2(4.6, 4.6)
		var q := MeshInstance3D.new()
		q.mesh = qm
		var mt := ShaderMaterial.new()
		mt.shader = _yuzuk_s
		q.material_override = mt
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		I.room.add_child(q)
		q.global_position = tp
		var lb = Label3D.new()
		lb.text = WorldAkatsuki.KANJI[i]
		lb.font = font
		lb.font_size = 128
		lb.pixel_size = 1.55 / 128.0
		lb.modulate = Color(0.02, 0.16, 0.05)
		lb.outline_size = 0
		lb.shaded = false
		lb.render_priority = 2
		I.room.add_child(lb)
		lb.global_position = tp + Vector3(0, 0, 0.06)
		el[0 if RING_FINGER[i] < 5 else 1] += 1
	for s in 2:
		if el[s] > 0:
			I.lamp(14.2 if s == 0 else -14.2, 26.0, 71.0, Color(0.32, 1.0, 0.45), 1.2 + 0.45 * el[s], 27.0, false)
	if sealing:
		seal_fx(I)
	WorldAkatsuki.inside_built(I)
	if sealing or WorldAkatsuki.player_in():
		_uyeler(I)
	elif sl.size() > 0:
		_uyeler(I, true)


## Üyeleri sırayla parmaklarına çağırır (model kurulumu tek kareye yığılmasın); zaten görünen bir daha çağrılmaz
static func _uyeler(I: Interiors, yalniz_lider := false) -> void:
	var st: GedoMazo = statue
	var sl: Array = (WorldAkatsuki.D()["slots"] as Array).duplicate()
	for i in (1 if yalniz_lider else mini(10, sl.size())):
		var id := String(sl[i])
		if id == "" or id == "player" or shades.any(func(s): return is_instance_valid(s) and int(s.get_meta("slot", -1)) == i):
			continue
		var p = WorldPeople.get_p(id)
		if p.is_empty() or not WorldPeople.alive(p):
			continue
		await I.get_tree().create_timer(0.35).timeout
		if not is_instance_valid(I) or I.inside != "akatsuki_cave" or not is_instance_valid(I.room) or statue != st or not is_instance_valid(st):
			return
		if shades.any(func(s): return is_instance_valid(s) and int(s.get_meta("slot", -1)) == i):
			continue
		shades.append(_shade(I.room, (st.finger_tips()[RING_FINGER[i]] as Vector3) + Vector3(0, 0.45, 0), i, p))


## Tören başlarken eksik üyelerin gölgeleri de parmak uçlarına gelir, ejderler çıkar
static func gather(I: Interiors) -> void:
	if not is_instance_valid(statue) or not is_instance_valid(I.room):
		return
	_uyeler(I)
	seal_fx(I)


## Yüzük sırası → parmak (finger_tips sırası: bir elin beş parmağı, sonra öbür el). Kanon: sağ el başparmak 零, işaret 青,
## orta 白, yüzük 朱, serçe 玄; sol el serçe 空, yüzük 南, orta 北, işaret 三, başparmak 玉.
const RING_FINGER := [5, 6, 7, 8, 9, 0, 1, 2, 3, 4]


## Genryū Kyū Fūjin: heykelin ağzından çıkan dokuz mavi ejder, yerdeki tutsağın chakrasını çeker
static func seal_fx(I: Interiors) -> void:
	if is_instance_valid(dragons) or not is_instance_valid(statue):
		return
	statue.open_mouth(1.0)
	if _ejder_s == null:
		_ejder_s = Shader.new()
		_ejder_s.code = Game.sh(EJDER_SH)
		_kure_s = Shader.new()
		_kure_s.code = Game.sh(KURE_SH)
	dragons = (load("res://assets/world_bl/akatsuki2/ak_ejder.glb") as PackedScene).instantiate()
	I.room.add_child(dragons)
	dragons.global_position = I.origin
	var m := ShaderMaterial.new()
	m.shader = _ejder_s
	var km := ShaderMaterial.new()
	km.shader = _kure_s
	var ej: MeshInstance3D = dragons.find_child("ejder", true, false)
	var ku: MeshInstance3D = dragons.find_child("kure", true, false)
	ej.material_override = m
	ku.material_override = km
	for g in [ej, ku]:
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dragons.move_child(ku.get_parent() if ku.get_parent() != dragons else ku, 1)   # AkaExtract tutsak görünsün diye 1. çocuğu gizler
	var l := OmniLight3D.new()
	l.light_color = Color(0.4, 0.65, 1.0)
	l.light_energy = 0.0
	l.omni_range = 70.0
	dragons.add_child(l)
	l.position = Vector3(0, 13.0, -58.0)
	var tw := dragons.create_tween()   # ejderler ağızdan sırayla süzülür, uçları tutsağa varınca chakra küresi kapanır
	tw.tween_method(func(v: float): m.set_shader_parameter("ilerle", v), 0.0, 1.12, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.parallel().tween_property(l, "light_energy", 6.0, 2.0)
	tw.tween_method(func(v: float): km.set_shader_parameter("guc", v), 0.0, 1.0, 0.6)
	Sfx.play("roar", statue.mouth_pos(), 0.5, 0.75)


static var _ejder_s: Shader
static var _kure_s: Shader
## Dokuz ejder (model: plan/blender/akatsuki/ejder.py): chakradan beden — saydam lacivert, kenarı ve damarları ışır, pul pul akar, gözleri ak
const EJDER_SH := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_always, shadows_disabled;
uniform float ilerle = 0.0;
void vertex() {
	float t = 1.0 - UV.y;
	float faz = COLOR.g * 19.0;
	float z = smoothstep(0.03, 0.35, t) * (1.0 - smoothstep(0.80, 0.95, t));
	VERTEX += vec3(sin(TIME * 1.7 + t * 11.0 + faz), cos(TIME * 1.4 + t * 9.0 + faz) * 0.8, sin(TIME * 1.2 + t * 8.0 + faz)) * 0.75 * z;
}
void fragment() {
	float t = 1.0 - UV.y;
	float uc = ilerle - COLOR.g * 0.10;
	if (t > uc) { discard; }
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec2 q = vec2(UV.x * 5.0, t * 95.0 - TIME * 2.0);
	q.x += 0.5 * mod(floor(q.y), 2.0);
	vec2 f = fract(q) - vec2(0.5, 0.0);
	float pul = smoothstep(0.62, 0.50, length(vec2(f.x, f.y * 0.9)));
	float pk = smoothstep(0.10, 0.0, abs(length(vec2(f.x, f.y * 0.9)) - 0.52)) * step(t, 0.92);
	float akis = pow(0.5 + 0.5 * sin(t * 42.0 - TIME * 9.0 + COLOR.g * 30.0), 4.0);
	vec3 c = mix(vec3(0.02, 0.07, 0.42), vec3(0.06, 0.28, 0.95), 0.35 + 0.45 * pul);
	c = mix(c, vec3(0.30, 0.68, 1.0), pk * 0.55 + COLOR.b * 0.25);
	c += vec3(0.18, 0.45, 0.95) * akis * 0.55;
	c = mix(c, vec3(0.72, 0.92, 1.35), smoothstep(0.52, 0.98, fr));
	c = mix(c, vec3(1.25, 1.35, 1.5), smoothstep(0.7, 1.0, COLOR.r) + 0.4 * smoothstep(0.05, 0.2, COLOR.r) * step(COLOR.r, 0.5));
	c += vec3(0.7, 0.9, 1.2) * smoothstep(0.07, 0.0, uc - t) * step(uc, 1.0);
	ALBEDO = c;
	ALPHA = clamp(0.80 + 0.20 * fr + COLOR.r, 0.0, 1.0) * smoothstep(0.0, 0.03, t);
}
"""
## Tutsağı saran chakra: içi saydam (tutsak görünür), kabuğunda dönen dalgalar
const KURE_SH := """
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;
uniform float guc = 0.0;
varying vec3 yp;
void vertex() {
	yp = VERTEX;
	VERTEX *= 0.6 + 0.4 * guc + 0.03 * sin(TIME * 6.0);
}
void fragment() {
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float d = sin(yp.x * 3.1 + TIME * 3.0 + sin(yp.y * 2.7 - TIME * 2.2) * 1.8) * sin(yp.z * 2.9 - TIME * 2.6 + sin(yp.x * 2.2) * 1.4);
	float dal = smoothstep(0.12, 0.0, abs(d - 0.25));
	ALBEDO = vec3(0.35, 0.65, 1.0) * (pow(fr, 2.2) * 1.5 + dal * 0.55 + 0.10);
	ALPHA = guc;
}
"""


static func seal_fx_off() -> void:
	if is_instance_valid(dragons):
		dragons.queue_free()
	dragons = null
	if is_instance_valid(statue):
		statue.open_mouth(0.0)
	if not WorldAkatsuki.player_in():   # dışarıdan gelen: tören bitince yalnız lider kalır
		for s in shades:
			if is_instance_valid(s) and int(s.get_meta("slot", 0)) != 0:
				s.queue_free()


## YENİ DÜNYA (2026-12-16): dış görünüş Blender modellerinden (akatsuki_seal_door: kızıl kaya yamacı + 禁 mühürlü dev kaya,
## akatsuki_camp: nöbet kampı). Yordamsal kaya / torii / kamp çizimi ve çarpışması kalkar; etkileşim noktaları (kapı, dört
## dış etiket) aynı yerde. Dış etiketler: Blender granit kaya + üstünde 禁 kâğıdı. OLD_AKA=1: eski görünüş.
const AKA_DIR := "res://assets/world_bl/villages/akatsuki/"
const BM_KAPI := "res://assets/world_bl/landmarks/bm_kapi.glb"
static func _bl_ext(b: Builder, g: Callable, founded: bool, fire_w: Vector3) -> void:
	if OS.get_environment("OLD_AKA") != "" or not ResourceLoader.exists(BM_KAPI):
		return
	for n in b.root.find_children("*", "", true, false):
		if n is MeshInstance3D or n is MultiMeshInstance3D or (n is CollisionObject3D and not n is Area3D):
			n.get_parent().remove_child(n)
			n.queue_free()
	# 2026-12-20: kapı Beş Mühür Kanyonu'nun duvar oyuğu (bm_kapi: oyuklu duvar modülü + mühürlü kaya + torii + tünel); dağı kanyon
	var door: Node3D = (load(BM_KAPI) as PackedScene).instantiate()
	b.root.add_child(door)
	var at := ext_at
	door.global_transform = Transform3D(Basis(Vector3.UP, b.don), Vector3(at.x, at.y + float(g.call(0.0, 4.0)) - 0.3, at.z))
	var boulder := door.find_child("seal_boulder*", true, false)
	if boulder != null and not founded:
		boulder.queue_free()   # örgüt kurulmamış: ağız açık
	for ap in door.find_children("*", "AnimationPlayer", true, false):
		for an in ap.get_animation_list():
			if an.to_lower().contains("loop"):
				ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
				ap.play(an)
				break
	if founded and fire_w != Vector3.INF and ResourceLoader.exists(AKA_DIR + "akatsuki_camp.glb"):
		var camp: Node3D = (load(AKA_DIR + "akatsuki_camp.glb") as PackedScene).instantiate()
		b.root.add_child(camp)
		load("res://scripts/world/villages_bl.gd").vcol_fix(camp)
		camp.global_transform = Transform3D(Basis(Vector3.UP, PI * 0.8 + b.don), fire_w)
		for ap in camp.find_children("*", "AnimationPlayer", true, false):
			for an in ap.get_animation_list():
				if an.to_lower().contains("loop"):
					ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
					ap.play(an)
					break
	if founded:
		var FB = load("res://scripts/world/flora_bl.gd")
		for it in Interact.items:
			if String(it.get("kind", "")) != "aka_tag":
				continue
			var p: Vector3 = it["pos"]
			var ms: Array = FB.meshes("flora_granit_A")
			var rock_at := p + Basis(Vector3.UP, b.don) * Vector3(0, 0, -4.6)
			rock_at.y = Game.ground_height(rock_at.x, rock_at.z) - 0.4
			if not ms.is_empty():
				var mi := MeshInstance3D.new()
				mi.mesh = ms[0]
				b.root.add_child(mi)
				mi.global_position = rock_at
				var sb := StaticBody3D.new()
				var cs := CollisionShape3D.new()
				cs.shape = (ms[0] as ArrayMesh).create_convex_shape(true, true)
				sb.add_child(cs)
				b.root.add_child(sb)
				sb.global_position = rock_at
			var lb := Label3D.new()
			lb.text = "禁"
			lb.font_size = 160
			lb.pixel_size = 0.012
			lb.modulate = Color(0.75, 0.1, 0.08)
			lb.outline_modulate = Color(0.95, 0.92, 0.84)
			lb.outline_size = 60
			lb.billboard = BaseMaterial3D.BILLBOARD_DISABLED
			b.root.add_child(lb)
			lb.global_position = p + Basis(Vector3.UP, b.don) * Vector3(0, 2.0, -1.4)
			lb.rotation.y = b.don
