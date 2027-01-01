"""Oyundaki prosedürel silah kodunu (GDScript MB çağrıları) Python'da birebir çalıştırmak için küçük Godot taklidi.
Vector2/3, Basis, Transform3D, Color, MB (işlem kaydı), Loft.tube. gd2py.py çevirisi bu adları kullanır."""
import math
import numpy as np

TAU = math.tau
PI = math.pi
INF = float("inf")


# ------------------------------------------------------------------ yardımcı işlevler
def deg_to_rad(d): return math.radians(d)
def rad_to_deg(r): return math.degrees(r)
def lerpf(a, b, t): return a + (b - a) * t
def lerp(a, b, t):
    if hasattr(a, "lerp"):
        return a.lerp(b, t)
    return a + (b - a) * t
def clampf(x, a, b): return max(a, min(b, x))
def clampi(x, a, b): return int(max(a, min(b, x)))
def clamp(x, a, b): return max(a, min(b, x))
def maxf(*a): return max(a)
def minf(*a): return min(a)
def maxi(*a): return int(max(a))
def mini(*a): return int(min(a))
def absf(x): return abs(x)
def absi(x): return abs(int(x))
def signf(x): return (x > 0) - (x < 0)
def sign(x): return (x > 0) - (x < 0)
def sqrt(x): return math.sqrt(max(0.0, x))
def sin(x): return math.sin(x)
def cos(x): return math.cos(x)
def tan(x): return math.tan(x)
def atan2(a, b): return math.atan2(a, b)
def atan(x): return math.atan(x)
def asin(x): return math.asin(max(-1.0, min(1.0, x)))
def acos(x): return math.acos(max(-1.0, min(1.0, x)))
def pow(a, b): return math.pow(a, b) if a >= 0 or float(b).is_integer() else -math.pow(-a, b)
def fmod(a, b): return math.fmod(a, b)
def fposmod(a, b): return a % b
def posmod(a, b): return int(a) % int(b)
def floor(x): return math.floor(x)
def floorf(x): return float(math.floor(x))
def ceil(x): return math.ceil(x)
def ceilf(x): return float(math.ceil(x))
def roundf(x): return float(round(x))
def exp(x): return math.exp(x)
def smoothstep(a, b, x):
    t = clampf((x - a) / (b - a), 0.0, 1.0) if b != a else 0.0
    return t * t * (3 - 2 * t)
def ease(x, c): return x
def is_equal_approx(a, b): return abs(a - b) < 1e-5
def wrapf(x, a, b): return a + (x - a) % (b - a)
def snappedf(x, s): return round(x / s) * s if s else x
def remap(v, a, b, c, d): return c + (v - a) * (d - c) / (b - a)
def G_it(n):
    return range(int(n)) if isinstance(n, (int, float)) else n


class GDict(dict):
    def has(self, k): return k in self
    def erase(self, k): self.pop(k, None)


_weapon_cache = GDict()


class GArr(list):
    def size(self): return len(self)
    def append_array(self, o): self.extend(o)
    def is_empty(self): return len(self) == 0
    def duplicate(self, deep=False): return GArr(self)
    def back(self): return self[-1]
    def front(self): return self[0]
    def resize(self, n):
        while len(self) < n:
            self.append(0)
        del self[n:]
    def push_back(self, x): self.append(x)
    def has(self, x): return x in self
    def fill(self, v):
        for i in range(len(self)):
            self[i] = v
    def reversed(self): return GArr(self[::-1])


