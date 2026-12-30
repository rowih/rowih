"""Warnings: advice on a valid message, which refuses nothing
(specification/conformance.md#the-warnings). The one there is points to a claim made by
inference that names no premise."""
import json
import os

import pytest

from rowih import api, cli
from rowih.diagnostics import CODES, STANDS, WARNINGS
from rowih.server_tools import Offer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = "w.checker.premise-not-named"
HELD = "ASSERTED-POSITION EXPECTED-STATUS-OF-AN-ENTRY.IN-FORCE"
SAFE = "(situation safe (UNDERGOER (term file DEFINITE)))"
BARE = "(move ASSERTED-POSITION (assertion INFERENCE CERTAIN %s))" % SAFE
ENTRY = "(PREMISE (names 1 4 %s))" % HELD
FACT = "(PREMISE (situation delete (UNDERGOER (term file DEFINITE))))"


def written(notation: str, **envelope):
    values = dict(sender=1, recipients=(2,), time="1759622400", identifier=5, first_entry=9)
    text, diagnostics = api.write(notation, api.Envelope(**dict(values, **envelope)))
    assert diagnostics == [], [d.as_text() for d in diagnostics]
    return text


def check_value(text: str) -> tuple:
    """Where the integrity check value of a message starts and ends."""
    words = api.parse(text).message.envelope.integrity_words
    return words[0].span.start, words[-1].span.end


def codes(notation: str) -> list:
    return [w.code for w in api.parse(written(notation)).warnings]


def test_an_inference_with_no_premise_is_valid_and_draws_a_warning():
    text = written(BARE)
    a = api.parse(text)
    assert a.ok and api.validate(text) == []
    warning, = a.warnings
    assert warning.code == CODE and warning.recoverability == STANDS
    # it points to the word that states the basis, and says what is missing
    assert text[warning.location.start:warning.location.end] == "tilase"
    assert "premise" in warning.as_text() and "inferred from" in warning.as_text()


@pytest.mark.parametrize("premise", [ENTRY, FACT])
def test_an_inference_that_names_its_premise_draws_none(premise):
    assert codes(BARE.replace("CERTAIN", "CERTAIN " + premise)) == []


def test_a_source_is_no_premise():
    source = "(SOURCE (term (party 3)))"
    assert codes(BARE.replace("CERTAIN", "CERTAIN " + source)) == [CODE]


@pytest.mark.parametrize("basis", ["OBSERVATION", "RETRIEVAL", "COMPUTATION", "SIMULATION",
                                   "TRAINED-KNOWLEDGE", "SOURCE-LOST", ""])
def test_only_an_inference_draws_it(basis):
    assert codes(BARE.replace("INFERENCE", basis)) == []


def test_each_claim_is_judged_by_itself():
    claim = "(assertion INFERENCE CERTAIN %s)" % SAFE
    named = claim.replace("CERTAIN", "CERTAIN " + ENTRY)
    assert codes("(move ASSERTED-POSITION %s %s)" % (claim, named)) == [CODE]
    assert codes(BARE + " " + BARE) == [CODE, CODE]


def test_an_answer_that_names_only_the_question_draws_it():
    # the entry an answer names is the question, which is not what the answer rests on
    answer = "(move ACT-ANSWER (names 2 5 ISSUE QUESTION OPEN) %s)"
    claim = "(assertion INFERENCE CERTAIN%s " + SAFE + ")"
    assert codes(answer % (claim % "")) == [CODE]
    assert codes(answer % (claim % (" " + ENTRY))) == []


def test_a_withdrawal_a_summary_and_a_conclusion_draw_none():
    claim = "(assertion INFERENCE CERTAIN %s)" % SAFE
    named = "(names 1 4 %s)" % HELD
    withdrawal = "(move ACT-WITHDRAWAL %s %s)" % (named, claim)
    summary = "(move SUMMARY NONE %s %s)" % (named, claim)
    conclusion = "(move ASSERTED-POSITION NONE %s concludes %s)" % (named, claim)
    assert [codes(m) for m in (withdrawal, summary, conclusion)] == [[], [], []]
    # any other relation says how the moves stand together, not what the claim rests on
    assert codes(conclusion.replace("concludes", "elaborates")) == [CODE]


def test_a_message_that_is_refused_draws_none():
    # a warning says that the message is valid, which would be false of these
    folder = os.path.join(ROOT, "corpus", "negative")
    for name in sorted(n for n in os.listdir(folder) if n.endswith(".txt")):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            a = api.parse(f.read())
        assert a.ok or a.warnings == [], name
    # nor does one that reads well and carries the check value of another message
    text, other = (written(BARE, integrity=True, time=t) for t in ("1759622400", "1759622401"))
    (start, end), (first, last) = map(check_value, (text, other))
    a = api.parse(text[:start] + other[first:last] + text[end:])
    assert [d.code for d in a.diagnostics] == ["d.check-values.integrity-mismatch"]
    assert a.moves and api.parse(text).warnings and a.warnings == []


def test_what_a_move_only_mentions_draws_none():
    quoted = "(quote \"%s\")" % written(BARE).split("\n")[1]
    mention = ("(move ASSERTED-POSITION (assertion OBSERVATION CERTAIN (situation write "
               "(ACTOR (term (party 3))) (CONTENT %s))))" % quoted)
    assert codes(mention) == []


def test_the_server_gives_the_warnings_and_calls_the_message_valid():
    offer = Offer(clock=lambda: 1759622400)
    sent = offer.write({"notation": BARE, "sender": 1, "recipients": [2]}).structured
    read = offer.parse({"text": sent["message"]}).structured
    checked = offer.validate({"text": sent["message"]}).structured
    for result in (sent, read, checked):
        assert result["ok"] is True and result["diagnostics"] == []
        assert [w["code"] for w in result["warnings"]] == [CODE]
        json.dumps(result["warnings"])


def test_the_command_prints_the_warning_and_succeeds(tmp_path, capsys):
    notation, message = tmp_path / "moves.txt", tmp_path / "message.txt"
    notation.write_text(BARE, encoding="utf-8")
    assert cli.main(["write", str(notation), "--sender", "1", "--recipients", "2"]) == 0
    out, err = capsys.readouterr()
    assert err.startswith("warning: " + CODE) and err.count("\n") == 1
    message.write_text(out, encoding="utf-8")
    for command in ("validate", "parse", "analyze"):
        assert cli.main([command, str(message)]) == 0
        assert capsys.readouterr().err.startswith("warning: " + CODE)


def test_the_registry_holds_the_warnings_that_are_given_and_the_specification_lists_them():
    with open(os.path.join(ROOT, "python", "rowih", "discourse_rules.py"),
              encoding="utf-8") as f:
        rules = f.read()
    assert [c for c in WARNINGS if '"%s"' % c not in rules] == []
    assert not set(WARNINGS) & set(CODES) and all(c.startswith("w.") for c in WARNINGS)
    with open(os.path.join(ROOT, "specification", "conformance.md"), encoding="utf-8") as f:
        chapter = f.read()
    assert all("| `%s` | %s |" % row in chapter for row in WARNINGS.items())
