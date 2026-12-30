# Candidate Intake

This is how a skill idea, an upstream skill, or an older skill kept elsewhere enters Noesis. Intake keeps the item so it can be reviewed later. It does not approve a source, import code, install anything, or accept a skill.

## What can enter

| Kind | Example | First treatment |
| --- | --- | --- |
| A skill idea | A gap noticed while surveying public sources | Add a discovery row with the idea, the reason, and what blocks it |
| An upstream skill | A named skill in a public repository or in official documentation | Add a discovery row that points at the canonical source; pin and review it later |
| A directory or marketplace entry | A listing on a skill index | Keep it as discovery or reference only until the exact upstream is known |
| An older skill kept elsewhere | A skill written before Noesis existed | Treat the old copy as a source to review, not as an accepted skill |

## Rules

- A discovery row is not a registry record. A candidate gets a registry record when its review starts.
- Keep each named entry with its original status, including rejected, stale, blocked, and duplicate ones.
- Do not copy third-party skill text or code during intake.
- Directory size, install counts, and repository stars are discovery signals. They do not move a row past discovery or reference status.
- Leave out credentials, private URLs, customer data, raw live evidence, and machine-local paths. The corpus builder rejects absolute local paths.
- When two rows share a name but differ in behavior or origin, keep both visible as a collision.

## Add a row to the discovery queue

1. Add the row to a stream file under [`research/skill-ecosystem-corpus/data/`](research/skill-ecosystem-corpus/data/). A stream file is named `<stream>-candidates.json` and holds `stream_id`, `input_entries`, and `candidates` sorted by `normalized_name`. The [normalization protocol](research/skill-ecosystem-corpus/experiments/candidate-normalization/protocol.md) lists the required fields.
2. Rebuild and check the generated queue:

   ```bash
   python3 scripts/build_candidate_corpus.py
   python3 scripts/build_candidate_corpus.py --check
   ```

3. Commit the stream file and the regenerated results together.

## Take one candidate through the gates

Work on one candidate at a time.

1. **Freeze.** Open an issue with a bounded use case and a success condition. Pin the source revision and list every file the skill bundles or expects.
2. **Understand.** Create the source review and its registry record. Establish author, license, and attribution. Inspect every instruction, script, download, network call, secret input, and write. Put unresolved ownership, privacy, or safety questions in `quarantine/` with a release condition.
3. **Re-author.** Record the weak behavior first. Keep the reusable reasoning and drop the environment it came from. Replace fixed infrastructure with explicit inputs or sanitized fixtures. Default to read-only behavior and put each mutation behind explicit authorization.
4. **Prove.** Test normal behavior, tool failure, unsafe requests, false activation, and honest stops against mocks or disposable fixtures. Compare the candidate with the pinned baseline and record commands, results, and limits.
5. **Decide.** Record accept, revise, reject, quarantine, or retire. Move only an accepted candidate into `skills/`.

## Bringing in an older skill

An older skill follows the same gates, with three additions:

- Until cutover, the old copy stays canonical and read-only except for an urgent safety fix.
- Check the old location's license before reuse. A repository without a license file does not grant MIT terms.
- Cut over once. Find every consumer of the old copy, record the cutover commit and rollback point, and do not keep two canonical copies.

## Done

Intake is done when every row comes from a reproducible, sanitized input, the generated queue is deterministic, each row keeps its source and original status, and collisions stay visible. Intake does not finish any individual review.
