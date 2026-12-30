#!/usr/bin/env python3
"""Negative Result Record 0.1 and 0.2 (0.2 is a draft): ID check, content hash and record validator.

Usage:
  python nrr.py validate FILE [FILE ...]   check records (exit 1 if any fails)
  python nrr.py id-check DF000000000389    check one ID: exit 0 well formed, 1 not, 3 well formed but never a record's
                                           (running number 0, a draft DF9..., a worked example's ID); never proof of issue
  python nrr.py id-make 1                  build the ID for a running number
  python nrr.py hash FILE                  print the content hash of a record
  python nrr.py public-view FILE           what anyone may be shown of a record (0.2: a deposit read after signing in)
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re
import sys
import unicodedata
from urllib.parse import unquote_plus
from pathlib import Path

import rfc8785
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).parent / "schema" / "negative-result-record-0.1.schema.json"
SCHEMA_PATH_02 = Path(__file__).parent / "schema" / "negative-result-record-0.2.schema.json"
DEPOSIT_LICENCE = "LicenseRef-DeepFind-Deposit-1.0"
ID_RE = re.compile(r"DF[0-9]{12}")
URL_PREFIX = "https://deepfind.com/r/"

# Fields that identify or track a record but are not part of what it says.
NOT_HASHED = ("id", "url", "version", "status", "withdrawal_reason", "record_licence", "dates", "related", "content_hash")
NOT_HASHED_02 = NOT_HASHED + ("withdrawal_kind", "withdrawn_by", "removed", "consents", "version_note")

# Source terms that do not allow a record to be published under CC BY 4.0:
# share-alike, non-commercial, no-derivatives, ODbL.
INCOMPATIBLE_SOURCE_TERMS = re.compile(
    r"\bSA\b|share-?alike|\bNC\b|non-?commercial|\bND\b|no-?deriv|\bODbL\b", re.I
)

# How a stop reason decides whether the record counts against the claim.
STOP_REASON_GROUP = {
    "Negative": "yes",
    "Safety and Side Effects": "yes",
    "Business or Administrative": "no",
    "Insufficient Enrolment": "no",
    "Logistics or Resources": "no",
    "Study Staff Moved": "no",
    "Covid 19": "no",
    "Regulatory": "no",
    "Study Design": "no",
    "Another Study": "unclear",  # holds both "moved to another study" and "another study's result"
    "Interim Analysis": "unclear",
    "Insufficient Data": "unclear",
    "Ethical Reason": "unclear",
    "No Context": "unclear",
    "Invalid Reason": "unclear",
}


# Categories that say nothing about why a study stopped. Beside a real reason they add nothing,
# so they are ignored there; on their own they leave the record unclear.
EMPTY_STOP_REASONS = {"Invalid Reason", "No Context"}


def counts_from_stop_reasons(reasons: list) -> str | None:
    """A study that stopped for several reasons counts against the claim if any reason does;
    otherwise it is unclear if any reason is unclear; otherwise it does not count.
    Invalid Reason and No Context are ignored when another reason is present."""
    if not reasons or any(r not in STOP_REASON_GROUP for r in reasons):
        return None
    real = [r for r in reasons if r not in EMPTY_STOP_REASONS]
    groups = {STOP_REASON_GROUP[r] for r in (real or reasons)}
    if "yes" in groups:
        return "yes"
    if "unclear" in groups:
        return "unclear"
    return "no"


# Running numbers from 9,000,000,000 up are reserved for drafts and tests and are never issued.
DRAFT_FROM = 9_000_000_000


def is_draft_id(df_id: str) -> bool:
    return id_valid(df_id) and int(df_id[2:12]) >= DRAFT_FROM


def id_make(number: int) -> str:
    """DF + 10-digit running number + 2 check digits (ISO 7064 MOD 97-10)."""
    if not 0 < number < 10**10:
        raise ValueError("running number must be between 1 and 9,999,999,999")
    return f"DF{number:010d}{98 - (number * 100) % 97:02d}"


def id_valid(df_id: str) -> bool:
    """The 12 digits leave remainder 1 when divided by 97, and the check digits are the ones ISO 7064 MOD 97-10 gives for
    the running number (always 02 to 98, as id_make writes them). 00, 01 and 99 also leave remainder 1 for some running
    numbers, but ISO 7064 never gives them: each would be a second spelling of a real ID (DF000000003299 beside
    DF000000003202), so they fail (found 4 Dec 2026, DeepFind's blind read of its site)."""
    if not (isinstance(df_id, str) and ID_RE.fullmatch(df_id)):
        return False
    return int(df_id[2:]) % 97 == 1 and int(df_id[12:]) == 98 - (int(df_id[2:12]) * 100) % 97


def content_hash(record: dict) -> str:
    """SHA-256 over the canonical JSON (RFC 8785) of the record body."""
    out = NOT_HASHED_02 if record.get("format_version") == "0.2" else NOT_HASHED
    body = {k: v for k, v in record.items() if k not in out}
    return "sha256:" + hashlib.sha256(rfc8785.dumps(body)).hexdigest()


def _schema(version: str = "0.1") -> Draft202012Validator:
    path = SCHEMA_PATH_02 if version == "0.2" else SCHEMA_PATH
    return Draft202012Validator(json.loads(path.read_text(encoding="utf-8")))


# ---------- 0.2 ----------

def orcid_valid(iD) -> bool:
    """The last character of an ORCID iD is its check digit (ISO 7064 MOD 11-2)."""
    if not (isinstance(iD, str) and re.fullmatch(r"([0-9]{4}-){3}[0-9]{3}[0-9X]", iD)):
        return False
    total = 0
    for ch in iD.replace("-", "")[:15]:
        total = (total + int(ch)) * 2
    return "0123456789X"[(12 - total % 11) % 11] == iD[-1]


def ror_valid(ror) -> bool:
    """A ROR ID's last two digits are a check on the seven characters before them (Crockford base 32, ISO 7064 MOD 97-10)."""
    m = re.fullmatch(r"https://ror\.org/(0[a-hj-km-np-tv-z0-9]{6})([0-9]{2})", ror) if isinstance(ror, str) else None
    if not m:
        return False
    n = 0
    for ch in m[1]:
        n = n * 32 + "0123456789abcdefghjkmnpqrstvwxyz".index(ch)
    return int(m[2]) == 98 - n * 100 % 97


def institution_confirmed(trust) -> list:
    """The organisations in the Research Organization Registry that confirmed the person. A paper alone is not enough."""
    return [t["by"] for t in trust or [] if t["kind"] in ("affiliation", "email_domain") and ror_valid(t.get("ror"))]


DEPOSITS = ("deposit", "agent_log")
FIELDS = ("Biology", "Chemistry", "Computer Science", "Economics", "Engineering", "Environmental Science", "Materials Science",
          "Mathematics", "Medicine", "Neuroscience", "Physics", "Psychology", "Other")
# A public line is "Tested whether <what, on what>." and one of these, which must agree with counts_against_claim. Code cannot
# judge the words in between, so a person reads and approves every line (public_line_approved_on).
STARTS = ("Tested whether ", "Planned to test whether ")
ENDINGS = {"yes": ("It did not.", "It could not."), "unclear": ("It was not settled.",), "no": ("It ended early for other reasons.",)}
# The only words a removed record gives as its reason.
REMOVED_REASON = {"depositor_request": "Withdrawn by the depositor.", "duplicate": "Withdrawn: the same attempt is in another record.",
                  "misstated": "Withdrawn: it did not say correctly what was done or found.", "not_a_failed_attempt": "Withdrawn: it was not a failed attempt.",
                  "source_withdrawn": "Withdrawn: its source was withdrawn.", "removed": "Removed for privacy or rights."}
_PUBLIC = ("format_version", "id", "url", "version", "status", "record_licence", "public_line", "field", "confidence_tier", "performed_by")
_REMOVED = ("format_version", "id", "url", "version", "status", "removed", "withdrawal_reason", "withdrawal_kind", "withdrawn_by", "dates", "related")


def public_view(record: dict) -> dict:
    """What anyone may be shown without signing in. An imported or mined record is shown whole. A deposit shows its public line
    and who, where and when. A removed record shows that it was removed. A draft, a record that does not pass the validator, and
    anything else show nothing. Every page, file, list, search answer and AI answer is made from this, never from the record."""
    try:
        if validate(record)[0] or record["status"] == "draft" or is_draft_id(record["id"]):
            return {}
        if record.get("removed"):
            return {k: record[k] for k in _REMOVED if k in record}
        if record["origin"] in ("import", "mined"):
            return record
        if record["format_version"] != "0.2" or record["status"] != "active" or record["record_licence"] != DEPOSIT_LICENCE:
            return {}
        who = record["depositor"]
        who = who["responsible"] if who["kind"] == "agent" else who
        return {**{k: record[k] for k in _PUBLIC}, "dates": {"added": record["dates"]["added"]},
                "depositor": {"name": who["name"], "institutions": list(dict.fromkeys(institution_confirmed(who.get("trust"))))}}
    except Exception:  # whatever cannot be read is not shown
        return {}


def _shown(text, person=False) -> bool:
    """Whether a name may be shown to anyone: one short line of visible characters, no address. A person's has no digits."""
    return (isinstance(text, str) and 0 < len(text.strip()) and len(text) <= 200 and all(c.isprintable() or c in "\u200c\u200d" for c in text)
            and not re.search(r"://|[@<>]", text) and not (person and any(c.isdigit() for c in text)))


def _form_02(x, key="", inside=""):
    """Dates that are not days, and line breaks after a value with a fixed form: a schema's pattern lets one through at the end."""
    if isinstance(x, dict):
        return [m for k, v in x.items() for m in _form_02(v, k, key)]
    if isinstance(x, list):
        return [m for v in x for m in _form_02(v, key, inside)]
    if not isinstance(x, str):
        return []
    if inside == "dates" or key in ("date", "set_on", "verified_on", "public_line_approved_on", "retrieved"):
        m = re.fullmatch(r"([0-9]{4})(?:-([0-9]{2})(?:-([0-9]{2}))?)?", x)
        try:
            datetime.date(int(m[1]), int(m[2] or 1), int(m[3] or 1))
        except (TypeError, ValueError):
            return [f"{key}: {x!r} is not a date"]
    elif (key.endswith("_by") or key in ("by", "content_hash", "domain", "ror", "orcid", "id")) and x != x.strip():
        return [f"{key}: a space or line break around the value"]
    return []


def _check_02(r: dict) -> tuple[list, list]:
    """What 0.2 asks beyond the schema. Called only on a record the schema accepts."""
    e, w = [], []
    rid, status, origin, who = r["id"], r["status"], r.get("origin"), r.get("depositor") or {}
    if not id_valid(rid):
        e.append("id: not an ID this format gives")
    if (status == "draft") != is_draft_id(rid):
        e.append("status: 'draft' and an ID starting DF9 always go together")
    e += _form_02(r)
    if r.get("removed"):
        if any(x.get("relation") != "superseded_by" for x in r.get("related") or []):
            e.append("related: a removed record names only the record that replaces it (superseded_by)")
        if r["withdrawal_reason"] != REMOVED_REASON[r["withdrawal_kind"]]:
            e.append(f"withdrawal_reason: a removed record gives only \"{REMOVED_REASON[r['withdrawal_kind']]}\"")
        return e, w
    kind, by, resp = who["kind"], who.get("verified_by"), who.get("responsible") or {}
    me = resp.get("orcid") if kind == "agent" else who.get("id")
    signers, readers = r.get("co_signers") or [], r.get("confirmations") or []
    people = [("depositor", who.get("id"))] if by == "orcid" else []
    people += [("depositor/responsible", resp["orcid"])] if resp else []
    people += [("co_signers", c["orcid"]) for c in signers] + [("confirmations", c["orcid"]) for c in readers]
    for where, iD in people:
        if not orcid_valid(iD):
            e.append(f"{where}: {iD!r} is not an ORCID iD in its bare form, 0000-0000-0000-0000, with a right check digit")
    for t in [t for p in (who, resp, *signers) for t in p.get("trust") or []]:
        if t.get("ror") and not ror_valid(t["ror"]):
            e.append(f"trust: {t['ror']!r} is not a ROR ID (its check digits do not match)")
        if not _shown(t["by"]):
            e.append("trust/by: the organisation's name, on one line, without an address")
    own = [who.get("name")] if origin in DEPOSITS and status != "draft" else []   # an agent's own name may have digits
    people = [p["name"] for p in ([resp] if resp else []) + signers + readers] + ([] if kind == "agent" else own)
    if not all(_shown(n, person=True) for n in people) or not all(map(_shown, own)):
        e.append("name: a person's name, on one line, without digits or an address")
    if kind == "person" and origin in DEPOSITS and (who.get("name") or "").strip().casefold() == "deepfind":
        e.append("name: only DeepFind's own deposits carry its name")
    if resp and kind != "agent":
        e.append("depositor/responsible: only for an agent's deposit")
    if (r["confidence_tier"] == "co_signed") != bool(signers):
        e.append("confidence_tier: 'co_signed' and a co-signer always go together")
    for c in signers:
        if c["orcid"] == me:
            e.append("co_signers: nobody can co-sign their own deposit")
        elif c["name"] in (who.get("name"), resp.get("name")):
            w.append("co_signers: a co-signer has the depositor's name; check they are two people")
        if not institution_confirmed(c["trust"]):
            e.append("co_signers: a co-signer needs an organisation with a ROR ID that has confirmed them")
    if len({c["orcid"] for c in signers}) < len(signers):
        e.append("co_signers: the same person twice")
    if readers and origin in DEPOSITS:
        e.append("confirmations: only on an imported or mined record; on a deposit, a second person co-signs")
    if r.get("performed_by") in ("ai_agent", "mixed") and origin in DEPOSITS and not r.get("performed_with"):
        e.append("performed_with: name the AI model that did the work")
    if r.get("performed_with") and r["performed_by"] not in ("ai_agent", "mixed"):
        e.append("performed_with: only for work an AI did, alone or with people")
    for k in (r.get("version_note") or {}).get("changed", []):
        if k.split("/")[0] not in _schema("0.2").schema["properties"]:
            e.append(f"version_note/changed: {k!r} is not a field")
    if origin not in DEPOSITS:
        if kind != "import":
            e.append("depositor/kind: an imported or mined record is filed as an import; a person's own work is a deposit")
        extra = [k for k in ("verified_by", "verified_on", "trust") if k in who] + [k for k in ("consents", "co_signers") if k in r]
        if extra:
            e.append(f"{', '.join(extra)}: only on a deposit")
        return e, w
    if kind not in (("agent",) if origin == "agent_log" else ("person", "organisation")):
        e.append("depositor/kind: 'deposit' comes from a person or the issuer, 'agent_log' from an agent")
    if "source" in r or r.get("written_by") == "source":
        e.append("source: a deposit has no other source")
    said = [k for k in ("stop_reasons_by", "failure_degree_by", "failure_layer_by") if r.get(k) == "source"] + (["advice/by"] if (r.get("advice") or {}).get("by") == "source" else [])
    said += ["extraction"] if "extraction" in r else []
    if said:
        e.append(f"{', '.join(said)}: a deposit has no other source")
    if r["confidence_tier"] not in ("deposited", "co_signed"):
        e.append("confidence_tier: a deposit is 'deposited' or 'co_signed'")
    line = r.get("public_line")
    if line is not None:
        end = next((x for x in ENDINGS[r["counts_against_claim"]] if line.endswith(". " + x)), None)
        start = next((x for x in STARTS if line.startswith(x)), None)
        middle = line[len(start or ""):-len(end) - 2] if end else line
        if not (start and end and middle.strip()):
            (w if status == "draft" else e).append(f"public_line: \"Tested whether <what, on what>.\" and then {' or '.join(repr(x) for x in ENDINGS[r['counts_against_claim']])}")
        elif start == "Planned to test whether " and r["counts_against_claim"] == "yes":
            (w if status == "draft" else e).append("public_line: work that was only planned did not count against the claim")
        elif re.search(r"[.!?;:]\s|[.!?][A-Z]", middle):
            w.append("public_line: it may hold more than one sentence before the ending: make sure it gives no result away")
        number = lambda s: re.findall(r"[0-9]+(?:[.,][0-9]+)*", s)
        asked = {n.replace(",", "") for n in number(f"{r['claim']} {r['tested_on'].get('sample_size')}")}
        extra = [n for n in number(middle) if n.replace(",", "") not in asked]
        if extra:
            w.append(f"public_line: {', '.join(extra)} is not in the claim or the sample size: make sure it is not a result")
    if status == "draft":
        return e, w
    if status == "withdrawn":
        e.append("removed: a withdrawn deposit keeps only its ID, address, dates and reason")
    if r["record_licence"] != DEPOSIT_LICENCE:
        e.append("record_licence: every deposit, the issuer's own included, is under the deposit licence and read after signing in")
    if r.get("field") not in FIELDS:
        e.append("field: one of " + ", ".join(FIELDS))
    want = {"person": "orcid", "agent": "agent_key", "organisation": "issuer"}.get(kind)
    if want and by != want:
        e.append(f"depositor/verified_by: a deposit by '{kind}' needs '{want}'")
    if kind == "person" and not institution_confirmed(who.get("trust")):
        e.append("depositor/trust: a person's deposit waits as a draft until an organisation with a ROR ID has confirmed them")
    if kind == "agent" and not institution_confirmed(resp.get("trust")):
        e.append("depositor/responsible: an agent's deposit needs a responsible person whom an organisation with a ROR ID has confirmed")
    if kind == "organisation":
        if {k: v for k, v in who.items() if k != "verified_on"} != {"kind": "organisation", "id": "deepfind", "name": "DeepFind", "verified_by": "issuer"}:
            e.append("depositor: only DeepFind files deposits as an organisation, as exactly that")
        if r["performed_by"] == "unknown":
            e.append("performed_by: the issuer knows who did its own work")
        if "consents" in r:
            e.append("consents: the issuer's own deposit has none")
    elif not r.get("consents"):
        e.append("consents: the depositor's two choices are needed under the deposit licence")
    if not r.get("written_by"):
        e.append("written_by: say who wrote the record's text")
    return e, w


EXAMPLE_IDS = ("DF000000000195", "DF000000000292")   # running numbers 1 and 2: the worked examples' IDs, never issued

# How a pasted ID is read: exactly as DeepFind's lookup reads it, both held to one list of pasted forms
# (`tests/pasted-ids.json`; the site's check runs its lookup on the same list). Sixth blind read: quotes, brackets, a full
# stop, fullwidth digits and a zero-width space failed here and reached the record there; seventh blind read (A-91): so
# did "#ID", "DeepFind record ID", "ID.json", "ID/v1" and the record's address, after 0.1.2 claimed the same reading.
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff\u200e\u200f"
                                    "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"))
_DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe63\uff0d"), "-")
# a footnote or exponent mark after an ID is not a 13th digit (A-91: NFKC made "DF000000000389\u00b2" a run of 13)
SUPERSCRIPTS = dict.fromkeys(map(ord, "\u00b2\u00b3\u00b9\u2070\u2071\u2074\u2075\u2076\u2077\u2078\u2079"
                                     "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089"), " ")
# inside an ID only a space or a dash may stand between two digits, never a line break or a tab
_SPACED_ID = re.compile(r"DF[ \-]?((?:[0-9][ \-]?){11}[0-9])")


# an address pasted whole carries its value percent-encoded, a space as "+" (A-92: "?id=DF+0000+0000+0389", the search
# box's own address, and "%44%46…" were read as nothing)
_ADDRESS_VALUE = re.compile(r"(?i)((?:https?://)?(?:www\.)?deepfind\.com/(?:lookup|r)\S*|[?&]id=\S*)")


def decode_addresses(raw: str) -> str:
    """Each deepfind.com address (or "?id=" value) in what was pasted, percent-decoded, "+" as a space."""
    return _ADDRESS_VALUE.sub(lambda m: unquote_plus(m.group(0)) if re.search(r"%[0-9A-Fa-f]{2}|\+", m.group(0))
                              else m.group(0), raw or "")


