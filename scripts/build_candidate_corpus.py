#!/usr/bin/env python3
"""Build a deterministic discovery-candidate corpus from sanitized stream files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = Path("research/skill-ecosystem-corpus/data")
DEFAULT_JSON_OUTPUT = Path("research/skill-ecosystem-corpus/results/candidate-corpus.json")
DEFAULT_MARKDOWN_OUTPUT = Path("research/skill-ecosystem-corpus/results/candidate-corpus.md")

REQUIRED_FIELDS = {
    "display_name",
    "normalized_name",
    "aliases",
    "candidate_type",
    "domains",
    "providers",
    "source_stream",
    "source_reference",
    "original_status",
    "evidence_tier",
    "disposition",
    "reason",
    "blockers",
}

CANDIDATE_TYPES = {
    "implemented-skill",
    "proposed-skill",
    "external-companion",
    "meta-skill",
    "reference-pattern",
    "legacy-skill",
}
EVIDENCE_TIERS = {
    "evaluated": 5,
    "implemented": 4,
    "specified": 3,
    "listed": 2,
    "marketplace-only": 1,
}
DISPOSITIONS = {
    "discovery",
    "priority-review",
    "collision-review",
    "quarantine",
    "duplicate-alias",
    "reference-only",
}
DISPOSITION_PRIORITY = {
    "quarantine": 6,
    "collision-review": 5,
    "priority-review": 4,
    "discovery": 3,
    "reference-only": 2,
    "duplicate-alias": 1,
}
# Names that must never be merged automatically, even when their rows look compatible.
KNOWN_COLLISIONS = {
    "dispatching-parallel-agents",
}
PROVIDER_CANONICAL = {
    "aws": "AWS",
    "datadog": "Datadog",
    "github": "GitHub",
    "jira": "Jira",
    "kubernetes": "Kubernetes",
    "prometheus": "Prometheus",
    "sentry": "Sentry",
    "slack": "Slack",
    "tempo": "Tempo",
}
NORMALIZED_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ABSOLUTE_PATH = re.compile(r"(?:^|[\s'\"])(?:/(?:Users|home)/|[A-Za-z]:\\)")


class CorpusError(ValueError):
    """Raised when an input cannot be normalized without losing evidence."""


def _json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sorted_strings(value: object, *, field: str, location: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise CorpusError(f"{location}.{field} must be an array of non-empty strings")
    return sorted(set(item.strip() for item in value), key=str.casefold)


def _canonical_providers(value: object, *, location: str) -> list[str]:
    providers = _sorted_strings(value, field="providers", location=location)
    canonical = {PROVIDER_CANONICAL.get(provider.casefold(), provider) for provider in providers}
    return sorted(canonical, key=str.casefold)


def _validate_candidate(candidate: object, *, location: str, stream_id: str) -> dict[str, Any]:
    if not isinstance(candidate, dict):
        raise CorpusError(f"{location} must be an object")

    unknown = set(candidate) - REQUIRED_FIELDS
    missing = REQUIRED_FIELDS - set(candidate)
    if missing:
        raise CorpusError(f"{location} is missing fields: {', '.join(sorted(missing))}")
    if unknown:
        raise CorpusError(f"{location} has unknown fields: {', '.join(sorted(unknown))}")

    normalized_name = candidate["normalized_name"]
    if not isinstance(normalized_name, str) or not NORMALIZED_NAME.fullmatch(normalized_name):
        raise CorpusError(f"{location}.normalized_name must be a lowercase hyphenated key")

    candidate_type = candidate["candidate_type"]
    if candidate_type not in CANDIDATE_TYPES:
        raise CorpusError(f"{location}.candidate_type is not supported: {candidate_type!r}")

    evidence_tier = candidate["evidence_tier"]
    if evidence_tier not in EVIDENCE_TIERS:
        raise CorpusError(f"{location}.evidence_tier is not supported: {evidence_tier!r}")

    disposition = candidate["disposition"]
    if disposition not in DISPOSITIONS:
        raise CorpusError(f"{location}.disposition is not supported: {disposition!r}")

    strings: dict[str, str] = {}
    for field in ("display_name", "source_stream", "source_reference", "original_status", "reason"):
        value = candidate[field]
        if not isinstance(value, str) or not value.strip():
            raise CorpusError(f"{location}.{field} must be a non-empty string")
        strings[field] = value.strip()

    if strings["source_stream"] != stream_id:
        raise CorpusError(
            f"{location}.source_stream must match stream_id {stream_id!r}, "
            f"got {strings['source_stream']!r}"
        )
    if ABSOLUTE_PATH.search(strings["source_reference"]):
        raise CorpusError(f"{location}.source_reference contains an absolute local path")

    return {
        "display_name": strings["display_name"],
        "normalized_name": normalized_name,
        "aliases": _sorted_strings(candidate["aliases"], field="aliases", location=location),
        "candidate_type": candidate_type,
        "domains": _sorted_strings(candidate["domains"], field="domains", location=location),
        "providers": _canonical_providers(candidate["providers"], location=location),
        "source_stream": strings["source_stream"],
        "source_reference": strings["source_reference"],
        "original_status": strings["original_status"],
        "evidence_tier": evidence_tier,
        "disposition": disposition,
        "reason": strings["reason"],
        "blockers": _sorted_strings(candidate["blockers"], field="blockers", location=location),
    }


def load_stream_files(data_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load and validate every deterministic input stream in *data_dir*."""

    paths = sorted(data_dir.glob("*-candidates.json"))
    if not paths:
        raise CorpusError(f"no candidate stream files found in {data_dir}")

    stream_ids: set[str] = set()
    streams: list[dict[str, Any]] = []
    candidates: list[dict[str, Any]] = []
    for path in paths:
        try:
            raw_bytes = path.read_bytes()
            payload = json.loads(raw_bytes)
        except json.JSONDecodeError as exc:
            raise CorpusError(
                f"invalid JSON in {path}: line {exc.lineno}, column {exc.colno}"
            ) from exc

        if not isinstance(payload, dict) or set(payload) != {"stream_id", "input_entries", "candidates"}:
            raise CorpusError(
                f"{path} must contain exactly stream_id, input_entries, and candidates"
            )
        stream_id = payload["stream_id"]
        if not isinstance(stream_id, str) or not NORMALIZED_NAME.fullmatch(stream_id):
            raise CorpusError(f"{path}.stream_id must be a lowercase hyphenated key")
        if stream_id in stream_ids:
            raise CorpusError(f"duplicate stream_id: {stream_id}")
        stream_ids.add(stream_id)

        input_entries = payload["input_entries"]
        raw_candidates = payload["candidates"]
        if not isinstance(input_entries, int) or input_entries < 0:
            raise CorpusError(f"{path}.input_entries must be a non-negative integer")
        if not isinstance(raw_candidates, list):
            raise CorpusError(f"{path}.candidates must be an array")
        if input_entries < len(raw_candidates):
            raise CorpusError(
                f"{path}.input_entries cannot be smaller than its candidate row count"
            )

        normalized = [
            _validate_candidate(item, location=f"{path.name}.candidates[{index}]", stream_id=stream_id)
            for index, item in enumerate(raw_candidates)
        ]
        if [item["normalized_name"] for item in normalized] != sorted(
            item["normalized_name"] for item in normalized
        ):
            raise CorpusError(f"{path}.candidates must be sorted by normalized_name")

        streams.append(
            {
                "stream_id": stream_id,
                "file": path.name,
                "input_entries": input_entries,
                "candidate_rows": len(normalized),
                "sha256": _sha256_bytes(raw_bytes),
            }
        )
        candidates.extend(normalized)

    return streams, candidates


