import numpy as np
import gemmi
import requests
from pathlib import Path
import optics as gl
from math import pi, sin, cos
rng = np.random.default_rng(27)


def color(h):
    return np.array(list(bytes.fromhex(h)))/255


gold = color('ffae39')
red = color('fd5141')
white = color('d4ecff')
blue = color('339ec9')
mint = color('39edc4')


def cloud(p, r, c, g=0):
    n = len(p)
    return np.column_stack((p, np.broadcast_to(r, n), np.broadcast_to(c, (n, 3)), np.broadcast_to(g, n)))


def sheet(p, c):
    a, b = p.shape[:2]
    n = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    n /= np.maximum(1e-7, np.linalg.norm(n, axis=2)[:, :, None])
    ids = np.arange(a*b).reshape(a, b)[:-1, :-1].ravel()[:, None]+np.array([0, 1, b, b, 1, b+1])
    return gl.Object(np.column_stack((p.reshape(-1, 3), n.reshape(-1, 3), np.broadcast_to(c, p.shape).reshape(-1, 3))), ids)


def mito():
    # Elliptic perimeter with hairpin invaginations, extruded into a cutaway bowl
    out = []
    for outer in [1, 0]:
        a, t = np.meshgrid(np.linspace(0, 2*pi, 1200), np.linspace(-.08, pi/2, 90))
        x = (5.32+.23*outer)*np.cos(a)
        y = (2.03+.22*outer)*np.sin(a)
        if not outer:
            X = x.copy()
            for side in [-1, 1]:
                for i in range(8):
                    center = -4.52+i*1.21+(side+1)*.32
                    v = (X-center-.11*np.sin(t*6+i*2))/rng.uniform(.215, .294)
                    d = np.exp(-v**4)*np.clip(side*y*2, 0, 1)*rng.uniform(.74, 1.19)*np.abs(y)
                    y -= d*side
                    x += d*(.05*np.sin(5*t+i)+.045*np.sin(d*3+i))
        x *= np.cos(t)
        y *= np.cos(t)
        z = -(2.05+.23*outer)*np.sin(t)
        y += .26*np.cos(x*1.01)+.035*np.sin(x*6+z*4)+.036*np.sin(z*9-x*2)
        z += .05*np.sin(3*y+x)+.025*np.sin(13*x+4*y)
        x += .04*np.sin(6*y+4*z)
        p = np.stack((x, y, z), axis=-1)
        c = color('b55437' if outer else 'dd6a35')
        out.append(sheet(p, c))
        # rounded edges along the plane of section
        top = p[0]
        normal = np.gradient(top, axis=0)
        normal[:, 2] = 0
        normal = normal[:, [1, 0, 2]]*[1, -1, 1]
        normal /= np.maximum(.0001, np.linalg.norm(normal, axis=1)[:, None])
        b = np.linspace(0, 2*pi, 15)[:, None, None]
        out.append(sheet(top[None, :, :]+(.092 if outer else .078)*(normal[None, :, :]
                   * np.cos(b)+[0, 0, 1]*np.sin(b)), color('ffa967' if not outer else 'f38458')))
        ix = rng.choice(p[:-14].reshape(-1, 3), size=6000 if outer else 14000)
        out.append(gl.Object(cloud(ix, rng.uniform(.014, .054, len(ix)),
                   c*rng.uniform(.72, 1.25, (len(ix), 1)))))
    return out


def structure(code):
    path = Path('cache/'+code+'.cif.gz')
    if not path.exists():
        res = requests.get('https://files.rcsb.org/download/'+code+'.cif.gz', timeout=60)
        res.raise_for_status()
        path.write_bytes(res.content)
    s = gemmi.read_structure(str(path))
    return [(c.name, np.array([list(r['CA'][0].pos) for r in c if 'CA' in r])) for c in s[0] if any('CA' in r for r in c)]


