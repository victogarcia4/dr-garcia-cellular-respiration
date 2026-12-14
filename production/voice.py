"""Build the timed English master and study audio. KOKORO_DIR contains Kokoro v1 weights."""
from pathlib import Path
import os
import json
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg
import hashlib
from kokoro_onnx import Kokoro
os.chdir(Path(__file__).resolve().parent)
Path('cache').mkdir(exist_ok=True)
model = Path(os.environ['KOKORO_DIR'])
k = Kokoro(str(model/'kokoro-v1.0.onnx'), str(model/'voices-v1.0.bin'))
voice = 'af_heart'
assert voice in k.get_voices()
scenes = [
    ('Cellular respiration', 'Inside a muscle cell', [
        'Every time a muscle fiber contracts, it spends ATP.',
        'How does a cell turn the energy in one glucose molecule into more ATP?',
        'Follow the carbon atoms, then watch where the electrons go.']),
    ('Glycolysis', 'Cytosol', [
        'In the cytosol, six gold spheres mark the six carbons of glucose.',
        'The cell invests two ATP to get glycolysis started.',
        'A series of reactions splits the sugar and forms two molecules of pyruvate.',
        'Each has three carbons. Four ATP are made, for a net gain of two.',
        'Two molecules of NADH also carry away electrons.']),
    ('Into the mitochondrion', 'Double membrane', [
        'Both pyruvates enter a mitochondrion.',
        'Inside the smooth outer membrane, the inner membrane folds into ridges called cristae.',
        'The fluid enclosed by the inner membrane is the matrix.']),
    ('Pyruvate oxidation', 'Mitochondrial matrix', [
        'In the matrix, each pyruvate loses one carbon as carbon dioxide.',
        'The remaining two-carbon group attaches to coenzyme A, forming acetyl CoA.',
        'That gives us two acetyl groups and two more NADH per glucose.']),
    ('Citric acid cycle', 'Mitochondrial matrix', [
        'One acetyl group joins a four-carbon molecule called oxaloacetate.',
        'Together they form citrate, with six carbons.',
        'As the cycle turns, two carbon dioxide molecules leave, and oxaloacetate is regenerated.',
        'Two turns per glucose yield six NADH, two FADH₂, and the equivalent of two ATP.']),
    ('Electron transport', 'Inner membrane', [
        'Now follow the electrons. NADH and FADH₂ feed them into the respiratory chain.',
        'As electrons move between proteins, the energy released powers proton pumps.',
        'Watch the bright protons move from the matrix into the intermembrane space.',
        'Oxygen accepts the electrons at the end of the chain and combines with protons to form water.']),
    ('ATP synthase', 'Inner membrane', [
        'Protons have built up on one side of the membrane.',
        'As they flow back toward the matrix through ATP synthase, part of the enzyme spins.',
        'That rotation changes the shape of catalytic sites in the head.',
        'The enzyme joins ADP and phosphate, releasing ATP into the matrix.']),
    ('The energy yield', 'One glucose molecule', [
        'Six carbons leave as carbon dioxide. Oxygen ends up in water.',
        'Most of the ATP comes from the proton gradient driving ATP synthase.',
        'In a human cell, the total is typically about 30 to 32 ATP per glucose.',
        'That ATP can now power another muscle contraction.'])]
experiments = [
    'Without oxygen, electrons can no longer leave the chain. Proton pumping stops, and the gradient fades. Converting pyruvate to lactate regenerates NAD plus, so glycolysis can still yield two ATP per glucose.',
    'If protons leak across the membrane, fewer pass through ATP synthase. Electron transport can continue, but more energy escapes as heat and less is captured in ATP.',
    'Blocking ATP synthase prevents protons from returning through its rotor. As the gradient steepens, it becomes harder to pump more protons, so electron transport slows.']


def speak(s):
    for a, b in [('FADH₂', 'F A D H two'), ('NADH', 'N A D H'), ('ADP', 'A D P'), ('ATP', 'A T P'), ('CoA', 'Co A'), ('30 to 32', 'thirty to thirty two')]:
        s = s.replace(a, b)
    file = Path('cache/'+hashlib.sha256((voice+s).encode()).hexdigest()[:14]+'.wav')
    if not file.exists():
        x, sr = k.create(s, voice=voice, lang='en-us', speed=1.02)
        assert sr == 24000
        x = x/max(.01, np.max(abs(x)))*.83
        sf.write(file, x, sr)
    return sf.read(file, dtype='float32')[0]


def stamp(t):
    ms = round(t*1000)
    return f'00:{ms//60000:02}:{ms//1000 % 60:02}.{ms % 1000:03}'


parts = []
cues = []
chapters = []
n = 0


def add(x):
    global n
    parts.append(x)
    n += len(x)


def delay(t): add(np.zeros(int(24000*t), np.float32))


for i, (title, loc, lines) in enumerate(scenes):
    chapter = dict(title=title, loc=loc, start=n/24000, lines=[])
    delay(.65 if i else 1)
    for s in lines:
        start = n/24000
        x = speak(s)
        add(x)
        end = n/24000
        print(round(start, 2), round(end-start, 1), s, flush=True)
        chapter['lines'].append([start, end, s])
        import textwrap
        chunks = textwrap.wrap(s, 42, break_long_words=False)
        if len(chunks) > 2:
            j = min(range(1, len(s)), key=lambda j: abs(j-len(s)/2) if s[j] == ' ' else 999)
            chunks = [s[:j], s[j+1:]]
        else:
            chunks = [s]
        t = start
        for ix, a in enumerate(chunks):
            stop = end+.14 if ix == len(chunks)-1 else start+(end-start)*len(a)/len(s)
            cues.append(f'{stamp(t)} --> {stamp(stop)}\n' +
                        '\n'.join(textwrap.wrap(a, 42, break_long_words=False)))
            t = stop
        delay(.38)
    delay(.52)
    chapter['end'] = n/24000
    chapters.append(chapter)
delay(4)
sf.write('cache/voice.wav', np.concatenate(parts), 24000)
Path('cache/scenes.json').write_text(json.dumps(chapters, indent=2))
Path('../app/data.js').write_text('const chapters=' +
                                  json.dumps(chapters)+';\nconst cases='+json.dumps(experiments)+';\n')
Path('../app/media/English.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(cues)+'\n', encoding='utf8')
for i, s in enumerate(experiments):
    x = np.concatenate([np.r_[speak(a+'.'), np.zeros(9000)] for a in s[:-1].split('. ')])
    sf.write(f'cache/case{i}.wav', x, 24000)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error', '-y', '-i',
                   f'cache/case{i}.wav', f'../app/media/case{i}.mp3'], check=True)
