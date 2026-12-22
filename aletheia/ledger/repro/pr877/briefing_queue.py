"""#877: on ARIA's seat, what does the briefing's family-queue block show?  The briefing command calls
`format_for_briefing("aether")` (a typed seat name); the PR changed the function so that NO argument means 'the acting seat'.
Two real fake seat homes, one queue item for each seat, the real function, the real call the briefing makes.
usage: python -X utf8 -B briefing_queue.py <src>"""
import sys, os, tempfile, pathlib
root = pathlib.Path(tempfile.mkdtemp(prefix="bq877_"))
fake = root / "home"; (fake / ".divineos").mkdir(parents=True); (fake / ".divineos-aria").mkdir(parents=True)
os.environ["HOME"] = str(fake); os.environ["USERPROFILE"] = str(fake)
os.environ["DIVINEOS_HOME"] = str(fake / ".divineos-aria")          # ARIA'S SEAT: her data home
os.environ["DIVINEOS_DB"] = str(root / "ledger.db")
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core.family import queue
from divineos.core import family_queue_surface as fq
from divineos.core.sibling_audit_rounds import acting_seat
queue.write("aria", "aether", "ITEM-FOR-AETHER: please look at the stack test")
queue.write("aether", "aria", "ITEM-FOR-ARIA: your cold read of 905 is waiting")
print("acting seat as this code sees it:", acting_seat())
a = fq.format_for_briefing("aether")      # what knowledge_commands.py:1523 passes today
b = fq.format_for_briefing(None)          # what the function's own docstring says it should do
show = lambda t: "ITEM-FOR-ARIA" in t and "aria's item" or ("ITEM-FOR-AETHER" in t and "AETHER'S item" or ("(nothing)" if not t else t[:80]))
print("briefing as written (typed 'aether') shows:", show(a))
print("format_for_briefing(None), the acting seat, shows:", show(b))
