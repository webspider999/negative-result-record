"""Writes the 0.2 schema from the frozen 0.1 one, so 0.2 is 0.1 plus the changes named here and nothing else."""
import copy, json, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "schema"; NAME = "negative-result-record-0.2.schema.json"
def text(desc, most=None, line=False):
    x = {"description": desc, "type": "string", "minLength": 1}
    if most: x["maxLength"] = most
    if line: x["pattern"] = "^[^\\n\\r]+$"
    return x
def obj(desc, required, props): return {"description": desc, "type": "object", "additionalProperties": False, "required": required, "properties": props}
def make():
    s = json.loads((D / "negative-result-record-0.1.schema.json").read_text(encoding="utf-8")); p = s["properties"]; d = s["$defs"]
    s["$id"] = "https://deepfind.com/schema/negative-result-record/0.2.json"
    s["description"] = "One claim, tested once, from one source, that did not work. Format version 0.2 (draft: not in use until released)."
    p["format_version"] = {"const": "0.2"}
    date = {"$ref": "#/$defs/date"}; d["orcid"] = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]$"}
    d["trust"] = {"description": "What an organisation or publisher, not the person, has confirmed on the person's ORCID record.", "type": "array", "items": obj("One confirmation.", ["kind", "by"], {
        "kind": {"enum": ["affiliation", "email_domain", "work"]}, "by": {"type": "string", "minLength": 1}, "domain": {"type": "string", "pattern": "^[a-z0-9.-]+\\.[a-z0-9-]+$"},
        "ror": {"type": "string", "pattern": "^https://ror\\.org/0[a-hj-km-np-tv-z0-9]{6}[0-9]{2}$"},
        "ror_type": {"enum": ["education", "healthcare", "nonprofit", "government", "company", "facility", "archive", "funder", "other"]}})}
    # status, licence, withdrawal
    p["status"] = {"description": "'draft' is a record that was never issued: its ID starts DF9 and it has no licence.", "enum": ["draft", "active", "withdrawn"]}
    p["record_licence"] = {"description": "CC-BY-4.0 for an open record. LicenseRef-DeepFind-Deposit-1.0 for a deposit that is read after signing in: only its public view may be shown to anyone else.", "enum": ["CC-BY-4.0", "LicenseRef-DeepFind-Deposit-1.0"]}
    p["withdrawal_kind"] = {"enum": ["duplicate", "misstated", "not_a_failed_attempt", "source_withdrawn", "depositor_request", "removed"]}
    p["withdrawn_by"] = {"enum": ["depositor", "deepfind", "source"]}
    p["removed"] = {"description": "The content is gone: only this record's ID, address, dates and the reason are left.", "const": True}
    p["dates"]["properties"]["withdrawn"] = date
    p["related"]["items"]["properties"]["relation"]["enum"].append("superseded_by")
    # the attempt
    kinds = p["failure_type"]["enum"]; kinds.insert(kinds.index("abandoned") + 1, "data_fault")
    p["public_line"] = text("What anyone may read of a deposit before signing in: what was tried, on what, and that it failed (or was not settled). No method, result numbers or advice.", 200, True)
    p["public_line_approved_on"] = {**date, "description": "The day the depositor read the public line and agreed to it. For an agent's deposit it is the responsible person, for the issuer's own a person at the issuer."}
    p["failure_layer"] = {"description": "Where the attempt failed, from Hanchun Wang's layers (arXiv:2606.21024). Requires failure_layer_by.", "enum": ["implementation", "communication", "method", "hypothesis", "measurement"]}
    p["failure_layer_by"] = copy.deepcopy(p["failure_degree_by"]); p["failure_layer_by"]["description"] = "Who judged the layer, as failure_degree_by."
    p["reproducibility"] = obj("How often this same result was seen within the attempt.", ["description"], {"description": {"type": "string", "minLength": 1}, "runs": {"type": ["integer", "null"], "minimum": 1}})
    p["stop_reasons_by"]["pattern"] = "^(source|depositor|curated|model:\\S+|rules:\\S+)$"
    p["stop_reasons_by"]["description"] = p["stop_reasons_by"]["description"].replace("'curated'", "'depositor' (the person who ran the study gives them), 'curated'", 1)
    p["advice"]["properties"]["notes"] = {"type": "string", "minLength": 1}; p["advice"]["anyOf"].append({"required": ["notes"]})
    p["subfield"] = {"type": ["string", "null"]}
    # people
    p["performed_with"] = {"description": "The AI models that did the work, by name.", "type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string", "minLength": 1}}
    p["written_by"] = {"description": "Who wrote the record's text: 'source', 'depositor', 'curated', 'model:' or 'rules:' plus a name.", "type": "string", "pattern": "^(source|depositor|curated|model:\\S+|rules:\\S+)$"}
    who = p["depositor"]["properties"]
    who["verified_by"] = {"description": "'orcid': signed in with ORCID. 'agent_key': sent with the agent's own key, which the issuer gave to the responsible person. 'issuer': the issuer deposited its own work.", "enum": ["orcid", "agent_key", "issuer"]}
    who["verified_on"] = date; who["trust"] = {"$ref": "#/$defs/trust"}
    who["responsible"] = obj("The person who answers for an agent's deposit.", ["name", "orcid", "trust"], {"name": {"type": "string", "minLength": 1}, "orcid": {"$ref": "#/$defs/orcid"}, "trust": {"$ref": "#/$defs/trust"}})
    p["consents"] = obj("The two choices of the depositor, or for an agent's deposit of the responsible person. They can change at any time, so they are not part of the content hash.", ["ai_training", "show_as_example", "set_on"], {"ai_training": {"type": "boolean"}, "show_as_example": {"type": "boolean"}, "set_on": date})
    p["co_signers"] = {"type": "array", "minItems": 1, "items": obj("A second researcher who puts their name to the record.", ["name", "orcid", "trust", "knows_work", "date"], {"name": {"type": "string", "minLength": 1}, "orcid": {"$ref": "#/$defs/orcid"}, "trust": {"$ref": "#/$defs/trust"}, "knows_work": {"enum": ["team", "saw_data"]}, "date": date})}
    p["confirmations"] = {"type": "array", "minItems": 1, "items": obj("Someone who did the work read this record of it. Never raises the tier.", ["name", "orcid", "matched_by", "result", "date"], {"name": {"type": "string", "minLength": 1}, "orcid": {"$ref": "#/$defs/orcid"}, "matched_by": {"enum": ["orcid_work", "source_address"]}, "role": {"type": "string", "minLength": 1}, "result": {"enum": ["confirmed", "corrected"]}, "date": date})}
    p["version_note"] = obj("Why this version differs from the one before.", ["by", "why", "changed", "material"], {"by": obj("Who made it.", ["kind", "name"], {"kind": {"enum": ["import", "deepfind", "researcher", "depositor"]}, "name": {"type": "string", "minLength": 1}}), "why": {"type": "string", "minLength": 1}, "changed": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string", "minLength": 1}}, "material": {"type": "boolean"}})
    # rules
    has = lambda f, v: {"properties": {f: ({"enum": v} if isinstance(v, list) else {"const": v})}, "required": [f]}
    req = [r for r in s.pop("required") if r not in ("record_licence", "source")]
    old = s.pop("allOf"); assert old[0]["if"]["properties"]["failure_type"]["const"] == "stopped_early"
    old[0] = {"if": has("failure_type", "stopped_early"), "then": {"required": ["stop_reasons", "stop_reasons_by"]}}
    layer = json.loads(json.dumps(next(r for r in old if r["if"].get("required") == ["failure_degree"])).replace("failure_degree", "failure_layer"))
    both = {"if": {"required": ["stop_reasons"]}, "then": {"required": ["stop_reasons_by"], "properties": {"failure_type": {"enum": ["stopped_early", "abandoned"]}}}, "else": {"not": {"required": ["stop_reasons_by"]}}}
    whole = {"required": req, "allOf": old + [layer, both,
        {"if": has("status", "draft"), "then": {"not": {"required": ["record_licence"]}}, "else": {"required": ["record_licence"]}},
        {"if": has("origin", ["import", "mined"]), "then": {"required": ["source"], "properties": {"record_licence": {"const": "CC-BY-4.0"}}}},
        {"if": has("record_licence", "LicenseRef-DeepFind-Deposit-1.0"), "then": {"required": ["public_line", "public_line_approved_on"]}},
        {"if": {"properties": {"version": {"minimum": 2}}, "required": ["version"]}, "then": {"required": ["version_note"]}, "else": {"not": {"required": ["version_note"]}}},
        {"if": has("status", "withdrawn"), "then": {"required": ["withdrawal_kind", "withdrawn_by"], "properties": {"dates": {"required": ["withdrawn"]}}}, "else": {"not": {"anyOf": [{"required": [f]} for f in ("withdrawal_reason", "withdrawal_kind", "withdrawn_by")]}}}]}
    left = ["format_version", "id", "url", "version", "status", "removed", "withdrawal_reason", "withdrawal_kind", "withdrawn_by", "dates"]; may = left + ["related"]
    s["if"] = {"required": ["removed"]}
    s["then"] = {"required": left, "propertyNames": {"enum": may}, "properties": {"status": {"const": "withdrawn"}, "dates": {"required": ["added", "withdrawn"], "propertyNames": {"enum": ["added", "withdrawn"]}}}}
    s["else"] = whole
    return json.dumps(s, indent=2, ensure_ascii=False) + "\n"
if __name__ == "__main__":
    f = D / NAME
    if sys.argv[1:] == ["--check"]: sys.exit(0 if f.read_text(encoding="utf-8") == make() else "the 0.2 schema is not what tools/make_schema_02.py writes")
    f.write_text(make(), encoding="utf-8"); print("wrote", f)
