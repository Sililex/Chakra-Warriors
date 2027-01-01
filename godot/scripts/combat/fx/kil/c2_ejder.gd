extends Node3D
## Kil ejder modeli (plan/blender/deidara/c2_ejder.py; kendi tasarımımız): beyaz kil ejder, iskeletli, 60 kare/sn klipler:
## fly (kanat çırpma 1.2 sn), glide (süzülme), dive (kanatlar katlı dalış), spit (ağızdan güdümlü ejder: 0.4. sn tükürür),
## kus (mayın kusma: 0.5. sn'den sonra 0.3 sn'de bir, 6 kez), dogus (kil topundan açılış), idle.
## Bu düğüm yalnız modeli taşır ve oynatır; tekniklerin (Shī Tsū, Kibaku Jirai, Bakuretsu Hiryū, Hikō) işi kendi kodlarında.
## Boya: dokudaki beyaz kil + iki tonlu ışık (gölge mavimsi gri); "kizar" patlamadan önce kilin içinden
## yarıklar boyunca turuncu-beyaz ışık; "sonum" kil ufalanıp dağılır (kesik kenar sıcak).

const YOL := "res://assets/chars/kil/c2_ejder/c2_ejder.glb"
const YOL_FUZE := "res://assets/chars/kil/c2_fuze/c2_fuze.glb"   # aynı tasarım, az üçgen (ağızdan çıkan güdümlü ejder)
const DONGU := ["fly", "glide", "dive", "idle"]
const BOY := 20.0   # ölçek 1'de burundan kuyruk ucuna metre
const MAYIN_YOL := "res://assets/chars/kil/kil_mayin/kil_mayin.glb"

const SH := """
shader_type spatial;
render_mode cull_back, diffuse_toon, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec3 golge : source_color = vec3(0.50, 0.52, 0.60);
instance uniform float kizar = 0.0;
instance uniform float sonum = 0.0;
varying vec3 yp;
float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() { yp = VERTEX; }
void fragment() {
	float d = n3(yp * 1.7) * 0.65 + n3(yp * 4.3) * 0.35;
	if (sonum > 0.001 && d < sonum * 1.05) { discard; }
	vec3 c = texture(tex, UV).rgb;
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	c *= mix(0.62, 1.0, smoothstep(0.05, 0.42, ndv));   // siluet kenarı koyulaşır (çizgi gibi; gökyüzüne karışmasın)
	float cr = abs(n3(yp * 1.1 + vec3(3.1)) - 0.5);
	float w = 0.012 + 0.05 * kizar;
	float yarik = kizar * (1.0 - smoothstep(w * 0.25, w, cr));
	ALBEDO = mix(c, vec3(1.0, 0.82, 0.62), kizar * 0.25);
	vec3 e = yarik * mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.96, 0.85), yarik) * 5.0 + kizar * kizar * vec3(1.0, 0.55, 0.25) * 0.6;
	float kenar = (sonum > 0.001) ? 1.0 - smoothstep(0.0, 0.05, d - sonum * 1.05) : 0.0;
	EMISSION = e + kenar * vec3(1.0, 0.62, 0.30) * 2.5;
	ROUGHNESS = 0.95;
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float l2 = smoothstep(0.0, 0.12, ndl) * smoothstep(0.1, 0.6, ATTENUATION);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR * mix(golge, vec3(1.0), l2) / PI;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * l2 * ATTENUATION * 0.5 / PI;
	}
}
"""

static var _mat := {}
static var _sh: Shader

var ap: AnimationPlayer
var sk: Skeleton3D
var mis: Array = []
var _bi := {}


## olcek 1 = 20 m. klip: başlangıç klibi. fuze: az üçgenli küçük ejder
static func yap(olcek := 1.0, klip := "fly", fuze := false) -> Node3D:
	return yap_yol(YOL_FUZE if fuze else YOL, olcek, klip)