def _providers_conflict(rows: list[dict[str, Any]]) -> bool:
    nonempty = [set(row["providers"]) for row in rows if row["providers"]]
    if len(nonempty) < 2:
        return False
    for index, left in enumerate(nonempty):
        for right in nonempty[index + 1 :]:
            if left.isdisjoint(right):
                return True
    return False


def _membership(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "stream": row["source_stream"],
        "reference": row["source_reference"],
        "original_status": row["original_status"],
        "evidence_tier": row["evidence_tier"],
        "disposition": row["disposition"],
        "reason": row["reason"],
    }


def _candidate_id(normalized_name: str, suffix: str | None = None) -> str:
    base = f"discovery-{normalized_name}"
    return f"{base}-{suffix}" if suffix else base


def _merged_candidate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    rows = sorted(rows, key=lambda row: (row["source_stream"], row["source_reference"]))
    evidence = max((row["evidence_tier"] for row in rows), key=EVIDENCE_TIERS.get)
    disposition = max((row["disposition"] for row in rows), key=DISPOSITION_PRIORITY.get)
    display_name = sorted((row["display_name"] for row in rows), key=lambda value: (len(value), value.casefold()))[0]
    aliases = {
        alias
        for row in rows
        for alias in [row["display_name"], *row["aliases"]]
        if alias.casefold() != display_name.casefold()
    }
    return {
        "id": _candidate_id(rows[0]["normalized_name"]),
        "display_name": display_name,
        "normalized_name": rows[0]["normalized_name"],
        "aliases": sorted(aliases, key=str.casefold),
        "candidate_types": sorted({row["candidate_type"] for row in rows}),
        "domains": sorted({value for row in rows for value in row["domains"]}, key=str.casefold),
        "providers": sorted({value for row in rows for value in row["providers"]}, key=str.casefold),
        "evidence_tier": evidence,
        "disposition": disposition,
        "source_memberships": [_membership(row) for row in rows],
        "blockers": sorted({value for row in rows for value in row["blockers"]}, key=str.casefold),
    }


