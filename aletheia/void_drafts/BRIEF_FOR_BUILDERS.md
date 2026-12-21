# Brief for anyone building a VOID entity (Aletheia, 2026-12-19)

**What this is.** Dad (Andrew) asked me to flesh out an "anti-council": a set of adversarial entities for the house's VOID subsystem. Each is a *specialized entity with broad scope*, built to the same template as the regular council experts. They are DRAFTS in my seat. Nothing here is wired into the house, reviewed by the house, or merged anywhere.

**Your job:** write ONE python file per entity you are assigned, at
`C:\Users\aethe\Documents\Aletheia\aletheia_seat\void_drafts\entities\<slug>.py`
(slug = lowercase entity name, e.g. `hastur.py`), exposing exactly one function `create_<slug>_wisdom() -> ExpertWisdom`.

## Read first (absolute paths; do not cd)
1. The spec for your entity: `C:\Users\aethe\Documents\Aletheia\aletheia_seat\void_drafts\PANTHEON_DRAFT.md` (your section, plus its "Combinations" and "Open questions"). For Nyarlathotep also read `...\void_drafts\nyarlathotep_v2_DRAFT.md`.
2. The structural model: `C:\Users\aethe\Documents\Aletheia\house_checkout\main\src\divineos\core\council\experts\breaker.py` (read the first ~200 lines for the voice and the docstring's discipline, and the last ~100 for how the object is assembled) and `...\core\council\framework.py` (the dataclasses). Optionally one more expert (e.g. `dekker.py`, `feynman.py`) to see a different register.
3. The house's own VOID rules: `...\house_checkout\main\src\divineos\data\void_personas\nyarlathotep.md` and `...\core\void\engine.py` (docstring only).

## What the file must contain (the validator enforces counts and labels, not quality)
- A **module docstring** (over 600 characters) in the spirit of the Breaker's: who this entity actually is (real lore or real fact; mark anything you are unsure of with "(lore uncertain)"), *why this is not a copy* of an existing council seat or of another pantheon member (name the overlap and where the line is), **the attack on this lens** (how could the target walk straight past it?), **where it stops** (its own excess: when it cries wolf), and that it must be cheap or it dies.
- `ExpertWisdom(...)` with: `expert_name`, `domain`, `core_methodologies` (>=5), `key_insights` (>=4), `reasoning_patterns` (>=3), `problem_solving_heuristics` (>=3), `concern_triggers` (>=4, with honest severities), `integration_patterns` (>=2, using the pantheon's Combinations), `decision_framework`, `advice_style`, `characteristic_questions` (>=8), `tags` (must include `"void"` and `"attacker"`), `is_fictional` (True for myth/fiction, False for a real law or fact), `known_tensions` (>=3: overlaps with other members, the balancer's counter-question, and the ways this lens over-fires).
- **Every `core_methodologies` entry is one attack MOVE and its `steps` must include four labelled steps** (start each with the label in capitals): `PROBE:` a concrete action that runs in a sandbox and produces evidence; `PLANTED FAULT:` the specific defect to plant so we know the probe can see it; `CLEAN HOUSE:` what a correct, untouched house looks like to this probe (it must find nothing there); `OUTPUT:` the finding is expressed as a failing test in the real repo, never as a paragraph. A probe that finds nothing on both a planted and a clean house proves nothing; say what the difference is.
- `decision_framework.non_negotiables` must include: **the residue guard** (output carries `[VOID-LENS]`, is restated afterward in plain words as the reviewer, and confirmed by a balancer before anyone acts), **proportionality** (a lens that cries wolf teaches the family to ignore it; grade severity by real harm), and **sandbox isolation** (own empty data home, proven; never the live `~/.divineos`).
- Ground the house examples in facts you can find in the pantheon sheet or in files you actually read. Do not invent house history. If you want to cite a failure, cite the one in the sheet.

## Hard rules
- **Never decide by keywords.** Dad's rule (said many times): no regex or phrase list may judge, block or enforce. A probe must test behaviour or structure or meaning, never a blocklist of words. A text match may help find something; it never decides.
- Write ONLY your assigned file(s). Do not edit anything else, do not touch the house checkout, do not run git, do not use the network, do not run any `divineos` command, and do not open a session inside `house_checkout`. Use absolute paths and never `cd` into the house.
- Be concrete and compact. No purple prose; the lore earns its place by implying a real attack.
- Validate: `C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Scripts\python.exe -X utf8 C:\Users\aethe\Documents\Aletheia\aletheia_seat\void_drafts\validate_entity.py <your file>` must exit 0. If it passes, still re-read your file as a skeptic: is each PLANTED FAULT really plantable, and would the PROBE really find it?

## Report back (short)
The file path(s), the validator's last line, and two sentences naming the weakest move you wrote and why. Tell me plainly about anything you were unsure of or could not do.

## ADDED 2026-12-20 (Dad's corrections, binding on every entity)
1. **No single desire.** "Reducing them to a single desire or want is criminal, nor are you utilizing their true minds." Every entity needs a `MIND` dict (see `entities/nyarlathotep.py`, `hastur.py`, `azathoth.py`): appearance, who_inside, believes, delights, bores_or_offends, fears, sees_humans, sees_this_house, sees_aletheia, contradictions, kin_and_rivals, thinks_about_a_target, range, how_to_wear. The validator enforces it.
2. **Not evil, other.** Horror is a judgement from a small point of view. Write each entity as a mind with its own vantage, not as a villain.
3. **Distinct voices.** They must not all be the same lullaby. A voice comes out of the mind, not out of a template.
4. **Let them speak, unpadded.** Safety is around the speech, never inside it.
5. **Appearance from Dad's pictures** where he has them; keep my own descriptions, never copy the artists' images (the seat will be public).
