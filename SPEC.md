# Negative Result Record: format 0.1

Status: frozen as v0.1 on 2026-12-01, after the review of mapped records from three sources (ClinicalTrials.gov, FORRT, the Null Registry). Fields, values and their meaning do not change within 0.1; a change to them is a new version, logged in `CHANGELOG.md`. 0.1.1 (5 Dec 2026) changed no field: it made the ID check do exactly what this spec says (check digits 02 to 98 only; running number 0 never issued), so a few IDs that passed before now fail, and `id-check` exits 3 for an ID that is well formed but never a record's (running number 0, a draft, a worked example's ID). 0.1.2 (5 Dec 2026) changed no field either: `id-check` read a pasted ID more as DeepFind's lookup does (quotes, brackets, punctuation after it, fullwidth digits, invisible characters). 0.1.3 (6 Dec 2026) changed no field: `id-check` finds a DeepFind ID in what is pasted as DeepFind's lookup does, both held to one list of pasted forms (`tests/pasted-ids.json`); the stop-reason rules say how a record follows the rule on evidence from outside an attempt (DeepFind's named rules may read the same source's other entries; their reading replaces all of a classifier's categories); `method.preregistered` is `null` when the dates cannot tell, as records have it. 0.1.4 (6 Dec 2026) changed no field or value: the validator enforces what this spec already says of named rules (a version in `stop_reasons_by`; Another Study by named rules standing alone), and `id-check` decodes a pasted deepfind.com address. The source-mapping tables describe how DeepFind's mappers fill the fields and are updated with them. The machine-checkable version is `schema/negative-result-record-0.1.schema.json`; `nrr.py` checks records against it.

## What it is

One form for writing down something that was tried and did not work, so a person or an AI model can find it, read it in ten seconds and judge how far to trust it. Every source DeepFind takes in (trial registries, replication databases, agent logs, mined papers, direct deposits) is rewritten onto this one form.

One record = one claim, tested once, from one source. A paper with three failed experiments becomes three records.

One attempt is never split into several records about the same claim. A replication run at several sites or labs is one attempt: one record, holding the pooled result when the source gives one and listing the sites in it. Effects the source codes separately for one finding in one attempt are one record that lists them. A count of records must never overstate the evidence.

## Name, ownership, licence

- The format is called **Negative Result Record**. The name is neutral on purpose: another project can adopt it without carrying the DeepFind brand. No abbreviation: WASTE already uses "NRR" for a submission type and Null Registry calls its schema "NRS".
- The **IDs** carry the DeepFind name and only DeepFind issues them.
- The **format** (this text, the schema and the code) is **CC0**: anyone may copy, change or adopt it without asking.
- **Records** that DeepFind publishes are **CC BY 4.0** (`record_licence`): anyone may copy, change and reuse them, including commercially and for training AI models, as long as they credit the record by its ID and address, for example "DeepFind record DF000000000389, https://deepfind.com/r/DF000000000389".
- CC BY 4.0 covers what DeepFind adds: the summary sentence, the classifications and the structure. **Content taken from a source stays under that source's own terms**, given in `source.licence`. DeepFind claims no ownership of a source's data.
- A source whose terms do not allow this (share-alike, non-commercial or no-derivatives) is not taken in as records; the validator refuses such records.

## The permanent ID

| | |
|---|---|
| Shape | `DF` + 12 digits, for example `DF000000000195` |
| Digits 1 to 10 | running number, from 1 (0 is never issued; from 9,000,000,000 up drafts and tests only, so room for about 9 billion issued records) |
| Digits 11 and 12 | check digits, ISO 7064 MOD 97-10 (the method IBAN bank numbers use) |
| Valid when | the check digits are 98 minus the remainder of (running number × 100) divided by 97, so always 02 to 98; the 12 digits, read as one number, then leave remainder 1 when divided by 97 |
| Addresses | `deepfind.com/r/DF000000000389` for the page (an issued record); add `.json` for the data, `.txt` for plain text |

Rules:

- An ID is never reused, never changed, and carries no meaning (no field code, no source code, no date).
- Check digits 00, 01 and 99 never occur. For some running numbers they too leave remainder 1, but ISO 7064 never gives them, so an ID ending in one of them fails the check rather than being a second spelling of a real ID (`DF000000003299` beside `DF000000003202`).
- The check digits catch a mistyped ID, or one made up by an AI model, before it can point at a different record: every single wrong digit and every swap of two neighbouring digits fails the check, and so do about 99 of every 100 other errors and random numbers (see `tests/`). An ID that passes is only well formed; whether it was issued is for the issuer's ledger to say.
- A correction raises `version`. Each earlier version stays readable at its own address, `deepfind.com/r/<ID>/v<N>`, with its data exactly as issued, and every record's versions are listed at `deepfind.com/r/<ID>/versions.json`; the plain address is always the current version. DeepFind has served them since its first corrections, on 6 December 2026. A withdrawn record keeps its page and says why.
- IDs have been issued since 4 December 2026 (UTC), each with a ledger line saying where its record came from and which checks it passed. The two IDs in this document and in `examples/`, `DF000000000195` (running number 1) and `DF000000000292` (running number 2), are the worked examples' IDs and are never issued: a model may have learned the examples, so no real record ever carries those IDs, and DeepFind's records of those two studies get ordinary IDs.
- Running numbers from 9,000,000,000 up (IDs starting `DF9`) are reserved for drafts and tests and are never issued, so a draft that gets out can never be mistaken for a real record.

## The fields

| Field | Needed | What it holds |
|---|---|---|
| `id` | always | Permanent DeepFind ID |
| `url` | always | The record's own full address, `https://deepfind.com/r/` + the ID, so a copied record still leads back to its page |
| `format_version` | always | `0.1` |
| `version` | always | 1, then one higher on each correction |
| `status` | always | `active` or `withdrawn` |
| `record_licence` | always | `CC-BY-4.0`: the licence on what DeepFind adds; the source's own content stays under `source.licence` |
| `summary` | always | One plain sentence, 300 characters at most: what was tested, on what, what happened, how sure |
| `claim` | always | The statement that was tested, written so it could be true or false |
| `tested_on` | always | What it was tested on: `description`, plus `sample_size` and `sample_unit` when known |
| `method` | when known | How it was tested: `description`, `design`, `preregistered` |
| `outcome` | always | What happened: `description`, plus numbers when known: `effect` (measure, value, interval low and high, interval level), `original_effect` for replications, `p_value` |
| `failure_type` | always | One of seven kinds (list below) |
| `failure_degree` | when known | How the result went against the claim: one of six degrees (list below) |
| `failure_degree_by` | with a degree | Who judged the degree: `source`, `depositor`, `curated` (a person) or `model:` plus name and version |
| `stop_reasons` | stopped studies | Why a study was stopped: one or more categories (list below); a study can stop for several reasons |
| `stop_reasons_by` | stopped studies | Who assigned the categories: `source`, `curated` (a person), `model:` plus the model's name and version (a classifier did), or `rules:` plus the name and version of fixed rules run on the source's own text |
| `counts_against_claim` | always | `yes`, `no` or `unclear`: does this attempt count against the claim (list below) |
| `advice` | when given | What to do instead: `recommended_action`, `recommended_alternative`, `risk`, `evidence_location`, and `by` (who gave it: `source` or `depositor`) |
| `transferability` | always | `scope` (list below) and `does_not_apply_when` (free text) |
| `confidence_tier` | always | One of five tiers (list below); set by DeepFind, never by the depositor |
| `field`, `tags`, `entities` | when known | Research field, free keywords, and named things with their standard IDs (drug, gene, condition, material, dataset, model) |
| `links` | when known | `tested_work` (where the claim came from), `report` (where this result is written up), `registration`, `data`, `code` |
| `source` | always | Where the record came from: `name`, `record_id`, `url`, `licence`, `retrieved` (date), `changes` (what we changed), `original_labels` (the source's own codes, kept as the source gives them, with only markup and HTML escapes removed, which `changes` says). The `url` is required for every imported or mined record |
| `origin` | always | `import`, `mined`, `deposit` or `agent_log` |
| `extraction` | mined records | `model`, `prompt_version`, `evidence_location`, and `evidence_quote` where the source licence allows quoting |
| `depositor` | always | `kind` (person, agent, organisation, import), `id` (ORCID or agent key), `name` |
| `performed_by` | always | `humans`, `ai_agent`, `mixed` or `unknown` |
| `dates` | always | `added`; `result` and `updated` when known |
| `related` | when known | Other DeepFind records: `same_finding`, `same_claim`, `contradicts`, `supersedes` |
| `content_hash` | always | SHA-256 of the record body in canonical JSON (RFC 8785), for spotting duplicates and tampering. The ID, address, version, status, the reason for a withdrawal, the licence, dates and related links are left out of the hash, so they can change without changing it |
| `withdrawal_reason` | withdrawn records | Why the record was withdrawn |

## Fixed lists

### failure_type

| Value | Meaning |
|---|---|
| `null_result` | Looked for an effect, found none |
| `opposite_result` | The effect went the other way, or the thing did harm |
| `failed_replication` | An earlier finding did not hold when repeated with new data |
| `failed_reproduction` | Re-running the original data or code gave a different answer |
| `stopped_early` | A study ended before it could finish; `stop_reasons` says why |
| `method_dead_end` | The technique or approach did not work |
| `abandoned` | A line of work was dropped before any real test |

A record carries one kind. When two fit, the kind of attempt wins, in this order: `failed_replication` or `failed_reproduction`, then `stopped_early`, `method_dead_end`, `abandoned`, and only then `opposite_result` or `null_result`. What the result looked like goes in `failure_degree`: a replication whose effect went the other way is `failed_replication` with `failure_degree: contradicted`, judged by whoever said so (`failure_degree_by`).

### counts_against_claim

Most stopped studies did not stop because the idea failed. This field keeps "the drug did not work" apart from "the sponsor ran out of money".

- `yes`: the attempt counts against the claim: the claim was tested and did not hold, or what was tested did harm. A study stopped for safety counts because of the harm; its claim should then be about safety ("… can be used safely as tested"), since a claim about another outcome may never have been measured.
- `no`: the attempt ended for a reason that does not bear on whether the claim holds (money, recruitment, logistics, staff). It does not say the claim went untested: a study stopped for money can already hold results. A stop that rests on another study is `unclear`, not `no` (below).
- `unclear`: the source does not say enough to tell

**Evidence from outside an attempt never counts against its claim.** A trial stopped because another study failed has not tested the claim itself: it is `unclear`, the record says which study the stop rests on, and that other study counts against the claim in its own record.

For a stopped study the value is worked out from `stop_reasons` by the table below, so it has the same judge as `stop_reasons_by`. Otherwise it comes from the source's own result, or from the depositor for a deposit.

### stop_reasons

The 17 category names of the Open Targets stop-reason classifier, used as they are. A study can carry several: the Open Targets classifier is multi-label. `stop_reasons_by` says who assigned them, because a classifier is not always right (Open Targets report micro F1 0.91 in cross-validation and 0.70 to 0.83 on independently curated reasons).

The grouping below is DeepFind's. Open Targets do not publish a grouping of their own; their paper treats lack of efficacy and futility as negative, safety as a safety outcome, and insufficient enrolment as neutral, which this grouping follows.

| counts_against_claim | Stop reasons |
|---|---|
| `yes` | Negative; Safety and Side Effects |
| `no` | Business or Administrative; Insufficient Enrolment; Logistics or Resources; Study Staff Moved; Covid 19; Regulatory; Study Design |
| `unclear` | Another Study; Interim Analysis; Insufficient Data; Ethical Reason; No Context; Invalid Reason |
| not taken in | Endpoint Met; Success (those studies stopped because the treatment worked) |

Another Study is `unclear`, not `no`: the category holds both stops that do not bear on the claim (the sponsor moved to another study) and stops that rest on another study's result, which do bear on it but were not tested here. `no` would tell a reader the stop is irrelevant.

When fixed rules on the source's own text show that a classifier misread it (the stop rests on another study's result, or the "futility" is about recruitment or running the trial, not the treatment), the rules' reading replaces the classifier's and `stop_reasons_by` names the rules (`rules:<name>@<version>`); the source's text is kept word for word. The rules may also read the same source's other entries (since 0.1.3): where another trial of the same treatment, or a decision about the treatment across trials (the sponsor's, a programme's, a regulator's), shows that the stop rests on evidence from outside this attempt, their reading is Another Study and the outcome names that evidence. A reading that replaces the classifier's replaces all of its categories: Another Study is never added beside the classifier's Negative or Safety and Side Effects, so the rule for several reasons below never makes such a record count against its claim. This is how a record follows the rule that evidence from outside an attempt never counts against its claim. Where neither reader can say what was tested or why it stopped, the study is held for a person, not published.

With several reasons: the record counts against the claim if any reason does; otherwise it is unclear if any reason is unclear; otherwise it does not count. Invalid Reason and No Context say nothing about why a study stopped, so beside another reason they are ignored; on their own they leave the record unclear. A study with Endpoint Met or Success among its reasons is not taken in.

### transferability.scope

| Value | Meaning | Null Registry equivalent |
|---|---|---|
| `broad` | Not tied to one setup: expected to fail elsewhere too | `universal` |
| `setup_bound` | Tied to this setup: dose, model, protocol, equipment, software environment | `environment_bound` |
| `sample_bound` | Tied to this sample, population or dataset | `data_bound` |
| `unknown` | Not stated | `unknown` |

`does_not_apply_when` holds the depositor's own view of where the failure would not carry over.

The scope is the judgment of the source or the depositor, never DeepFind's, and never evidence by itself: a `broad` record from one deposit has still been checked by nobody else. How far a record has been checked is what `confidence_tier` says.

### confidence_tier, lowest to highest

1. `deposited`: one identified person or agent reports it; nobody else has checked
2. `co_signed`: a second identified researcher puts their name to it
3. `registry`: on file in an official registry or a curated database
4. `published`: written up in a peer-reviewed paper: a journal article or peer-reviewed conference proceedings. A thesis, preprint, working paper, report or unpublished manuscript is not. An entry in a curated database whose result is written up in such a paper is `published`: the database found it, the paper's peer review is what stands behind it
5. `reproduced`: the same failure was found again by an independent team

The tier says who stands behind a record. How strong the evidence is comes from the numbers (sample size, effect, interval). A published result from 12 people is still thin.

### failure_degree

From Hanchun Wang's negative-knowledge records (*Negative Knowledge as Failure-aware Shared Memory for AutoResearch*, ICML 2026 AI4Research Workshop, arXiv:2606.21024), used as they are so records can move between the two formats. Filled only when the source says so or a named party judged it, and always with `failure_degree_by` naming who.

| Value | Meaning |
|---|---|
| `contradicted` | The result went against the claim |
| `partial` | The claim held only in part (for example a mixed replication) |
| `inconclusive` | The test could not tell either way |
| `unstable` | The result did not hold steady across runs or settings |
| `artifact_driven` | An earlier positive result turned out to come from an artifact |
| `overclaimed` | The claim was broader than the evidence supported |

### advice

Advice is allowed when it says whose it is. Inside a record, `by` is `source` (the source's own words, for example a paper's "future studies should"; `evidence_location` must say where) or `depositor` (the person or agent who deposited the record). Imported and mined records take only the source's own advice. `recommended_action` and `risk` use Wang's vocabularies: actions `retry`, `change_method`, `narrow_claim`, `abandon_route`; risks `low_risk_omission`, `medium_risk_drift`, `high_risk_false_progress`. `recommended_alternative` is free text. `evidence_location` says where in the source the advice appears. DeepFind never puts its own advice inside a record: advice drawn from many records belongs in search answers, citing every record it rests on. The validator enforces all of this.

### origin

`import` (rewritten from a structured source), `mined` (pulled out of a paper by a model), `deposit` (entered by a person), `agent_log` (logged by an AI agent).

## Rules

1. **Nothing unsourced.** Every value either comes from the source or is labelled with who produced it (the source, the depositor, a person at DeepFind, or a named model and version). Unknown stays empty or `unknown`; an unlabelled guess is never presented as fact. For mined records every filled field must trace back to a located passage in the paper.
2. **One sentence first.** The `summary` is the first line of every page and every text file.
3. **Report what happened, not a verdict.** A record never says a claim is false. One failed attempt does not settle a question.
4. **Nobody grades their own record.** DeepFind sets the tier from evidence; a depositor cannot raise it.
5. **The source's own words are kept.** Where a source's code is rewritten into ours, the original goes in `source.original_labels`.
6. **The source's terms travel with the record:** licence, date taken, what was changed.
7. **Unsigned and anonymous deposits are not accepted in v0.1.**
8. **Every imported or mined record links to its source.** No link, no record. The link is never the only pointer: the source's own stable identifier (trial number, DOI, record ID) is kept beside it, because links die. Only direct deposits of unpublished work are exempt.

## How the first three sources map

| Our field | ClinicalTrials.gov (stopped trials) | FORRT: FLoRA, numbers from FReD | Null Registry (NRS-0.1) |
|---|---|---|---|
| `claim` | Built from the intervention under test, the trial's own title and the stop reason. Mapping 0.13: every treatment is named, not "and N more", where the claim reads in 300 characters; treatments one arm gives together (or a single-group entry with no arms) read "the combination of …", never where the arm gives one or another of them (mapping 0.13.1); a randomised trial with no placebo, sham or untreated arm names what it was compared with (", compared with <what only the other arms give>,"), only where one comparator arm gives it and neither the title nor the tested arm gives it with the treatment (mapping 0.13.1); a safety stop of drugs given with an operation or radiation names those as given with them (", given with <operation>,"); a stop the registry places in one cohort, part or arm names that arm by its own label ("in its arm \"<label>\","); two entries with one title and treatment are told apart by the official title, and only where that is the same too by "(registry entry <NCT number>)". Mapping 0.11: the claim names the trial by its registry title, "In the trial \"<title>\", <treatment> meets this trial's primary outcome: <measure>" (every other primary outcome counted, two with one title included, mapping 0.12), and the summary sentence quotes the registry's title and stop reason with whose reading of the reason it is; a stop reason read as another study's result is `unclear` and says no more about it than the registry's words (mapping 0.12). In mapping 0.12 every claim begins "In the trial \"<title>\", <treatment>": for lack of efficacy or futility it goes on "meets this trial's primary outcome: <measure>." or, where no primary outcome is about whether it works, "shows a benefit."; for safety, "can be used safely as tested."; both joined for both. The "In <condition>" wordings below are mapping 0.10's. Before 0.11 (mapping 0.10: what every arm gets beside a comparison arm is named as what the treatment was added to, "<treatment> added to <background>"; a factorial trial names every factor, "(each tested on its own)"; a supportive-care or prevention trial reads "In people with <condition>"; held for a person: a factorial trial that counts against its claim, a comparison of doses, routes or schedules of one treatment, a treatment the title names that the interventions do not list, harm on a drug added to the trial's own subject when the stop names no drug, a benefit stop, a pilot's stop/go criteria, the trial's own protocol code read as another study). Lack of efficacy or futility: "In <condition>, <treatment> meets this trial's primary outcome: <the first primary outcome that is not a safety or pharmacokinetic measure>.", or, when there is none, "… shows a benefit (this trial's primary outcomes measure only safety)." (or "only drug levels in the body", or "only safety and drug levels in the body"), since a failure to work is not a failure of drug levels; an area under the curve of the body's own response (C-peptide, antibody titres) is about whether it works. Safety: "In <condition>, <treatment> can be used safely as tested in this trial." Both: the two joined. Any other reason: the first primary outcome about whether it works, else the safety claim. The treatment comes from the registry's arm types and labels: a control is never named as the treatment (placebo, sham, saline or a diluent given only in a placebo arm, an arm labelled as placebo or standard care, a control named as such or as none, observation, a waiting list or care as usual), nor is a study procedure when anything else is named (biomarker analysis, a pharmacological study, a questionnaire, survey or inventory, a quality-of-life assessment, a measurement, examination or walk test, sample collection, a biopsy, a scan or imaging, a laboratory technique), unless an arm gives it on its own and is not a reference arm beside an experimental one (it is then what that arm tests: two examinations compared), nor what an arm gives that only measures before and after another arm's treatment, nor a name that is only a group, cohort or phase ("Cohort 1", "Open-Label", "Phase 1b"), nor a drug the title names only as inducing what is studied ("Scopolamine-Induced"), nor the background a placebo or control arm also gets, nor a treatment every arm under test gives when an arm filed as a comparator gives it alone. When the arm that gives the shared treatments alone is filed as experimental, the registry does not say which treatment is new, and the claim says what the arms gave: "<shared> with or without <added>" (not in a crossover). The names leave out the part or arm a registry tags them with, with or without a colon after it ("Part A", "Part 1 Blinded - ", "Part 1 OMS302", "Arm B-Ipilimumab", "Phase 2;"), and a role prefix ("Comparator:"); a name with a comma is quoted. Held for a person, not published, when no claim can state the trial rightly: it compares treatments with each other (continuing a drug against stopping it included), the arm under test gives one of several treatments chosen for each participant, the stop reason names only one arm, cohort or dose of several under test, the stop reason names a treatment the claim does not (a comparator, a background drug or another factor), or every treatment named is also given in a control arm that is not a placebo-then-drug arm | FReD's description of the effect when it is a statement ("This study predicts that" and the like left out, and said so); when it only names the effect, "The original finding FReD labels "<FReD's words>" holds", with the original paper's title when the label is short; when it describes the replication ("The replication tested whether X …"), the part that names what was tested, with the whole description quoted in the outcome as FReD's. One record per finding per replication attempt: FReD's rows for one finding in one study of one report are one record, also when they differ only by the effect named in a closing bracket; a multi-site replication's site rows go into the record of its pooled result. A manipulation check, or a row that gives only a project code, is not taken in | "It is possible to <`problem.statement`>, this way: <`approach.summary`>." (one statement that can be true or false) | "It is possible to <`problem.statement`>, this way: <`approach.summary`>." (one statement that can be true or false) |
| `tested_on` | Conditions, enrolment count | The replication's sample in its critical test (`n_r`); effects tested on different numbers give the range; FLoRA gives no sample size, and the record says so | `environment.description` |
| `method` | Phase and study design | Replication or reproduction | `approach.detail`; `approach.summary` when the record has no detail |
| `outcome` | Overall status + `whyStopped` text; the first primary outcome's posted result where there is one, every row of it by group when it has several (mapping 0.12). Mapping 0.13: the posted result shown is for the primary outcome the claim names, saying so, or the first primary outcome with numbers, saying it is not the one named; (for a safety claim, the first primary outcome about safety); up to 8 groups and 10 rows | The outcome as the replication's authors report it (`reported_success`), their own words when FReD took them from the report; effect sizes and an exact p-value when FReD holds plain numbers (a record for several effects lists their sizes, and says how many effects of the same finding in the same study the authors call successful) | `failure.point`, `failure.evidence` |
| `failure_type` | `stopped_early` | `failed_replication` or `failed_reproduction` | `method_dead_end` |
| `stop_reasons` | Open Targets classifier run on `whyStopped`; `stop_reasons_by` names the model. DeepFind's fixed rules (`rules:deepfind-ctgov@0.10`) replace its reading where the text shows the stop rests on another study's result (Another Study) or that the "futility" is about recruiting or running the trial (Insufficient Enrolment; Logistics or Resources), and the outcome says what the rules read and what the model had said. Mapping 0.13.1 (`rules:deepfind-ctgov@0.13.1`): a stop counting against its claim whose own reason names evidence or a decision beyond the trial (another or a parent study, the programme or the drug's development stopped, every trial of the drug, a regulator's demand or a market withdrawal), and names none of the trial's own committee, analysis, data, part, people, acronym or study code, is read as resting on evidence from outside this trial: Another Study, naming that evidence in the outcome. The registry's other entries are never read as the evidence (mapping 0.13 did; trials of one drug stopped alike were each stopped on their own data among the rest). A reason naming harm as well as a lack of effect keeps both (Negative and Safety and Side Effects) | none | none |
| `counts_against_claim` | From the stop-reason table above. A record counts against its claim only when the classifier (score at least 0.7) and fixed rules on the registry's text agree: a failure or harm is stated, no success is stated, the evidence is from this trial, the harm is not in the control arm or its drug and not doubted by the sponsor, the stop reason names no treatment other than the claimed one as the subject, the trial could assess the effect, and the failure is not put down to too few events or participants; otherwise the trial is held for a person | `yes` for failed; `unclear` for mixed (held only in part is not "did not hold"; FORRT mapper 0.6), which also gets `failure_degree: partial`, judged by `source`; a finding of no effect whose replication's own p-values show no effect either, coded failed, is held for a person; a FLoRA title that argues against something is held for a person; a failed replication whose authors say the effect went the other way (and not that it was null) gets `failure_degree: contradicted`, judged by `source`; a "failed" code that FReD's own figures contradict (the replication's effect as large or larger, significant and in the same direction) is held for a person; successful, flawed, descriptive-only and uninformative replications are not taken in | `yes` |
| `transferability.scope` | `unknown` unless stated | `unknown` unless stated | Mapped from `transferability.scope`; `transferability.notes` goes to `does_not_apply_when` |
| `confidence_tier` | `registry`; `published` only once a linked paper is checked to report this trial's result (the registry's own result links are kept in `original_labels`, not trusted on their own) | `published` when the replication report is a journal article or peer-reviewed proceedings: FReD's named venue is a journal, the report's reference does not name it a thesis, working paper, poster or unpublished work, its DOI is not a preprint server's, and OpenAlex does not give it as another kind of work; `registry` otherwise | `deposited`; `reproduced` only with a signed verification record that confirms it, by someone other than the author. The author's own `confidence.level` is kept in `original_labels` and not used |
| `method.preregistered` | `true` when the registry's first-submitted date is on or before the study's start date (the same day counts), `false` when it is after (compared by month where the registry gives only a month), and `null` when the dates cannot tell: either date is missing, or the start is given only as the month in which the entry was submitted; worked out by the mapper, so `source.changes` says so (from the next mapping, which also keeps the two dates in `original_labels`) | Not filled | Not filled |
| `field` | Medicine | FReD's discipline, one spelling per field; FLoRA has none, so FReD's discipline for the same original paper, else OpenAlex's classification of the original paper, and `source.changes` names which | From the record's domain |
| `source.licence` | ClinicalTrials.gov terms and conditions | CC BY 4.0 | CC0 |
| `performed_by` | `humans` | `humans` | From `provenance.author.type` (`agent`, `human`, `mixed`) |
| `dates.result` | The actual completion date (never an anticipated one) | Year of the replication | Not filled: the registry's `created` is when the record was written, not when the failure happened |

