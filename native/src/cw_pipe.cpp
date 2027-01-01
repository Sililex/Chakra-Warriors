#include "cw_pipe.h"
#include <godot_cpp/core/class_db.hpp>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

using namespace godot;

void CwPipe::_bind_methods() {
	ClassDB::bind_method(D_METHOD("open", "path"), &CwPipe::open);
	ClassDB::bind_method(D_METHOD("is_open"), &CwPipe::is_open);
	ClassDB::bind_method(D_METHOD("write", "data"), &CwPipe::write);
	ClassDB::bind_method(D_METHOD("read"), &CwPipe::read);
	ClassDB::bind_method(D_METHOD("close"), &CwPipe::close);
}

CwPipe::~CwPipe() { close(); }

bool CwPipe::is_open() const { return h != nullptr; }

#ifdef _WIN32
bool CwPipe::open(const String &path) {
	close();
	// SECURITY_IDENTIFICATION: hattın karşı ucu oyuncunun kimliğine bürünemesin
	HANDLE f = CreateFileW((LPCWSTR)path.wide_string().get_data(), GENERIC_READ | GENERIC_WRITE, 0, nullptr, OPEN_EXISTING,
			SECURITY_SQOS_PRESENT | SECURITY_IDENTIFICATION, nullptr);
	if (f == INVALID_HANDLE_VALUE) return false;
	DWORD mode = PIPE_READMODE_BYTE | PIPE_NOWAIT;
	if (!SetNamedPipeHandleState(f, &mode, nullptr, nullptr)) {
		CloseHandle(f);
		return false;
	}
	h = f;
	return true;
}

bool CwPipe::write(const PackedByteArray &data) {
	if (!h) return false;
	DWORD n = 0;
	if (!WriteFile((HANDLE)h, data.ptr(), (DWORD)data.size(), &n, nullptr) || n != (DWORD)data.size()) {
		close();
		return false;
	}
	return true;
}

PackedByteArray CwPipe::read() {
	PackedByteArray out;
	if (!h) return out;
	DWORD avail = 0;
	if (!PeekNamedPipe((HANDLE)h, nullptr, 0, nullptr, &avail, nullptr)) {
		close();
		return out;
	}
	if (avail == 0) return out;
	out.resize(avail);
	DWORD n = 0;
	if (!ReadFile((HANDLE)h, out.ptrw(), avail, &n, nullptr)) n = 0;
	out.resize(n);
	return out;
}

void CwPipe::close() {
	if (h) CloseHandle((HANDLE)h);
	h = nullptr;
}
#else
bool CwPipe::open(const String &path) { return false; }
bool CwPipe::write(const PackedByteArray &data) { return false; }
PackedByteArray CwPipe::read() { return PackedByteArray(); }
void CwPipe::close() {}
#endif