# ------------------------------------------------------------------ vektörler
class Vector2:
    __slots__ = ("x", "y")

    def __init__(self, x=0.0, y=0.0):
        if isinstance(x, Vector2):
            x, y = x.x, x.y
        self.x = float(x); self.y = float(y)

    def __add__(s, o): return Vector2(s.x + o.x, s.y + o.y)
    def __sub__(s, o): return Vector2(s.x - o.x, s.y - o.y)
    def __mul__(s, o):
        if isinstance(o, Vector2):
            return Vector2(s.x * o.x, s.y * o.y)
        return Vector2(s.x * o, s.y * o)
    __rmul__ = __mul__
    def __truediv__(s, o):
        if isinstance(o, Vector2):
            return Vector2(s.x / o.x, s.y / o.y)
        return Vector2(s.x / o, s.y / o)
    def __neg__(s): return Vector2(-s.x, -s.y)
    def __getitem__(s, i): return (s.x, s.y)[i]
    def __iter__(s): return iter((s.x, s.y))
    def __len__(s): return 2
    def __eq__(s, o): return isinstance(o, Vector2) and s.x == o.x and s.y == o.y
    def __hash__(s): return hash((s.x, s.y))
    def length(s): return math.hypot(s.x, s.y)
    def length_squared(s): return s.x * s.x + s.y * s.y
    def normalized(s):
        L = s.length()
        return Vector2(s.x / L, s.y / L) if L > 1e-12 else Vector2()
    def dot(s, o): return s.x * o.x + s.y * o.y
    def cross(s, o): return s.x * o.y - s.y * o.x
    def angle(s): return math.atan2(s.y, s.x)
    def angle_to_point(s, o): return math.atan2(o.y - s.y, o.x - s.x)
    def orthogonal(s): return Vector2(s.y, -s.x)
    def rotated(s, a):
        c, n = math.cos(a), math.sin(a)
        return Vector2(s.x * c - s.y * n, s.x * n + s.y * c)
    def lerp(s, o, t): return Vector2(s.x + (o.x - s.x) * t, s.y + (o.y - s.y) * t)
    def distance_to(s, o): return (s - o).length()
    def abs(s): return Vector2(abs(s.x), abs(s.y))
    @staticmethod
    def from_angle(a): return Vector2(math.cos(a), math.sin(a))
    def cubic_interpolate(s, b, pre, post, t):
        t2 = t * t; t3 = t2 * t
        f = lambda p0, p1, p2, p3: 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
        return Vector2(f(pre.x, s.x, b.x, post.x), f(pre.y, s.y, b.y, post.y))


class Vector3:
    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        if isinstance(x, Vector3):
            x, y, z = x.x, x.y, x.z
        self.x = float(x); self.y = float(y); self.z = float(z)

    def __add__(s, o): return Vector3(s.x + o.x, s.y + o.y, s.z + o.z)
    def __sub__(s, o): return Vector3(s.x - o.x, s.y - o.y, s.z - o.z)
    def __mul__(s, o):
        if isinstance(o, Vector3):
            return Vector3(s.x * o.x, s.y * o.y, s.z * o.z)
        return Vector3(s.x * o, s.y * o, s.z * o)
    __rmul__ = __mul__
    def __truediv__(s, o):
        if isinstance(o, Vector3):
            return Vector3(s.x / o.x, s.y / o.y, s.z / o.z)
        return Vector3(s.x / o, s.y / o, s.z / o)
    def __neg__(s): return Vector3(-s.x, -s.y, -s.z)
    def __getitem__(s, i): return (s.x, s.y, s.z)[i]
    def __iter__(s): return iter((s.x, s.y, s.z))
    def __len__(s): return 3
    def __eq__(s, o): return isinstance(o, Vector3) and s.x == o.x and s.y == o.y and s.z == o.z
    def __hash__(s): return hash((s.x, s.y, s.z))
    def np(s): return np.array([s.x, s.y, s.z])
    def length(s): return math.sqrt(s.x * s.x + s.y * s.y + s.z * s.z)
    def length_squared(s): return s.x * s.x + s.y * s.y + s.z * s.z
    def normalized(s):
        L = s.length()
        return Vector3(s.x / L, s.y / L, s.z / L) if L > 1e-12 else Vector3()
    def dot(s, o): return s.x * o.x + s.y * o.y + s.z * o.z
    def cross(s, o): return Vector3(s.y * o.z - s.z * o.y, s.z * o.x - s.x * o.z, s.x * o.y - s.y * o.x)
    def lerp(s, o, t): return s + (o - s) * t
    def distance_to(s, o): return (s - o).length()
    def distance_squared_to(s, o): return (s - o).length_squared()
    def abs(s): return Vector3(abs(s.x), abs(s.y), abs(s.z))
    def angle_to(s, o):
        d = s.length() * o.length()
        return math.acos(max(-1.0, min(1.0, s.dot(o) / d))) if d > 1e-12 else 0.0
    def rotated(s, axis, ang): return Basis(axis, ang) * s
    def slide(s, n): return s - n * s.dot(n)
    def project(s, n): return n * (s.dot(n) / n.length_squared())
    def cubic_interpolate(s, b, pre, post, t):
        return Vector3(*[0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
                         for p0, p1, p2, p3 in zip(pre, s, b, post)])
    def slerp(s, o, t): return s.lerp(o, t)
    def is_zero_approx(s): return s.length() < 1e-5


