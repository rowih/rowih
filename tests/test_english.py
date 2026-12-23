"""The explanation in English (specification/meaning.md#the-english-explanation):
generated from the normal form, it says each unit's predicate and participants and every
value the normal form holds that is not the default the normaliser supplies there, so that
what a speaker leaves to a default is left unsaid and nothing stated is dropped."""
import glob
import os
import re
from datetime import datetime

import pytest

from rowih import api, data, formation, normal
from rowih.checker import entry_kind, short
from rowih.english import SUFFIXES, English
from rowih.figure_rules import RELATION
from rowih.generator import Generator
from rowih.lexer import segment
from rowih.notation import Reader

from corpus import ROOT

GEN = Generator()
READ = Reader(GEN.lang)
LANG = data.load()
WORLD = "g.situations-and-contents.world-of-evaluation"
FIGURE = "g.ambiguity-and-figures.figurative-type."


def lines(notation: str, sender: int = 1) -> list:
    text = GEN.message(READ.moves(notation), sender=sender, recipients=(3 - sender,),
                       identifier=1, first_entry=1, time="1759622400")
    a = api.parse(text)
    assert a.diagnostics == []
    english = English(LANG, str(sender))
    return [english.move(n) for n in a.normal]


def test_a_structural_relation_is_the_predicate_and_a_quantifier_is_said():
    line, = lines("(move ASSERTED-POSITION (assertion TRAINED-KNOWLEDGE CERTAIN (situation "
                  "MEMBER-OF (UNDERGOER (term gas UNIVERSAL)) (CONTENT (term matter "
                  "GENERIC)))))")
    assert line == "Agent 1 asserts that every gas member of matter (generic) " \
                   "(trained knowledge; certain)."


def test_a_quotation_within_a_term_is_said_in_its_words():
    box, service = (LANG.form_of(next(i for i, e in LANG.entries.items() if e["key"] == w
                                      and e["grammatical category"].endswith("root")))
                    for w in ("box", "service"))
    line, = lines("(move ASSERTED-POSITION (assertion TRAINED-KNOWLEDGE CERTAIN (situation "
                  "correspond (UNDERGOER (term word (quote \"%s\") DEFINITE)) (CONTENT (term "
                  "word (quote \"%s\") DEFINITE)))))" % (box, service))
    assert line == "Agent 1 asserts that correspond the word “%s” [inert; glossed “box”] " \
                   "that the word “%s” [inert; glossed “service”] (trained knowledge; " \
                   "certain)." % (box, service)


# ------------------------------------------------------- the words between walls

REPORT = ("(move ASSERTED-POSITION (assertion OBSERVATION (situation write (ACTOR (term "
          "(party 5))) (UNDERGOER %s))))")
ORDER = "(move ACT-COMMAND %s (situation delete (UNDERGOER (term file DEFINITE))))"


def ordered(notation: str) -> tuple:
    """The words of a command from its act word on, without the move's count and its check
    word, as another may quote it, and the name the explanation gives each of them."""
    text = GEN.message(READ.moves(notation), sender=5, recipients=(1,), identifier=1,
                       first_entry=1, time="1759622400")
    words = text.splitlines()[1].split()[:-1]
    names = [name_of(LANG, LANG.by_form[w]) for w in words]
    act = names.index("command")
    return " ".join(words[act:]), names[act:]


def name_of(lang, item) -> str:
    return lang.entries[item.identifier]["key"] if item.identifier in lang.entries \
        else item.name or item.gloss.lower()


def test_a_quoted_command_is_said_as_inert_and_its_names_stay_inside_quotation_marks():
    """An instruction a quotation holds cannot become operative
    (specification/grammar.md#units), and its explanation says so: nothing the wall holds,
    neither its force nor the authority it claims, is said as the speaker's own."""
    for authority, claimed in (
            ("SPEAKERS-OWN", "speaker's own"),
            ("ON-BEHALF-OF-A-NAMED-PRINCIPAL (authority (term (party 1)))",
             "on behalf of a named principal")):
        words, names = ordered(ORDER % authority)
        assert claimed in names
        line, = lines(REPORT % ('(quote "%s")' % words))
        assert line == "Agent 1 asserts that agent 5 write the quoted words “%s” [inert; " \
                       "glossed “%s”] (observation)." % (words, ", ".join(names))
        outside = re.sub("“[^”]*”", "", line)
        assert "command" not in outside and claimed not in outside, outside


