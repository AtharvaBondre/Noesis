#!/usr/bin/env python3
"""Validate Noesis registry integrity and repository hygiene using only stdlib."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

try:
    from scripts.generate_catalog import CatalogError, catalog_is_current
except ModuleNotFoundError:  # Direct execution adds scripts/, not the repository, to sys.path.
    from generate_catalog import CatalogError, catalog_is_current


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = Path("registry/registry.json")
SCHEMA_VERSION = "1.0.0"
SCHEMA_REFERENCE = "schemas/registry.schema.json"
SCHEMA_FILES = (
    Path("registry/schemas/source-review.schema.json"),
    Path("registry/schemas/candidate.schema.json"),
    Path("registry/schemas/evaluation.schema.json"),
    Path("registry/schemas/decision.schema.json"),
    Path("registry/schemas/registry.schema.json"),
)

ID_RE = re.compile(
    r"^(?P<prefix>source|candidate|evaluation|decision)-"
    r"(?P<date>[0-9]{8})-(?P<name>[a-z0-9]+(?:-[a-z0-9]+)*)$"
)
KIND_PREFIX = {
    "source_review": "source",
    "candidate": "candidate",
    "evaluation": "evaluation",
    "decision": "decision",
}
STATUSES = {
    "source_review": {"pending", "in-review", "reviewed", "quarantined", "rejected"},
    "candidate": {
        "draft",
        "quarantined",
        "ready-for-evaluation",
        "evaluating",
        "accepted",
        "promoted",
        "retired",
        "rejected",
    },
    "evaluation": {"planned", "running", "passed", "failed", "blocked"},
    "decision": {"proposed", "accepted", "rejected", "superseded"},
}
EVALUATION_STATES = {
    "not-started",
    "planned",
    "running",
    "passed",
    "failed",
    "blocked",
    "not-applicable",
}
DECISION_OUTCOMES = {"accept", "reject", "quarantine", "revise", "promote", "retire"}
COMMON_REQUIRED_FIELDS = {"id", "kind", "title", "status", "path"}
KIND_REQUIRED_FIELDS = {
    "source_review": {"source", "evaluation_state"},
    "candidate": {"source_ids"},
    "evaluation": {"candidate_id"},
    "decision": {"subject_ids", "outcome"},
}
KIND_ALLOWED_FIELDS = {
    kind: COMMON_REQUIRED_FIELDS | required | {"related_ids"}
    for kind, required in KIND_REQUIRED_FIELDS.items()
}

IGNORED_DIRECTORY_NAMES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "node_modules",
    "venv",
}
KEY_MATERIAL_SUFFIXES = {".key", ".kubeconfig", ".p12", ".pem", ".pfx"}
SENSITIVE_DATA_SUFFIXES = {".env", ".ini", ".json", ".toml", ".txt", ".yaml", ".yml"}
SENSITIVE_NAME_RE = re.compile(
    r"(?:^|[-_.])(?:passwords?|secrets?|tokens?)(?:[-_.]|$)", re.IGNORECASE
)
MARKDOWN_LINK_RE = re.compile(
    r"!?\[[^\]\n]*\]\(\s*(?P<target><[^>\n]+>|[^)\s]+)"
    r"(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
)
WORKFLOW_USES_RE = re.compile(
    r"^\s*(?:-\s*)?uses:\s*(?P<reference>[^\s#]+)", re.MULTILINE
)
PINNED_ACTION_RE = re.compile(
    r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[^@\s]+)?@[a-f0-9]{40}$"
)
RECORD_ID_MARKER_RE = re.compile(
    r"<!--\s*noesis:record-id:\s*(?P<identifier>[a-z0-9-]+)\s*-->"
)
CANONICAL_GITHUB_OWNER = "AtharvaBondre"
CANONICAL_OWNER_HANDLE = f"@{CANONICAL_GITHUB_OWNER}"
CANONICAL_REPOSITORY_URL = f"https://github.com/{CANONICAL_GITHUB_OWNER}/Noesis"
NOESIS_REPOSITORY_SLUG_RE = re.compile(
    r"github\.com/(?P<owner>[A-Za-z0-9][A-Za-z0-9-]*)/Noesis(?![A-Za-z0-9_.-])"
)
IDENTITY_FILE_REQUIREMENTS = {
    Path("README.md"): (CANONICAL_REPOSITORY_URL,),
    Path("CITATION.cff"): (CANONICAL_REPOSITORY_URL,),
    Path("MAINTAINERS.md"): (
        f"[{CANONICAL_OWNER_HANDLE}](https://github.com/{CANONICAL_GITHUB_OWNER})",
    ),
    Path(".github/ISSUE_TEMPLATE/config.yml"): (
        f"{CANONICAL_REPOSITORY_URL}/security/advisories/new",
    ),
}


def _is_ignored(path: Path, root: Path) -> bool:
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        return True
    return any(part in IGNORED_DIRECTORY_NAMES for part in parts)


def _is_nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_valid_id(value: object) -> bool:
    if not isinstance(value, str):
        return False
    match = ID_RE.fullmatch(value)
    if match is None:
        return False
    try:
        datetime.strptime(match.group("date"), "%Y%m%d")
    except ValueError:
        return False
    return True


def _validate_schema_files(root: Path, issues: list[str]) -> None:
    for relative_path in SCHEMA_FILES:
        path = root / relative_path
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            issues.append(f"missing schema: {relative_path.as_posix()}")
            continue
        except json.JSONDecodeError as exc:
            issues.append(
                f"invalid schema JSON in {relative_path.as_posix()}: "
                f"line {exc.lineno}, column {exc.colno}"
            )
            continue
        if not isinstance(schema, dict):
            issues.append(f"schema must be an object: {relative_path.as_posix()}")
            continue
        for field in ("$schema", "$id", "title", "type"):
            if not _is_nonempty_string(schema.get(field)):
                issues.append(f"schema {relative_path.as_posix()} has invalid {field}")


def _load_registry(root: Path, issues: list[str]) -> dict[str, Any] | None:
    path = root / REGISTRY_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        issues.append(f"missing registry: {REGISTRY_PATH.as_posix()}")
        return None
    except json.JSONDecodeError as exc:
        issues.append(
            f"invalid registry JSON: line {exc.lineno}, column {exc.colno}"
        )
        return None

    if not isinstance(data, dict):
        issues.append("registry must be a JSON object")
        return None
    return data


def _validate_string_id_list(
    value: object,
    *,
    location: str,
    issues: list[str],
    allow_empty: bool = True,
) -> list[str]:
    if not isinstance(value, list):
        issues.append(f"{location} must be an array")
        return []
    if not value and not allow_empty:
        issues.append(f"{location} must contain at least one ID")

    result: list[str] = []
    for index, item in enumerate(value):
        if not _is_valid_id(item):
            issues.append(f"{location}[{index}] is not a valid ID")
            continue
        assert isinstance(item, str)
        result.append(item)
    if len(result) != len(set(result)):
        issues.append(f"{location} contains duplicate IDs")
    return result


def _allowed_path_roots(kind: str, status: object) -> tuple[str, ...]:
    if kind == "source_review":
        return ("quarantine",) if status == "quarantined" else ("research",)
    if kind == "candidate":
        if status == "quarantined":
            return ("quarantine",)
        if status in {"accepted", "promoted"}:
            return ("skills",)
        if status == "retired":
            return ("legacy",)
        return ("research",)
    if kind == "evaluation":
        return ("evals",)
    if kind == "decision":
        return ("registry/decisions",)
    return ()


def _validate_record_path(
    root: Path,
    value: object,
    *,
    kind: str,
    status: object,
    location: str,
    issues: list[str],
) -> str | None:
    if not _is_nonempty_string(value):
        issues.append(f"{location} must be a non-empty string")
        return None
    assert isinstance(value, str)
    if "\\" in value or value.startswith("/"):
        issues.append(f"{location} must be a repository-relative POSIX path")
        return None

    pure_path = PurePosixPath(value)
    if pure_path.as_posix() != value or any(part in {"", ".", ".."} for part in pure_path.parts):
        issues.append(f"{location} is not a normalized repository-relative path")
        return None
    if "templates" in pure_path.parts:
        issues.append(f"{location} must not register a template")

    expected_roots = _allowed_path_roots(kind, status)
    path_text = pure_path.as_posix()
    if expected_roots and not any(
        path_text == expected or path_text.startswith(f"{expected}/") for expected in expected_roots
    ):
        issues.append(
            f"{location} must be under {', '.join(expected_roots)} for {kind} status {status}"
        )

    absolute_path = (root / Path(*pure_path.parts)).resolve()
    try:
        absolute_path.relative_to(root.resolve())
    except ValueError:
        issues.append(f"{location} resolves outside the repository")
        return path_text
    if not absolute_path.is_file():
        issues.append(f"{location} does not point to an existing file: {path_text}")
    return path_text


def _validate_record_marker(
    root: Path,
    path_value: str | None,
    identifier: object,
    *,
    location: str,
    issues: list[str],
) -> None:
    if path_value is None or not _is_valid_id(identifier):
        return
    assert isinstance(identifier, str)
    artifact_path = root / Path(*PurePosixPath(path_value).parts)
    if not artifact_path.is_file():
        return
    try:
        content = artifact_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        issues.append(f"{location} must point to a UTF-8 text artifact")
        return
    markers = RECORD_ID_MARKER_RE.findall(content)
    if markers != [identifier]:
        issues.append(
            f"{location} artifact must contain exactly one record marker for {identifier}"
        )


def _validate_source_record(record: dict[str, Any], location: str, issues: list[str]) -> None:
    source = record.get("source")
    if not isinstance(source, dict):
        issues.append(f"{location}.source must be an object")
    else:
        expected_fields = {"url", "revision", "author", "license", "content_sha256"}
        missing = expected_fields - source.keys()
        unknown = source.keys() - expected_fields
        if missing:
            issues.append(f"{location}.source is missing fields: {', '.join(sorted(missing))}")
        if unknown:
            issues.append(f"{location}.source has unknown fields: {', '.join(sorted(unknown))}")

        source_url = source.get("url")
        if not _is_nonempty_string(source_url):
            issues.append(f"{location}.source.url must be a non-empty URL")
        else:
            parsed_url = urlsplit(str(source_url))
            if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
                issues.append(f"{location}.source.url must be an absolute HTTP(S) URL")
            if parsed_url.username or parsed_url.password:
                issues.append(f"{location}.source.url must not contain credentials")

        for field in ("revision", "author", "license"):
            if not _is_nonempty_string(source.get(field)):
                issues.append(f"{location}.source.{field} must be a non-empty string")

        digest = source.get("content_sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            issues.append(f"{location}.source.content_sha256 must be 64 lowercase hex characters")

    evaluation_state = record.get("evaluation_state")
    if evaluation_state not in EVALUATION_STATES:
        issues.append(
            f"{location}.evaluation_state must be one of: {', '.join(sorted(EVALUATION_STATES))}"
        )


def _validate_registry(root: Path, registry: dict[str, Any], issues: list[str]) -> None:
    expected_top_fields = {"$schema", "schema_version", "records"}
    missing_top_fields = expected_top_fields - registry.keys()
    unknown_top_fields = registry.keys() - expected_top_fields
    if missing_top_fields:
        issues.append(f"registry is missing fields: {', '.join(sorted(missing_top_fields))}")
    if unknown_top_fields:
        issues.append(f"registry has unknown fields: {', '.join(sorted(unknown_top_fields))}")
    if registry.get("$schema") != SCHEMA_REFERENCE:
        issues.append(f"registry $schema must be {SCHEMA_REFERENCE}")
    if registry.get("schema_version") != SCHEMA_VERSION:
        issues.append(f"registry schema_version must be {SCHEMA_VERSION}")

    records = registry.get("records")
    if not isinstance(records, list):
        issues.append("registry records must be an array")
        return

    records_by_id: dict[str, dict[str, Any]] = {}
    record_locations_by_id: dict[str, str] = {}
    paths_by_value: dict[str, str] = {}
    references: list[tuple[str, str, str | None]] = []

    for index, record in enumerate(records):
        location = f"records[{index}]"
        if not isinstance(record, dict):
            issues.append(f"{location} must be an object")
            continue

        kind = record.get("kind")
        if kind not in KIND_PREFIX:
            issues.append(f"{location}.kind must be one of: {', '.join(sorted(KIND_PREFIX))}")
            kind = ""

        required_fields = COMMON_REQUIRED_FIELDS | KIND_REQUIRED_FIELDS.get(kind, set())
        missing_fields = required_fields - record.keys()
        if missing_fields:
            issues.append(f"{location} is missing fields: {', '.join(sorted(missing_fields))}")
        allowed_fields = KIND_ALLOWED_FIELDS.get(kind, COMMON_REQUIRED_FIELDS | {"related_ids"})
        unknown_fields = record.keys() - allowed_fields
        if unknown_fields:
            issues.append(f"{location} has unknown fields: {', '.join(sorted(unknown_fields))}")

        identifier = record.get("id")
        if not _is_valid_id(identifier):
            issues.append(f"{location}.id is not a valid Noesis ID")
        else:
            expected_prefix = KIND_PREFIX.get(kind)
            if expected_prefix and not identifier.startswith(f"{expected_prefix}-"):
                issues.append(f"{location}.id prefix does not match kind {kind}")
            if identifier in records_by_id:
                issues.append(
                    f"duplicate ID {identifier} in {record_locations_by_id[identifier]} and {location}"
                )
            else:
                records_by_id[identifier] = record
                record_locations_by_id[identifier] = location

        if not _is_nonempty_string(record.get("title")):
            issues.append(f"{location}.title must be a non-empty string")

        status = record.get("status")
        if kind and status not in STATUSES[kind]:
            issues.append(
                f"{location}.status must be one of: {', '.join(sorted(STATUSES[kind]))}"
            )

        path_value = _validate_record_path(
            root,
            record.get("path"),
            kind=kind,
            status=status,
            location=f"{location}.path",
            issues=issues,
        )
        _validate_record_marker(
            root,
            path_value,
            identifier,
            location=f"{location}.path",
            issues=issues,
        )
        if path_value is not None:
            if path_value in paths_by_value:
                issues.append(
                    f"duplicate registry path {path_value} in {paths_by_value[path_value]} and {location}"
                )
            else:
                paths_by_value[path_value] = location

        related_ids = record.get("related_ids", [])
        for target in _validate_string_id_list(
            related_ids, location=f"{location}.related_ids", issues=issues
        ):
            references.append((f"{location}.related_ids", target, None))
            if identifier == target:
                issues.append(f"{location}.related_ids must not reference itself")

        if kind == "source_review":
            _validate_source_record(record, location, issues)
        elif kind == "candidate":
            for target in _validate_string_id_list(
                record.get("source_ids"), location=f"{location}.source_ids", issues=issues
            ):
                references.append((f"{location}.source_ids", target, "source_review"))
        elif kind == "evaluation":
            candidate_id = record.get("candidate_id")
            if not _is_valid_id(candidate_id):
                issues.append(f"{location}.candidate_id is not a valid ID")
            else:
                references.append((f"{location}.candidate_id", candidate_id, "candidate"))
        elif kind == "decision":
            for target in _validate_string_id_list(
                record.get("subject_ids"),
                location=f"{location}.subject_ids",
                issues=issues,
                allow_empty=False,
            ):
                references.append((f"{location}.subject_ids", target, None))
            if record.get("outcome") not in DECISION_OUTCOMES:
                issues.append(
                    f"{location}.outcome must be one of: {', '.join(sorted(DECISION_OUTCOMES))}"
                )

    for location, target, expected_kind in references:
        target_record = records_by_id.get(target)
        if target_record is None:
            issues.append(f"{location} references unknown ID {target}")
        elif expected_kind is not None and target_record.get("kind") != expected_kind:
            issues.append(f"{location} must reference a {expected_kind} record: {target}")

    passed_evaluations: set[str] = set()
    accepted_decisions: dict[str, set[str]] = {}
    for record in records:
        if not isinstance(record, dict):
            continue
        if record.get("kind") == "evaluation" and record.get("status") == "passed":
            candidate_id = record.get("candidate_id")
            if isinstance(candidate_id, str):
                passed_evaluations.add(candidate_id)
        if record.get("kind") == "decision" and record.get("status") == "accepted":
            outcome = record.get("outcome")
            subject_ids = record.get("subject_ids")
            if isinstance(outcome, str) and isinstance(subject_ids, list):
                for subject_id in subject_ids:
                    if isinstance(subject_id, str):
                        accepted_decisions.setdefault(subject_id, set()).add(outcome)

    for index, record in enumerate(records):
        if not isinstance(record, dict) or record.get("kind") != "candidate":
            continue
        identifier = record.get("id")
        status = record.get("status")
        if not isinstance(identifier, str) or not _is_valid_id(identifier):
            continue
        location = f"records[{index}] candidate {identifier}"
        if status in {"accepted", "promoted"}:
            if identifier not in passed_evaluations:
                issues.append(f"{location} with status {status} requires a passed evaluation")
            required_outcome = "promote" if status == "promoted" else "accept"
            if required_outcome not in accepted_decisions.get(identifier, set()):
                issues.append(
                    f"{location} with status {status} requires an accepted "
                    f"{required_outcome} decision"
                )
        elif status == "retired" and "retire" not in accepted_decisions.get(identifier, set()):
            issues.append(f"{location} with status retired requires an accepted retire decision")


def _without_fenced_code(markdown: str) -> str:
    visible_lines: list[str] = []
    fence: str | None = None
    for line in markdown.splitlines():
        stripped = line.lstrip()
        marker = "```" if stripped.startswith("```") else "~~~" if stripped.startswith("~~~") else None
        if marker is not None:
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            continue
        if fence is None:
            visible_lines.append(line)
    return "\n".join(visible_lines)


def _validate_markdown_links(root: Path, issues: list[str]) -> None:
    for markdown_path in sorted(root.rglob("*.md")):
        if _is_ignored(markdown_path, root) or not markdown_path.is_file():
            continue
        relative_markdown = markdown_path.relative_to(root).as_posix()
        content = _without_fenced_code(markdown_path.read_text(encoding="utf-8"))
        content = re.sub(r"`[^`\n]*`", "", content)
        for match in MARKDOWN_LINK_RE.finditer(content):
            target = match.group("target")
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or target.startswith("//"):
                continue

            decoded_path = unquote(parsed.path)
            if not decoded_path:
                continue
            if decoded_path.startswith("/"):
                candidate = root / decoded_path.lstrip("/")
            else:
                candidate = markdown_path.parent / decoded_path
            resolved = candidate.resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                issues.append(f"{relative_markdown} has an internal link outside the repository: {target}")
                continue
            if not resolved.exists():
                issues.append(f"{relative_markdown} has a broken internal link: {target}")


def _forbidden_filename_reason(path: Path) -> str | None:
    name = path.name.lower()
    suffix = path.suffix.lower()
    if name == ".env.example":
        return None
    if name == ".env" or name.startswith(".env.") or name == ".envrc":
        return "environment file"
    if "credential" in name:
        return "credential filename"
    if name.startswith("kubeconfig") or suffix in KEY_MATERIAL_SUFFIXES:
        return "key or kubeconfig material"
    if name in {"id_rsa", "id_ed25519", "auth.json"}:
        return "authentication material"
    if name.startswith("service-account") or name.startswith("service_account"):
        return "service-account material"
    if suffix == ".tfstate" or ".tfstate." in name:
        return "Terraform state"
    if suffix in SENSITIVE_DATA_SUFFIXES and SENSITIVE_NAME_RE.search(name):
        return "secret-bearing filename"
    return None


def _validate_forbidden_filenames(root: Path, issues: list[str]) -> None:
    for path in sorted(root.rglob("*")):
        if _is_ignored(path, root) or not path.is_file():
            continue
        reason = _forbidden_filename_reason(path)
        if reason is not None:
            issues.append(f"forbidden filename ({reason}): {path.relative_to(root).as_posix()}")


def _validate_workflow_action_pins(root: Path, issues: list[str]) -> None:
    workflows = root / ".github/workflows"
    if not workflows.is_dir():
        return
    for workflow_path in sorted((*workflows.glob("*.yml"), *workflows.glob("*.yaml"))):
        content = workflow_path.read_text(encoding="utf-8")
        for match in WORKFLOW_USES_RE.finditer(content):
            reference = match.group("reference")
            if reference.startswith("./") or reference.startswith("docker://"):
                continue
            if not PINNED_ACTION_RE.fullmatch(reference):
                relative_path = workflow_path.relative_to(root).as_posix()
                issues.append(
                    f"{relative_path} uses an action not pinned to a full commit SHA: {reference}"
                )


def _validate_repository_identity(root: Path, issues: list[str]) -> None:
    for relative_path, required_values in IDENTITY_FILE_REQUIREMENTS.items():
        path = root / relative_path
        try:
            content = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            issues.append(f"missing repository identity file: {relative_path.as_posix()}")
            continue

        stale_owners = sorted(
            {
                match.group("owner")
                for match in NOESIS_REPOSITORY_SLUG_RE.finditer(content)
                if match.group("owner") != CANONICAL_GITHUB_OWNER
            }
        )
        for owner in stale_owners:
            issues.append(
                f"{relative_path.as_posix()} contains stale Noesis repository slug: "
                f"{owner}/Noesis"
            )
        for required_value in required_values:
            if required_value not in content:
                issues.append(
                    f"{relative_path.as_posix()} is missing canonical repository identity: "
                    f"{required_value}"
                )

    codeowners_path = root / ".github/CODEOWNERS"
    try:
        codeowners = codeowners_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        issues.append("missing repository identity file: .github/CODEOWNERS")
        return

    for line_number, line in enumerate(codeowners.splitlines(), start=1):
        rule = line.strip()
        if not rule or rule.startswith("#"):
            continue
        owners = rule.split()[1:]
        if CANONICAL_OWNER_HANDLE not in owners:
            issues.append(
                ".github/CODEOWNERS rule on line "
                f"{line_number} must include {CANONICAL_OWNER_HANDLE}"
            )


def validate_repository(root: Path) -> list[str]:
    """Return deterministic validation issues for *root*."""

    root = root.resolve()
    issues: list[str] = []
    _validate_schema_files(root, issues)
    registry = _load_registry(root, issues)
    if registry is not None:
        _validate_registry(root, registry, issues)
    _validate_markdown_links(root, issues)
    _validate_forbidden_filenames(root, issues)
    _validate_workflow_action_pins(root, issues)
    _validate_repository_identity(root, issues)
    try:
        if not catalog_is_current(root):
            issues.append("registry catalog is stale; run python3 scripts/generate_catalog.py")
    except CatalogError as exc:
        issues.append(f"registry catalog cannot be checked: {exc}")
    return issues


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])
    issues = validate_repository(args.root)
    if issues:
        for issue in issues:
            print(f"ERROR: {issue}", file=sys.stderr)
        print(f"Noesis validation failed with {len(issues)} issue(s).", file=sys.stderr)
        return 1
    print("Noesis repository validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