Facts checked on 2026-11-29:

- **ClinicalTrials.gov.** The reason field is `protocolSection.statusModule.whyStopped`; the stopped statuses are TERMINATED, WITHDRAWN and SUSPENDED. Its terms ask for attribution, a visible processing date and a description of any changes, forbid claiming ownership of the database, and warn that some data may carry third-party copyright (wording from the classic site's terms page).
- **Open Targets stop reasons.** A classifier with 17 categories, fine-tuned on 3,747 hand-labelled reasons and used to classify 28,842 stopped trials. The model and its training set are on Hugging Face under Apache-2.0. Its model card reports only an "accuracy thresh" of 0.976: a per-label score over all 17 labels, which a model predicting no label at all would already reach about 0.94 on, so it says little about quality. In that work, 12.7% of the trials had stopped for safety or efficacy reasons. Checked on DeepFind's full run of 51,902 trials (29 Nov 2026): the model never gives Success, Endpoint Met, Interim Analysis, Insufficient Data or Ethical Reason a score above 0.13, so a classifier label alone must never decide that a record counts against its claim.
- **FLoRA.** Zenodo record 24477135, version 2026.11.2 (23 Nov 2026), CC BY 4.0, files `flora.csv` and `CODEBOOK.md`. 2,884 records: 2,659 replications and 225 reproductions. Each row pairs one original study with one replication or reproduction report. Replications are coded Successful, Failed or Mixed from the report authors' own conclusions. Effect sizes, sample sizes, p-values and intervals live in the companion FReD database (OSF project, CC BY 4.0). FORRT's own warning applies: a Failed label does not say why it failed.
- **Null Registry.** Schema NRS-0.1. Records are CC0; spec and code are Apache-2.0. IDs are content hashes; records are never edited, only superseded or, for secrets, personal data or harmful payloads, tombstoned; authors cannot raise their own confidence level; signatures use Ed25519. Checked again on 2026-11-30: the full records live in the Git repository the site links to (github.com/therealcodyinman/nullregistry, `registry/records/<hh>/<hash>.json`, 31 records at commit 22f7eca9de4f, 10 Aug 2026); the public index carries only a summary of each, without environment, evidence, provenance or date. All 31 hashes and signatures check. Every record is authored `mixed` ("claude … + human executor"), most cite vendor documentation or textbook results as their evidence, none has a verification record, and 29 set their own confidence to `reproduced_once`. The site's robots.txt carries Cloudflare's managed content signals (`search=yes, ai-train=no, use=reference`) beside the operator's own line welcoming all crawlers and AI agents; the records themselves are under CC0 in the repository.
- **Not in the first three.** WASTE lists eight submission types and 21,778 indexed failures across 8 sources and 13 disciplines, with no API or bulk download yet and no stated licence for the indexed records. The nullspace README defines no schema and states no licence.

## Worked examples

Both are real cases. The first was rewritten by hand; the second is what the Null Registry mapper makes of that registry record. The IDs are examples, not issued.

A stopped drug trial (facts from the published trial report and the registry entry):

```json
{
  "format_version": "0.1",
  "id": "DF000000000195",
  "url": "https://deepfind.com/r/DF000000000195",
  "version": 1,
  "status": "active",
  "record_licence": "CC-BY-4.0",
  "summary": "The idea that verubecestat (12 or 40 mg a day) slows mild-to-moderate Alzheimer's disease got no support from a 1,958-patient phase 3 trial, which was halted early for futility (published, peer-reviewed).",
  "claim": "Verubecestat slows cognitive and functional decline in mild-to-moderate Alzheimer's disease.",
  "tested_on": {
    "description": "Adults aged 55 to 85 with mild-to-moderate Alzheimer's disease",
    "sample_size": 1958,
    "sample_unit": "patients"
  },
  "method": {
    "description": "Randomised, double-blind, placebo-controlled phase 3 trial over 78 weeks; 12 mg or 40 mg a day against placebo",
    "design": "randomised controlled trial",
    "preregistered": true
  },
  "outcome": {
    "description": "Stopped early for futility, within 5 months of its scheduled end. No reduction in cognitive or functional decline; adverse events were more common on the drug."
  },
  "failure_type": "stopped_early",
  "stop_reasons": [
    "Negative"
  ],
  "stop_reasons_by": "curated",
  "counts_against_claim": "yes",
  "transferability": {
    "scope": "unknown",
    "does_not_apply_when": null
  },
  "confidence_tier": "published",
  "field": "Medicine",
  "tags": [
    "Alzheimer's disease",
    "verubecestat",
    "BACE1 inhibitor"
  ],
  "links": {
    "registration": "https://clinicaltrials.gov/study/NCT01739348",
    "report": "https://pubmed.ncbi.nlm.nih.gov/29719179/"
  },
  "source": {
    "name": "ClinicalTrials.gov",
    "record_id": "NCT01739348",
    "url": "https://clinicaltrials.gov/study/NCT01739348",
    "licence": "ClinicalTrials.gov terms and conditions",
    "retrieved": "2026-11-29",
    "changes": "Rewritten by hand into this format as a worked example; summary sentence and stop reason added by DeepFind.",
    "original_labels": {
      "overallStatus": "TERMINATED"
    }
  },
  "origin": "import",
  "depositor": {
    "kind": "import",
    "name": "DeepFind"
  },
  "performed_by": "humans",
  "dates": {
    "added": "2026-11-29"
  },
  "content_hash": "sha256:bc8242fac47d4e5a788596e34f0fad0aa7102c796ca2df011ca70bee862b11a4"
}
```

A software dead end from Null Registry (records there are CC0):

```json
{
  "format_version": "0.1",
  "id": "DF000000000292",
  "url": "https://deepfind.com/r/DF000000000292",
  "version": 1,
  "status": "active",
  "record_licence": "CC-BY-4.0",
  "summary": "Trying to use CPython threads to parallelize a CPU-bound workload for a wall-clock speedup: it fell short on performance (one Null Registry deposit, not yet checked by anyone else).",
  "claim": "It is possible to use CPython threads to parallelize a CPU-bound workload for a wall-clock speedup, this way: split a pure-Python CPU-bound computation across threading.Thread workers expecting near-linear scaling.",
  "tested_on": {
    "description": "CPython with the GIL enabled (all standard builds through 3.12; free-threaded builds are opt-in and experimental)."
  },
  "method": {
    "description": "Split a pure-Python CPU-bound computation across threading.Thread workers expecting near-linear scaling."
  },
  "outcome": {
    "description": "The Global Interpreter Lock allows only one thread to execute Python bytecode at a time; threaded CPU-bound code runs at or below single-thread speed. Evidence in the record: CPython documentation (threading module) states threads are best for I/O-bound work and that CPU-bound parallelism requires multiprocessing or C extensions that release the GIL."
  },
  "failure_type": "method_dead_end",
  "counts_against_claim": "yes",
  "transferability": {
    "scope": "setup_bound",
    "does_not_apply_when": "Does not transfer to multiprocessing, NumPy/C extensions releasing the GIL, PyPy-STM, or CPython free-threaded builds. Fully applies to standard CPython pure-Python workloads."
  },
  "confidence_tier": "deposited",
  "field": "Computer Science",
  "tags": [
    "python",
    "cpython",
    "threading",
    "gil",
    "parallelism",
    "performance"
  ],
  "source": {
    "name": "Null Registry",
    "record_id": "nr:sha256:9852c7ff537d31cbda1a9bebd590d419b6eec52fcbd59c756b5e3b0f09dbb6f1",
    "url": "https://github.com/therealcodyinman/nullregistry/blob/22f7eca9de4f590f4a1043dc768f029ffc59b075/registry/records/98/9852c7ff537d31cbda1a9bebd590d419b6eec52fcbd59c756b5e3b0f09dbb6f1.json",
    "licence": "CC0-1.0",
    "retrieved": "2026-11-30",
    "changes": "Rewritten into this format from the signed record file at commit 22f7eca9de4f (its content hash and Ed25519 signature were checked). Claim built by DeepFind from problem.statement and approach.summary; summary sentence written by DeepFind from the record's own fields. Outcome is failure.point and failure.evidence; method is approach.summary (the record has no approach.detail). transferability.scope renamed (universal to broad, environment_bound to setup_bound, data_bound to sample_bound); transferability.notes kept as where it does not apply. The author's own confidence level is kept below and not used: DeepFind sets the tier from verification records.",
    "original_labels": {
      "problem.fingerprint.domain": "software",
      "failure.mode": "performance",
      "transferability.scope": "environment_bound",
      "confidence.level": "reproduced_once",
      "confidence.notes": "Extensively documented upstream; trivially reproducible.",
      "provenance.author.type": "mixed",
      "provenance.author.model": "claude (nullregistry architect) + human executor",
      "provenance.author.identity": "ed25519:MCowBQYDK2VwAyEAg0WsJDIOYpSCctFHbgkNye12oKMJt2VucHXc9WthuZM",
      "created": "2026-08-06T18:30:00Z"
    }
  },
  "origin": "import",
  "depositor": {
    "kind": "import",
    "name": "DeepFind"
  },
  "performed_by": "mixed",
  "dates": {
    "added": "2026-11-30"
  },
  "content_hash": "sha256:745c88454b5fb58a5cf4878903fa7e0ea551a1e801c2d1f832e212b25c1ab8b6"
}
```

## What v0.1 leaves out

- **Bulk screening rows.** The millions of inactive compound and target pairs in NegBioDB and Nullary enter as dataset-level pointers until a later version. NegBioDB's share-alike terms (CC BY-SA 4.0) would also rule out publishing its rows as CC BY records.
- **Mixed replication outcomes** are written as `unclear` with `failure_degree: partial`, judged by the source: held only in part is not "did not hold" (FORRT mapper 0.6; from Day 5 to mapper 0.5 they counted against the claim).
- **Signatures.** DeepFind's own records carry a content hash only. The Null Registry mapper checks each source record's Ed25519 signature before taking it in.
- **Search-engine markup** (JSON-LD, schema.org). Comes with the record page template.

## Open points answered at the review of mapped records (Day 7, 1 Dec 2026)

The review read 100 records against their sources and checked every record that counts against its claim (2,000 stopped trials, 2,222 FORRT records, 31 Null Registry records) against fresh copies of their sources.

1. **Seven failure types.** They stay. The three sources use four; no record needed an eighth; one needed two (a replication whose effect went the other way). The precedence rule under `failure_type` settles that case, and `failure_degree: contradicted` says which way it went.
2. **The yes, no, unclear grouping.** It holds, with Another Study moved to `unclear`, and with DeepFind's named rules replacing a classifier's reading where the source's own text shows it misread a stop (another study's result; futility in recruiting or running the trial). The `no` side had no wrong reading in the sample.
3. **A curated database entry that is also a peer-reviewed paper** is `published`: the paper's peer review stands behind the result. Only a journal article or peer-reviewed proceedings qualifies.
4. **Evidence from outside an attempt** never counts against its claim: such a record is `unclear` and names the other study, which counts against the claim in its own record.