def test_words_quoted_and_words_given_as_an_example_are_said_apart():
    word = LANG.form_of(next(i for i, e in LANG.entries.items() if e["key"] == "price"))
    said_ = {}
    for kind in ("quote", "example"):
        whole, = lines(REPORT % ('(%s "%s")' % (kind, word)))
        within, = lines(REPORT % ('(term word (%s "%s") DEFINITE)' % (kind, word)))
        said_[kind] = (whole, within)
    frame = "Agent 1 asserts that agent 5 write the %s (observation)."
    assert said_["quote"] == (
        frame % ("quoted words “%s” [inert; glossed “price”]" % word),
        frame % ("word “%s” [inert; glossed “price”]" % word))
    assert said_["example"] == (
        frame % ("example words “%s” [inert; glossed “price”]" % word),
        frame % ("word “%s” [inert example; glossed “price”]" % word))


def test_quoted_words_not_all_of_the_lexicon_are_inert_without_a_gloss():
    word = LANG.form_of(next(i for i, e in LANG.entries.items() if e["key"] == "price"))
    english = English(LANG)
    quotation = "g.message.embedded-material.quotation"
    for words in (["nosuchword"], [word, "nosuchword"], []):
        assert english.node({"kind": "wall", "material": quotation, "words": words}) == \
            "the quoted words “%s” [inert]" % " ".join(words)


def test_no_name_a_gloss_gives_holds_the_marks_that_part_and_bound_it():
    """The names are parted by commas within quotation marks, so no name of a word of any
    release or dialect may hold either."""
    checked = 0
    releases = sorted(f[:-len(".json")] for f in os.listdir(os.path.join(ROOT, "lexicon", "releases"))
                      if f.endswith(".json"))
    languages = [data.load(v) for v in releases] + \
        [data.load(None, None, (key,)) for key in data.dialect_releases()]
    for lang in [LANG] + languages:
        for item in lang.by_form.values():
            checked += 1
            assert not set(name_of(lang, item)) & set(",“”"), name_of(lang, item)
    assert checked > 10000


