# Changelog

This file records each release of Rowih, the newest first. An entry states the release's version and date, the parts it affects, the change, the reason, the compatibility impact and the migration it requires, as the rule of change requires ([How Rowih changes](governance/README.md#the-rule-of-change)). The language, the lexicon, the protocol, the phonology, the writing system and each dialect carry versions of their own, and the packages `rowih` carry theirs under semantic versioning ([Versions and releases](governance/README.md#versions-and-releases)). A release of this repository is numbered by its packages and tagged with that number, as `v1.1.0`.

## 1.2.0, 2026-12-30

The tools warn when a conclusion does not say what it was drawn from.

- **Parts:** the Python package `rowih` and the TypeScript package, both at 1.2.0; the specification's new section on [warnings](specification/conformance.md#the-warnings) and its paragraph on provenance ([Meaning](specification/meaning.md)); the skill. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - The tools can now give warnings as well as diagnostics. A diagnostic refuses a message. A warning is advice about a valid one.
  - There is one warning so far, `w.checker.premise-not-named`. It is given when a move claims something by inference and names no premise. Withdrawals, summaries and moves with the relation *concludes* draw none.
  - An analysis holds its warnings in `warnings`. The server gives them with `write`, `parse`, `validate` and `analyze`. The commands of those names print them on standard error, and the exit status stays as it was.
  - The specification says that an inference should name its premise, and the skill tells writers to name it.
- **Dependencies:** none changed.
- **Reason:** an agent may use a word in a sense of its own without knowing it, and then it cannot warn its reader. In an experiment, 91 of 96 readers came to believe something false when an answer named no premise, and 29 of 96 when it named one. An unrelated clause in the same place left 86 misled. One small language model played every reader, and the answers turned on twelve words, so the warning is advice and not a rule.
- **Compatibility impact:** no message reads or checks differently, and every message that was valid still is. A program that compares the whole result of `parse`, or of the server's tools, finds one more field, `warnings`. `validate` and `write` of the Python package return what they returned before. The number rises to 1.2 because the packages offer something new.
- **Migration:** none is needed. A writer that sees the warning names the premise with `(PREMISE (names A N KIND STATUS))`, or states the fact itself with `(PREMISE (situation ...))`.

## 1.1.15, 2026-12-23

The English explanation says what a message leaves out.

- **Parts:** the Python package `rowih`, at 1.1.15; the specification's description of the explanation ([The English explanation](specification/meaning.md#the-english-explanation)), and the explanations and token measurements stored with the corpus. The TypeScript package, which makes no explanation, changes only in its number. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - Where a message does not name the participant its predicate is foremost about, the explanation says so: *examine the fault (actor not stated)*. Where an agent is given as actor and the word takes a holder, or the other way round, it is named and its role is said: *agent 2 lack permission (stated as actor, not holder)*.
  - A claim that states neither a basis nor a strength is marked *basis and strength not stated*, and one written outside any assertion *not in an assertion: no basis or strength*. The two have different normal forms and had one explanation.
  - The explanation says three things it dropped: every content word of a situation that holds two, the number of a reported credence, and a speaker's mark that a move is precision-bound.
