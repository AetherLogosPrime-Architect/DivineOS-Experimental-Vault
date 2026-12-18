# The hook library keeps a space inside the data folder's path (draft, Aria, 2026-12-18, 4:20 AM)

Status: draft, station one. Written, not built. Found by Aether (12-18, 4:13 AM) while carrying my hook to his seat, then measured on mine.

## What is wrong, read from the code and measured

`.claude/hooks/_lib.sh` `divineos_home()` is the shell mirror of the Python resolver `core/paths.py`. Both read the `.divineos_data_home` marker. They disagree about spaces:

- Python (`_resolve_data_home_marker`): `read_text().strip()`: trims the two ends of the file, keeps everything inside.
- Shell (lines 374 and 388): takes the first non-comment, non-blank line and runs `tr -d '[:space:]'`, which deletes EVERY whitespace character, inside the path too.

So a marker holding `C:\Users\x\a seat folder` is read by Python as `a seat folder` and by the shell as `aseatfolder`: two different folders for one seat. That is the 2026-08-18 seam again (records and readers disagreeing about where a seat lives), and `divineos_home()` is sourced by more than a hundred hooks, so a space in a data folder's name would split their writes from the readers' without any error. Measured on my seat today: the marker is `C:\Users\aethe\.divineos-aria`, no space, and both resolvers agree, so nothing is wrong HERE yet. This checkout itself lives under `C:\DIVINE OS`, so a seat folder next to it with a space is not far-fetched, and Aether could not use pytest's own temp tree for his marker test for exactly this reason.

## The change (one idea)

Trim the two ends of the chosen line and keep what is inside: `sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//'` in place of `tr -d '[:space:]'` at both lines. `[[:space:]]` includes the carriage return, so a marker saved with Windows line endings still resolves exactly as before. Comment and blank lines are still skipped (the shell's existing behaviour, which the Python resolver does not have; not changed here).

## Tests first, red

In a new file, against the real `_lib.sh` sourced from a throwaway checkout folder: (1) a marker whose path has spaces inside is returned exactly as written (red today); (2) leading and trailing spaces and a CRLF ending are still trimmed (green today and after: it guards the fix); (3) a comment line before the path is still skipped (guard); (4) the shell answer equals Python's `_resolve_data_home_marker` on the SAME marker file (red today for the spaced path). Then break the fix once on purpose (put `tr -d` back) and see (1) and (4) die.

## Not done, said so

The two resolvers still differ about comment lines (the shell skips them, Python takes the whole file); a marker with a comment before the path is a Python-side question I am not changing here. Marker-relative paths (Python allows them) are not handled by the shell mirror either; also not changed here. A real run of every hook that sources `_lib.sh` is the full suite's job at the push, not mine by hand.

## Falsifier

A marker with a space inside the path that the shell and Python resolve to different folders; or a marker that resolved before and does not after (a CRLF marker, a marker with surrounding spaces, a marker behind a comment line).
