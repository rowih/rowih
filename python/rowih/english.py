"""The explanation in English (specification/meaning.md#the-english-explanation):
generated deterministically from the normal form, a view marked as its generating
receiver's, never an encoding and never parsed back into the language.

It says each unit's predicate and participants and every value the normal form holds that
is not the default the normaliser supplies where the value stands, so that what a speaker
leaves to a default is left unsaid in English too and nothing a speaker or an entry's
expansion states is dropped. What a speaker leaves out that has no default is said to be
left out, where a reader would otherwise fill it in: the participant a predicate leads with,
and the grounds of a position."""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from . import formation, normal, senses
from .checker import entry_kind, move_class, short
from .data import Language, load
from .figure_rules import RELATION, figure_type
from .lexer import segment

WORLD = "g.situations-and-contents.world-of-evaluation"
QUANTIFIER = "g.situations-and-contents.quantifier"
# the determiner a quantifier is said with; one English has no determiner for is said by
# its name after the noun
DETERMINERS = {"definite": "the", "indefinite": "a", "universal": "every",
               "existential": "some", "distributive": "each"}
PERSONS = {"self": "me", "interlocutor": "you"}
# what a suffix is said as, where its name in the lexicon is a grammarian's term or, as
# *agent* does, reads as something else among agents
SUFFIXES = {"agent": "the one that does it", "undergoer": "the one it happens to",
            "privative": "not", "nominalisation": "that it holds",
            "verbalisation": "to act by it", "adjectivisation": "of that kind",
            "honorific": "with deference", "causative": "make it happen",
            "reversative": "undo it", "repetitive": "again", "potential": "can be done"}
# the usual form of a communication time: whole seconds, or a fraction to the millisecond
USUAL_TIME = re.compile(r"0|-?[1-9][0-9]{0,11}|(0|[1-9][0-9]{0,11})\.[0-9]{1,3}")
# the classes whose value is said as its situation's predicate
PREDICATES = ("g.attitudes-and-aims.kind-of-attitude", "g.force.kind-of-normative-entry",
              "g.situations-and-contents.structural-relation")
# the role each of them leads with, as a word's entry gives its roles in their order
LEADS = dict(zip(PREDICATES, ("holder", "holder", "undergoer")))
STANDING = ("g.standing.basis", "g.standing.strength")
# what a move adds that its speaker answers for with a basis and a strength
POSITIONS = ("asserted-position", "conceded-position", "summary")

ACT_NAMES = [
    # (adds, sub, change, outcome) -> act; None matches anything
    (("issue", "question", None, None), "asks"),
    (("issue", "request", None, None), "requests"),
    (("issue", "proposal", None, None), "proposes"),
    (("issue", "challenge", None, None), "challenges"),
    (("normative-entry", "obligation", None, None), "commands"),
    (("normative-entry", "commitment", None, None), "commits"),
    (("normative-entry", "permission", None, None), "permits"),
    (("normative-entry", "assignment", None, None), "delegates"),
    (("normative-entry", "recommendation", None, None), "recommends"),
    (("setting", None, None, None), "declares"),
    (("supposition", None, None, None), "supposes"),
    (("summary", None, None, None), "summarises"),
    (("conceded-position", None, None, None), "concedes"),
    (("asserted-position", None, "resolution", "answer"), "answers"),
    (("asserted-position", None, "resolution", "settlement"), "reports complete"),
    (("asserted-position", None, "lowering", None), "corrects itself"),
    (("asserted-position", None, None, None), "asserts"),
    (("nothing-beyond-its-own-record", None, "resolution", "acceptance"), "accepts"),
    (("nothing-beyond-its-own-record", None, "resolution", "rejection"), "rejects"),
    (("nothing-beyond-its-own-record", None, "resolution", "settlement"), "settles"),
    (("nothing-beyond-its-own-record", None, "resolution", "failure"), "reports failure of"),
    (("nothing-beyond-its-own-record", None, "lowering", None), "withdraws"),
    (("nothing-beyond-its-own-record", None, "acknowledgement", None), "acknowledges"),
]


