"""Procedural 16-bit 44.1 kHz WAV SFX Synthesizer for DRILLHAVEN (zero external deps)."""
import math
import os
import random
import struct
import wave

SR = 44100


def write_wav(path, samples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0)
    scale = 0.88 / max(peak, 1e-6)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s * scale))
            frames += struct.pack("<h", int(v * 32767))
        wf.writeframes(bytes(frames))


def gen_drill_bore():
    rng = random.Random(101)
    n = int(SR * 0.38)
    out = []
    lp = 0.0
    phase = 0.0
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.025) * math.exp(-t * 3.8)
        freq = 128.0 + 55.0 * (1.0 - t / 0.38) + 18.0 * math.sin(2 * math.pi * 28.0 * t)
        phase += 2 * math.pi * freq / SR
        saw = (phase % (2 * math.pi)) / math.pi - 1.0
        buzz = 0.45 * saw + 0.30 * math.sin(phase * 2.0) + 0.18 * math.sin(phase * 3.0)
        lp = lp * 0.72 + (rng.uniform(-1, 1)) * 0.28
        out.append((buzz + lp * 0.65) * env)
    return out


def gen_rock_shatter():
    rng = random.Random(202)
    n = int(SR * 0.48)
    out = []
    lp = 0.0
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 105.0 * math.exp(-t * 6.5) + 32.0
        phase += 2 * math.pi * freq / SR
        boom = math.sin(phase) * math.exp(-t * 7.0)
        crack = rng.uniform(-1, 1) * math.exp(-t * 28.0) * 1.1
        lp = lp * 0.84 + rng.uniform(-1, 1) * 0.16
        rubble = lp * math.exp(-t * 5.2) * (0.65 + 0.35 * math.sin(2 * math.pi * 17.0 * t))
        out.append(boom * 0.75 + crack * 0.6 + rubble * 0.8)
    return out


def gen_hammer_smash():
    rng = random.Random(303)
    n = int(SR * 0.36)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 140.0 * math.exp(-t * 10.0) + 46.0
        phase += 2 * math.pi * freq / SR
        thump = math.sin(phase) * math.exp(-t * 9.5)
        clang = (
            0.45 * math.sin(2 * math.pi * 310.0 * t)
            + 0.35 * math.sin(2 * math.pi * 685.0 * t)
            + 0.25 * math.sin(2 * math.pi * 1190.0 * t)
        ) * math.exp(-t * 12.0)
        hit = rng.uniform(-1, 1) * math.exp(-t * 45.0) * 0.7
        out.append(thump * 0.85 + clang * 0.55 + hit)
    return out


def gen_enemy_hit():
    rng = random.Random(404)
    n = int(SR * 0.24)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 210.0 * math.exp(-t * 14.0) + 55.0
        phase += 2 * math.pi * freq / SR
        punch = math.sin(phase) * math.exp(-t * 14.0)
        spark = (math.sin(2 * math.pi * 1380.0 * t) + 0.5 * math.sin(2 * math.pi * 2040.0 * t)) * math.exp(-t * 24.0)
        snap = rng.uniform(-1, 1) * math.exp(-t * 55.0) * 0.8
        out.append(punch * 0.8 + spark * 0.35 + snap)
    return out


def gen_boulder_throw():
    rng = random.Random(505)
    n = int(SR * 0.34)
    out = []
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (t / 0.34)) ** 0.75
        raw = rng.uniform(-1, 1)
        alpha = 0.08 + 0.24 * math.sin(math.pi * (t / 0.34))
        lp1 = lp1 * (1.0 - alpha) + raw * alpha
        lp2 = lp2 * 0.92 + lp1 * 0.08
        whoosh = (lp1 - lp2) * 2.4 * env
        servo = math.sin(2 * math.pi * (90.0 + 160.0 * t) * t) * math.exp(-t * 8.0) * 0.35
        out.append(whoosh + servo)
    return out


def gen_build_pop():
    n = int(SR * 0.28)
    out = []
    notes = [(0.0, 523.25), (0.065, 659.25), (0.13, 1046.5)]
    for i in range(n):
        t = i / SR
        val = 0.0
        for start, freq in notes:
            dt = t - start
            if dt >= 0.0:
                env = min(1.0, dt / 0.006) * math.exp(-dt * 14.0)
                val += (0.75 * math.sin(2 * math.pi * freq * dt) + 0.25 * math.sin(4 * math.pi * freq * dt)) * env
        out.append(val)
    return out


def gen_craft_chime():
    n = int(SR * 0.46)
    out = []
    notes = [(0.0, 659.25), (0.055, 987.77), (0.11, 1318.51)]
    for i in range(n):
        t = i / SR
        val = 0.0
        for start, freq in notes:
            dt = t - start
            if dt >= 0.0:
                env = min(1.0, dt / 0.008) * math.exp(-dt * 6.5)
                val += (0.7 * math.sin(2 * math.pi * freq * dt) + 0.3 * math.sin(2 * math.pi * freq * 2.0 * dt)) * env
        out.append(val)
    return out


def gen_ui_click():
    n = int(SR * 0.085)
    out = []
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.002) * math.exp(-t * 58.0)
        val = (0.65 * math.sin(2 * math.pi * 840.0 * t) + 0.35 * math.sin(2 * math.pi * 1680.0 * t)) * env
        out.append(val)
    return out


def generate_all(out_dir=r"C:\Dev\DrillHaven\Art\Audio\WAV"):
    clips = {
        "SFX_DrillBore.wav": gen_drill_bore(),
        "SFX_RockShatter.wav": gen_rock_shatter(),
        "SFX_HammerSmash.wav": gen_hammer_smash(),
        "SFX_EnemyHit.wav": gen_enemy_hit(),
        "SFX_BoulderThrow.wav": gen_boulder_throw(),
        "SFX_BuildPop.wav": gen_build_pop(),
        "SFX_CraftChime.wav": gen_craft_chime(),
        "SFX_UIClick.wav": gen_ui_click(),
    }
    paths = []
    for fname, samples in clips.items():
        p = os.path.join(out_dir, fname)
        write_wav(p, samples)
        paths.append(p)
    return paths


if __name__ == "__main__":
    ps = generate_all()
    print(f"Generated {len(ps)} WAV SFX clips.")
