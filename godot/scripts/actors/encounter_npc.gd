class_name EncounterNPC
extends QuestNPC
## Yol karşılaşması NPC'si (Encounters doğurur): konuşunca karşılaşmanın kendi diyaloğunu açar.

var on_talk: Callable
## Bu kişiyle iş bitti (ödül verildi / olay kapandı): konuşması bir daha açılmaz, yalnız `line` söylenir.
## Ödül veren her konuşma önce claim() ile hakkını alır; yoksa aynı kişiyle konuştukça ödül tekrar veriliyordu.
var closed := false


## Ödül hakkı: yalnız ilk çağrıda true
func claim(after_line := "") -> bool:
	if closed:
		return false
	close(after_line)
	return true


func close(after_line := "") -> void:
	closed = true
	if after_line != "":
		line = after_line
	elif line == "":
		line = "Yolun açık olsun, ninja."


func talk() -> void:
	if Game.player:
		var to = Game.player.global_position - global_position
		facing = atan2(-to.x, -to.z)
		model.rotation.y = facing
	if mode != "cower":
		model.play("talk", 0.2)
	if on_talk.is_valid() and not closed:
		on_talk.call(self)
	elif line != "":
		Hud.dialog(display, line, [])
