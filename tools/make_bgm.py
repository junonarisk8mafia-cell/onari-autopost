"""オリジナルBGM（著作権フリー・自作）を作る。
python3 tools/make_bgm.py  -> tools/audio/bgm_a.m4a, bgm_b.m4a, bgm_c.m4a
テンポの速いニュース向けビート（キック・スネア・ハット・ベース・コード）。
"""
import subprocess, wave
from pathlib import Path
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent / "audio"
OUT.mkdir(exist_ok=True)


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / r)
    return e


def kick(n):
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.15)


def snare(n, rng):
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * env(n, 0.001, 0.08)


def hat(n, rng):
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)  # 高域寄り
    return x * env(n, 0.0005, 0.025) * 0.5


def tone(freq, n, kind="saw", r=0.4):
    t = np.arange(n) / SR
    if kind == "sine":
        w = np.sin(2 * np.pi * freq * t)
    else:  # やわらかいノコギリ（倍音を数本だけ）
        w = sum(np.sin(2 * np.pi * freq * k * t) / k for k in range(1, 6))
    return w * env(n, 0.01, r)


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def track(bpm, chords, root_shift, seed, secs=24):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    n = int(secs * SR)
    mix = np.zeros(n + SR)
    step = beat / 4  # 16分
    steps = int(secs / step)
    for s in range(steps):
        i = int(s * step * SR)
        pos = s % 16
        bar = s // 16
        if pos in (0, 6, 8, 11):
            mix[i:i + int(0.3 * SR)] += kick(int(0.3 * SR)) * 0.9
        if pos in (4, 12):
            mix[i:i + int(0.2 * SR)] += snare(int(0.2 * SR), rng) * 0.35
        if pos % 2 == 0:
            mix[i:i + int(0.05 * SR)] += hat(int(0.05 * SR), rng) * (0.25 if pos % 4 else 0.15)
        ch = [c + root_shift for c in chords[bar % len(chords)]]
        if pos in (0, 3, 8, 10, 14):  # ベース
            L = int(step * 2 * SR)
            mix[i:i + L] += tone(note(ch[0] - 24), L, "sine", 0.25) * 0.45
        if pos in (0, 8):  # コード（短く刻む）
            L = int(beat * 1.5 * SR)
            mix[i:i + L] += sum(tone(note(m), L, "saw", 0.35) for m in ch) * 0.07
    mix = mix[:n]
    # フェードイン/アウト
    f = int(0.05 * SR)
    mix[:f] *= np.linspace(0, 1, f)
    fo = int(1.5 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = mix / np.max(np.abs(mix)) * 0.8
    return mix


def save(x, name):
    wav = OUT / f"{name}.wav"
    with wave.open(str(wav), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    m4a = OUT / f"{name}.m4a"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ac", "2", "-c:a", "aac",
                    "-b:a", "128k", "-af", "loudnorm=I=-16:TP=-1.5", str(m4a)], check=True)
    wav.unlink()
    return m4a


if __name__ == "__main__":
    # Am-F-C-G / Dm-Bb-F-C / Em-C-G-D
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    print(save(track(104, prog, 0, 1), "bgm_a"))
    print(save(track(112, prog, 5, 2), "bgm_b"))
    print(save(track(96, prog, 7, 3), "bgm_c"))
