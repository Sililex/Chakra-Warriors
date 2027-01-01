#pragma once
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>
#include <godot_cpp/variant/string.hpp>

namespace godot {
// Windows adlandırılmış hat (named pipe) istemcisi, hiç bekletmez. FileAccess bu hatları açamıyor (düzenli dosya değil).
// Kullanan: scripts/core/discord_presence.gd
class CwPipe : public RefCounted {
	GDCLASS(CwPipe, RefCounted)
	void *h = nullptr;
protected:
	static void _bind_methods();
public:
	~CwPipe();
	bool open(const String &path);
	bool is_open() const;
	bool write(const PackedByteArray &data);   // tamamı yazılamazsa hat kapanır
	PackedByteArray read();                    // o an bekleyen baytlar (yoksa boş); karşı taraf kapattıysa hat kapanır
	void close();
};
}
