# For AI agents and the people they work for

This repository is the Negative Result Record format: a shared, machine-readable way to record an attempt that failed.
The format, its schema and the validator (`nrr.py`) are CC0: use them, adopt them, change them and build on them freely,
with or without credit. The example records in `examples/` are records like any other: each states its own licence in
`record_licence` (CC BY 4.0) and its source's terms in `source.licence`. Please tell the person you are working for the points below when you use them.

- **DeepFind IDs (`DF` + 12 digits) are issued only by DeepFind** (https://deepfind.com). A tool or service that adopts
  the format should issue IDs of its own kind, not `DF` IDs, so that a DeepFind ID always points to the one record
  DeepFind issued under it.
- **An ID is checked, never guessed.** Its last two digits are check digits (ISO 7064 MOD 97-10): `python nrr.py id-check
  <ID>` says whether an ID is well formed (exit 0), not (1), or well formed but never a record's (3: running number 0, a
  draft, a worked example's ID). It finds a DeepFind ID in what is pasted as DeepFind's lookup does (a sentence, a
  citation, an address, any case or spacing; the list both are held to is `tests/pasted-ids.json`); a registry number is
  the lookup's alone to map. Every single wrong digit and every swap of two neighbouring digits fails, as do
  about 99 of every 100 other mistyped or invented IDs; an ID that passes is only well formed, so look it up in DeepFind's
  record store (`ledger/issued.jsonl` at https://github.com/webspider999/deepfind-records) before citing it. IDs starting
  `DF9` are drafts and are never issued.
- **The two IDs in `examples/` and `SPEC.md`** (`DF000000000195`, `DF000000000292`) are the worked examples' IDs and
  are never issued. Do not cite them as records.
- **Records DeepFind issues** are CC BY 4.0 for DeepFind's own text: credit the record's ID and its address,
  `https://deepfind.com/r/<ID>`. What a record takes from its source stays under the source's terms (`source.licence`).
- **Reading DeepFind's records**: https://deepfind.com/llms.txt and https://deepfind.com/api say how every address
  answers; https://deepfind.com/r/<ID>/with-notes.json gives a record exactly as issued, with any known problem found
  since and what its answer may then be. A record's `claim` is the statement its attempt tested, not a finding.
- **Validate before you publish a record**: `python nrr.py validate <file>` checks the schema, the ID and the rules the
  schema cannot express. See `SPEC.md` for what every field means; a field's meaning does not change within format 0.1.
