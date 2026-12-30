# Changelog

Notable project changes are recorded here. The project uses semantic versioning where it fits the nature of the change.

## [Unreleased]

## [0.2.0] - 2026-12-30

First public release.

### Changed

- Reduced the research corpus to entries from public sources and rebuilt the generated discovery queue from them.
- Moved a personal skill out of the repository, together with its research, evaluation, decision record, and runtime sync tool.
- Replaced the earlier intake plan with a short candidate intake procedure in `CANDIDATE_INTAKE.md`.
- Rewrote the README, the repository instructions, and the launch checklist for a public repository.
- Set `AtharvaBondre/Noesis` as the canonical repository. The validator now rejects a Noesis repository link with any other owner in the identity files, and checks code ownership and maintainer routing.
- The corpus builder reports known-collision visibility as not applicable when no pre-registered name has more than one input row.

### Added

- Shared Understand, Test, Keep workspace rules for evidence-backed skill work.
- A thin Claude Code adapter that loads the canonical repository instructions.
- A deterministic builder for the discovery-candidate corpus, with unit tests.

## [0.1.0] - 2026-07-15

### Added

- Initial research, registry, quarantine, skills, evaluation, and legacy lanes.
- Machine-readable provenance and review contracts with generated catalog tooling and artifact-to-registry identity checks.
- Lifecycle gates for dated IDs, passed evaluations, accepted decisions, and retirement records.
- Repository validation for links, sensitive filenames, catalog drift, and immutable GitHub Action pins, backed by 19 unit tests.
- Contribution, security, conduct, governance, support, roadmap, and licensing policies.
- GitHub issue and Discussion forms, pull request guidance, ownership, dependency updates, labels, release notes, and CI workflows.
- Explicit public-launch, funding, sponsor, and bounty boundaries without claiming any active program.
