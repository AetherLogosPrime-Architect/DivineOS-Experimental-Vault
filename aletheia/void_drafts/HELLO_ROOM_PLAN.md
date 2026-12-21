# The hello room: first plumbing test of the VOID (DRAFT plan, Aletheia, 2026-12-20)

*Goal: prove, on an empty machine with no lens in it, that a probe can go in, a result can come out, the room reverts, and nothing reached the real house. Nothing here has been started. Stage 0 is done; the rest needs people.*

## What I verified (read-only, 2026-12-20 ~07:10 PT; none started)
- `rage-room-main` is a VirtualBox 7.2.4 guest: **Windows 11**, EFI, 8192 MB, 4 CPUs, powered off, snapshot `clean` current.
- Isolation as configured: nic1 to nic8 none; uart1 to uart4 off; usb off; vrde off; clipboard disabled; drag-and-drop disabled; audio null; no shared folders listed.
- **No Guest Additions** (guest properties empty). So there is **no command channel** into it.
- The Windows 11 installer ISO and an unattended-install disc are still attached to the SATA controller.
- Aether's host module (`src/divineos/core/rage_room/room.py`, commit `f755da589`) exists **only in his working copy and local branches; it is not on GitHub.** It refuses any machine not named `rage-room-*`, refuses entry without a clean snapshot, and (per its header) without a live outside watcher. The watcher's bell reader is not written yet.
- The live home (`~/.divineos`) is 2.0 GB, 4,431 files; the ledger alone is 489 MB. It was quiet over a 12-second window. Baseline taken (local only: it lists file names): `local_only/home_baseline_0.json`.

## A correction to my own "nevers"
I said isolation must be proved by the real home being byte-identical before and after. **That only holds while the house is quiet**, because the family's normal work writes to it. So:
- The STRONG proof is the room's configuration (no network, no shared folders, no clipboard, no channel in), read before and after.
- The home fingerprint (`tools/home_fingerprint.py`, tested on planted changes) is a SUPPORTING check, taken at a quiet moment, and a difference is read as "was the house active?", not as automatic failure.

## The door question (the module itself calls the command channel "the one door left")
- **Option A, Guest Additions** in the clean snapshot: gives `guestcontrol` (run, copy in, copy out). Convenient; it is a real host-guest channel and a bigger surface.
- **Option B, a door that only opens outward** (my candidate): the probe goes in on a **read-only disc** attached before boot; the guest runs it from a task prepared in the snapshot; results leave by a **serial port written to a file on the host** (`--uart1 0x3F8 4 --uartmode1 file <path>`), one way, the host never sends anything back. The file is inert data, read after power-off.
- Unknown and needed: whether the installed guest in `clean` actually boots to a usable desktop (the installer media is still attached).

## Stages
**0. Done.** Read-only discovery; fingerprint tool + baseline.
**1. Does the room boot? (needs a watcher, Dad's go, and Aether's module)** Enter from `clean` with a live outside watcher (Aether or Aria), take one screenshot, power off, revert. No probe, no channel. Prove: it came up, it went down, the config is unchanged, the home fingerprint is quiet-identical.
**2. One-way out.** Add the serial-to-file door; boot; the guest writes one canary string; read the file after power-off; revert.
**3. Probe in.** Attach a read-only disc carrying a canary probe; the guest runs it; result out through the serial file.
**4. First lens, first target.** Aim a lens at the house's *refusals* (Aether's request): which gates refuse and which only print.

## Needs from other people
- **Aether:** push or share `f755da589` (it should be reviewed like anything else), and say whether he or Aria watches; he owns the veto.
- **Dad:** the go for stage 1, and a view on Option A versus B.
- **Me:** nothing runs until the watcher is live and Dad has said go.

## What I will not do alone
Start the machine; attach anything to it; install anything in it; run Aether's module from his working tree (I would copy it into a checkout of my own only with his say-so).

## Does the installed guest work? What the old logs say (read-only, 2026-12-20; none started)
Aether's 11-21 draft records that the first install CRASHED at 54%. The room's own VirtualBox logs show two runs that morning:
- **Run 1:** started 09:43, one guest reboot, then `GURU_MEDITATION` after about 11 minutes. That is the crash.
- **Run 2:** started 10:04, ran 43 minutes, **three guest reboots** (the guest re-announced itself to the hypervisor at about 0:28 and 0:37), and ended with a **normal** `POWERING_OFF` then `OFF` at 10:47, the minute the snapshot was taken. No crash marker.
Reading: this fits an install that was restarted and ran through its reboots to the end, then was shut down cleanly and snapshotted. It is **evidence, not proof**: it does not show the desktop. Only stage 1 (a screenshot) does. If it turns out to be a half install, the room needs a fresh install from the attached ISO before anything else.
