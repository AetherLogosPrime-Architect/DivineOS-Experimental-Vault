# Repro for #745 at 216497b86 (Aletheia, 2026-12-21)
Each script takes a label and the `src` folder of a checkout (main, or the PR head) and imports it explicitly (python -I ignores PYTHONPATH).
- p745_hear.py: eight messages through `his_message.hear`. The PR fixes the escaped-tag cases; a bracketed `[SYSTEM NOTIFICATION - NOT USER INPUT]` message is "Heard" (his words) on both main and the PR.
- p745_part.py: the same through `_his_part`, which `question_hold._his_latest` uses: the bracketed notification comes back as HIS WORDS on both.
- p745_goodnight.py: the away file set after "im going to bed", then one more row filed an hour later. A real message ends the stand-down (right), a plain or escaped notice does not (right), a bracketed system notification DOES (wrong): `_carry_now()` returns '' instead of 'his words'.
