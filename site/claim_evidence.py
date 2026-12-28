"""Reasons for the papers listed under a claim, checked against the claim register.

The register says which papers support or limit a claim. For every claim covered in
docs/staletoast-claim-evidence.json, each listed paper needs a reason and a note of how
much of it was read, and a paper that was left out can't still be listed.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

FILE = "staletoast-claim-evidence.json"
READ = {"main text", "part", "record"}
BLOB = "https://github.com/The-825/staletoast/blob/main/docs/"
AGAINST = ("Contrary or limiting evidence", "Contrary evidence", "Contrary context", "Limits", "Boundary", "Source check")
MIN_REASON = 40


def paper_ids(text):
    """IDs in a register list such as '001, 033-037, C-442'. None when the text is a sentence, not a list."""
    ids = []
    for part in (piece.strip() for piece in text.split(",")):
        span = re.fullmatch(r"(\d{3})-(\d{3})", part)
        if span and int(span[1]) < int(span[2]):
            ids += [f"{number:03d}" for number in range(int(span[1]), int(span[2]) + 1)]
        elif re.fullmatch(r"\d{3}|C-\d{3,}", part):
            ids.append(part)
        else:
            return None
    return ids


def absolute_links(text):
    """Links between docs only work inside the repository, so point them at it."""
    return re.sub(r"\]\((?!https?://)([^)\s]+)\)", rf"]({BLOB}\1)", text)


def _reason(value, where):
    if not isinstance(value, str) or len(value.split()) < 8 or len(value.strip()) < MIN_REASON:
        raise ValueError(f"{where} needs a reason a reader can follow")
    return value


def _side(given, listed, where):
    listed = listed or []
    missing, extra = sorted(set(listed) - set(given)), sorted(set(given) - set(listed))
    if missing:
        raise ValueError(f"{where} has no reason for: {', '.join(missing)}")
    if extra:
        raise ValueError(f"{where} gives a reason for papers the register doesn't list: {', '.join(extra)}")
    rows = []
    for paper in listed:
        item = given[paper]
        if not isinstance(item, dict) or set(item) != {"read", "reason"}:
            raise ValueError(f"{where} {paper} must have exactly: read, reason")
        if item["read"] not in READ:
            raise ValueError(f"{where} {paper} read must be one of: {', '.join(sorted(READ))}")
        rows.append({"id": paper, "read": item["read"], "reason": _reason(item["reason"], f"{where} {paper}")})
    return rows


def load(docs):
    return json.loads((Path(docs) / FILE).read_text(encoding="utf-8"))["claims"]


def attach(claims, reasons):
    """Add checked reasons to the covered claims. Any gap stops the build."""
    unknown = sorted(set(reasons) - {claim["id"] for claim in claims})
    if unknown:
        raise ValueError(f"{FILE} covers claims the register doesn't have: {', '.join(unknown)}")
    for claim in claims:
        entry = reasons.get(claim["id"])
        if entry is None:
            continue
        if set(entry) != {"reviewed", "supports", "limits", "left_out"}:
            raise ValueError(f"{claim['id']} must have exactly: reviewed, supports, limits, left_out")
        date.fromisoformat(entry["reviewed"])
        contrary = next((row["text"] for row in claim["against"] if row["label"].startswith("Contrary")), "")
        supports = _side(entry["supports"], paper_ids(claim["supports"]), f"{claim['id']} supports")
        limits = _side(entry["limits"], paper_ids(contrary) if contrary else [], f"{claim['id']} limits")
        listed = [row["id"] for row in supports + limits]
        repeated = sorted({paper for paper in listed if listed.count(paper) > 1} | set(listed) & set(entry["left_out"]))
        if repeated:
            raise ValueError(f"{claim['id']} lists a paper twice or after leaving it out: {', '.join(repeated)}")
        claim["reasons"] = {
            "reviewed": entry["reviewed"], "supports": supports, "limits": limits,
            "leftOut": [{"id": paper, "reason": _reason(why, f"{claim['id']} left out {paper}")}
                        for paper, why in entry["left_out"].items()],
        }
    return claims


def check_papers(claims, known):
    """Every paper given a reason must be a record a reader can open."""
    for claim in claims:
        reasons = claim.get("reasons", {})
        for row in reasons.get("supports", []) + reasons.get("limits", []) + reasons.get("leftOut", []):
            if row["id"] not in known:
                raise ValueError(f"{claim['id']} gives a reason for {row['id']}, which isn't in the research catalog")