Vector2.ZERO = Vector2(); Vector2.ONE = Vector2(1, 1); Vector2.UP = Vector2(0, -1); Vector2.DOWN = Vector2(0, 1)
Vector2.RIGHT = Vector2(1, 0); Vector2.LEFT = Vector2(-1, 0)
Vector3.ZERO = Vector3(); Vector3.ONE = Vector3(1, 1, 1); Vector3.UP = Vector3(0, 1, 0); Vector3.DOWN = Vector3(0, -1, 0)
Vector3.RIGHT = Vector3(1, 0, 0); Vector3.LEFT = Vector3(-1, 0, 0); Vector3.FORWARD = Vector3(0, 0, -1); Vector3.BACK = Vector3(0, 0, 1)


def _v3(a): return Vector3(float(a[0]), float(a[1]), float(a[2]))


class Basis:
    def __init__(self, a=None, b=None, c=None):
        if a is None:
            self.m = np.eye(3)
        elif isinstance(a, Basis):
            self.m = a.m.copy()
        elif c is not None:                       # sütunlar
            self.m = np.array([[a.x, b.x, c.x], [a.y, b.y, c.y], [a.z, b.z, c.z]], dtype=float)
        elif isinstance(a, Vector3) and b is not None and not isinstance(b, Vector3):   # eksen, açı
            ax = a.normalized(); t = float(b)
            x, y, z = ax.x, ax.y, ax.z
            C, S = math.cos(t), math.sin(t); C1 = 1 - C
            self.m = np.array([[C + x * x * C1, x * y * C1 - z * S, x * z * C1 + y * S],
                               [y * x * C1 + z * S, C + y * y * C1, y * z * C1 - x * S],
                               [z * x * C1 - y * S, z * y * C1 + x * S, C + z * z * C1]])
        else:
            self.m = np.eye(3)

    @property
    def x(self): return _v3(self.m[:, 0])
    @property
    def y(self): return _v3(self.m[:, 1])
    @property
    def z(self): return _v3(self.m[:, 2])

    def __mul__(s, o):
        if isinstance(o, Basis):
            r = Basis(); r.m = s.m @ o.m; return r
        if isinstance(o, Vector3):
            return _v3(s.m @ o.np())
        if isinstance(o, Transform3D):
            return Transform3D(s, Vector3()) * o
        r = Basis(); r.m = s.m * o; return r

    def inverse(s): r = Basis(); r.m = np.linalg.inv(s.m); return r
    def transposed(s): r = Basis(); r.m = s.m.T.copy(); return r
    def orthonormalized(s):
        q, _ = np.linalg.qr(s.m); r = Basis(); r.m = q * np.sign(np.diag(_))[None, :]; return r
    def scaled(s, v): r = Basis(); r.m = np.diag([v.x, v.y, v.z]) @ s.m; return r
    def scaled_local(s, v): r = Basis(); r.m = s.m @ np.diag([v.x, v.y, v.z]); return r
    def rotated(s, axis, ang): return Basis(axis, ang) * s
    def get_scale(s): return Vector3(*np.linalg.norm(s.m, axis=0))
    def determinant(s): return float(np.linalg.det(s.m))

    @staticmethod
    def from_scale(v): r = Basis(); r.m = np.diag([v.x, v.y, v.z]).astype(float); return r

    @staticmethod
    def from_euler(e, order=2):
        # Godot varsayılanı YXZ: R = Ry * Rx * Rz
        rx = Basis(Vector3(1, 0, 0), e.x); ry = Basis(Vector3(0, 1, 0), e.y); rz = Basis(Vector3(0, 0, 1), e.z)
        return ry * rx * rz

    @staticmethod
    def looking_at(target, up=None, use_model_front=False):
        up = up or Vector3(0, 1, 0)
        v_z = -target.normalized()
        if use_model_front:
            v_z = -v_z
        v_x = up.cross(v_z)
        if v_x.length() < 1e-9:
            v_x = Vector3(1, 0, 0).cross(v_z)
        v_x = v_x.normalized(); v_y = v_z.cross(v_x)
        return Basis(v_x, v_y, v_z)

    def get_euler(s, order=2):
        m = s.m
        # YXZ ayrıştırma
        sy = -m[1, 2]
        x = math.asin(max(-1, min(1, sy)))
        if abs(sy) < 0.9999:
            y = math.atan2(m[0, 2], m[2, 2]); z = math.atan2(m[1, 0], m[1, 1])
        else:
            y = math.atan2(-m[2, 0], m[0, 0]); z = 0.0
        return Vector3(x, y, z)


