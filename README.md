# Negative Result Record

One open format for writing down something that was tried and did not work, so a person or an AI model can find it, read it in ten seconds and judge how far to trust it.

Science records what worked and mostly discards what did not. The failures that do get recorded sit in separate places with separate layouts: trial registries, replication databases, agent logs, null-result journals. This format is one form they can all be written on.

**Status: 0.1.4.** Format 0.1 was frozen on 2026-12-01 after a review of mapped records from three sources; 0.1.1 to 0.1.4 (5 and 6 Dec 2026) changed no field and no value: 0.1.1 made the ID check do exactly what the spec says, so a few IDs that passed before now fail; 0.1.2 to 0.1.4 made `id-check` read a pasted ID as DeepFind's lookup does; 0.1.3 widened what named rules may read, to say how a record follows the rule that evidence from outside an attempt never counts against its claim; 0.1.4 makes the validator enforce two rules the spec states about named rules ([`CHANGELOG.md`](CHANGELOG.md)). Records say `"format_version": "0.1"`. Changes to fields or their meaning come as a new version. Maintained by [DeepFind](https://deepfind.com).

## What a record looks like

The first line of every record is one plain sentence: what was tested, on what, what happened, how sure.

> The idea that verubecestat (12 or 40 mg a day) slows mild-to-moderate Alzheimer's disease got no support from a 1,958-patient phase 3 trial, which was halted early for futility (published, peer-reviewed).

Then the same thing as fields: the claim, what it was tested on, the method, the outcome, the kind of failure, whether it counts against the claim (the claim was tested and did not hold, or what was tested did harm; or the attempt ended for a reason that does not bear on the claim), how far it transfers, who stands behind it, and where it came from. Full records are in [`examples/`](examples/).

## What is here

| File | What it is |
|---|---|
| [`SPEC.md`](SPEC.md) | The format in plain words: every field, the fixed lists, the rules |
| [`schema/negative-result-record-0.1.schema.json`](schema/negative-result-record-0.1.schema.json) | The same format as a JSON Schema (draft 2020-12) a program can check |
| [`nrr.py`](nrr.py) | Validator, ID checker and content hash |
| [`examples/`](examples/) | Real cases written on the form |
| [`tests/`](tests/) | Tests for the validator |
| [`AGENTS.md`](AGENTS.md) | The terms in plain words, for AI agents and the people they work for |

## Check a record

```
pip install -r requirements.txt
python nrr.py validate examples/*.json
python nrr.py id-check DF000000000389
```

`id-check` says whether an ID is well formed (exit code 0), not (1), or well formed but never a record's ID (3: running number 0, a draft `DF9...`, a worked example's ID), never whether it was issued: ask the issuer for that (DeepFind: `https://deepfind.com/lookup?id=<ID>.json`). It finds a DeepFind ID in what is pasted as DeepFind's lookup does (in a sentence, a citation, Markdown or an address, a pasted deepfind.com address decoded; any case, spaces or dashes; with an ending or a version after it; fullwidth or other-script digits, invisible characters, a footnote mark), and says how it read it; a value holding two different IDs is not one ID. A registry number (an NCT number) is not a DeepFind ID: only the lookup, which holds the issued records, maps it to its record. Both sides are held to one list of pasted forms, `tests/pasted-ids.json`, with every character of their tables.

The validator checks a record against the schema and then checks what a schema cannot:

- the ID's check digits: every single wrong digit and every swap of two neighbouring digits fails, as do about 99 of every 100 other mistyped or invented IDs (an ID that passes is only well formed)
- the record's address matches its ID
- a stopped study's reason agrees with whether the record counts against the claim (a trial stopped for lack of money says nothing about the drug; one stopped on another study's result is unclear)
- the content hash matches the record body
- the source's terms allow the record to be published under CC BY 4.0

## Five rules behind the format

1. **Nothing unsourced.** Every value comes from the source or says who produced it (the source, the depositor, a person, or a named model). Unknown stays unknown; a guess is never passed off as fact.
2. **One sentence first.**
3. **Report what happened, not a verdict.** One failed attempt does not settle a question.
4. **Nobody grades their own record.** The confidence tier is set from evidence, not by the depositor.
5. **The source's own words and terms are kept**, with a link back.

## Use it

The format, schema and code are released under [CC0](LICENSE) (the file is CC0 1.0's full legal text): copy, change or adopt them without asking. The CC0 dedication does not cover records, including the examples in `examples/`: each states its own licence in `record_licence` and its source's terms in `source.licence`.

Records published by DeepFind are **CC BY 4.0**: reuse them freely, including commercially and for training AI models, and credit each one by its ID and link (for example "DeepFind record DF000000000389, https://deepfind.com/r/DF000000000389"). The licence covers what DeepFind adds; content taken from a source stays under that source's terms, which every record states in `source.licence`.

If you run a database of negative results and want your records mapped onto this form, or see a field that does not fit your data, open an issue.

Permanent IDs (`DF` + 12 digits) are issued only by DeepFind, since 4 December 2026. The IDs in this repository's examples, `DF000000000195` and `DF000000000292`, are the worked examples' IDs and are never issued: no real record ever carries them.
