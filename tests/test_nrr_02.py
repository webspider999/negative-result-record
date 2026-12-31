"""Format 0.2 (draft). Everyone in these tests is invented; the ORCID iD 0000-0002-1825-0097 is ORCID's own fictitious person,
and the other iDs and the ROR ID are made up so that only their check digits are right."""
import copy, json, subprocess, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import nrr
ID, DRAFT = nrr.id_make(5000), nrr.id_make(9_000_000_123)
UNI = {"kind": "email_domain", "by": "Test University", "domain": "test.edu", "ror": "https://ror.org/0test0050", "ror_type": "education"}
LINE = 'Tested whether adding 2% graphene oxide to PLA filament makes printed parts at least 20% stronger, on 30 printed bars. '
def seal(r): r["content_hash"] = nrr.content_hash(r); return r
def deposit(**over):
    r = {"format_version": "0.2", "id": ID, "url": nrr.URL_PREFIX + ID, "version": 1, "status": "active", "record_licence": nrr.DEPOSIT_LICENCE,
         "summary": "Adding 2% graphene oxide to PLA filament did not make 30 printed bars 20% stronger: they were 3.1% stronger (one deposit, not yet checked by anyone else).",
         "public_line": LINE + "It did not.", "public_line_approved_on": "2026-12-30",
         "claim": "Adding 2% graphene oxide to PLA filament makes printed parts at least 20% stronger in tension.",
         "tested_on": {"description": "Printed tensile bars", "sample_size": 30, "sample_unit": "bars"},
         "method": {"description": "Fifteen bars of each kind pulled at 5 mm a minute on the same machine."},
         "outcome": {"description": "Mean strength rose 3.1% (95% interval -1.4% to 7.6%), under the 20% set before."},
         "failure_type": "null_result", "failure_layer": "hypothesis", "failure_layer_by": "depositor", "reproducibility": {"description": "one batch, seen once", "runs": 1},
         "counts_against_claim": "yes", "transferability": {"scope": "setup_bound"}, "advice": {"notes": "Check bars under a microscope first.", "by": "depositor"},
         "confidence_tier": "deposited", "field": "Materials Science", "subfield": "Polymers and Plastics", "origin": "deposit", "written_by": "depositor",
         "depositor": {"kind": "person", "id": "0000-0002-1825-0097", "name": "Test Person", "verified_by": "orcid", "verified_on": "2026-12-30", "trust": [dict(UNI)]},
         "performed_by": "humans", "consents": {"ai_training": True, "show_as_example": False, "set_on": "2026-12-30"}, "dates": {"added": "2026-12-30", "result": "2025"}}
    r.update(over); return seal({k: v for k, v in r.items() if v is not None})
def own():
    """a run by DeepFind's AI, deposited by DeepFind"""
    return deposit(consents=None, performed_by="ai_agent", performed_with=["test-model"], written_by="model:test-model",
                   depositor={"kind": "organisation", "id": "deepfind", "name": "DeepFind", "verified_by": "issuer"}, failure_layer_by="model:test-model", advice=None)
def gone(): return {"format_version": "0.2", "id": ID, "url": nrr.URL_PREFIX + ID, "version": 2, "status": "withdrawn", "removed": True, "withdrawal_kind": "depositor_request",
                    "withdrawn_by": "depositor", "withdrawal_reason": nrr.REMOVED_REASON["depositor_request"], "dates": {"added": "2026-12-30", "withdrawn": "2027-01-05"}}
def errors(r): return nrr.validate(r)[0]

def test_the_schema_is_01_plus_the_named_changes():
    assert subprocess.run([sys.executable, str(ROOT / "tools/make_schema_02.py"), "--check"]).returncode == 0
def test_good_records_pass():
    assert errors(deposit()) == [] and errors(own()) == [] and errors(gone()) == []

