"""Look for B-A-C-H in a recording: B-flat, A, C, B-natural, in that order.

Aria's idea (2026-09-25): a chromagram folds every octave into twelve note
names, so an organ note's overtone ladder collapses back into the note it
belongs to. If the motif is there, those four rows should light up in order.

A note counts as starting when its row brightens sharply. The motif counts
when its four notes start in order, each within WINDOW seconds of the last.
It is counted at all twelve transpositions (the recording may not be tuned
where the score is) and, as a control, in a scrambled order that uses the
same four notes. A motif that is really there should beat its scramble.

Usage: find_name.py <wav> [--control]
"""

import sys

import librosa
import numpy as np

HOP = 2048
SR = 22050
WINDOW = 2.5  # seconds allowed between consecutive notes of the motif
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
BACH = [10, 9, 0, 11]  # Bb A C B
SCRAMBLE = [10, 0, 9, 11]  # Bb C A B: same notes, wrong order


def note_starts(y: np.ndarray) -> list[np.ndarray]:
    """For each of the 12 note names, the times (s) where that row brightens sharply."""
    chroma = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP)
    rise = np.maximum(0.0, np.diff(chroma, axis=1, prepend=chroma[:, :1]))
    fps = SR / HOP
    starts = []
    for row in rise:
        peaks = [t for t in range(1, len(row) - 1)
                 if row[t] > 0.25 and row[t] >= row[t - 1] and row[t] >= row[t + 1]]
        starts.append(np.array(peaks) / fps)
    return starts


def count(starts: list[np.ndarray], shape: list[int], shift: int) -> list[float]:
    """Start times of every in-order occurrence of shape transposed by shift."""
    rows = [starts[(p + shift) % 12] for p in shape]
    found = []
    for t0 in rows[0]:
        t = t0
        for nxt in rows[1:]:
            later = nxt[(nxt > t) & (nxt <= t + WINDOW)]
            if not len(later):
                break
            t = later[0]
        else:
            found.append(float(t0))
    return found


def synth_control() -> np.ndarray:
    """Twelve seconds of wandering D-minor notes, with B-A-C-H hidden twice."""
    freq = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(NAMES)}
    filler = ["D", "F", "A", "E", "G", "D", "C#", "D"]
    seq = filler + ["Bb", "A", "C", "B"] + filler + ["Bb", "A", "C", "B"] + filler[:4]
    t = np.arange(int(SR * 0.4)) / SR
    env = np.minimum(1, np.minimum(t, t[::-1]) * 40)
    return np.concatenate([env * np.sin(2 * np.pi * freq[n] * t) for n in seq]).astype(np.float32)


def main() -> None:
    if "--control" in sys.argv:
        y = synth_control()
        print("control: synthetic tune, B-A-C-H hidden twice at shift 0")
    else:
        y, _ = librosa.load(sys.argv[1], sr=SR, mono=True)
    starts = note_starts(y)
    minutes = len(y) / SR / 60
    print(f"length {minutes:.2f} min")
    for k in range(12):
        hits = count(starts, BACH, k)
        ctrl = count(starts, SCRAMBLE, k)
        label = "".join(NAMES[(p + k) % 12] + " " for p in BACH).strip()
        print(f"shift {k:2d} [{label:14s}] motif {len(hits):4d}   scramble {len(ctrl):4d}")
    if "--control" not in sys.argv:
        print("\nmotif at shift 0 (B-A-C-H as written), per minute of the piece:")
        hits = count(starts, BACH, 0)
        ctrl = count(starts, SCRAMBLE, 0)
        for m in range(int(minutes) + 1):
            h = sum(m * 60 <= x < (m + 1) * 60 for x in hits)
            c = sum(m * 60 <= x < (m + 1) * 60 for x in ctrl)
            print(f"  {m:2d}:00  motif {h:3d} {'#' * h}   scramble {c:3d}")


if __name__ == "__main__":
    main()