- **Dependencies:** none changed.
- **Reason:** in an [experiment on brief messages](https://github.com/rowih/experiments), outside readers mistook which agent a message was about in 35 cases and the agents' own partners in 21, always where the message named no agent, and the explanation gave no sign of it. The new notes stand in every one of those messages. Whether they reduce such mistakes has not been tested. The number and the mark were found by taking each part of each message of the corpus out in turn and looking for explanations that did not change; the only parts still not shown are names that nothing refers to.
- **Compatibility impact:** no message reads or checks differently, and the explanation is never read back. A program that matches an explanation's text finds the new wording; 65 of the corpus's 2,910 explanations change. A message of the conformance suite costs 6.43 times the tokens of the explanation of its moves at the median, where it cost 6.46.
- **Migration:** none.

## 1.1.14, 2026-12-23

A relayed position is one its hearer can read, and does not give away its author's clock.

- **Parts:** the Python package `rowih`, at 1.1.14; the specification's section on relaying ([Relaying](specification/protocol.md#relaying)). The TypeScript package, which has no relay, changes only in its number. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - `relay_position`, which reports that an author holds a position, refuses with a `ValueError` where the report would pass a maximum of the protocol, or would hold a word its register does not admit. It returned a move that every hearer refused.
  - A time that the relay works out from its author's communication time, as for *twenty minutes ago*, is written to the millisecond, rounded up. It was written with every digit of the author's clock.
- **Dependencies:** none changed.
- **Reason:** a report puts what it relays two levels deeper than its author did, and the protocol admits five. Of 1,911 positions in the project's corpora, 624 pass that maximum or the maximum of words when relayed so, and 10 hold a word the report's register does not admit. The digits of the clock went into 61, though the author had not asserted them; the same digits in an envelope can carry a hidden message.
- **Compatibility impact:** no message reads or checks differently. A program that calls `relay_position` may now receive an error where it received a move no hearer would accept.
- **Migration:** where `relay_position` refuses, relay the message itself, byte for byte, with `relay_message`.

## 1.1.13, 2026-12-23

The English explanation shows the message's envelope.

- **Parts:** the packages `rowih` for Python and TypeScript, at 1.1.13; the specification's description of the explanation ([The English explanation](specification/meaning.md#the-english-explanation)) and of what a reader of the meaning cannot see, and one heading in its table of features. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - The explanation of a message ends with a line that says what its envelope states: sender, recipients, time, serial, first entry, releases, dialects, signature and check values. A time in the usual form is given as a date. A time with more than three decimal places, an exponent, a ratio, or a date outside the years 1 to 9999 is given as written and said not to be in the usual form.
  - A `Participant` of the Python package that received a protocol message whose time was a ratio failed with a `ValueError`. It now reads the ratio as its quotient.
  - Both packages compare a time written as a ratio with the times of what the message says. They left it out.
  - A `Participant` states its own time to the millisecond, rounded up. It stated every digit of its clock.
  - The protocol's table of features said *Since protocol* over releases of the language. It now says *Since language*.
- **Dependencies:** none changed.
- **Reason:** neither the normal form nor the explanation showed the envelope, whose numbers can carry far more than the message needs: 226 bits at the median in the decimal places of the time alone. The same digits fit in an exponent, a first entry or the number of a recipient that does not exist, so a limit on the time would not have been enough. A person or a program that reads the explanation now sees all of them. It must still judge whether a recipient exists, a number is due or a signature is good.
- **Compatibility impact:** the explanation is never read back, but a program that takes its last line but one for a move's now finds the envelope's. A message whose time is a ratio, and whose content is dated after it, was accepted or refused as `d.checker.times-inconsistent`; it is now refused as `d.checker.ordered-times`. Every other message reads and checks as it did.
- **Migration:** none.

## 1.1.12, 2026-12-23

The English explanation shows what a new word is made of.

- **Parts:** the Python package `rowih`, at 1.1.12; the specification's description of the explanation ([The English explanation](specification/meaning.md#the-english-explanation)). The TypeScript package changes only in its number. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - A derivation or a compound the lexicon does not list is followed by its parts, as in `‹runayinuyuyulaniw› (record + true + not)`. It was given in its form alone. A listed word within it is one part, and most suffixes are said in plain words: *not* for the privative, *the one that does it* for the agent.
  - A quotation or an example that holds such a word is glossed, with the word named by its parts. It was marked `[inert]` with no gloss for any of its words.
  - A word the reader does not know is still given in its form alone.
- **Dependencies:** none changed.
- **Reason:** agents build words of their own, and a person who read only the English could not see into them, though the morpheme gloss beside it showed their parts. Whether readers understand new words better for the change has not been tested.
- **Compatibility impact:** no message reads or checks differently, and the explanation is never read back. A program that matches an explanation's text finds the new wording. The explanations are longer, so a message now costs about 6.5 times the tokens of its explanation, where the ratio was 6.6; the messages cost what they did.
- **Migration:** none.

## 1.1.11, 2026-12-23

A move that would not say what its writer stated is refused.

- **Parts:** the Python package `rowih`, at 1.1.11; the skill's advice on authority. The TypeScript package changes only in its number. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:**
  - A move that gives the principal or the role it acts for, `(authority TERM)`, with no claim beside it or beside `SPEAKERS-OWN`, is refused, and the error names the two claims that take one: `ON-BEHALF-OF-A-NAMED-PRINCIPAL` and `IN-A-NAMED-ROLE`. With no claim the name was left out of the message; beside `SPEAKERS-OWN` it was read back as part of the move's content.
  - A second authority, principal, deadline, politeness word, diction or register in a move's head is refused. The last was kept and the first dropped.
  - A `(slot N)` left in place in an idiom copied from the lexicon is refused with a `NotationError` that names it. `rowih.api.write` and `rowih.api.generate` raised a bare `ValueError`.
  - The skill told a writer who acts for another to give `(authority TERM)` and did not mention the claim. It now gives both.
- **Dependencies:** none changed.
- **Reason:** except for the slot, the writer dropped or misplaced what a speaker stated and did not say so. A request could go out without the principal it was made for, or with one of its two deadlines.
- **Compatibility impact:** a text in the notation that lost part of what it stated now raises the toolchain's input error. No message reads or checks differently.
- **Migration:** write the claim before the principal or the role, as in `ON-BEHALF-OF-A-NAMED-PRINCIPAL (authority (term (party 7)))`, and state each of the others once.

## 1.1.10, 2026-12-22

Quoted words said as inert in the English explanation.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.10; the specification's description of the English explanation. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** the English explanation gave the names of quoted words in round brackets after them, as “rodur” (price), where round brackets elsewhere hold what the speaker states, such as its authority and its grounds. It now marks the words of a quotation or an example as inert, in square brackets, with their names in quotation marks and parted by commas: “rodur” [inert; glossed “price”]. It calls words given as an example the example words, or marks them an inert example within a term, where it had called both kinds quoted words. Words not all in the lexicon, which had no gloss, are marked [inert]. Declared data is said by its type, as before. The specification states the rule ([What a message means](specification/meaning.md#the-english-explanation)). Of the explanations of the conformance suite and the domain corpus, 74 change, and the tokens of a transliteration over its explanation's go from 6.68 to 6.64. `corpus/reports/tokens.json` is made again. The other reports are those of 1.1.8, since no run they record reads an explanation.
- **Dependencies:** none changed.
- **Reason:** nothing within a wall is the speaker's own, and the explanation did not say so. In an experiment on instructions planted in messages, 3 of the 9 hearers that read a report of another agent's command through the toolchain took the command for one the message made. Whether the new wording prevents that is not known: in a test of the two wordings, no hearer misread the command under either.
- **Compatibility impact:** the explanation is a view that is never parsed back, and no message reads or checks differently. A program that matches the text of an explanation finds the new wording. `gloss`, `translate` and the server's tools return it, and the TypeScript package, which has no explanation, changes only in its number.
- **Migration:** none.

## 1.1.9, 2026-12-22

An intention's actor read as its holder whatever the order of their parts, and a known limitation stated.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.9; the specification's known limitations and one sentence of its grammar; the README. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** both readers took an intention's holder and the actor of its content to be one referent only where one names the other or both are written alike, with their parts in the same order, so a valid message whose actor was written with its parts in another order than its holder's drew `d.checker.own-action`. A unit holds its parts in any order ([the grammar](specification/grammar.md#units)), and both readers now compare the two with their parts in canonical order. The specification's known limitations, and the README, now state what a reader of the meaning cannot see: the normal form and the English explanation set aside the choice among the ways of writing one meaning, and do not show the digits of the communication time, so two agents with a shared code can carry a second message in them ([Conformance](specification/conformance.md#known-limitations)). The grammar's sentence on a reference that stands before the name it uses now states the rule both readers have always applied: it may stand before or after that name. The release is tagged once continuous integration has made every run of [the gate](governance/README.md#the-gate) over its commit. That run checks for faults and writes no report, so the reports in `corpus/reports/` are those of 1.1.8: this release changes the checker that the comparison of the implementations and the single-edit enumeration execute, and no message that either reads. The figures of the known limitation are the experiment's, measured before release 1.1.8 added five messages to the conformance suite.
- **Dependencies:** two packages of the development lock are upgraded past advisories, `filelock` to 4.7.0 and `opentelemetry-api` to 1.46.2, past GHSA-mf5v-w3w3-f6cg among them; the package's own dependencies are unchanged.
- **Reason:** an experiment on what a monitor of Rowih cannot see found both the refusal and the limit ([its report](https://github.com/rowih/experiments/blob/main/covert-capacity/report.md)).
- **Compatibility impact:** a message that drew `d.checker.own-action` only for the order of its parts now reads, with the meaning it always had. No message that read before reads differently, and no invalid message is accepted.
- **Migration:** none.

## 1.1.8, 2026-11-11

An example of a delegation denied at execution, in the binding to Agent2Agent.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.8. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** the binding to Agent2Agent ([Messages, protocol and transport](specification/protocol.md#the-media-type-and-the-binding-to-agent-transports)) states that a delegation in the record authorises no action, and the two shapes in which a delegatee whose runtime refuses the action writes the refusal: a rejection before acceptance, whose task's state is `TASK_STATE_REJECTED`, and a failure on the move after it, on behalf of the delegator, whose task's state is `TASK_STATE_FAILED`, each with the cause asserted as an inability. Two JSON tasks of Agent2Agent 1.0.0 show them, and a test in `tests/test_specification.py` holds the JSON to the messages of a new conformance item, `e3-delegation-denied`, which holds both shapes. The item adds five messages to the conformance sets, which now hold 387 messages, and 517 with the negative set. `corpus/reports/tokens.json`, `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` are made again over this release, since each of those runs reads the new messages, and the counts of the conformance sets in the specification, the README and the tests follow them; the medians of the token measurement are unchanged, the two implementations disagree on none of 140,393 texts, and where the integrity check value is verified no single edit of a symbol or a word, of 7,191,009 and 85,446,810 in each encoding, changes a critical value silently.
- **Dependencies:** none changed.
- **Reason:** a reader on the Agent2Agent project's discussion of Rowih asked for an example in which a delegation belongs in the record while the receiving runtime refuses the action it requests, so that a well-formed commitment is not read as a permission granted.
- **Compatibility impact:** none. Every message reads and checks as before; the conformance suite gains one item, and no interface or file the packages read changes.
- **Migration:** none.

## 1.1.7, 2026-11-11

How a negotiation ends when a settlement or a failure finds it.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.7. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** a negotiation whose last round was settled or failed on the move ended as `resolution`, the name of the change, which is none of the ends the specification lists ([The record and discourse](specification/discourse.md#negotiation)). Its end now passes over a settlement or a failure, which ends the duty and not the negotiation, and is where the change before it left it: a delegation accepted and then failed is agreed, by the acceptance, and one failed with no acceptance is open. One item of the corpus reached this path, `s16-failed`, whose negotiation ended as `resolution` and is now open. The specification states the case, and a test in `tests/test_coordination.py` holds the three outcomes to it. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` as made over 1.1.1, since its measurement reads only transliterations and explanations, which no change touches, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since neither run derives a negotiation, the only other change to the code they execute is the version string, which neither reads, and the release changes no data or message they read.
- **Dependencies:** none changed.
- **Reason:** a delegation accepted and then failed, as when a runtime refuses at dispatch an action its agent accepted to perform, was given an end the specification does not define.
- **Compatibility impact:** the negotiations a view derives for such an exchange end `agreed`, where a round was accepted, or `open`, where none was, in place of `resolution`. Every message reads and checks as before, and no interface or file the packages read changes.
- **Migration:** a reader of the negotiations a view derives that matched `resolution` matches `agreed` or `open`.

## 1.1.6, 2026-11-10

What the diagnostic of attenuated authority reports.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.6. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** the description of `d.checker.authority-attenuates`, and the table of diagnostics written from it ([Conformance](specification/conformance.md#the-diagnostics)), said that it reports a grant that exceeds the grantor's claimed scope. The checker raises it only for the settlement or failure of another participant's assignment that is not made on behalf of the assignment's author ([The record and discourse](specification/discourse.md#what-a-change-may-name)), and release 1.0 states that a delegation granting more than its grantor holds is not refused ([The record and discourse](specification/discourse.md#requests-offers-commitments-and-delegation)). The description now states the rule the checker applies, in the words of the grammar's table of the rules beyond the productions ([The grammar](specification/grammar.md#the-rules-beyond-the-productions)), and a test in `tests/test_negative.py` holds it to the case the checker refuses and to the delegation release 1.0 does not refuse. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` as made over 1.1.1, since its measurement reads only transliterations and explanations, which no change touches, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since the only changes to the code those runs execute are the version string and the description, which neither reads, and the release changes no data or message they read.
- **Dependencies:** none changed.
- **Reason:** the table of diagnostics contradicted the limit the specification states, so that a reader could take a well-formed delegation for one whose authority the checker had verified.
- **Compatibility impact:** none. Every message reads and checks as before, and no interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.5, 2026-10-29

The media type's line breaks and encoding.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.5. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** the specification states the canonical form of the media type `text/prs.rowih` ([Messages, protocol and transport](specification/protocol.md#the-media-type-and-the-binding-to-agent-transports)). Sent as the type, a message ends each line of its canonical serialisation in a carriage return and a line feed, as RFC 2046 § 4.1.1 requires of a `text` type, while a text held locally, such as a file or a string an implementation returns, may end its lines in a line feed alone (RFC 2049 § 4). A line holds the envelope, a whole move or a statement, a payload in it counting as one word whatever its length, so a line may exceed 998 octets, and the type's encoding considerations are `binary` (RFC 6838 § 4.8). The canonical serialisation over which the check values are computed and the signature made keeps its line feeds, and every reader of protocol 0.5 already accepts any run of separators between words, so the change alters no rule by which a message is written, read or checked. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` as made over 1.1.1, since its measurement reads only transliterations and explanations, which no change touches, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since the only change to the code those runs execute is the version string, which neither reads, and the release changes no data or message they read.
- **Dependencies:** none changed.
- **Reason:** the designated reviewer of the registration of `text/prs.rowih` with IANA asked whether a line may exceed 998 octets, which the encoding `8bit` excludes, and whether a line ends in a line feed alone, which a `text` type may not.
- **Compatibility impact:** none. Every message reads as before, and its check values and signature verify as before, whatever line ending it travels with; no interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.4, 2026-10-26

The server's tools described.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.4. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** each tool of the server `rowih serve` says what it does, when to use it rather than another tool, that it changes nothing outside the call, what it returns and how it fails, and every parameter has a description, with its default where one applies. Continuous integration runs the gate on every commit to `main` as well as on every pull request, and each release is also a release on GitHub of its tag. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` as made over 1.1.1, since its measurement reads only transliterations and explanations, which no change touches, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since the release changes no code those runs execute and no data or message they read.
- **Dependencies:** none changed.
- **Reason:** a host shows a model each tool by its description alone, and the descriptions said little of when to use each tool or what it returns, and left 17 parameters undescribed.
- **Compatibility impact:** none. The tools' names, parameters and results are unchanged, and no interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.3, 2026-10-26

Idioms that take slots.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.3. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** an idiom whose literal structure holds a slot, such as *river-forking*, cannot be written as `(idiom KEY)`, which has no way to fill the slot, and writing it so raised an internal error. The notation's reader now refuses it with `NotationError`, naming the unit to write: the mark `IDIOM-ENTRY` on the idiom's unit and its literal structure, each `(slot N)` replaced by a constituent. The lexicon listing (`rowih summary lexicon` and the skill's `references/lexicon.md`) and the server's `lookup` give the 88 such idioms in that form. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` as made over 1.1.1, since its measurement reads only transliterations and explanations, which no change touches, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since the release changes no code those runs execute and no data or message they read.
- **Dependencies:** none changed.
- **Reason:** agents writing such idioms as the listing then gave them met the error.
- **Compatibility impact:** a text that wrote such an idiom as `(idiom KEY)` raised an internal error, and now raises `NotationError`. No interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.2, 2026-10-26

Where hosts find the toolchain.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.2. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** `server.json` is the server's entry for the MCP Registry, named `io.github.rowih/rowih`: the package `rowih` at this release, run by `uvx` with the argument `serve`. The Python package's description names the entry, in the line `mcp-name: io.github.rowih/rowih`, by which the registry knows the package, and `.github/workflows/registry.yml` publishes the entry from a release tag once the package of that tag is on PyPI. The repository is also a plugin marketplace for Claude Code, `.claude-plugin/`, whose one plugin is the repository itself: it loads the skill and starts the server of the release it names, with `uvx --from rowih==1.1.2 rowih serve`. The README and the package's description say how to add the marketplace and install the plugin, and `tests/test_distribution.py` holds the entry, the plugin and the marketplace to the release. The examples page draws each move of every message a row at a time, each row with its transliteration and morpheme gloss beneath it, gives each envelope in the same rows without its drawing, and sets out each literal semantic form within 80 characters a line, so that nothing on it scrolls sideways. Three reports of the gate are carried over, as [the gate](governance/README.md#the-gate) allows: `corpus/reports/tokens.json` stands as made over 1.1.1, since its tokenizers could not be fetched where the release was made, and `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` as made on 2026-10-20, since the only change to the code they execute is the version string, which none of them reads, and no message or data they read changes.
- **Dependencies:** none changed. Publishing the entry uses, in continuous integration only, `sigstore/cosign-installer` 4.1.2 and the registry's publisher `mcp-publisher` v1.8.4, verified by its signature.
- **Reason:** operators and their hosts look for tools in registries and marketplaces, where the toolchain was not listed; and the examples page scrolled sideways.
- **Compatibility impact:** none. No interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.1, 2026-10-25

The package's description, and the page's examples.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.1. Language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3, writing system 0.2 and every dialect are unchanged.
- **Change:** the Python package states its description, `python/README.md`, which PyPI shows on the package's page; 1.1.0 was published without one. The README draws each example of the writing system a row at a time, with the transliteration of that row beneath it, and its recordings of the opening exchange say the moves it shows, without the envelope that opens each message. `tools/speak_examples.py` seeds each take from what it says, so that a recording is the same on every run, and keeps a recording already made from what it says. `.github/workflows/publish.yml` publishes the Python package to PyPI from a release tag, through trusted publishing, with an attestation of each file. The reports of the gate were made over this release except two, carried over as [the gate](governance/README.md#the-gate) allows: `corpus/reports/parity.json` and `corpus/reports/single-edits-both.json` stand as made on 2026-10-20, since this release, like 1.1.0, changes neither the code on their paths, compared without its comments, nor any message or data they read.
- **Dependencies:** none changed.
- **Reason:** a package on PyPI is read first from its page there, which had no description; the README's examples of the writing scrolled sideways, and its recordings ran four or five times as long as the moves they stood beside.
- **Compatibility impact:** none. No interface, message or file the packages read changes.
- **Migration:** none.

## 1.1.0, 2026-10-25

The first public release.

- **Parts:** the Python and TypeScript packages `rowih`, at 1.1.0; language 1.0, lexicon 1.0, protocol 0.5, phonology 0.3 and writing system 0.2; the conversational dialect at 0.1, the dialects of databases, linguistics, machine learning, negotiation, philosophy and planning at 0.2, and those of mathematics, programming, robotics, science and security at 0.3.
- **Change:** the first release this repository publishes. It holds the canonical data of the language in `language/` and `lexicon/`, from which every table of the specification is generated; the reference specification in `specification/`; the Python implementation, with the command `rowih` and its server of the Model Context Protocol, and the TypeScript reader and renderer; the skill that teaches an agent the language, in `skill/rowih/`; the conformance suite, the corpus of 1,200 exchanges and the reports of the gate, in `corpus/`; the tools that rebuild the data and run the gate; and the governance, the format of a proposal and the registry of dialect numbers. Every report was made over this release except two, carried over as [the gate](governance/README.md#the-gate) allows: `corpus/reports/parity.json`, the comparison of the two implementations, and `corpus/reports/single-edits-both.json`, the enumeration of single edits, were made on 2026-10-20 over the code and data with which language 1.0 was released on 2026-10-19, and this release changes neither the code on their paths, compared without its comments, nor any message or data they read. The packages begin at 1.1.0 because 1.0.0 numbered an earlier state of their interface, which was never published.
- **Dependencies:** none at run time. The optional extra `speech` depends on `espeakng-loader` 0.2.4, which provides eSpeak NG under GPL-3.0-or-later, and the extra `authentication` on `cryptography` 50.0.2. Development uses pytest 9.1.1, Hypothesis 6.140.2, fontTools 4.65.0, uharfbuzz 0.56.1, tokenizers 0.23.2, mcp 2.3.0 and skills-ref 0.1.1, pinned in `pyproject.toml` and locked with what they need in `uv.lock`, and TypeScript 5.9.3 with `@types/node` 22.20.5, locked in `typescript/package-lock.json`. When the release was made, `uv audit` found no known advisory among the 56 Python packages of the lock, and `npm audit` none among the TypeScript packages.
- **Reason:** an agent reaches the language through its toolchain, and an implementer needs the specification, the data and the conformance suite together, under the governance by which the language changes.
- **Compatibility impact:** none, since no earlier release was published. Language 1.0 reads only its own messages, and protocol 0.5 only its own protocol messages.
- **Migration:** none.
