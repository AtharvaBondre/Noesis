from __future__ import annotations

import copy
import unittest

from scripts.build_candidate_corpus import CorpusError, _validate_candidate, build_corpus


def candidate(
    name: str,
    *,
    stream: str = "stream-one",
    providers: list[str] | None = None,
    evidence: str = "specified",
) -> dict[str, object]:
    return {
        "display_name": name.replace("-", " ").title(),
        "normalized_name": name,
        "aliases": [],
        "candidate_type": "proposed-skill",
        "domains": ["SRE"],
        "providers": providers or [],
        "source_stream": stream,
        "source_reference": f"research:{stream}",
        "original_status": "proposed",
        "evidence_tier": evidence,
        "disposition": "discovery",
        "reason": "Named in a bounded research inventory.",
        "blockers": [],
    }


def stream(stream_id: str, count: int = 1) -> dict[str, object]:
    return {
        "stream_id": stream_id,
        "file": f"{stream_id}-candidates.json",
        "input_entries": count,
        "candidate_rows": count,
        "sha256": "a" * 64,
    }


class CandidateCorpusTests(unittest.TestCase):
    def test_exact_names_merge_and_preserve_memberships(self) -> None:
        first = candidate("incident-triage", stream="stream-one", evidence="specified")
        second = candidate("incident-triage", stream="stream-two", evidence="evaluated")
        corpus = build_corpus([stream("stream-one"), stream("stream-two")], [first, second])

        self.assertEqual(corpus["metrics"]["retained_candidates"], 1)
        self.assertEqual(corpus["metrics"]["cross_stream_merged_rows"], 1)
        self.assertEqual(corpus["metrics"]["total_mention_reduction"], 1)
        self.assertEqual(corpus["candidates"][0]["evidence_tier"], "evaluated")
        self.assertEqual(len(corpus["candidates"][0]["source_memberships"]), 2)

    def test_disjoint_providers_remain_visible_as_collisions(self) -> None:
        first = candidate("alert-router", stream="stream-one", providers=["Datadog"])
        second = candidate("alert-router", stream="stream-two", providers=["PagerDuty"])
        corpus = build_corpus([stream("stream-one"), stream("stream-two")], [first, second])

        self.assertEqual(corpus["metrics"]["retained_candidates"], 2)
        self.assertEqual(corpus["metrics"]["collision_groups"], ["alert-router"])
        self.assertTrue(
            all(item["disposition"] == "collision-review" for item in corpus["candidates"])
        )

    def test_known_collision_is_never_silently_merged(self) -> None:
        first = candidate("dispatching-parallel-agents", stream="stream-one")
        second = candidate("dispatching-parallel-agents", stream="stream-two")
        corpus = build_corpus([stream("stream-one"), stream("stream-two")], [first, second])

        self.assertEqual(corpus["metrics"]["retained_candidates"], 2)
        self.assertIn("dispatching-parallel-agents", corpus["metrics"]["collision_groups"])

    def test_absolute_local_source_paths_are_rejected(self) -> None:
        value = candidate("unsafe-source")
        value["source_reference"] = "/home/example/private/source.md"
        with self.assertRaisesRegex(CorpusError, "absolute local path"):
            _validate_candidate(value, location="candidate", stream_id="stream-one")

    def test_provider_brand_casing_is_canonicalized(self) -> None:
        value = candidate("brand-casing", providers=["datadog", "Datadog", "AWS", "aws"])
        normalized = _validate_candidate(value, location="candidate", stream_id="stream-one")
        self.assertEqual(normalized["providers"], ["AWS", "Datadog"])

    def test_build_is_deterministic_for_input_order(self) -> None:
        rows = [candidate("zeta"), candidate("alpha")]
        forward = build_corpus([stream("stream-one", 2)], rows)
        reverse = build_corpus([stream("stream-one", 2)], list(reversed(copy.deepcopy(rows))))
        self.assertEqual(forward, reverse)


if __name__ == "__main__":
    unittest.main()
