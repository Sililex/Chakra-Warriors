extends Node3D
class_name SavasSisi
## Savaş alanındaki sis (CLAUDE.md 26: sayaçla değil kendi doğasıyla biter). Kirigakure no Jutsu bırakır.
## Sis kümeleri (tekniğin kendi Blender modeli, plan/blender/suiton/grup11.py) alana dizilir; rüzgârla yavaşça sürüklenir,
## kendiliğinden çok yavaş seyrelir (dakikalar), Fūton çarpınca o yöndeki kümeler savrulup dağılır.
## İçindeki düşmanlar hedef kaybeder; Byakugan / Rinnegan / Tenseigan / Jōgan, algılayıcılar ve Inuzuka görür (kanon). Oyuncu ve yapay zekâ aynı.

const ID := "kirigakure_no_jutsu"
const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const KUME_R := 4.2          # bir kümenin kapladığı yarıçap (m, olcek 1)
const SEYREL := 1.0 / 240.0  # rüzgârsız havada yoğunluk kaybı / sn: ~4 dakika
const RUZGAR := 0.35         # doğal sürüklenme (m/sn)
const BIRAKMA := 0.25        # sahibi bırakınca yoğunluk kaybı / sn: ~3 saniyede dağılır
const DOVUS_R := 40.0        # yapay zekâ: bu yarıçapta düşmanı kalmayınca...
const DOVUS_SN := 12.0       # ...bu kadar sonra sisi bırakır

var yapan: WeakRef
var kumeler: Array = []      # {d: Dizi, p: Vector3, y: float yoğunluk, v: Vector3 itilme}
var _ry := Vector3.ZERO
var _tik := 0.0
var _yas := 0.0
var _bos := 0.0          # yapay zekâ atan kaç saniyedir düşmansız
var _birakildi := false  # sis onu tutan chakra olmadan dağılır (atan gitti / öldü / dövüşü bitti)


static func kur(c: Node3D, at: Vector3, r: float) -> SavasSisi:
	var s := SavasSisi.new()
	s.name = "SavasSisi"
	s.yapan = weakref(c)
	c.get_tree().current_scene.add_child(s)
	s.global_position = at
	var a0 := randf() * TAU
	s._ry = Vector3(cos(a0), 0, sin(a0)) * RUZGAR
	var ad := KUME_R * 1.45
	var n := int(ceil(r / ad))
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var p := Vector3((i + (0.5 if j % 2 else 0.0)) * ad, 0, j * ad * 0.87) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 0.9
			if p.length() > r:
				continue
			var gec := p.length() / maxf(r, 1.0) * 0.9   # merkezden dışa taşar
			s.get_tree().create_timer(gec).timeout.connect(func(): if is_instance_valid(s): s._ekle(at + p))
	KA.koy(c, KA.kur(ID, "dogus", 1.0), at, Vector3.FORWARD)
	return s


func _ekle(p: Vector3) -> void:
	if not is_inside_tree():
		return
	var o := randf_range(1.05, 1.35)
	var d := KA.kur(ID, "kume", o, {"dogus": 0.6, "hiz": randf_range(0.8, 1.15)})
	add_child(d)
	p.y = Game.terrain_height(p.x, p.z)
	d.global_position = p
	d.rotation.y = randf() * TAU
	kumeler.append({"d": d, "p": p, "y": 1.0, "v": Vector3.ZERO, "o": o})


## Fūton: at noktasından yön boyunca r içindeki kümeleri iter, dağıtır (Elements.on_hit ve rüzgâr mermileri çağırır)
static func ruzgar(tree: SceneTree, at: Vector3, r: float, yon: Vector3, guc := 1.0) -> void:
	preload("res://scripts/combat/fx/klan_v2/alan.gd").etkile(at, r, "ruzgar_k", 0.12 * guc)   # klan sisi / tipi
	for s in tree.get_nodes_in_group("savas_sisi"):
		for k in s.kumeler:
			var dx: Vector3 = k.p - at
			dx.y = 0
			if dx.length() < r + KUME_R:
				var y := yon
				y.y = 0
				if y.length() < 0.1:
					y = dx.normalized()
				k.v += y.normalized() * 9.0 * guc
				k.y -= 0.6 * guc


