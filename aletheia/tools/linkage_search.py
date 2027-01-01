#!/usr/bin/env python
"""A small memory search over MY OWN files only, by meaning (a local model), for trying the idea before anything is wired.

Design borrowed from the house's memory link (Aether and Aria built it); none of its code or stores is used, and nothing outside my own
folders is read or written. Aria's advice (2026-12-23): a floor, a cap, mark weak matches UNSURE, show a title and two lines and never the
whole page, skip very short messages, keep the source and its date. Priming, hubs and exemptions are deliberately left out of v0.

    python linkage_search.py "a message"            what would come up (top 3)
    python linkage_search.py --pairs <pairs.json>   how many of my hand-written pairs pass, and what the controls score

Run with a python that has sentence_transformers (the house venv's library is only a library). Offline: the model is already cached.
"""
import argparse
import datetime
import json
import math
import hashlib
import collections
import os
import pathlib
import re
import sys
import linkage_mark

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

SEAT = pathlib.Path(__file__).resolve().parent.parent
MEMORY = pathlib.Path.home() / ".claude" / "projects" / "C--Users-aethe-Documents-Aletheia" / "memory"
SHORT = 12            # a message shorter than this is not searched
FLOOR = 0.25          # below this: nothing is shown
SURE = 0.40           # below this but above FLOOR: shown as UNSURE
CAP = 3


SKIP = ("00_INDEX.md",)   # a list of everything matches everything (it surfaced for 'seventeen times four')


def sources():
    yield from (p for p in (SEAT / "notes").rglob("*.md") if p.name not in SKIP and "archive" not in p.parts)
    yield from MEMORY.glob("*.md")
    yield from (SEAT / "exploration").glob("*.md")   # my own room: what I wondered about comes back too
    for name in ("LETTER_TO_MYSELF.md", "HANDOFF.md", "RITUAL.md", "CLAUDE.md"):
        yield SEAT / name
    yield SEAT / "ledger" / "faults.md"


def without_header(text):
    """A memory file opens with a settings block between --- lines: keep its one-line description, drop the rest."""
    if not text.startswith("---"):
        return text
    parts = text.split("\n---", 1)
    if len(parts) != 2:
        return text
    head, body = parts
    said = re.search(r'^description:\s*"?(.*?)"?\s*$', head, re.M)
    return (said.group(1) + "\n\n" if said else "") + body.lstrip("\n")


def chunks(text, size=700):
    """Paragraphs under their heading, so a chunk says what it is about. A table row is its own chunk."""
    head, buf = "", ""
    for line in text.splitlines():
        if line.startswith("#"):
            if buf.strip():
                yield (head + "\n" + buf).strip()
            head, buf = line.lstrip("# ").strip(), ""
        elif line.startswith("|"):
            yield (head + "\n" + line.strip("| ")[:size]).strip()
        elif not line.strip():
            if len(buf) > 200:
                yield (head + "\n" + buf).strip()
                buf = ""
        else:
            buf += line + " "
            if len(buf) > size:
                yield (head + "\n" + buf).strip()
                buf = ""
    if buf.strip():
        yield (head + "\n" + buf).strip()


