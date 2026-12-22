"""The explanation in English (specification/meaning.md#the-english-explanation):
generated from the normal form, it says each unit's predicate and participants and every
value the normal form holds that is not the default the normaliser supplies there, so that
what a speaker leaves to a default is left unsaid and nothing stated is dropped."""
import glob
import os
import re

from rowih import api, data, normal
from rowih.checker import entry_kind, short
from rowih.english import English
from rowih.figure_rules import RELATION
from rowih.generator import Generator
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


def test_a_numeric_strength_keeps_its_comparator():
    line, = lines("(move ASSERTED-POSITION (assertion INFERENCE (q APPROXIMATELY 0.6) "
                  "(situation break PERFECTIVE (ACTOR (term storm DEFINITE)) (UNDERGOER (term "
                  "bridge DEFINITE)))))")
    assert line == "Agent 1 asserts that the storm break the bridge (inference; with " \
                   "strength approximately 0.6)."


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
