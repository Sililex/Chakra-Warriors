extends RefCounted
## Suiton: Suijinheki v2 (Suiton rehberi kart 002): dik yükselen, üstü dışa kıvrık su perdesi (yapanın çevresinde, onunla gider).
## Oynanış eskisiyle birebir (suiton_fx_b.suiton_suijinheki): 0.15 sn arayla 16 denetim; yapanın 1 m üstüne 4 m'den yakın, başkasının
## mermisi: elementsizse engellenir, element varsa çarpışma (suiton, güç 30 × çarpan) sonucu uygulanır; her denetimde yapanın 1 m üstünde
## 3.6 m'lik itme küresi (hasar 2, itme 10, hafif). Oyuncuysa 0.6 sn dokunulmazlık.
## Görsel: plan/blender/suiton/v2/suiton_suijinheki.py → data/fx_suiton_suijinheki.bin. Kalın taban eteği, göğüs hizasında dikey damarların
## arası açık görüş bandı (mercek biçimli aralıklar, gölgelendiricide kesilir), üstte taraklı dışa kıvrık dudak; su yüzeyde aşağı akar.
## Kamera perdenin hemen dışındayken kamera tarafı diz hizasına kadar incelir (yerel yüzey; yapan görünür kalır).
## Yalnız gerçekten engellenen atış perdede beyaz kenarlı çukur açar, çevresinden içeri dolar. Süre sonunda üst kenar dışa devrilip çöker.

const ID := "suiton_suijinheki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const R0 := 3.0
const SED_SN := 2.4
const BANT := Vector2(0.2474, 0.4192)   # Blender betiğinin yazdığı görüş bandı (UV.x)
const DAMAR := 32.0

static var _mat: ShaderMaterial = null

const EK_UNI := """
uniform float bant_a = 0.2474;
uniform float bant_b = 0.4192;
uniform float damar = 32.0;
instance uniform float yuksel = 1.0;
instance uniform float cok = 0.0;
instance uniform float kesik = 0.0;
instance uniform float kam_x = 0.0;
instance uniform float kam_z = 1.0;
varying vec3 lp;
"""
const EK_VTX := """
	lp = VERTEX;
	{
		float h_ = VERTEX.y;
		float hn_ = h_ / 3.6;
		float r_ = length(VERTEX.xz);
		float yy_ = h_ * yuksel - cok * h_ * (0.55 + 0.45 * hn_);
		float dr_ = cok * 1.6 * hn_ * hn_;
		VERTEX.xz *= (r_ + dr_) / max(r_, 1e-4);
		VERTEX.y = max(-0.05, yy_);
	}
"""
const EK_FRG := """
	{
		float bu_ = clamp((UV.x - bant_a) / (bant_b - bant_a), 0.0, 1.0);
		if (UV.x > bant_a && UV.x < bant_b && sin(UV.y * 6.2831853 * damar + UV.x * 1.4) < sin(bu_ * 3.14159) * 0.85 - 1.0) { discard; }
		if (kesik > 0.001 && lp.y > 0.7) {
			float k_ = dot(normalize(lp.xz + vec2(1e-4)), vec2(kam_x, kam_z));
			if (k_ > 0.62 + (1.0 - kesik) * 0.5 + sin(lp.y * 5.0 + UV.y * 40.0) * 0.03) { discard; }
		}
	}
"""


static func _sed_mat() -> ShaderMaterial:
	if _mat == null:
		var taban := O.su("W")
		var kod: String = O.SU_SH.replace("varying vec4 vc;", "varying vec4 vc;\n" + EK_UNI)
		kod = kod.replace("void vertex() {\n\tvc = COLOR;", "void vertex() {\n\tvc = COLOR;\n" + EK_VTX)
		kod = kod.replace("void fragment() {", "void fragment() {\n" + EK_FRG)
		var sh := Shader.new()
		sh.code = Game.sh(kod)
		_mat = ShaderMaterial.new()
		_mat.shader = sh
		for k in O.UNI:
			_mat.set_shader_parameter(k, taban.get_shader_parameter(k))
		_mat.set_shader_parameter("bant_a", BANT.x)
		_mat.set_shader_parameter("bant_b", BANT.y)
		_mat.set_shader_parameter("damar", DAMAR)
	return _mat


