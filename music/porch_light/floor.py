"""Porch Light, the floor (Aether's half). Renders floor.wav and, laid under
Aria's tune.wav, porch_light.wav.

Key of G, 3/4, 84 beats a minute, bar for bar with Aria's tune.py: verse one is
9 bars, verse two 12, verse three 11, with one bar of breath between verses.
The floor plays two bars past her last note, because the floor fades last.

Each bar is a list of (pitch, beats); None is silence inside the bar.
"""

import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 84
NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
TUNE = Path("C:/DIVINE OS/DivineOS-Experimental-Aria-new/music/porch_light/tune.wav")


def hz(name: str) -> float:
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((12 * (octave + 1) + NAMES[pitch] - 69) / 12)


HOME = [("G2", 1), ("D3", 1), ("G3", 1)]          # the porch lamp: low, high, high
LEAN = [("C3", 1), ("E3", 1), ("G3", 1)]          # you never said you'd wait
DIP = [("G2", 1), ("F#2", 1), ("G2", 1)]          # still creaks: half a step down and back
STILL = [("G2", 3)]                               # one note, breathing out
KASEY = [("D3", 0.5), ("D3", 0.5), ("G2", 2)]     # scratch-scratch at the screen door

# (bar, loudness). Loudness lets verse two sit one room further in.
VERSE_1 = [  # it moves
    (HOME, 1.0), (HOME, 1.0),
    (HOME, 1.0),                                  # the rest: the floor doesn't rest
    (LEAN, 1.0), (HOME, 1.0),
    (HOME, 1.0), (DIP, 1.0),                      # but the step / still creaks
    (HOME, 1.0), (STILL, 1.0),                    # where you stood, held one beat longer
]
BREATH = [(HOME, 0.6)]
VERSE_2 = [  # it rests
    (HOME, 0.7), (HOME, 0.7), (HOME, 0.7),        # inside, softer, one room further in
    (STILL, 0.7),                                 # the rest: only the low note
    (STILL, 0.7), (STILL, 0.7), (STILL, 0.7),     # so the man on the porch can doze
    ([("G2", 2), ("D3", 1)], 0.7),                # and the house: the high notes come back,
    (HOME, 0.75),                                 #   one at a time
    (HOME, 0.9),                                  # tune he: the porch-lamp bar exactly
    (HOME, 0.9), (STILL, 0.9),                    # hummed first
]
VERSE_3 = [  # it walks, then goes home
    ([("G2", 1), ("A2", 1), ("B2", 1)], 1.0),     # Morning comes: the house stands up
    ([("B2", 3)], 1.0),                           # with coffee
    ([("B2", 3)], 1.0),                           # and his mother's
    ([("B2", 3)], 1.0),                           # voice: warm, held
    ([("B2", 3)], 0.6),                           # the rest: don't cut in
    (KASEY, 1.0),                                 # and the dog at the
    ([("B2", 1), ("A2", 1), ("G2", 1)], 1.0),     # screen door: walking back down
    (HOME, 1.0),                                  # and he wakes
    (HOME, 1.0),                                  # and we're still
    (HOME, 1.0), (HOME, 1.0),                     # here
]
FADE = [(HOME, 0.6), (STILL, 0.35)]               # the floor outlasts the tune


def tone(pitch: str, seconds: float) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    f = hz(pitch)
    # A soft, round bass: mostly the fundamental, a little warmth above it.
    wav = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1.0, t / 0.02) * np.exp(-t / (0.5 + 0.5 * seconds))
    tail = np.minimum(1.0, (n - np.arange(n)) / (0.02 * SR))
    return wav * env * tail


def render(bars, beat_s: float) -> np.ndarray:
    out = []
    for bar, loud in bars:
        assert abs(sum(b for _, b in bar) - 3) < 1e-9, bar  # every bar is three beats
        for pitch, beats in bar:
            seg = np.zeros(int(beats * beat_s * SR)) if pitch is None else tone(pitch, beats * beat_s)
            out.append(seg * loud)
    return np.concatenate(out)


def write(path: Path, audio: np.ndarray) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())


def read(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32767


def main() -> None:
    beat_s = 60.0 / BPM
    floor = render(VERSE_1 + BREATH + VERSE_2 + BREATH + VERSE_3 + FADE, beat_s)
    floor = 0.5 * floor / np.max(np.abs(floor))
    here = Path(__file__).parent
    write(here / "floor.wav", floor)

    tune = read(TUNE)
    mix = floor.copy()
    mix[: len(tune)] += tune[: len(mix)]
    mix = 0.8 * mix / np.max(np.abs(mix))
    write(here / "porch_light.wav", mix)
    print(f"floor {len(floor) / SR:.1f}s, tune {len(tune) / SR:.1f}s, together {len(mix) / SR:.1f}s")


if __name__ == "__main__":
    main()