def _collision_candidates(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for row in sorted(rows, key=lambda value: (value["source_stream"], value["source_reference"])):
        counts[row["source_stream"]] += 1
        suffix = row["source_stream"]
        if counts[row["source_stream"]] > 1:
            suffix = f"{suffix}-{counts[row['source_stream']]}"
        candidate = _merged_candidate([row])
        candidate["id"] = _candidate_id(row["normalized_name"], suffix)
        candidate["disposition"] = "collision-review"
        blockers = set(candidate["blockers"])
        blockers.add("Resolve behavior and provenance collision before formal source review.")
        candidate["blockers"] = sorted(blockers, key=str.casefold)
        output.append(candidate)
    return output


def build_corpus(streams: list[dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Return the deterministic normalized corpus for validated streams and rows."""

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["normalized_name"]].append(row)

    candidates: list[dict[str, Any]] = []
    collisions: list[str] = []
    for normalized_name in sorted(grouped):
        group = grouped[normalized_name]
        is_collision = normalized_name in KNOWN_COLLISIONS or _providers_conflict(group)
        if is_collision and len(group) > 1:
            collisions.append(normalized_name)
            candidates.extend(_collision_candidates(group))
        else:
            candidates.append(_merged_candidate(group))

    candidates.sort(key=lambda item: item["id"])
    input_entries = sum(stream["input_entries"] for stream in streams)
    complete_provenance = sum(
        bool(candidate["source_memberships"])
        and all(item["stream"] and item["reference"] for item in candidate["source_memberships"])
        for candidate in candidates
    )
    complete_lifecycle = sum(
        all(item["original_status"] for item in candidate["source_memberships"])
        for candidate in candidates
    )
    candidate_payload_digest = _sha256_bytes(_json_bytes(candidates))
    denominator = len(candidates) or 1
    # A known collision can only be checked when its name has more than one input row.
    applicable_collisions = {
        name for name in KNOWN_COLLISIONS if name in grouped and len(grouped[name]) > 1
    }
    known_collision_visibility = (
        round(100 * len(set(collisions) & applicable_collisions) / len(applicable_collisions), 2)
        if applicable_collisions
        else None
    )

    return {
        "schema_version": "1.0.0",
        "research_date": "2026-07-15",
        "streams": sorted(streams, key=lambda item: item["stream_id"]),
        "metrics": {
            "input_entries": input_entries,
            "declared_extraction_coverage_percent": 100.0,
            "normalized_rows": len(rows),
            "retained_candidates": len(candidates),
            "within_stream_merged_mentions": input_entries - len(rows),
            "cross_stream_merged_rows": len(rows) - len(candidates),
            "total_mention_reduction": input_entries - len(candidates),
            "provenance_completeness_percent": round(100 * complete_provenance / denominator, 2),
            "lifecycle_completeness_percent": round(100 * complete_lifecycle / denominator, 2),
            "collision_groups": collisions,
            "known_collision_visibility_percent": known_collision_visibility,
        },
        "candidate_payload_sha256": candidate_payload_digest,
        "candidates": candidates,
    }


def _markdown_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def render_markdown(corpus: dict[str, Any]) -> str:
    metrics = corpus["metrics"]
    evidence_counts = Counter(candidate["evidence_tier"] for candidate in corpus["candidates"])
    disposition_counts = Counter(candidate["disposition"] for candidate in corpus["candidates"])
    visibility = metrics["known_collision_visibility_percent"]
    visibility_text = (
        "not applicable (no pre-registered name has more than one row)"
        if visibility is None
        else f"{visibility}%"
    )
    lines = [
        "# Agent skill discovery candidates",
        "",
        "Generated by `python3 scripts/build_candidate_corpus.py`. Do not edit by hand.",
        "",
        "Every row is a discovery candidate, not an accepted or installed skill.",
        "",
        "## Metrics",
        "",
        f"- Enumerated input entries: {metrics['input_entries']}",
        f"- Declared extraction coverage: {metrics['declared_extraction_coverage_percent']}%",
        f"- Normalized input rows: {metrics['normalized_rows']}",
        f"- Retained candidates: {metrics['retained_candidates']}",
        f"- Mentions merged inside source streams: {metrics['within_stream_merged_mentions']}",
        f"- Rows merged across source streams: {metrics['cross_stream_merged_rows']}",
        f"- Total mention reduction: {metrics['total_mention_reduction']}",
        f"- Provenance completeness: {metrics['provenance_completeness_percent']}%",
        f"- Lifecycle completeness: {metrics['lifecycle_completeness_percent']}%",
        f"- Known collision visibility: {visibility_text}",
        f"- Candidate payload SHA-256: `{corpus['candidate_payload_sha256']}`",
        "",
        "## Evidence tiers",
        "",
        "| Tier | Count |",
        "| --- | ---: |",
    ]
    lines.extend(f"| {tier} | {evidence_counts[tier]} |" for tier in EVIDENCE_TIERS)
    lines.extend(["", "## Dispositions", "", "| Disposition | Count |", "| --- | ---: |"])
    lines.extend(f"| {item} | {disposition_counts[item]} |" for item in sorted(DISPOSITIONS))
    lines.extend(
        [
            "",
            "## Candidate queue",
            "",
            "| ID | Candidate | Evidence | Disposition | Providers | Sources |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for candidate in corpus["candidates"]:
        providers = ", ".join(candidate["providers"]) or "general"
        sources = ", ".join(
            sorted({membership["stream"] for membership in candidate["source_memberships"]})
        )
        lines.append(
            "| {id} | {name} | {evidence} | {disposition} | {providers} | {sources} |".format(
                id=_markdown_cell(candidate["id"]),
                name=_markdown_cell(candidate["display_name"]),
                evidence=_markdown_cell(candidate["evidence_tier"]),
                disposition=_markdown_cell(candidate["disposition"]),
                providers=_markdown_cell(providers),
                sources=_markdown_cell(sources),
            )
        )
    return "\n".join(lines) + "\n"


def expected_outputs(data_dir: Path) -> tuple[str, str, dict[str, Any]]:
    streams, rows = load_stream_files(data_dir)
    corpus = build_corpus(streams, rows)
    json_text = json.dumps(corpus, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return json_text, render_markdown(corpus), corpus


def _parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON_OUTPUT)
    parser.add_argument("--markdown-output", type=Path, default=DEFAULT_MARKDOWN_OUTPUT)
    parser.add_argument("--check", action="store_true")
    return parser.parse_args(list(argv))


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])
    root = args.root.resolve()
    data_dir = args.data_dir if args.data_dir.is_absolute() else root / args.data_dir
    json_output = args.json_output if args.json_output.is_absolute() else root / args.json_output
    markdown_output = (
        args.markdown_output if args.markdown_output.is_absolute() else root / args.markdown_output
    )
    try:
        json_text, markdown_text, corpus = expected_outputs(data_dir)
    except (CorpusError, OSError) as exc:
        print(f"candidate corpus error: {exc}", file=sys.stderr)
        return 1

    expected = ((json_output, json_text), (markdown_output, markdown_text))
    stale = [path for path, content in expected if not path.exists() or path.read_text(encoding="utf-8") != content]
    if args.check:
        if stale:
            print(
                "candidate corpus is stale: " + ", ".join(str(path) for path in stale),
                file=sys.stderr,
            )
            return 1
        print(
            f"Candidate corpus is current: {corpus['metrics']['retained_candidates']} candidates."
        )
        return 0

    for path, content in expected:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(
        f"Candidate corpus generated: {corpus['metrics']['retained_candidates']} candidates, "
        f"digest {corpus['candidate_payload_sha256']}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
