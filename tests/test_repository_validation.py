from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.generate_catalog import (
    CATALOG_END,
    CATALOG_START,
    catalog_is_current,
    update_catalog,
)
from scripts.validate_repository import SCHEMA_FILES, validate_repository


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def valid_records() -> list[dict[str, object]]:
    return [
        {
            "id": "source-20260715-example",
            "kind": "source_review",
            "title": "Example source",
            "status": "reviewed",
            "path": "research/example/source-review.md",
            "source": {
                "url": "https://example.com/project",
                "revision": "0123456789abcdef",
                "author": "Example Authors",
                "license": "Apache-2.0",
                "content_sha256": "a" * 64,
            },
            "evaluation_state": "passed",
            "related_ids": [],
        },
        {
            "id": "candidate-20260715-example",
            "kind": "candidate",
            "title": "Example candidate",
            "status": "accepted",
            "path": "skills/example/SKILL.md",
            "source_ids": ["source-20260715-example"],
            "related_ids": [],
        },
        {
            "id": "evaluation-20260715-example",
            "kind": "evaluation",
            "title": "Example evaluation",
            "status": "passed",
            "path": "evals/example/evaluation.md",
            "candidate_id": "candidate-20260715-example",
            "related_ids": [],
        },
        {
            "id": "decision-20260715-example",
            "kind": "decision",
            "title": "Accept example candidate",
            "status": "accepted",
            "path": "registry/decisions/example.md",
            "subject_ids": ["candidate-20260715-example"],
            "outcome": "accept",
            "related_ids": ["evaluation-20260715-example"],
        },
    ]


class RepositoryFixture:
    def __init__(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        (self.root / "registry/schemas").mkdir(parents=True)
        for schema_path in SCHEMA_FILES:
            destination = self.root / schema_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT_ROOT / schema_path, destination)

        (self.root / "registry/README.md").write_text(
            "# Test registry\n\nManual introduction.\n\n"
            f"{CATALOG_START}\nplaceholder\n{CATALOG_END}\n\nManual footer.\n",
            encoding="utf-8",
        )
        identity_files = {
            "README.md": (
                "# Test repository\n\n"
                "https://github.com/AtharvaBondre/Noesis\n"
            ),
            "CITATION.cff": (
                'repository-code: "https://github.com/AtharvaBondre/Noesis"\n'
            ),
            "MAINTAINERS.md": (
                "# Maintainers\n\n"
                "[@AtharvaBondre](https://github.com/AtharvaBondre)\n"
            ),
            ".github/CODEOWNERS": "* @AtharvaBondre\n",
            ".github/ISSUE_TEMPLATE/config.yml": (
                "blank_issues_enabled: false\n"
                "contact_links:\n"
                "  - name: Security vulnerability\n"
                "    url: https://github.com/AtharvaBondre/Noesis/security/advisories/new\n"
            ),
        }
        for relative_path, content in identity_files.items():
            path = self.root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self.records = valid_records()
        self._write_artifacts()
        self.write_registry()
        update_catalog(self.root)

    def _write_artifacts(self) -> None:
        artifacts = {
            "research/example/source-review.md": (
                "<!-- noesis:record-id: source-20260715-example -->\n\n# Source review\n"
            ),
            "skills/example/SKILL.md": (
                "<!-- noesis:record-id: candidate-20260715-example -->\n\n# Example skill\n"
            ),
            "evals/example/evaluation.md": (
                "<!-- noesis:record-id: evaluation-20260715-example -->\n\n# Evaluation\n"
            ),
            "registry/decisions/example.md": (
                "<!-- noesis:record-id: decision-20260715-example -->\n\n"
                "# Decision\n\n[Accepted skill](../../skills/example/SKILL.md)\n"
            ),
        }
        for relative_path, content in artifacts.items():
            path = self.root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    def write_registry(self) -> None:
        registry = {
            "$schema": "schemas/registry.schema.json",
            "schema_version": "1.0.0",
            "records": self.records,
        }
        (self.root / "registry/registry.json").write_text(
            json.dumps(registry, indent=2) + "\n", encoding="utf-8"
        )

    def refresh(self) -> None:
        self.write_registry()
        update_catalog(self.root)

    def close(self) -> None:
        self.temporary_directory.cleanup()


class RepositoryValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = RepositoryFixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def assert_has_issue(self, text: str) -> None:
        issues = validate_repository(self.fixture.root)
        self.assertTrue(
            any(text in issue for issue in issues),
            msg=f"expected issue containing {text!r}; got {issues!r}",
        )

    def test_valid_pipeline_registry_passes(self) -> None:
        self.assertEqual(validate_repository(self.fixture.root), [])

    def test_required_registry_fields_are_enforced(self) -> None:
        del self.fixture.records[0]["title"]
        self.fixture.write_registry()
        self.assert_has_issue("missing fields: title")

    def test_id_format_and_kind_prefix_are_enforced(self) -> None:
        self.fixture.records[0]["id"] = "candidate-Wrong_ID"
        self.fixture.write_registry()
        self.assert_has_issue("not a valid Noesis ID")

    def test_id_dates_must_be_real_calendar_dates(self) -> None:
        self.fixture.records[0]["id"] = "source-20260230-example"
        self.fixture.write_registry()
        self.assert_has_issue("not a valid Noesis ID")

    def test_duplicate_ids_are_rejected(self) -> None:
        duplicate = copy.deepcopy(self.fixture.records[0])
        duplicate["path"] = "research/example/duplicate.md"
        (self.fixture.root / "research/example/duplicate.md").write_text(
            "<!-- noesis:record-id: source-20260715-example -->\n\n# Duplicate\n",
            encoding="utf-8",
        )
        self.fixture.records.append(duplicate)
        self.fixture.refresh()
        self.assert_has_issue("duplicate ID source-20260715-example")

    def test_paths_must_be_normalized_and_inside_the_repository(self) -> None:
        self.fixture.records[0]["path"] = "../outside.md"
        self.fixture.write_registry()
        self.assert_has_issue("normalized repository-relative path")

    def test_statuses_are_kind_specific(self) -> None:
        self.fixture.records[2]["status"] = "accepted"
        self.fixture.refresh()
        self.assert_has_issue("records[2].status must be one of")

    def test_unknown_relationship_ids_are_rejected(self) -> None:
        self.fixture.records[1]["source_ids"] = ["source-20260715-missing"]
        self.fixture.refresh()
        self.assert_has_issue("references unknown ID source-20260715-missing")

    def test_accepted_candidate_requires_a_passed_evaluation(self) -> None:
        self.fixture.records[2]["status"] = "failed"
        self.fixture.refresh()
        self.assert_has_issue("status accepted requires a passed evaluation")

    def test_accepted_candidate_requires_an_accepted_accept_decision(self) -> None:
        self.fixture.records[3]["status"] = "proposed"
        self.fixture.refresh()
        self.assert_has_issue("status accepted requires an accepted accept decision")

    def test_promoted_candidate_requires_an_accepted_promote_decision(self) -> None:
        self.fixture.records[1]["status"] = "promoted"
        self.fixture.refresh()
        self.assert_has_issue("status promoted requires an accepted promote decision")

        self.fixture.records[3]["outcome"] = "promote"
        self.fixture.refresh()
        self.assertEqual(validate_repository(self.fixture.root), [])

    def test_retired_candidate_requires_an_accepted_retire_decision(self) -> None:
        legacy_path = self.fixture.root / "legacy/example/SKILL.md"
        legacy_path.parent.mkdir(parents=True)
        legacy_path.write_text(
            "<!-- noesis:record-id: candidate-20260715-example -->\n\n# Retired example\n",
            encoding="utf-8",
        )
        self.fixture.records[1]["status"] = "retired"
        self.fixture.records[1]["path"] = "legacy/example/SKILL.md"
        self.fixture.refresh()
        self.assert_has_issue("status retired requires an accepted retire decision")

        self.fixture.records[3]["outcome"] = "retire"
        self.fixture.refresh()
        self.assertEqual(validate_repository(self.fixture.root), [])

    def test_broken_internal_markdown_links_are_rejected(self) -> None:
        (self.fixture.root / "research/example/source-review.md").write_text(
            "<!-- noesis:record-id: source-20260715-example -->\n\n"
            "# Source review\n\n[Missing](missing-note.md)\n",
            encoding="utf-8",
        )
        self.assert_has_issue("broken internal link: missing-note.md")

    def test_registry_path_requires_a_matching_record_marker(self) -> None:
        (self.fixture.root / "research/example/source-review.md").write_text(
            "<!-- noesis:record-id: source-20260715-wrong -->\n\n# Source review\n",
            encoding="utf-8",
        )
        self.assert_has_issue("exactly one record marker for source-20260715-example")

    def test_forbidden_secret_filenames_are_rejected(self) -> None:
        (self.fixture.root / "credentials.json").write_text("{}\n", encoding="utf-8")
        self.assert_has_issue("forbidden filename")

    def test_external_actions_must_be_pinned_to_a_commit(self) -> None:
        workflow_path = self.fixture.root / ".github/workflows/test.yml"
        workflow_path.parent.mkdir(parents=True)
        workflow_path.write_text(
            "jobs:\n  test:\n    steps:\n      - uses: actions/checkout@v4\n",
            encoding="utf-8",
        )
        self.assert_has_issue("action not pinned to a full commit SHA")

    def test_codeowners_must_route_to_canonical_owner(self) -> None:
        (self.fixture.root / ".github/CODEOWNERS").write_text(
            "* @example-user\n",
            encoding="utf-8",
        )
        self.assert_has_issue("must include @AtharvaBondre")

    def test_maintainer_must_match_canonical_owner(self) -> None:
        (self.fixture.root / "MAINTAINERS.md").write_text(
            "# Maintainers\n\n"
            "[@example-user](https://github.com/example-user)\n",
            encoding="utf-8",
        )
        self.assert_has_issue("missing canonical repository identity")

    def test_operational_identity_files_reject_stale_repository_slug(self) -> None:
        (self.fixture.root / "README.md").write_text(
            "# Test repository\n\n"
            "https://github.com/example-owner/Noesis\n",
            encoding="utf-8",
        )
        self.assert_has_issue("contains stale Noesis repository slug")

    def test_catalog_parity_is_enforced(self) -> None:
        self.fixture.records[0]["title"] = "Changed title"
        self.fixture.write_registry()
        self.assertFalse(catalog_is_current(self.fixture.root))
        self.assert_has_issue("registry catalog is stale")

    def test_catalog_generation_preserves_unmanaged_text(self) -> None:
        readme_path = self.fixture.root / "registry/README.md"
        self.fixture.records[0]["title"] = "Changed title"
        self.fixture.write_registry()
        update_catalog(self.fixture.root)
        generated = readme_path.read_text(encoding="utf-8")
        self.assertIn("Manual introduction.", generated)
        self.assertIn("Manual footer.", generated)
        self.assertIn("Changed title", generated)
        self.assertEqual(generated.count(CATALOG_START), 1)
        self.assertEqual(generated.count(CATALOG_END), 1)


class SchemaContractTests(unittest.TestCase):
    def test_all_repository_schemas_are_valid_json_objects(self) -> None:
        for relative_path in SCHEMA_FILES:
            with self.subTest(schema=relative_path.as_posix()):
                schema = json.loads((PROJECT_ROOT / relative_path).read_text(encoding="utf-8"))
                self.assertIsInstance(schema, dict)
                self.assertEqual(schema["type"], "object")


if __name__ == "__main__":
    unittest.main()
