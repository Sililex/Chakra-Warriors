extends RefCounted
## KUCHIYOSE: GAMA MISE NO JUTSU — hedefin arkasında yerden bir dükkân yükselir, dev kurbağaya dönüşür (kullanıcının modeli),
## önündekini içine çekip yutar, karnında tutar, sonunda tükürür. Yutulan oyuncu midenin içini görür. Modeller
## assets/fx/kuchiyose/numayu. Oyuncu ve yapay zekâ aynı kod.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const JID := "kuchiyose_gama_mise_no_jutsu"
## Karnın dışından görünen siluet: yutulan kişi kurbağanın gövdesinin ardından koyu mürdüm gölge olarak seçilir
const SILUET := "shader_type spatial;
render_mode unshaded, depth_test_disabled, shadows_disabled, fog_disabled;
void fragment() {
	float k = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5);
	ALBEDO = mix(vec3(0.10, 0.03, 0.08), vec3(0.75, 0.30, 0.08), k * 0.55);
	ALPHA = 0.78;
}"
static var _sil: ShaderMaterial


static func siluet() -> ShaderMaterial:
	if _sil == null:
		_sil = ShaderMaterial.new()
		_sil.shader = Shader.new()
		_sil.shader.code = Game.sh(SILUET)
	return _sil


static func at(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 16.0)
	var d: Vector3 = pj.fwd(c, tt if tt else t)
	var n := Hamam.new()
	n.pj = pj
	n.c = c
	n.d = d
	var on: Vector3 = tt.global_position - d * (K.kenar(tt) if ClanJutsu.body_scale(tt) > 1.5 else 0.0) if tt else c.global_position + d * 6.0
	n.yer = pj.gp(on + d * 6.6)
	pj.get_tree().current_scene.add_child(n)
	K.muhur(pj, K.avuc(pj, c), atan2(-d.x, -d.z), 2.2)
	Sfx.play("poof", c.global_position, 0.7)


