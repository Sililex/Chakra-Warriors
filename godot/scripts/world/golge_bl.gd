extends RefCounted
## Köy binalarının gölgesi hafif modelden düşer (2026-12-23): yakındaki binanın ayrıntılı modeli (ortalama 4-10 bin üçgen) dört gölge
## katmanında ayrı ayrı çiziliyordu. Uzak modelin toplu çizimi aynı yerde "yalnız gölge" olarak bir daha konur; örnekler ortak
## olduğundan yıkılan binanın gölgesi de kendiliğinden kalkar. Dış ölçüsü belirgin farklı modelde eski gölge kalır.
const PAY := 0.6


static func uyar(y: Mesh, u: Mesh) -> bool:
	if y == null or u == null:
		return false
	var a := y.get_aabb()
	var b := u.get_aabb()
	var f := (a.position - b.position).abs().max((a.end - b.end).abs())
	return maxf(f.x, maxf(f.y, f.z)) < PAY


static func tak(yakin: MultiMeshInstance3D, uzak: MultiMeshInstance3D, mesafe: float) -> bool:
	if yakin == null or uzak == null or yakin.multimesh.instance_count != uzak.multimesh.instance_count or not uyar(yakin.multimesh.mesh, uzak.multimesh.mesh):
		return false
	yakin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var g := MultiMeshInstance3D.new()
	g.name = "Golge_" + String(uzak.name)
	g.multimesh = uzak.multimesh
	g.set_meta("golge_bl", true)
	g.material_override = uzak.material_override
	g.position = uzak.position
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	g.visibility_range_end = mesafe
	uzak.get_parent().add_child(g)
	return true
