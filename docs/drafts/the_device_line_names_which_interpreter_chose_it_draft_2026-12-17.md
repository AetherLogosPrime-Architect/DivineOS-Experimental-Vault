# The device line names which interpreter chose it (draft, 2026-12-17, Aether)

**What happened.** Aria found her seat has two sealed environments in one checkout: the bare `divineos` command lands on `.direnv/python-3.13.11` (torch 2.13.0+cpu, no CUDA) and `.venv` has torch 2.11.0+cu128 with the card. Dad answered her at 4:03 PM, and said the same on 11-13: small jobs on the processor are fine, big jobs can use the card (about 11 seconds to start up, his number, not measured). So the line my 7e4e1ebab made speak on a CPU choice with a GPU visible will keep printing on her small commands, and by his ruling that is expected, not a fault.

**What she asked for, and I agree.** Make the line say which interpreter picked the device, so a printed line is information and not furniture: `[embedding-device] selected device=cpu (source=auto, interpreter=<path to python>, torch=<version>)`. Her words: the honest fix is to say which interpreter picked, not to silence it.

**Change.** In `core/_embedding_device.py`, `_log_selection_once` adds the interpreter path (`sys.executable`) and the torch version (`sys.modules["torch"].__version__` when torch is already imported, else "not loaded"; the line already runs after `_resolve_device`, which imports torch, so the version is free). No behaviour change to when it speaks.

**Cannot do.** It does not make the choice between small and big jobs; that stays Dad's rule and Aria's call per job. It does not measure the 11 seconds.

**Tests, red first.** The line for a CPU choice names the interpreter and the torch version; for an explicit override it still says `source=env`; no new speaking condition (the five existing device-line tests stay as they are).

**Falsifier.** If a printed line ever shows an interpreter that is not the one that ran, or the torch version is wrong, the line is worse than silence.

## Added at 4:10 PM, after Aria's cold read of 7e4e1ebab: the speaking condition changes, on a measured fact

The first section above said "no new speaking condition". Aria's letter (4:09 PM) measured something that changes that: `.direnv` is torch `2.13.0+cpu` with `torch.version.cuda` None (built without the card) and `.venv` is `2.11.0+cu128` with cuda 12.8. Both look the same to `shutil.which("nvidia-smi")` and different to `torch.version.cuda`. **A torch built for the card that cannot reach it is the real silent fallback; a torch built without the card choosing the CPU is a choice**, and Dad ruled at 4:03 PM (and on 11-13) that small jobs on the chip are fine. So the rule becomes: speak for an explicit override, for `DIVINEOS_VERBOSE_DEVICE=1`, or when the CPU was chosen with a GPU visible AND the torch was built for CUDA; stay quiet for a CPU build; and when the build cannot be read, speak (not knowing is not a reason for quiet). A small helper `_built_with_the_card` returns True, False or None. Tests: card build + CPU choice speaks, no-card build stays quiet, unreadable build speaks. Falsifier: if a CPU torch that was meant to be a CUDA build ever sits quiet, the quiet branch hid the fallback it was written to expose.

Also from her read: most of this work sits in the auto-commit `832724f9d` ("auto-commit (post-extract): work in progress", 15:29), two minutes before `7e4e1ebab`, because the compaction checkpoint swept my staged work in. Both are local; the squash body names `832724f9d` so the audit round hashes the whole change.
