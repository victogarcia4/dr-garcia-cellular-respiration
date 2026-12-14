import os
import sys
import json
import time
import subprocess
import functools
import imageio_ffmpeg
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
from models import *
os.chdir(Path(__file__).resolve().parent)
sc = json.loads(Path('cache/scenes.json').read_text())
preview = 'render' not in sys.argv
W = 960 if preview and 'bench' not in sys.argv else 1920
H = W*9//16
fps = 24
gl.init(W, H)
mit = mito()
env = environment()
f1, rotor, I, III, IV = complexes()
bilayer = lipids()
iso = enzyme('1U0F', '588bbb')
synth = enzyme('1CTS', '46a99b')


def step(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def drawgroup(group, *args):
    for o in group:
        o.draw(*args)


def atom(p, r, c, g=0):
    if r > .001:
        atoms.append([*p, r, *c, g])


def carbons(pos, n, s, angle=0, co=0):
    for i in range(n):
        p = pos+gl.rot(angle, angle*.5, .18)@np.array([(i-(n-1)*.5)*s*1.57, (-1)**i*.28*s, 0])
        atom(p, s, gold, .08)
    if co:
        for i in range(10):
            p = pos+np.array([s*(1.5+.47*i), .23*sin(i*1.45), .21*cos(i*1.45)])
            atom(p, s*.66*co, mint if i else white)


def co2(pos, s, t):
    atom(pos, s, gold)
    for m in [-1, 1]:
        atom(pos+gl.rot(t*.5, 0, t)@np.array([m*s*1.55, 0, 0]), s*.87, red)


def atp(pos, s, t, n=3):
    R = gl.rot(t, .5*t, .22)
    for i in range(n):
        atom(pos+R@np.array([s*(1.55*i-.24), s*.32*(-1)**i, 0]), s, color("b899ff"), .44)
    for i in range(9):
        atom(pos+R@np.array([s*(-2.46+1.05*cos(.7*i)), s*sin(.7*i), .08*cos(1.7*i)]), .72*s, mint)


def carrier(p, t):
    for i in range(11):
        atom(p+gl.rot(t)@np.array([.35*cos(i*.58), .35*sin(i*.58), .18*sin(2*i)]), .17, blue)
    atom(p+[0, 0, .3], .22, mint, 1)


def frame(t):
    global atoms
    atoms = []
    k = next((i for i, c in enumerate(sc) if t < c['end']), 8)
    c = sc[min(k, 7)]
    u = t-c['start']
    v = u/(c['end']-c['start'])
    line = sum(t >= l[0] for l in c['lines'][1:])
    gl.begin()
    focus = 0
    ap = .68
    dark = 0
    if k != 8:
        drawgroup(env, (.46*sin(.33*t), .25*cos(.22*t), 0), 1, gl.rot(.09*sin(t*.21), .03*cos(t*.25)))
        drift(t)
    if k in (0, 2, 7):
        if k == 0:
            a = step((u-6)/8)
            T = (3.05-2.5*a, -.18, .36)
            R = gl.rot(-.46+.041*u, -.38+.022*u, .36-.014*u)
            s = .83+.02*u
            dark = 1-a
        elif k == 2:
            s = .89+.39*step(v)
            T = (.72-.7*v, -.12, .5)
            R = gl.rot(.36-.53*v, -.18+.32*v, .12-.22*v)
            for side in [-1, 1]:
                q = step(u/3.3)
                carbons(np.array([-6.9+6*q, side*(.92-.46*q), 1.6-.9*q]), 3, .23-q*.12, u)
        else:
            T = (3.31, -.12, .32)
            s = .91+.04*sin(u*.23)
            R = gl.rot(.36-.027*u, -.2, .32-.012*u)
            dark = 1
            for i in range(6):
                p = np.array([1.25+1.06*i, -.9+2*sin(i*4+u*.31), 2+.3*cos(i+u)])
                if u < 5.5:
                    co2(p, .15*step((5.5-u)/1.2), .4*u+i)
                else:
                    atp(p, .135*step((u-5.5)/1.4), .64*u+i)
        drawgroup(mit, T, s, R)
    elif k in (1, 3, 4):
        a = (u*.23)
        for j in range(5):
            ang = j*2*pi/5+.1*sin(a)
            ob = iso if k == 1 else synth
            ob.draw((6.6*cos(ang), 4.5*sin(ang), -2.65+.61*sin(j+a)), .062, gl.rot(a+j, j*.3))
        if k == 1:
            spread = step((u-9)/4)
            straight = step((u-5)/3.8)
            for i in range(6):
                side = -1 if i < 3 else 1
                b = pi/3*i
                x = np.array([1.25*cos(b), 1.25*sin(b), .48*cos(b*3)])
                y = np.array([.93*(i-2.5)+side*1.05*spread, .23*(-1)**i+.48*side*spread, .12*sin(i+a)])
                p = gl.rot(.42*sin(a), .35*cos(a), .2*sin(a))@((1-straight)*x+straight*y)
                atom(p, .69-.16*straight, gold, .12)
            for i in [-1, 1]:
                q = (u-4.5)/4
                if 0 < q < 1:
                    atp(np.array([i*(5-4*step(q)), 2.2-q*1.4, .6]), .2*sin(pi*q)**.5, u*.8)
                if u > 14:
                    q = step((u-14)/2)
                    for j in [-1, 1]:
                        atp(np.array([i*(2.27+j*.99), -2.12*q+.1*sin(u+i), 1]), .163*q, u*.49+j)
                if u > 18.4:
                    carrier(np.array([i*(2.7+sin(u)*.23), .4+1.6*step((u-18.4)/2), .55]), u)
        if k == 3:
            q = step((u-1.3)/3.9)
            join = step((u-5.6)/3.5)
            for j in [-1, 1]:
                p = np.array([-1.15+.3*sin(a), j*1.22, .2*cos(a)])
                carbons(p, 2, .47, .18*sin(u), join)
                co2(p+[-1.17-q*2.25, q*j*.58, .12], .47-q*.16, q*1.7*j)
                if u > 10.6:
                    carrier(np.array([2.28+1.65*step((u-10.6)/3), j*1.24, .2]), a)
        if k == 4:
            q = step((u-.8)/4.48)
            cycle = step((u-8.23)/6.67)
            angle = cycle*pi*2
            p = np.array([2.22*sin(angle), 1.57*cos(angle)-1.21*(1-cycle), .56*sin(2*angle)])
            synth.draw((.26, -.48, -2.88), .053, gl.rot(a*.72))
            for i in range(6):
                x = np.array([.72*(i-2.5), .15*(-1)**i, 0])
                if i < 2:
                    x[0] -= 3*(1-q)
                else:
                    x[0] += 1.05*(1-q)
                if i >= 4:
                    r = step((u-9.4-(5-i)*1.88)/1.56)
                    origin = np.array([2.78*sin(step((9.4-(8.23)+(5-i)*1.88)/6.67)*2*pi), 0., .88])
                    if r > 0:
                        co2((1-r)*(p+x)+r*np.array([4.8, (i-4.5)*2.5, 1]
                                                   ), .43*(1-.36*r)*step((16-u)/1.32), u*.54)
                        continue
                atom(p+gl.rot(.26*sin(a), a, .16)@x, .45, gold, .12)
            if u > 15:
                for i in range(6):
                    carrier(np.array([(i-2.5)*1.28, -1.35-.24*cos(i+a), .9]), a+i)
    elif k in (5, 6):
        Y = .27 if k == 5 else 1.38
        R = gl.rot(.094*sin(u*.24), .035*cos(u*.27))
        bilayer.draw((0, Y, 0), 1, R)
        if k == 5:
            for j, (ob, x) in enumerate([(I, -3.95), (III, .36), (IV, 3.72)]):
                ob.draw((x, Y, .72), .0215, R)
                for b in range(3):
                    r = (u*.55+b/3+j*.19) % 1
                    if u > 6+j:
                        atom([x+.17*sin(6*r), -1.5+4.43*r, 2.95], .111 *
                             min(1, sin(pi*r)*3), color("ff9a15"), .86)
            for i in range(3):
                r = (u*.201+i/3) % 1
                atom([-5.4+9.7*r, -1.73*(1-step(r*4))+.27+.24*sin(10*r), 3.17], .151, color("00ffd6"), .91)
            if u > 16.9:
                q = step((u-18.45)/2.52)
                for i in [-1, 1]:
                    pos = np.array([4.44+(.25+.69*q)*i, -1.03-q*.47, 2.1])
                    atom(pos, .33, red)
                    for m in [-1, 1]:
                        atom(pos+[m*.31, -.27, 0], q*.21, white)
        else:
            R = gl.rot(.54-.042*u)
            for x, z in [(-6, -4.7), (6, -5.8), (0, 1.08)]:
                f1.draw((x, Y, z), .022, R)
                rotor.draw((x, Y, z), .022, R@gl.rot(-max(0, u-3)*2.35))
            if u > 3:
                for i in range(4):
                    q = (u*.57+i/4) % 1
                    atom([-.56+.34*sin(q*pi), 3.52-q*3.57, 1.93], .122 *
                         min(1, sin(pi*q)*4), color("ff9a15"), .86)
            if u > 11.6:
                r = step((u-11.6)/2.8)
                if u < 14.4:
                    atp(np.array([-4.3+3*r, -1.2, 2.12]), .2, .34, 2)
                    atom([-3.2+2.5*r, -2.26+r*.78, 2.12], .195, color("b899ff"), .6)
                else:
                    atp(np.array([.78+3.6*step((u-14.4)/3.5), -1.43+.22*sin(u), 2.16]), .24, .49*sin(u))
        for i in range(46):
            if k == 5 and i > 3+max(0, u-6)*4:
                continue
            atom([6.54*sin(i*4.81+.049*u), Y+1.24+.051*(i % 21)+.18*sin(i+u),
                 1.42*cos(i*4)], .066+.022*(i % 3), color("ff9a15"), .86)
    gl.show(atoms)
    label(k, line)
    fade = step(min(u, c['end']-t)/.38) if k < 8 else step(min(t-c['end'], c['end']+4-t)/.48)
    return gl.end(focus, ap, fade, dark)


last = None


def label(k, line):
    global last
    if last == (k, line):
        return
    last = k, line
    im = Image.new('RGBA', (1920, 1080))
    d = ImageDraw.Draw(im)

    def txt(x, y, s, size=46, col='#ffffff', bold=True, anchor='lm'):
        f = ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf', size)
        d.text((x+2, y+3), s, font=f, fill='#071827', anchor=anchor, stroke_width=3, stroke_fill='#071827')
        d.text((x, y), s, font=f, fill=col, anchor=anchor)

    def tag(x, y, s, col='#ffffff', size=34):
        f = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', size)
        width = d.textlength(s, font=f)+44
        d.rounded_rectangle((x-width/2, y-33, x+width/2, y+33), 14, '#071827ed')
        txt(x, y-2, s, size, col, True, 'mm')
    teal = '#83f6de'
    tan = '#ffd288'
    if k == 8:
        im.paste('#05233e', (0, 0, 1920, 1080))
        logo = Image.open('../app/assets/lsc-north-harris.png').convert('RGBA')
        logo.thumbnail((290, 220))
        d.rectangle((960-logo.width//2-52, 108, 960+logo.width//2+52, 212+logo.height), 'white')
        im.alpha_composite(logo, (960-logo.width//2, 160))
        pic = ImageOps.fit(Image.open(
            '../app/assets/author-victor-garcia.png').convert('RGB'), (161, 161), centering=(.5, .25))
        mask = Image.new('L', pic.size)
        ImageDraw.Draw(mask).ellipse((0, 0, 160, 160), 255)
        d.ellipse((389, 527, 561, 699), '#C7EAFB')
        im.paste(pic, (395, 533), mask)
        txt(590, 498, 'CREATED BY', 30, tan)
        txt(590, 574, 'Dr. Victor Garcia Martinez, MSN-FNP, RN', 50)
        txt(590, 651, 'Associate Professor', 41, teal, False)
        txt(590, 710, 'Lone Star College-North Harris', 41, 'white', False)
        txt(960, 926, 'Narration   /   Kokoro · af_heart       •       Molecular models   /   RCSB PDB',
            31, '#C7EAFB', False, 'mm')
    elif k in (0, 7) and not (k == 0 and line == 2):
        d.rectangle((111, 308, 185, 314), teal)
        txt(110, 365, 'CELLULAR METABOLISM' if k == 0 else 'PER GLUCOSE  /  HUMAN CELL', 33, teal)
        if k == 0:
            txt(105, 480, 'Cellular', 110)
            txt(105, 596, 'respiration', 110)
            txt(111, 727, 'From glucose to ATP', 48, tan, False)
        else:
            txt(105, 498, ['6 CO₂', 'ATP synthase', '30–32 ATP', '30–32 ATP'][line], 91)
            txt(111, 616, ['Oxygen is reduced to water.', 'The gradient drives ATP production.',
                'Typical total yield', 'Energy for muscle contraction'][line], 42, tan, False)
    else:
        txt(84, 77, f'0{k+1}   /   '+sc[k]['loc'].upper(), 30, teal)
        txt(80, 147, sc[k]['title'], 63)
        info = [
            ['', '', 'Track carbon first, then electrons'],
            ['Glucose   ·   6 carbons', '2 ATP invested', '2 pyruvates   ·   3 carbons each',
                '4 ATP made   −   2 invested   =   2 net ATP', 'Net gain   /   2 ATP   +   2 NADH'],
            ['Pyruvate enters the matrix', 'Cristae   /   folds of the inner membrane',
             'Matrix   /   fluid inside the inner membrane'],
            ['2 pyruvates   →   2 CO₂ released', 'Acetyl group   +   coenzyme A   →   acetyl CoA',
             '2 acetyl CoA   +   2 NADH   +   2 CO₂'],
            ['Acetyl group (2C)   +   oxaloacetate (4C)', 'Citrate   ·   6 carbons',
             '2 CO₂ released per turn   •   4C acceptor regenerated', 'Two turns   /   6 NADH   +   2 FADH₂   +   2 ATP equivalents'],
            ['NADH and FADH₂ supply electrons', 'Electron transfer powers proton pumping',
                'H⁺ moves out of the matrix', 'O₂   +   4 electrons   +   4 H⁺   →   2 H₂O'],
            ['High proton concentration above the membrane', 'H⁺ flows back into the matrix',
                'Rotation changes the catalytic sites', 'ADP   +   phosphate   →   ATP']
        ][k][line]
        tag(960, 865, info, tan, 39)
        if k in (1, 3, 4):
            tag(1644, 92, 'Gold sphere  =  carbon', tan, 30)
        if k in (5, 6):
            tag(1560, 79, 'Intermembrane space', size=32)
            tag(276, 777, 'Matrix', size=32)
            if k == 5:
                tag(1190, 152, 'H⁺  protons', tan, 30)
                tag(1465, 152, 'Electrons', teal, 30)
            else:
                tag(1700, 764, 'H⁺  protons', tan, 30)
        if k == 2 and line == 1:
            tag(1492, 269, 'Cristae', size=33)
        if k == 2 and line == 2:
            tag(1030, 542, 'Matrix', size=33)
    if W != 1920:
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    gl.overlay.write(im.tobytes())


def still(t):
    im = Image.frombytes('RGBA', (W, H), frame(t)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
    im.save(f'cache/test{t}.jpg', quality=92)


if __name__ == '__main__':
    start = time.time()
    if preview:
        for t in [3, 12, 17, 33, 43, 56, 73, 82, 102, 109, 119, 129, 144, 153]:
            still(t)
        if 'bench' in sys.argv:
            for j in range(90):
                frame([2, 19, 99][j//30]+(j % 30)/24)
        print(time.time()-start)
    else:
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        total = round((sc[-1]['end']+4)*fps)
        pipe = subprocess.Popen([exe, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(
            fps), '-i', '-', '-vf', 'vflip,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-threads', '5', 'cache/clean.mp4'], stdin=subprocess.PIPE)
        for i in range(total):
            pipe.stdin.write(frame(i/fps))
            if i % 96 == 0:
                print(i, total, round(time.time()-start, 1), flush=True)
        pipe.stdin.close()
        assert pipe.wait() == 0