def test_a_draft_needs_no_confirmation_and_carries_no_licence():
    d = deposit(id=DRAFT, url=nrr.URL_PREFIX + DRAFT, status="draft", record_licence=None, consents=None, depositor={"kind": "person", "id": "0000-0002-1825-0097", "name": "Test Person", "verified_by": "orcid", "trust": []})
    assert errors(d) == [] and nrr.public_view(d) == {}
    assert errors(dict(d, record_licence="CC-BY-4.0")) and errors(seal(dict(d, status="active", record_licence="CC-BY-4.0")))
    assert any("DF9" in e for e in errors(deposit(status="draft", record_licence=None)))

def dep(**k): return {a: b for a, b in dict(deposit()["depositor"], **k).items() if b is not None}
PROF = {"name": "Famous Professor", "orcid": "0000-0000-0000-0001", "trust": [dict(UNI, by="Grand University")]}
IMPORT = {"origin": "import", "source": {"name": "S", "url": "https://example.org/1", "licence": "CC0-1.0", "retrieved": "2026-12-30", "changes": "none"}, "record_licence": "CC-BY-4.0", "consents": None, "public_line": None, "public_line_approved_on": None, "advice": None}
@pytest.mark.parametrize("over, says", [
    ({"depositor": dep(trust=[])}, "waits as a draft"), ({"depositor": dep(trust=[dict(UNI, kind="work")])}, "waits as a draft"), ({"depositor": dep(trust=[{"kind": "email_domain", "by": "test.edu"}])}, "waits as a draft"),
    ({"depositor": dep(trust=[dict(UNI, ror="https://ror.org/0abcdef00")])}, "not a ROR ID"), ({"depositor": dep(trust=[dict(UNI, by=" ")])}, "organisation's name"),
    ({"depositor": dep(id="0000-0002-1825-0098")}, "check digit"), ({"depositor": dep(id="https://orcid.org/0000-0002-1825-0097")}, "bare form"), ({"depositor": dep(verified_by="agent_key")}, "needs 'orcid'"), ({"depositor": dep(verified_by=None)}, "needs 'orcid'"),
    ({"depositor": dep(name=None)}, "without digits"), ({"depositor": dep(name="Test Person a@test.edu")}, "without digits"), ({"depositor": dep(responsible=PROF)}, "only for an agent"),
    ({"depositor": {"kind": "organisation", "id": "eve", "name": "Eve", "verified_by": "issuer"}, "consents": None}, "only DeepFind"), ({"depositor": {"kind": "organisation", "id": "deepfind", "name": "DeepFind", "verified_by": "issuer", "trust": [UNI]}, "consents": None}, "only DeepFind"),
    ({"depositor": {"kind": "agent", "id": "k", "name": "A", "verified_by": "agent_key"}, "origin": "agent_log"}, "responsible"), ({"origin": "agent_log"}, "from an agent"), ({"depositor": {"kind": "import", "id": "x", "name": "x"}}, "comes from a person"),
    ({**IMPORT, "depositor": {"kind": "person", "id": "x", "name": "Eve"}}, "filed as an import"), ({"record_licence": "CC-BY-4.0"}, "issuer's own included"), ({"consents": None}, "two choices"), ({"public_line": None}, "public_line"), ({"public_line_approved_on": None}, "approved_on"),
    ({"written_by": None}, "written_by"), ({"written_by": "source"}, "no other source"), ({"performed_by": "ai_agent"}, "name the AI model"), ({"performed_by": "mixed"}, "name the AI model"), ({"performed_with": ["m"]}, "only for work an AI did"), ({"failure_layer_by": None}, "failure_layer_by"),
    ({"version": 2}, "version_note"), ({"version": 2, "version_note": {"by": {"kind": "depositor", "name": "x"}, "why": "x", "changed": ["nonsense"], "material": True}}, "not a field"),
    ({"confidence_tier": "co_signed"}, "co-signer always"), ({"confidence_tier": "published"}, "'deposited' or"), ({"field": "Materials Science: strength rose only 3.1%"}, "one of Biology"), ({"stop_reasons": ["Business or Administrative"], "stop_reasons_by": "depositor", "counts_against_claim": "no"}, "stopped_early"),
    ({"confirmations": [{"name": "Test Person", "orcid": "0000-0002-1825-0097", "matched_by": "orcid_work", "result": "confirmed", "date": "2026-12-30"}]}, "only on an imported"),
    ({"status": "withdrawn", "withdrawal_reason": "x", "withdrawal_kind": "depositor_request", "withdrawn_by": "depositor", "dates": {"added": "2026-12-30", "withdrawn": "2027-01-01"}}, "keeps only its ID"),
    ({"id": ID + "\n", "url": nrr.URL_PREFIX + ID + "\n"}, "not an ID")])
