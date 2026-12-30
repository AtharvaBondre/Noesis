# Public Launch Record and Checklist

Noesis is public. The repository owner approved publication of `AtharvaBondre/Noesis` on 30 December 2026, starting with release 0.2.0.

This file has two parts: the record of that launch, and the checklist to run before each later release. Finished files, an MIT license, or a release tag do not replace a check below.

## Launch record: 0.2.0, 30 December 2026

Done before publication:

- The repository owner approved publication on 30 December 2026.
- Public scope: the method, the tooling, the community files, and a queue of candidates from public sources.
- The research corpus was reduced to entries from public sources, and the discovery queue was rebuilt from them with `scripts/build_candidate_corpus.py`.
- A personal skill was moved out of the repository, together with its research, evaluation, decision record, and runtime sync tool.
- `scripts/validate_repository.py`, `scripts/generate_catalog.py --check`, and `scripts/build_candidate_corpus.py --check` passed on the release tree. The unit tests run in CI.
- Funding and bounties: none active.

To confirm on GitHub after the first push. Each item needs a live check, so none is marked done here:

- [ ] Both workflows pass on `main`.
- [ ] Private vulnerability reporting is enabled and the **Report a vulnerability** route opens.
- [ ] Branch rules protect `main`: required pull requests, required validation checks, no force-push or deletion, and an explicit bypass policy.
- [ ] The labels in `.github/labels.yml` exist, because the issue forms and Dependabot apply them.
- [ ] If Discussions are enabled, the category slugs `general`, `ideas`, `q-a`, and `show-and-tell` exist so their forms load.
- [ ] The repository description, topics, and website link are accurate.

## Checklist for each release

### Decision and scope

- [ ] Record the release version, the approver, and what the release adds.
- [ ] Confirm the release does not add Noesis to any external synchronization flow.
- [ ] Decide which research, quarantine, evaluation, and legacy material is intentionally public; remove material that is not approved.
- [ ] Review the matching changelog entry and citation metadata.

### Privacy and security

- [ ] Scan the complete Git history, branches, tags, large files, and current tree for credentials, tokens, private URLs, customer data, auth artifacts, and raw live evidence. Record the scanner and version used.
- [ ] Review generated files, media metadata, commit messages, contributor identities, and deleted history for private information that a working-tree scan can miss.
- [ ] Review executable content, dependencies, and GitHub Actions for unsafe behavior and excessive permissions.
- [ ] Confirm private vulnerability reporting is enabled and test the repository's **Report a vulnerability** route without submitting a report.
- [ ] Confirm the branch rules for `main` still hold.

### License and provenance

- [ ] Confirm the MIT license covers only original Noesis content.
- [ ] Verify every third-party or derived item has a canonical source, exact revision, author, license, content hash, and required notice.
- [ ] Keep unresolved licensing or provenance in `quarantine/`; do not publish it as accepted content.
- [ ] Review `THIRD_PARTY_NOTICES.md`, `CITATION.cff`, and all attribution files against the release contents.

### GitHub presentation and community

- [ ] Keep the repository description, topics, and website link free of claims the repository cannot substantiate.
- [ ] Use an original or properly licensed social preview image; inspect it for private metadata and verify it remains legible at GitHub's preview sizes.
- [ ] Enable Pages only if there is an intentionally published site, a reviewed deployment source, correct links, and no private or quarantine content in the build output.
- [ ] Verify issue forms, pull request templates, code ownership, release notes, labels, and dependency updates in the public view.

### Funding, bounties, stars, and forks

- [ ] Keep `FUNDING.yml` without accounts unless a verified funding account is active and its owner explicitly approves listing it.
- [ ] Do not present GitHub Sponsors, donations, or paid work as available until enrollment, payee, tax, policy, and fulfillment details are confirmed.
- [ ] Keep the bounty status as **none active** unless every opening condition in `BOUNTIES.md` is satisfied.
- [ ] Treat GitHub's live star and fork counters as the only count source. Do not invent, seed, purchase, incentivize, forecast, or reuse stale counts.
- [ ] Do not describe a star as adoption or a fork as endorsement; any published metric must include its source and observation date.

### Final gate

- [ ] Run all commands in `CONTRIBUTING.md` from a clean checkout.
- [ ] Review the complete release diff and `git diff --check` output.
- [ ] Confirm there is a rollback and incident contact path for an accidental disclosure.
- [ ] Record the release decision and any intentionally deferred items in this file.
