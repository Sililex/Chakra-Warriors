extends RefCounted
## Fūton: Tatsumaki Kabe v2 (Fūton rehberi kart 043, palet S): kullanıcının çevresinde dönen kumlu hortum duvarı.
## Oynanış eskisiyle birebir (futon_g9.kazahana_tatsumaki_kabe): meşguliyet 0.6, 6 sn boyunca 0.1 sn'de bir: 4.5 m içine giren
## başkasının mermisi savrulur (silinir); her 4. adımda 4.5 m içindeki düşmana hasar 0.2 (savurma 8, hafif, kanama 1.0);
## 6 sn zırh 0.5 (oyuncu: "Hortum Duvarı", yapay zekâ: add_buff). Çarpışma gövdesi yok (içeriden hedef seçilir).
## Görsel: plan/blender/futon/v2/kazahana_tatsumaki_kabe.py → data/fx_kazahana_tatsumaki_kabe.bin.
## Ayak çevresindeki kum 0.4 sn'de silindirik kenara kalkar (koyu alt bant), üstte üç aralıklı sargı döner, içte ters dönen ince akım;
## savrulan merminin yerinde dışa kıvrılan kum şeridi, yaklaşan düşmanın yönünde çevre boyunca ince kesik.

const ID := "kazahana_tatsumaki_kabe"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KUM6 := ["E9CF98", "E9CF98", "B88E5E", "B88E5E", "76543D", "76543D"]
const SURE := 6.0


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	if not v.is_empty():
		_duvar(v, c)
	var h := {"c": c}   # döngü düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.every(SURE, 0.1, func(i, _k): _adim(pj, v, h, i), Callable())
	if c is Player:
		Buffs.add("tatsumaki_kabe", SURE, {"armor": 0.5, "_name": "Hortum Duvarı", "_desc": "mermiler savrulur"})
	elif c.has_method("add_buff"):
		c.add_buff("tatsumaki_kabe", SURE, {"armor": 0.5})
	Sfx.play("wind", c.global_position, 0.8)


## 0.1 sn'lik adım (eski oynanış satır satır)
static func _adim(pj, v: Dictionary, h: Dictionary, i: int) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	for p in pj.get_tree().get_nodes_in_group("projectiles"):
		if p.get("shooter") != c and p.global_position.distance_to(c.global_position + Vector3.UP) < 4.5:
			if not v.is_empty():
				_sav(v, p.global_position, (p.global_position - c.global_position).normalized())
			p.queue_free()
	if i % 4 == 0:
		for e in pj.enemies_near(c, c.global_position, 4.5):
			if pj.live(e):
				e.take_hit(pj.inf(c, ID, 0.2, {"knock": 8.0, "kind": "light", "element": "fuuton", "bleed": 1.0}))
				if not v.is_empty():
					_kesik(v, c, e)


## Duvar: kullanıcıya bağlı; 0-0.4 sn kalkış, 5.5-6.0 sn sönüş. Taban yavaş, sargı hızlı, iç akım ters döner (her kare)
static func _duvar(v: Dictionary, c: Node3D) -> void:
	var kok := Node3D.new()
	c.add_child(kok)
	var taban := O.mi(v, "taban", O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.80), {"dalga": 0.06, "akis": 1.6, "salinim": 0.0})
	var sargi := O.mi(v, "sargi", O.akim("S"), {"bosluk": 0.0, "akis": 3.5, "yuru": 0.0})
	var ic := O.mi(v, "ic", O.akim("S"), {"bosluk": 0.45, "akis": 7.0})
	kok.add_child(taban)
	kok.add_child(sargi)
	kok.add_child(ic)
	var uzak := O.kamera_uzak(c.global_position)
	var toz: GPUParticles3D = null
	if uzak < 45.0:
		var gc: Color = FutonLib.ground_col(c.global_position)
		toz = O.zerre(36 if uzak < 18.0 else 14, 0.3, Vector3.UP, 25.0, 1.5, 3.5, ["E9CF98", "9C7650"] if gc.r > 0.8 else [gc.to_html(false), "8C6A4A"], false)
		var pm := toz.process_material as ParticleProcessMaterial
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pm.emission_ring_axis = Vector3.UP
		pm.emission_ring_radius = 4.1
		pm.emission_ring_inner_radius = 3.5
		pm.emission_ring_height = 0.4
		pm.tangential_accel_min = 10.0
		pm.tangential_accel_max = 16.0
		pm.gravity = Vector3(0, -1.5, 0)
		toz.local_coords = true
		toz.lifetime = 1.1
		kok.add_child(toz)
	Sfx.play("wind", c.global_position, 0.55, 0.5)
	O.surec(kok, SURE, func(x: float):
		var kalk := clampf(x / 0.4, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - kalk, 3.0)
		var son := clampf((x - (SURE - 0.5)) / 0.5, 0.0, 1.0)
		taban.scale = Vector3(0.45 + 0.55 * e, maxf(0.02, e), 0.45 + 0.55 * e)
		taban.rotation.y = x * 0.9
		taban.set_instance_shader_parameter("sonum", son)
		sargi.rotation.y = x * 2.4
		sargi.set_instance_shader_parameter("yuru", clampf((x - 0.1) / 0.35, 0.0, 1.0) * 2.0)
		sargi.set_instance_shader_parameter("sonum", son)
		ic.rotation.y = -x * 4.2
		ic.set_instance_shader_parameter("sonum", maxf(son, 1.0 - kalk))
		if toz and son > 0.0:
			toz.emitting = false)


## Mermi savruldu: yerinde dışa kıvrılan kum şeridi (0.06 sn'de açılır, 0.35 sn'de söner) + küçük tane savruluşu
static func _sav(v: Dictionary, p: Vector3, dis: Vector3) -> void:
	var yon := Vector3(dis.x, 0.0, dis.z)
	yon = yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD
	var m := O.mi(v, "sav", O.akim("S"), {"bosluk": 0.0, "akis": 4.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.global_basis = Basis.looking_at(yon, Vector3.UP) * Basis(Vector3.FORWARD, randf_range(-0.6, 0.6))
	O.surec(m, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.26, 0.0, 1.0)))
	if O.kamera_uzak(p) < 35.0:
		var z := O.zerre(8, 0.25, yon + Vector3.UP * 0.4, 30.0, 4.0, 8.0, ["E9CF98", "9C7650"])
		O.sahne().add_child(z)
		z.global_position = p
		z.get_tree().create_timer(1.0).timeout.connect(z.queue_free)
	Sfx.play("whoosh", p, 1.7, 0.5)


## Yaklaşan düşman kesildi: duvarın o yönünde çevre boyunca ince kesik yayı (0.25 sn)
static func _kesik(v: Dictionary, c: Node3D, e: Node3D) -> void:
	var d := e.global_position - c.global_position
	d.y = 0.0
	if d.length() < 0.05:
		return
	var m := O.mi(v, "kesik", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	O.sahne().add_child(m)
	m.global_position = c.global_position + Vector3.UP * 1.0
	m.global_basis = Basis.looking_at(d.normalized(), Vector3.UP) * Basis(Vector3.FORWARD, randf_range(-0.25, 0.25))
	O.surec(m, 0.25, func(x: float):
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.17, 0.0, 1.0)))