## başka kil yaratığı modeli (aynı kil boyası, aynı klip / kemik / kızarma düzeni): kil kuşu vb.
static func yap_yol(yol: String, olcek := 1.0, klip := "fly") -> Node3D:
	var e: Node3D = load("res://scripts/combat/fx/kil/c2_ejder.gd").new()
	var n: Node3D = (load(yol) as PackedScene).instantiate()
	e.add_child(n)
	e.name = "KilYaratik"
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if not _mat.has(yol):
			if _sh == null:
				_sh = Shader.new()
				_sh.code = Game.sh(SH)
			var m := ShaderMaterial.new()
			m.shader = _sh
			var sm = mi.mesh.surface_get_material(0)
			if sm is BaseMaterial3D:
				m.set_shader_parameter("tex", (sm as BaseMaterial3D).albedo_texture)
			_mat[yol] = m
		for i in mi.mesh.get_surface_count():
			mi.set_surface_override_material(i, _mat[yol])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		e.mis.append(mi)
	var aps := n.find_children("*", "AnimationPlayer", true, false)
	var sks := n.find_children("*", "Skeleton3D", true, false)
	e.ap = aps[0] if not aps.is_empty() else null                                   # iskeletsiz model (C3 bebek) de olur
	e.sk = sks[0] if not sks.is_empty() else null
	e.scale = Vector3.ONE * olcek
	if e.ap:
		for k in DONGU:
			if e.ap.has_animation(k):
				e.ap.get_animation(k).loop_mode = Animation.LOOP_LINEAR
		if e.ap.has_animation(klip):
			e.ap.play(klip)
	return e


## klip geçişi (blend sn), hız çarpanı
func oynat(klip: String, blend := 0.25, hiz := 1.0) -> void:
	if ap and ap.has_animation(klip):
		ap.play(klip, blend, hiz)


## tek seferlik klip bitince döngüye dön
var tek := ""
func bir_kez(klip: String, sonra := "fly", blend := 0.2) -> void:
	if ap == null or not ap.has_animation(klip):
		return
	ap.speed_scale = 1.0
	ap.play(klip, blend)
	tek = klip
	var L: float = ap.get_animation(klip).length
	get_tree().create_timer(maxf(0.05, L - blend)).timeout.connect(func():
		if is_instance_valid(self) and ap.current_animation == klip:
			tek = ""
			ap.play(sonra, blend))


## döngü klibi (uçuş hızına göre fly / glide); tek seferlik klip oynarken dokunmaz
func dongu(klip: String, hiz := 1.0, blend := 0.35) -> void:
	if ap == null or tek != "":
		return
	ap.speed_scale = hiz
	if ap.current_animation != klip:
		ap.play(klip, blend)


func _kemik(ad: String) -> int:
	if not _bi.has(ad):
		_bi[ad] = sk.find_bone(ad) if sk else -1
	return _bi[ad]


## kemiğin dünya dönüşümü (agiz: ağız ucu, binek: başın tepesi, bas, govde, t15: kuyruk ucu)
func kemik(ad: String) -> Transform3D:
	var i := _kemik(ad)
	if i < 0:
		return global_transform
	return sk.global_transform * sk.get_bone_global_pose(i)


## binek: yaratık kullananın modeline bağlıyken her kare çağrılır. "binek" kemiği (sırt / baş tepesi) tam ayakların altında kalır;
## dikey hıza göre burun kalkar / iner, dönüşte yana yatar. gs: dünya ölçeği. v: kullananın hızı
var _bk := {"vy": 0.0, "egim": 0.0, "yat": 0.0, "ya": 0.0}
func binek_izle(gs: float, v: Vector3, dt: float) -> void:
	var ata := get_parent() as Node3D
	if ata == null:
		return
	var hz := clampf(Vector2(v.x, v.z).length() / 20.0, 0.0, 1.0)
	scale = Vector3.ONE * gs / maxf(ata.global_basis.get_scale().x, 0.01)
	var k := minf(1.0, dt * 3.0)
	_bk["vy"] = lerpf(float(_bk["vy"]), v.y, minf(1.0, dt * 4.0))
	_bk["egim"] = lerpf(float(_bk["egim"]), clampf(float(_bk["vy"]) * 0.045, -0.45, 0.35) - 0.06 * hz, k)
	var yaw: float = ata.global_rotation.y
	var dyaw: float = wrapf(yaw - float(_bk["ya"]), -PI, PI)
	_bk["ya"] = yaw
	_bk["yat"] = lerpf(float(_bk["yat"]), clampf(dyaw / maxf(dt, 0.001) * 0.12, -0.5, 0.5), k)
	rotation = Vector3(float(_bk["egim"]), 0.0, float(_bk["yat"]))                # kişi modelinin de yaratığın da önü -Z (PI iken binen ters duruyordu)
	position = Vector3.ZERO
	global_position += ata.global_position - kemik("binek").origin


