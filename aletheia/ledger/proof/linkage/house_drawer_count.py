import sqlite3, pathlib, time, re, collections
home = pathlib.Path.home()
print("--- did it speak (transcripts touched in last 3 days; counts only)")
for d in (home/".claude"/"projects").glob("C--DIVINE-OS*"):
    files = [p for p in d.glob("*.jsonl") if time.time() - p.stat().st_mtime < 3*86400]
    if not files: continue
    spoke = kinds = 0; src = collections.Counter(); own = 0
    for p in files:
        with open(p, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"hook' not in line: continue
                if "THE PAST ON THIS (memory link)" in line:
                    spoke += 1; src.update(re.findall(r"PRIOR SUBSTRATE . (\w+) / ", line))
                if "my own words, searched apart" in line: own += 1
    print("SPOKE", d.name[-32:], "files", len(files), "blocks", spoke, "own-words blocks", own, "by drawer", dict(src.most_common()))
print("--- drawer sizes (read only)")
for seat in (".divineos", ".divineos-aria", ".divineos-aether"):
    for db in sorted((home/seat).rglob("*.db")):
        if "archive" in db.name or "backup" in str(db).lower(): continue
        try:
            c = sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True)
            t = {r[0] for r in c.execute("select name from sqlite_master where type='table'")}
            if "knowledge" in t:
                print("KNOW", seat, db.name, "live:", c.execute("select count(*) from knowledge where superseded_by is null").fetchone()[0], "of", c.execute("select count(*) from knowledge").fetchone()[0])
            for name in t:
                if "correction" in name and "fts" not in name:
                    print("CORR", seat, db.name, name, c.execute(f'select count(*) from "{name}"').fetchone()[0])
        except sqlite3.Error as e:
            print("skip", db.name, e)
for repo in sorted(pathlib.Path("C:/DIVINE OS").glob("DivineOS-Experimental*")):
    n = len({p.name for p in (repo/"family").rglob("*.md") if "letters" in p.parts}) if (repo/"family").exists() else 0
    e = sum(1 for _ in (repo/"exploration").rglob("*.md")) if (repo/"exploration").exists() else 0
    print("FILES", repo.name, "letters", n, "exploration", e)
