class_name YilanIni
extends RefCounted
## Nukegara no Ana (Dökülmüş Deri Kuyusu): yılan yolunun yer altı ini. Taş, çini, deriler ve eşya tek Blender modeli (plan/blender/yilan_ini);
## burada yalnız mum alevleri, ışık, usta ve etkileşim noktaları var. Doğru kapının mumları hava akımıyla kapıya doğru yatar, yanlışınki dik yanar.
const IC := "res://assets/world_bl/yilan_ini/yi_ic.glb"
const KAY := 4.0   # model bu kadar öne alınır: giriş noktası kuyunun ortasına gelsin
const ODA := {"kuyu": [0.0, 8.0, 6.5, 13.0], "kavsak": [0.0, 27.0, 6.0, 5.0], "cikmaz": [-20.0, 31.0, 4.5, 9.0], "sarnic": [0.0, 47.0, 7.5, 5.5],
	"tabak": [21.0, 33.0, 7.0, 5.0], "kavsak2": [21.0, 52.0, 5.0, 4.6], "kor": [36.0, 57.0, 4.0, 3.6], "atolye": [3.0, 70.0, 10.5, 7.0]}
const YOL := [["kuyu", "kavsak", true], ["kavsak", "cikmaz", false], ["kavsak", "sarnic", false], ["kavsak", "tabak", true],
	["tabak", "kavsak2", true], ["kavsak2", "kor", false], ["kavsak2", "atolye", true]]
const ALEV := """shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
instance uniform vec3 yat = vec3(0.0);
instance uniform float faz = 0.0;
varying float h;
void vertex() {
	h = clamp(VERTEX.y + 0.5, 0.0, 1.0);
	float t = TIME * 7.0 + faz;
	VERTEX.xz *= 1.0 - 0.85 * h * h;
	VERTEX += yat * h * h * (1.0 + 0.12 * sin(t));
	VERTEX.x += 0.10 * h * h * sin(t * 1.3) * (1.0 - min(length(yat), 0.7));
	VERTEX.y += 0.06 * h * sin(t * 1.9);
}
void fragment() { ALBEDO = mix(vec3(0.95, 0.88, 1.0), vec3(0.48, 0.16, 1.0), smoothstep(0.25, 1.0, h)) * 1.7; }"""


## Kapının ağzı: [nokta, içeri yön] (plan/blender/yilan_ini/ini.py agiz ile aynı hesap)
static func agiz(a: String, b: String) -> Array:
	var p := Vector2(ODA[a][0], ODA[a][1])
	var d := Vector2(ODA[b][0], ODA[b][1]) - p
	var boy := d.length()
	d /= boy
	var r := float(ODA[a][2]) - 0.1
	return [p + d * r + Vector2(-d.y, d.x) * 1.1 * sin(r / boy * TAU), d]


static func kur(it: Interiors) -> void:
	var n: Node3D = (load(IC) as PackedScene).instantiate()
	it.room.add_child(n)
	n.global_position = it.origin + Vector3(0, 0, KAY)
	it.act(0, 3.4 - KAY, 3.4, "exit", "[F] Yukarı tırman")   # içeri girince yazı hemen görünsün: 1,6 m iken çıkış yeri belli olmuyordu
	# derindeki iki merdiven: çıkmak için bütün yol geri yürünmez (2026-12-31 oyuncu bildirimi)
	for c in [["cikmaz", Vector2(-2.6, 2.0), 2.4], ["atolye", Vector2(-2.6, -7.0), 2.1]]:
		var od: Array = ODA[c[0]]
		var q := Vector2(od[0], od[1]) + (c[1] as Vector2)
		var md: Node3D = (load("res://assets/world_bl/konoha2/k2_esya_merdiven.glb") as PackedScene).instantiate()
		it.room.add_child(md)
		md.global_position = it.L(q.x, 0.0, q.y - KAY)
		md.scale = Vector3.ONE * float(c[2])
		var ay := OmniLight3D.new()   # yukarıdan sızan ışık: karanlıkta merdiven uzaktan seçilsin
		ay.light_color = Color(0.72, 0.84, 1.0)
		ay.light_energy = 1.6
		ay.omni_range = 6.5
		it.room.add_child(ay)
		ay.global_position = it.L(q.x, 4.2, q.y - KAY).lerp(it.L(od[0], 4.2, od[1] - KAY), 0.3)
		it.act(q.x, q.y - KAY, 3.0, "exit", "[F] Yukarı tırman")
	var sh := Shader.new()
	sh.code = Game.sh(ALEV)
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var top := SphereMesh.new()
	top.radius = 0.5
	top.height = 1.0
	top.radial_segments = 10
	top.rings = 8
	top.material = mat
	for y in YOL:
		var g := agiz(y[0], y[1])
		var d: Vector2 = g[1]
		for s in [-1.0, 1.0]:
			var q: Vector2 = g[0] + Vector2(-d.y, d.x) * s * 2.55 - d * 0.55
			var m := MeshInstance3D.new()
			m.mesh = top
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			it.room.add_child(m)
			m.global_position = it.L(q.x, 1.94, q.y - KAY)
			m.scale = Vector3(0.13, 0.42, 0.13)
			if y[2]:   # yerel ölçek ince: yatış x/z'de büyütülür
				var kapi: Vector2 = Vector2(-d.y, d.x) * -s * 0.95 + d * 0.3   # açıklığa doğru: karşıdan bakınca da görünür
				m.set_instance_shader_parameter("yat", Vector3(kapi.x * 3.0, -0.30, -kapi.y * 3.0))
			m.set_instance_shader_parameter("faz", q.x * 1.7 + q.y)
		var o: Vector2 = g[0] - d * 0.9
		it.lamp(o.x, 2.5, o.y - KAY, Color(0.90, 0.82, 1.0), 2.0, 9.5, false)
	for ad in ODA:
		var o: Array = ODA[ad]
		var derin: bool = ad in ["kuyu", "cikmaz"]   # tepesi açık kuyular: soğuk gün ışığı
		it.lamp(o[0], minf(o[3] - 0.8, 6.5), o[1] - KAY, Color(0.74, 0.68, 1.0) if derin else Color(0.90, 0.80, 1.0), 3.0 if derin else (4.2 if ad == "sarnic" else 2.6), float(o[2]) * 2.1, ad == "atolye")
	it.lamp(3.0, 3.0, 72.6 - KAY, Color(0.93, 0.88, 1.0), 2.0, 9.0, false)
	var yv = load("res://scripts/world/ini_yilanlari.gd").new()
	it.room.add_child(yv)
	yv.kur(it.L(ODA["sarnic"][0], 0.0, ODA["sarnic"][1] + 0.8 - KAY))
	var pid := String(it.door.get("path", "yilan"))
	LazyFx.g("IniLab").kur(it)
	if LegendPaths.sahip():   # in artık oyuncunun: ustanın sediri yatak, notları masada
		LazyFx.g("EvEsya").kur(it, "in_esya")
		it.act(3.0, 75.4 - KAY, 1.8, "bed", "[F] Uyu (sabaha kadar, kaydet)")
		it.act(3.0, 72.2 - KAY, 2.0, "path_mentor", "[F] Dikicinin notlarına bak", {"path": pid})
		return
	var M: Dictionary = LegendPaths.usta()
	it.person("keeper", 3.0, 75.0 - KAY, 0.0, "%s\n%s" % [M["name"], M["title"]], ["Dikiş acele sevmez.", "Eski derini kapıda bırak, burada işine yaramaz."], {"look_extra": M["look"], "y": 0.38})
	if not LegendPaths.st_of("yilan").has("yuz"):
		_sakal_bekle(it)
	it.act(3.0, 72.2 - KAY, 2.4, "path_mentor", "[F] %s ile konuş" % String(M["title"]), {"path": pid})


