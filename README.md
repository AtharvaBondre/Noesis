# Noesis

> A workshop for turning scattered agent knowledge into evidence-backed skills.

I keep finding useful ideas in half-built skills, field notes, source code, and failures that cost an afternoon. Noesis is where I slow those ideas down: trace the source, test the behavior, and keep only what survives contact with evidence.

The Greek word νόησις (*noēsis*) means understanding, or the act of knowing. That is the standard here—not how convincing something sounds, but how well we understand why it works.

## What is here now

Noesis is early. This first public release holds three things:

- **A method.** Source review, research, quarantine, evaluation and a recorded decision. [`AGENTS.md`](AGENTS.md) and the templates spell it out.
- **The tooling.** A machine-readable registry with JSON schemas, a validator, a catalog generator, a corpus builder, unit tests and CI. It needs only the Python standard library.
- **A small queue of candidates from public sources.** Named upstream skills and my own skill ideas from one survey, listed in the [discovery queue](research/skill-ecosystem-corpus/results/candidate-corpus.md). I have not reviewed, evaluated or accepted any of them yet.

What is not here: accepted skills, finished source reviews and evaluation results. `skills/`, `quarantine/` and `legacy/` hold only a README, and `evals/` holds a README and a template. I will fill them as candidates pass the gates.

## The working model

| Understand | Test | Keep |
| --- | --- | --- |
| Record the source, revision, author, license, and claims. | Exercise normal, failed, unsafe, and false-activation behavior. | Preserve the evidence, decision, and limits beside the artifact. |

```mermaid
flowchart LR
    A["Source"] --> B["Research"]
    B --> C{"Ready to test?"}
    C -- "Not yet" --> D["Quarantine"]
    D --> B
    C -- "Yes" --> E["Evaluation"]
    E --> F{"Decision"}
    F -- "Accept" --> G["Personal skill"]
    F -- "Revise" --> B
    F -- "Retire" --> H["Legacy"]
    G -. "Explicit promotion only" .-> I["External repository"]
```

No file reaches `skills/` because it looks useful. An accepted candidate needs a passed evaluation and an accepted decision. Promotion outside Noesis is another explicit decision.

## Start here

| If you want to… | Start with… |
| --- | --- |
| Review an external source | [`research/templates/source-review.md`](research/templates/source-review.md) |
| Frame a candidate | [`research/templates/candidate.md`](research/templates/candidate.md) |
| Browse the discovery queue | [`research/skill-ecosystem-corpus/results/candidate-corpus.md`](research/skill-ecosystem-corpus/results/candidate-corpus.md) |
| Run a behavioral evaluation | [`evals/templates/evaluation.md`](evals/templates/evaluation.md) |
| Record a decision | [`registry/templates/decision.md`](registry/templates/decision.md) |
| Bring an idea, an upstream skill or an older skill into the queue | [`CANDIDATE_INTAKE.md`](CANDIDATE_INTAKE.md) |
| Browse accepted records and relationships | [`registry/`](registry/) |
| Propose a repository change | [`CONTRIBUTING.md`](CONTRIBUTING.md) |

## Repository map

| Path | What belongs there |
| --- | --- |
| [`research/`](research/) | Source reviews, candidate notes, and synthesis |
| [`registry/`](registry/) | Machine-readable provenance, relationships, decisions, and the generated catalog |
| [`quarantine/`](quarantine/) | Material that is not trusted yet, with a reason and an objective release condition |
| [`skills/`](skills/) | Personal skill drafts that passed the required review and evaluation gates |
| [`evals/`](evals/) | Scenarios, sanitized fixtures, rubrics, and results |
| [`legacy/`](legacy/) | Retired work and migration history worth preserving |

The registry is the source of truth. Human-facing catalog sections are generated from it so counts, states, and paths do not drift across long README files.

## Local checks

Noesis uses only the Python standard library for its repository harness.

```bash
python3 scripts/validate_repository.py
python3 scripts/generate_catalog.py --check
python3 -m unittest discover -s tests -v
git diff --check
```

The checks verify registry contracts and relationships, decision gates, catalog parity, internal links, and unsafe filenames. CI runs the same commands on every pull request and push to `main`.

After a change to the corpus inputs, rebuild the discovery queue with `python3 scripts/build_candidate_corpus.py` and confirm it with `python3 scripts/build_candidate_corpus.py --check`.

## Community surfaces

- Direction: [`ROADMAP.md`](ROADMAP.md)
- Contribution path: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Questions and ideas: [GitHub Discussions](https://github.com/AtharvaBondre/Noesis/discussions)
- Actionable work: [GitHub Issues](https://github.com/AtharvaBondre/Noesis/issues)
- Security reports: [`SECURITY.md`](SECURITY.md)
- Governance and maintainers: [`GOVERNANCE.md`](GOVERNANCE.md) and [`MAINTAINERS.md`](MAINTAINERS.md)
- Release history: [`CHANGELOG.md`](CHANGELOG.md)

The first public release is 0.2.0, dated 30 December 2026. The launch record and the checklist I run before each release are in [`.github/PUBLIC_LAUNCH.md`](.github/PUBLIC_LAUNCH.md). There is no active sponsor account or bounty; [`BOUNTIES.md`](BOUNTIES.md) defines what would have to be true before either is advertised.

Stars and forks are community choices, not numbers to manufacture.

## Boundary

Noesis is independent of any other skill repository. It is not a mirror, a submodule or a sync target of one, and nothing moves between Noesis and another repository automatically. New ideas, external discoveries and older skills enter through the [candidate intake](CANDIDATE_INTAKE.md).

Promotion elsewhere is an explicit decision. When I promote a Noesis artifact, the destination repository becomes canonical for that artifact and its own authoring, validation, mirroring, and release rules apply.

## Care and licensing

Credentials, tokens, customer data, private URLs, authentication artifacts, and raw live evidence do not belong in Git. Third-party material needs a known source, license, immutable revision, and attribution before import; uncertain material stays in `quarantine/`.

Original Noesis content is available under the [MIT License](LICENSE). Third-party work keeps its original terms as described in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
