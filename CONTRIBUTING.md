# Contributing to Noesis

Noesis welcomes focused contributions that improve source research, provenance, evaluations, personal skills, or the repository tooling around them. It is independent of every other skill repository; moving material into or out of Noesis requires a separate, explicit decision.

## Before you start

Search existing issues and pull requests. For a substantial change, open an issue describing the problem, intended outcome, and affected paths before doing the work.

Do not include credentials, customer data, private URLs, authentication artifacts, or raw live-system evidence. Keep unverified or incompletely licensed material in `quarantine/` with a reason and release condition.

## Source and license requirements

For imported, reviewed, or derived material, record:

- canonical source URL and author;
- exact revision or immutable version;
- source license and required attribution;
- content hash;
- review and evaluation state.

Inspect every file the material can load, execute, download, or modify. Do not submit content unless you have the right to contribute it under its applicable terms.

## Make a change

1. Create a focused branch from `main`.
2. Make the smallest coherent change and update related provenance or evaluation records.
3. Add or update tests for behavior changes.
4. Run the repository checks:

   ```bash
   python3 scripts/validate_repository.py
   python3 scripts/generate_catalog.py --check
   python3 -m unittest discover -s tests -v
   git diff --check
   ```

5. If you changed a file under `research/skill-ecosystem-corpus/data/`, rebuild the discovery queue with `python3 scripts/build_candidate_corpus.py` and commit the regenerated results with your change.
6. Open a pull request using the template and explain any known limitations.

By submitting a contribution, you represent that it is your original work or that you have permission to submit it, and that its licensing and attribution information is accurate.
