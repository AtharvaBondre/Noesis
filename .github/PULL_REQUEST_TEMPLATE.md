## Summary

<!-- Explain the problem, the change, and why this approach was chosen. -->

## Evidence and provenance

<!-- For external or derived material, give the canonical URL, exact revision, author, license, content hash, and registry record. Use "Not applicable" only when the change contains no such material. -->

## Validation

- [ ] `python3 scripts/validate_repository.py`
- [ ] `python3 scripts/generate_catalog.py --check`
- [ ] `python3 -m unittest discover -s tests -v`
- [ ] `git diff --check`

## Review checklist

- [ ] I inspected every file this change can load, execute, download, or modify.
- [ ] Unresolved or incompletely licensed material remains in `quarantine/` with a release condition.
- [ ] I added or updated tests and documentation where behavior changed.
- [ ] I included required third-party attribution and notices.
- [ ] I did not include credentials, customer data, private URLs, auth artifacts, or raw live evidence.
- [ ] This change does not add Noesis to an external synchronization flow.

## Risks and follow-up

<!-- Describe known limitations, rollback considerations, and work deliberately left out. -->
