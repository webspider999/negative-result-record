# Changelog

Format 0.1 was a draft until the Day 7 review; it is frozen from 2026-12-01 (tag `v0.1.0`). Changes to fields or their meaning come as a new version.

## 2026-12-06, evening: the spec says earlier versions are served

- **`SPEC.md` still said serving earlier versions was not built yet.** DeepFind built it and issued its first corrections on 6 December 2026 (66 records at version 2, each version 1 at `/r/<ID>/v1`). The rule now says where an earlier version and the list of versions are, as served. No field, value or rule changed. Found by the sync's sweep of every repository's own docs (DeepFind lesson L-docs-11).

## 2026-12-06, round 5, later: the table follows mapping 0.13.1; two promises of 0.13's rows withdrawn

- **The `outcome` row promised an adverse-event table** for a safety claim with no posted safety outcome: DeepFind's fetch does not keep that part of the registry entry (0 of 12,098 entries with results), so no record had one. The row now says what records show.
- **The `stop_reasons` row** said 0.13 read the registry's other entries as the evidence a stop rests on. A blind read with the entries open (A-93) found that wrong for most trials it moved, and mapping 0.13.1 reads only what the stop's own reason names. The row says so, and that 0.13 did otherwise.
- **The `claim` row** adds 0.13.1's limits on "the combination of" and "compared with". No field, value or rule of the format changed.

## 2026-12-06, round 5: the source-mapping table follows ClinicalTrials.gov mapping 0.13 (format stays 0.1.4)

- **`claim`, `outcome`, `stop_reasons` rows** say what mapping 0.13 does: every treatment named; "the combination of" where one arm gives them together; what a head-to-head trial compared with; an operation given with the drugs a safety stop names; a cohort's stop scoped to its arm; twins told apart by their official title; the posted result for the outcome the claim names, or saying it is not; the adverse-event table for a safety claim with no posted safety outcome; a stop that the registry's other entries show may be one decision about the drug read as resting on outside evidence (Another Study, `unclear`), as 0.1.3's path for outside evidence allows; a reason naming harm and a lack of effect keeps both. No field, no value and no rule of the format changed; the table only follows the mapper, as format 0.1 allows.

## 2026-12-06, later: format 0.1.4; the validator enforces the spec's named-rules form; pasted addresses decoded

- **The validator enforces what the spec says of named rules**: `stop_reasons_by` of `model:` or `rules:` names a version (`<name>@<version>`), and a named rules' reading of Another Study stands alone, replacing every category of the classifier's. Both passed before (DeepFind's eighth blind read). No issued record changes: all name `model:…@5594f9e5cb21`. Test: `test_named_rules_name_their_version_and_replace_every_category`.
- **`id-check` decodes a pasted deepfind.com address** (`%20`, `%E2%80%8B`, `%2D`, `%44%46`, `+` for a space, as the search box's own address has it), as the lookup now does. The shared list (`tests/pasted-ids.json`, 87 forms) has an entry for every character of the superscript, invisible and dash tables, so neither side can drop one unseen, and marks a registry number (NCT00023881) as no DeepFind ID for `id-check` and as its record for the lookup, which alone holds the issued records.
- **The claims narrowed**: "exactly as the lookup does" is said of DeepFind IDs only; "0.1.3 changed no meaning" now reads "no field and no value", since 0.1.3 widened what named rules may read.

## 2026-12-06: format 0.1.3; id-check reads exactly as the lookup does; the path for outside evidence

- **0.1.3: `id-check` finds the ID in what is pasted exactly as DeepFind's lookup does** (`id_find`, `id_read`, `ascii_form`): 0.1.2 claimed this, yet `#DF000000000389`, `DeepFind record DF000000000389` (the site's own credit form), `DF000000000389.json`, `DF000000000389/v1` and the record's address exited 1 while the lookup reached the record (DeepFind's seventh blind read). A footnote or exponent mark after an ID (`DF000000000389²`) is a separator, not a 13th digit, here and at the lookup. Both are held to one list, `tests/pasted-ids.json` (37 forms); the site's check runs its lookup on the same list. A value holding two different IDs is not one ID. Test: `test_id_check_reads_every_pasted_form_on_the_shared_list_as_the_lookup_does`.
- **The rule that evidence from outside an attempt never counts against its claim now has its path in the stop-reason rules** (`SPEC.md`): DeepFind's named rules may read the same source's other entries; where another trial of the treatment, or a decision about it across trials, shows the stop rests on evidence from outside the attempt, their reading is Another Study, replacing all of the classifier's categories, and the outcome names the evidence. The rule for several reasons ("counts against if any reason does") read beside the classifier's Negative had made such a record `yes`, so the validator refused the `unclear` the spec's own rule calls for (the seventh blind read's first finding). No field or value changed. Test: `test_a_stop_resting_on_outside_evidence_is_unclear_only_when_the_rules_replace_every_category`.
- **`method.preregistered`**: the same day counts as on or before, and the value is `null` when the dates cannot tell (a missing date, or a start given only as the month of submission), as records have it; the row said "absent".
- **Tests the seventh blind read showed missing:** the spec's stop-reason table is the validator's (`test_the_stop_reason_table_in_the_spec_is_the_one_the_validator_uses`: "Ethical Reason" moved to `no` in the code passed); the draft range starts exactly at `DRAFT_FROM` (`test_the_draft_range_starts_exactly_at_draft_from`).