## Deri değiştirme: gövdeden soyulan pullu şeritler savrulup yere serilir, orada birkaç saniye kalır (hazır efekt yok)
static func soyun(e: Node3D) -> void:
	var ana := e.get_tree().current_scene
	for i in 14:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for k in 6:   # kıvrık şerit: ortası kemik, kenarı mor
			var y0 := k * 0.16
			var y1 := y0 + 0.15
			var g0 := 0.13 * (1.0 - absf(k - 2.5) / 4.0)
			var z0 := 0.10 * sin(k * 1.1)
			var z1 := 0.10 * sin((k + 1) * 1.1)
			for s in [-1.0, 1.0]:
				for v in [Vector3(0, y0, z0), Vector3(s * g0, y0, z0 + 0.03), Vector3(s * g0 * 0.7, y1, z1 + 0.03), Vector3(0, y0, z0), Vector3(s * g0 * 0.7, y1, z1 + 0.03), Vector3(0, y1, z1)]:
					st.set_color(Color(0.85, 0.84, 0.88) if absf(v.x) < 0.01 else Color(0.36, 0.26, 0.48))
					st.add_vertex(v)
		st.generate_normals()
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		m.metallic_specular = 0.15
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.roughness = 0.9
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		n.material_override = m
		ana.add_child(n)
		var a := TAU * i / 14.0
		var d := Vector3(cos(a), 0, sin(a))
		n.global_position = e.global_position + d * 0.25 + Vector3.UP * (0.3 + 0.09 * i)
		n.rotation = Vector3(0, -a + PI * 0.5, 0)
		var son := e.global_position + d * (1.0 + 0.13 * (i % 5))
		son.y = Game.ground_height(son.x, son.z) + 0.05
		var tw := n.create_tween().set_parallel()
		tw.tween_property(n, "global_position", son, 0.55 + 0.03 * i).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_property(n, "rotation:x", -PI * 0.5, 0.55 + 0.03 * i)
		tw.chain().tween_interval(6.0)
		tw.chain().tween_property(n, "scale", Vector3.ONE * 0.01, 0.6)
		tw.chain().tween_callback(n.queue_free)


## Sesshin'in örgülü sakalı (plan/blender/yilan_ini/yilan.py): baş kemiğine, çene ucuna bağlanır (model önü +Z)
static func sakal_tak(m: CharacterModel) -> void:
	if m == null or m.skel == null or m.skel.find_bone("Head") < 0 or m.has_meta("yi_sakal"):
		return
	m.set_meta("yi_sakal", true)
	var bas: Vector3 = m._grest(m.skel.find_bone("Head")).origin
	var ba := m._attach("Head", Transform3D(Basis.IDENTITY, bas + SAKAL_YER))
	ba.get_child(0).add_child((load("res://assets/world_bl/yilan_ini/yi_sakal.glb") as PackedScene).instantiate())


const SAKAL_YER := Vector3(0, -0.018, 0.078)


## İçerideki kişiler giriş kararırken sırayla kurulur: usta gelince sakalı takılır
static func _sakal_bekle(it: Interiors) -> void:
	for k in 60:
		await it.get_tree().create_timer(0.1).timeout
		if not is_instance_valid(it):
			return
		for n in it.npcs:
			if is_instance_valid(n) and n.model and String(n.display_override).begins_with("Kuchinawa"):
				sakal_tak(n.model)
				return
