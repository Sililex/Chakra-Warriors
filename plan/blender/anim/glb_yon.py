"""Hareket glb'sinin iskeletini oyundaki bedenlerle ayni yone (+Z) cevirir.
Kok (Root) kemiginin durusu ve varsa kendi izleri birlikte yarim tur doner; alttaki kemikler degismez.
Yalniz kalcayi dondurmek YANLIS: govde kameraya doner. Hic dondurmemek de YANLIS: diz ve govde egimi ters olur.
Tekrar calistirmak zararsiz (zaten +Z ise dokunmaz). Kullanim: python glb_yon.py dosya.glb"""
import json, struct, sys


def cevir(yol):
    b = open(yol, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    bn = struct.unpack("<I", b[20 + n:24 + n])[0]
    veri = bytearray(b[28 + n:28 + n + bn])
    N = j["nodes"]
    r = next(i for i, x in enumerate(N) if x.get("name") == "Root")
    if abs(N[r].get("rotation", [0, 0, 0, 1])[1]) > 0.9:
        print("YON zaten +Z")
        return False
    don = lambda q: [q[2], q[3], -q[0], -q[1]]   # (0,1,0,0) * q
    kon = lambda v: [-v[0], v[1], -v[2]]
    N[r]["rotation"] = don(N[r].get("rotation", [0, 0, 0, 1]))
    if "translation" in N[r]:
        N[r]["translation"] = kon(N[r]["translation"])
    yapildi = set()
    for a in j["animations"]:
        for c in a["channels"]:
            p = c["target"]["path"]
            if c["target"].get("node") != r or p == "scale":
                continue
            ai = a["samplers"][c["sampler"]]["output"]
            if ai in yapildi:
                continue
            yapildi.add(ai)
            A = j["accessors"][ai]
            v = j["bufferViews"][A["bufferView"]]
            assert A["componentType"] == 5126
            k = 4 if p == "rotation" else 3
            o = v.get("byteOffset", 0) + A.get("byteOffset", 0)
            s = v.get("byteStride", 4 * k)
            for i in range(A["count"]):
                q = struct.unpack_from("<%df" % k, veri, o + i * s)
                struct.pack_into("<%df" % k, veri, o + i * s, *(don(q) if k == 4 else kon(q)))
            for m in ("min", "max"):
                A.pop(m, None)
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    open(yol, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(veri)) + struct.pack("<II", len(js), 0x4E4F534A) + js
                          + struct.pack("<II", len(veri), 0x004E4942) + bytes(veri))
    print("YON +Z yapildi, kok izi", len(yapildi))
    return True


if __name__ == "__main__":
    cevir(sys.argv[1])
