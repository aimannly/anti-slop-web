"""Redesign preservation snapshot extraction and comparison (--before / --kept)."""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
from pathlib import Path

from .models import VERSION, Finding
from .parser import Doc
from .rules_visual import (
    COMPUTED_RULES,
    DEAD_HREF_VALUES,
    PRESERVATION_RULES,
    STRUCTURAL_ID_TAGS,
    TRACKED_HANDLERS,
)

def _is_allowed_drop(value: str, patterns: list[str]) -> bool:
    val_low = value.lower()
    for pat in patterns:
        p = pat.strip().lower()
        if not p:
            continue
        if p == val_low or fnmatch.fnmatchcase(val_low, p):
            return True
    return False


def extract_inventory(docs: list[Doc]) -> dict:
    """Extract functional wiring (links, forms, inputs, handlers, ids, headings)."""
    file_hashes: dict[str, str] = {}
    links_map: dict[str, dict] = {}
    forms_map: dict[str, dict] = {}
    inputs_map: dict[str, dict] = {}
    handlers_map: dict[str, dict] = {}
    ids_map: dict[str, dict] = {}
    headings_list: list[dict] = []
    seen_headings: set[tuple[str, str]] = set()

    skip_input_types = {"submit", "button", "reset", "image"}

    for doc in docs:
        rel_posix = doc.rel.replace("\\", "/")
        digest = hashlib.sha256(doc.raw.encode("utf-8", errors="replace")).hexdigest()[:16]
        file_hashes[rel_posix] = digest
        if not doc.is_markup:
            continue

        # Collect in-page #anchor targets referenced anywhere in this doc
        referenced_ids: set[str] = set()
        for tag, attrs, _ in doc.tags:
            if tag == "a" and attrs.get("href", "").strip().startswith("#"):
                h = attrs["href"].strip()[1:].split("?")[0]
                if h:
                    referenced_ids.add(h)

        # Links from controls (carries visible link text)
        for ctag, cdata, ctext, cline, _ in doc.controls:
            if ctag != "a" or "href" not in cdata:
                continue
            href = cdata["href"].strip()
            if href.lower() in DEAD_HREF_VALUES:
                continue
            if href not in links_map:
                links_map[href] = {
                    "href": href,
                    "text": ctext[:80],
                    "file": rel_posix,
                    "line": cline,
                }

        # Fallback: self-closing or unclosed <a> tags in doc.tags
        for tag, attrs, line in doc.tags:
            if tag == "a" and "href" in attrs:
                href = attrs["href"].strip()
                if href.lower() not in DEAD_HREF_VALUES and href not in links_map:
                    links_map[href] = {
                        "href": href,
                        "text": attrs.get("aria-label", "")[:80],
                        "file": rel_posix,
                        "line": line,
                    }

            if tag == "form":
                action = attrs.get("action", "").strip()
                method = attrs.get("method", "get").strip().lower() or "get"
                fid = attrs.get("id", "").strip()
                fname = attrs.get("name", "").strip()
                if action and action.lower() not in DEAD_HREF_VALUES:
                    key = f"{method.upper()} {action}"
                elif fid:
                    key = f"form#{fid}"
                elif fname:
                    key = f"form[name={fname}]"
                else:
                    continue
                if key not in forms_map:
                    forms_map[key] = {
                        "key": key,
                        "action": action,
                        "method": method,
                        "id": fid,
                        "name": fname,
                        "file": rel_posix,
                        "line": line,
                    }

            if tag in {"input", "textarea", "select"}:
                itype = attrs.get("type", "text").strip().lower() if tag == "input" else tag
                if tag == "input" and itype in skip_input_types:
                    continue
                iname = attrs.get("name", "").strip()
                iid = attrs.get("id", "").strip()
                ident = iname or iid
                if not ident:
                    continue
                key = f"{tag}[{ident}]"
                if key not in inputs_map:
                    inputs_map[key] = {
                        "key": key,
                        "tag": tag,
                        "type": itype,
                        "name": iname,
                        "id": iid,
                        "file": rel_posix,
                        "line": line,
                    }

            if attrs.get("id", "").strip():
                eid = attrs["id"].strip()
                if tag in STRUCTURAL_ID_TAGS or eid in referenced_ids:
                    if eid not in ids_map:
                        ids_map[eid] = {
                            "id": eid,
                            "tag": tag,
                            "file": rel_posix,
                            "line": line,
                        }

            for ak, av in attrs.items():
                ak_low = ak.lower()
                if ak_low in TRACKED_HANDLERS and av.strip():
                    expr = re.sub(r"\s+", " ", av.strip())
                    # Strip leading vue/svelte modifiers like @click.prevent -> @click
                    key = f"{ak_low}={expr}"
                    if key not in handlers_map:
                        handlers_map[key] = {
                            "key": key,
                            "event": ak_low,
                            "expr": expr,
                            "tag": tag,
                            "file": rel_posix,
                            "line": line,
                        }
                elif ak_low.startswith(("@click.", "@submit.", "on:click|", "on:submit|")) and av.strip():
                    expr = re.sub(r"\s+", " ", av.strip())
                    key = f"{ak_low}={expr}"
                    if key not in handlers_map:
                        handlers_map[key] = {
                            "key": key,
                            "event": ak_low,
                            "expr": expr,
                            "tag": tag,
                            "file": rel_posix,
                            "line": line,
                        }

        for htag, htext, hline in doc.headings:
            if htag not in {"h1", "h2", "h3"} or not htext:
                continue
            sig = (htag, htext.lower())
            if sig not in seen_headings:
                seen_headings.add(sig)
                headings_list.append(
                    {
                        "tag": htag,
                        "text": htext,
                        "file": rel_posix,
                        "line": hline,
                    }
                )

    return {
        "file_hashes": dict(sorted(file_hashes.items())),
        "links": [links_map[k] for k in sorted(links_map)],
        "forms": [forms_map[k] for k in sorted(forms_map)],
        "inputs": [inputs_map[k] for k in sorted(inputs_map)],
        "handlers": [handlers_map[k] for k in sorted(handlers_map)],
        "ids": [ids_map[k] for k in sorted(ids_map)],
        "headings": headings_list,
    }


