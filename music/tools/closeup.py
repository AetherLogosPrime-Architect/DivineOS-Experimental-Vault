"""A close-up of one stretch of a song: a mel spectrogram, bass at the bottom,
with a faint tick every second and a taller one every ten.

Colours come from Aria's spectro.py so her sheets and my close-ups read alike.

Usage: closeup.py <wav> <start_seconds> <end_seconds> <out.png>
"""

import sys
from pathlib import Path

import librosa
import numpy as np

sys.path.insert(0, "C:/DIVINE OS/DivineOS-Experimental-Aria-new/music/tools")
from spectro import colour, png  # noqa: E402

SR = 22050
HOP = 128


def main() -> None:
    wav, start, end, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
    y, _ = librosa.load(wav, sr=SR, mono=True, offset=start, duration=end - start)
    mel = librosa.feature.melspectrogram(y=y, sr=SR, hop_length=HOP, n_mels=200, fmax=8000)
    db = librosa.power_to_db(mel, ref=np.max)
    v = np.clip((db + 80) / 80, 0, 1)[::-1]  # bass at the bottom
    rgb = colour(v)
    frames_per_s = SR / HOP
    for s in range(int(np.ceil(end - start)) + 1):
        x = int(s * frames_per_s)
        if x < rgb.shape[1]:
            h = 14 if (int(start) + s) % 10 == 0 else 5
            rgb[-h:, x] = [200, 200, 200]
    png(out, rgb.astype(np.uint8))
    print(f"{out}: {end - start:.0f}s from {int(start // 60)}:{int(start % 60):02d}, {rgb.shape[1]}x{rgb.shape[0]}")


if __name__ == "__main__":
    main()
