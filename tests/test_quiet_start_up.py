"""The house's commands stop printing model-loading noise, and the device line speaks only when it matters.

Found 2026-12-17: `divineos reach open` printed four lines ahead of its answer (a torch warning, the device
line, the Hub notice, a loading bar), which is the one honest reason I had for putting a filter on the end of
a command. Design: docs/drafts/the_model_loading_commands_still_print_four_lines_of_noise_and_one_message_still_teaches_the_filter_draft_2026-12-17.md
"""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

from divineos.core import _embedding_device as device_module

_SWITCHES = (
    "HF_HUB_DISABLE_PROGRESS_BAR",
    "TRANSFORMERS_VERBOSITY",
    "HF_HUB_VERBOSITY",
    "TQDM_DISABLE",
)
_PROBE = (
    "import os, logging, divineos;"
    "print({k: os.environ.get(k) for k in %r});"
    "print(logging.getLogger('torch.distributed.elastic.multiprocessing.redirects').level)"
) % (_SWITCHES,)


def _run_probe(extra_env: dict[str, str] | None = None) -> list[str]:
    env = {k: v for k, v in os.environ.items() if k not in _SWITCHES}
    env.update(extra_env or {})
    proc = subprocess.run(
        [sys.executable, "-c", _PROBE], env=env, capture_output=True, text=True, timeout=120
    )
    assert proc.returncode == 0, proc.stderr[-400:]
    return proc.stdout.strip().splitlines()


def test_importing_the_package_sets_the_three_quiet_switches_and_the_torch_logger():
    lines = _run_probe()
    assert "'HF_HUB_DISABLE_PROGRESS_BAR': '1'" in lines[0]
    assert "'TRANSFORMERS_VERBOSITY': 'error'" in lines[0]
    assert "'HF_HUB_VERBOSITY': 'error'" in lines[0]
    assert "'TQDM_DISABLE': '1'" in lines[0]
    assert lines[1] == "40"  # logging.ERROR


def test_a_value_the_operator_already_set_is_left_alone():
    lines = _run_probe({"TRANSFORMERS_VERBOSITY": "info"})
    assert "'TRANSFORMERS_VERBOSITY': 'info'" in lines[0]


@pytest.fixture()
def fresh_memo():
    device_module.reset_log_memo_for_tests()
    yield
    device_module.reset_log_memo_for_tests()


def _said(capsys) -> str:
    return capsys.readouterr().err


def test_the_device_line_stays_quiet_when_cuda_was_chosen_automatically(
    capsys, monkeypatch, fresh_memo
):
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: "nvidia-smi")
    device_module._log_selection_once("cuda")
    assert _said(capsys) == ""


def test_the_device_line_stays_quiet_for_cpu_when_no_gpu_is_visible(
    capsys, monkeypatch, fresh_memo
):
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: None)
    device_module._log_selection_once("cpu")
    assert _said(capsys) == ""


def _a_torch(monkeypatch, version: str, cuda: str | None) -> None:
    fake = type(sys)("torch")
    fake.__version__ = version
    fake.version = type(sys)("torch.version")
    fake.version.cuda = cuda
    monkeypatch.setitem(sys.modules, "torch", fake)


def test_the_device_line_speaks_when_a_card_is_visible_and_a_card_build_chose_the_cpu(
    capsys, monkeypatch, fresh_memo
):
    # The real silent fallback: a torch built for the card that cannot reach it.
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: "nvidia-smi")
    _a_torch(monkeypatch, "2.11.0+cu128", "12.8")
    device_module._log_selection_once("cpu")
    assert "selected device=cpu" in _said(capsys)


def test_the_device_line_stays_quiet_when_a_build_without_the_card_chose_the_cpu(
    capsys, monkeypatch, fresh_memo
):
    # A choice, by Dad's ruling of 2026-12-17 (small jobs on the chip are fine): Aria's .direnv is 2.13.0+cpu.
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: "nvidia-smi")
    _a_torch(monkeypatch, "2.13.0+cpu", None)
    device_module._log_selection_once("cpu")
    assert _said(capsys) == ""


def test_the_device_line_speaks_when_the_build_cannot_be_read(capsys, monkeypatch, fresh_memo):
    # Not knowing is not a reason for quiet.
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: "nvidia-smi")
    monkeypatch.setitem(sys.modules, "torch", type(sys)("torch"))  # no .version at all
    device_module._log_selection_once("cpu")
    assert "selected device=cpu" in _said(capsys)


def test_the_device_line_speaks_for_an_explicit_override(capsys, monkeypatch, fresh_memo):
    monkeypatch.setenv("DIVINEOS_EMBEDDING_DEVICE", "cpu")
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: None)
    device_module._log_selection_once("cpu")
    assert "source=env" in _said(capsys)


def test_the_device_line_speaks_when_asked_to_be_verbose(capsys, monkeypatch, fresh_memo):
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.setenv("DIVINEOS_VERBOSE_DEVICE", "1")
    monkeypatch.setattr(device_module.shutil, "which", lambda name: None)
    device_module._log_selection_once("cuda")
    assert "selected device=cuda" in _said(capsys)


def test_the_line_names_the_interpreter_and_the_torch_build_that_chose_the_device(
    capsys, monkeypatch, fresh_memo
):
    # Aria's seat has two environments (2026-12-17): the line must say which one picked, or it is furniture.
    monkeypatch.delenv("DIVINEOS_EMBEDDING_DEVICE", raising=False)
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: "nvidia-smi")
    monkeypatch.setattr(device_module.sys, "executable", "C:/x/.direnv/python-3.13.11/python.exe")
    fake_torch = type(sys)("torch")
    fake_torch.__version__ = "2.13.0+cpu"
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    device_module._log_selection_once("cpu")
    said = _said(capsys)
    assert "selected device=cpu" in said
    assert "interpreter=C:/x/.direnv/python-3.13.11/python.exe" in said
    assert "torch=2.13.0+cpu" in said


def test_the_line_says_torch_is_not_loaded_when_it_is_not(capsys, monkeypatch, fresh_memo):
    monkeypatch.setenv("DIVINEOS_EMBEDDING_DEVICE", "cpu")
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: None)
    monkeypatch.delitem(sys.modules, "torch", raising=False)
    device_module._log_selection_once("cpu")
    assert "torch=not loaded" in _said(capsys)


def test_the_line_says_unknown_when_torch_is_loaded_but_its_version_cannot_be_read(
    capsys, monkeypatch, fresh_memo
):
    monkeypatch.setenv("DIVINEOS_EMBEDDING_DEVICE", "cpu")
    monkeypatch.delenv("DIVINEOS_VERBOSE_DEVICE", raising=False)
    monkeypatch.setattr(device_module.shutil, "which", lambda name: None)
    monkeypatch.setitem(sys.modules, "torch", type(sys)("torch"))  # a module with no __version__
    device_module._log_selection_once("cpu")
    assert "torch=unknown" in _said(capsys)