def build_snapshot(
    targets: list[str],
    docs: list[Doc],
    baseline_score: float,
    baseline_grade: str,
    baseline_findings: int,
    baseline_suppressed: int,
) -> dict:
    inv = extract_inventory(docs)
    return {
        "tool": "slop_lint",
        "kind": "redesign_snapshot",
        "version": VERSION,
        "targets": targets,
        "baseline": {
            "score": baseline_score,
            "grade": baseline_grade,
            "findings": baseline_findings,
            "suppressed": baseline_suppressed,
            "files": len(docs),
        },
        "counts": {
            "links": len(inv["links"]),
            "forms": len(inv["forms"]),
            "inputs": len(inv["inputs"]),
            "handlers": len(inv["handlers"]),
            "ids": len(inv["ids"]),
            "headings": len(inv["headings"]),
        },
        "inventory": inv,
    }


def load_snapshot(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"snapshot not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("kind") != "redesign_snapshot" or "inventory" not in data:
        raise ValueError(f"invalid slop_lint snapshot file: {path}")
    return data


def compare_snapshots(
    before: dict,
    current_docs: list[Doc],
    current_score: float,
    current_findings: int,
    current_suppressed: int,
    *,
    before_path: str = "",
    allow_drop: list[str] | None = None,
    strict_headings: bool = False,
    ignore_ids: bool = False,
) -> dict:
    """Compare redesigned docs against a --before snapshot."""
    allow = list(allow_drop or [])
    b_inv = before["inventory"]
    c_inv = extract_inventory(current_docs)

    c_links = {item["href"] for item in c_inv["links"]}
    c_forms = {item["key"] for item in c_inv["forms"]}
    c_inputs = {item["key"] for item in c_inv["inputs"]}
    # Also consider input preserved if matching name or id survives under another control
    c_input_names = {item["name"] for item in c_inv["inputs"] if item.get("name")}
    c_input_ids = {item["id"] for item in c_inv["inputs"] if item.get("id")}
    c_handlers = {item["key"] for item in c_inv["handlers"]}
    c_ids = {item["id"] for item in c_inv["ids"]}
    c_headings_text = {item["text"].strip().lower() for item in c_inv["headings"]}

    allowed_drops: list[dict] = []

    def filter_missing(items: list[dict], kind: str, key_fn, present_fn) -> list[dict]:
        miss: list[dict] = []
        for it in items:
            if present_fn(it):
                continue
            k = key_fn(it)
            candidates = [k]
            if kind == "ids":
                candidates.append(f"#{k}")
            if kind == "inputs" and it.get("name"):
                candidates.append(it["name"])
            if kind == "inputs" and it.get("id"):
                candidates.append(it["id"])
            if any(_is_allowed_drop(cand, allow) for cand in candidates):
                allowed_drops.append({"kind": kind, "item": k})
                continue
            miss.append(it)
        return miss

    miss_links = filter_missing(
        b_inv.get("links", []), "links", lambda x: x["href"], lambda x: x["href"] in c_links
    )
    miss_forms = filter_missing(
        b_inv.get("forms", []), "forms", lambda x: x["key"], lambda x: x["key"] in c_forms
    )
    miss_inputs = filter_missing(
        b_inv.get("inputs", []),
        "inputs",
        lambda x: x["key"],
        lambda x: x["key"] in c_inputs
        or (x.get("name") and x["name"] in c_input_names)
        or (x.get("id") and x["id"] in c_input_ids),
    )
    miss_handlers = filter_missing(
        b_inv.get("handlers", []),
        "handlers",
        lambda x: x["key"],
        lambda x: x["key"] in c_handlers,
    )
    miss_ids = (
        []
        if ignore_ids
        else filter_missing(
            b_inv.get("ids", []), "ids", lambda x: x["id"], lambda x: x["id"] in c_ids
        )
    )
    miss_headings = filter_missing(
        b_inv.get("headings", []),
        "headings",
        lambda x: x["text"],
        lambda x: x["text"].strip().lower() in c_headings_text,
    )

    blocking_count = (
        len(miss_links)
        + len(miss_forms)
        + len(miss_inputs)
        + len(miss_handlers)
        + len(miss_ids)
        + (len(miss_headings) if strict_headings else 0)
    )

    base = before.get("baseline", {})
    b_score = float(base.get("score", 0.0))
    b_findings = int(base.get("findings", 0))
    b_suppressed = int(base.get("suppressed", 0))
    sup_delta = current_suppressed - b_suppressed

    warnings: list[str] = []
    if miss_headings and not strict_headings:
        warnings.append(
            f"{len(miss_headings)} heading(s) rewritten/removed (pass --strict-headings to enforce exact text)"
        )
    if sup_delta > 0:
        warnings.append(
            f"{sup_delta} new suppression(s) added since baseline (verify fixes did not just hide findings)"
        )

    b_counts = before.get("counts", {})
    kept_counts = {
        "links": len(b_inv.get("links", [])) - len(miss_links),
        "forms": len(b_inv.get("forms", [])) - len(miss_forms),
        "inputs": len(b_inv.get("inputs", [])) - len(miss_inputs),
        "handlers": len(b_inv.get("handlers", [])) - len(miss_handlers),
        "ids": len(b_inv.get("ids", [])) - len(miss_ids),
        "headings": len(b_inv.get("headings", [])) - len(miss_headings),
    }

    return {
        "before_path": before_path,
        "passed": blocking_count == 0,
        "blocking_count": blocking_count,
        "strict_headings": strict_headings,
        "ignore_ids": ignore_ids,
        "before_score": b_score,
        "after_score": current_score,
        "score_delta": round(current_score - b_score, 1),
        "before_findings": b_findings,
        "after_findings": current_findings,
        "findings_delta": current_findings - b_findings,
        "before_suppressed": b_suppressed,
        "after_suppressed": current_suppressed,
        "suppression_delta": sup_delta,
        "before_counts": b_counts,
        "kept_counts": kept_counts,
        "allowed_drops": allowed_drops,
        "warnings": warnings,
        "missing": {
            "links": miss_links,
            "forms": miss_forms,
            "inputs": miss_inputs,
            "handlers": miss_handlers,
            "ids": miss_ids,
            "headings": miss_headings,
        },
    }


# --------------------------------------------------------------------------
# Renderers (text, json, markdown, sarif)
# --------------------------------------------------------------------------