Basis.IDENTITY = Basis()


class Transform3D:
    def __init__(self, basis=None, origin=None, c=None, d=None):
        if c is not None:      # dört vektör: x, y, z, origin
            self.basis = Basis(basis, origin, c); self.origin = Vector3(d)
            return
        self.basis = Basis(basis) if basis is not None else Basis()
        self.origin = Vector3(origin) if origin is not None else Vector3()

    def __mul__(s, o):
        if isinstance(o, Transform3D):
            return Transform3D(s.basis * o.basis, s.basis * o.origin + s.origin)
        if isinstance(o, Vector3):
            return s.basis * o + s.origin
        raise TypeError(o)

    def inverse(s):
        bi = s.basis.inverse()
        return Transform3D(bi, -(bi * s.origin))
    affine_inverse = inverse
    def translated(s, v): return Transform3D(s.basis, s.origin + v)
    def translated_local(s, v): return Transform3D(s.basis, s.origin + s.basis * v)
    def rotated(s, axis, ang): return Transform3D(Basis(axis, ang), Vector3()) * s
    def rotated_local(s, axis, ang): return s * Transform3D(Basis(axis, ang), Vector3())
    def scaled(s, v): return Transform3D(Basis.from_scale(v), Vector3()) * s
    def scaled_local(s, v): return s * Transform3D(Basis.from_scale(v), Vector3())
    def looking_at(s, target, up=None): return Transform3D(Basis.looking_at(target - s.origin, up), s.origin)

    def mat4(s):
        M = np.eye(4); M[:3, :3] = s.basis.m; M[:3, 3] = [s.origin.x, s.origin.y, s.origin.z]; return M


Transform3D.IDENTITY = Transform3D()


class Color:
    __slots__ = ("r", "g", "b", "a")

    def __init__(self, r=0.0, g=0.0, b=0.0, a=1.0):
        if isinstance(r, Color):
            r, g, b, a = r.r, r.g, r.b, r.a
        elif isinstance(r, str):
            h = r.lstrip("#"); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        self.r = float(r); self.g = float(g); self.b = float(b); self.a = float(a)

    def darkened(s, k): return Color(s.r * (1 - k), s.g * (1 - k), s.b * (1 - k), s.a)
    def lightened(s, k): return Color(s.r + (1 - s.r) * k, s.g + (1 - s.g) * k, s.b + (1 - s.b) * k, s.a)
    def lerp(s, o, t): return Color(s.r + (o.r - s.r) * t, s.g + (o.g - s.g) * t, s.b + (o.b - s.b) * t, s.a + (o.a - s.a) * t)
    def __mul__(s, o):
        if isinstance(o, Color):
            return Color(s.r * o.r, s.g * o.g, s.b * o.b, s.a * o.a)
        return Color(s.r * o, s.g * o, s.b * o, s.a * o)
    def __add__(s, o): return Color(s.r + o.r, s.g + o.g, s.b + o.b, s.a + o.a)
    def __getitem__(s, i): return (s.r, s.g, s.b, s.a)[i]
    def rgb(s): return (s.r, s.g, s.b)
    @staticmethod
    def from_hsv(h, sa, v, a=1.0):
        import colorsys
        r, g, b = colorsys.hsv_to_rgb(h % 1.0, sa, v); return Color(r, g, b, a)
    @property
    def v(s): return max(s.r, s.g, s.b)
    @property
    def s(s):
        mx = max(s.r, s.g, s.b); mn = min(s.r, s.g, s.b); return 0.0 if mx <= 0 else (mx - mn) / mx
    @property
    def h(s):
        import colorsys
        return colorsys.rgb_to_hsv(s.r, s.g, s.b)[0]


for _n, _c in {"WHITE": (1, 1, 1), "BLACK": (0, 0, 0), "RED": (1, 0, 0), "GREEN": (0, 1, 0), "BLUE": (0, 0, 1), "GRAY": (0.75, 0.75, 0.75),
               "YELLOW": (1, 1, 0), "ORANGE": (1, 0.65, 0), "DIM_GRAY": (0.41, 0.41, 0.41), "DARK_GRAY": (0.66, 0.66, 0.66),
               "TRANSPARENT": (1, 1, 1)}.items():
    setattr(Color, _n, Color(*_c))