## Hazırlık (salınımdan önceki süre): ince taban çizgisi önden başlayıp iki yana koşar, arkada birleşir
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": weakref(c)}
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var tb := O.mi(v, "taban", O.su("W"), {"dalga": 0.02, "akis": 2.5, "sonum": 1.0})
	kok.add_child(tb)
	var sure := rt + 0.35
	O.surec(kok, sure, func(x: float):
		var cc: Node3D = (tut["c"] as WeakRef).get_ref()
		if cc == null:
			kok.visible = false
			return
		kok.global_position = Game.jutsu_floor_at(cc.global_position)
		var f: Vector3 = cc.face_dir()
		kok.rotation.y = atan2(f.x, f.z)   # taban çizgisinin "önü" (Blender +Y → yerel -Z) yapanın baktığı yön
		kok.rotation.y += PI
		var u := clampf(x / maxf(rt, 0.05), 0.0, 1.0)
		tb.set_instance_shader_parameter("sonum", 1.0 - u if x <= rt else clampf((x - rt) / 0.35, 0.0, 1.0)))


static func cast(_pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	Sfx.play("water", c.global_position, 0.9)
	Sfx.play("water", c.global_position, 0.55, 0.7)   # kalın şelale
	if not v.is_empty():
		_perde(v, c)
	# --- oynanış (eski kayıttan birebir)
	var tut := {"c": weakref(c), "k": null}
	var tw = Jutsu.create_tween()
	for i in 16:
		tw.tween_callback(func():
			var cc: Node3D = (tut["c"] as WeakRef).get_ref()
			if cc == null or not is_instance_valid(cc):
				return
			for pr in Jutsu.get_tree().get_nodes_in_group("projectiles"):
				if pr.shooter != cc and not pr.dead and pr.global_position.distance_to(cc.global_position + Vector3.UP) < 4.0:
					if pr.element() == "":
						_cukur(v, pr.global_position, cc)   # gerçekten engellendi
						pr.block()
						continue
					# su kalkanı: ateşi söndürür; toprak/ağaç/yıldırım gibi üstün elementler geçebilir
					var r = Elements.clash({"el": "suiton", "pow": 30.0 * Jutsu._mult(cc)}, {"el": pr.element(), "pow": pr.power()})
					if not r["b_alive"]:
						_cukur(v, pr.global_position, cc)
						if String(r.get("effect", "")) == "steam":
							Sfx.play("fire", pr.global_position, 0.6, 0.5)
					pr.apply_clash(r["b_alive"], r["b_scale"])
			Combat.hit_sphere(cc, cc.global_position + Vector3.UP, 3.6, {"dmg": 2.0, "element": "suiton", "knock": 10.0, "kind": "light"}))
		tw.tween_interval(0.15)
	if c is Player:
		c.combat.invuln = 0.6


## Perde: 0-0.25 sn yükselir (hafif taşma), 2.4 sn durur, sonra üst kenar dışa devrilip çöker; yapanı izler
static func _perde(v: Dictionary, c: Node3D) -> void:
	var tut := {"c": weakref(c)}
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = Game.jutsu_floor_at(c.global_position)
	var sed := O.mi(v, "sed", _sed_mat(), {"dalga": 0.05, "akis": -2.2, "kopuk": 1.0, "yuksel": 0.0})
	kok.add_child(sed)
	var uzak := O.kamera_uzak(kok.global_position)
	var dm: GPUParticles3D = null
	if uzak < 45.0:   # dudaktan savrulan damlalar
		dm = O.damla(30 if uzak < 18.0 else 12, 0.2, Vector3(0, 1, 0), 70.0, 1.5, 4.0, ["C3F4FA", "289BBF"], false)
		var pm := dm.process_material as ParticleProcessMaterial
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pm.emission_ring_axis = Vector3.UP
		pm.emission_ring_radius = 3.6
		pm.emission_ring_inner_radius = 3.2
		pm.emission_ring_height = 0.3
		dm.position = Vector3(0, 3.4, 0)
		dm.emitting = false
		kok.add_child(dm)
	var dur := {"iz": false, "son": false}
	O.surec(kok, SED_SN + 0.8, func(x: float):
		var cc: Node3D = (tut["c"] as WeakRef).get_ref()
		if cc != null:
			kok.global_position = Game.jutsu_floor_at(cc.global_position)
		var yk := 1.0
		if x < 0.4:
			var u := clampf(x / 0.25, 0.0, 1.0)
			yk = 1.0 - pow(1.0 - u, 3.0) + 0.06 * sin(clampf(x / 0.4, 0.0, 1.0) * PI)
		sed.set_instance_shader_parameter("yuksel", yk)
		if dm:
			dm.emitting = x > 0.3 and x < SED_SN
		var ck := clampf((x - SED_SN) / 0.6, 0.0, 1.0)
		sed.set_instance_shader_parameter("cok", ck * ck)
		sed.set_instance_shader_parameter("sonum", clampf((x - SED_SN - 0.1) / 0.6, 0.0, 1.0))
		# kamera perdenin hemen dışındaysa kamera tarafı incelir
		var cam := kok.get_viewport().get_camera_3d() if kok.is_inside_tree() else null
		if cam:
			var d := Vector2(cam.global_position.x - kok.global_position.x, cam.global_position.z - kok.global_position.z)
			var ds := d.length()
			var ks := clampf((ds - 2.6) / 0.4, 0.0, 1.0) * clampf((9.0 - ds) / 1.5, 0.0, 1.0)
			sed.set_instance_shader_parameter("kesik", ks)
			if ds > 0.01:
				sed.set_instance_shader_parameter("kam_x", d.x / ds)
				sed.set_instance_shader_parameter("kam_z", d.y / ds)
		if x >= SED_SN + 0.25 and not dur["iz"]:
			dur["iz"] = true
			_cokus_izi(v, kok.global_position))


## Çöküş: yerde ıslak halka, çimen dışa yatar, düşen ağır damlalar
static func _cokus_izi(v: Dictionary, at: Vector3) -> void:
	var sc := O.sahne()
	O.YI.ekle(at, R0 + 1.2, O.YI.SU, 6.0, Vector3.ZERO, 0.8)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("islak")
	dc.size = Vector3(9.0, 2.0, 9.0)
	dc.cull_mask = 0xFFFFF
	sc.add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(4.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	if O.kamera_uzak(at) < 40.0:
		var dm := O.damla(36, 0.3, Vector3.UP, 80.0, 2.0, 5.0)
		var pm := dm.process_material as ParticleProcessMaterial
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pm.emission_ring_axis = Vector3.UP
		pm.emission_ring_radius = 3.8
		pm.emission_ring_inner_radius = 3.0
		pm.emission_ring_height = 0.5
		sc.add_child(dm)
		dm.global_position = at + Vector3.UP * 1.2
		dm.emitting = true
		dm.get_tree().create_timer(1.5).timeout.connect(dm.queue_free)
	Sfx.play("water", at, 0.7, 0.7)
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), R0 + 1.0, "water")