def ascii_form(raw: str) -> str:
    """What was pasted, as plain ASCII where it can be: deepfind.com addresses decoded, superscript and subscript digits as
    spaces, fullwidth letters and digits (NFKC), digits of any script as 0-9, invisible characters dropped, typographic
    dashes as "-"."""
    s = decode_addresses(raw or "")
    s = unicodedata.normalize("NFKC", s.translate(SUPERSCRIPTS)).translate(_INVISIBLE).translate(_DASHES)
    return "".join(str(unicodedata.decimal(ch)) if ch.isdecimal() else ch for ch in s)


def id_find(raw: str) -> list:
    """Every ID in what was pasted, in order, as DeepFind's lookup finds them: DF and 12 digits, a space or dash allowed
    between any two, never part of a longer run of digits (a 13th digit right after it, or after one more space or dash
    for an ID written spaced, makes a longer run)."""
    s = ascii_form(raw).upper()
    out, end = [], -1
    for m in _SPACED_ID.finditer(s):
        spaced = bool(re.search(r"[ \-]", m.group(0)[2:]))
        nxt = s[m.end():m.end() + 2]
        if nxt[:1].isdigit() or (spaced and re.match(r"[ \-][0-9]", nxt)):
            continue
        if m.start() > 0 and s[m.start() - 1].isdigit() and m.start() != end:
            continue
        out.append("DF" + re.sub(r"[ \-]", "", m.group(1)))
        end = m.end()
    return out