## Bu noktada sis var mı (görüş / gizlenme)
static func icinde(tree: SceneTree, p: Vector3) -> bool:
	for s in tree.get_nodes_in_group("savas_sisi"):
		for k in s.kumeler:
			if k.y > 0.25 and p.y < k.p.y + 7.0 * k.o and Vector2(p.x - k.p.x, p.z - k.p.z).length() < KUME_R * k.o:
				return true
	return false


func _ready() -> void:
	add_to_group("savas_sisi")


func _process(dt: float) -> void:
	var sil := []
	for k in kumeler:
		var d = k.d
		if not is_instance_valid(d):
			sil.append(k)
			continue
		k.y -= (BIRAKMA if _birakildi else SEYREL) * dt
		k.v = k.v.move_toward(Vector3.ZERO, 6.0 * dt)
		k.p += (_ry + k.v) * dt
		k.p.y = lerpf(k.p.y, Game.terrain_height(k.p.x, k.p.z), minf(1.0, dt * 2.0))
		d.global_position = k.p
		var sc: float = k.o * clampf(0.35 + k.y * 0.65, 0.35, 1.0)
		d.scale = Vector3.ONE * sc / k.o
		if k.y <= 0.15:
			d.bitir(1.2)
			sil.append(k)
	for k in sil:
		kumeler.erase(k)
	_yas += dt
	if _yas > 2.0 and kumeler.is_empty() and get_child_count() == 0:
		queue_free()
		return
	_tik -= dt
	if _tik > 0.0:
		return
	_tik = 0.3
	_sahip_bak(0.3)
	_ruzgar_mermileri()
	_gorus()


## Kirigakure atanın chakrasıyla durur: atan kaybolur ya da ölürse, yapay zekâ ise dövüşü bitince dağılır (oyuncunun sisi etkilenmez)
func _sahip_bak(dt: float) -> void:
	if _birakildi:
		return
	var c = yapan.get_ref()
	if c == null or not is_instance_valid(c) or not c.is_inside_tree() or (c.has_method("is_dead") and c.is_dead()):
		_birakildi = true
		return
	if c is Player:
		return
	for f in get_tree().get_nodes_in_group("fighters"):
		if f != c and is_instance_valid(f) and f.global_position.distance_to(c.global_position) < DOVUS_R and Combat.hostile(c, f) and not (f.has_method("is_dead") and f.is_dead()):
			_bos = 0.0
			return
	_bos += dt
	if _bos >= DOVUS_SN:
		_birakildi = true


func _ruzgar_mermileri() -> void:
	for pr in get_tree().get_nodes_in_group("projectiles"):
		if not is_instance_valid(pr) or not (pr.get("info") is Dictionary) or not Elements.has_part(String(pr.info.get("element", "")), "fuuton"):
			continue
		var v: Vector3 = pr.get("vel") if pr.get("vel") is Vector3 else Vector3.ZERO
		ruzgar(get_tree(), pr.global_position, maxf(2.0, float(pr.get("radius")) * 2.0), v, 0.5)


func _gorus() -> void:
	var c = yapan.get_ref()
	if _birakildi:
		c = null
	for f in get_tree().get_nodes_in_group("fighters"):
		if not is_instance_valid(f) or not icinde(get_tree(), f.global_position + Vector3.UP):
			continue
		if c != null and is_instance_valid(c) and f == c:
			if c is Player:
				Buffs.add("kirigakure", 0.6, {"stealth": 1.0})
			continue
		var ek = int(f.get_meta("eyes").get("kind", 0)) if f.has_meta("eyes") else 0
		var gorur: bool = ek in [2, 6, 7, 8] or Combat.sensing_r(f) > 0.0 or (f.get("arch") is Dictionary and String(f.arch.get("clan", "")) == "inuzuka")
		if gorur:
			continue
		if c != null and is_instance_valid(c) and Combat.hostile(c, f) and f.has_method("lose_target"):
			f.lose_target(0.8)
			f.set_meta("mist_blind", true)
