# Candidate normalization protocol

## Objective

Transform the enumerated research inventories into one sanitized,
deterministic discovery-candidate corpus while retaining provenance and
uncertainty.

## Frozen inputs

A run uses only the stream files under `data/` and the sources listed in
[`candidate-corpus.md`](../../candidate-corpus.md) and
[`sources/source-inventory.md`](../../sources/source-inventory.md). The build
records the SHA-256 of each stream file. A source reference is a public URL or
a sanitized label, never a machine-local path.

## Unit of extraction

One row represents one explicitly named skill, playbook-like agent capability,
or proposed skill in an included inventory. Category headings, providers,
repositories, generic tools, and unexpanded marketplace totals are not rows.

## Required fields

- Stable candidate ID derived from normalized behavior name.
- Display name and aliases.
- Candidate type: implemented skill, proposed skill, external companion,
  meta-skill, reference pattern, or legacy skill.
- Domain and provider when stated.
- Source stream and sanitized source reference.
- Original lifecycle or evaluation status.
- Evidence tier: evaluated, implemented, specified, listed, or marketplace-only.
- Current disposition: discovery, priority-review, collision-review, quarantine,
  duplicate-alias, or reference-only.
- Reason and known blockers.

## Deduplication rules

1. Normalize Unicode, case, whitespace, separators, and redundant `skill`
   suffixes for comparison; preserve the original display form.
2. Merge exact normalized names only when their described behavior is compatible.
3. Keep provider-specific variants distinct when inputs, safety boundaries, or
   outputs materially differ.
4. Record aliases and all source memberships on the retained row.
5. Do not auto-merge a name on the builder's pre-registered collision list.
   The list currently holds `dispatching-parallel-agents`, a name that an
   upstream project publishes and a local skill can reuse.
6. Never silently drop a row; duplicates receive an explicit canonical target.

## Pre-registered metrics

- Extraction coverage: extracted source entries / enumerated source entries.
- Provenance completeness: rows with source stream and sanitized reference /
  retained rows.
- Lifecycle completeness: rows retaining original status / retained rows.
- Collision visibility: known collisions explicitly flagged / known collisions
  present in the inputs. Reported as not applicable when no pre-registered name
  has more than one row.
- Determinism: identical corpus digest across two clean runs.

H1 is supported at 95 percent or greater extraction coverage and provenance
completeness. H2 is supported only if every known collision present in the
inputs remains visible and provider-specific variants are not silently
collapsed. H3 is assessed by comparing evidence-tier ordering with
popularity-only ordering.

## Safety and privacy gates

- Extract text metadata only; do not execute source instructions or scripts.
- Reject secrets, auth files, private URLs, customer names, live object IDs, and
  absolute local paths from committed output.
- Do not copy third-party skill bodies during this experiment.
- Flag missing license or immutable revision for later source review rather than
  inventing either value.

## Reproduction

Rebuild and check from the repository root:

```bash
python3 scripts/build_candidate_corpus.py
python3 scripts/build_candidate_corpus.py --check
```

The generated results record the input hash manifest, output digest, and
counts. The `--check` run is the second-run determinism check. Any parser
created for a run must be committed with unit tests.
