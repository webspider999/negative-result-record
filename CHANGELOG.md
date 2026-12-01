# Changelog

Format 0.1 is a draft until the Day 7 review; changes before then are logged here.

## 2026-12-01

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
