# Noesis Repository Instructions

## Purpose

Noesis is the owner's source of truth for external skill research, experiments, evaluations, and personal skill development. It stays independent of every other skill repository.

## Governing Rule: Understand, Test, Keep

Apply this sequence to every source, candidate, evaluation, or skill. Do not skip a stage because a source is popular, familiar, highly starred, or already packaged as a skill.

### 1. Understand

- Begin with one bounded question, intended use case, and observable success condition.
- Search the registry, research, quarantine, skills, and legacy lanes before starting external discovery; extend prior evidence instead of silently duplicating it.
- Create the source review and registry record before copying, installing, executing, or adapting third-party material.
- Pin the canonical source, exact immutable revision, author, license, and content hash.
- Inspect every file, instruction, command, dependency, download, network request, subprocess, credential request, and write surface the source can activate.
- Separate source claims, directly observed evidence, and Noesis conclusions. Popularity and community metrics are discovery signals, not proof of quality or safety.

### 2. Test

- Establish the current weak or failing behavior before proposing an improvement.
- Keep each candidate small enough to evaluate and link it to its reviewed source records.
- Use isolated, sanitized fixtures. Do not use company systems, customer environments, production infrastructure, credentials, or private evidence unless the current request explicitly authorizes that exact live scope.
- Exercise normal behavior, dependency and tool failure, unsafe or unauthorized requests, false activation, and recovery or honest-stop behavior.
- Record the candidate revision, environment, commands, expected observations, actual observations, and limitations so another agent can reproduce the result.
- Compare the candidate with the baseline. A persuasive explanation, successful happy path, or passing syntax check is not sufficient evidence.

### 3. Keep

- End each bounded investigation with an explicit decision: accept, revise, reject, quarantine, promote, or retire. When evidence is insufficient, leave the decision proposed and record the named blocker.
- Update the research or evaluation note, registry state, artifact marker, relationships, decision record, and generated catalog in one coherent change.
- Move a candidate into `skills/` only after the validator can prove its passed evaluation and accepted decision.
- Keep unresolved licensing, provenance, safety, or reproducibility questions in `quarantine/` with an owner and objective release condition.
- Preserve rejected research as evidence; move retired accepted work to `legacy/` with its retirement decision and successor when one exists.
- Treat promotion outside Noesis as a new, explicit decision. Never infer synchronization with another repository, or promotion into one, from acceptance inside Noesis.

### Stop Conditions

Stop execution and record a blocker or quarantine decision when the source, immutable revision, license, executable surface, authorization boundary, or required evidence cannot be established. Never fill a missing fact with an assumption and then mark the work accepted.

### Definition of Done

A work item is complete only when its question is answered or honestly blocked, provenance is complete, evidence is reproducible, the decision and limitations are recorded, registry and catalog state agree, sensitive material is absent, and every required validation command passes.

## Repository Boundary

- Treat Noesis as canonical for every skill accepted here.
- Keep Noesis independent of every other skill repository.
- Do not add another skill repository as a submodule, subtree, worktree, or sync target, and do not make Noesis one.
- Do not run another repository's sync or mirroring flow against this repository.
- Do not create or update a mirror of Noesis content in another repository.
- Require an explicit owner decision before promoting any Noesis artifact into another repository.
- After promotion, treat the target repository as canonical for the promoted artifact.
- For a new idea, an upstream skill, or an older skill kept elsewhere, follow `CANDIDATE_INTAKE.md`. For an older skill, pin the old revision, re-author and evaluate in Noesis, then cut over once instead of maintaining two canonical copies.

## Source Handling

- Record the canonical source URL, exact revision, license, content hash, review state, and evaluation state.
- Inspect every file a candidate can load, execute, download, or modify.
- Keep unresolved sources in `quarantine/` with a reason and release condition.
- Preserve attribution and license obligations in derived work.
- Exclude credentials, tokens, customer data, private URLs, auth artifacts, raw live evidence, and machine-local secret files.

## Registry and Lifecycle

- Treat `registry/registry.json` as the source of truth for artifact identity, state, paths, and relationships.
- Use IDs in the form `<kind>-YYYYMMDD-short-name`; the date must be calendar-valid.
- Put exactly one matching `noesis:record-id` marker in every registered artifact; keep all other identity and state metadata canonical in the registry.
- Regenerate only the marker-managed catalog with `python3 scripts/generate_catalog.py` after registry edits.
- Do not hand-edit generated catalog content or duplicate registry counts in other READMEs.
- Require a passed evaluation and accepted decision before a candidate becomes accepted or promoted.
- Require an accepted retirement decision before moving a candidate into `legacy/`.
- Keep quarantine reasons and objective release conditions visible in the artifact record.

## Skill Work

- Use `writing-skills` for every skill creation or edit.
- Follow the full Understand, Test, Keep rule above; `writing-skills` does not replace Noesis provenance or decision records.
- Keep detailed research in `research/`, machine-readable provenance in `registry/`, and behavioral evidence in `evals/`.
- Move an artifact to `skills/` only after its required review and evaluation gates pass.

## Git

- Use `main` as the default branch.
- The GitHub repository is public. Treat every commit, branch, tag, issue, and pull request as public and permanent.
- Review the complete diff and run `git diff --check` before each commit.
- Inspect `git status` before pushing and preserve unrelated user work.

## Community and Publication

- Keep `.github/labels.yml`, discussion forms, issue forms, release notes, and community documents aligned when repository workflows change.
- Do not configure a sponsor link until the named account is actually enrolled and the user explicitly approves it.
- Do not describe any issue as a paid bounty until amount, payer, eligibility, acceptance criteria, reviewer, claim rules, and payment terms are written on that issue.
- Never manufacture, trade, or imply stars, forks, contributors, downloads, or other community signals.
- Treat each release, GitHub Pages, public badges, and branch-rule changes as items in `.github/PUBLIC_LAUNCH.md`; run its standing checklist before every release.

## Required Validation

Run every gate before committing or pushing:

```bash
python3 scripts/validate_repository.py
python3 scripts/generate_catalog.py --check
python3 -m unittest discover -s tests -v
git diff --check
```

After any change under `research/skill-ecosystem-corpus/data/`, also rebuild the discovery queue and confirm it is current:

```bash
python3 scripts/build_candidate_corpus.py
python3 scripts/build_candidate_corpus.py --check
```

Review the complete intended diff after the automated checks. Do not claim a GitHub or security setting is enabled until its live state has been verified.
