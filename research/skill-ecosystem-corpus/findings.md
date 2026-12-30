# Research Findings

## Research Question

Which previously discovered skills should enter Noesis as traceable discovery
candidates, and how can they be deduplicated without implying acceptance?

## Current Understanding

Every skill and skill idea named in the survey belongs in the discovery queue.
Inclusion keeps the item for review. It is not a quality verdict. Formal source
review, immutable provenance, license review, behavioral evaluation, and an
accepted decision remain separate gates.

The strongest early distinction is between evidence types. An official upstream
skill, a maintainer's skill, a marketplace listing, and my own proposal are all
candidates, but they must not receive the same confidence.

## Key Results

These results describe the public stream, rebuilt on 2026-12-30.

- One source stream declared 29 entries. The build kept 29 normalized rows and
  29 discovery candidates.
- Each retained row has a source stream, a source reference, and its original
  status. 13 references are public URLs. 16 are the label for my own survey
  ideas, which have no upstream source yet.
- No two rows share a name, so the build merged nothing and flagged no
  collision.
- Evidence distribution is 11 implemented and 18 specified. No candidate is
  evaluated, listed, or marketplace-only.
- Disposition is 11 priority-review, 13 discovery, 3 quarantine, and 2
  reference-only. No candidate is accepted or installed.

## Patterns and Insights

- Directory size and repository popularity are discovery signals, not
  behavioral evidence.
- Official source ownership and current maintenance raise review priority but
  do not replace child-skill inspection.
- On 2026-07-15, MCP Market's Netmiko listing displayed 214,597 GitHub stars
  inherited from its parent repository. A star count on a marketplace page can
  describe the parent, not the skill.
- The three quarantined rows each have a concrete reason: a missing root
  license, unpinned remote instructions, or broad dependencies and remote
  assets.

## Lessons and Constraints

- Keep discovery candidates out of `skills/` until the normal Noesis gates pass.
- Do not migrate credential-bearing histories or private operational evidence.
- Preserve original status such as proposed, implemented, evaluated, blocked,
  or stale instead of flattening everything to one maturity label.

## Hypothesis outcomes

- **H1 supported on the public stream:** all 29 declared entries are
  represented, and each row keeps its stream, reference, and original status.
  That is above the pre-registered 95% threshold. This is corpus accounting,
  not a claim that each source is correct.
- **H2 not exercised by the public stream:** no two rows share a name, so the
  merge and collision rules had nothing to act on. Unit tests cover exact-name
  merging, provider conflicts, and the pre-registered collision name. Real
  overlap data is still needed.
- **H3 applied as a prioritization policy, not proven:** priority-review rows
  come from official or maintainer sources or from converged proposals, and
  quarantine follows license and safety findings. No row gained priority from
  popularity. This should be rechecked as child evaluations accumulate.

## Open Questions

- Which candidates have direct behavioral evidence rather than only a name or
  description?
- Which of my own ideas duplicate an upstream skill that already exists?
- How should alias-aware deduplication work once a second stream is added?

## Optimization Trajectory

The registered baseline was zero. The public rebuild represents every declared
entry with source, name, type, original status, evidence tier, and a
deterministic candidate identity, and reproduces the same payload digest under
`--check`.
