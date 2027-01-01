extends Builder
## Yalnız kayıt tutan kurucu (2026-12-23): etkileşim noktası, kukla, ders / oyun yeri gibi KALICI kayıtlar normal çalışır, görünüş ve
## çarpışma hiç üretilmez. Blender'dan kurulan köylerin hikâye yapıları (akademi, hastane, talim alanı, kule, karargâh) için: eski
## kod yapımı görünüşleri her açılışta ~6 sn üretilip köye yaklaşınca olduğu gibi siliniyordu (villages_bl.gd reskin).


func box(_p: Vector3, _size: Vector3, _col: Color, _yaw := 0.0, _collide := true, _rot := Vector3.ZERO) -> void:
	pass


func cyl(_p: Vector3, _d: float, _h: float, _col: Color, _collide := true, _seg := 16, _top := -1.0) -> void:
	pass


func cone(_p: Vector3, _d: float, _h: float, _col: Color, _seg := 16, _collide := false) -> void:
	pass


func sphere(_p: Vector3, _size: Vector3, _col: Color, _seg := 12, _collide := false) -> void:
	pass


func disc(_p: Vector3, _d: float, _thick: float, _col: Color, _yaw := 0.0, _seg := 16) -> void:
	pass


func dome(_p: Vector3, _d: float, _h: float, _col: Color, _seg := 16) -> void:
	pass


func roof(_p: Vector3, _size: Vector3, _col: Color, _yaw := 0.0) -> void:
	pass


func boulder(_p: Vector3, _size: Vector3, _col: Color, _variant := 0, _collide := true, _yaw := 0.0) -> void:
	pass


func frustum(_p: Vector3, _d: float, _h: float, _col: Color, _collide := true, _seg := 16) -> void:
	pass


func kanji(_p: Vector3, _text: String, _size: float, _col: Color, _yaw := 0.0) -> void:
	pass


func pack_mesh(_m: Mesh, _p: Vector3, _yaw_deg := 0.0, _scale := 1.0, _dist := 1.0, _trunk_col := true) -> void:
	pass


func prop(_kind: String, _p: Vector3, _yaw_deg := 0.0, _height := 0.0, _collide := 0.0) -> bool:
	return true


func lantern(_x: float, _n: float, _h := 3.2) -> void:
	pass   # köyün fener ışıkları kendi modellerinden gelir (suna_bl.gd: eski ışıklar süzülür)


func add_solid(_center: Vector3, _hx: float, _hz: float, _ang: float) -> void:
	pass


func _collide(_center: Vector3, _size: Vector3, _yaw_deg: float, _rot := Vector3.ZERO) -> void:
	pass


func _collide_cyl(_center: Vector3, _r: float, _h: float) -> void:
	pass


func finish() -> void:
	if is_instance_valid(body) and body.get_parent() == null:
		body.free()