# ------------------------------------------------------------------ MB: işlem kaydı
class MB:
    @classmethod
    def new(cls):
        return cls()

    def __init__(self):
        self.ops = []
        self.verts = GArr(); self.normals = GArr(); self.colors = GArr(); self.uvs = GArr(); self.idx = GArr()

    def add(self, kind, pos, size, col, rot=None, seg=8):
        rot = rot or Vector3()
        b = Basis.from_euler(Vector3(math.radians(rot.x), math.radians(rot.y), math.radians(rot.z)))
        self.ops.append(("prim", kind, Transform3D(b * Basis.from_scale(size), pos), Color(col), int(seg), (pos, size, rot)))

    def add_grad(self, kind, pos, size, top, bottom, rot=None, seg=8):
        self.add(kind, pos, size, top.lerp(bottom, 0.5), rot, seg)

    def add_xf(self, kind, xf, col, seg=8):
        self.ops.append(("prim", kind, Transform3D(xf.basis, xf.origin), Color(col), int(seg), None))

    def add_bevel(self, c, size, b, col, bas=None):
        bas = bas or Basis()
        self.ops.append(("prim", "box", Transform3D(bas * Basis.from_scale(size), c), Color(col), 8, None))

    def add_soft(self, c, size, r, col, bas=None, seg=1):
        self.add_bevel(c, size, r, col, bas)

    def add_slab(self, outline, thick, col, xf=None, thick_fn=None, side_col=None):
        self.ops.append(("slab", [Vector2(p) for p in outline], float(thick), Color(col), xf or Transform3D(),
                         thick_fn, Color(side_col) if side_col is not None else None))

    def add_mesh(self, other, xf=None):
        self.ops.append(("mesh", other, xf or Transform3D()))

    def add_arrays(self, a, xf, col):
        if isinstance(a, tuple) and a and a[0] == "ST":
            st = a[1]; base = len(self.verts)
            for p in st.v:
                self.verts.append(xf * p); self.colors.append(Color(col)); self.normals.append(Vector3()); self.uvs.append(Vector2())
            for i in (st.ii if st.ii else range(len(st.v))):
                self.idx.append(base + i)

    def is_empty(self):
        return not self.ops and not self.idx

    def surface_set_material(self, *a): pass
    def get_surface_count(self): return 1
    def commit(self, *a): return self

    def build(self, mat=None):
        return self

    @staticmethod
    def hole(outline, c, r, seg=16):
        best = min(range(len(outline)), key=lambda i: outline[i].distance_to(c))
        p0 = outline[best]
        a0 = (p0 - c).angle()
        area = sum(outline[i].x * outline[(i + 1) % len(outline)].y - outline[(i + 1) % len(outline)].x * outline[i].y
                   for i in range(len(outline)))
        dirn = -1.0 if area > 0 else 1.0
        out = GArr(outline[:best + 1])
        for k in range(seg + 1):
            a = a0 + dirn * TAU * k / float(seg)
            out.append(c + Vector2(math.cos(a), math.sin(a)) * r)
        out.append(p0 + (c - p0).normalized().orthogonal() * 0.0005)
        out.extend(outline[best + 1:])
        return out


class Quaternion:
    def __init__(self, a=None, b=None, c=None, d=None):
        if isinstance(a, Vector3) and b is not None and not isinstance(b, Vector3):
            self.basis = Basis(a, b)
        elif isinstance(a, Vector3) and isinstance(b, Vector3):     # a'dan b'ye
            ax = a.cross(b); L = ax.length()
            self.basis = Basis(ax / L, a.angle_to(b)) if L > 1e-9 else Basis()
        elif isinstance(a, Basis):
            self.basis = Basis(a)
        else:
            self.basis = Basis()
    def __mul__(s, o):
        if isinstance(o, Quaternion):
            q = Quaternion(); q.basis = s.basis * o.basis; return q
        return s.basis * o
    def normalized(s): return s
    def slerp(s, o, t): return o if t > 0.5 else s


Quaternion.IDENTITY = Quaternion()


_basis_init = Basis.__init__
def _basis_init2(self, a=None, b=None, c=None):
    if isinstance(a, Quaternion):
        self.m = a.basis.m.copy(); return
    _basis_init(self, a, b, c)
Basis.__init__ = _basis_init2


