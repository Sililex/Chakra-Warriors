"""Basit BVH okuyucu + ileri kinematik (Blender'sız ölçüm için). Birim: metre (CMU 1 birim = 0.0254*... ölçek bacak boyundan)."""
import numpy as np, math


def _rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'X': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'Y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def load(path):
    L = open(path).read().split('\n')
    joints = []; stack = []; i = 0
    while not L[i].strip().startswith('MOTION'):
        t = L[i].split()
        if t and t[0] in ('ROOT', 'JOINT'):
            j = {'name': t[1], 'parent': stack[-1] if stack else -1}
            joints.append(j); cur = len(joints) - 1
        elif t and t[0] == 'End':
            joints.append({'name': joints[stack[-1]]['name'] + '_end', 'parent': stack[-1], 'ch': []}); cur = len(joints) - 1
        elif t and t[0] == '{':
            stack.append(cur)
        elif t and t[0] == '}':
            stack.pop()
        elif t and t[0] == 'OFFSET':
            joints[cur]['off'] = np.array([float(x) for x in t[1:4]])
        elif t and t[0] == 'CHANNELS':
            joints[cur]['ch'] = t[2:]
        i += 1
    nf = int(L[i + 1].split()[1]); ft = float(L[i + 2].split()[2])
    data = np.array([[float(x) for x in l.split()] for l in L[i + 3:i + 3 + nf] if l.strip()])
    return joints, data, ft


def fk(joints, data):
    """dünya konumları [kare, eklem, 3] (BVH ekseni: Y yukarı)"""
    nf = data.shape[0]; nj = len(joints)
    P = np.zeros((nf, nj, 3)); R = np.zeros((nf, nj, 3, 3))
    for f in range(nf):
        c = 0
        for j, J in enumerate(joints):
            loc = J['off'].copy(); M = np.eye(3)
            for ch in J.get('ch', []):
                v = data[f, c]; c += 1
                if ch.endswith('position'):
                    loc = loc + 0  # aşağıda
                    loc['XYZ'.index(ch[0])] = v + (J['off']['XYZ'.index(ch[0])] if False else 0) if False else loc['XYZ'.index(ch[0])]
                    loc['XYZ'.index(ch[0])] = v
                else:
                    M = M @ _rot(ch[0], v)
            p = J['parent']
            if p < 0:
                P[f, j] = loc; R[f, j] = M
            else:
                P[f, j] = P[f, p] + R[f, p] @ loc; R[f, j] = R[f, p] @ M
    return P


def idx(joints, name):
    return next(i for i, j in enumerate(joints) if j['name'] == name)