def test_a_deposit_that_breaks_a_rule_is_refused(over, says):
    r = deposit(**over); found = errors(r); assert any(says in e for e in found), found
    assert nrr.public_view(r) == {}

@pytest.mark.parametrize("counts, line, good", [("yes", LINE + "It did not.", 1), ("yes", "Tested whether drug X can be used safely in adults over 60. It could not.", 1), ("unclear", LINE + "It was not settled.", 1),
    ("yes", "Tested whether X stops memory getting worse in 1,958 patients. It did not.", 1), ("yes", "Tested whether fine-tuning GPT-4 improves triage notes. It did not.", 1), ("yes", "Tested whether caching on Python 3.12 is faster. It did not.", 1),
    ("unclear", LINE + "It did not.", 0), ("yes", LINE + "It was not settled.", 0), ("yes", "It worked very well.", 0), ("yes", "Tested whether X works: it worked, nothing failed.", 0), 
    ("yes", LINE + "It did not.\n", 0), ("yes", "Tested whether . It did not.", 0), ("yes", "X is bad. It did not.", 0)])
def test_the_public_line(counts, line, good): assert (errors(deposit(counts_against_claim=counts, public_line=line, claim="Fine-tuning GPT-4 on Python 3.12 in 1958 patients over 60 adds 20% with 2%.")) == []) == bool(good)
@pytest.mark.parametrize("what", ["deleting lacZ slows growth of E. coli in minimal medium", "St. John's wort helps vs. placebo", "approx. 5 mg helps, as in Smith et al. earlier"])
def test_an_honest_line_with_a_short_form_passes(what): assert errors(deposit(public_line=f"Tested whether {what}. It did not.")) == []
def test_a_second_sentence_is_pointed_out():
    for s in ("X works.It worked in all bars", "X works. It worked in all bars"): assert any("more than one sentence" in w for w in nrr.validate(deposit(public_line=f"Tested whether {s}. It did not."))[1])
@pytest.mark.parametrize("name", ["x://a", "a" * 201, "A\rB", "A\u2028B", "A\u202eB", "Prof \uff13", "<b>A</b>", " ", "A\n"])
def test_names_shown_to_anyone(name):
    assert errors(deposit(depositor=dep(name=name)))
    if "Prof" not in name: assert errors(deposit(depositor=dep(trust=[dict(UNI, by=name)])))
def test_an_agents_name_does_not_excuse_the_persons():
    r = deposit(origin="agent_log", performed_by="ai_agent", performed_with=["m"], written_by="model:m", depositor={"kind": "agent", "id": "key", "name": "Prof 3.1", "verified_by": "agent_key", "responsible": dict(PROF, name="Prof 3.1")}); assert any("without digits" in e for e in errors(r))
    r["depositor"]["responsible"]["name"] = "Prof"; assert errors(seal(r)) == []
@pytest.mark.parametrize("over, says", [({"public_line_approved_on": "2026-12-30\n"}, "not a date"), ({"dates": {"added": "2026-99-99"}}, "not a date"), ({"dates": {"added": "2026-02-30"}}, "not a date"), ({"written_by": "depositor\n"}, "line break"),
    ({"depositor": dep(name="DeepFind")}, "carry its name"), ({"failure_layer_by": "source"}, "no other source"), ({"advice": {"notes": "x", "by": "source", "evidence_location": "p. 3"}}, "no other source"), ({"public_line": "Planned to test whether X works. It did not."}, "only planned")])
