---
term: Should Be Skipped
---

Test fixtures for `tests/test_pages.py`: three glossary term files in the
`docs/semantics/<term>.md` format. `parse_glossary` skips this README even
though it has front matter.

* `eda/`: two terms with the optional front matter flags (B41): `return_flag.md`
  (`values_from_eda: true`) and `customer_phone.md` (`values_from_eda: true` and
  `sensitive: true`, so its values must never reach a page). `parse_glossary` is
  not recursive, so the three top-level terms stay the only ones in this folder.
* `golden/pre_0_2_0.json`: page bodies and term files of the three top-level terms
  as rendered before the B40/B41 changes; terms without the new keys must still
  render byte-identical to it.