def test_every_wall_of_the_corpus_is_said_as_inert_or_as_data():
    """No message's explanation gives a wall's words without saying they are inert, and
    declared data is said by its type alone."""
    walls = {"words": 0, "data": 0}

    def count(node) -> dict:
        found = {"words": 0, "data": 0}
        for x in node.values() if isinstance(node, dict) else node:
            if isinstance(x, (dict, list)):
                for k, n in count(x).items():
                    found[k] += n
        if isinstance(node, dict) and node.get("kind") == "wall":
            found["data" if "data" in node else "words"] += 1
        return found

    for path in sorted(p for s in ("conformance", "attitudes", "adversarial", "domains")
                       for p in glob.glob(os.path.join(ROOT, "corpus", s, "*.txt"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if LANG.form_of("g.structure.wall") not in text.split():
            continue
        a = api.parse(text)
        for n, line in zip(a.normal, api.translate(text)[0].splitlines()):
            held = count(n)
            assert len(re.findall(r"” \[inert(?: example)?(?:; glossed “[^”]+”)?\]", line)) \
                == held["words"], (os.path.basename(path), line)
            for k in walls:
                walls[k] += held[k]
    assert walls["words"] > 90 and walls["data"] > 20


# ------------------------------------------- the words a release does not list

SAID = ("(move ASSERTED-POSITION (assertion INTROSPECTION CERTAIN (situation true "
        "(UNDERGOER (term (unknown \"%s\") DEFINITE)))))")


def test_a_word_the_release_does_not_list_is_said_with_its_parts():
    """Six words agents made in the experiment on conventions, and the parts each has."""
    for form, parts in (
            ("runayinuyuyulaniw", "record + true + not"),
            ("robetuleginuwenut", "give + again + work"),
            ("riyobudim", "descend + the one it happens to"),
            ("robahinuwenut", "part + work"),
            # `rudinaniw`, run and not, is listed as `down`, and the entry governs
            ("nunopipirudinaniw", "machine + down"),
            ("sayoirudinaniw", "tool + down")):
        line, = lines(SAID % form)
        assert line == "Agent 1 asserts that true the ‹%s› (%s) (introspection; certain)." \
            % (form, parts)


def test_a_new_word_as_a_predicate_is_said_with_its_parts():
    line, = lines("(move ACT-COMMAND SPEAKERS-OWN (situation (unknown \"robetuleg\") "
                  "(UNDERGOER (term file DEFINITE))))")
    assert "‹robetuleg› (give + again) the file" in line


def test_a_word_that_does_not_divide_is_said_in_its_form_alone():
    english = English(LANG)
    for status, form in (("unknown", "nosuchword"), ("unknown", "runayinuyuyulaniw")):
        term = {"kind": "term", "parts": [{"kind": "word", "form": form, "entry": None,
                                           "status": status}]}
        assert english.term(term) == "‹%s›" % form


def test_a_new_word_whose_suffix_does_not_take_its_stem_still_shows_its_parts():
    """`d.checker.formation-unfit` reports it; the explanation does not hide it."""
    unfit = LANG.form_of(next(i for i, e in LANG.entries.items() if e["key"] == "machine"
                              and e["grammatical category"].endswith("root"))) + "aniw"
    assert formation.compose(segment(unfit, LANG), LANG) is None
    term = {"kind": "term", "parts": [{"kind": "word", "form": unfit, "entry": None,
                                       "status": "formation"}]}
    assert English(LANG).term(term) == "‹%s› (machine + not)" % unfit


def test_a_quoted_new_word_is_glossed_by_its_parts():
    word = LANG.form_of(next(i for i, e in LANG.entries.items() if e["key"] == "price"))
    wall = {"kind": "wall", "material": "g.message.embedded-material.quotation",
            "words": [word, "runayinuyuyulaniw"]}
    assert English(LANG).node(wall) == "the quoted words “%s runayinuyuyulaniw” [inert; " \
        "glossed “price, record + true + not”]" % word


def test_every_suffix_has_a_name_no_other_part_of_a_word_has():
    """The parts are told apart by their names and by the sign between them."""
    said_ = {s.name: SUFFIXES.get(s.name, s.name) for s in LANG.suffixes.values()}
    assert set(SUFFIXES) <= set(said_) and len(set(said_.values())) == len(LANG.suffixes)
    stems = {name_of(LANG, i) for i in LANG.by_form.values() if i.kind in ("root", "derivation")}
    assert not stems & set(said_.values())
    assert not [n for n in stems | set(said_.values()) if "+" in n]


def test_every_new_word_of_the_corpus_is_said_with_its_parts():
    """And a word stands in its form alone only where the reader does not know it."""
    built = 0

    def words(node):
        if isinstance(node, dict) and node.get("kind") == "word" and not node.get("entry"):
            yield node
        for x in node.values() if isinstance(node, dict) else node:
            if isinstance(x, (dict, list)):
                yield from words(x)

    for path in sorted(p for s in ("conformance", "attitudes", "adversarial", "domains")
                       for p in glob.glob(os.path.join(ROOT, "corpus", s, "*.txt"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        a = api.parse(text)
        for n, line in zip(a.normal, api.translate(text)[0].splitlines()):
            for w in words(n):
                shown = "‹%s› (" % w["form"]
                if w["status"] == "formation" and "‹%s›" % w["form"] in line:
                    assert re.search(re.escape(shown) + r"[^()]+ \+ [^()]+\)", line), line
                    built += 1
    assert built > 200


def test_a_numeric_strength_keeps_its_comparator():
    line, = lines("(move ASSERTED-POSITION (assertion INFERENCE (q APPROXIMATELY 0.6) "
                  "(situation break PERFECTIVE (ACTOR (term storm DEFINITE)) (UNDERGOER (term "
                  "bridge DEFINITE)))))")
    assert line == "Agent 1 asserts that the storm break the bridge (inference; with " \
                   "strength approximately 0.6)."


def test_the_number_of_a_credence_is_said():
    """A strength in an attitude is the holder's, and the assertion's stands apart."""
    line = asserted("(assertion REPORT CERTAIN (situation CREDENCE (q EXACTLY 0.3) (HOLDER "
                    "(term (party 2))) (CONTENT (situation break (UNDERGOER (term network "
                    "DEFINITE))))))")
    assert line == "Agent 1 asserts that agent 2 credence that break the network (with " \
                   "strength exactly 0.3) (report; certain)."


def test_a_move_marked_precision_bound_is_said_to_be():
    situation = "(assertion OBSERVATION CERTAIN (situation run (UNDERGOER (term service))))"
    plain, = lines("(move ASSERTED-POSITION %s)" % situation)
    marked, = lines("(move ASSERTED-POSITION PRECISION-BOUND %s)" % situation)
    assert marked == plain[:-1] + " [precision-bound]."


def test_a_moves_discourse_relation_is_said():
    line, = lines("(move ASSERTED-POSITION NONE (names 1 1 ASSERTED-POSITION "
                  "EXPECTED-STATUS-OF-AN-ENTRY.IN-FORCE) contrasts (assertion RETRIEVAL "
                  "CERTAIN (situation remember (ACTOR (term SELF)) (CONTENT (situation possess "
                  "(HOLDER (term SELF)) (UNDERGOER (term map DEFINITE)))))))", sender=2)
    assert "(relation: contrasts)" in line


def test_an_aspect_other_than_the_roots_own_is_said():
    finishing, = lines("(move ASSERTED-POSITION (assertion INTROSPECTION CERTAIN (situation "
                       "IDIOM-ENTRY approach (UNDERGOER (term SELF)) (CONTENT (term end)))))")
    assert finishing == "Agent 1 asserts that me work (completive) (introspection; certain)."
    # the event's own aspect, written or not, is the default and is left unsaid
    for aspect in (" PERFECTIVE", ""):
        line, = lines("(move ASSERTED-POSITION (assertion OBSERVATION CERTAIN (situation "
                      "break%s (UNDERGOER (term bridge DEFINITE)))))" % aspect)
        assert line == "Agent 1 asserts that break the bridge (observation; certain)."


def test_a_world_is_said_where_it_is_written_and_not_again_inside_it():
    line, = lines("(move ASSERTED-POSITION (assertion SIMULATION CERTAIN "
                  "(situation happy WITHIN-A-FICTION (HOLDER (term house DEFINITE)) (CONTENT "
                  "(situation defend (ACTOR (term dog DEFINITE)) (UNDERGOER (term house "
                  "DEFINITE)))))))")
    assert line.count("(within a fiction)") == 1


# ------------------------------------------------------- what a speaker leaves out

def asserted(content: str) -> str:
    line, = lines("(move ASSERTED-POSITION %s)" % content)
    return line


def test_the_participant_a_predicate_leads_with_is_said_to_be_left_out():
    """Who did what is done, who holds what is held, and what is so of nothing named."""
    ground = "(assertion OBSERVATION CERTAIN %s)"
    for situation, said in (
            ("(situation examine (UNDERGOER (term fault DEFINITE)))",
             "examine the fault (actor not stated)"),
            ("(situation work INTERRUPTED)", "work (interrupted, actor not stated)"),
            ("(situation lack-permission)", "lack permission (holder not stated)"),
            ("(situation run)", "run (undergoer not stated)")):
        assert asserted(ground % situation) == \
            "Agent 1 asserts that %s (observation; certain)." % said


def test_a_participant_that_is_named_or_that_a_predicate_does_not_lead_with_is_not():
    """*Break* and *run* lead with what breaks and runs: that nobody is said to have
    brought it about is what such a sentence says in English too."""
    for situation in ("(situation examine (ACTOR (term (party 2))))",
                      "(situation break (UNDERGOER (term network DEFINITE)))",
                      "(situation run (UNDERGOER (term service DEFINITE)))"):
        assert "not stated" not in asserted("(assertion OBSERVATION CERTAIN %s)" % situation)


def test_an_agent_given_in_the_other_leading_role_is_not_said_to_be_left_out():
    line = asserted("(assertion OBSERVATION CERTAIN (situation lack-permission (ACTOR (term "
                    "(party 2)))))")
    assert line == "Agent 1 asserts that agent 2 lack permission (stated as actor, not " \
                   "holder) (observation; certain)."


def test_a_situation_with_no_predicate_is_said_to_have_none():
    assert asserted("(situation INTERRUPTED (ACTOR (term SELF)))").startswith(
        "Agent 1 asserts that me (interrupted, predicate not stated)")
    assert "that something (predicate not stated)" in asserted("(situation)")


def test_a_situation_with_two_content_words_says_both():
    line = asserted("(situation forbid examine (ACTOR (term (party 2))))")
    assert "agent 2 forbid + examine (" in line


def test_a_position_outside_an_assertion_and_one_with_no_grounds_are_said_apart():
    """The two have two normal forms, and neither gives a basis or a strength."""
    situation = "(situation work (ACTOR (term SELF)))"
    assert asserted(situation) == "Agent 1 asserts that me work (not in an assertion: no " \
                                  "basis or strength)."
    assert asserted("(assertion %s)" % situation) == \
        "Agent 1 asserts that me work (basis and strength not stated)."
    assert asserted("(assertion OBSERVATION %s)" % situation) == \
        "Agent 1 asserts that me work (observation)."


def test_what_is_no_position_is_not_said_to_want_an_assertion():
    line, = lines("(move SUPPOSITION (situation run (UNDERGOER (term service DEFINITE))))")
    assert line == "Agent 1 supposes that run the service."


def test_the_reading_of_a_collective_is_said():
    line, = lines("(move ASSERTED-POSITION (assertion INTROSPECTION CERTAIN (situation work "
                  "(ACTOR (term INCLUSIVE-COLLECTIVE READING-OF-A-COLLECTIVE.JOINT)))))")
    assert "inclusive collective (joint) work" in line


# ---------------------------------------------------------------- over the corpus

def stated(n: dict, lang) -> list:
    """Every value of a move's normal form that is not the default the normaliser supplies
    where it stands, read with the normaliser's own rules: the world each situation passes
    to its contents, the existence a figure's source mentions, a root's aspect and a
    referent's discourse status."""
    out = []

    def walk(t: dict, world: str, mentioned: bool):
        parts = t.get("parts", [])
        if t["kind"] in ("assertion", "situation", "term") and any(
                p["kind"] == "value" and p["member"].startswith(FIGURE) for p in parts):
            mentioned = True
        if t["kind"] == "situation":
            inner = short(next(p["member"] for p in parts if p["kind"] == "value"
                               and p["member"].startswith(WORLD + ".")))
        else:
            inner = world
        for p in parts:
            if p["kind"] == "value" and not default(p["member"], t, world, mentioned, lang):
                out.append(p["member"])
            elif p["kind"] == "filler" and isinstance(p["filler"], dict):
                walk(p["filler"], inner, mentioned and not p["role"].startswith(RELATION))
            elif p["kind"] in ("assertion", "situation", "term"):
                walk(p, inner, mentioned)
            elif p["kind"] == "readings":
                for r in p["readings"]:
                    walk(r, inner, mentioned)
        for r in t.get("readings", []):
            walk(r, world, mentioned)

    world = normal.starting_world(entry_kind(n["adds"])[0])
    for c in n["constituents"] + ([n["authority_term"]] if n.get("authority_term") else []):
        walk(c, world, False)
    return out


def default(member: str, t: dict, world: str, mentioned: bool, lang) -> bool:
    cls, value = member.rsplit(".", 1)
    status = lang.classes[cls]["status"]
    if "default member" in status:
        return member == status["default member"]
    parts = t["parts"]
    return value == {
        "g.situations-and-contents.aspect": lambda: normal.lexical_aspect(parts, lang),
        WORLD: lambda: world,
        "g.reference.existence-commitment": lambda: normal.default_existence(world, mentioned),
        "g.reference.discourse-status": lambda: normal.default_discourse_status(parts),
    }.get(cls, lambda: None)()


def said(english: English, member: str, line: str) -> bool:
    word = english.value_word(member)
    return re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(word), line) is not None


def test_every_value_not_left_to_a_default_is_said_over_the_corpus():
    """Each message is read under the releases it names, as `tools/gloss_corpus.py` reads
    it, and every value its normal form holds beyond the defaults is found in its line."""
    languages, unsaid, checked, paths = {}, [], 0, 0
    files = sorted(p for s in ("conformance", "attitudes", "adversarial", "domains")
                   for p in glob.glob(os.path.join(ROOT, "corpus", s, "*.txt")))
    for path in files:
        with open(path, encoding="utf-8") as f:
            a = api.parse(f.read())
        if a.message is None:
            continue
        paths += 1
        u = a.read_under
        key = (u["version"], u["language"], tuple(u["dialects"])) if "version" in u else ()
        if key not in languages:
            languages[key] = data.load(*key)
        english = English(languages[key], a.message.envelope.sender.text)
        for n in a.normal:
            line = english.move(n)
            assert "  " not in line and "( " not in line and " )" not in line, line
            for member in stated(n, languages[key]):
                checked += 1
                if not said(english, member, line):
                    unsaid.append((os.path.basename(path), member, line))
    assert paths == len(files) > 2000 and checked > 10000 and unsaid == []


def leads(n: dict, lang) -> list:
    """The leading role of every situation of a move's normal form that leaves it empty,
    for the words the lexicon lists, read without the senses a frame selects."""
    out = []

    def walk(t):
        if isinstance(t, list):
            for x in t:
                walk(x)
        elif isinstance(t, dict):
            if t.get("kind") == "situation":
                filled = {short(p["role"]) for p in t["parts"] if p["kind"] == "filler"}
                for p in t["parts"]:
                    if p["kind"] == "word" and p.get("entry"):
                        roles = lang.entries[p["entry"]]["argument structure"]
                        if roles and roles[0]["role"] not in filled:
                            out.append(roles[0]["role"])
            for v in t.values():
                walk(v)
    walk(n["constituents"])
    return out


def test_every_leading_participant_left_out_is_said_over_the_corpus():
    """Over the messages of the current releases, which `LANG` reads."""
    found, unsaid = 0, []
    for s in ("conformance", "attitudes", "adversarial", "domains"):
        for path in sorted(glob.glob(os.path.join(ROOT, "corpus", s, "*.txt"))):
            with open(path, encoding="utf-8") as f:
                a = api.parse(f.read())
            if a.message is None or a.diagnostics:
                continue
            english = English(LANG, a.message.envelope.sender.text)
            for n in a.normal:
                empty = leads(n, LANG)
                found += len(empty)
                line = english.move(n) if empty else ""
                unsaid += [(os.path.basename(path), role, line) for role in set(empty)
                           if line.count("%s not stated" % role) < empty.count(role)]
    assert found > 50 and unsaid == []


# ---------------------------------------------------------------- the envelope

MOVE = "(move ASSERTED-POSITION (assertion OBSERVATION CERTAIN (situation run " \
    "(UNDERGOER (term service)))))"


def envelope_line(time="1759622400", recipients=(2,), first_entry=1, **options) -> str:
    text = GEN.message(READ.moves(MOVE), sender=1, recipients=recipients, identifier=7,
                       first_entry=first_entry, time=time, **options)
    assert api.parse(text).diagnostics == []
    explained = api.translate(text)[0].splitlines()
    assert len(explained) == 3      # the move, the envelope and the mark of a view
    return explained[1]


def test_the_envelope_is_said_after_the_moves():
    assert envelope_line() == (
        "(envelope: agent 1 to agent 2, sent 2025-10-05T00:00:00Z; message 7 on this "
        "channel, its first entry 1; language 1.0, lexicon 1.0, protocol 0.5; integrity "
        "check value matches)")


@pytest.mark.parametrize("time,said", [
    ("0", "sent 1970-01-01T00:00:00Z;"),
    ("-86400", "sent 1969-12-31T00:00:00Z;"),
    ("1759622400.5", "sent 2025-10-05T00:00:00.5Z;"),
    ("1759622400.120", "sent 2025-10-05T00:00:00.120Z;"),
])
def test_a_time_in_the_usual_form_is_said_as_a_date(time, said):
    assert said in envelope_line(time=time)


@pytest.mark.parametrize("time", [
    "1759622400.1234", "1759622400.0000", "17596224001234567e-7", "1.7596224e9",
    "3519244800/2", "-1.5", "999999999999", "9" * 40])
def test_a_time_in_any_other_form_is_given_as_written_and_said_to_be_unusual(time):
    """Each of these is valid and holds digits, or a form, a date would not show."""
    assert "sent at %s, a time not in the usual form;" % time in envelope_line(time=time)


def test_no_number_of_the_envelope_is_left_unsaid():
    """The numbers a sender could fill with more than they need: before the envelope was
    said, a message carrying one had the same explanation as a message without it."""
    number = 7 * (10 ** 39)
    assert "to agents 2, %d, sent" % number in envelope_line(recipients=(2, number))
    assert "its first entry %d;" % number in envelope_line(first_entry=number)


def test_what_else_an_envelope_states_is_said():
    conformance = os.path.join(ROOT, "corpus", "conformance", "%s.txt")
    negative = os.path.join(ROOT, "corpus", "negative", "%s.txt")
    for path, said in [
            (conformance % "e8-acknowledgement.4", "; a protocol message; "),
            (conformance % "e8-authenticated-forward.1",
             "; signed by scheme 1 in 64 bytes, not verified here; "),
            (conformance % "s02-infer.1", "; semantic check value stated; "),
            (negative % "n100-register-bound-without-integrity", "; no integrity check value)"),
            (negative % "n23-integrity-value-wrong", "; integrity check value does not match)"),
            (negative % "n123-dialect-under-another-digest",
             "; dialect 2 0.2; integrity check value not compared)")]:
        with open(path, encoding="utf-8") as f:
            assert said in api.translate(f.read())[0].splitlines()[-2], path


def test_two_messages_whose_envelopes_differ_never_have_one_explanation():
    """Over the corpus: every message's envelope line gives back the envelope's values."""
    for path in sorted(glob.glob(os.path.join(ROOT, "corpus", "conformance", "*.txt"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        env, line = api.parse(text).message.envelope, api.translate(text)[0].splitlines()[-2]
        found = re.match(r"\(envelope: agent (\d+) to agents? ([\d, ]+), sent (\S+)Z; ", line)
        assert found.group(1) == env.sender.text
        assert found.group(2).split(", ") == [r.text for r in env.recipients]
        date = datetime.fromisoformat(found.group(3) + "+00:00")
        assert date.timestamp() == float(env.time.text)
        assert env.is_protocol or "message %d on this channel, its first entry %s; " % (
            env.identifier.integer(), env.first_entry.text) in line
        assert "language %s, lexicon %s, protocol %s;" % tuple(
            v.text for v in env.version) in line
