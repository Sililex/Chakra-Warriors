extends RefCounted
## Takım düzeni (Tab > Takım, oyuncu önerisi 2026-12-30): yanındaki arkadaşlarının nerede duracağı ve kime saldıracağı.
## Dost takımı (Friends), genin takımı (Squad) ve öğrenciler (PupilSquad) aynı kuralı kullanır. "serbest" eski davranışın aynısı.

const SIRA := ["serbest", "savunma", "hucum", "yakin", "taklit"]
const AD := {"serbest": "Serbest", "savunma": "Savunma", "hucum": "Hücum", "yakin": "Yanımda kal", "taklit": "Beni izle"}
const NOT := {
	"serbest": "Çevrende dururlar, gördükleri düşmana kendi kararlarıyla saldırırlar.",
	"savunma": "Önüne geçip sıra olurlar. Yalnız sana yaklaşan düşmanla dövüşür, kaçanı kovalamazlar.",
	"hucum": "Uzağa açılıp düşmanları aralarında paylaşırlar, senden uzaktakilere de saldırırlar.",
	"yakin": "Dibinden ayrılmazlar. Yalnız çok yakına gelen düşmanla dövüşürler.",
	"taklit": "Ne yaparsan onu yaparlar: sinersen sessizce sinerler, Henge yaparsan onlar da kılık değiştirir, ağaca atlarsan yanına atlarlar, sen saldırana dek saldırmazlar."}


static func duzen() -> String:
	var d := String(Game.profile.get("takim_duzen", "serbest"))
	return d if d in SIRA else "serbest"


static func sec(d: String) -> void:
	Game.profile["takim_duzen"] = d


## i. arkadaşın oyuncuya göre duracağı yer
static func yer(i: int, eski: Vector3) -> Vector3:
	var pl = Game.player
	var on: Vector3 = pl.face_dir()
	var yan := on.cross(Vector3.UP)
	var s := (1.0 if i % 2 == 0 else -1.0) * float((i + 1) / 2 if i % 2 else i / 2 + 1)
	match duzen():
		"savunma": return on * 4.5 + yan * s * 2.4
		"hucum": return on * 9.0 + yan * s * 5.0
		"yakin": return -on * 1.2 + yan * s * 1.7
		"taklit": return -on * 2.4 + yan * s * 1.8
	return eski


static func _oyuncu_dovuste() -> bool:
	var pl = Game.player
	return Game.now() < float(pl.fight_until) or (pl.combat != null and pl.combat.action != "" and pl.combat.action != "guard" and _yakin_dusman(20.0))


static func _yakin_dusman(r: float) -> bool:
	for f in Game.get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(f) and f != Game.player and not f.is_dead() and f.get("team") != "dummy" and Combat.hostile(Game.player, f) and f.global_position.distance_to(Game.player.global_position) < r:
			return true
	return false


## Bu arkadaş f'ye saldırabilir mi (süren: hedefi zaten o; sınır biraz geniş, gidip gelmesin)
static func hedef_olur(n: Node3D, f: Node3D, suren := false) -> bool:
	var d := duzen()
	if d in ["serbest", "hucum"] or Game.player == null or not is_instance_valid(f):
		return true
	var pd: float = f.global_position.distance_to(Game.player.global_position)
	match d:
		"savunma": return pd < (24.0 if suren else 17.0)
		"yakin": return pd < (15.0 if suren else 10.0)
	var bize: bool = f.get("target") != null and is_instance_valid(f.get("target")) and (f.get("target") == n or f.get("target") == Game.player)
	if bize and pd < 40.0:
		return true
	return not n.has_meta("takim_gizli") and not n.has_meta("takim_kilik") and pd < (55.0 if suren else 40.0) and _oyuncu_dovuste()


static func gorus(best: float) -> float:
	return 90.0 if duzen() == "hucum" else best


## hücumda düşmanlar paylaşılır: başka arkadaşın hedefi daha uzakmış sayılır
static func pay(n: Node3D, f: Node3D, d: float) -> float:
	if duzen() != "hucum":
		return d
	for a in Game.get_tree().get_nodes_in_group("fighters"):
		if a != n and is_instance_valid(a) and a.has_meta("teammate") and a.get("target") == f:
			d *= 1.7
	return d


## 0.4 sn'de bir, yanındaki her arkadaş için
static func adim(n: Node3D, i: int) -> void:
	var pl = Game.player
	var taklit: bool = duzen() == "taklit" and not n.is_dead()
	var savasta: bool = n.get("target") != null and is_instance_valid(n.get("target"))
	if taklit and bool(pl.lay_low) and not savasta:
		n.set_meta("takim_gizli", true)
	elif n.has_meta("takim_gizli"):
		n.remove_meta("takim_gizli")
	# Henge: oyuncu kılıktayken onlar da köylü kılığında; saldırınca / oyuncununki bitince bozulur
	var kilik: bool = taklit and Buffs.has("henge") and not savasta
	if kilik and not n.has_meta("takim_kilik"):
		n.set_meta("takim_kilik", true)
		Jutsu.henge_model(n)
	elif not kilik and n.has_meta("takim_kilik"):
		n.remove_meta("takim_kilik")
		Jutsu.end_henge(n)
	_dal(n, i, taklit and not savasta)