def test_forms(over, says): assert any(says in e for e in errors(deposit(**over))), errors(deposit(**over))
def test_a_wrong_hash_with_a_line_break_is_refused(): assert errors(dict(deposit(), content_hash="sha256:" + "0" * 64 + "\n"))
def test_what_belongs_only_to_deposits():
    who = {"kind": "import", "id": "x", "name": "S"}; base = dict(IMPORT, depositor=who, confidence_tier="published", written_by=None)
    assert errors(deposit(**base)) == []
    for over in ({"consents": deposit()["consents"]}, {"depositor": dict(who, trust=[UNI])}, {"depositor": dict(who, verified_by="orcid")}): assert any("only on a deposit" in e for e in errors(deposit(**{**base, **over})))
    assert any("has none" in e for e in errors(seal(dict(own(), consents=deposit()["consents"]))))
    assert errors(dict(gone(), related=[{"id": nrr.id_make(77), "relation": "same_claim"}]))
def test_an_unfinished_line_does_not_stop_a_draft():
    e, w = nrr.validate(deposit(id=DRAFT, url=nrr.URL_PREFIX + DRAFT, status="draft", record_licence=None, consents=None, public_line="Tested whether")); assert e == [] and any("public_line" in x for x in w)
def test_a_part_of_a_number_is_not_the_number(): assert any(" 3 " in w for w in nrr.validate(deposit(public_line="Tested whether X makes bars 3 times stronger. It did not."))[1])
def test_a_number_that_may_be_a_result_is_pointed_out(): assert any("3.1" in w for w in nrr.validate(deposit(public_line="Tested whether X makes bars 3.1% stronger. It did not."))[1]) and nrr.validate(deposit())[1] == []

def test_co_signing():
    c = {"name": "Second Person", "orcid": "0000-0000-0000-0001", "trust": [dict(UNI)], "knows_work": "team", "date": "2027-01-02"}
    ok = deposit(co_signers=[c], confidence_tier="co_signed"); assert errors(ok) == []
    assert any("own deposit" in e for e in errors(deposit(co_signers=[dict(c, orcid="0000-0002-1825-0097")], confidence_tier="co_signed")))
    assert any("co-signer needs" in e for e in errors(deposit(co_signers=[dict(c, trust=[])], confidence_tier="co_signed"))) and any("twice" in e for e in errors(deposit(co_signers=[c, c], confidence_tier="co_signed")))

def test_the_public_view_gives_nothing_else_away():
    d = deposit(outcome={"description": "SECRET-OUTCOME"}, method={"description": "SECRET-METHOD"}, claim="SECRET-CLAIM text", summary="SECRET-SUMMARY that is long enough", tested_on={"description": "SECRET-SAMPLE"},
                advice={"notes": "SECRET-ADVICE", "by": "depositor"}, tags=["SECRET-TAG"], entities=[{"type": "drug", "name": "SECRET-DRUG"}], links={"code": "https://example.org/SECRET"}, reproducibility={"description": "SECRET-REPRO"}, subfield="SECRET-SUB")
    v = nrr.public_view(d); t = json.dumps(v); assert "SECRET" not in t and d["content_hash"] not in t and "0000-0002-1825-0097" not in t and "consents" not in t
    assert set(v) == set(nrr._PUBLIC) | {"depositor", "dates"} and v["depositor"] == {"name": "Test Person", "institutions": ["Test University"]} and nrr.public_view(gone()) == gone()
def test_an_agents_deposit_shows_the_person_who_answers_for_it():
    r = deposit(origin="agent_log", performed_by="ai_agent", performed_with=["m"], written_by="model:m", depositor={"kind": "agent", "id": "key", "name": "Agent 7", "verified_by": "agent_key", "responsible": PROF})
    assert errors(r) == [] and nrr.public_view(r)["depositor"] == {"name": "Famous Professor", "institutions": ["Grand University"]}