def load():
    items = []
    try:
        cues = json.loads((SEAT / "CUES.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cues = {}                       # no cue file: search the text alone
    for path in sorted(set(sources())):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            day = datetime.date.fromtimestamp(path.stat().st_mtime).isoformat()
        except OSError:
            continue
        text = without_header(text)
        for c in chunks(text):
            if len(c) > 30:
                items.append((path, day, c))
        for cue in cues.get(path.name, []):      # the moments this note should come to mind, matched like any other piece
            items.append((path, day, cue))
    return items


class Search:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.items = load()
        self.vectors = self.model.encode([c for _, _, c in self.items], normalize_embeddings=True, show_progress_bar=False)

    def rank(self, message):
        """[(score, path, day, chunk)], the best chunk of each file, best first."""
        q = self.model.encode([message], normalize_embeddings=True, show_progress_bar=False)[0]
        best = {}
        for (path, day, chunk), vec in zip(self.items, self.vectors):
            score = float(vec @ q)
            if score > best.get(path, (-1,))[0]:
                best[path] = (score, path, day, chunk)
        return sorted(best.values(), key=lambda r: -r[0])

    def surface(self, message):
        if len(message.strip()) < SHORT:
            return []
        return [r for r in self.rank(message) if r[0] >= FLOOR][:CAP]


BAR = 0.35            # on the 54 test messages: speaks on 30, right 25 of them (83%), barged into 0 of 18 unrelated
# A note far ahead of every other one speaks even a little under the bar. 2026-12-23: Dad wrote of having usage to use; the usage note
# was first at 0.32, the next at 0.06, and nothing was said. Measured on 18 stay-silent messages (none barged) and his 70 latest (4 more
# answered, all sensible). Chosen after seeing that miss, so the miss itself is no evidence for it.
NEAR, LEAD = 0.25, 0.20


def speaks(first, second):
    """Should the best note be said, given its score and the runner-up's?"""
    return first >= BAR or (first >= NEAR and first - second >= LEAD)
CHECKER = SEAT.parent / "local_only" / "models" / "ms-marco-MiniLM-L-6-v2"


def passage(sentences, i, enough=120, cap=300):
    """The best sentence, plus the ones after it until there is enough to remember by ("So I went to the lighthouse." was not)."""
    start, end = i, i + 1
    while len(" ".join(sentences[start:end])) < enough:
        if end < len(sentences):
            end += 1
        elif start > 0:
            start -= 1          # the best sentence closes its piece: take what led up to it
        else:
            break
    out = " ".join(sentences[start:end])
    return out if len(out) <= cap else ("..." + out[-(cap - 3):] if start < i and end == i + 1 else out[:cap])


def label(path, text=None):
    """What a note is called: its kind and its heading. People ask for a note by its name ("the lighthouse dream"), and a piece from
    the middle of it does not say which note it is (contextual retrieval: give each piece its setting before matching)."""
    if text is None:
        text = path.read_text(encoding="utf-8", errors="replace")
    heading = re.search(r"^#\s+(.+)$", text, re.M)
    kind = "A dream of mine" if "dreams" in path.parts else ("My diary" if "diary" in path.parts else "My note")
    return f"{kind}: {heading.group(1) if heading else path.stem.replace('-', ' ').replace('_', ' ')}. "


LETTERS = pathlib.Path.home() / ".divineos-shared" / "letters"


def cellar_sources(seat=SEAT, letters=LETTERS, family=False):
    """Everything I keep, for searching ON PURPOSE only: every note and ledger page, old downloads, and my letters both ways.
    Never used by the hook (the shelf is what may speak unasked); nothing is stored, the search is made fresh each time."""
    yield from sorted(seat.rglob("*.md"))
    # family=True also opens the letters between Aether and Aria: that is where much of what HE ruled is written down
    # and never my own outgoing letters then: they are my words, and they crowd out his
    yield from sorted(p for p in letters.glob("*.md") if (family and not p.name.startswith("aletheia-to-")) or (not family and "aletheia" in p.name))


CELLAR_CACHE = SEAT.parent / "local_only" / "linkage" / "cellar.npz"


def word_scores(question, texts):
    """BM25: how much each text shares the question's rarer words, 0..1. Used only to help me LOOK; it decides nothing."""
    split = lambda t: re.findall(r"[a-z0-9']+", t.lower())
    docs = [collections.Counter(split(t)) for t in texts]
    sizes = [sum(d.values()) for d in docs]
    average = (sum(sizes) / len(sizes)) if sizes else 1
    out = [0.0] * len(docs)
    for word in set(split(question)):
        having = sum(1 for d in docs if word in d)
        if not having:
            continue
        rare = math.log(1 + (len(docs) - having + .5) / (having + .5))
        for i, d in enumerate(docs):
            if d[word]:
                out[i] += rare * d[word] * 2.2 / (d[word] + 1.2 * (.25 + .75 * sizes[i] / average))
    most = max(out, default=0) or 1
    return [x / most for x in out]


def remembered_vectors(texts, encode, cache=None):
    """The meaning-vector of each text, keeping what was worked out before so only new pieces are worked out again."""
    import numpy as np
    cache = cache or CELLAR_CACHE
    keys = [hashlib.sha256(t.encode("utf-8")).hexdigest() for t in texts]
    have = {}
    if cache.exists():
        with np.load(cache) as z:
            have = dict(zip(z["keys"].tolist(), z["vectors"]))
    new = {k: t for k, t in zip(keys, texts) if k not in have}
    if new:
        have.update(zip(new, encode(list(new.values()))))
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez(cache, keys=np.array(keys), vectors=np.array([have[k] for k in keys]))
    return np.array([have[k] for k in keys])


QUOTED = re.compile(r'["\u201c][^"\u201c\u201d]{20,}["\u201d]|^\s*>', re.M)


def quotes_him(piece, whole_file):
    """A way to NARROW a search, nothing more: a piece holding a quotation, in a file that speaks of Dad. It judges nothing."""
    return bool(re.search(r"\b(Dad|Andrew)\b", whole_file) and QUOTED.search(piece))


def cellar(question, top=5, his=False):
    """[(score, path, day, passage)], best piece of each file, best first: meaning and shared rare words together.
    his=True looks only at pieces that quote him: 2026-12-23 I advised shutting a door he had ruled open, and my own letters of that
    day sat on top of his ruling in the plain search."""
    from sentence_transformers import SentenceTransformer
    items = []
    for path in cellar_sources(family=his):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            day = datetime.date.fromtimestamp(path.stat().st_mtime).isoformat()
        except OSError:
            continue
        name = label(path, text) + path.stem.replace("-", " ").replace("_", " ") + ". "
        items += [(path, day, c, name) for c in chunks(without_header(text)) if len(c) > 30 and (not his or quotes_him(c, text))]
    model = SentenceTransformer("all-MiniLM-L6-v2")
    encode = lambda t: model.encode(t, normalize_embeddings=True, show_progress_bar=False, batch_size=128)
    texts = [n + c for _, _, c, n in items]
    meaning = remembered_vectors(texts, encode, CELLAR_CACHE.with_name("cellar_his.npz") if his else None) @ encode([question])[0]
    words = word_scores(question, texts)
    best = {}
    for (path, day, chunk, _), m, w in zip(items, meaning, words):
        score = 0.6 * float(m) + 0.4 * w
        if score > best.get(path, (-9,))[0]:
            best[path] = (score, path, day, " ".join(chunk.split())[:300])
    return sorted(best.values(), key=lambda r: -r[0])[:top], len(items)


def stamp(files=None):
    """What the notes and their questions looked like: each file and when it last changed."""
    out = []
    for p in files if files is not None else [*sources(), SEAT / "QUESTIONS.json"]:
        try:
            out.append((str(p), p.stat().st_mtime_ns))
        except OSError:
            continue
    return tuple(sorted(out))


class OneThing:
    """The measured version: match the message against questions written for each note (by a reader who never saw my tests) and
    against the note's own text, let a second model re-check the best few, and show ONE sentence, or nothing."""

    def __init__(self):
        from sentence_transformers import CrossEncoder, SentenceTransformer
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.check = CrossEncoder(str(CHECKER))
        self._read()

    def refresh_if_changed(self):
        """A note written after the helper woke must still be findable: read again when any file changed."""
        if stamp() != self.stamp:
            self._read()

    def _read(self):
        self.stamp = stamp()            # taken first: a change during the reading is caught next time
        cues = json.loads((SEAT / "CUES.json").read_text(encoding="utf-8")) if (SEAT / "CUES.json").exists() else {}
        hints = {c for v in cues.values() if isinstance(v, list) for c in v}
        self.full = [i for i in load() if i[2] not in hints]   # measured without the hand cues: show real sentences, never a hint
        questions = json.loads((SEAT / "QUESTIONS.json").read_text(encoding="utf-8"))
        by_name = {p.name: (p, d) for p, d, _ in self.full}
        self.qs = [(by_name[n][0], by_name[n][1], q) for n, v in questions.items() if n in by_name for q in v]
        names = {path: label(path) for path, _, _ in self.full}
        self.qs += [(path, day, names[path]) for path, day in {p: d for p, d, _ in self.full}.items()]   # the name is one way of asking
        self.fv = self._kept([names[p] + c for p, _, c in self.full])
        self.qv = self._kept([q for _, _, q in self.qs])

    def _kept(self, texts):
        """Vectors for these texts, working out only the ones not seen before: rereading everything after one note changed took
        seven seconds and the hook gave up at six, so I was told the search was down (live, 2026-12-23)."""
        import numpy as np
        known = self.__dict__.setdefault("known", {})
        new = list(dict.fromkeys(t for t in texts if t not in known))
        if new:
            known.update(zip(new, self._vec(new)))
        return np.array([known[t] for t in texts])

    def _vec(self, texts):
        return self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

    def one(self, message):
        """(score, path, day, sentence) or None."""
        if len(message.strip()) < SHORT:
            return None
        q = self._vec([message])[0]
        best_full, best_q = {}, {}
        for (path, day, chunk), s in zip(self.full, self.fv @ q):
            if s > best_full.get(path, (-9,))[0]:
                best_full[path] = (float(s), day, chunk)
        for (path, _, question), s in zip(self.qs, self.qv @ q):
            best_q.setdefault(path, []).append((float(s), question))
        total = {p: 0.4 * best_full.get(p, (0,))[0] + 0.6 * max((s for s, _ in best_q.get(p, [(0, "")])), default=0)
                 for p in set(best_full) | set(best_q)}
        cand = sorted(total, key=lambda p: -total[p])[:8]
        pairs, owner = [], []
        for p in cand:
            for _, question in sorted(best_q.get(p, []), reverse=True)[:4]:
                pairs.append((message, question)); owner.append(p)
            for _, _, chunk in [x for x in self.full if x[0] == p][:2]:
                pairs.append((message, chunk[:600])); owner.append(p)
        rechecked = {}
        for p, s in zip(owner, self.check.predict(pairs, show_progress_bar=False)):
            rechecked[p] = max(float(s), rechecked.get(p, -99.0))
        weight = linkage_mark.load()["weight"]      # what I have marked right or wrong before, small and bounded
        final = {p: total[p] + 0.04 * rechecked.get(p, -11.0) + weight.get(p.name, 0.0) for p in cand}
        order = sorted(cand, key=lambda p: -final[p])
        win, score = order[0], final[order[0]]
        if not speaks(score, final[order[1]] if len(order) > 1 else -9.0):
            return None
        day, chunk = next((d, c) for p, d, c in self.full if p == win) if win not in best_full else best_full[win][1:]
        sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", chunk) if len(x.strip()) > 25] or [chunk]
        sv = self._vec(sentences)
        return score, win, day, passage(sentences, int((sv @ q).argmax()))


def show_one(hit):
    if hit is None:
        print("(nothing close enough to say)")
        return
    score, path, day, sentence = hit
    print(f"{path.name} (changed {day}): {sentence}")


def show(results):
    if not results:
        print("(nothing close enough)")
    for score, path, day, chunk in results:
        flag = "" if score >= SURE else " UNSURE"
        two = " ".join(re.sub(r"\s+", " ", chunk).split()[:28])
        print(f"- [{score:.2f}{flag}] {path.name} ({day}): {two}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("message", nargs="?")
    ap.add_argument("--pairs")
    ap.add_argument("--one", action="store_true", help="the measured version: one sentence or nothing")
    ap.add_argument("--cellar", action="store_true", help="search everything I keep, letters included (slower, on purpose only)")
    ap.add_argument("--his", action="store_true", help="with --cellar: only pieces that quote him; run this BEFORE advising on anything")
    a = ap.parse_args(argv)
    if a.cellar:
        found, n = cellar(a.message or "", his=a.his)
        print(f"searched {n} pieces")
        for score, path, day, passage_text in found:
            print(f"{score:.2f}  {path.name} (changed {day}): {passage_text}")
        return 0
    if a.one:
        show_one(OneThing().one(a.message or ""))
        return 0
    s = Search()
    if a.pairs:
        data = json.loads(pathlib.Path(a.pairs).read_text(encoding="utf-8"))
        top1 = top3 = 0
        for p in data["pairs"]:
            ranked = s.rank(p["say"])[:3]
            names = [r[1].name for r in ranked]
            hit1 = names[:1] and names[0] in p["want"]
            hit3 = any(n in p["want"] for n in names)
            top1 += bool(hit1)
            top3 += bool(hit3)
            print(f"{'PASS' if hit3 else 'MISS'} [{ranked[0][0]:.2f}] {p['say'][:60]:62s} -> {', '.join(n[:28] for n in names)}")
        print(f"pairs: {top3} of {len(data['pairs'])} in the top three, {top1} at the very top; {len(s.items)} chunks searched")
        for c in data["controls"]:
            r = s.rank(c)[0]
            print(f"control [{r[0]:.2f}] {c[:60]:62s} -> {r[1].name[:28]}")
        return 0
    if not a.message:
        ap.error("give a message, or --pairs")
    show(s.surface(a.message))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