def id_read(raw: str) -> str:
    """The one ID in what was pasted, as DeepFind's lookup reads it (in a citation, a sentence, an address, Markdown, with
    an ending or a version after it); when there is none or more than one, what was pasted, plain, which no ID check
    passes."""
    found = list(dict.fromkeys(id_find(raw)))
    if len(found) == 1:
        return found[0]
    return re.sub(r"[\s\-]", "", ascii_form(raw)).upper() or "-"


def id_check_text(df_id: str) -> str:
    """What id-check says. Passing the check means only that the ID is well formed: whether it was issued is for the
    issuer's ledger (DeepFind: https://deepfind.com/lookup?id=<ID>.json). Found 5 Dec 2026 by DeepFind's second blind
    read: it said plain "valid" for a draft, a reserved example and running number 0, none of them a record."""
    raw = df_id
    df_id = id_read(raw)                    # as DeepFind's lookup reads it (third and sixth blind reads, 5 Dec)
    read = "" if df_id == raw else f" (read as {df_id})"
    if len(set(id_find(raw))) > 1:
        return f"{raw} NOT valid: it holds more than one ID; check one at a time"
    if not ID_RE.fullmatch(df_id):
        return f"{raw} NOT valid: not shaped like an ID, which is DF and 12 digits"
    if not id_valid(df_id):
        return f"{raw}{read} NOT valid: it fails the ID check (mistyped or invented)"
    n = int(df_id[2:12])
    if n == 0:
        note = "running number 0, which is never issued"
    elif n >= DRAFT_FROM:
        note = "a draft ID (DF9...), which is never issued or cited"
    elif df_id in EXAMPLE_IDS:
        note = "the ID of one of this repository's two worked examples, which is never issued"
    else:
        note = "not proof it was issued: only the issuer's ledger says that"
    return f"{raw}{read} well formed; {note}"