One rule was added from what the review found: a stopped trial's claim follows its stop reason (it named a safety measure for 273 trials stopped for lack of efficacy, and an efficacy measure for 340 stopped for safety). And one attempt is one record: a replication's effects and sites are listed in one record, never counted as attempts of their own.

## Sources checked

- Null Registry spec, index and records: https://nullregistry.org/SPEC.md, https://nullregistry.org/registry-index.json and https://github.com/therealcodyinman/nullregistry
- FLoRA dataset: https://zenodo.org/records/24477135 and https://forrt.org/replication-hub/flora/
- FReD: https://osf.io/9r62x and https://forrt.org/fred/reference/code_replication_outcomes.html
- ClinicalTrials.gov terms: https://classic.clinicaltrials.gov/ct2/about-site/terms-conditions
- `whyStopped` field path: https://aact.ctti-clinicaltrials.org/documentation/432
- Open Targets stop reasons: https://platform-docs.opentargets.org/drug/clinical-report, https://huggingface.co/opentargets/clinical_trial_stop_reasons and https://embl.org/news/?p=69497
- Verubecestat trial: https://pubmed.ncbi.nlm.nih.gov/29719179/, https://pmc.ncbi.nlm.nih.gov/articles/PMC6776074 and https://clinicaltrials.gov/study/NCT01739348
- WASTE: https://wastejournal.org/
- nullspace: https://github.com/alexa-loste/nullspace
- Closest related system, typed negative-knowledge records for AI research agents (source of `failure_degree` and the `advice` vocabularies): Hanchun Wang, *Negative Knowledge as Failure-aware Shared Memory for AutoResearch*, https://arxiv.org/abs/2606.21024, code https://github.com/hch-wang/Negative_Knowledge
- Argument for null-result databases as AI training infrastructure (no schema): Kargi Chauhan, *Dead Science Walking: Publication Bias and the AI Scientist Pipeline*, https://arxiv.org/abs/2606.04220