## Oyuncu dalda: arkadaş aynı dala sıçrayıp çömelir; oyuncu inince / dövüş başlayınca o da iner
static func _dal(n: Node3D, i: int, izin: bool) -> void:
	var pl = Game.player
	if n.has_meta("dal_ucus"):
		return
	var dalda := n.has_meta("dalda")
	if izin and bool(pl.limb_on) and pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z) > 2.0:
		if dalda and (n.get_meta("dalda") as Vector3).distance_to(pl.global_position) < 6.5:
			return
		if n.global_position.distance_to(pl.global_position) > 45.0:
			return
		var u: Vector3 = pl.limb_u
		var s := (1.0 if i % 2 == 0 else -1.0)
		for k in [1.5 + 1.3 * (i / 2), -(1.5 + 1.3 * (i / 2)), 2.8 + 1.3 * (i / 2), -(2.8 + 1.3 * (i / 2))]:
			var a: Vector3 = pl.global_position + u * s * k
			var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.2, a + Vector3.DOWN * 1.6)
			q.exclude = [pl.get_rid(), n.get_rid()]
			var h: Dictionary = pl.get_world_3d().direct_space_state.intersect_ray(q)
			if h.is_empty() or (h["normal"] as Vector3).y < 0.35 or h["collider"] is CharacterBody3D:
				continue
			var dolu := false
			for o in Game.get_tree().get_nodes_in_group("fighters"):
				if o != n and is_instance_valid(o) and o.has_meta("dalda") and (o.get_meta("dalda") as Vector3).distance_to(h["position"]) < 1.0:
					dolu = true
			if dolu:
				continue
			n.set_meta("dalda", h["position"])
			_sicra(n, h["position"], true)
			return
	elif dalda:
		n.remove_meta("dalda")
		var p: Vector3 = pl.global_position + yer(i, Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * 3.0) if n.global_position.distance_to(pl.global_position) < 25.0 else n.global_position + n.global_basis.z * 2.0
		p.y = Game.ground_height(p.x, p.z)
		_sicra(n, p, false)


static func _sicra(n: Node3D, b: Vector3, dal: bool) -> void:
	var a := n.global_position
	var duz := Vector3(b.x - a.x, 0, b.z - a.z)
	if duz.length() > 0.2:
		n.facing = atan2(-duz.x, -duz.z)
		n.model.rotation.y = n.facing
	n.set_meta("dal_ucus", true)
	n.set_physics_process(false)
	n.velocity = Vector3.ZERO
	n.model.play("jump", 0.1)
	var h := maxf(1.8, (b.y - a.y) * 0.35 + 1.4)
	var tw := n.create_tween()
	tw.tween_method(func(s: float): n.global_position = a.lerp(b, s) + Vector3.UP * (4.0 * h * s * (1.0 - s)), 0.0, 1.0, clampf(a.distance_to(b) / 15.0, 0.45, 1.4))
	tw.tween_callback(func():
		n.remove_meta("dal_ucus")
		Sfx.play("step_wood" if dal else "land", b, 1.0, 0.8)
		if dal:
			n.model.play("crouch", 0.15)
		else:
			n.set_physics_process(true))


## Dalda duran arkadaş vurulursa / takımdan çıkarsa yerine çakılı kalmasın
static func birak(n: Node) -> void:
	if is_instance_valid(n) and (n.has_meta("dalda") or n.has_meta("takim_kilik")):
		n.remove_meta("dalda")
		n.set_physics_process(true)
		if n.has_meta("takim_kilik"):
			n.remove_meta("takim_kilik")
			Jutsu.end_henge(n)


## Takım sekmesindeki ◀ Düzen ▶ seçici
static func secici() -> Control:
	var U = LazyFx.g("UI")
	var L = LazyFx.g("Lang")
	var v = U.vbox(4)
	var h = U.hbox(10)
	v.add_child(h)
	h.add_child(U.label(L.t("Takım düzeni"), 18, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	var ad = U.label("", 18, U.GOLD, HORIZONTAL_ALIGNMENT_CENTER, true)
	ad.custom_minimum_size = Vector2(190, 0)
	var nt = U.label("", 15, U.MUTED)
	nt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var yaz := func():
		ad.text = L.t(AD[duzen()])
		nt.text = L.t(NOT[duzen()])
	var git := func(d: int):
		sec(SIRA[posmod(SIRA.find(duzen()) + d, SIRA.size())])
		yaz.call()
	h.add_child(U.button("◀", func(): git.call(-1), 46))
	h.add_child(ad)
	h.add_child(U.button("▶", func(): git.call(1), 46))
	v.add_child(nt)
	yaz.call()
	return v
