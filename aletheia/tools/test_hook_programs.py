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


def test_the_ways_aether_got_past_me_are_each_caught(tmp_path):
    ways = {
        "single": "python -c '\n# it\'s here\nx = 1\n'\n",
        "heredoc": "python - <<'EOF'\nbroken (\nEOF\n",
        "hookpy": '"$HOOKPY" -c "x = ("\n',
        "python3var": '"$PYTHON3" -c "x = ("\n',
        "xflag": 'python -X utf8 -c "x = ("\n',
        "longflag": 'python --check-hash-based-pycs always -c "x = ("\n',
        "nextline": 'python \\\n  -c "x = ("\n',
    }
    missed = [n for n, src in ways.items() if not hp.broken_in(src, n)]
    assert missed == []


def test_a_program_i_cannot_read_is_said_not_passed_over(tmp_path):
    assert hp.unread('PROG="x = ("\npython -c "$PROG"\n') == [2]


def test_a_program_only_mentioned_is_not_read_as_one(tmp_path):
    said = ("# lives in a `python - <<'PYEOF'` HEREDOC, don't\n"
            "echo 'investigate: python -c '\"'\"'from x import y ('\"'\"' now'\n"
            "OUT=\"$(python - <<'PYEOF'\nx = 1\nPYEOF\n)\"\n")
    assert hp.broken_in(said) == []


def test_looking_at_nothing_is_said_out_loud(tmp_path):
    hook = tmp_path / "a.sh"
    hook.write_text("echo hi\n", encoding="utf-8")
    assert "not a folder" in hp.could_not_look(hook)
    assert "not in that tree" in hp.could_not_look(tmp_path, ["gone.sh"])
    assert "no hooks" in hp.could_not_look(tmp_path)
    assert hp.could_not_look(tmp_path, ["a.sh"]) == ""
