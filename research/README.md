# Research

Use this directory for evidence gathered before a skill is accepted.

- Put source reviews and synthesis notes directly under a clearly named topic directory.
- Start source reviews from [`templates/source-review.md`](templates/source-review.md).
- Start proposed implementations from [`templates/candidate.md`](templates/candidate.md).
- Use IDs such as `source-20260715-short-name` and `candidate-20260715-short-name`.
- Register each non-template artifact in [`../registry/registry.json`](../registry/registry.json) and keep its matching `noesis:record-id` marker in the artifact.

Record exact revisions and hashes. Keep unresolved or unsafe material in
[`../quarantine/`](../quarantine/) rather than copying it here.

The first survey of public skill sources and its discovery queue are under
[`skill-ecosystem-corpus/`](skill-ecosystem-corpus/). Rebuild the generated queue
with:

```bash
python3 scripts/build_candidate_corpus.py
python3 scripts/build_candidate_corpus.py --check
```

Rows in that queue are discovery candidates. They become formal Noesis source or
candidate records only through the normal Understand, Test, Keep gates.
