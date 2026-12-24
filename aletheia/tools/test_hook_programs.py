"""The check that would have caught #586 must catch it, and must leave sound hooks alone."""
import hook_programs as hp

SOUND = '#!/bin/bash\n"$PYTHON_BIN" -c "\nimport sys\n# he said \\"stop\\"\nprint(sys.argv)\n" || true\n'
CUT = '#!/bin/bash\npython -c "\nimport sys\nrun(sys.argv,\n    # removed at his word: "so just remove it..".\n    1)\n" 2>/dev/null\n'


def test_a_quote_in_a_comment_that_cuts_the_program_is_caught_and_a_sound_hook_is_not(tmp_path):
    hooks = tmp_path / ".claude" / "hooks"
    hooks.mkdir(parents=True)
    (hooks / "sound.sh").write_text(SOUND, encoding="utf-8")
    assert hp.check(tmp_path) == (1, [])
    (hooks / "cut.sh").write_text(CUT, encoding="utf-8")
    count, bad = hp.check(tmp_path)
    assert count == 2 and [name for name, _, _ in bad] == [".claude/hooks/cut.sh"]


def test_a_python_call_named_in_a_comment_is_not_a_program(tmp_path):
    (tmp_path / "a.sh").write_text('# run it as python -c "not real (\n', encoding="utf-8")
    assert hp.check(tmp_path, ["a.sh"]) == (0, [])


def test_shell_values_and_words_inside_a_heredoc_do_not_count_against_a_hook(tmp_path):
    (tmp_path / "a.sh").write_text('python -c "$SCRIPT"\npython -c "x = $([ -n $A ] && echo True || echo False); y = ${B:-1}"\n'
                                   'cat <<EOF\nrun: python -c "\nbroken (\nEOF\n', encoding="utf-8")
    assert hp.check(tmp_path, ["a.sh"])[1] == []