def test_whatever_is_wrong_shows_nothing():
    d = deposit(); assert all(nrr.public_view(x) == {} for x in [dict(d, removed=True), dict(d, removed="false"), dict(d, status="Draft"), dict(d, record_licence="x"), dict(d, dates=None), dict(d, depositor=5), dict(d, public_line={"a": 1}), dict(d, origin="import"), dict(d, format_version="0.1"), {}, None, [], 5])
    for bad in ({"depositor": {"kind": []}}, {"co_signers": [{"orcid": [1]}]}, {"confirmations": 1.5}, {"stop_reasons": [[1]]}, {"related": 1.5}): assert nrr.validate(dict(d, **bad))[0]
    assert errors(dict(gone(), withdrawal_reason="Test Person asked; strength rose only 3.1%")) and errors(dict(gone(), dates=dict(gone()["dates"], result="2025"))) and errors(dict(gone(), withdrawal_kind="duplicate", withdrawal_reason=nrr.REMOVED_REASON["duplicate"], related=[{"id": nrr.id_make(77), "relation": "superseded_by"}])) == []
def test_an_import_is_shown_whole(): r = deposit(**IMPORT, depositor={"kind": "import", "id": "x", "name": "S"}, confidence_tier="published", written_by=None); assert errors(r) == [] and nrr.public_view(r) == r
def test_a_01_record_put_on_file_as_a_deposit_is_not_shown():
    old = json.loads((ROOT / "examples/software-dead-end.json").read_text(encoding="utf-8")); assert nrr.public_view(old) == old; old.update(origin="deposit", depositor={"kind": "person", "id": "nobody", "name": "Eve"}); old["content_hash"] = nrr.content_hash(old); assert nrr.validate(old)[0] == [] and nrr.public_view(old) == {}

@pytest.mark.parametrize("extra", ["summary", "claim", "public_line", "depositor", "content_hash", "record_licence"])
def test_a_removed_record_keeps_nothing(extra): assert errors(dict(gone(), **{extra: deposit()[extra]}))

def test_choices_and_withdrawal_do_not_change_the_hash():
    a = deposit(); b = dict(a, consents={"ai_training": False, "show_as_example": True, "set_on": "2027-01-01"}); assert nrr.content_hash(a) == nrr.content_hash(b) and errors(b) == []
    assert nrr.content_hash(dict(a, public_line="x")) != a["content_hash"]

def test_a_trial_that_never_enrolled_can_be_abandoned_with_its_reason():
    r = deposit(failure_type="abandoned", stop_reasons=["Business or Administrative"], stop_reasons_by="depositor", counts_against_claim="no", public_line="Planned to test whether a new filament is stronger on 30 bars. It ended early for other reasons."); assert errors(r) == []
def test_01_refuses_every_new_field():
    old = json.loads((ROOT / "examples/software-dead-end.json").read_text(encoding="utf-8")); assert nrr.validate(old)[0] == []
    for k in ("public_line", "consents", "written_by", "failure_layer", "removed"): assert nrr.validate(dict(old, **{k: "x"}))[0]
def test_deepfinds_own_deposit_is_behind_sign_in():
    v = nrr.public_view(own()); assert v["performed_by"] == "ai_agent" and v["depositor"] == {"name": "DeepFind", "institutions": []} and "outcome" not in v and "claim" not in v
    assert any("issuer's own included" in e for e in errors(seal(dict(own(), record_licence="CC-BY-4.0"))))
def test_a_01_records_hash_is_what_it_was():
    old = json.loads((ROOT / "examples/software-dead-end.json").read_text(encoding="utf-8")); assert nrr.content_hash(dict(old, consents="x")) != nrr.content_hash(old) and nrr.content_hash(old) == old["content_hash"]

def test_a_fault_in_a_dataset_has_its_own_type_in_02_only():
    line = "Tested whether each row of a public table of 174 rows holds one person's recordings. It did not."
    assert errors(deposit(failure_type="data_fault", counts_against_claim="yes", public_line=line)) == []
    assert errors(deposit(failure_type="data_fault", counts_against_claim="yes", public_line=line, stop_reasons=["Business or Administrative"], stop_reasons_by="depositor"))
    old = json.loads((ROOT / "examples/software-dead-end.json").read_text(encoding="utf-8")); assert nrr.validate(dict(old, failure_type="data_fault"))[0]
