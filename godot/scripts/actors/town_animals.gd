class_name TownAnimals
extends RefCounted
## Köy hayvanları ve öküz arabası: hepsi Blender modeli, kendi iskeleti ve hareketleriyle.
## Kedi, köpek, öküz: plan/blender/hayvan/sokak_hayvan.py; araba: plan/blender/sokak2/araba.py.
## Dönüş: {root, anim: AnimationPlayer, tur} — hareket: yuru(d, hız) ya da cal(d, "otur" / "yala" / "kokla" / "uyu" / "sev" / "otla").

const D := "res://assets/chars/hayvan/"
const KURK := ["sari", "gri", "siyah", "kaliko", "beyaz", "kahve"]
const KOPR := ["kizil", "krem", "karabas", "boz", "kahve"]
const HIZ := {"kedi": [0.37, 1.41], "kopek": [0.47, 1.83], "okuz": [0.79, 1.62]}   # klibin yerde aldığı yol (m/sn, oyundaki boyda): yürüyüş, koşu
const KEDI_K := 1.25
const TEKER_R := 0.72
static var _mat := {}


static func cat(rng: RandomNumberGenerator, ribbon := false) -> Dictionary:
	var renk: String = "sari" if ribbon else KURK[rng.randi() % KURK.size()]   # Mikan (mikan = mandalina) hep sarı tekir
	var d := _kur("kedi", KEDI_K * rng.randf_range(0.9, 1.08), renk)
	if ribbon:   # kayıp kedi görevi: boynunda kırmızı kurdele + çıngırak
		var sk: Skeleton3D = d["iskelet"]
		var ba := BoneAttachment3D.new()
		ba.bone_name = "neck_01"
		sk.add_child(ba)
		var ps: PackedScene = load(D + "kedi/kurdele.glb")
		var k: Node3D = ps.instantiate()
		k.transform = sk.get_bone_global_rest(sk.find_bone("neck_01")).affine_inverse()
		for mi in k.find_children("*", "MeshInstance3D", true, false):
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
			m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			(mi as MeshInstance3D).material_override = m
		ba.add_child(k)
	return d


static func dog(rng: RandomNumberGenerator) -> Dictionary:
	return _kur("kopek", rng.randf_range(0.92, 1.12), KOPR[rng.randi() % KOPR.size()])


## Yük öküzü: boyunduruk ve yular modelin üstünde
static func ox() -> Dictionary:
	return _kur("okuz", 1.0, "")


static func _kur(ad: String, k: float, renk: String) -> Dictionary:
	var root := Node3D.new()
	var inst: Node3D = (load(D + "%s/%s.glb" % [ad, ad]) as PackedScene).instantiate()
	inst.scale = Vector3.ONE * k
	root.add_child(inst)
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 4   # yerdeki izler hayvanın üstüne yansımasın
		(mi as MeshInstance3D).visibility_range_end = 140.0 if ad == "okuz" else 70.0
		for si in (mi as MeshInstance3D).mesh.get_surface_count():
			(mi as MeshInstance3D).set_surface_override_material(si, _malzeme(ad, renk, (mi as MeshInstance3D).mesh.surface_get_material(si)))
	var ap: AnimationPlayer = inst.find_children("*", "AnimationPlayer", true, false)[0]
	for a in ap.get_animation_list():
		if a != "atla":
			ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	ap.play("idle")
	ap.seek(randf() * 3.0)
	return {"root": root, "anim": ap, "tur": ad, "k": k, "iskelet": inst.find_children("*", "Skeleton3D", true, false)[0]}


static func _malzeme(ad: String, renk: String, asil: Material) -> ShaderMaterial:
	var key := ad + renk
	if not _mat.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/beast.gdshader")
		m.set_shader_parameter("clean", true)
		m.set_shader_parameter("sat_fix", 0.72)
		m.set_shader_parameter("shadow_tint", Color(0.8, 0.77, 0.85))
		m.set_shader_parameter("use_tint", true)
		m.set_shader_parameter("use_tex", true)
		m.set_shader_parameter("tex", load(D + "%s/%s_%s.png" % [ad, ad, renk]) if renk != "" else (asil as BaseMaterial3D).albedo_texture)
		_mat[key] = m
	return _mat[key]