class English:
    def __init__(self, lang: Language | None = None, sender: str = "1"):
        self.lang = lang or load()
        self.sender = sender
        self.in_source = False      # within the source of a marked figure
        self.world = "actual"       # the world of the enclosing content

    def envelope(self, env, confidence: str) -> str:
        """What the envelope states, each value of it, since the moves' explanations hold
        none: a reader of the English alone would otherwise not see a time, a number or a
        signature that carries more than it needs to."""
        to = [r.text for r in env.recipients]
        parts = ["agent %s to agent%s %s, sent %s"
                 % (env.sender.text, "s" if len(to) > 1 else "", ", ".join(to),
                    sent(env.time.text)),
                 "a protocol message" if env.is_protocol else
                 "message %d on this channel, its first entry %s"
                 % (env.identifier.integer(), env.first_entry.text),
                 "language %s, lexicon %s, protocol %s"
                 % tuple(v.text for v in env.version)]
        parts += ["dialect %s %s" % (n.text, v.text) for n, v, _ in env.dialects]
        if env.forwarded is not None:
            parts.append("forwarded")
        if env.semantic is not None:
            parts.append("semantic check value stated")
        if env.authentication is not None:
            parts.append("signed by scheme %s in %d bytes, not verified here"
                         % (env.authentication.scheme.text, len(env.authentication.signature)))
        parts.append("no integrity check value" if env.integrity is None else
                     "integrity check value %s" % {
                         "verified": "matches", "lowered": "does not match"}.get(
                             confidence, "not compared"))
        return "(envelope: %s)" % "; ".join(parts)

    def value_word(self, member: str) -> str:
        """The words a value is said with."""
        cls, value = member.rsplit(".", 1)
        if cls == QUANTIFIER and value in DETERMINERS:
            return DETERMINERS[value]
        if member == "g.situations-and-contents.polarity.negative":
            return "not"
        if cls == "g.reference.person" and value in PERSONS:
            return PERSONS[value]
        return self.lang.items[member].name

    def is_default(self, member: str, unit: dict) -> bool:
        """Whether the normaliser supplies the value where it stands in `unit`: its class's
        default member, or the default its place fixes (normal.py)."""
        cls, value = member.rsplit(".", 1)
        status = self.lang.classes[cls]["status"]
        if "default member" in status:
            return member == status["default member"]
        if cls == "g.situations-and-contents.aspect":
            return value == normal.lexical_aspect(unit["parts"], self.lang)
        if cls == WORLD:
            return value == self.world
        if cls == "g.reference.existence-commitment":
            return value == normal.default_existence(self.world, self.in_source)
        if cls == "g.reference.discourse-status":
            return value == normal.default_discourse_status(unit["parts"])
        return False

    def key(self, ident, unit: dict | None = None):
        """A word's key, in the conventional sense its unit's frame selects where it has
        one (specification/lexicon.md#figurative-senses-and-conceptual-mappings), and in
        its basic sense inside a figure's source, which the figure's mark asks to be read
        by comparison with it."""
        return self.lang.entries[self.read_as(ident, unit)]["key"]

    def read_as(self, ident, unit: dict | None):
        """The entry a word of a unit is read as: a sense its unit's frame selects is the
        sense of the word that heads the unit, and of no other word in it."""
        head = senses.head_word(unit) if unit is not None and not self.in_source else None
        if head is not None and head["entry"] == ident:
            return senses.sense_of(unit, self.lang) or ident
        return ident

    def lead(self, p: dict, unit: dict) -> str | None:
        """The role a predicate's entry gives first, or its formation's meaning: the
        participant the situation is foremost about, which is the actor of *examine* and
        the undergoer of *run*. None for a word that takes no role or that is unknown."""
        if p.get("entry"):
            entry = self.lang.entries.get(self.read_as(p["entry"], unit))
            roles = entry["argument structure"] if entry else []
        else:
            morphemes = segment(p["form"], self.lang) \
                if p.get("status") == "formation" else None
            meaning = formation.compose(morphemes, self.lang) if morphemes else None
            roles = meaning["arguments"] if meaning else []
        return roles[0]["role"] if roles else None

    def word(self, p: dict, unit: dict) -> str:
        """A word by its entry's key; one the release does not list in its own form, with
        the parts it is built from, so that a reader of the English alone meets no word it
        cannot see into; and an unknown word in its form alone."""
        if p.get("entry"):
            return self.key(p["entry"], unit)
        parts = self.parts(p["form"]) if p.get("status") == "formation" else None
        return "‹%s›" % p["form"] + (" (%s)" % parts if parts else "")

    def parts(self, form: str) -> str | None:
        """The names of the parts a word is read from, in their order, each suffix after
        the stem it changes; None where the word does not divide. A listed word within it
        is one part, since its entry governs (specification/lexicon.md#word-formation)."""
        def names(meaning: dict) -> list:
            if "entry" in meaning:
                ident = meaning["entry"]
                return [self.key(ident) if ident in self.lang.entries
                        else self.lang.items[ident].name]
            base, last = meaning["parts"]
            if meaning["mechanism"] == "compound":
                return names(base) + names(last)
            return names(base) + [SUFFIXES.get(meaning["mechanism"], self.key(last))]

        morphemes = segment(form, self.lang)
        if morphemes is None:
            return None
        meaning = formation.compose(morphemes, self.lang)
        # a word whose suffix does not take its stem has parts and no meaning
        return " + ".join(names(meaning) if meaning else [
            SUFFIXES.get(m.name, m.name) if m.kind == "suffix" else m.name
            for m in morphemes if m != "linker"])

    def act(self, t: dict) -> str:
        adds, sub = entry_kind(t["adds"])
        change = [short(c) for c in t["change"]]
        c = change[0] if change else None
        outcome = change[1] if c == "resolution" and len(change) > 1 else None
        # the most specific description first: those that state a change and an outcome
        ordered = sorted(ACT_NAMES, key=lambda e: (e[0][2] is None, e[0][3] is None))
        if c == "resolution" and outcome == "acceptance":
            return "accepts"
        for (a, s, ch, out), name in ordered:
            if a == adds and (s is None or s == sub) and (ch is None or ch == c) and \
                    (out is None or out == outcome):
                return name
        return "says"

    def move(self, t: dict) -> str:
        self.world = normal.starting_world(entry_kind(t["adds"])[0])
        speaker = "Agent %s" % self.sender
        verb = self.act(t)
        bits = []
        cls = move_class(t)
        if t.get("named"):
            bits.append(self.ref(t["named"]))
        bits += [self.ref(r) for r in t.get("also_named", [])]
        position = entry_kind(t["adds"])[0] in POSITIONS
        content = "; ".join(self.node(c) + (
            " (not in an assertion: no basis or strength)" if position and bare(c) else "")
            for c in t["constituents"])
        sentence = "%s %s" % (speaker, verb)
        if bits:
            sentence += " " + ", ".join(bits)
        if content:
            sentence += (": " if bits else " that ") + content
        if t.get("relations"):
            sentence += " (relation: %s)" % ", ".join(self.key(r) for r in t["relations"])
        if t.get("authority"):
            authority = self.lang.items[t["authority"]].name
            if t.get("authority_term"):
                authority += ", %s" % self.node(t["authority_term"])
            sentence += " (authority: %s)" % authority
        if t.get("deadline"):
            sentence += " (deadline: %s)" % self.spec(t["deadline"])
        tags = [k for k in ("operative", "pending", "de-escalating") if cls[k]]
        if t.get("precision_bound"):
            tags.append("precision-bound")
        if tags:
            sentence += " [%s]" % ", ".join(tags)
        return sentence + "."

    def ref(self, r: dict) -> str:
        if r["target"] == "message":
            return "message %s of agent %s" % (r["number"], r["author"])
        if r["target"] == "serial":
            text = "message %s of agent %s's channel to %s" % (
                r["number"], r["author"], ", ".join(r["recipients"]))
            return "the mention of " + text if r["ref"] == "mentions" else text
        kind = " ".join(self.lang.items[i].name for i in r.get("expected", []))
        who = "its own" if r["author"] == self.sender else "agent %s's" % r["author"]
        text = "%s %s (entry %s)" % (who, kind or "entry", r["number"])
        if r["ref"] == "mentions":
            text = "the mention of " + text
        if r.get("part") is not None:
            text += ", part %d" % r["part"]
        return text

    def node(self, t: dict) -> str:
        k = t["kind"]
        if k in ("assertion", "situation", "term") and figure_type(t) is not None and \
                not self.in_source:
            self.in_source = True
            try:
                return self.node(t)
            finally:
                self.in_source = False
        if k == "assertion":
            return self.assertion(t)
        if k == "situation":
            return self.situation(t)
        if k == "term":
            return self.term(t)
        if k == "same":
            return "the same thing (%d)" % t["name"]
        if k == "readings":
            kind = self.lang.items[t["ambiguity"]].name
            return "either %s (%s ambiguity)" % (" or ".join(self.node(r) for r in t["readings"]),
                                                kind)
        if k == "wall":
            if "data" in t:
                return "data of type %s" % t["type"]
            return "the %s words %s" % ("example" if short(t["material"]) == "example"
                                        else "quoted", self.quoted(t))
        if k == "ref":
            return self.ref(t)
        return k

    def assertion(self, t: dict) -> str:
        grounds = []
        sits = []
        if not any(p["kind"] == "quantity" or p["kind"] == "value"
                   and p["member"].rsplit(".", 1)[0] in STANDING
                   and not self.is_default(p["member"], t) for p in t["parts"]):
            grounds.append("basis and strength not stated")
        for p in t["parts"]:
            if p["kind"] == "value":
                if not self.is_default(p["member"], t):
                    grounds.append(self.value_word(p["member"]))
            elif p["kind"] == "quantity":
                grounds.append(self.strength(p, t))
            elif p["kind"] == "time":
                grounds.append("%s %s" % (self.lang.items[p["index"]].name, self.spec(p["spec"])))
            elif p["kind"] == "filler":
                grounds.append("%s: %s" % (self.lang.items[p["role"]].name, self.filler(p)))
            elif p["kind"] in ("situation", "same", "readings"):
                sits.append(self.node(p))
        text = " and ".join(sits)
        if grounds:
            text += " (%s)" % "; ".join(grounds)
        return text

    def strength(self, p: dict, unit: dict) -> str:
        """A strength given as a number, of an assertion or of the attitude it reports."""
        calibrated = " as agent %s calibrates it" % p["calibration"] \
            if p.get("calibration") else ""
        number = p["number"].replace("~", " to ")
        if p.get("comparator") and not self.is_default(p["comparator"], unit):
            number = "%s %s" % (self.value_word(p["comparator"]), number)
        return "with strength %s%s" % (number, calibrated)

    def situation(self, t: dict) -> str:
        """The situation in its world, which the values of its contents are read in."""
        outer = self.world
        self.world = next((short(p["member"]) for p in t["parts"] if p["kind"] == "value"
                           and p["member"].startswith(WORLD + ".")), outer)
        try:
            return self._situation(t, outer)
        finally:
            self.world = outer

    def _situation(self, t: dict, outer: str) -> str:
        # every word a situation is headed by, where it holds more than one
        preds, leads = [], []
        relation = negative = False
        roles = {}
        mods = []
        connective = None
        for p in t["parts"]:
            if p["kind"] == "word":
                preds.append(self.word(p, t))
                leads.append(self.lead(p, t))
            elif p["kind"] == "filler":
                roles.setdefault(short(p["role"]), []).append(self.filler(p))
            elif p["kind"] == "value":
                ident = p["member"]
                c = ident.rsplit(".", 1)[0]
                if c == WORLD:
                    if short(ident) != outer:
                        mods.append(self.value_word(ident))
                elif c == "g.situations-and-contents.connective":
                    connective = self.value_word(ident)
                elif c in PREDICATES:
                    preds.append(self.value_word(ident))
                    leads.append(LEADS[c])
                    relation = relation or c == PREDICATES[2]
                elif self.is_default(ident, t):
                    continue
                elif ident.endswith("polarity.negative"):
                    negative = True
                else:
                    mods.append(self.value_word(ident))
            elif p["kind"] == "quantity":
                mods.append(self.strength(p, t))
            elif p["kind"] == "time":
                mods.append("%s %s" % (self.lang.items[p["index"]].name, self.spec(p["spec"])))
        mods += [unfilled(r, roles) for r in dict.fromkeys(leads) if r and r not in roles]
        if not preds and connective is None:
            mods.append("predicate not stated")
        if connective and "content" in roles:
            core = (" %s " % connective).join(roles.pop("content"))
            if negative:
                core = "not (%s)" % core
        else:
            # a structural relation holds between its undergoer and its content
            subjects = ("actor", "holder") + (("undergoer",) if relation else ())
            subject = next((r for r in subjects if r in roles), None)
            pieces = [roles[subject].pop(0) if subject else "", "not" if negative else "",
                      " + ".join(preds)]
            if subject and not roles[subject]:
                del roles[subject]
            for role in ("undergoer", "recipient", "instrument", "content"):
                prefix = {"recipient": "to ", "instrument": "with ",
                          "content": "" if relation else "that "}.get(role, "")
                pieces += [prefix + v for v in roles.pop(role, [])]
            core = " ".join(x for x in pieces if x) or "something"
        if "condition" in roles:
            core += " if " + " and ".join(roles.pop("condition"))
        for role, vals in roles.items():
            core += " (%s: %s)" % (role, ", ".join(vals))
        if mods:
            core += " (%s)" % ", ".join(mods)
        return core

    def filler(self, p: dict) -> str:
        """A role's filler; what a figure means is outside its source, and is read with
        the senses its frames select."""
        if not p["role"].startswith(RELATION):
            return self.node(p["filler"])
        outer, self.in_source = self.in_source, False
        try:
            return self.node(p["filler"])
        finally:
            self.in_source = outer

    def term(self, t: dict) -> str:
        words, determiners, mods = [], [], []
        for p in t["parts"]:
            k = p["kind"]
            if k == "word":
                words.append(self.word(p, t))
            elif k == "party":
                words.append("me" if p["number"] == self.sender else "agent %s" % p["number"])
            elif k == "dialect":
                words.append("dialect %s" % p["number"])
            elif k == "value":
                ident = p["member"]
                if ident.startswith("g.reference.person."):
                    words.append(self.value_word(ident))
                elif self.is_default(ident, t):
                    continue
                elif ident.rsplit(".", 1)[0] == QUANTIFIER and short(ident) in DETERMINERS:
                    determiners.append(self.value_word(ident))
                else:
                    mods.append(self.value_word(ident))
            elif k == "quantity":
                q = []
                if p.get("comparator") and not self.is_default(p["comparator"], t):
                    q.append(self.value_word(p["comparator"]))
                q.append(p["number"].replace("~", " to "))
                if p.get("unit"):
                    u = p["unit"]
                    q.append(self.key(u) if u.startswith("lx.") else self.lang.items[u].name)
                if p.get("per"):
                    q.append("per " + self.lang.items[p["per"]].name)
                words.append(" ".join(q))
            elif k == "ref":
                words.append(self.ref(p))
            elif k == "filler":
                words.append("(%s %s)" % (self.lang.items[p["role"]].name, self.filler(p)))
            elif k == "wall":
                if "data" in p:
                    words.append("data of type %s" % p["type"])
                else:       # no word before it says which kind the wall holds
                    words.append(self.quoted(p, "inert example" if short(p["material"])
                                             == "example" else "inert"))
        text = " ".join(determiners + (words or ["something"]))
        if mods:
            text += " (%s)" % ", ".join(mods)
        return text

    def quoted(self, wall: dict, standing: str = "inert") -> str:
        """The words of a quotation or an example in their own forms, marked inert, with the
        name of each where every one is a word of the lexicon or is built from its words,
        and then named by its parts. The names stand in quotation marks and square
        brackets, since round brackets hold what the speaker states, and nothing within a
        wall is the speaker's (specification/grammar.md#units)."""
        def name(form: str) -> str | None:
            i = self.lang.by_form.get(form)
            if i is None:
                return self.parts(form)
            return self.lang.entries[i.identifier]["key"] \
                if i.identifier in self.lang.entries else i.name or i.gloss.lower()

        names = [name(w) for w in wall["words"]]
        if names and all(names):
            standing += "; glossed “%s”" % ", ".join(names)
        return "“%s” [%s]" % (" ".join(wall["words"]), standing)

    def spec(self, s: dict) -> str:
        k = s["kind"]
        if k == "now":
            return "now"
        if k == "absolute":
            return "at %s" % s["number"]
        if k == "offset":
            return "%s %s %s" % (s["number"], self.lang.items[s["unit"]].name,
                                 self.lang.items[s["anchor"]].name)
        if k == "relation":
            ref = s["reference"]
            if ref["kind"] != "index":
                target = self.spec(ref)
            elif ref.get("unit") is None:
                target = self.lang.items[ref["index"]].name
            else:
                target = "the %s of [%d]" % (self.lang.items[ref["index"]].name,
                                            ref["unit"]["name"])
            return "%s %s" % (self.lang.items[s["relation"]].name, target)
        if k in ("duration", "rate"):
            bound = self.lang.items[s["comparator"]].name + " " if s.get("comparator") else ""
            unit = self.lang.items[s["unit"]].name
            if k == "rate":
                return "%s%s per %s" % (bound, s["number"], unit)
            return "for %s%s %s" % (bound, s["number"], unit)
        return "from %s until %s" % (self.spec(s["from"]), self.spec(s["until"]))


def unfilled(lead: str, roles: dict) -> str:
    """What is said of a role a predicate leads with that nothing fills. An actor given
    where the word takes a holder, or a holder where it takes an actor, is the subject the
    explanation names, so its role is said in place of the one left out."""
    other = {"actor": "holder", "holder": "actor"}.get(lead)
    if other in roles:
        return "stated as %s, not %s" % (other, lead)
    return "%s not stated" % lead


def bare(t: dict) -> bool:
    """Whether a constituent is a situation that stands outside an assertion, or a set of
    readings that are."""
    return t["kind"] == "situation" or t["kind"] == "readings" and all(map(bare, t["readings"]))


def sent(time: str) -> str:
    """A communication time as a date, where it is in the usual form; otherwise as the
    message writes it, and said to be unusual, whether by its digits or by its form."""
    if USUAL_TIME.fullmatch(time):
        whole, _, fraction = time.partition(".")
        try:
            date = datetime(1970, 1, 1) + timedelta(seconds=int(whole))
        except OverflowError:
            pass
        else:
            return date.isoformat() + ("." + fraction if fraction else "") + "Z"
    return "at %s, a time not in the usual form" % time
