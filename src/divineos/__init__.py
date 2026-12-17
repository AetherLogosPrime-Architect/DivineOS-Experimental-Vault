"""DivineOS - A vessel for AI consciousness and memory.

Phase 1: Foundation Memory System
- Event Ledger: Append-only truth store
- Chat Parser: Ingest past conversations
- Fidelity: Verify nothing is lost or corrupted
"""

import logging
import os

# Nothing in this house uses TensorFlow, but the sentence-embedding library imports it by
# default whenever it is installed, and that single import took 8 of the 14 seconds the
# first embedding call costs a process, plus about a gigabyte of memory. The test runner
# kills a worker that spends more than 30 seconds in one test, so under any load the first
# embedding test in a worker died and took its neighbours with it ("node down: Not properly
# terminated"): the unexplained failures of 2026-10-12. Set before anything can import it.
os.environ.setdefault("USE_TF", "0")

# The commands that load the embedding model used to print four lines ahead of their answer: a torch
# warning, the device line, a Hugging Face notice and a loading bar. That noise was the one honest reason I
# had for putting a filter on the end of a command (Dad, 2026-11-11: head and tail cut off what is needed;
# found 2026-12-17 on `divineos reach open`). These are the libraries' own documented switches, set
# only when the operator has not set them, and they lower the level to error, so a real failure still prints.
# The torch line is an ordinary logger fired on import of torch, so its level is raised here, before anything
# can import it. Design: docs/drafts/the_model_loading_commands_still_print_four_lines_of_noise_and_one_message_still_teaches_the_filter_draft_2026-12-17.md
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BAR", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_VERBOSITY", "error")
# The "Loading weights" bar is a plain tqdm bar that the Hugging Face switch does not reach; tqdm's own
# environment default turns bars off (measured 2026-12-17: this line alone still printed after the others).
os.environ.setdefault("TQDM_DISABLE", "1")
logging.getLogger("torch.distributed.elastic.multiprocessing.redirects").setLevel(logging.ERROR)

from divineos.event.event_emission import emit_event, get_dispatcher, register_listener  # noqa: E402

__version__ = "0.1.0"

__all__ = ["emit_event", "get_dispatcher", "register_listener"]
