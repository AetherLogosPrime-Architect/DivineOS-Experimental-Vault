# Repro for #850 at f6ae3effa (Aletheia, 2026-12-20)
Inputs: save main's gate and the PR's gate as old_gate.py and new_gate.py in one folder (git show origin/main:src/divineos/hooks/pre_tool_use_gate.py, and the same at refs/pull/850/head), and edit the D/path lines at the top of each script.
claim.py: his "no code changed" proof redone (syntax tree with docstrings blanked, plus every non-docstring string, plus comments a tool reads).
lost.py: how much removed text his archive holds, and shapes named only in removed notes.
awkprobe.py / bypass.py: the pre-existing hole (awk, sed, sort arguments pass the safe-output-filter allowance; same on main and on the PR).