## Yutulan atış: perdenin dış yüzünde beyaz kenarlı çukur açılır (+0.08), sonra çevresinden içeri dolar (0.45 sn)
static func _cukur(v: Dictionary, p: Vector3, c: Node3D) -> void:
	Sfx.play("water", p, 1.4)
	if v.is_empty() or O.kamera_uzak(p) > 50.0:
		return
	var mrk := Game.jutsu_floor_at(c.global_position)
	var d := Vector3(p.x - mrk.x, 0, p.z - mrk.z)
	d = d.normalized() if d.length() > 0.05 else c.face_dir()
	var at := Vector3(mrk.x, clampf(p.y, mrk.y + 0.5, mrk.y + 3.2), mrk.z) + d * (R0 + 0.12)
	var ck := O.mi(v, "cukur", O.su("W"), {"dalga": 0.02, "akis": 1.0, "kopuk": 1.2})
	O.sahne().add_child(ck)
	var yan := d.cross(Vector3.UP).normalized()
	var b := Basis(yan, d, yan.cross(d))   # yerel +Y = dış normal
	O.surec(ck, 0.5, func(x: float):
		var s := clampf(x / 0.08, 0.0, 1.0) * (1.0 - clampf((x - 0.12) / 0.38, 0.0, 1.0))
		s = maxf(s, 0.02) * 1.3
		ck.global_transform = Transform3D(b.scaled(Vector3(s, s * 0.8, s)), at)
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
	var dm := O.damla(10, 0.2, d + Vector3.UP * 0.4, 50.0, 2.0, 5.0)
	O.sahne().add_child(dm)
	dm.global_position = at
	dm.emitting = true
	dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