def complexes():
    sets = [[] for i in range(5)]
    for id, chains in [('5FIJ', structure('5FIJ')), ('5GUP', structure('5GUP'))]:
        for j, (name, p) in enumerate(chains):
            if id == '5FIJ':
                k = int(name in list('GHIJKLMNOPQ'))
                tint = ('ff9640' if k else ('4fbdc8' if name in list('ABC')
                        else 'a0ded9' if name in list('DEF') else '977aba'))
                p = (p-[213, 215, 145])[:, [0, 2, 1]]*[1, -1, 1]
            else:
                k = 2 if j < 44 else (3 if j < 68 else 4)
                tint = ['4caab5', 'ac88ce', 'e49a69'][k-2]
                p = (p-[[268, 217, 242], [224, 289, 242], [313, 343, 251]][k-2])[:, [0, 2, 1]]*[1, -1, 1]
                if k == 2:
                    p = p@gl.rot(.72).T
            sets[k].append(cloud(p, 3.65, color(tint)*rng.uniform(.79, 1.15)
                           * rng.uniform(.85, 1.1, (len(p), 1))))
    return [gl.Object(np.concatenate(group)) for group in sets]


def enzyme(id, c):
    p = np.concatenate([a for n, a in structure(id)])
    return gl.Object(cloud(p-p.mean(0), 4.3, color(c)*rng.uniform(.71, 1.22, (len(p), 1))))


def lipids():
    arr = []
    for sign in [-1, 1]:
        x, z = np.meshgrid(np.arange(-15, 15, .25), np.arange(-11, 1, .24))
        x = x.ravel()+rng.normal(0, .04, x.size)
        z = z.ravel()+rng.normal(0, .038, z.size)
        n = len(x)
        y = .08*np.sin(x*1.12+z*.6)+.11*np.sin(.42*x)+rng.normal(0, .035, n)
        arr.append(cloud(np.stack((x, y+sign*.62, z), 1), rng.uniform(.118, .16, n),
                   color('428a9f')*rng.uniform(.7, 1.35, (n, 1))))
        for i in range(6):
            mask = z > .28
            arr.append(cloud(np.stack((x+.043*np.sin(i*.9+x*12), y+sign*(.51-i*.095), z), 1)
                       [mask], .088, color('b9895d')*rng.uniform(.65, 1, (sum(mask), 1))))
    return gl.Object(np.concatenate(arr))


def environment():
    objs = []
    # distant tangled cytoskeletal filaments and granular protein aggregates
    for i in range(32):
        t, a = np.meshgrid(np.linspace(-19, 19, 180), np.linspace(0, 2*pi, 14))
        r = rng.uniform(.05, .56)
        y = rng.uniform(-8, 8)+np.sin(t*.68+i)*.5+t*rng.normal()*.32
        z = rng.uniform(-13, -6)+np.cos(t*.5)*.57
        p = np.stack((t, y+np.sin(a)*r, z+np.cos(a)*r), -1)
        objs.append(sheet(p, color(['427381', 'a05b58', '56b8ac'][i % 3])))
    arr = []
    for i in range(190):
        p = rng.normal(0, rng.uniform(.12, .61), (80, 3))+rng.uniform([-16, -9, -14], [16, 9, -5])
        arr.append(cloud(p, rng.uniform(.045, .24, len(p)), color(
            ['40899f', '6cabaf', '977ba9', 'a67650'][i % 4])))
    objs.append(gl.Object(np.concatenate(arr)))
    return objs


dust = rng.uniform([-11, -6, -8], [11, 6, 8], (1550, 3))
dustdata = cloud(dust, rng.lognormal(-4.18, .51, len(dust)).clip(0, .047),
                 rng.uniform(.22, .85, (len(dust), 1))*white, .29)


def drift(t):
    dustdata[:, :3] = dust+.32*np.sin(dust*3+t*.44)+.04*np.cos(t*1.6+dust*4)
    gl.show(dustdata)
