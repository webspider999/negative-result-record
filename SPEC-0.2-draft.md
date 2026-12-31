# Negative Result Record: format 0.2 (draft)

Status: draft, 30 December 2026. Not in use: no record is issued in it until it is released and frozen. Format 0.2 is format 0.1 (`SPEC.md`) plus the changes below; everything not named here is as in 0.1. Records written in 0.1 stay valid as they are and are not converted. The schema is `schema/negative-result-record-0.2.schema.json`, written from the 0.1 schema by `tools/make_schema_02.py`; `nrr.py` checks each record against the version it names.

0.2 exists for deposits: records of unpublished work, put on file by the people who did it. It replaces 0.1's rule 7 (no unsigned deposits): what 0.2 asks for is a confirmed person, as below, not a signature.

## Who may read a record

A **deposit** is a record whose `origin` is `deposit` or `agent_log`. Every deposit, the issuer's own included, is under `LicenseRef-DeepFind-Deposit-1.0`: it is read in full only by people signed in. An imported or mined record is `CC-BY-4.0`, open to anyone, as in 0.1.

- **The public view** is what everyone else sees of a deposit: `format_version`, `id`, `url`, `version`, `status`, `record_licence`, `public_line`, `field`, `confidence_tier`, `performed_by`, the date it was added, the depositor's name and the institutions that confirmed them. For an agent's deposit, the name and institutions are those of the responsible person. Nothing else is shown: not the claim, summary, method, result, advice, `subfield`, tags, links, choices, ORCID iD or content hash (a hash would let someone test a guess at the content). `nrr.py public-view` makes it. Every page, file, list, search answer and AI answer about a deposit is made from it, never from the record. A draft, or a record that does not pass the validator, has an empty public view.
- **`public_line`** is needed on every deposit, 200 characters at most. It is one sentence that starts "Tested whether" (or "Planned to test whether") and says what was tried and on what, then one fixed ending that must agree with `counts_against_claim`: `yes` "It did not." or "It could not.", `unclear` "It was not settled.", `no` "It ended early for other reasons." "Planned" never goes with `yes`. The validator checks the start and the ending, and warns of a possible second sentence and of any number that is not in the claim or the sample size. It cannot judge the words in between, so the depositor reads the whole line and agrees to it, and `public_line_approved_on` gives the day. For an agent's deposit it is the responsible person who agrees, for DeepFind's own a person at DeepFind. In a draft, a line that is not finished is a warning.
- **`field`** on a deposit is one of: Biology, Chemistry, Computer Science, Economics, Engineering, Environmental Science, Materials Science, Mathematics, Medicine, Neuroscience, Physics, Psychology, Other.
- **Names** of people and organisations are one line of at most 200 visible characters, without an address. A person's name has no digits.
- The deposit licence is not written yet, and the validator cannot know that: the issuer puts no record under it until its text is published. A deposit that must be open (a funder's rule, or DeepFind closing) needs a later version of this format.

## Drafts

`status` gains `draft`: a record that was never issued. A draft and an ID starting `DF9` always go together, and a draft has no `record_licence` and an empty public view. A deposit whose depositor nobody has confirmed yet stays a draft.

## Who deposited it

| `origin` | `depositor.kind` | `verified_by` | Also needed |
|---|---|---|---|
| `deposit` | `person` | `orcid` | `trust` holds an affiliation or an email domain confirmed by an organisation with a ROR ID (ROR is the open list of research organisations). A paper alone is not enough. `consents` |
| `deposit` | `organisation` | `issuer` | Only DeepFind, for its own work, as `id` `deepfind` and `name` `DeepFind`. No outside confirmation and no `consents` |
| `agent_log` | `agent` | `agent_key` | `responsible`: a person who meets the same rule as a depositor. `consents` |

The validator checks what a record says. Whether it is true is for the service that issues it: `depositor`, `trust` and `verified_by` come from the sign-in and from ROR's own list, never from what the depositor typed. The organisation's name in `trust` is ROR's own name for it. The format holds no signature.

- An ORCID iD is written bare: `0000-0002-1825-0097`.
- **`depositor.trust`**: what an organisation or a publisher, not the person, has confirmed on the ORCID record: `kind` (`affiliation`, `email_domain`, `work`), `by`, and where known `domain`, `ror` and `ror_type`. A confirmation says the person belongs there. It does not say the attempt took place.
- **`written_by`** (needed on a deposit on record): who wrote the record's text: `depositor`, `curated`, `model:` or `rules:` plus a name without spaces (`model:name-1`). An AI's draft that a person read and sent is `model:`.
- **`performed_with`**: the AI models that did the work. Needed on a deposit when `performed_by` is `ai_agent` or `mixed`, and refused otherwise. DeepFind's own deposit never says `unknown`.
- A deposit has no `source` and no `extraction`, and nothing in it is said by `source`.
- An imported or mined record is filed as an import (`depositor.kind` `import`), without `verified_by`, `trust`, `consents` or `co_signers`.
- `advice` on a deposit is the depositor's. DeepFind adds none of its own to anyone else's record, as in 0.1; on its own deposit it is the depositor.
- **`consents`**: the choices of the depositor (for an agent's deposit, of the responsible person) on whether companies may buy a licence to train AI on the deposit (`ai_training`) and whether it may be shown in demonstrations (`show_as_example`), with `set_on`. They give a reader no permission. They can change at any time, so they are outside the content hash.
- **`confidence_tier`** on a deposit is `deposited` or `co_signed`.
- A new deposit is never written in format 0.1: the validator cannot refuse one, so the service that issues does. The public view of a 0.1 record filed as a deposit is empty.

## Others who put their name to it

- **`co_signers`**: name, `orcid`, `trust` (the same rule as a depositor), `knows_work` (`team`: part of the team; `saw_data`: saw the data or results) and `date`. Never the depositor or the responsible person. The first co-signer moves a deposit from `deposited` to `co_signed`, and neither stands without the other. Adding one is a new version.
- **`confirmations`**: on an imported or mined record, someone who did the work read this record of it: name, `orcid`, `matched_by` (`orcid_work` or `source_address`), `role`, `result` (`confirmed` or `corrected`) and `date`. Never raises the tier, and never on a deposit.

## What is said about the attempt

- **`failure_type`** gains an eighth value, `data_fault`: a dataset, file or table that others can use is not what it says it is, shown by a check of the data itself. The claim is what the data say of themselves ("each row is one person"). `counts_against_claim` is `yes` when the fault is certain and `unclear` when it is only likely; when part is certain and part only likely, the claim fails on the certain part and the outcome keeps the two apart. It is for a fault in the data, not for data that are too few or that do not suit a question, and not for a result that fails when the data are used as they stand. In 0.1's order of precedence it comes after `abandoned` and before `opposite_result` and `null_result`. (Three deposits written on 31 December 2026 needed it: 0.1 left only `opposite_result` or `null_result`, and their writers did not agree on which.)
- **`failure_layer`** and **`failure_layer_by`**: where it failed, from Hanchun Wang's layers (arXiv:2606.21024): `implementation` (it broke down in the code), `communication` (the task was misread), `method` (carried out, did not work), `hypothesis` (the idea is contradicted), `measurement` (the measure could not tell). Always with who judged it.
- **`reproducibility`**: how often this result was seen within the attempt: `description`, and `runs` when counted.
- **`advice.notes`**: a tip or warning that is neither an action nor an alternative.
- **`subfield`**: the area within the field, from OpenAlex's list.
- **`stop_reasons_by`** may be `depositor`.
- **`abandoned`** may carry `stop_reasons`, so a study that ended before enrolling anyone can say why.

## Changes and withdrawal

- **`version_note`**, on every version after the first except a removed one: `by`, `why`, `changed` (names of fields) and `material` (whether it changes what a reader concludes). Outside the content hash.
- **A withdrawal** says `withdrawal_kind` (`duplicate`, `misstated`, `not_a_failed_attempt`, `source_withdrawn`, `depositor_request`, `removed`), `withdrawn_by` and `dates.withdrawn`, beside `withdrawal_reason`. `related` gains `superseded_by`.
- **`removed: true`**: the content is gone. What stays is `format_version`, `id`, `url`, `version`, `status`, `removed`, the date it was added and withdrawn, `withdrawal_kind`, `withdrawn_by`, `withdrawal_reason` and, where another record replaces it, `related` with `superseded_by` and nothing else. The reason is one fixed sentence for each kind (`REMOVED_REASON` in `nrr.py`), so nothing about the work or the person is left in it. A withdrawn deposit is always removed. The issuer removes its earlier versions too.

## Left for later

A mark for a correction being checked, a field for whether co-authors were told, signatures, and open deposits.

Not settled yet, and comments are welcome: whether a co-signature still stands after a correction that changes what a reader concludes.