class Hamam extends Node:
	const DIL := 7.0             # çekişin merkezi: önünde bu kadar ileride duran yakalanır
	const OLCEK := 0.65          # kullanıcının modeli: ev 10 birim geniş -> 6.5 m
	const DERIN := 5.6           # yerin altından yükselme payı
	var pj
	var c: Node3D
	var d: Vector3
	var yer: Vector3
	var t := 0.0
	var adim := 0
	var tik := 0
	var govde: Node3D
	var ap: AnimationPlayer
	var yon := 0.0
	var tutulan: Array = []      # [kimlik, yakalandığı yer]
	var yutuldu := false
	var mide: Node3D
	var kaplama: Array = []      # [ağ, eski kaplaması]: siluet bitince geri gelir

	func _ready() -> void:
		yon = atan2(-d.x, -d.z)                     # modelin önü +Z: kapı hedefe ve çağırana bakar
		govde = (K.al("numayu/gamaguchi") as PackedScene).instantiate()
		add_child(govde)
		govde.global_position = yer + Vector3.DOWN * DERIN
		govde.rotation.y = yon
		govde.scale = Vector3.ONE * OLCEK
		K.kati(govde)
		ap = K.ap_of(govde)
		for mi in govde.find_children("*", "MeshInstance3D", true, false):
			mi.extra_cull_margin = 9.0
		ap.play("Gamaguchi")                        # ilk kare: ev
		ap.seek(0.0, true)
		ap.pause()
		Sfx.play("wind", yer, 0.6)

	func on_yon() -> Vector3:
		return Vector3(sin(yon), 0, cos(yon))

	func uc() -> Vector3:
		return yer + on_yon() * 2.1 + Vector3.UP * 1.5   # ağız

	func _physics_process(dt: float) -> void:
		if Game.paused:
			return
		t += dt
		if not pj.live(c) and adim < 6:
			birak(false)
			return
		if adim <= 1:                               # yerden yükselir
			var q := clampf(t / 0.4, 0.0, 1.0)
			govde.global_position = yer + Vector3.DOWN * DERIN * pow(1.0 - q, 2.0)
		if adim == 0 and t >= 0.45:
			adim = 1
			ap.play("Gamaguchi", 0.0, 2.0)
		elif adim == 1 and t >= 1.45:
			adim = 2
			don()
			Sfx.play("wind", yer, 0.8)
		elif adim == 2 and t >= 1.45 + 18.0 / 30.0 / 1.4:
			adim = 3
			yakala()
		elif adim == 3 and t >= 1.45 + 40.0 / 30.0 / 1.4:
			if tutulan.is_empty():
				bat()
				return
			adim = 4
			yut()
		elif adim == 4:
			var nb := sin(t * 7.0)                  # içerideki çırpındıkça gövde oynar
			govde.scale = Vector3(1.0 + 0.022 * nb, 1.0 - 0.03 * nb, 1.0 + 0.022 * nb) * OLCEK
			if tik < 5 and t >= 3.2 + tik * 0.65:
				tik += 1
				for e in canli():
					e.take_hit(pj.inf(c, JID, 0.22, {"knock": 0.0, "kind": "light", "attacker": c}))
			if tik >= 5 and t >= 6.3 or canli().is_empty():
				adim = 5
				t = 10.0
				create_tween().tween_property(govde, "scale", Vector3(1.07, 0.86, 1.07) * OLCEK, 0.35)
		elif adim == 5 and t >= 10.0 + 19.0 / 30.0 / 1.2:
			birak(true)
			return
		tasi()

	## Dil atmadan önce en yakın hedefe döner
	func don() -> void:
		var en = null
		var m := 99.0
		for e in pj.enemies_near(c, yer + on_yon() * 6.0, 5.0):
			var u: float = e.global_position.distance_to(yer)
			if u < m:
				m = u
				en = e
		if en != null:
			var f: Vector3 = en.global_position - yer
			yon = govde.rotation.y + clampf(angle_difference(govde.rotation.y, atan2(f.x, f.z)), -1.0, 1.0)
			create_tween().tween_property(govde, "rotation:y", yon, 0.2)

	## Dilin ucunda kalan yakalanır; yana kaçan kurtulur, dev hedef sığmaz
	func yakala() -> void:
		var u: Vector3 = yer + on_yon() * DIL
		for e in pj.enemies_near(c, u + Vector3.UP, 3.0):
			if ClanJutsu.body_scale(e) > 1.5:
				e.take_hit(pj.inf(c, JID, 0.9, {"knock": 4.0, "kind": "heavy", "dir": on_yon(), "attacker": c, "hitstop": 0.06}))
			elif tutulan.size() < 4:
				tutulan.append([e.get_instance_id(), e.global_position])
				pj.st(e, "bind", 5.6)
		if not tutulan.is_empty():
			Sfx.play("hit", u, 0.7)

	func yut() -> void:
		yutuldu = true
		Combat.popup_text(yer + Vector3.UP * 4.6, "Kurbağanın midesinde!", Color(1, 0.7, 0.3))
		Sfx.play("water", yer, 0.6)
		for e in canli():
			if e is Player:
				mide_kur()
			else:
				golge(e)

	## Oyuncu yutulunca içeriyi görür: kapalı mide, dünyanın çok üstünde
	func mide_kur() -> void:
		mide = (K.al("numayu/hara") as PackedScene).instantiate()
		add_child(mide)
		mide.global_position = yer + Vector3.UP * 400.0
		var a: AnimationPlayer = K.ap_of(mide)
		a.get_animation("breathe").loop_mode = Animation.LOOP_LINEAR
		a.play("breathe")
		for mi in mide.find_children("*", "MeshInstance3D", true, false):
			mi.extra_cull_margin = 4.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		for v in [[Vector3(0.8, 1.0, 3.5), Color(1, 0.36, 0.28), 2.4], [Vector3(0.2, -0.6, -2.4), Color(1, 0.55, 0.2), 1.6], [Vector3(-2.2, 1.2, -0.2), Color(0.55, 0.28, 1), 1.2]]:
			var l := OmniLight3D.new()
			l.light_color = v[1]
			l.light_energy = v[2]
			l.omni_range = 9.0
			mide.add_child(l)
			l.position = v[0]

	func canli() -> Array:
		var r := []
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if pj.live(e):
				r.append(e)
		return r

	func tasi() -> void:
		var s := -1
		for v in tutulan:
			s += 1
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if e == null or not e.is_inside_tree():
				continue
			if e.is_dead():
				cikar(e, v[1])
				v[0] = 0
				continue
			if yutuldu:
				if e is Player and mide != null:
					e.global_position = mide.global_position + Vector3(0.2, -1.45, 1.2)
				else:                                # karnın içinde çırpınır; birkaç kişiyse yan yana
					var yan := on_yon().cross(Vector3.UP)
					e.global_position = yer + on_yon() * (1.1 + 0.10 * sin(t * 11.0 + s)) + yan * ((s - (tutulan.size() - 1) * 0.5) * 0.9 + 0.14 * sin(t * 7.3 + s * 2.0)) + Vector3.UP * (0.45 + 0.10 * absf(sin(t * 9.0 + s)))
			else:
				var q := clampf((t - 1.88) / 0.5, 0.0, 1.0)
				e.global_position = (v[1] as Vector3).lerp(uc() + Vector3.DOWN * 0.9, q * q)
			if "velocity" in e:
				e.velocity = Vector3.ZERO

	func golge(e) -> void:
		var m = e.get("model")
		if m == null or not is_instance_valid(m):
			return
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			kaplama.append([e.get_instance_id(), mi, mi.material_overlay])
			mi.material_overlay = K.al(K.NUMAYU).siluet()

	func cikar(e, p: Vector3) -> void:
		for k in kaplama:
			if k[0] == e.get_instance_id() and is_instance_valid(k[1]):
				k[1].material_overlay = k[2]
		kaplama = kaplama.filter(func(k): return k[0] != e.get_instance_id())
		e.global_position = pj.gp(p) + Vector3.UP * 0.3

	func birak(tukur: bool) -> void:
		var on := on_yon()
		var i := 0
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			v[0] = 0
			if e == null or not e.is_inside_tree():
				continue
			var yan: Vector3 = on.cross(Vector3.UP) * (0.8 * ceilf(i / 2.0) * (1.0 if i % 2 else -1.0))
			cikar(e, yer + on * 4.4 + yan if tukur else v[1])
			i += 1
			if tukur and pj.live(e):
				e.take_hit(pj.inf(c, JID, 0.6, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "dir": on, "attacker": c}))
		tutulan.clear()
		if mide != null:
			mide.queue_free()
			mide = null
		if i > 0 and tukur:
			Sfx.play("water", yer + on * 3.0, 0.8)
		bat()

	## Geldiği gibi toprağa gömülür
	func bat() -> void:
		adim = 6
		set_physics_process(false)
		var tw := create_tween()
		tw.tween_property(govde, "scale", Vector3.ONE * OLCEK, 0.25)
		tw.tween_interval(0.45)
		tw.tween_property(govde, "global_position", yer + Vector3.DOWN * DERIN, 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(queue_free)

	func _exit_tree() -> void:                       # sahne kapanırsa kimse görünmez ya da havada kalmasın
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if e != null and is_instance_valid(e) and e.is_inside_tree():
				cikar(e, v[1])