## 2026-12-05, late night: format 0.1.2; id-check reads a pasted ID as the lookup does; the schema and this log are approved

- **0.1.2: `id-check` reads one pasted ID as DeepFind's lookup does** (`id_read`): NFKC (fullwidth letters and digits), digits of any script, invisible characters dropped, the quotes, brackets and Markdown marks round it and the punctuation after it dropped. `"DF000000000389"`, `DF000000000389.` and the ID with a zero-width space all reached the record at the lookup and failed here (exit 1), so a script checking with `id-check` threw away citable IDs (DeepFind's sixth blind read). No field changed; IDs pasted that way now pass, so it is a patch version. Test: `test_id_check_reads_a_pasted_id_as_the_lookup_does`.
- **`AGENTS.md`** said the examples are CC0; they are records under CC BY 4.0, as each says in `record_licence` and as the README said.
- **`SPEC.md`'s status line** now says 0.1.1 also gave `id-check` exit code 3, and what 0.1.2 changed.
- **The schema and `CHANGELOG.md` are approved texts too** (`tests/approved-docs.json`): a changed enum in the schema or a changed entry here passed every check (the sixth blind read's damages).

## 2026-12-05, night: id-check's exit code; the README gives the status; the docs are approved (part of 0.1.1)

- **`id-check` exits 3** for an ID that is well formed but never a record's: running number 0, a draft (`DF9...`), a worked example's ID. It exited 0 for all three, so a script that trusted the exit code took them for citable IDs (DeepFind's lesson audit, F06). 0 and 1 mean what they did. Test: `test_id_check_exit_codes_say_whether_an_id_can_be_a_records`.
- **The README's status** said "0.1, frozen on 2026-12-01" and never 0.1.1; it now says 0.1.1 and that records say `"format_version": "0.1"`.
- **`README.md`, `SPEC.md`, `AGENTS.md` and `LICENSE` are approved texts** (`tests/approved-docs.json`): a change to one fails the tests until it is approved in the same commit (`python tests/test_docs.py --approve`), so it shows as a reviewed change. A false sentence added to SPEC had passed every check (the audit's F04).

## 2026-12-05, evening: what the spec says matches what is done (format 0.1.1 unchanged)

- **`id-check`'s claim** narrowed to what it does: a bare ID in any case, with spaces or dashes; an ID inside a sentence, a citation or an address is for DeepFind's lookup, which finds it there (DeepFind's fourth blind read).
- **`method.preregistered` for ClinicalTrials.gov** has its own mapping row: worked out from the registry's first-submitted and start dates; the next mapping says so in `source.changes` and keeps both dates.
- **`original_labels`** keeps the source's codes with only markup and HTML escapes removed, as `source.changes` says (it read "kept as they were").
- **The claim row** gives mapping 0.12's wordings ("In the trial \"<title>\", <treatment> …"); the "In <condition>" ones are 0.10's.
- **`LICENSE`** is CC0 1.0's full legal text, so it is recognised as CC0; the README says records are not covered.

## 2026-12-05, later: format 0.1.1; the examples' IDs are never issued; id-check reads an ID as the lookup does

- **0.1.1.** The two ID-check changes of 5 Dec (check digits 00, 01 and 99 fail; running number 0 refused) change no field, value or meaning, but IDs that passed before now fail, so they are a new patch version, 0.1.1, not "0.1 unchanged" as the two entries below first said. `SPEC.md`'s status line says so.
- **`DF000000000195` and `DF000000000292` are never issued** (Web, 5 Dec). They were kept for DeepFind's records of the two worked examples' studies, but that record would hold what DeepFind's mapper writes, not the example in this spec that a model may have learned. Now no real record ever carries them; DeepFind's records of those studies get ordinary IDs. `SPEC.md`, `README.md`, `AGENTS.md` and `id-check` say so.
- **`id-check` reads an ID as DeepFind's lookup does** (any case, spaces, dashes) and says how it read it; it called `df000000000389` invented. Its exit codes are documented: 0 well formed, 1 not, never proof of issue.
- **`SPEC.md`:** serving earlier versions is not built yet (built before the first correction); the ClinicalTrials.gov `source.licence` row says "terms and conditions", as the records do.
- Found by DeepFind's third blind read of its site (5 Dec). Test: `test_id_check_reads_an_id_as_the_lookup_does`.

## 2026-12-05: id-check says what passing means; running number 0 refused; examples point at an issued record (part of 0.1.1)

- **`id-check` never prints a bare "valid".** Passing the check means an ID is well formed, not that it was issued. It now says "well formed; not proof it was issued" for an ordinary number, and names a draft (`DF9...`, never issued or cited), running number 0 (never issued) and the two worked examples' IDs (kept for exactly those records). It had printed "valid" for all of these, and DeepFind's store tells AI agents to use it. A failed ID prints "NOT valid: it fails the ID check".
- **A record whose ID has running number 0 is refused** by the validator; `id_make` never made one.
- **Examples of crediting and addresses use `DF000000000389`**, an issued DeepFind record, in `SPEC.md` and `README.md`; `DF000000000195` is reserved for the worked example and was never issued, so its address answers "not issued yet".
- **`SPEC.md` said more than is built or true:** earlier versions *will* stay readable once the first correction is made (none yet); the running number leaves room for about 9 billion issued records, not 10 (0 and the draft range are never issued); the content hash also leaves out `withdrawal_reason`, as `nrr.py` always has.
- **Pinned:** `requirements.txt` to exact versions (jsonschema 4.26.0, rfc8785 0.1.4) and the test workflow's actions to commits.
- Tests: `test_id_check_never_calls_an_unissuable_id_simply_valid`, `test_running_number_0_is_refused_in_a_record`. Found by DeepFind's second blind read of its site (5 Dec).

## 2026-12-05: check digits 00, 01 and 99 fail the check (a validator fix; part of 0.1.1)

- **`id_valid` follows ISO 7064 exactly.** It tested only that the 12 digits leave remainder 1 when divided by 97. For some running numbers check digits 00, 01 or 99 do too, though ISO 7064 MOD 97-10 never gives them (it gives 02 to 98, as `id_make` writes them), so `DF000000003299` passed beside the issued `DF000000003202`: a second spelling of a real ID, which a model could cite as a different record. Seven such spellings of DeepFind's first 240 IDs passed. `id_valid` now also requires the check digits to be the ones the running number gives; `SPEC.md` says so in "Valid when" and in its rules. No issued or example ID changes: every one was made by `id_make`. Test: `test_check_digits_00_01_99_fail`, every check pair of running numbers 0 to 29,999. Found by DeepFind's blind read of its site (4 Dec).

## 2026-12-04: what the check digits catch, said exactly (format 0.1 unchanged)

- **Wording only.** `SPEC.md`, `README.md` and `AGENTS.md` said a mistyped or invented ID fails the check. It catches every single wrong digit and every swap of two neighbouring digits, and about 99 of every 100 other errors; a made-up number passes about 1 time in 97, and among the first 240 issued IDs, 1,310 ordered pairs differ in exactly two digits. They now say so, and that an ID that passes is only well formed. Found by the blind audit of DeepFind's site (3 Dec), which had made the same promise.

## 2026-12-04: the first IDs issued (format 0.1 unchanged)

- **IDs issued.** DeepFind issued its first permanent IDs on 4 December 2026 (UTC): 240 ClinicalTrials.gov records, running numbers 3 to 242. `SPEC.md` and `README.md` no longer say no ID has been issued.
- **The examples' IDs.** Running numbers 1 and 2, `DF000000000195` (the stopped-trial example, NCT01739348) and `DF000000000292` (the Null Registry example), are kept for exactly those two records and never given to anything else, so a model that learned an example never cites the wrong record.

## 2026-12-03: ClinicalTrials.gov mapping 0.11 and 0.12 (the source table; format 0.1 unchanged)

- **Mapper 0.11 and 0.12.** The claim names the trial by its registry title, and the first line quotes the registry's title and stop reason with whose reading it is; a stop read as another study's result says no more than the registry's words; the outcome carries the first primary outcome's posted result, every row of it by group when it has several (commit 13c9692).

## 2026-12-01: ClinicalTrials.gov mapping 0.10, FORRT mapping 0.6 (the source tables; format 0.1 unchanged)

- **ClinicalTrials.gov mapper 0.10, `rules:deepfind-ctgov@0.10`.** From the first reader audit and Web's question on NCT00366301. What every arm gets beside a comparison arm is named as what the treatment was added to; a factorial trial names every factor, each tested on its own; a supportive-care or prevention trial is "In people with <condition>"; more trials are held for a person (a factorial trial that counts against its claim, a comparison of one treatment, a treatment the title names and the interventions do not list, harm on a drug added to the trial's own subject, a benefit stop, a pilot's stop/go criteria, the trial's own protocol code read as another study). Fields, values and their meaning are unchanged.
- **FORRT mapper 0.6.** A mixed replication is `unclear`, with `failure_degree: partial`: held in part is not "did not hold". A finding of no effect whose replication also found none, and a title that argues against something, are held for a person.
- **"What v0.1 leaves out"** no longer says mixed replications count against the claim; it says what FORRT 0.6 writes.
- **Asked of format 0.2:** a withdrawn trial never enrolled anyone, but 0.1 allows `stop_reasons` only on `stopped_early`, so it cannot be `abandoned` and keep its stop reason.

## 2026-12-01: ClinicalTrials.gov mapping 0.9.3 (the source table; format 0.1 unchanged)

- **Mapper 0.9.1 to 0.9.3, `rules:deepfind-ctgov@0.9.3`.** From reading the 0.9 and 0.9.1 runs beside every fetched registry entry. A study procedure an arm gives on its own is what that arm tests (two examinations compared are a comparison, and held as head to head), but not when it is a reference arm beside an arm filed as experimental (blood draws, a donor's leukapheresis); an arm that only measures before and after another arm's treatment is not under test; a part or arm tag leaves a name also with no colon after it, or a semicolon ("Part 1 OMS302", "Arm B-Ipilimumab", "Phase 2; Low Dose MYOBLOC"). Fields, values and their meaning are unchanged.

## 2026-12-01: ClinicalTrials.gov mapping 0.9 (the source table; format 0.1 unchanged)

- **Mapper 0.9, `rules:deepfind-ctgov@0.9`.** From reading the full 0.8 run. Where the arms under test give the same treatments, one alone and the others with something added, and the registry files no arm as the control, the claim reads "<shared> with or without <added>": the registry cannot say which treatment is new, and 0.8 had named the backbone first (gemcitabine and cisplatin for a fianlimab trial). A name with a comma is quoted; part tags at the start of a name, names that are only a cohort or phase, more study procedures and a drug the title names only as inducing what is studied leave the names. Fields, values and their meaning are unchanged.

## 2026-12-01: v0.1.0, frozen

- **Frozen.** The status line of `SPEC.md` and `README.md` says so; fields, values and their meaning do not change within 0.1.
- **`no` no longer lists "another study".** The `no` bullet still named it after Another Study moved to `unclear` at the review; it now says a stop resting on another study is `unclear`.
- **`yes` and safety.** A study stopped for safety counts because of the harm, and its claim should be about safety ("… can be used safely as tested"), since a claim about another outcome may never have been measured.
- **ClinicalTrials.gov mapping (mapper 0.8, `rules:deepfind-ctgov@0.8`).** The source table now says: with no primary outcome about whether it works, the claim reads "only safety", "only drug levels in the body" or both; the background a placebo or control arm also gets is not the treatment; a treatment an experimental arm gives alone stays named; group names, part tags and role prefixes leave the names; trials are also held when the arm under test gives one of several treatments chosen for each participant, or when the stop reason names a treatment the claim does not; harm in the control arm's drug is held.
- **Workflows on Node 24:** `actions/checkout@v5`, `actions/setup-python@v6`.

## 2026-12-01: the Day 7 review

### The review of mapped records (Day 7): the open points answered, and what the review found
Found by reading 100 mapped records against their sources and checking every record that counts against its claim (2,000 stopped trials, 2,222 FORRT records, 31 Null Registry records) against fresh copies of their sources (`claude/day7-review.md` in the DeepFind project).
- **Another Study is `unclear`, not `no`.** The category holds both "the sponsor moved to another study" and "another study's result". 16 trials in the ClinicalTrials.gov run had stopped because another study failed (HPS2-THRIVE, PARAGON-HF, SERVE-HF, DAR-312, AURORA, ENHANCE and others); `no` would tell a reader such a stop is irrelevant. Validator and tests changed.
- **Evidence from outside an attempt never counts against its claim.** Such a record is `unclear` and names the other study, which counts against the claim in its own record (open point 4).
- **`rules:` is a judge.** `stop_reasons_by` may name fixed rules run on the source's own text (`rules:<name>@<version>`), which replace a classifier's reading where that text shows it misread the stop (another study's result; "operational futility"; "futility with regards to recruitment"). Schema and tests changed.
- **Failure-type precedence** (open point 1): the kind of attempt wins; a replication whose effect went the other way is `failed_replication` with `failure_degree: contradicted`.
- **Tier** (open point 3): `published` is a journal article or peer-reviewed proceedings; a thesis, preprint, working paper, report or unpublished manuscript is not; a curated database entry written up in such a paper is `published`. About 20 to 36 FLoRA records had been `published` on a DOI alone.
- **One attempt, one record**, now in the opening rules: a replication's separately coded effects and its sites are one record (Many Labs 4 had been 18 records, one replication of Lee et al. 2018 22).
- **Source table:** a stopped trial's claim follows its stop reason (273 trials stopped for lack of efficacy had named a safety measure, 340 stopped for safety an efficacy measure); the treatment rules (placebo arms by label, saline or diluent in a placebo arm, study procedures, a treatment every arm gives); trials held for a person when no claim can state them rightly (head-to-head, one arm of several, background treatment); the two readers' conditions; FORRT's label wording, manipulation checks, project codes, contradicted codes and tier.
- The worked examples are unchanged (both content hashes stand).

### Claims, sentences and fields from the check of the search front door (v146)
Found when the prototype was checked against the system on 30 Nov 2026 (`claude/prototype-check-v146.md` in the DeepFind project).
- **Null Registry claim:** one statement that can be true or false, "It is possible to <`problem.statement`>, this way: <`approach.summary`>.", in place of "This approach reaches the goal. Goal: … Approach: …", which read as a form. The software dead end example changes with it (claim and content hash).
- **FORRT: one attempt, one record.** FReD holds one row per effect; the rows for one finding in one study of one replication report are now one record that lists the effects, says how many of them the authors call successful, and gives the range of samples. In the Day 5 run 268 records shared their summary sentence with another (up to 17 each), and a reader counted many failed replications where there was one study.
- **FORRT `tested_on`:** FLoRA gives no sample size, and the record now says so, in place of "the report gives its size", which nobody had checked.
- **`field`** added to the source table: FReD's discipline (one spelling per field); for FLoRA, FReD's discipline for the same original paper, else OpenAlex's classification of the original paper, named in `source.changes`.
- No change to the schema or the validator.

### Two mapping rules from the sweep of the full runs (same day)
- **ClinicalTrials.gov claim:** a control is never named as the treatment, now also when the registry names it as a control group, none, observation, a waiting list or care as usual (about 130 claims in the 0.4 run named one, e.g. "Control", "None available").
- **FORRT claim:** when FReD's description describes the replication ("The replication tested whether money priming increases system justification. It did not replicate …"), the claim is the part that names what was tested, and the whole description is quoted in the outcome as FReD's (8 records).
- No change to the schema, the validator or the examples.

## 2026-11-30

### Null Registry mapping settled with the Null Registry mapper (Day 6)
- **`broad` no longer claims evidence.** It meant "failed across several independent settings". Null Registry's `universal`, which maps to it, is the author's judgment with no verification behind it (none of the 31 records has one). Now: "not tied to one setup: expected to fail elsewhere too", and the SPEC says scope is always the source's or depositor's judgment; how far a record has been checked is the tier's job.
- **Source table:** `method` is `approach.detail`, or `approach.summary` when a record has no detail (28 of 31); `transferability.notes` goes to `does_not_apply_when`; `performed_by` comes from `provenance.author.type`; `dates.result` stays empty because the registry's `created` is when the record was written (its DECISIONS.md, item 8); `reproduced` needs a signed verification by someone other than the author; the author's own `confidence.level` is kept in `original_labels` and not used.
- **Null Registry facts** rechecked: the full records are in the registry's Git repository (the public index carries a summary only); all 31 hashes and signatures check; every record is authored `mixed`; most cite documentation or textbook results; 29 set their own confidence to `reproduced_once`; the site's robots.txt carries Cloudflare's managed `ai-train=no` signal beside the operator's welcome to AI agents, while the records are CC0 in the repository.
- **Worked example fixed.** The software dead end had `does_not_apply_when: null` although the source says where the failure does not carry over (multiprocessing, extensions that release the GIL, free-threaded builds); it also gave `performed_by: unknown` and a `tested_on` written by hand. It is now the mapper's own output for that record, with an example ID.
- No change to the schema or the validator.


### FORRT mapping settled with the first FORRT mapper (Day 5)
- Source table: the claim is FReD's description of the effect when it is a statement, otherwise "The original finding holds: <FReD's words>"; `tested_on` is the replication's sample in its critical test; the outcome is what the replication's authors report, in their words only when FReD took them from the report.
- `counts_against_claim`: `yes` for failed and for mixed; mixed also carries `failure_degree: partial`, judged by `source`. Successful, flawed, descriptive-only and uninformative replications are not taken in.
- `confidence_tier`: `published` only when the replication appeared in a journal; a preprint, report or thesis is `registry`. The table had said `published` for every FORRT record.
- No change to the schema, the validator or the examples.

### `counts_against_claim` says what it can know
Found when the search front door prototype was checked against the Day 4 run (`claude/prototype-check-2026-11-30.md` in the DeepFind project).
- **`no` no longer says the claim went untested.** It meant "the attempt ended without testing the claim". A stop for money or recruitment says only that the stop does not bear on whether the claim holds: of the 30,947 trials in the ClinicalTrials.gov run that count `no`, 20,940 were terminated after starting and 8,350 had posted results. Now: "ended for a reason that does not bear on whether the claim holds".
- **`yes` names harm.** It meant "the claim was put to a real test and did not hold". 489 of the run's 2,000 `yes` records were stopped only for safety or side effects; their claim (the trial's primary outcome) may never have been measured. Now: "the claim was tested and did not hold, or what was tested did harm".
- **Who worked it out.** For a stopped study the value follows from `stop_reasons` by the table, so it has the same judge as `stop_reasons_by`; otherwise it is the source's own result or the depositor's.
- No change to the values, the schema, the validator or the examples.

## 2026-11-29

### Empty stop reasons beside a real one are ignored; the classifier's accuracy figure described for what it is
- `counts_from_stop_reasons`: Invalid Reason and No Context are ignored when another reason is present. Before, "Insufficient Enrolment" + "Invalid Reason" gave `unclear`; it now gives `no`. On their own they still give `unclear`. Found in the ClinicalTrials.gov full run: 9 records such as NCT00000270 "Study never opened; never enrolled participants". Tests added.
- SPEC: the Open Targets model card's 0.976 is a per-label "accuracy thresh" that a model predicting nothing would score about 0.94 on; it was presented as validation accuracy. Added what the full run showed: the model never assigns Success, Endpoint Met, Interim Analysis, Insufficient Data or Ethical Reason.

### Source mapping table brought in line with the ClinicalTrials.gov mapper (0.2)
- `claim`: built from the intervention under test, taken from the registry's arm types; a control is never named as the treatment.
- `confidence_tier`: `registry`; `published` only once a linked paper is checked to report this trial's result. The registry's own result links had pointed to papers older than the trial, so they are kept in `original_labels` and not trusted on their own.
- No change to the schema, the validator or the examples.

### Hardening: every judgement names its judge
- **New `failure_degree_by`**, required whenever `failure_degree` is set: `source`, `depositor`, `curated` or `model:<name>@<version>`. A degree without a named judge broke rule 1.
- **`advice.by` is now `source` or `depositor` only.** DeepFind's own synthesis across records lives in search answers, never inside a record. Advice from the source must give `evidence_location`. Imported and mined records take only the source's own advice.
- Tests: `test_failure_degree_must_say_who_judged_it`, `test_advice_must_say_who_gave_it`, `test_source_advice_must_say_where_and_imports_take_only_source_advice`.

### Rule 1 restated, `failure_degree` and `advice` added
- **Rule 1 is now "Nothing unsourced."** Every value comes from the source or is labelled with who produced it (the source, the depositor, a person at DeepFind, or a named model and version). An unlabelled guess is never presented as fact. Replaces "Nothing is invented", which said the same about sources but left no labelled place for judgements and advice.
- **New optional `failure_degree`**: `contradicted`, `partial`, `inconclusive`, `unstable`, `artifact_driven`, `overclaimed`, from Hanchun Wang's negative-knowledge records (arXiv:2606.21024). It gives mixed replication results a place.
- **New optional `advice`**: `recommended_action` (`retry`, `change_method`, `narrow_claim`, `abandon_route`), `recommended_alternative`, `risk` (`low_risk_omission`, `medium_risk_drift`, `high_risk_false_progress`), `evidence_location`, and the required `by` (`source`, `depositor`, `curated`, `model:<name>@<version>`). Vocabularies from Wang.
- **Source list corrected.** "Dead Science Walking" (Kargi Chauhan, arXiv:2606.04220) had been listed as a null-result schema proposal; it argues for null-result databases but defines no schema. Wang's paper is the one with a schema and is now listed.

### Several stop reasons; who assigned them; draft IDs (commit 3c253bb)
- `stop_reason` became `stop_reasons` (one or more categories), because the Open Targets classifier is multi-label. A record counts against the claim if any reason does, else unclear if any is unclear, else not.
- New `stop_reasons_by`: `source`, `curated` or `model:<name>@<version>`.
- Running numbers from 9,000,000,000 up (`DF9…`) are reserved for drafts and tests and never issued.
- The stopped-trial example now has `stop_reasons: ["Negative"]`, `stop_reasons_by: "curated"`; its content hash changed.

### Records are CC BY 4.0 (commit f03be9c)
- New required `record_licence` (`CC-BY-4.0`): covers what DeepFind adds; a source's content stays under `source.licence`. Credit is the record's ID and address.
- The validator refuses records whose source terms are share-alike, non-commercial or no-derivatives.
- Format, schema and code stay CC0.

### First publication (commits 95ef59d, 6ed1c90)
- SPEC, JSON Schema, validator (`nrr.py`), two example records, tests and CI.
