<!-- noesis:record-id: candidate-20260715-ai-sre-skill-corpus -->

# Candidate: agent skill discovery corpus

## Behavior to improve

Useful skills and skill ideas turn up in official repositories, maintainer
collections, directories, and marketplaces. The evidence is scattered. It mixes
working skills, proposals, reference patterns, duplicates, and popularity
claims.

Without a queue, one of two things goes wrong. I lose the discoveries, or I
treat a listed item as if it were already safe to use. Both make later skill
work less reliable.

## Proposed scope

Build one deduplicated discovery queue for the skills and skill ideas named in
the 2026-07-15 survey of public sources. Keep each name, source stream, provider
or domain, original status, and evidence level.

Every retained row is a Noesis **discovery candidate**. It can be picked for a
later source review. Its code is not copied, trusted, accepted, installed, or
moved into `skills/`.

### Included source stream

This repository holds one stream, `external-ecosystem`, with two kinds of rows:

1. Named skills from the public repositories, official documentation,
   directories, and marketplaces listed in
   [`sources/source-inventory.md`](sources/source-inventory.md). Each row's
   source reference is a public URL.
2. My own skill ideas written during that survey. Their source reference is the
   label `research:2026-07-15-external-ecosystem-survey`. They have no upstream
   source yet.

The first run on 2026-07-15 also read inputs that are not public. Those inputs
and the rows built from them are not in this repository. Every number below
describes the public stream only.

### Excluded payloads

- Credentials, auth artifacts, customer or company data, private URLs, and raw
  live evidence.
- Git histories, generated runtime copies, cache folders, and recovery secrets.
- Third-party code or instructions copied without a source-level license and
  safety review.
- Marketplace collections treated as accepted merely because they are large or
  highly ranked.

## Source lineage

This corpus normalizes an existing survey. It claims no authorship of the
skills it lists. External source observations record the canonical URL and the
date I checked it. A row needs an immutable revision and a license before it
advances to a formal source review.

## Risks

- Name-only deduplication can merge unrelated skills or split aliases.
- Parent-repository stars can be mistaken for skill-level adoption.
- A skill name may collide with an upstream project or with a skill already
  installed locally.
- Bulk discovery can create false confidence if `candidate` is confused with
  `accepted`.

The corpus therefore preserves aliases and source memberships, separates
observed evidence from conclusions, and uses explicit quarantine and collision
flags instead of silently dropping uncertain rows.

## Evaluation plan

The registered normalization experiment is
[`experiments/candidate-normalization/protocol.md`](experiments/candidate-normalization/protocol.md).
It measures source coverage, field completeness, deterministic deduplication,
collision visibility, and reproducibility from sanitized inputs. Results must
be recorded before this candidate can move beyond `draft`.

## Current result

The public rebuild on 2026-12-30 produced the generated
[`candidate-corpus.md`](results/candidate-corpus.md) and
[`candidate-corpus.json`](results/candidate-corpus.json):

- 29 enumerated entries in one stream, 29 normalized rows, and 29 retained
  discovery candidates. No two rows share a name, so nothing was merged.
- 11 candidates are implemented upstream skills and 18 are specified ideas or
  proposals. No candidate is evaluated.
- 11 are marked priority-review, 13 discovery, 3 quarantine, and 2
  reference-only.
- Each row keeps a source stream, a source reference, and its original status.
  13 references are public URLs and 16 are the survey label described above.
- The collision rules had nothing to act on in this data. Only the unit tests
  cover them.
- 0 accepted or installed skills; every row remains behind its source-review and
  evaluation gates.

The output was rebuilt and checked deterministically. Its payload digest is
recorded in the generated result rather than copied here.
