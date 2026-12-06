"""The format's documents are the approved ones (DeepFind's lesson audit, 5 Dec 2026: a false sentence added to SPEC.md
passed every check). A change to one fails this test until it is approved in the same commit, where it shows as a
reviewed change:

  python tests/test_docs.py --approve
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ("README.md", "SPEC.md", "AGENTS.md", "LICENSE", "CHANGELOG.md", "schema/negative-result-record-0.1.schema.json")
APPROVED = Path(__file__).resolve().parent / "approved-docs.json"


def hashes():
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in DOCS}


def test_the_documents_are_the_approved_ones():
    approved = json.loads(APPROVED.read_text(encoding="utf-8"))["docs"]
    changed = [f for f, h in hashes().items() if approved.get(f) != h]
    assert changed == [], f"not the approved text: {changed} (approve a reviewed change: python tests/test_docs.py --approve)"


if __name__ == "__main__" and sys.argv[1:] == ["--approve"]:
    APPROVED.write_text(json.dumps({"about": "SHA-256 of each document as last approved; see tests/test_docs.py.",
                                    "docs": hashes()}, indent=1) + "\n", encoding="utf-8")
    print("approved: " + ", ".join(DOCS))
