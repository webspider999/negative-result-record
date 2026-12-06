#!/usr/bin/env python3
"""Negative Result Record 0.1: ID check, content hash and record validator.

Usage:
  python nrr.py validate FILE [FILE ...]   check records (exit 1 if any fails)
  python nrr.py id-check DF000000000389    check one ID: exit 0 well formed, 1 not, 3 well formed but never a record's
                                           (running number 0, a draft DF9..., a worked example's ID); never proof of issue
  python nrr.py id-make 1                  build the ID for a running number
  python nrr.py hash FILE                  print the content hash of a record
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

import rfc8785
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).parent / "schema" / "negative-result-record-0.1.schema.json"
ID_RE = re.compile(r"DF[0-9]{12}")
URL_PREFIX = "https://deepfind.com/r/"

# Fields that identify or track a record but are not part of what it says.
NOT_HASHED = ("id", "url", "version", "status", "withdrawal_reason", "record_licence", "dates", "related", "content_hash")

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
    body = {k: v for k, v in record.items() if k not in NOT_HASHED}
    return "sha256:" + hashlib.sha256(rfc8785.dumps(body)).hexdigest()


def _schema() -> Draft202012Validator:
    return Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))


EXAMPLE_IDS = ("DF000000000195", "DF000000000292")   # running numbers 1 and 2: the worked examples' IDs, never issued

# How one pasted ID is read, as DeepFind's lookup reads it (sixth blind read, 5 Dec 2026: "DF000000000389." and the ID in
# quotes, in brackets, in fullwidth digits or with a zero-width space all passed the lookup and failed here, so a script
# checking with id-check threw away citable IDs). An ID inside a sentence or an address is still the lookup's to find.
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff\u200e\u200f"
                                    "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"))
_OPEN = "\"'\u201c\u201d\u2018\u2019\u00ab\u00bb\u201e\u201a\u2039\u203a([{<*_`"
_CLOSE = "\"'\u201c\u201d\u2018\u2019\u00ab\u00bb\u201e\u201a\u2039\u203a)]}>.,;:!?*_`"


def id_read(raw: str) -> str:
    """One ID as pasted, read as DeepFind's lookup reads it: NFKC (fullwidth letters and digits), digits of any script as
    0-9, invisible characters dropped, the quotes, brackets and Markdown marks round it and the punctuation after it
    dropped, spaces and dashes (any dash, the minus sign) dropped, upper case."""
    s = unicodedata.normalize("NFKC", raw or "").translate(_INVISIBLE)
    s = "".join(str(unicodedata.decimal(ch)) if ch.isdecimal() else ch for ch in s)
    prev = None
    while s != prev:
        prev, s = s, s.strip().lstrip(_OPEN).rstrip(_CLOSE)
    return re.sub(r"[\s\-\u2010-\u2015\u2212]", "", s).upper()


def id_check_text(df_id: str) -> str:
    """What id-check says. Passing the check means only that the ID is well formed: whether it was issued is for the
    issuer's ledger (DeepFind: https://deepfind.com/lookup?id=<ID>.json). Found 5 Dec 2026 by DeepFind's second blind
    read: it said plain "valid" for a draft, a reserved example and running number 0, none of them a record."""
    raw = df_id
    df_id = id_read(raw)                    # as DeepFind's lookup reads it (third and sixth blind reads, 5 Dec)
    read = "" if df_id == raw else f" (read as {df_id})"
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
    for e in sorted(_schema().iter_errors(record), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in e.absolute_path) or "(record)"
        errors.append(f"{where}: {e.message}")
    if not isinstance(record, dict):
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
    if len(argv) < 2 or argv[0] not in ("validate", "id-check", "id-make", "hash"):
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
