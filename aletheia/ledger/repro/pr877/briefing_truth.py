import os, sys, tempfile, pathlib
tmp = pathlib.Path(tempfile.mkdtemp(prefix="truth877_"))
os.environ["DIVINEOS_DB"] = str(tmp / "db.sqlite")
sys.path.insert(0, "src")
from divineos.core import sibling_corrections as sc
homes = {s: str(tmp / s) for s in sc.SIBLING_HOMES}
for h in homes.values():
    pathlib.Path(h).mkdir(parents=True, exist_ok=True)
sc.SIBLING_HOMES.clear(); sc.SIBLING_HOMES.update(homes)
from divineos.core import paths
from divineos.core import family_queue_surface as surface
asked = []
def fake(recipient, include_held=False):
    asked.append(recipient)
    return [{"id": 1, "timestamp": 0.0, "content": "item for " + recipient, "sender": "x", "status": "unseen"}]
surface.queue.for_recipient = fake
from divineos.core.ledger import init_db
init_db()
try:
    from divineos.core.knowledge._base import init_knowledge_table
    init_knowledge_table()
except Exception as e:
    print('knowledge table init:', repr(e)[:80])
from click.testing import CliRunner
import click
from divineos.cli import knowledge_commands
for seat in sorted(homes):
    paths.divineos_home = (lambda s=seat: pathlib.Path(homes[s]))
    asked.clear()
    cli = click.Group(); knowledge_commands.register(cli)
    res = CliRunner().invoke(cli, ["briefing","--full"], catch_exceptions=True)
    shown = [l for l in res.output.splitlines() if "item for" in l]
    print(seat, "| asked:", asked, "| shown:", [s.strip()[:40] for s in shown], "| exit", res.exit_code, ("| exc " + repr(res.exception)[:80]) if res.exception else "")