def id_check_code(df_id: str) -> int:
    """id-check's exit code: 0 well formed (whether it was issued is for the issuer's ledger), 1 not well formed, 3 well
    formed but never a record's ID: running number 0, a draft, a worked example's ID (DeepFind's lesson audit, 5 Dec 2026:
    a script trusting the exit code took all three for citable IDs)."""
    df_id = id_read(df_id)
    if not id_valid(df_id):
        return 1
    n = int(df_id[2:12])
    return 3 if n == 0 or n >= DRAFT_FROM or df_id in EXAMPLE_IDS else 0


def validate(record: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). A record is valid when errors is empty."""
    errors, warnings = [], []
    v02 = isinstance(record, dict) and record.get("format_version") == "0.2"
    for e in sorted(_schema("0.2" if v02 else "0.1").iter_errors(record), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in e.absolute_path) or "(record)"
        errors.append(f"{where}: {e.message}")
    if not isinstance(record, dict) or v02 and errors:   # 0.2: the rest reads only what the schema accepts
        return errors, warnings

    rid = record.get("id")
    if isinstance(rid, str) and ID_RE.fullmatch(rid) and not id_valid(rid):
        errors.append("id: check digits do not match (mistyped or invented ID)")
    if isinstance(rid, str) and ID_RE.fullmatch(rid) and int(rid[2:12]) == 0:
        errors.append("id: running number 0 is never issued")
    if isinstance(rid, str) and record.get("url") not in (None, URL_PREFIX + rid) and isinstance(record.get("url"), str):
        errors.append("url: must be " + URL_PREFIX + rid)

    src_terms = (record.get("source") or {}).get("licence") if isinstance(record.get("source"), dict) else None
    if isinstance(src_terms, str) and INCOMPATIBLE_SOURCE_TERMS.search(src_terms):
        errors.append(
            f"source/licence: '{src_terms}' does not allow publishing this record under CC BY 4.0 "
            "(share-alike, non-commercial or no-derivatives terms)"
        )

    reasons = record.get("stop_reasons")
    counts = record.get("counts_against_claim")
    expected = counts_from_stop_reasons(reasons) if isinstance(reasons, list) else None
    if expected and counts in ("yes", "no", "unclear") and expected != counts:
        errors.append(
            f"counts_against_claim: stop reasons {reasons} mean '{expected}', record says '{counts}'"
        )
    # what the spec says of named rules, enforced (DeepFind's eighth blind read: both passed)
    by = record.get("stop_reasons_by")
    if isinstance(by, str) and by.startswith(("model:", "rules:")) and not re.fullmatch(r"(model|rules):[^\s@]+@[^\s@]+", by):
        errors.append(f"stop_reasons_by: {by!r} names no version; the spec asks for '<model or rules>:<name>@<version>'")
    if isinstance(by, str) and by.startswith("rules:") and isinstance(reasons, list) and "Another Study" in reasons \
            and len(reasons) > 1:
        errors.append("stop_reasons: a named rules' reading of Another Study replaces every category of the classifier's, "
                      f"never stands beside them ({reasons})")

    if v02:
        more = _check_02(record)
        errors += more[0]
        warnings += more[1]

    stated = record.get("content_hash")
    if isinstance(stated, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", stated):
        try:
            if content_hash(record) != stated:
                errors.append("content_hash: does not match the record body")
        except Exception as exc:  # body cannot be canonicalised
            errors.append(f"content_hash: cannot be computed ({exc})")

    for rel in record.get("related") or []:
        if isinstance(rel, dict) and isinstance(rel.get("id"), str) and ID_RE.fullmatch(rel["id"]):
            if not id_valid(rel["id"]):
                errors.append(f"related: {rel['id']} fails the ID check")
            if rel["id"] == rid:
                errors.append("related: a record cannot point at itself")

    summary = record.get("summary")
    if isinstance(summary, str):
        if len(re.findall(r"[.!?]\s+[A-Z]", summary)) > 0:
            warnings.append("summary: looks like more than one sentence")
        if re.search(r"\b(is|was|proved|proven) (false|wrong|untrue|disproved|disproven)\b", summary, re.I):
            warnings.append("summary: report what happened, not a verdict on the claim")
    ts = (record.get("tested_on") or {}) if isinstance(record.get("tested_on"), dict) else {}
    if ts.get("sample_size") is not None and not ts.get("sample_unit"):
        warnings.append("tested_on: sample_size given without sample_unit")
    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("validate", "id-check", "id-make", "hash", "public-view"):
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "id-check":
        print(id_check_text(args[0]))
        return id_check_code(args[0])
    if cmd == "id-make":
        print(id_make(int(args[0])))
        return 0
    if cmd == "hash":
        print(content_hash(json.loads(Path(args[0]).read_text(encoding="utf-8"))))
        return 0
    if cmd == "public-view":
        print(json.dumps(public_view(json.loads(Path(args[0]).read_text(encoding="utf-8"))), indent=2, ensure_ascii=False))
        return 0
    failed = 0
    for name in args:
        try:
            record = json.loads(Path(name).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"FAIL {name}\n  cannot read: {exc}")
            failed += 1
            continue
        errors, warnings = validate(record)
        print(("FAIL " if errors else "ok   ") + name)
        for line in errors:
            print("  error:   " + line)
        for line in warnings:
            print("  warning: " + line)
        failed += bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
