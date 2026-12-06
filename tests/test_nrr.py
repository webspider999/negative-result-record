import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import nrr  # noqa: E402

EXAMPLES = sorted((ROOT / "examples").glob("*.json"))


def load(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def rehash(r):
    r["content_hash"] = nrr.content_hash(r)
    return r


def errors(r):
    return nrr.validate(r)[0]


def test_examples_are_valid():
    assert len(EXAMPLES) >= 2
    for path in EXAMPLES:
        errs, warns = nrr.validate(json.loads(path.read_text(encoding="utf-8")))
        assert errs == [], (path.name, errs)
        assert warns == [], (path.name, warns)


def test_id_make_and_check():
    assert nrr.id_make(1) == "DF000000000195"
    assert nrr.id_valid("DF000000000195")
    assert not nrr.id_valid("DF000000000185")
    assert not nrr.id_valid("df000000000195")
    assert not nrr.id_valid("DF00000000195")


def test_every_single_digit_error_is_caught():
    good = nrr.id_make(4821973056)
    digits = good[2:]
    for pos in range(12):
        for d in "0123456789":
            if d != digits[pos]:
                assert not nrr.id_valid("DF" + digits[:pos] + d + digits[pos + 1:])


def test_every_neighbour_swap_is_caught():
    for n in (1, 4821973056, 9081726354, 31757):
        digits = nrr.id_make(n)[2:]
        for pos in range(11):
            if digits[pos] != digits[pos + 1]:
                swapped = digits[:pos] + digits[pos + 1] + digits[pos] + digits[pos + 2:]
                assert not nrr.id_valid("DF" + swapped)


def test_check_digits_00_01_99_fail():
    # DeepFind's blind read of its site, 4 Dec 2026: DF000000003299 left remainder 1 and passed, a second spelling of the
    # issued DF000000003202. ISO 7064 MOD 97-10 gives only 02 to 98.
    assert nrr.id_valid("DF000000003202") and not nrr.id_valid("DF000000003299")
    for number in range(0, 30000):
        canonical = nrr.id_make(number) if number else "DF000000000098"
        for cd in range(100):
            x = f"DF{number:010d}{cd:02d}"
            assert nrr.id_valid(x) == (x == canonical), x


def test_invented_id_is_rejected():
    r = load("stopped-trial.json")
    r["id"] = "DF000000000196"
    r["url"] = nrr.URL_PREFIX + r["id"]
    assert any("check digits" in e for e in errors(r))


def test_url_must_match_id():
    r = load("stopped-trial.json")
    r["url"] = "https://deepfind.com/r/DF000000000292"
    assert any(e.startswith("url:") for e in errors(r))


def test_missing_url_is_rejected():
    r = load("stopped-trial.json")
    del r["url"]
    assert errors(r)


def test_imported_record_needs_a_source_link():
    r = load("stopped-trial.json")
    del r["source"]["url"]
    assert errors(rehash(r))


def test_deposit_without_source_link_is_allowed_but_needs_depositor_id():
    r = load("software-dead-end.json")
    r["origin"] = "deposit"
    del r["source"]["url"]
    r["depositor"] = {"kind": "person", "name": "A Researcher"}
    assert errors(rehash(copy.deepcopy(r)))
    r["depositor"]["id"] = "https://orcid.org/0000-0002-1825-0097"
    assert errors(rehash(r)) == []


def test_stopped_study_needs_reasons_and_who_gave_them():
    r = load("stopped-trial.json")
    del r["stop_reasons"]
    assert errors(rehash(r))
    r = load("stopped-trial.json")
    del r["stop_reasons_by"]
    assert errors(rehash(r))
    r = load("stopped-trial.json")
    r["stop_reasons"] = []
    assert errors(rehash(r))
    for by in ("source", "curated", "model:opentargets/stop_reasons_classificator_multi_label@abc123", "rules:deepfind-ctgov@0.7"):
        r = load("stopped-trial.json")
        r["stop_reasons_by"] = by
        assert errors(rehash(r)) == [], by
    r["stop_reasons_by"] = "a guess"
    assert errors(rehash(r))


def test_stop_reasons_only_on_stopped_studies():
    r = load("software-dead-end.json")
    r["stop_reasons"] = ["Negative"]
    assert errors(rehash(r))
    r = load("software-dead-end.json")
    r["stop_reasons_by"] = "curated"
    assert errors(rehash(r))


def test_studies_that_stopped_for_success_are_refused():
    for reason in ("Success", "Endpoint Met"):
        r = load("stopped-trial.json")
        r["stop_reasons"] = [reason]
        assert errors(rehash(r))


def test_business_stop_cannot_count_against_the_claim():
    r = load("stopped-trial.json")
    r["stop_reasons"] = ["Business or Administrative"]
    assert any("counts_against_claim" in e for e in errors(rehash(copy.deepcopy(r))))
    r["counts_against_claim"] = "no"
    assert errors(rehash(r)) == []


def test_several_stop_reasons_combine():
    cases = [
        (["Insufficient Enrolment", "Negative"], "yes"),
        (["Business or Administrative", "Safety and Side Effects"], "yes"),
        (["Insufficient Enrolment", "Interim Analysis"], "unclear"),
        (["Business or Administrative", "Logistics or Resources"], "no"),
        (["Insufficient Enrolment", "Invalid Reason"], "no"),        # an empty reason beside a real one adds nothing
        (["No Context", "Negative"], "yes"),
        (["Invalid Reason", "No Context"], "unclear"),             # on their own they leave it unclear
        (["Invalid Reason"], "unclear"),
        (["Another Study"], "unclear"),                            # Day 7: it may rest on another study's result
        (["Another Study", "Business or Administrative"], "unclear"),
        (["Another Study", "Negative"], "yes"),
    ]
    for reasons, counts in cases:
        assert nrr.counts_from_stop_reasons(reasons) == counts
        r = load("stopped-trial.json")
        r["stop_reasons"] = reasons
        r["counts_against_claim"] = counts
        assert errors(rehash(r)) == [], reasons


def test_failure_degree_uses_wangs_vocabulary():
    for degree in ("contradicted", "partial", "inconclusive", "unstable", "artifact_driven", "overclaimed"):
        r = load("software-dead-end.json")
        r["failure_degree"] = degree
        r["failure_degree_by"] = "source"
        assert errors(rehash(r)) == [], degree
    r = load("software-dead-end.json")
    r["failure_degree"] = "mostly failed"
    r["failure_degree_by"] = "source"
    assert errors(rehash(r))


def test_failure_degree_must_say_who_judged_it():
    r = load("software-dead-end.json")
    r["failure_degree"] = "contradicted"
    assert errors(rehash(copy.deepcopy(r)))          # no failure_degree_by
    for by in ("source", "depositor", "curated", "model:example-model@1"):
        r["failure_degree_by"] = by
        assert errors(rehash(copy.deepcopy(r))) == [], by
    r = load("software-dead-end.json")
    r["failure_degree_by"] = "source"                # a judge with nothing judged
    assert errors(rehash(r))


def test_advice_must_say_who_gave_it():
    r = load("software-dead-end.json")
    r["origin"] = "agent_log"
    r["depositor"] = {"kind": "agent", "id": "agent:example", "name": "Example agent"}
    r["advice"] = {"recommended_action": "change_method",
                   "recommended_alternative": "Use processes instead of threads for CPU-bound work.",
                   "risk": "high_risk_false_progress", "by": "depositor"}
    assert errors(rehash(copy.deepcopy(r))) == []
    del r["advice"]["by"]
    assert errors(rehash(copy.deepcopy(r)))
    for bad in ("DeepFind thinks so", "curated", "model:example-model@1"):  # DeepFind's synthesis never sits in a record
        r["advice"]["by"] = bad
        assert errors(rehash(copy.deepcopy(r))), bad
    r["advice"] = {"risk": "low_risk_omission", "by": "depositor"}  # advice with nothing to do
    assert errors(rehash(r))


def test_source_advice_must_say_where_and_imports_take_only_source_advice():
    r = load("software-dead-end.json")  # origin import
    r["advice"] = {"recommended_action": "change_method", "by": "source"}
    assert errors(rehash(copy.deepcopy(r)))          # no evidence_location
    r["advice"]["evidence_location"] = "Null Registry record, field failure.evidence"
    assert errors(rehash(copy.deepcopy(r))) == []
    r["advice"]["by"] = "depositor"                  # an import has no depositor advice
    assert errors(rehash(r))


def test_draft_ids_are_reserved():
    assert nrr.is_draft_id(nrr.id_make(9_000_000_001))
    assert not nrr.is_draft_id(nrr.id_make(1))
    assert not nrr.is_draft_id("DF900000000100")  # fails the check digits


def test_tampered_record_fails_the_hash():
    r = load("stopped-trial.json")
    r["tested_on"]["sample_size"] = 19580
    assert any("content_hash" in e for e in errors(r))


def test_hash_ignores_id_version_and_dates():
    r = load("stopped-trial.json")
    before = nrr.content_hash(r)
    r["id"] = nrr.id_make(77)
    r["url"] = nrr.URL_PREFIX + r["id"]
    r["version"] = 2
    r["dates"]["updated"] = "2027-01-01"
    assert nrr.content_hash(r) == before
    assert errors(r) == []


def test_record_licence_is_required_and_fixed():
    r = load("stopped-trial.json")
    del r["record_licence"]
    assert errors(r)
    r = load("stopped-trial.json")
    r["record_licence"] = "CC0-1.0"
    assert errors(r)


def test_hash_ignores_record_licence():
    r = load("stopped-trial.json")
    before = nrr.content_hash(r)
    del r["record_licence"]
    assert nrr.content_hash(r) == before


def test_source_terms_that_forbid_cc_by_are_refused():
    for terms in ("CC BY-SA 4.0", "CC-BY-NC-4.0", "CC BY-ND 4.0", "ODbL 1.0", "Share-alike licence", "non-commercial use only"):
        r = load("software-dead-end.json")
        r["source"]["licence"] = terms
        assert any("source/licence" in e for e in errors(rehash(r))), terms
    for terms in ("CC0-1.0", "CC BY 4.0", "ClinicalTrials.gov terms and conditions", "Apache-2.0"):
        r = load("software-dead-end.json")
        r["source"]["licence"] = terms
        assert errors(rehash(r)) == [], terms


def test_unknown_field_and_bad_values_are_rejected():
    r = load("stopped-trial.json")
    r["verdict"] = "false"
    assert errors(rehash(r))
    r = load("stopped-trial.json")
    r["confidence_tier"] = "gold"
    assert errors(rehash(r))
    r = load("stopped-trial.json")
    r["summary"] = "x" * 301
    assert errors(rehash(r))


def test_mined_record_needs_extraction_details():
    r = load("stopped-trial.json")
    r["origin"] = "mined"
    assert errors(rehash(copy.deepcopy(r)))
    r["extraction"] = {"model": "example-model", "prompt_version": "1", "evidence_location": "Results, paragraph 2"}
    assert errors(rehash(r)) == []


def test_withdrawn_record_needs_a_reason():
    r = load("stopped-trial.json")
    r["status"] = "withdrawn"
    assert errors(r)
    r["withdrawal_reason"] = "Duplicate of another record."
    assert errors(r) == []


def test_two_sentence_summary_gets_a_warning():
    r = load("stopped-trial.json")
    r["summary"] = "The trial was stopped early. Nothing else is known about it at all."
    errs, warns = nrr.validate(rehash(r))
    assert errs == [] and any("one sentence" in w for w in warns)


def test_related_ids_are_checked():
    r = load("stopped-trial.json")
    r["related"] = [{"id": "DF000000000293", "relation": "same_claim"}]
    assert any("related" in e for e in errors(r))
    r["related"] = [{"id": "DF000000000292", "relation": "same_claim"}]
    assert errors(r) == []


def test_outside_evidence_is_never_counted_as_no():
    """Day 7 review: a trial stopped on another study's result has not tested the claim, but the stop
    bears on it; "no" would tell a reader it is irrelevant (16 trials in the 0.6 run, e.g. HPS2-THRIVE)."""
    r = load("stopped-trial.json")
    r["stop_reasons"] = ["Another Study"]
    r["stop_reasons_by"] = "rules:deepfind-ctgov@0.7"
    r["counts_against_claim"] = "no"
    assert any("counts_against_claim" in e for e in errors(rehash(copy.deepcopy(r))))
    r["counts_against_claim"] = "unclear"
    assert errors(rehash(r)) == []


def test_id_check_never_calls_an_unissuable_id_simply_valid():
    # DeepFind's second blind read, 5 Dec 2026: id-check said "valid" for a draft, a reserved example and number 0
    assert nrr.id_check_text("DF900002388193").endswith("a draft ID (DF9...), which is never issued or cited")
    assert "worked examples" in nrr.id_check_text("DF000000000195") and "never issued" in nrr.id_check_text("DF000000000195")
    assert "running number 0" in nrr.id_check_text("DF000000000098")
    assert "not proof it was issued" in nrr.id_check_text(nrr.id_make(3))
    assert nrr.id_check_text("DF000000003299").startswith("DF000000003299 NOT valid")


def test_running_number_0_is_refused_in_a_record():
    r = json.loads((ROOT / "examples" / "stopped-trial.json").read_text())
    r["id"], r["url"] = "DF000000000098", "https://deepfind.com/r/DF000000000098"
    assert any("running number 0" in e for e in nrr.validate(r)[0])


def test_id_check_reads_an_id_as_the_lookup_does():
    # third blind read, 5 Dec 2026: a lower-case real ID was called "invented"
    assert nrr.id_check_text("df000000000389") == "df000000000389 (read as DF000000000389) well formed; not proof it was issued: only the issuer's ledger says that"
    assert nrr.id_check_text("DF 0000 0000 0389").startswith("DF 0000 0000 0389 (read as DF000000000389) well formed")
    assert "not shaped like an ID" in nrr.id_check_text("DF00000000038")
    assert nrr.main(["id-check", "df000000000389"]) == 0 and nrr.main(["id-check", "DF000000000388"]) == 1


def test_id_check_exit_codes_say_whether_an_id_can_be_a_records():
    # DeepFind's lesson audit, 5 Dec 2026 (F06): id-check exited 0 for running number 0, a draft and a worked example's ID,
    # so a script trusting the exit code took them for citable IDs
    import subprocess
    import sys
    from pathlib import Path
    here = Path(nrr.__file__).resolve().parent

    def code(x):
        return subprocess.run([sys.executable, str(here / "nrr.py"), "id-check", x], capture_output=True).returncode
    assert code(nrr.id_make(3)) == 0 and code("df 0000 0000 0389") == 0
    assert code("DF000000003299") == 1 and code("DF12") == 1
    assert code("DF000000000098") == 3 and code("DF900002388193") == 3
    assert code("DF000000000195") == 3 and code("DF000000000292") == 3


def test_id_check_reads_a_pasted_id_as_the_lookup_does():
    # DeepFind's sixth blind read, 5 Dec 2026: these all reached the record at DeepFind's lookup and failed id-check (exit
    # 1), so a script checking IDs with id-check threw away citable ones
    for pasted in ("DF000000000389.", '"DF000000000389"', "(DF000000000389)", "`DF000000000389`", "“DF000000000389”",
                   "DF000000000389,", "**DF000000000389**", "ＤＦ０００００００００３８９",
                   "DF000000​000389", "DF–000000000389", "DF٠٠٠٠٠٠٠٠٠٣٨٩"):
        assert nrr.id_read(pasted) == "DF000000000389", pasted
        assert nrr.id_check_code(pasted) == 0, pasted
        assert "(read as DF000000000389) well formed" in nrr.id_check_text(pasted), pasted
    assert nrr.id_check_code('"DF000000000195".') == 3            # a worked example's ID, however it is pasted


def test_id_check_reads_every_pasted_form_on_the_shared_list_as_the_lookup_does():
    # seventh blind read (A-91): 0.1.2 claimed the lookup's reading, yet "#ID", "DeepFind record ID", "ID.json", "ID/v1" and
    # the record's address failed here; one list now holds both sides (the site's check runs its lookup on it)
    import json
    from pathlib import Path
    forms = json.loads((Path(nrr.__file__).resolve().parent / "tests" / "pasted-ids.json").read_text(encoding="utf-8"))["forms"]
    assert len(forms) > 30
    # every character of the tables is on the list, so dropping one fails here and at the lookup (A-92: dropping the
    # superscript one or the soft hyphen passed every test)
    pasted = "".join(f["pasted"] for f in forms)
    for table in (nrr.SUPERSCRIPTS, nrr._INVISIBLE, nrr._DASHES):
        assert all(chr(c) in pasted for c in table)
    for f in forms:
        if f["id"]:
            assert nrr.id_read(f["pasted"]) == f["id"] and nrr.id_check_code(f["pasted"]) == 0, f
        else:
            assert nrr.id_check_code(f["pasted"]) == 1, f
    assert "more than one ID" in nrr.id_check_text("DF000000000389 and DF000000000486")


def test_the_draft_range_starts_exactly_at_draft_from():
    # A-91: moving the draft range by one passed every test
    assert nrr.id_check_code(nrr.id_make(nrr.DRAFT_FROM - 1)) == 0
    assert nrr.id_check_code(nrr.id_make(nrr.DRAFT_FROM)) == 3


def test_the_stop_reason_table_in_the_spec_is_the_one_the_validator_uses():
    # A-91: "Ethical Reason" moved to "no" in the code while the spec says unclear passed every test
    import re
    from pathlib import Path
    spec = (Path(nrr.__file__).resolve().parent / "SPEC.md").read_text(encoding="utf-8")
    table = {}
    for answer, cell in re.findall(r"^\| `(yes|no|unclear)` \| ([^|]+) \|$", spec, re.M):
        for name in cell.split(";"):
            table[name.strip()] = answer
    code = {k: v for k, v in nrr.STOP_REASON_GROUP.items() if v in ("yes", "no", "unclear")}
    assert table == code


def test_a_stop_resting_on_outside_evidence_is_unclear_only_when_the_rules_replace_every_category():
    # A-91's first finding: the records' version 2 must pass the validator. Format 0.1.3: DeepFind's named rules read the
    # stop as Another Study, replacing the classifier's categories, never added beside them.
    import copy
    import json
    from pathlib import Path
    r = json.loads((Path(nrr.__file__).resolve().parent / "examples" / "stopped-trial.json").read_text(encoding="utf-8"))
    r = copy.deepcopy(r)
    r.update(stop_reasons=["Another Study"], stop_reasons_by="rules:deepfind-ctgov@0.13", counts_against_claim="unclear")
    r["content_hash"] = nrr.content_hash(r)
    assert nrr.validate(r)[0] == []
    r["stop_reasons"] = ["Another Study", "Negative"]
    r["content_hash"] = nrr.content_hash(r)
    assert any("counts_against_claim" in e for e in nrr.validate(r)[0])


def test_named_rules_name_their_version_and_replace_every_category():
    # DeepFind's eighth blind read: "rules:" with no version, and Another Study beside Safety by named rules, both validated
    import copy
    import json
    from pathlib import Path
    r = json.loads((Path(nrr.__file__).resolve().parent / "examples" / "stopped-trial.json").read_text(encoding="utf-8"))
    for by, reasons, counts, bad in (("rules:deepfind-ctgov", ["Another Study"], "unclear", "names no version"),
                                     ("rules:deepfind-ctgov@0.13", ["Another Study", "Safety and Side Effects"], "yes",
                                      "replaces every category")):
        x = copy.deepcopy(r)
        x.update(stop_reasons=reasons, stop_reasons_by=by, counts_against_claim=counts)
        x["content_hash"] = nrr.content_hash(x)
        assert any(bad in e for e in nrr.validate(x)[0]), (by, reasons)