class RandomNumberGenerator:
    def __init__(self):
        import random
        self.r = random.Random(0); self._seed = 0
    @classmethod
    def new(cls): return cls()
    @property
    def seed(self): return self._seed
    @seed.setter
    def seed(self, v):
        import random
        self._seed = v; self.r = random.Random(v)
    def randf(self): return self.r.random()
    def randf_range(self, a, b): return self.r.uniform(a, b)
    def randi(self): return self.r.getrandbits(31)
    def randi_range(self, a, b): return self.r.randint(int(a), int(b))
    def randfn(self, m=0.0, d=1.0): return self.r.gauss(m, d)


def randf(): import random; return random.random()
def randf_range(a, b): import random; return random.uniform(a, b)
def randi_range(a, b): import random; return random.randint(int(a), int(b))


class Geometry2D:
    @staticmethod
    def is_polygon_clockwise(pg):
        a = sum(pg[i].x * pg[(i + 1) % len(pg)].y - pg[(i + 1) % len(pg)].x * pg[i].y for i in range(len(pg)))
        return a < 0
    @staticmethod
    def merge_polygons(a, b):
        return GArr([GArr(a), GArr(b)])
    @staticmethod
    def triangulate_polygon(pg):
        return GArr()
    @staticmethod
    def offset_polygon(pg, d, *a):
        return GArr([GArr(pg)])


class _Loft:
    def tube(self, mb, pts, rad, col, seg=16, sub=4, cap_a=True, cap_b=True, col_fn=None, up=None, *a):
        cols = [Color(c) for c in col] if isinstance(col, (list, tuple)) else Color(col)
        mb.ops.append(("tube", [Vector3(p) for p in pts], [r if isinstance(r, Vector2) else float(r) for r in rad], cols,
                       int(seg), int(sub), cap_a, cap_b))

    def toon(self, *a, **k): return None
    def toon_color(self, *a, **k): return None


class _LazyFx:
    def g(self, name): return _Loft()


LazyFx = _LazyFx()
Loft = _Loft()


class _Stub:
    """Malzeme / gölgelendirici gibi görüntüyle ilgisiz nesneler: her şeyi yutar."""
    def __init__(self, *a, **k): pass
    @classmethod
    def new(cls, *a, **k): return cls()
    def __getattr__(self, n): return _Stub()
    def __setattr__(self, n, v): pass
    def __call__(self, *a, **k): return _Stub()
    def __bool__(self): return True


ShaderMaterial = Shader = StandardMaterial3D = ORMMaterial3D = BaseMaterial3D = ImageTexture = Image = Gradient = GradientTexture2D = _Stub


def load(*a, **k): return _Stub()
def preload(*a, **k): return _Stub()
ArrayMesh = MeshInstance3D = Node3D = OmniLight3D = _Stub


class Mesh:
    PRIMITIVE_TRIANGLES = 3


class SurfaceTool:
    """Kayıt: add_vertex sırası üçgen listesi; commit(hedef MB) ham üçgen olarak ekler (renk son set_color ya da kâğıt)."""
    CUSTOM_RGBA_FLOAT = 0

    def __init__(self):
        self.v = []; self.c = []; self.col = Color(0.86, 0.85, 0.83); self.ii = []

    @classmethod
    def new(cls): return cls()
    def begin(self, *a): pass
    def set_normal(self, *a): pass
    def set_uv(self, *a): pass
    def set_uv2(self, *a): pass
    def set_custom(self, *a): pass
    def set_custom_format(self, *a): pass
    def set_smooth_group(self, *a): pass
    def set_material(self, *a): pass
    def set_color(self, c): self.col = Color(c)
    def add_vertex(self, p): self.v.append(Vector3(p)); self.c.append(self.col)
    def add_index(self, i): self.ii.append(int(i))
    def generate_normals(self, *a): pass
    def generate_tangents(self, *a): pass
    def index(self): pass
    def commit_to_arrays(self):
        return ("ST", self)

    def commit(self, target=None, *a):
        tgt = target if isinstance(target, MB) else MB()
        base = len(tgt.verts)
        for p, c in zip(self.v, self.c):
            tgt.verts.append(p); tgt.colors.append(c); tgt.normals.append(Vector3()); tgt.uvs.append(Vector2())
        idx = self.ii if self.ii else list(range(len(self.v)))
        for i in idx:
            tgt.idx.append(base + i)
        return tgt


class ResourceLoader:
    """Oyun artık önce Blender glb'sini yüklüyor; çeviride hep prosedürel kola düşülsün."""
    @staticmethod
    def exists(*a): return False
    @staticmethod
    def load_threaded_get_status(*a): return 0