## Hıza göre bekleme / yürüyüş / koşu; adım hızı yerdeki hıza uyar (ayak kaymaz)
static func yuru(d: Dictionary, spd: float, dur := "idle") -> void:
	var ap: AnimationPlayer = d.get("anim")
	if ap == null or not is_instance_valid(ap):
		return
	var h: Array = HIZ[d["tur"]]
	if spd < 0.08:
		cal(d, dur)
		return
	var kos := spd > lerpf(h[0], h[1], 0.62) * (1.5 if d["tur"] == "okuz" else 1.0)
	cal(d, "run" if kos else "walk")
	ap.speed_scale = clampf(spd / float(h[1] if kos else h[0]), 0.5, 3.2)


static func cal(d: Dictionary, klip: String) -> void:
	var ap: AnimationPlayer = d.get("anim")
	if ap == null or not is_instance_valid(ap):
		return
	if not ap.has_animation(klip):
		klip = "idle"
	if ap.current_animation != klip:
		ap.play(klip, 0.3)
	ap.speed_scale = 1.0


# ---------------------------------------------------------------------- öküz arabası
## tur: "kervan" (bez tenteli) / "tuccar" (açık kasa, yüklü). Tekerlekler gidilen yol kadar döner: araba_git()
static func araba(tur := "kervan") -> Node3D:
	var S := "res://assets/world_bl/sokak/konoha/sk_konoha_araba_"
	var c := Node3D.new()
	_parca(c, S + tur + ".glb", Vector3.ZERO)
	var tk: Array = []
	for sx in [-1.0, 1.0]:
		tk.append(_parca(c, S + "teker.glb", Vector3(1.12 * sx, TEKER_R, 0.15)))
	c.set_meta("teker", tk)
	return c


static func _parca(ust: Node3D, yol: String, yer: Vector3) -> Node3D:
	var n: Node3D = (load(yol) as PackedScene).instantiate()
	for b in n.find_children("*", "StaticBody3D", true, false):
		b.free()   # yürüyen arabanın sabit çarpışması olmaz
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("uzak"):
			(mi as MeshInstance3D).visibility_range_begin = 60.0
			(mi as MeshInstance3D).visibility_range_end = 260.0
		else:
			(mi as MeshInstance3D).visibility_range_end = 60.0
	ust.add_child(n)
	n.position = yer
	return n


## Araba yeni yerine kondu: tekerlek döner, kasa yolun eğimine yatar
static func araba_git(c: Node3D) -> void:
	var p := c.global_position
	var son: Vector3 = c.get_meta("son", p)
	c.set_meta("son", p)
	var fwd := Vector3(-sin(c.rotation.y), 0, -cos(c.rotation.y))
	var d := (p - son).dot(fwd)
	if absf(d) < 4.0:
		for t in c.get_meta("teker", []):
			(t as Node3D).rotation.x -= d / TEKER_R
	egim(c, 1.6)


## Yokuşta öne / arkaya yatar (köprü tabliyesinde düz durur)
static func egim(n: Node3D, yari: float) -> void:
	var p := n.global_position
	var f := Vector3(-sin(n.rotation.y), 0, -cos(n.rotation.y)) * yari
	var a := Game.ground_height(p.x + f.x, p.z + f.z)
	var b := Game.ground_height(p.x - f.x, p.z - f.z)
	var e := atan2(a - b, yari * 2.0) if absf((a + b) * 0.5 - p.y) < 0.6 else 0.0
	n.rotation.x = lerp_angle(n.rotation.x, clampf(e, -0.4, 0.4), 0.15)