func agiz() -> Vector3:
	return kemik("agiz").origin


func ileri() -> Vector3:
	return -global_basis.z.normalized()


## 0..1 içten kızarma (Katsu'dan önce)
func kizar(x: float) -> void:
	for m in mis:
		(m as MeshInstance3D).set_instance_shader_parameter("kizar", x)


## 0..1 ufalanıp dağılma
func sonum(x: float) -> void:
	for m in mis:
		(m as MeshInstance3D).set_instance_shader_parameter("sonum", x)


## Kil kara mayını (beyaz kil top, göz ağız delikleri; kendi tasarımımız): from'dan kavisle düşer, to'da yarı gömülür, 2.6 m'ye giren düşmanın
## altında patlar -> patla(yer) (görseli ve hasarı tekniğin kendisi verir). Sayaç yok: kullanan düşer ya da 70 m uzaklaşırsa kil ufalanır.
static func mayin(pj, c: Node3D, from: Vector3, to: Vector3, patla: Callable) -> Node3D:
	var g: Vector3 = pj.gp(to)
	var m: Node3D = (load(MAYIN_YOL) as PackedScene).instantiate()
	pj.get_tree().current_scene.add_child(m)
	m.global_position = from
	m.scale = Vector3.ONE * 0.5
	m.rotation = Vector3(randf_range(-0.4, 0.4), randf() * TAU, 0)
	var kc := [c]
	var km := [m]
	var S := {"son": 0.0, "kur": false, "bak": 0.0}
	var sure := 0.55 + from.distance_to(g) * 0.012
	var tw := m.create_tween()
	tw.tween_method(func(el: float):
		var x: Node3D = VFX.canli(km)
		if x == null:
			return
		var dt: float = el - float(S["son"])
		S["son"] = el
		if el < sure:                                                                       # kavisli düşüş, dönerek
			var u := el / sure
			x.global_position = from.lerp(g, u) + Vector3.UP * 3.0 * sin(PI * u) * (1.0 - u * 0.4)
			x.scale = Vector3.ONE * lerpf(0.5, 1.0, minf(1.0, u * 2.0))
			x.rotation.x += dt * 6.0
			return
		if not S["kur"]:                                                                    # yere oturur, yarı gömülür
			S["kur"] = true
			x.global_position = g + Vector3.UP * 0.12
			x.rotation = Vector3(0.0, x.rotation.y, 0.0)
			x.create_tween().tween_property(x, "global_position", g - Vector3.UP * 0.24, 0.5).set_trans(Tween.TRANS_SINE)
			Sfx.play("pop", g, 0.6, 0.35)
		var y = VFX.canli(kc)
		if not pj.live(y) or y.global_position.distance_to(g) > 70.0:                     # bağ koptu: kil ufalanır
			S["kur"] = false
			x.create_tween().tween_property(x, "scale", Vector3(1.3, 0.05, 1.3), 0.6)
			pj.get_tree().create_timer(0.6).timeout.connect(x.queue_free)
			km.clear()
			return
		S["bak"] = float(S["bak"]) - dt
		if S["bak"] > 0.0:
			return
		S["bak"] = 0.15
		if not pj.enemies_near(y, g, 2.6).is_empty():
			x.queue_free()
			km.clear()
			patla.call(g), 0.0, 900.0, 900.0)
	return m
