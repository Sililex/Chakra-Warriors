extends Node3D
## Myōboku'nun iki yaşlı bilgesi (Fukasaku, Shima): omuzda oturan Blender modeli (plan/blender/yasli_kurbaga/). Duruşlar: "ufle" (nefes alıp
## ağızdan üfler, 0.5. sn), "idle" (döngü), "sarki" (döngü). Başka teknikler de aynı yerden kullanır: tak(pj, c, "shima", "idle").
## Omuz kemiğinin yerini izler, yönü kullanıcının baktığı yöndür (koşarken yatmaz, kumaşa gömülmez).

const DIR := "res://assets/chars/kuchiyose/yasli_kurbaga/"
const AGIZ := Vector3(0, 0.33, -0.22)   # ağzın yeri (modelin kendi ölçüsünde)

static var _malz := {}

var sahip: Node3D
var yan := 1.0
var ap: AnimationPlayer


static func tak(pj: Node, c: Node3D, kim: String, klip := "idle") -> Node3D:
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.skel == null:
		return null
	var k = load("res://scripts/combat/fx/yasli_kurbaga.gd").new()
	k.sahip = c
	k.yan = -1.0 if kim == "fukasaku" else 1.0
	var n: Node3D = (load(DIR + kim + ".glb") as PackedScene).instantiate()
	k.add_child(n)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			if not _malz.has(kim):
				var sm := ShaderMaterial.new()
				sm.shader = load("res://shaders/beast.gdshader")
				sm.set_shader_parameter("clean", true)
				sm.set_shader_parameter("sat_fix", 0.72)
				sm.set_shader_parameter("shadow_tint", Color(0.8, 0.77, 0.85))
				sm.set_shader_parameter("use_tint", true)
				sm.set_shader_parameter("use_tex", true)
				sm.set_shader_parameter("tex", mi.mesh.surface_get_material(i).albedo_texture)
				_malz[kim] = sm
			mi.set_surface_override_material(i, _malz[kim])
	k.ap = n.find_children("*", "AnimationPlayer", true, false)[0]
	if klip != "ufle":
		k.ap.get_animation(klip).loop_mode = Animation.LOOP_LINEAR
	k.ap.play(klip)
	pj.get_tree().current_scene.add_child(k)
	k._process(0.0)
	k.scale = Vector3.ONE * 0.05
	k.create_tween().tween_property(k, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return k


func agiz() -> Vector3:
	return global_transform * AGIZ


func _process(_dt: float) -> void:
	if not is_instance_valid(sahip) or sahip.get("model") == null or not is_instance_valid(sahip.model):
		queue_free()
		return
	var sk: Skeleton3D = sahip.model.skel
	var i := sk.find_bone("RightUpperArm" if yan < 0.0 else "LeftUpperArm")
	var b := sk.find_bone("Neck")
	var kol: Vector3 = sk.global_transform * sk.get_bone_global_pose(i).origin
	var boyun: Vector3 = sk.global_transform * sk.get_bone_global_pose(b).origin
	var yer := kol.lerp(boyun, 0.12)
	yer.y = maxf(kol.y, lerpf(kol.y, boyun.y, 0.3)) + 0.05
	var s := scale
	global_transform = Transform3D(Basis.looking_at(sahip.face_dir(), Vector3.UP), yer)
	scale = s


func git() -> void:
	var tw := create_tween()
	tw.tween_property(self, "scale", Vector3.ONE * 0.02, 0.14)
	tw.tween_callback(queue_free)
