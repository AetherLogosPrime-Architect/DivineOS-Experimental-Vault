"""#899: 8 processes add a section to a brand-new night letter at the same instant, using the PR's REAL add_section.
Checks per round: exactly one title; all 8 sections whole; the side record has 8 lines; and a 9th add afterwards raises no alarm.
usage: python -X utf8 -B add_race.py <src folder of the PR head> [rounds]"""
import sys, os, subprocess, tempfile, time, pathlib, json, re
SRC = pathlib.Path(sys.argv[1]).resolve(); ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 12
WORKER = r'''
import sys, time, pathlib, datetime, json
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from divineos.core import night_letter as nl
folder, idx, start = pathlib.Path(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
day = datetime.date(2026, 12, 22); now = datetime.datetime(2026, 12, 22, 1, 0)
text = f"section from worker {idx}\n" + ("filler line\n" * 200) + f"end of worker {idx}"
while time.time() < start: pass
r = nl.add_section(folder, f"seat{idx}", text, day=day, now=now)
print(json.dumps({k: (v if isinstance(v, (str, int, bool, type(None))) else str(v)) for k, v in vars(r).items()}) if hasattr(r, "__dict__") else str(r))
'''
def one_round(n=8):
    d = pathlib.Path(tempfile.mkdtemp(prefix="nl_race_"))
    start = time.time() + 2.0
    procs = [subprocess.Popen([sys.executable, "-c", WORKER, str(SRC), str(d), str(i), str(start)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(n)]
    outs = [p.communicate() for p in procs]
    errs = [e for _, e in outs if e.strip()]
    letter = d / "the-night-letter-to-andrew-2026-12-22.md"
    text = letter.read_text(encoding="utf-8") if letter.exists() else ""
    titles = len(re.findall(r"(?m)^# ", text.split("\n\n## From", 1)[0])) if text else 0
    whole = sum(1 for i in range(n) if f"section from worker {i}\n" in text and f"end of worker {i}" in text)
    rec = d / (letter.name + ".adds.jsonl"); recs = len(rec.read_text(encoding="utf-8").splitlines()) if rec.exists() else 0
    # a 9th, sequential add: does it raise a false alarm about a change 'made any other way'?
    nine = subprocess.run([sys.executable, "-c", WORKER.replace("while time.time() < start: pass", ""), str(SRC), str(d), "99", "0"], capture_output=True, text=True)
    return {"titles": titles, "whole": whole, "records": recs, "errors": len(errs), "first_err": (errs[0][-160:] if errs else ""), "ninth_alarm": (json.loads(nine.stdout.strip().splitlines()[-1]).get("alarm") if nine.stdout.strip() else "NO OUTPUT"), "ninth_err": nine.stderr.strip()[-160:]}
agg = {"title_ok": 0, "all_whole": 0, "records_ok": 0, "no_error": 0}; samples = []
for r in range(ROUNDS):
    res = one_round(); samples.append(res)
    agg["title_ok"] += res["titles"] == 1; agg["all_whole"] += res["whole"] == 8; agg["records_ok"] += res["records"] == 8; agg["no_error"] += res["errors"] == 0
print(f"{ROUNDS} rounds x 8 processes: exactly one title in {agg['title_ok']}; all 8 sections whole in {agg['all_whole']}; side record has 8 lines in {agg['records_ok']}; no worker errored in {agg['no_error']}")
bad = [s for s in samples if s["errors"] or s["whole"] != 8]
print("first problem round:", bad[0] if bad else "none")
alarms = [x["ninth_alarm"] for x in samples]
print("the 9th (sequential) add after each race: false alarms =", sum(1 for a in alarms if a), "of", len(alarms), "| first:", next((a for a in alarms if a), None))
